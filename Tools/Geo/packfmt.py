"""The tile file format, writer and reader. The C++ reader is CityPack.h; keep the two in step.

File: "PWCT", u16 version, u8 codec (0 stored, 2 raw deflate), u8 0, i16 col, i16 row, u32 revision,
u32 raw size, u32 stored size, u64 FNV-1a of the raw payload; then the stored bytes. Little-endian.
Payload: uv = LEB128 unsigned, sv = zigzag. Points are tile-local centimetres, x east, y south, from the
tile's north-west corner, delta coded; the running point restarts at 0,0 for each feature.
"""
import struct, zlib

VERSION = 1
HEAD = struct.Struct("<4sHBBhhIIIQ")
CODEC_STORED, CODEC_DEFLATE = 0, 2

BUILDING_TYPES = ["unknown", "house", "flats", "hut", "commercial", "works", "civic", "worship", "roof", "construction"]
HEIGHT_RULES = ["osm_height", "osm_floors", "raster", "default", "hand_list"]
ROAD_CLASSES = ["motorway", "trunk", "primary", "secondary", "tertiary", "motorway_link", "trunk_link", "primary_link",
                "secondary_link", "tertiary_link", "unclassified", "residential", "living_street", "service", "road",
                "pedestrian", "track", "cycleway", "footway", "path", "steps"]
RAIL_CLASSES = ["rail", "tram", "subway", "light_rail", "narrow_gauge", "construction", "disused", "abandoned"]
WATER_KINDS = ["river", "canal", "lake", "pond"]
WATERWAY_CLASSES = ["river", "canal", "stream", "drain", "ditch"]
LAND_KINDS = ["closed", "park", "pitch", "grass", "scrub", "wood", "farm", "wetland", "mud", "cemetery", "industrial",
              "railway", "construction", "commercial", "residential", "paved"]
POINT_KINDS = ["suburb", "neighbourhood", "quarter", "village", "town", "locality", "city", "hamlet", "ghat", "bus_stop",
               "signals", "lamp", "station", "metro_station", "tram_stop", "metro_entrance", "ferry", "tree"]
B_GOOGLE, B_SPLIT, B_TALL_UNKNOWN = 1, 2, 4
R_ONEWAY, R_BRIDGE, R_TUNNEL, R_PRIVATE, R_PASSAGE, R_ISLAND, R_FOOT, R_TIGHT = 1, 2, 4, 8, 16, 32, 64, 128
L_BRIDGE, L_TUNNEL, L_YARD, L_IN_WATER_AREA = 1, 2, 4, 8


def fnv1a(data):
    h = 0xcbf29ce484222325
    for b in data:
        h = ((h ^ b) * 0x100000001b3) & 0xffffffffffffffff
    return h


class Out:
    def __init__(self):
        self.b = bytearray()

    def uv(self, v):
        v = int(v)
        assert v >= 0, v
        while v > 127:
            self.b.append(v & 127 | 128)
            v >>= 7
        self.b.append(v)

    def sv(self, v):
        v = int(v)
        self.uv(v << 1 if v >= 0 else (-v << 1) - 1)

    def u8(self, v):
        self.b.append(int(v))

    def text(self, s):
        s = s.encode("utf-8")
        self.uv(len(s))
        self.b += s

    def points(self, pts):
        px = py = 0
        self.uv(len(pts))
        for x, y in pts:
            self.sv(x - px)
            self.sv(y - py)
            px, py = int(x), int(y)

    def rings(self, rings):
        self.uv(len(rings))
        for r in rings:
            self.points(r)


class In:
    def __init__(self, b):
        self.b, self.p = b, 0

    def u8(self):
        self.p += 1
        return self.b[self.p - 1]

    def uv(self):
        v = s = 0
        while True:
            c = self.u8()
            v |= (c & 127) << s
            if c < 128:
                return v
            s += 7

    def sv(self):
        v = self.uv()
        return v >> 1 if v & 1 == 0 else -((v + 1) >> 1)

    def text(self):
        n = self.uv()
        self.p += n
        return self.b[self.p - n:self.p].decode("utf-8")

    def points(self):
        out, x, y = [], 0, 0
        for _ in range(self.uv()):
            x += self.sv()
            y += self.sv()
            out.append((x, y))
        return out

    def rings(self):
        return [self.points() for _ in range(self.uv())]


