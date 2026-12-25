r"""Downloads the CC0 source art the realistic look is built from. Safe to stop and run again.

    python -I Tools/Art/fetch_cc0.py --dest D:\PWWork\cc0 [--only textures models makehuman mpfb quaternius]

Every file is written to <name>.part, checked against the size and hash the source publishes, and
only then given its final name, so a power cut never leaves a file that looks finished. A file that
already matches is skipped. Nothing downloaded is ever committed: this list is what the repository
keeps, and `cc0_manifest.json` in the destination records where each file came from.

Licences: Poly Haven is CC0. The MakeHuman packs named here are the ones their own pages mark CC0
(the CC-BY packs are left out on purpose). Quaternius' two libraries are CC0. MPFB is a GPL Blender
add-on used as a tool; what it exports from CC0 assets stays CC0.
"""
import argparse
import concurrent.futures as cf
import hashlib
import html
import http.cookiejar
import json
import os
import re
import shutil
import sys
import threading
import time
import urllib.parse
import urllib.request
import zipfile

AGENT = {"User-Agent": "generic-asset-client/1.0"}

# Poly Haven texture set -> resolution. Walls and roads fill the view, so they get 4k.
TEXTURES = {
    "worn_plaster_wall": "4k", "yellow_plaster": "4k", "blue_plaster_weathered": "4k",
    "red_plaster_weathered": "4k", "peeling_painted_wall": "4k", "damaged_plaster": "4k",
    "white_plaster_rough_01": "2k", "plastered_wall_04": "2k", "worn_mossy_plasterwall": "4k",
    "plaster_brick_01": "4k", "red_brick_plaster_patch_02": "4k", "brick_wall_006": "2k",
    "concrete_wall_004": "2k", "concrete_floor_worn_001": "2k", "dirty_concrete": "2k",
    "asphalt_04": "4k", "worn_asphalt": "4k", "concrete_pavement_02": "2k", "pavement_03": "2k",
    "brown_mud_leaves_01": "2k", "dirt_floor": "2k", "corrugated_iron_02": "2k",
    "rusty_metal_shutter": "4k", "painted_metal_shutter": "4k", "rusty_painted_metal": "2k",
    "green_metal_rust": "2k", "rusty_metal_02": "2k", "metal_plate": "2k",
    "distressed_painted_planks": "2k", "wood_peeling_paint_weathered": "4k", "dark_wood": "2k",
    "kitchen_wood": "2k", "oak_veneer_01": "2k", "plywood": "2k", "dirty_tiles": "2k",
    "floor_tiles_06": "2k", "floor_pattern_01": "2k", "floor_pattern_02": "2k", "granite_tile": "2k",
    "cotton_jersey": "2k", "rough_linen": "2k", "hessian_230": "2k", "denim_fabric": "2k",
    "bark_brown_02": "2k",
}

# Poly Haven models, all at 2k.
MODELS = """SchoolChair_01 SchoolDesk_01 WoodenChair_01 WoodenTable_01 metal_office_desk drawer_cabinet
plastic_monobloc_chair_01 old_bed_frame painted_wooden_bench painted_wooden_cabinet
painted_wooden_stool metal_stool_01 metal_stool_02 wooden_bookshelf_worn ceiling_fan Television_01
television_02 wall_clock alarm_clock_01 vintage_telephone_wall_clock brass_pan_01 brass_pot_01
brass_pot_02 pot_enamel_01 tea_set_01 electric_stove vintage_electric_kettle propane_tank
wooden_bowl_01 wicker_basket_01 wicker_basket_02 wooden_bucket_01 plastic_crate_01 plastic_crate_02
plastic_crate_03 cardboard_box_01 wooden_crate_01 wooden_crate_02 barrel_03 metal_trash_can trashbag
street_lamp_01 street_lamp_02 modular_electricity_poles utility_box_01 utility_box_02 power_box_01
water_manhole_cover potted_plant_01 potted_plant_02 potted_plant_04 planter_pot_clay planter_box_01
fern_02 shrub_02 shrub_03 weed_plant_02 nettle_plant grass_medium_01 jacaranda_tree tree_small_02
island_tree_02 bananas food_apple_01 lemon yellow_onion sweet_potato food_pomegranate_01
food_lychee_01 binder_notebook book_encyclopedia_set_01 decorative_book_set_01 desk_lamp_arm_01
rollershutter_window_01 rollershutter_door large_iron_gate industrial_wall_lamp
hanging_industrial_lamp concrete_road_barrier metal_toolbox fire_hydrant ornate_war_hammer
kite_shield""".split()

MH = "https://files2.makehumancommunity.org/asset_packs/"
MAKEHUMAN = [MH + "makehuman_system_assets/makehuman_system_assets_cc0.zip"] + [
    f"{MH}{p}/{p}_cc0.zip" for p in ("skins01", "skins02", "hair01", "shirts01", "pants01", "shoes01",
                                     "suits01", "eyebrows01", "eyelashes01")]

MPFB_SHA = "c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad"
MPFB = f"https://extensions.blender.org/download/sha256:{MPFB_SHA}/add-on-mpfb-v2.0.18.zip"

