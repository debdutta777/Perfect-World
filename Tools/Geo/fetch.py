"""Step 1, fetch. Downloads exactly the files in sources.json, nothing else.

  python -I fetch.py [--dest D:/PWWork/geo/src] [--layers osm,buildings] [--verify]

Resumes a .part file with an HTTP range request, checks size, the server's MD5 when it states one,
and the SHA-256 in sources.lock.json when the file was fetched before. A file gets its real name
only when complete and checked. Safe to kill at any time and to run again.
"""
import argparse, base64, hashlib, json, os, pathlib, sys, threading, time, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
LOCK = HERE / "sources.lock.json"
AGENT = {"User-Agent": "geo-fetch/1.0"}
CHUNK = 1 << 20
guard = threading.Lock()


def log(*a):
    with guard:
        print(time.strftime("%H:%M:%S"), *a, flush=True)


def write_atomic(path, text):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def load_lock():
    return json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {}


def hashes(path):
    s, m = hashlib.sha256(), hashlib.md5()
    with open(path, "rb") as f:
        while b := f.read(CHUNK * 4):
            s.update(b)
            m.update(b)
    return s.hexdigest(), m.hexdigest()


def server_facts(url):
    req = urllib.request.Request(url, headers=AGENT, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as r:
        h = r.headers
        md5 = None
        for v in h.get_all("x-goog-hash") or []:
            for part in v.split(","):
                part = part.strip()
                if part.startswith("md5="):
                    md5 = base64.b64decode(part[4:]).hex()
        etag = (h.get("ETag") or "").strip('"')
        if md5 is None and "amazonaws.com" in url and len(etag) == 32:
            md5 = etag  # single-part S3 upload: the tag is the MD5
        return int(h["Content-Length"]), md5


def fetch(entry, dest):
    final = dest / entry["path"]
    key = entry["path"]
    pinned = load_lock().get(key)
    if final.exists() and pinned and final.stat().st_size == pinned["bytes"]:
        return
    size, md5 = server_facts(entry["url"])
    for want in (entry["bytes"], pinned and pinned["bytes"]):
        if want and want != size:
            raise RuntimeError(f"{key}: server has {size} bytes, expected {want}")
    part = final.with_name(final.name + ".part")
    part.parent.mkdir(parents=True, exist_ok=True)
    if final.exists():
        os.replace(final, part)
    have = part.stat().st_size if part.exists() else 0
    # The last megabyte may be zeros after a power-off, so it is fetched again.
    have = max(0, min(have, size) - CHUNK) if have != size else have
    if have < size:
        log(key, "from", have, "of", size)
        req = urllib.request.Request(entry["url"], headers={**AGENT, "Range": f"bytes={have}-"})
        with urllib.request.urlopen(req, timeout=60) as r, open(part, "r+b" if part.exists() else "wb") as f:
            if have and r.status != 206:
                have = 0
            f.seek(have)
            f.truncate()
            mark = time.time()
            while b := r.read(CHUNK):
                f.write(b)
                have += len(b)
                if time.time() - mark > 30:
                    mark = time.time()
                    os.fsync(f.fileno())
                    log(key, f"{100 * have / size:.0f}%")
            f.flush()
            os.fsync(f.fileno())
    if part.stat().st_size != size:
        raise RuntimeError(f"{key}: incomplete")
    sha, got = hashes(part)
    if (md5 and got != md5) or (pinned and pinned["sha256"] != sha):
        part.unlink()
        raise RuntimeError(f"{key}: hash mismatch, partial file deleted")
    os.replace(part, final)
    with guard:
        lock = load_lock()
        lock[key] = {"bytes": size, "sha256": sha, "serverMd5": md5}
        write_atomic(LOCK, json.dumps(dict(sorted(lock.items())), indent=1) + "\n")
    log("DONE", key, sha[:16], "server md5 matched" if md5 else "no server md5")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dest", default="D:/PWWork/geo/src")
    p.add_argument("--layers", default="")
    p.add_argument("--verify", action="store_true", help="re-hash files on disk, no network")
    a = p.parse_args()
    dest = pathlib.Path(a.dest)
    files = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))["files"]
    if a.layers:
        files = [f for f in files if f["layer"] in a.layers.split(",")]
    if a.verify:
        lock, bad = load_lock(), 0
        for e in files:
            path = dest / e["path"]
            ok = path.exists() and e["path"] in lock and hashes(path)[0] == lock[e["path"]]["sha256"]
            bad += not ok
            log("ok" if ok else "MISSING OR WRONG", e["path"])
        return 1 if bad else 0
    todo, failed = list(files), []

    def worker():
        while True:
            with guard:
                if not todo:
                    return
                e = todo.pop(0)
            for attempt in range(8):
                try:
                    fetch(e, dest)
                    break
                except Exception as err:
                    log("retry", attempt + 1, e["path"], repr(err))
                    time.sleep(min(60, 5 * 2 ** attempt))
            else:
                failed.append(e["path"])

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        while t.is_alive():
            t.join(1)
    log("ALL DONE" if not failed else f"FAILED {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