def encode(t):
    """t: dict as decode() returns."""
    o = Out()
    o.uv(len(t["names"]))
    for en, bn in t["names"]:
        o.text(en)
        o.text(bn)
    o.uv(len(t["buildings"]))
    for b in t["buildings"]:
        o.b += bytes.fromhex(b["hash"])
        o.sv(b["home"][0] - t["col"])
        o.sv(b["home"][1] - t["row"])
        o.u8(b["type"])
        o.u8(b["rule"])
        o.u8(b["flags"])
        o.uv(b["height"])
        o.uv(b["min"])
        o.uv(b["floors"])
        o.rings(b["rings"])
    o.uv(len(t["nodes"]))
    px = py = 0
    for x, y, key in t["nodes"]:
        o.sv(x - px)
        o.sv(y - py)
        px, py = x, y
        o.uv(key)                                       # 0 inside the tile, else the shared border key
    o.uv(len(t["edges"]))
    for e in t["edges"]:
        o.uv(e["way"])
        o.uv(e["a"])
        o.uv(e["b"])
        o.u8(e["class"])
        o.u8(e["flags"])
        o.sv(e["layer"])
        o.uv(e["width"])
        o.uv(e["lanes"])
        o.uv(e["name"])
        o.points(e["inner"])
    for key in ("rails", "waterways"):
        o.uv(len(t[key]))
        for e in t[key]:
            o.u8(e["class"])
            o.u8(e["flags"])
            o.sv(e["layer"])
            o.uv(e["name"])
            o.points(e["pts"])
    for key in ("water", "land"):
        o.uv(len(t[key]))
        for e in t[key]:
            o.u8(e["kind"])
            o.uv(e["name"])
            o.rings(e["rings"])
    o.uv(len(t["points"]))
    for kind, x, y, name in t["points"]:
        o.u8(kind)
        o.sv(x)
        o.sv(y)
        o.uv(name)
    o.uv(len(t["trees"]))
    px = py = 0
    for x, y, h in t["trees"]:
        o.sv(x - px)
        o.sv(y - py)
        o.u8(min(255, h))                               # decimetres
        px, py = x, y
    o.uv(len(t["ground"]))
    prev = 0
    for z in t["ground"]:
        o.sv(z - prev)
        prev = z
    o.uv(len(t["cover"]))
    o.b += bytes(t["cover"])
    raw = bytes(o.b)
    z = zlib.compressobj(9, zlib.DEFLATED, -15, 9)
    stored = z.compress(raw) + z.flush()
    codec = CODEC_DEFLATE
    if len(stored) >= len(raw):
        stored, codec = raw, CODEC_STORED
    return HEAD.pack(b"PWCT", VERSION, codec, 0, t["col"], t["row"], t["revision"], len(raw), len(stored), fnv1a(raw)) + stored


def decode(data):
    magic, version, codec, _, col, row, revision, raw_size, stored_size, check = HEAD.unpack_from(data)
    assert magic == b"PWCT" and version == VERSION and len(data) == HEAD.size + stored_size
    raw = data[HEAD.size:]
    if codec == CODEC_DEFLATE:
        raw = zlib.decompress(raw, -15)
    assert len(raw) == raw_size and fnv1a(raw) == check
    i = In(raw)
    t = dict(col=col, row=row, revision=revision)
    t["names"] = [(i.text(), i.text()) for _ in range(i.uv())]
    t["buildings"] = []
    for _ in range(i.uv()):
        h = raw[i.p:i.p + 6].hex()
        i.p += 6
        t["buildings"].append(dict(hash=h, home=(col + i.sv(), row + i.sv()), type=i.u8(), rule=i.u8(), flags=i.u8(),
                                   height=i.uv(), min=i.uv(), floors=i.uv(), rings=i.rings()))
    t["nodes"] = []
    x = y = 0
    for _ in range(i.uv()):
        x += i.sv()
        y += i.sv()
        t["nodes"].append((x, y, i.uv()))
    t["edges"] = [dict(way=i.uv(), a=i.uv(), b=i.uv(), **{"class": i.u8()}, flags=i.u8(), layer=i.sv(), width=i.uv(),
                       lanes=i.uv(), name=i.uv(), inner=i.points()) for _ in range(i.uv())]
    for key in ("rails", "waterways"):
        t[key] = [dict(**{"class": i.u8()}, flags=i.u8(), layer=i.sv(), name=i.uv(), pts=i.points()) for _ in range(i.uv())]
    for key in ("water", "land"):
        t[key] = [dict(kind=i.u8(), name=i.uv(), rings=i.rings()) for _ in range(i.uv())]
    t["points"] = [(i.u8(), i.sv(), i.sv(), i.uv()) for _ in range(i.uv())]
    t["trees"] = []
    x = y = 0
    for _ in range(i.uv()):
        x += i.sv()
        y += i.sv()
        t["trees"].append((x, y, i.u8()))
    t["ground"] = []
    z = 0
    for _ in range(i.uv()):
        z += i.sv()
        t["ground"].append(z)
    n = i.uv()
    t["cover"] = list(raw[i.p:i.p + n])
    i.p += n
    assert i.p == len(raw)
    return t
