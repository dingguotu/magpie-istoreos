import json
import os
import urllib.request

UA = {"User-Agent": "curl/8.9.1"}
ROOT = os.path.dirname(os.path.abspath(__file__))


def listing(repo, ver):
    url = f"https://data.jsdelivr.com/v1/packages/gh/{repo}@{ver}?structure=flat"
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=60).read())["files"]


def fetch(url, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(dst, "wb") as f:
                f.write(data)
            return len(data)
        except Exception as e:
            print("retry", url, e)
    raise SystemExit("fail " + url)


def main():
    files = listing("M0Rf30/pkgformat", "v0.4.4")
    want_dirs = ("/apk/adb/", "/internal/apkver/", "/internal/limitio/", "/safepath/")
    for f in files:
        n = f["name"]
        if not n.endswith(".go") or n.endswith("_test.go"):
            continue
        if not n.startswith(want_dirs):
            continue
        dst = os.path.join(ROOT, "pkgformat", n.lstrip("/").replace("/", os.sep))
        if not os.path.exists(dst):
            fetch("https://cdn.jsdelivr.net/gh/M0Rf30/pkgformat@v0.4.4" + n, dst)
            print("got", n, f["size"])
    # list all imports from the downloaded files
    imports = set()
    for top in ("pkgformat/apk/adb", "pkgformat/internal/apkver", "pkgformat/internal/limitio", "pkgformat/safepath"):
        d = os.path.join(ROOT, top)
        for fn in os.listdir(d):
            if fn.endswith(".go"):
                s = open(os.path.join(d, fn), "rb").read().decode("utf8", "replace")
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