QUATERNIUS = {"universal-animation-library": "Universal Animation Library[Standard].zip",
              "universal-animation-library-2": "Universal Animation Library 2[Standard].zip"}

LOCK = threading.Lock()
DONE = {"files": 0, "bytes": 0, "skipped": 0}
RECORDS, FAILED = {}, []


def digest(path, kind):
    h = hashlib.new(kind)
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def good(path, size, want):
    if not os.path.isfile(path) or (size and os.path.getsize(path) != size):
        return False
    return not want or digest(path, want[0]) == want[1]


def fetch(url, path, size=0, want=None, opener=None, licence="CC0-1.0"):
    """Downloads one file, resuming a partial one. `want` is ("md5", hex) or ("sha256", hex)."""
    name = os.path.basename(path)
    if good(path, size, want):
        with LOCK:
            DONE["skipped"] += 1
            RECORDS[path] = dict(url=url, bytes=os.path.getsize(path), hash=want, licence=licence)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    part, error = path + ".part", None
    for attempt in range(5):
        try:
            have = os.path.getsize(part) if os.path.exists(part) else 0
            if size and have >= size:  # finished or oversized, but the hash decides below
                have = 0
                os.remove(part)
            head = dict(AGENT, **({"Range": f"bytes={have}-"} if have else {}))
            with (opener or urllib.request.build_opener()).open(
                    urllib.request.Request(url, headers=head), timeout=60) as r:
                mode = "ab" if have and r.status == 206 else "wb"
                with open(part, mode) as f:
                    for block in iter(lambda: r.read(1 << 18), b""):
                        f.write(block)
            if not good(part, size, want):
                got = os.path.getsize(part)
                os.remove(part)
                raise IOError(f"size or hash differs ({got} bytes, expected {size or 'any'})")
            os.replace(part, path)
            with LOCK:
                DONE["files"] += 1
                DONE["bytes"] += os.path.getsize(path)
                RECORDS[path] = dict(url=url, bytes=os.path.getsize(path), hash=want, licence=licence)
            return
        except Exception as e:  # network trouble: wait a little and carry on from the partial file
            error = e
            time.sleep(1 + 2 * attempt)
    with LOCK:
        FAILED.append(f"{name}: {error!r}"[:200])


def fetch_split(url, path, size, parts=10):
    """For a server that slows each connection: one file at a time in ranges, each range resumable. No hash is published
    for these packs, so the archive's own checksums are tested before it gets its final name."""
    if os.path.isfile(path) and os.path.getsize(path) == size:
        with LOCK:
            DONE["skipped"] += 1
            RECORDS[path] = dict(url=url, bytes=size, hash=None, licence="CC0-1.0")
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    step = size // parts + 1
    ranges = [(i * step, min(size, (i + 1) * step) - 1) for i in range(parts)]

    def one(i):
        lo, hi = ranges[i]
        name = f"{path}.p{i}"
        for attempt in range(40):
            have = os.path.getsize(name) if os.path.exists(name) else 0
            if have >= hi - lo + 1:
                return
            try:
                head = dict(AGENT, Range=f"bytes={lo + have}-{hi}")
                with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60) as r:
                    if r.status != 206:
                        raise IOError("the server ignored the range")
                    with open(name, "ab") as f:
                        for block in iter(lambda: r.read(1 << 15), b""):
                            f.write(block)
            except Exception:
                time.sleep(2 + min(attempt, 10))
        raise IOError(f"part {i} did not finish")

    try:
        with cf.ThreadPoolExecutor(parts) as pool:
            list(pool.map(one, range(parts)))
        with open(path + ".part", "wb") as out:
            for i in range(parts):
                with open(f"{path}.p{i}", "rb") as f:
                    shutil.copyfileobj(f, out, 1 << 20)
        if os.path.getsize(path + ".part") != size:
            raise IOError("size differs")
        with zipfile.ZipFile(path + ".part") as z:
            broken = z.testzip()
        if broken:
            raise IOError(f"archive damaged at {broken}")
        os.replace(path + ".part", path)
        for i in range(parts):
            os.remove(f"{path}.p{i}")
        with LOCK:
            DONE["files"] += 1
            DONE["bytes"] += size
            RECORDS[path] = dict(url=url, bytes=size, hash=None, licence="CC0-1.0")
    except Exception as e:
        with LOCK:
            FAILED.append(f"{os.path.basename(path)}: {e!r}"[:200])


def api(asset):
    r = urllib.request.Request("https://api.polyhaven.com/files/" + asset, headers=AGENT)
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(r, timeout=30))
        except Exception:
            if attempt == 3:
                raise
            time.sleep(1 + attempt)


def texture_jobs(asset, res, dest):
    d = api(asset)
    for kind, first in (("Diffuse", "jpg"), ("nor_dx", "jpg"), ("arm", "jpg"), ("Displacement", "png")):
        have = d.get(kind, {}).get(res, {})
        entry = have.get(first) or have.get("png") or have.get("jpg")
        if entry:
            yield entry, os.path.join(dest, "textures", asset, os.path.basename(entry["url"]))
        else:
            FAILED.append(f"{asset}: the source has no {kind} at {res}")


