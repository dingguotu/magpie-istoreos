package main

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"sort"
	"strings"

	"github.com/M0Rf30/pkgformat/apk/adb"
)

const (
	apkDesc = "All your AI plans, one pool. Any agent. magpie puts every AI plan you pay for behind one local gateway (OpenAI Chat, OpenAI Responses, Anthropic Messages, Gemini) that any agent can use. This is the official terminal (nogui) Linux build with its browser UI, packaged for iStoreOS."
	apkVer  = "0.1.7217-r2"
)

func modeFor(rel string, isDir bool) fs.FileMode {
	if isDir {
		return fs.ModeDir | 0o755
	}
	if strings.HasPrefix(rel, "usr/libexec/") {
		return 0o755
	}
	switch rel {
	case "usr/bin/magpie", "usr/bin/magpie-web-url", "etc/init.d/magpie":
		return 0o755
	}
	return 0o644
}

func buildAPK(binary, arch, out, version string) error {
	exe, _ := os.Executable()
	root := filepath.Clean(filepath.Join(filepath.Dir(exe), "..", ".."))
	filesRoot := filepath.Join(root, "package", "files")
	postinst, err := os.ReadFile(filepath.Join(filepath.Dir(exe), "..", "..", "package", "postinst"))
	if err != nil {
		return err
	}
	prerm, err := os.ReadFile(filepath.Join(filepath.Dir(exe), "..", "..", "package", "prerm"))
	if err != nil {
		return err
	}

	type ent struct {
		name string
		path string
		dir  bool
		mode fs.FileMode
		size int64
	}
	var ents []ent
	// The LuCI pages ship in this same package: luasrc goes to LuCI's Lua tree,
	// root to the filesystem as it stands.
	trees := []struct{ dir, prefix string }{
		{filesRoot, ""},
		{filepath.Join(root, "luci-app-magpie", "luasrc"), "usr/lib/lua/luci"},
		{filepath.Join(root, "luci-app-magpie", "root"), ""},
	}
	for _, t := range trees {
		err = filepath.WalkDir(t.dir, func(p string, d fs.DirEntry, err error) error {
			if err != nil {
				return err
			}
			rel, _ := filepath.Rel(t.dir, p)
			rel = filepath.ToSlash(rel)
			if rel == "." {
				return nil
			}
			name := rel
			if t.prefix != "" {
				name = t.prefix + "/" + rel
			}
			info, err := d.Info()
			if err != nil {
				return err
			}
			if d.IsDir() {
				ents = append(ents, ent{name: name, path: p, dir: true, mode: modeFor(name, true)})
			} else {
				ents = append(ents, ent{name: name, path: p, mode: modeFor(name, false), size: info.Size()})
			}
			return nil
		})
		if err != nil {
			return err
		}
	}

	bst, err := os.Stat(binary)
	if err != nil {
		return err
	}
	ents = append(ents, ent{name: "usr/bin/magpie", path: binary, mode: 0o755, size: bst.Size()})

	// The trees overlap: package/files and luci-app-magpie/root both hold usr,
	// and the binary names a file a tree may already carry. Keep the first of
	// each name, and a directory before what goes in it.
	seen := map[string]bool{}
	uniq := ents[:0]
	for _, e := range ents {
		if seen[e.name] {
			continue
		}
		seen[e.name] = true
		uniq = append(uniq, e)
	}
	ents = uniq

	var files []adb.File
	var listLines []string
	var configHash string
	for _, e := range ents {
		if e.dir {
			files = append(files, adb.File{Name: e.name, Mode: e.mode})
			continue
		}
		if e.name == "etc/config/magpie" {
			b, err := os.ReadFile(e.path)
			if err != nil {
				return err
			}
			sum := sha256.Sum256(b)
			configHash = hex.EncodeToString(sum[:])
		}
		listLines = append(listLines, "/"+e.name)
		p := e.path
		files = append(files, adb.File{Name: e.name, Mode: e.mode, Size: e.size,
			Open: func() (io.ReadCloser, error) { return os.Open(p) }})
	}
	sort.Strings(listLines)

	// The OpenWrt apk package metadata under /lib/apk/packages: .list,
	// .conffiles and .conffiles_static (see include/package-pack.mk).
	files = append(files,
		adb.MemFile("lib/apk/packages/magpie.list", 0o644, []byte(strings.Join(listLines, "\n")+"\n")),
		adb.MemFile("lib/apk/packages/magpie.conffiles", 0o644, []byte("/etc/config/magpie\n")),
		adb.MemFile("lib/apk/packages/magpie.conffiles_static", 0o644, []byte("/etc/config/magpie "+configHash+"\n")),
	)

	info := adb.Info{
		Name:        "magpie",
		Version:     version,
		Description: apkDesc,
		Arch:        arch,
		License:     "MIT",
		Origin:      "magpie",
		Maintainer:  "iStoreOS community package",
		URL:         "https://github.com/yetone/magpie",
		// libstdcpp6 and libgcc1 are what the musl Bun magpie downloads to
		// run plugins links against; without them it can't start. luci-base
		// and luci-compat are for the LuCI pages this package carries.
		Depends: []string{"ca-bundle", "libstdcpp6", "libgcc1", "luci-base", "luci-compat"},
	}
	scripts := adb.Scripts{
		PostInstall:   string(postinst),
		PostUpgrade:   string(postinst),
		PreDeinstall:  string(prerm),
	}
	spec := &adb.Spec{Info: info, Scripts: scripts, Files: files}

	f, err := os.Create(out)
	if err != nil {
		return err
	}
	defer f.Close()
	pkg, err := adb.WritePackage(f, spec, adb.WriteOptions{})
	if err != nil {
		return err
	}
	if err := f.Close(); err != nil {
		return err
	}
	fmt.Printf("apk written: %s  (arch=%s version=%s files=%d installed=%d)\n",
		out, arch, version, len(pkg.Paths), pkg.Info.InstalledSize)
	return nil
}
