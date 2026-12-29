"""Runs the per-tile steps for a whole area (areas.json) with two worker processes. Start it again after a power-off:
finished blocks are skipped, and a part is thrown away when its input or code changed.

Usage: area.py run [river_core] [--workers 2] [--ids FILE]     heights, ground, pack, publish
       --ids: start from this building-ID lock, not the small one in git. Use the lock of the last released pack after a
       map refresh, so that houses keep their IDs. It must be a copy outside PACK/<area>, which this run replaces.
       area.py bundle [river_core]     one zip with the pack, the ID lock and the four released inputs, for storage elsewhere
       area.py status [river_core]
Order: heights for the area and one ring of tiles around it (a default height is the median of houses up to 150 m away,
so a tile at the rim needs its neighbours) -> ground and trees -> release files -> tiles -> publish.
Result: PACK/<area>/ with the tiles, manifest.json, the building-ID lock, licence and credit. It stays OUT of git and
appears only when every tile is there. The four test tiles in KolkataGeo are copied from it by "area.py testset".
Tiles are worked in blocks of 4 x 4, nearest to the canal mouth first. Peak memory of every block is in the log.
"""
import collections, ctypes, json, math, os, pathlib, shutil, sys, time, zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import citygeo as g
import ground, heights, pack, shapes

BLOCK = 4


def area_tiles(name):
    a = json.loads((g.HERE / "areas.json").read_text(encoding="utf-8"))["areas"][name]
    (c0, c1), (r0, r1) = a["columns"], a["rows"]
    return [(c, r) for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]


def with_ring(tiles):
    return sorted({(c + i, r + j) for c, r in tiles for i in (-1, 0, 1) for j in (-1, 0, 1)
                   if 0 <= c + i < g.COLS and 0 <= r + j < g.ROWS})


def blocks_of(tiles):
    """Blocks of 4 x 4 tiles, the ones nearest to the first four tiles first."""
    mc = sum(c for c, r in g.FIRST_TILES) / len(g.FIRST_TILES)
    mr = sum(r for c, r in g.FIRST_TILES) / len(g.FIRST_TILES)
    out = collections.defaultdict(list)
    for c, r in tiles:
        out[c // BLOCK, r // BLOCK].append((c, r))
    return sorted(out.items(), key=lambda kv: (min(math.hypot(c - mc, r - mr) for c, r in kv[1]), kv[0]))


def peak_mb():
    """Highest memory of this process so far (Windows)."""
    class Counters(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_uint32), ("faults", ctypes.c_uint32)] + [(f"v{i}", ctypes.c_size_t) for i in range(8)]
    c = Counters()
    c.cb = ctypes.sizeof(c)
    kernel = ctypes.WinDLL("kernel32")
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    ok = kernel.K32GetProcessMemoryInfo(ctypes.c_void_p(kernel.GetCurrentProcess()), ctypes.byref(c), c.cb)
    return round(c.v0 / 2 ** 20) if ok else -1         # v0 is PeakWorkingSetSize


def work(step, tiles, folder, *more):
    """One block of one step, in its own process so that its memory goes back."""
    start = time.time()
    folder = pathlib.Path(folder)
    if step == "heights":
        heights.run(tiles, folder)
    elif step == "ground":
        ground.run(tiles, folder)
    else:
        pack_block(tiles, folder, *more)
    return round(time.time() - start), peak_mb()


def pack_block(tiles, folder, name, ids_file):
    lock = pack.load_lock(pathlib.Path(ids_file))
    known = set(lock)
    want = set(tiles)
    table = {r[0]: r for r in g.read_lines(shapes.HEIGHTS)}
    land = {tuple(r["t"]): r for r in g.read_lines(shapes.GROUND) if tuple(r["t"]) in want}
    done = {}
    for file, data, count in pack.build(tiles, table, land, pack.hand_heights(), lock):
        g.replace_atomic(folder / "tiles" / file, data)
        done[file] = pack.entry(data, count)
    g.replace_atomic(folder / f"{name}.json", g.dump({"tiles": done, "ids": {k: v for k, v in lock.items() if k not in known}}))


