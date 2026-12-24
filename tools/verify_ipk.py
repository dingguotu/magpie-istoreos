#!/usr/bin/env python3
"""Static verification of a built magpie ipk (OpenWrt opkg tar.gz ipk)."""
import hashlib
import io
import os
import sys
import tarfile


def main(path):
    print("ipk:", path, os.path.getsize(path), "bytes")
    outer = tarfile.open(path, "r:gz")
    names = [m.name for m in outer.getmembers()]
    print("outer members:", names)
    assert names == ["./debian-binary", "./data.tar.gz", "./control.tar.gz"], names
    assert outer.extractfile("./debian-binary").read() == b"2.0\n"

    ctl = tarfile.open(fileobj=io.BytesIO(outer.extractfile("./control.tar.gz").read()), mode="r:gz")
    print("control.tar.gz:", [(i.name, oct(i.mode)) for i in ctl.getmembers()])
    ctrl = ctl.extractfile("./control").read().decode()
    print("--- control ---")
    print(ctrl)
    print("---------------")
    for f in ("Package: magpie", "Version: 0.1.7217-2", "Architecture: ", "Description:", "Depends: ca-bundle"):
        assert f in ctrl, "missing field " + f
    assert ctl.extractfile("./conffiles").read().decode().split() == ["/etc/config/magpie"]
    assert "./conffiles" in ctl.getnames()
    assert (ctl.getmember("./postinst").mode & 0o777) == 0o755
    assert (ctl.getmember("./prerm").mode & 0o777) == 0o755

    data = tarfile.open(fileobj=io.BytesIO(outer.extractfile("./data.tar.gz").read()), mode="r:gz")
    names = [n.rstrip("/") for n in data.getnames()]
    print("data entries:", len(names))
    for n in names:
        print(" ", n)

    t = data.getmember("./usr/bin/magpie")
    assert t.isfile() and (t.mode & 0o777) == 0o755
    b = data.extractfile("./usr/bin/magpie").read()
    h = hashlib.sha256(b).hexdigest()
    print("binary sha256:", h, len(b), "bytes")
    assert len(b) == (119054498 if "x86_64" in path else 109510818)
    assert h == ("7b0516764bbf7de72d29f3df27012323d37543ee6233a17b48a10d91d02ab45b" if "x86_64" in path
                 else "4ad29292a01c3f2fcab18cf82da2629624a4f863ba7f892bc1bb0f78f2b3b3a5")

    for i in data.getmembers():
        assert not i.name.startswith("/") and ".." not in i.name
    for want in ("./etc/init.d/magpie", "./etc/config/magpie", "./usr/bin/magpie-web-url"):
        assert want in names, want
    assert (data.getmember("./etc/init.d/magpie").mode & 0o777) == 0o755
    assert (data.getmember("./etc/config/magpie").mode & 0o777) == 0o644
    for n in ("./etc/magpie/config", "./etc/magpie/home", "./etc/magpie/cache", "./etc/magpie/data", "./etc/magpie/state"):
        assert n in names, n
    assert "." in names
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
