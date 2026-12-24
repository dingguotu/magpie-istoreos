#!/usr/bin/env python3
"""Build an OpenWrt/iStoreOS .ipk (opkg) from the official magpie CLI binary.

Usage:
  python build_ipk.py <binary> <arch> <out.ipk> [--version 0.1.7217]

An OpenWrt .ipk: a gzip tar holding debian-binary, data.tar.gz and control.tar.gz.
"""
import io
import os
import sys
import tarfile
import gzip
import hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FILES = os.path.join(ROOT, "package", "files")
CONTROL_IN = os.path.join(ROOT, "package", "control.in")
POSTINST = os.path.join(ROOT, "package", "postinst")
PRERM = os.path.join(ROOT, "package", "prerm")

VERSION = "0.1.7217"
RELEASE = "1"
# The v0.1.7217 release was published 2026-12-23T13:26:04Z.
EPOCH = 1798032364

# The LuCI pages ship in this same package: magpie's service and the pages that
# configure it are one install, not two. luasrc goes to LuCI's Lua tree, root to
# the filesystem as it stands.
LUCI = os.path.join(ROOT, "luci-app-magpie")
LUCI_TREES = [("luasrc", "usr/lib/lua/luci"), ("root", "")]

# README.md and LICENSE live in package/files/usr/share/magpie/ now, so the
# walk below adds them to both the ipk and the apk.
EXTRA_FILES = []


def _gz(data: bytes) -> bytes:
    return gzip.compress(data, compresslevel=9, mtime=EPOCH)


def _tar_add_bytes(tf: tarfile.TarFile, arcname: str, data: bytes, mode: int, is_dir=False) -> None:
    ti = tarfile.TarInfo(name=arcname)
    ti.mtime = EPOCH
    ti.uid = 0
    ti.gid = 0
    ti.uname = "root"
    ti.gname = "root"
    ti.mode = mode
    if is_dir:
        ti.type = tarfile.DIRTYPE
        ti.size = 0
        tf.addfile(ti)
    else:
        ti.size = len(data)
        tf.addfile(ti, io.BytesIO(data))


def build_data(arch: str, binary: str, out_path: str) -> int:
    """Write data.tar.gz; return the total installed size in KB."""
    entries = []  # (arcname, source path or None, mode, isdir)
    entries.append((".", None, 0o755, True))

    for dirpath, dirnames, filenames in os.walk(FILES):
        dirnames.sort()
        filenames.sort()
        rel = os.path.relpath(dirpath, FILES).replace(os.sep, "/")
        if rel == ".":
            continue
        entries.append(("./" + rel + "/", None, 0o755, True))
        for fn in filenames:
            src = os.path.join(dirpath, fn)
            arc = "./" + (rel + "/" + fn if rel else fn)
            mode = 0o755 if (arc in ("./usr/bin/magpie", "./usr/bin/magpie-web-url")
                             or "/init.d/" in arc or "/libexec/" in arc) else 0o644
            entries.append((arc, src, mode, False))

    for sub, prefix in LUCI_TREES:
        top = os.path.join(LUCI, sub)
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames.sort()
            filenames.sort()
            rel = os.path.relpath(dirpath, top).replace(os.sep, "/")
            base = prefix if rel == "." else (prefix + "/" + rel if prefix else rel)
            base = base.strip("/")
            if base:
                entries.append(("./" + base + "/", None, 0o755, True))
            for fn in filenames:
                arc = (base + "/" + fn) if base else fn
                entries.append(("./" + arc, os.path.join(dirpath, fn), 0o644, False))

    # the release binary
    entries.append(("./usr/bin/magpie", binary, 0o755, False))
    for arc, src in EXTRA_FILES:
        entries.append((arc, src, 0o644, False))

    # top-level dirs (os.walk only lists dirs that exist in FILES; make sure
    # the parents we rely on are present)
    needed_dirs = ["./etc/", "./etc/config/", "./etc/init.d/", "./etc/magpie/",
                   "./etc/magpie/cache/", "./etc/magpie/config/", "./etc/magpie/data/",
                   "./etc/magpie/home/", "./etc/magpie/state/",
                   "./usr/", "./usr/bin/", "./usr/share/", "./usr/share/magpie/"]
    have = {e[0] for e in entries if e[3]}
    for d in needed_dirs:
        if d not in have:
            entries.append((d, None, 0o755, True))

    # de-dup, stable order: directories first then files, all sorted by arcname
    seen = set()
    uniq = []
    for e in entries:
        if e[0] in seen:
            continue
        seen.add(e[0])
        uniq.append(e)
    uniq.sort(key=lambda e: (not e[3], e[0]))

    total = 0
    with open(out_path, "wb") as rawf:
        with gzip.GzipFile(filename="", mode="wb", fileobj=rawf, compresslevel=9, mtime=EPOCH) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tf:
                for arc, src, mode, isdir in uniq:
                    if isdir:
                        _tar_add_bytes(tf, arc, b"", mode, True)
                    else:
                        with open(src, "rb") as f:
                            data = f.read()
                        total += len(data)
                        _tar_add_bytes(tf, arc, data, mode)
    return (total + 1023) // 1024


def build_control(arch: str, installed_kb: int) -> bytes:
    with open(CONTROL_IN, "r", encoding="utf-8") as f:
        text = f.read()
    text = text.replace("@@ARCH@@", arch).replace("@@INSTALLED_SIZE@@", str(installed_kb))
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        _tar_add_bytes(tf, ".", b"", 0o755, True)
        _tar_add_bytes(tf, "./control", text.encode("utf-8"), 0o644)
        _tar_add_bytes(tf, "./conffiles", b"/etc/config/magpie\n", 0o644)
        for name, p in (("postinst", POSTINST), ("prerm", PRERM)):
            with open(p, "rb") as f:
                _tar_add_bytes(tf, "./" + name, f.read(), 0o755)
    return _gz(buf.getvalue())


def write_ipk(path: str, control_gz: bytes, data_gz: bytes) -> None:
    """A real OpenWrt .ipk: a gzip tar holding debian-binary, data and control."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        _tar_add_bytes(tf, "./debian-binary", b"2.0\n", 0o644)
        _tar_add_bytes(tf, "./data.tar.gz", data_gz, 0o644)
        _tar_add_bytes(tf, "./control.tar.gz", control_gz, 0o644)
    with open(path, "wb") as f:
        f.write(_gz(buf.getvalue()))


def main() -> int:
    args = sys.argv[1:]
    if len(args) < 3:
        print(__doc__)
        return 2
    binary, arch, out = args[0], args[1], args[2]
    if not os.path.isfile(binary):
        raise SystemExit("no such binary: " + binary)

    work = os.path.join(ROOT, "build")
    os.makedirs(work, exist_ok=True)
    data_path = os.path.join(work, "data-%s.tar.gz" % arch)
    installed_kb = build_data(arch, binary, data_path)
    control_gz = build_control(arch, installed_kb)

    with open(data_path, "rb") as f:
        data_gz = f.read()

    write_ipk(out, control_gz, data_gz)

    h = hashlib.sha256()
    with open(out, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    print("%s  %s  (%d bytes, installed %d KB)" % (h.hexdigest(), os.path.basename(out), os.path.getsize(out), installed_kb))
    return 0


if __name__ == "__main__":
    sys.exit(main())