def run_step(step, blocks, folder, workers, extra=lambda key: ()):
    print(f"{time.strftime('%H:%M:%S')} {step}: {len(blocks)} blocks to do", flush=True)
    failed = []
    with ProcessPoolExecutor(max_workers=workers, max_tasks_per_child=1) as pool:
        jobs = {pool.submit(work, step, tiles, str(folder), *extra(key)): key for key, tiles in blocks}
        for job in as_completed(jobs):
            try:
                seconds, mb = job.result()
                print(f"{time.strftime('%H:%M:%S')} {step} block {jobs[job]} {seconds} s, peak {mb} MB", flush=True)
            except Exception as error:                 # finish the others, then stop: a rerun does only what is missing
                failed.append(jobs[job])
                print(f"{step} block {jobs[job]} FAILED {type(error).__name__}: {error}", flush=True)
    if failed:
        sys.exit(f"{step}: blocks failed: {failed}")


def missing(tiles, folder):
    return [t for t in tiles if not (folder / f"{g.tile_name(*t)}.json").exists()]


def run(name, workers, ids_file=pack.LOCK):
    assert ids_file.exists() and g.PACK / name not in ids_file.parents, "--ids needs a file outside the pack folder"
    tiles = area_tiles(name)
    for step, module, wanted, release in (("heights", heights, with_ring(tiles), shapes.HEIGHTS), ("ground", ground, tiles, shapes.GROUND)):
        folder = module.cache()                        # here and not in the workers: it may empty the folder
        run_step(step, blocks_of(missing(wanted, folder)), folder, workers)
        before = g.sha256(release) if release.exists() else ""
        module.join(folder)
        print(step, "release", "unchanged" if g.sha256(release) == before else "NEW", release.stat().st_size, "bytes", flush=True)
    inputs = [shapes.EXTRACT, shapes.GAPS, shapes.HEIGHTS, shapes.GROUND]
    folder = g.cache_for(g.WORK / f"pack_{name}", g.HERE / "pack.py", g.HERE / "packfmt.py", g.HERE / "tall_buildings.json", ids_file, *inputs)
    todo = [(key, some) for key, some in blocks_of(tiles) if not finished(folder, key, some)]
    run_step("pack", todo, folder, workers, lambda key: (part_name(key), str(ids_file)))
    publish(name, tiles, folder, inputs, ids_file)


def part_name(key):
    return f"b{key[0]:02d}_{key[1]:02d}"


def finished(folder, key, tiles):
    path = folder / f"{part_name(key)}.json"
    if not path.exists():
        return False
    done = json.loads(path.read_text(encoding="utf-8"))["tiles"]
    return set(done) == {g.tile_name(*t) + ".pwtile" for t in tiles} and all(
        (folder / "tiles" / f).exists() and g.sha256(folder / "tiles" / f) == e["sha256"] for f, e in done.items())


def publish(name, tiles, folder, inputs, ids_file):
    lock, done = pack.load_lock(ids_file), {}
    for key, some in blocks_of(tiles):
        part = json.loads((folder / f"{part_name(key)}.json").read_text(encoding="utf-8"))
        assert not set(part["tiles"]) & set(done) and not set(part["ids"]) & set(lock), "two blocks made the same thing"
        done.update(part["tiles"])
        lock.update(part["ids"])
    assert set(done) == {g.tile_name(*t) + ".pwtile" for t in tiles}
    assert len(set(lock.values())) == len(lock), "building ID given twice"
    out, tmp, old = g.PACK / name, g.PACK / (name + ".tmp"), g.PACK / (name + ".old")
    for d in (tmp, old):
        shutil.rmtree(d, ignore_errors=True)
    tmp.mkdir(parents=True)
    for file in done:
        shutil.copyfile(folder / "tiles" / file, tmp / file)
    for file in ("LICENSE", "ATTRIBUTION"):
        shutil.copyfile(g.KOLKATA_GEO / file, tmp / file)
    pack.save_lock(tmp / "building_ids.lock.jsonl", lock)
    pack.write_manifest(tmp / "manifest.json", {p.name: g.sha256(p) for p in inputs}, done, area=name,
                        buildingIdLock={"file": "building_ids.lock.jsonl", "ids": len(lock), "sha256": g.sha256(tmp / "building_ids.lock.jsonl")},
                        credit="Map data (c) OpenStreetMap contributors, Open Database License. Full text: ATTRIBUTION")
    if out.exists():
        os.replace(out, old)
    os.replace(tmp, out)
    shutil.rmtree(old, ignore_errors=True)
    print(f"{time.strftime('%H:%M:%S')} published {out}: {len(done)} tiles, {sum(e['bytes'] for e in done.values())} bytes, "
          f"{sum(e['buildings'] for e in done.values())} buildings, {len(lock)} IDs", flush=True)


