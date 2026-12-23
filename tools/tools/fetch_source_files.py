import base64, json, os, subprocess, sys, urllib.request

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(WS, "src", "gui-update")

def token():
    p = subprocess.run(["git", "credential", "fill"], input=b"protocol=https\nhost=github.com\n\n", capture_output=True)
    for line in p.stdout.decode().splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1]
    raise SystemExit("no token")

TOKEN = token()
paths = sys.argv[1:] or [
    "internal/gui/update.go", "internal/gui/update_auto_test.go",
    "internal/gui/update_remote.go", "internal/gui/update_wait.go",
    "internal/gui/api.go", "internal/settings/settings.go",
]
os.makedirs(OUT, exist_ok=True)
for path in paths:
    url = "https://api.github.com/repos/yetone/magpie/contents/" + path + "?ref=main"
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOKEN, "User-Agent": "curl",
                                                "Accept": "application/vnd.github+json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    content = base64.b64decode(r["content"])
    dst = os.path.join(OUT, path.replace("/", "_"))
    open(dst, "wb").write(content)
    print(path, r["size"], "->", dst)
