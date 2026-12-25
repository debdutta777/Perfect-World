"""Zip the packaged Windows build for a GitHub release, leaving out any Saved folder (logs, test saves)."""
import hashlib
import os
import sys
import zipfile

src, out = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(out), exist_ok=True)
count = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d != "Saved"]
        for name in files:
            path = os.path.join(root, name)
            z.write(path, os.path.join("PerfectWorld", os.path.relpath(path, src)))
            count += 1
h = hashlib.sha256()
with open(out, "rb") as f:
    for block in iter(lambda: f.read(1 << 20), b""):
        h.update(block)
print(f"files {count} bytes {os.path.getsize(out)} sha256 {h.hexdigest()}")