def testset(name):
    """Copies the four test tiles from the finished area, so that git and the big pack never disagree. IDs may not change."""
    source, target = g.PACK / name, g.KOLKATA_GEO / "tiles"
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    files = [g.tile_name(*t) + ".pwtile" for t in g.FIRST_TILES]
    for f in files:
        assert ids(source / f) == ids(target / f), f"{f}: building IDs changed"
    for f in files:
        g.replace_atomic(target / f, (source / f).read_bytes())
    pack.write_manifest(target / "manifest.json", manifest["inputs"], {f: manifest["tiles"][f] for f in files})
    shutil.copyfile(source / "manifest.json", g.KOLKATA_GEO / "reports" / f"{name}.manifest.json")
    print("test tiles copied, IDs the same:", files)


def bundle(name):
    """Same content, same bytes: fixed names, order and dates."""
    folder, out = g.PACK / name, g.ROOT / "bundle"
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    inputs = [shapes.EXTRACT, shapes.GAPS, shapes.HEIGHTS, shapes.GROUND]
    for p in inputs:
        assert manifest["inputs"][p.name] == g.sha256(p), f"{p.name} is not the one this pack was made from"
    files = [(f"{name}/{p.name}", p) for p in sorted(folder.iterdir())] + [(f"release/{p.name}", p) for p in inputs]
    path = out / f"kolkata_{name}_{g.sha256(folder / 'manifest.json')[:12]}.zip"
    out.mkdir(exist_ok=True)
    tmp = path.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w") as z:
        for inside, p in files:
            entry = zipfile.ZipInfo(inside, (2026, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_STORED if p.suffix == ".zst" else zipfile.ZIP_DEFLATED
            z.writestr(entry, p.read_bytes(), compresslevel=9)
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
        for inside, p in files:
            assert z.read(inside) == p.read_bytes(), inside
    os.replace(tmp, path)
    g.replace_atomic(str(path) + ".sha256", f"{g.sha256(path)}  {path.name}\n")
    print("bundle", path, path.stat().st_size, "bytes", g.sha256(path))


def ids(path):
    return [(b["home"], b["hash"]) for b in pack.pf.decode(path.read_bytes())["buildings"]]


def main():
    ids_file = pathlib.Path(sys.argv[sys.argv.index("--ids") + 1]).resolve() if "--ids" in sys.argv else pack.LOCK
    words = [a for a, before in zip(sys.argv[1:], sys.argv) if not a.startswith("--") and before not in ("--workers", "--ids")]
    name = words[1] if len(words) > 1 else "river_core"
    if words[0] == "run":
        workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 2
        run(name, min(workers, 2), ids_file)
        print("area done", flush=True)
    elif words[0] == "bundle":
        bundle(name)
    elif words[0] == "testset":
        testset(name)
    else:
        tiles = area_tiles(name)
        print(name, len(tiles), "tiles;", "missing heights", len(missing(with_ring(tiles), g.WORK / "heights")), "ground", len(missing(tiles, g.WORK / "ground")),
              "packed", len(list((g.WORK / f"pack_{name}" / "tiles").glob("*.pwtile"))), "published", (g.PACK / name / "manifest.json").exists())


if __name__ == "__main__":
    main()
