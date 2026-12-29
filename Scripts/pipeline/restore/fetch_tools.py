r"""Downloads the small tools from their official sites, checks SHA-256, unpacks to D:\Tools. Safe to rerun."""
import concurrent.futures as cf, hashlib, json, os, shutil, sys, urllib.request, zipfile
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pw_paths.json"), encoding="utf-8") as f: CFG = json.load(f)
W, T = os.path.join(CFG["workRoot"], "restore"), CFG["toolsRoot"]
H = {"User-Agent": "generic-client/1.0"}
def read(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60)
bl = "https://download.blender.org/release/Blender5.3/"
sums = dict(reversed(l.split()) for l in read(bl + "blender-5.3.1.sha256").read().decode().splitlines() if l.strip())
JOBS = [
 ("gh", "https://github.com/cli/cli/releases/download/v2.108.0/gh_2.108.0_windows_amd64.zip", "fbf16c540c4c167fd0b55da15e52cd62ee47a36bdb54e3092583699eff301ef7", "GitHubCLI", "bin"),
 ("cmake", "https://github.com/Kitware/CMake/releases/download/v4.5.2/cmake-4.5.2-windows-x86_64.zip", "146cb18047db605762c0ac1297fc52236d6d03ac0b866a40bbd680534d96d01d", "CMake", "cmake-4.5.2-windows-x86_64"),
 ("blender", bl + "blender-5.3.1-windows-x64.zip", sums["blender-5.3.1-windows-x64.zip"], "blender", "blender-5.3.1-windows-x64")]
def job(j):
    name, url, want, dest, inner = j
    out, z = os.path.join(T, dest), os.path.join(W, name, name + ".zip")
    if os.path.isdir(out) and os.listdir(out): return f"{name}: already there"
    os.makedirs(os.path.dirname(z), exist_ok=True)
    h = hashlib.sha256()
    with read(url) as r, open(z, "wb") as f:
        while b := r.read(1 << 20): f.write(b); h.update(b)
    if h.hexdigest() != want: os.remove(z); return f"{name}: CHECKSUM MISMATCH, removed"
    x = os.path.join(W, name, "x"); shutil.rmtree(x, ignore_errors=True)
    with zipfile.ZipFile(z) as a: a.extractall(x)
    shutil.move(os.path.join(x, inner), out); shutil.rmtree(x, ignore_errors=True); os.remove(z)
    return f"{name}: ok, checksum verified -> {out}"
with cf.ThreadPoolExecutor(3) as ex:
    for f in cf.as_completed([ex.submit(job, j) for j in JOBS]):
        try: print(f.result(), flush=True)
        except Exception as e: print("FAILED", repr(e)[:200], flush=True)