def model_jobs(asset, dest):
    d = api(asset).get("gltf", {})
    entry = (d.get("2k") or d.get("1k") or {}).get("gltf")
    if not entry:
        FAILED.append(f"{asset}: the source has no glTF")
        return
    base = os.path.join(dest, "models", asset)
    yield entry, os.path.join(base, os.path.basename(entry["url"]))
    for rel, inc in entry.get("include", {}).items():
        target = os.path.normpath(os.path.join(base, rel))
        if not target.startswith(base + os.sep):  # never write outside the asset's own folder
            FAILED.append(f"{asset}: refused the path {rel}")
            continue
        yield inc, target


def polyhaven(dest, want_textures, want_models, pool):
    asks = []
    if want_textures:
        asks += [pool.submit(lambda a=a, r=r: list(texture_jobs(a, r, dest))) for a, r in TEXTURES.items()]
    if want_models:
        asks += [pool.submit(lambda a=a: list(model_jobs(a, dest))) for a in MODELS]
    out = []
    for ask in cf.as_completed(asks):
        try:
            out += [pool.submit(fetch, e["url"], p, e["size"], ("md5", e["md5"])) for e, p in ask.result()]
        except Exception as e:
            FAILED.append(f"catalogue: {e!r}"[:200])
    return out


def itch(slug, filename, dest):
    """The site's own free route: 'No thanks, just take me to the downloads'."""
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    base = "https://quaternius.itch.io/" + slug

    def get(url, form=None):
        data = urllib.parse.urlencode(form).encode() if form is not None else None
        return opener.open(urllib.request.Request(url, data, AGENT), timeout=40).read().decode("utf-8", "replace")

    def token(page):
        m = re.search(r'name="csrf_token"\s+value="([^"]+)"', page) or re.search(
            r'value="([^"]+)"\s+name="csrf_token"', page)
        return html.unescape(m.group(1)) if m else ""

    page = get(base)
    where = json.loads(get(base + "/download_url", {"csrf_token": token(page)}))["url"]
    page = get(where)
    for block in re.split(r'(?=<div class="upload")', page)[1:]:
        name = re.search(r'title="([^"]+)"', block)
        ident = re.search(r'data-upload_id="(\d+)"', block)
        if name and ident and html.unescape(name.group(1)) == filename:
            ans = json.loads(get(f"{base}/file/{ident.group(1)}?source=game_download", {"csrf_token": token(page)}))
            fetch(ans["url"], os.path.join(dest, slug, filename), opener=opener)
            return
    FAILED.append(f"{slug}: {filename} is not on the download page")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dest", default=r"D:\PWWork\cc0")
    ap.add_argument("--only", nargs="*", default=["textures", "models", "makehuman", "mpfb", "quaternius"])
    ap.add_argument("--jobs", type=int, default=10)
    a = ap.parse_args()
    t0, last = time.time(), 0
    with cf.ThreadPoolExecutor(8) as ask, cf.ThreadPoolExecutor(a.jobs) as pool:
        jobs = []
        if "mpfb" in a.only:
            jobs.append(pool.submit(fetch, MPFB, os.path.join(a.dest, "mpfb", "add-on-mpfb-v2.0.18.zip"),
                                    0, ("sha256", MPFB_SHA), None, "GPL-3.0 (tool)"))
        if "quaternius" in a.only:
            for s, n in QUATERNIUS.items():
                jobs.append(pool.submit(itch, s, n, os.path.join(a.dest, "quaternius")))
        if "makehuman" in a.only:
            line = cf.ThreadPoolExecutor(1)  # one pack at a time, in order of importance
            for u in MAKEHUMAN:
                size = int(urllib.request.urlopen(urllib.request.Request(u, headers=AGENT, method="HEAD"),
                                                  timeout=30).headers["Content-Length"])
                jobs.append(line.submit(fetch_split, u, os.path.join(a.dest, "makehuman", os.path.basename(u)), size))
        want = ("textures" in a.only, "models" in a.only)
        if any(want):
            jobs += ask.submit(polyhaven, os.path.join(a.dest, "polyhaven"), *want, pool).result()
        while jobs:
            finished, jobs = cf.wait(jobs, timeout=15, return_when=cf.ALL_COMPLETED)
            jobs = list(jobs)
            for f in finished:
                if f.exception():
                    FAILED.append(repr(f.exception())[:200])
            mb = DONE["bytes"] / 1e6
            print(f"{time.time() - t0:5.0f}s  {DONE['files']} new, {DONE['skipped']} already here, "
                  f"{mb:.0f} MB, {len(jobs)} left, {len(FAILED)} failed", flush=True)
    record = os.path.join(a.dest, "cc0_manifest.json")
    old = json.load(open(record, encoding="utf-8")) if os.path.exists(record) else {}
    old.update({os.path.relpath(k, a.dest).replace("\\", "/"): v for k, v in RECORDS.items()})
    with open(record, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(old.items())), f, indent=1)
    print("total recorded", len(old), "files,", round(sum(v["bytes"] for v in old.values()) / 1e6), "MB")
    for line in FAILED:
        print("FAILED", line)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
