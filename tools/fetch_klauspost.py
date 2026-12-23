import json
import os
import urllib.request

UA = {"User-Agent": "curl/8.9.1"}
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "pkgformat", "third_party", "klauspost_compress")


def listing():
    url = "https://data.jsdelivr.com/v1/packages/gh/klauspost/compress@v1.20.5?structure=flat"
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=60).read())["files"]


def fetch(name):
    dst = os.path.join(OUT, name.lstrip("/").replace("/", os.sep))
    if os.path.exists(dst):
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    url = "https://cdn.jsdelivr.net/gh/klauspost/compress@v1.20.5" + name
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(dst, "wb") as f:
                f.write(data)
            return
        except Exception as e:
            print("retry", name, e)
    raise SystemExit("fail " + name)


def main():
    fs = listing()
    want = [
        f for f in fs
        if (f["name"].endswith(".go") or f["name"].endswith(".s"))
        and not f["name"].endswith("_test.go")
        and (f["name"].startswith("/zstd/") or f["name"].startswith("/internal/") or f["name"].startswith("/huff0/") or f["name"].startswith("/fse/") or (f["name"].count("/") == 1 and f["name"].endswith(".go")))
    ]
    print("to fetch", len(want), sum(f["size"] for f in want))
    for f in want:
        fetch(f["name"])
    # go.mod for the local module: keep original requirements; print them
    gm = [f for f in fs if f["name"] == "/go.mod"][0]
    fetch("/go.mod")
    print(open(os.path.join(OUT, "go.mod"), "rb").read().decode()[:800])
    # scan imports outside std
    imports = set()
    for top, _, files in os.walk(OUT):
        for fn in files:
            if fn.endswith(".go"):
                s = open(os.path.join(top, fn), "rb").read().decode("utf8", "replace")
                for line in s.splitlines():
                    line = line.strip()
                    if line.startswith('"') and line.endswith('"'):
                        imports.add(line.strip('"'))
                    if line.startswith('import "') and line.endswith('"'):
                        imports.add(line.split('"')[1])
    for i in sorted(imports):
        if "." in i.split("/")[0]:
            print("EXT", i)


if __name__ == "__main__":
    main()
