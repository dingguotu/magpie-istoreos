#!/usr/bin/env python3
"""Throttled parallel range downloader that continues from an existing prefix.

Usage: python download2.py URL OUTFILE TOTAL_SHA256
"""
import hashlib
import os
import sys
import threading
import time
import urllib.request

CHUNK = 4 * 1024 * 1024
THREADS = 2

url, out, sha = sys.argv[1], sys.argv[2], sys.argv[3].lower()
total = os.path.getsize(out) if os.path.exists(out) else 0
# This script learned the total from the file we preallocated before; the
# caller passes it with the SHA256 in the third argument as "size:sha".
parts = sha.split(":")
if len(parts) == 2:
    total_expected = int(parts[0])
    sha = parts[1]
else:
    total_expected = None

if total_expected is not None and total != total_expected and total > total_expected:
    raise SystemExit("existing file is larger than expected")

with open(out, "ab") as f:
    pass

start = total
end_total = total_expected if total_expected is not None else total

done = [0]
lock = threading.Lock()


def fetch(start_pos, end_pos):
    last = None
    for attempt in range(12):
        try:
            req = urllib.request.Request(url, headers={
                "Range": f"bytes={start_pos}-{end_pos}",
                "User-Agent": "curl/8.9.1",
                "Accept": "*/*",
            })
            with urllib.request.urlopen(req, timeout=120) as r:
                if r.status not in (200, 206):
                    raise RuntimeError(f"status {r.status}")
                data = r.read()
            if len(data) != end_pos - start_pos + 1:
                raise RuntimeError(f"short {len(data)} vs {end_pos - start_pos + 1}")
            return data
        except Exception as e:  # noqa
            last = e
            wait = min(5 * (attempt + 1), 60)
            print(f"  retry {attempt+1} after {wait}s: {e}", flush=True)
            time.sleep(wait)
    raise SystemExit(f"chunk {start_pos} failed: {last}")


chunks = [(s, min(s + CHUNK - 1, end_total - 1)) for s in range(start, end_total, CHUNK)]
print(f"resume from {start} / {end_total}, {len(chunks)} chunks", flush=True)

idx = [0]
ilock = threading.Lock()


def worker():
    while True:
        with ilock:
            i = idx[0]
            if i >= len(chunks):
                return
            idx[0] += 1
        s, e = chunks[i]
        time.sleep(0.5)
        data = fetch(s, e)
        with open(out, "r+b") as fh:
            fh.seek(s)
            fh.write(data)
        with lock:
            done[0] += len(data)
            print(f"{done[0]*100//max(1, end_total-start):3d}% +{len(data)}", flush=True)
        time.sleep(0.2)


ts = [threading.Thread(target=worker, daemon=True) for _ in range(THREADS)]
for t in ts:
    t.start()
for t in ts:
    t.join()

sz = os.path.getsize(out)
print("size", sz, "expected", total_expected)
if total_expected is not None and sz != total_expected:
    raise SystemExit("size mismatch")
h = hashlib.sha256()
with open(out, "rb") as f:
    while True:
        b = f.read(1 << 20)
        if not b:
            break
        h.update(b)
print("sha256", h.hexdigest())
if h.hexdigest() != sha:
    raise SystemExit("sha mismatch")
print("OK")
