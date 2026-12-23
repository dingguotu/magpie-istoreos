package main

import (
	"fmt"
	"io"
	"os"

	"github.com/M0Rf30/pkgformat/apk/adb"
)

func dump(path string) {
	f, err := os.Open(path)
	if err != nil {
		panic(err)
	}
	defer f.Close()
	rd, err := adb.NewReader(f, adb.ReadOptions{})
	if err != nil {
		panic(err)
	}
	defer rd.Close()
	for {
		e, err := rd.Next()
		if err == io.EOF {
			break
		}
		if err != nil {
			panic(err)
		}
		fmt.Printf("=== %s kind=%v mode=%v size=%d\n", e.Name, e.Kind, e.Mode, e.Size)
		if e.Kind == adb.KindFile && e.Size < 5000 {
			b, err := io.ReadAll(rd)
			if err != nil {
				panic(err)
			}
			fmt.Printf("%s\n", b)
		}
	}
}

func inspect(path string) {
	f, err := os.Open(path)
	if err != nil {
		panic(err)
	}
	defer f.Close()
	pkg, err := adb.ParsePackage(f, adb.ReadOptions{})
	if err != nil {
		panic(err)
	}
	fmt.Printf("info: %+v\n", pkg.Info)
	fmt.Printf("dirs: %d scripts: postinstall=%d predeinstall=%d postupgrade=%d\n",
		len(pkg.Paths), len(pkg.Scripts.PostInstall), len(pkg.Scripts.PreDeinstall), len(pkg.Scripts.PostUpgrade))
	for _, d := range pkg.Paths {
		fmt.Printf("dir %q acl=%+v files=%d\n", d.Name, d.ACL, len(d.Files))
		for _, fe := range d.Files {
			fmt.Printf("  %s mode=%o size=%d mtime=%d hashlen=%d target=%q\n", fe.Name, fe.ACL.Mode, fe.Size, fe.MTime, len(fe.Hash), fe.Target)
			if len(fe.Target) < 100 && len(fe.Target) > 2 {
				fmt.Printf("    target extra: %q\n", string(fe.Target[2:]))
			}
		}
	}
}

func verify(path string) {
	f, err := os.Open(path)
	if err != nil {
		panic(err)
	}
	defer f.Close()
	rd, err := adb.NewReader(f, adb.ReadOptions{})
	if err != nil {
		panic(err)
	}
	defer rd.Close()
	n, total := 0, int64(0)
	for {
		e, err := rd.Next()
		if err == io.EOF {
			break
		}
		if err != nil {
			panic(err)
		}
		if e.Kind == adb.KindFile {
			k, err := io.Copy(io.Discard, rd)
			if err != nil {
				panic(err)
			}
			n++
			total += k
		}
	}
	fmt.Printf("verify OK: %d files, %d content bytes (all digests match)\n", n, total)
}

func main() {
	if len(os.Args) >= 3 && os.Args[1] == "inspect" {
		inspect(os.Args[2])
		return
	}
	if len(os.Args) >= 3 && os.Args[1] == "dump" {
		dump(os.Args[2])
		return
	}
	if len(os.Args) >= 5 && os.Args[1] == "build" {
		if err := buildAPK(os.Args[2], os.Args[3], os.Args[4], apkVer); err != nil {
			fmt.Fprintln(os.Stderr, "build:", err)
			os.Exit(1)
		}
		return
	}
	if len(os.Args) >= 3 && os.Args[1] == "build-luci" {
		if err := buildLuciAPK(os.Args[2], "noarch", "0.1.7217-r1"); err != nil {
			fmt.Fprintln(os.Stderr, "build-luci:", err)
			os.Exit(1)
		}
		return
	}
	if len(os.Args) >= 3 && os.Args[1] == "verify" {
		verify(os.Args[2])
		return
	}
	fmt.Println("usage: apkbuilder inspect <file.apk>")
}
