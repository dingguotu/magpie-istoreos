import json
import os
import urllib.request

UA = {"User-Agent": "curl/8.9.1"}
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "pkgformat", "third_party", "filepath_securejoin")


def listing():
    url = "https://data.jsdelivr.com/v1/packages/gh/cyphar/filepath-securejoin@v0.7.0?structure=flat"
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=60).read())["files"]


def fetch(name):
    dst = os.path.join(OUT, name.lstrip("/").replace("/", os.sep))
    if os.path.exists(dst):
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    url = "https://cdn.jsdelivr.net/gh/cyphar/filepath-securejoin@v0.7.0" + name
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
    for f in fs:
        if f["name"] == "/go.mod" or (f["name"].endswith(".go") and not f["name"].endswith("_test.go")):
            fetch(f["name"])
    print(open(os.path.join(OUT, "go.mod"), "rb").read().decode()[:800])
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
