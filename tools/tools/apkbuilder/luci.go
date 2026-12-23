package main

import (
	"fmt"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"sort"
	"strings"

	"github.com/M0Rf30/pkgformat/apk/adb"
)

// buildLuciAPK writes the arch-independent luci-app-magpie .apk for 25.12.
func buildLuciAPK(out, arch, version string) error {
	exe, _ := os.Executable()
	base := filepath.Clean(filepath.Join(filepath.Dir(exe), "..", "..", "luci-app-magpie"))
	postinst, err := os.ReadFile(filepath.Join(base, "postinst"))
	if err != nil {
		return err
	}

	type mnt struct{ dir, prefix string }
	roots := []mnt{{filepath.Join(base, "luasrc"), "usr/lib/lua/luci"}, {filepath.Join(base, "root"), ""}}

	var files []adb.File
	var list []string
	for _, rt := range roots {
		err := filepath.WalkDir(rt.dir, func(p string, d fs.DirEntry, err error) error {
			if err != nil {
				return err
			}
			if d.IsDir() {
				return nil
			}
			rel, _ := filepath.Rel(rt.dir, p)
			name := filepath.ToSlash(filepath.Join(rt.prefix, rel))
			if rt.prefix == "" {
				name = filepath.ToSlash(rel)
			}
			st, _ := os.Stat(p)
			pp := p
			files = append(files, adb.File{Name: name, Mode: 0o644, Size: st.Size(),
				Open: func() (io.ReadCloser, error) { return os.Open(pp) }})
			list = append(list, "/"+name)
			return nil
		})
		if err != nil {
			return err
		}
	}
	sort.Strings(list)

	files = append(files, adb.MemFile("lib/apk/packages/luci-app-magpie.list", 0o644,
		[]byte(strings.Join(list, "\n")+"\n")))

	info := adb.Info{
		Name:        "luci-app-magpie",
		Version:     version,
		Description: "LuCI page for magpie: an embedded console (magpie's own web UI) and a settings form for the magpie service.",
		Arch:        arch,
		License:     "MIT",
		Origin:      "luci-app-magpie",
		Maintainer:  "dingguotu",
		URL:         "https://github.com/yetone/magpie",
		Depends:     []string{"luci-base", "luci-compat", "magpie"},
	}
	spec := &adb.Spec{Info: info, Scripts: adb.Scripts{PostInstall: string(postinst), PostUpgrade: string(postinst)}, Files: files}

	f, err := os.Create(out)
	if err != nil {
		return err
	}
	defer f.Close()
	pkg, err := adb.WritePackage(f, spec, adb.WriteOptions{})
	if err != nil {
		return err
	}
	_ = f.Close()
	fmt.Printf("luci apk written: %s (arch=%s version=%s installed=%d)\n", out, arch, version, pkg.Info.InstalledSize)
	return nil
}
