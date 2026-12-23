import json
import os
import urllib.request

BASE = "https://cdn.jsdelivr.net/gh/M0Rf30/pkgformat@v0.4.4"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pkgformat")


def get(path):
    for i in range(4):
        try:
            req = urllib.request.Request(BASE + path, headers={"User-Agent": "curl/8.9.1"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa
            print("retry", path, e)
    raise SystemExit("failed " + path)


def main():
    data = json.loads(get("/../").decode()) if False else None
    # the data API is on another host; fetch the file list directly
    req = urllib.request.Request(
        "https://data.jsdelivr.com/v1/packages/gh/M0Rf30/pkgformat@v0.4.4?structure=flat",
        headers={"User-Agent": "curl/8.9.1"},
    )
    listing = json.loads(urllib.request.urlopen(req, timeout=60).read())
    names = [f["name"] for f in listing["files"]]
    wanted = [n for n in names if n == "/go.mod" or n == "/go.sum"]
    wanted += [
        n for n in names
        if n.startswith("/apk/adb/") and n.endswith(".go") and not n.endswith("_test.go")
    ]
    for n in wanted:
        dst = os.path.join(OUT, n.lstrip("/").replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(get(n))
    print("downloaded", len(wanted), "files")
    print("go.mod:\n", open(os.path.join(OUT, "go.mod"), "rb").read().decode()[:2000])
    for n in wanted:
        if n.endswith(".go"):
            s = open(os.path.join(OUT, n.lstrip("/").replace("/", os.sep)), "rb").read().decode()
            for line in s.splitlines():
                if ("\t\"" in line) or line.startswith("import ("):
                    pass
            # print imports block lines
            inb = False
            for line in s.splitlines():
                l = line.strip()
                if l.startswith("import"):
                    inb = True
                if inb and '"' in l:
                    print(n.split("/")[-1], l)
                if inb and l == ")":
                    inb = False


if __name__ == "__main__":
    main()
