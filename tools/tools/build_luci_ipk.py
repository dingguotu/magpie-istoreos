#!/usr/bin/env python3
"""Build luci-app-magpie_<version>_all.ipk (OpenWrt 24.10 opkg)."""
import os
import sys
import tarfile
import gzip
import hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_ipk as bi  # noqa: E402

ROOT = os.path.dirname(HERE)
LUCI = os.path.join(ROOT, "luci-app-magpie")

# files to install: (arcname without leading ./, source path, mode)
MAPPING = [
    ("luasrc", "usr/lib/lua/luci"),
    ("root", ""),
]


def entries():
    out = [(".", None, 0o755, True)]
    for sub, prefix in MAPPING:
        top = os.path.join(LUCI, sub)
        for dirpath, dirnames, filenames in os.walk(top):
            dirnames.sort()
            filenames.sort()
            rel = os.path.relpath(dirpath, top).replace(os.sep, "/")
            arc = ("%s/%s" % (prefix, rel)) if prefix else rel
            arc = arc.strip("/")
            if arc:
                out.append(("./" + arc + "/", None, 0o755, True))
            for fn in sorted(filenames):
                src = os.path.join(dirpath, fn)
                relf = fn if not rel or rel == "." else rel + "/" + fn
                full = ("%s/%s" % (prefix, relf)) if prefix else relf
                out.append(("./" + full, src, 0o644, False))
    return out


def build_data(out):
    ents = entries()
    total = 0
    with open(out, "wb") as rawf:
        with gzip.GzipFile(filename="", mode="wb", fileobj=rawf, compresslevel=9, mtime=bi.EPOCH) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tf:
                for arc, src, mode, isdir in ents:
                    if isdir:
                        bi._tar_add_bytes(tf, arc, b"", mode, True)
                    else:
                        b = open(src, "rb").read()
                        total += len(b)
                        bi._tar_add_bytes(tf, arc, b, mode)
    return (total + 1023) // 1024


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: build_luci_ipk.py <out.ipk>")
    out = sys.argv[1]
    work = os.path.join(ROOT, "build")
    os.makedirs(work, exist_ok=True)
    data_path = os.path.join(work, "luci-data-all.tar.gz")
    installed = build_data(data_path)

    ctrl_text = open(os.path.join(LUCI, "control.in"), encoding="utf-8").read().replace("@@INSTALLED_SIZE@@", str(installed))
    buf = __import__("io").BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        bi._tar_add_bytes(tf, ".", b"", 0o755, True)
        bi._tar_add_bytes(tf, "./control", ctrl_text.encode(), 0o644)
        bi._tar_add_bytes(tf, "./postinst", open(os.path.join(LUCI, "postinst"), "rb").read(), 0o755)
    control_gz = bi._gz(buf.getvalue())

    data_gz = open(data_path, "rb").read()
    bi.write_ipk(out, control_gz, data_gz)
    h = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print("%s  %s  (%d bytes, installed %d KB)" % (h, os.path.basename(out), os.path.getsize(out), installed))


if __name__ == "__main__":
    main()
