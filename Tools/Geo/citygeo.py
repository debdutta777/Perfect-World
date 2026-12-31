"""Shared constants and helpers of the Kolkata map pipeline (Docs/KOLKATA_CITY_PLAN.md sections 2-4).

FRAME CONSTANTS. The same numbers are defined once for C++: projection and game origin in
Source/PerfectWorldCore/Public/CityFrame.h, the tile grid in CityPack.h. test_geo.py fails if they ever differ.
"""
import hashlib, json, math, os, pathlib

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
ROOT = pathlib.Path("D:/PWWork/geo")
SRC, WORK, PICTURES = ROOT / "src", ROOT / "work", ROOT / "pictures"
RELEASE = ROOT / "release"      # the four released inputs, name-stripped, all the pack needs
PACK = ROOT / "pack"
KOLKATA_GEO = REPO / "KolkataGeo"

# Section 2: the rectangle.
SOUTH, WEST, NORTH, EAST = 22.43, 88.22, 22.68, 88.52
MARGIN_M = 500.0
# Section 3: projection and game origin.
PROJ = "+proj=tmerc +lat_0=22.555 +lon_0=88.37 +k=1 +x_0=0 +y_0=0 +ellps=WGS84 +units=m"
ORIGIN_E, ORIGIN_N = -65, 6164            # provisional, frozen in Stage 1
# Section 4.2 step 8: the tile grid, centred on the projection centre.
TILE_M, COLS, ROWS = 512, 61, 55
GRID_WEST_E = -COLS * TILE_M // 2         # -15616
GRID_NORTH_N = ROWS * TILE_M // 2         # 14080
TILE_CM = TILE_M * 100
PACK_REVISION = 1
# Four tiles at the canal mouth: Chitpur lock, canal, river bank, Nabapara parcel, Canal Works Gate.
FIRST_TILES = [(29, 15), (30, 15), (29, 16), (30, 16)]

_tf = _ti = None


def to_en(lon, lat):
    """WGS84 degrees to projection metres (east, north). Arrays or numbers."""
    global _tf
    if _tf is None:
        import pyproj
        _tf = pyproj.Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
    return _tf.transform(lon, lat)


def to_lonlat(e, n):
    global _ti
    if _ti is None:
        import pyproj
        _ti = pyproj.Transformer.from_crs(PROJ, "EPSG:4326", always_xy=True)
    return _ti.transform(e, n)


# Working coordinates: integer centimetres from the grid's north-west corner, x east, y SOUTH.
# This is the game's compass rule, so tile-local pack coordinates only need a shift, never a flip.
def en_to_grid(e, n):
    return (e - GRID_WEST_E) * 100.0, (GRID_NORTH_N - n) * 100.0


def grid_to_en(x, y):
    return x / 100.0 + GRID_WEST_E, GRID_NORTH_N - y / 100.0


def tile_of(x, y):
    return int(x // TILE_CM), int(y // TILE_CM)


def tile_name(col, row):
    return f"t{col:02d}_{row:02d}"


def parse_tiles(text):
    if text in ("", "first"):
        return list(FIRST_TILES)
    if text == "all":
        return [(c, r) for r in range(ROWS) for c in range(COLS)]
    return [tuple(int(v) for v in t.strip("t").split("_")) for t in text.split(",")]


def replace_atomic(path, data):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    if isinstance(data, str):
        data = data.encode("utf-8")
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


class LinesOut:
    """A zstd text file with one JSON record per line; same records, same bytes. Renamed when closed."""

    def __init__(self, path, level=12):
        import zstandard
        self.path = pathlib.Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.tmp = self.path.with_name(self.path.name + ".tmp")
        self.raw = open(self.tmp, "wb")
        self.z = zstandard.ZstdCompressor(level=level, write_checksum=True).stream_writer(self.raw, closefd=False)

    def write(self, obj):
        self.z.write((dump(obj) + "\n").encode("utf-8"))

    def __enter__(self):
        return self

    def __exit__(self, kind, *_):
        self.z.close()
        self.raw.flush()
        os.fsync(self.raw.fileno())
        self.raw.close()
        if kind is None:
            os.replace(self.tmp, self.path)


def read_lines(path):
    import io, zstandard
    with open(path, "rb") as f:
        for line in io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f), encoding="utf-8"):
            yield json.loads(line)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def cache_for(folder, script, *inputs):
    """Folder for resumable parts. It is emptied when an input file or the code changed, so old and new parts never mix."""
    code = [pathlib.Path(script).resolve(), HERE / "shapes.py", HERE / "citygeo.py"]
    stamp = dump({p.name: sha256(p) for p in (*code, *inputs)})
    folder.mkdir(parents=True, exist_ok=True)
    note = folder / "made_from.txt"
    if not note.exists() or note.read_text(encoding="utf-8") != stamp:
        for old in folder.glob("*.json"):
            old.unlink()
        replace_atomic(note, stamp)
    return folder


def stable_hash(text):
    """48 bits, 12 hex digits: the last part of a building ID."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


# ---- picture-independent geometry helpers -------------------------------------------------------
def rect_en(margin=0.0):
    """Bounding box in projection metres that covers the lat/lon rectangle."""
    xs, ys = [], []
    for lat in (SOUTH, (SOUTH + NORTH) / 2, NORTH):
        for lon in (WEST, (WEST + EAST) / 2, EAST):
            e, n = to_en(lon, lat)
            xs.append(e)
            ys.append(n)
    return min(xs) - margin, min(ys) - margin, max(xs) + margin, max(ys) + margin


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])
