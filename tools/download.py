#!/usr/bin/env python3
"""Small parallel HTTP range downloader for slow links.

Usage: python download.py URL OUTFILE [EXPECTED_SIZE] [EXPECTED_SHA256]
"""
import hashlib
import os
import sys
import threading
import time
import urllib.request
import urllib.error

CHUNK = 2 * 1024 * 1024
THREADS = 8
RETRIES = 8


def head_size(url):
    req = urllib.request.Request(url, method="HEAD")
    with urllib.request.urlopen(req, timeout=30) as r:
        return int(r.headers.get("Content-Length", "0"))


def fetch_chunk(url, start, end):
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
            with urllib.request.urlopen(req, timeout=120) as r:
                if r.status not in (200, 206):
                    raise RuntimeError(f"status {r.status}")
                data = r.read()
            want = end - start + 1
            if len(data) != want:
                raise RuntimeError(f"short read {len(data)} != {want}")
            return data
        except Exception as e:  # noqa
            if attempt == RETRIES - 1:
                raise
            time.sleep(min(2 ** attempt, 10))
    raise AssertionError


def main():
    url, out = sys.argv[1], sys.argv[2]
    expected = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    sha = sys.argv[4].lower() if len(sys.argv) > 4 else ""
    total = expected or head_size(url)
    if total <= 0:
        raise SystemExit("could not determine size")

    chunks = [(s, min(s + CHUNK - 1, total - 1)) for s in range(0, total, CHUNK)]
    lock = threading.Lock()
    done = [0]
    failed = []

    if os.path.exists(out) and os.path.getsize(out) == total:
        print("already complete:", out)
    else:
        with open(out, "wb") as f:
            f.truncate(total)

        def worker(i):
            s, e = chunks[i]
            try:
                data = fetch_chunk(url, s, e)
                with lock:
                    with open(out, "r+b") as fh:
                        fh.seek(s)
                        fh.write(data)
                    done[0] += len(data)
                    print(f"[{done[0] * 100 // total:3d}%] {done[0]}/{total}", flush=True)
            except Exception as ex:  # noqa
                failed.append((i, repr(ex)))
                print("FAILED chunk", i, ex, flush=True)

        threads = []
        next_idx = [0]
        idx_lock = threading.Lock()

        def runner():
            while True:
                with idx_lock:
                    i = next_idx[0]
                    if i >= len(chunks):
                        return
                    next_idx[0] += 1
                worker(i)

        for _ in range(THREADS):
            t = threading.Thread(target=runner, daemon=True)
            t.start()
            threads.append(t)
        for t in threads:
            t.join()

        if failed:
            raise SystemExit(f"{len(failed)} chunks failed: {failed[:5]}")

    if sha:
        h = hashlib.sha256()
        with open(out, "rb") as f:
            while True:
                b = f.read(1024 * 1024)
                if not b:
                    break
                h.update(b)
        got = h.hexdigest()
        print("sha256", got)
        if got != sha:
            raise SystemExit(f"SHA256 mismatch: {got} != {sha}")
    print("OK", out, os.path.getsize(out))


if __name__ == "__main__":
    main()
