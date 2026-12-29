"""Reads the binary FBX files that Blender writes, without Blender, Unreal or any package. Plain Python 3.

Only what the import check needs: scene axes and unit, the one model's transform, points, triangles, normals, UV sets and slots.
`Fbx.linear()` is the matrix that Unreal's FBX importer applies to a point, so that sizes and handedness can be checked
before the editor is started (engine source: FbxMainImport.cpp ConvertScene, FbxUtilsImport.cpp ConvertPos)."""
import array
import math
import struct
import zlib

ARRAYS = {b"f": ("f", 4), b"d": ("d", 8), b"i": ("i", 4), b"l": ("q", 8), b"b": ("b", 1)}
SCALARS = {b"Y": ("<h", 2), b"C": ("<b", 1), b"I": ("<i", 4), b"F": ("<f", 4), b"D": ("<d", 8), b"L": ("<q", 8)}


class Node:
    __slots__ = ("name", "props", "kids")

    def __init__(self, name, props, kids):
        self.name, self.props, self.kids = name, props, kids

    def all(self, name):
        return [k for k in self.kids if k.name == name]

    def one(self, name):
        found = self.all(name)
        return found[0] if found else None

    def value(self, name, default=None):
        kid = self.one(name)
        return kid.props[0] if kid and kid.props else default


def _prop(data, at):
    kind = data[at:at + 1]
    at += 1
    if kind in SCALARS:
        fmt, size = SCALARS[kind]
        return struct.unpack_from(fmt, data, at)[0], at + size
    if kind in ARRAYS:
        code, _size = ARRAYS[kind]
        count, packed, length = struct.unpack_from("<III", data, at)
        at += 12
        raw = data[at:at + length] if packed else data[at:at + count * _size]
        out = array.array(code)
        out.frombytes(zlib.decompress(raw) if packed else raw)
        if len(out) != count:
            raise ValueError(f"array holds {len(out)} values, header says {count}")
        return out, at + (length if packed else count * _size)
    if kind in (b"S", b"R"):
        length = struct.unpack_from("<I", data, at)[0]
        raw = data[at + 4:at + 4 + length]
        return (raw.decode("utf-8", "replace") if kind == b"S" else raw), at + 4 + length
    raise ValueError(f"unknown FBX property type {kind!r}")


def _nodes(data, at, end, wide):
    head, blank = ("<QQQB", 25) if wide else ("<IIIB", 13)
    out = []
    while at < end:
        stop, count, _length, name_length = struct.unpack_from(head, data, at)
        if stop == 0:
            return out, at + blank
        if stop > len(data):
            raise ValueError("a node ends after the end of the file: truncated")
        at += blank
        name = data[at:at + name_length].decode("ascii")
        at += name_length
        props = []
        for _ in range(count):
            value, at = _prop(data, at)
            props.append(value)
        kids = _nodes(data, at, stop, wide)[0] if at < stop else []
        out.append(Node(name, props, kids))
        at = stop
    return out, at


def _settings(node):
    """Properties70 -> {name: value or tuple}."""
    out = {}
    block = node.one("Properties70") if node else None
    for p in block.all("P") if block else []:
        values = p.props[4:]
        out[p.props[0]] = values[0] if len(values) == 1 else tuple(values)
    return out


def _euler(deg):
    """FBX XYZ order: X first, then Y, then Z. Rows of a matrix acting on column vectors."""
    (a, b, c) = (math.radians(v) for v in deg)
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return [[cc * cb, cc * sb * sa - sc * ca, cc * sb * ca + sc * sa],
            [sc * cb, sc * sb * sa + cc * ca, sc * sb * ca - cc * sa],
            [-sb, cb * sa, cb * ca]]


def times(m, n):
    return [[sum(m[r][k] * n[k][c] for k in range(3)) for c in range(3)] for r in range(3)]


class Fbx:
    def __init__(self, path):
        with open(path, "rb") as handle:
            data = handle.read()
        if not data.startswith(b"Kaydara FBX Binary"):
            raise ValueError("not a binary FBX file")
        self.version = struct.unpack_from("<I", data, 23)[0]
        top = Node("", [], _nodes(data, 27, len(data), self.version >= 7500)[0])
        self.world = _settings(top.one("GlobalSettings"))
        objects = top.one("Objects")
        if objects is None:
            raise ValueError("no Objects block")
        self.geometries = [g for g in objects.all("Geometry") if g.props[2] == "Mesh"]
        self.models = [m for m in objects.all("Model") if m.props[2] == "Mesh"]
        self.other_models = [m for m in objects.all("Model") if m.props[2] != "Mesh"]
        links = [c.props[1:3] for c in top.one("Connections").all("C") if c.props[0] == "OO"]
        names = {m.props[0]: m.props[1].split("\0")[0] for m in objects.all("Material")}
        ids = {m.props[0] for m in self.models}
        self.slots = [names[a] for a, b in links if b in ids and a in names]  # the order of the connections is the slot order
        if len(self.geometries) != 1 or len(self.models) != 1:
            return
        geometry = self.geometries[0]
        self.name = self.models[0].props[1].split("\0")[0]
        move = _settings(self.models[0])
        self.scaling, self.rotation, self.translation = (move.get("Lcl Scaling", (1.0, 1.0, 1.0)), move.get("Lcl Rotation", (0.0, 0.0, 0.0)),
                                                         move.get("Lcl Translation", (0.0, 0.0, 0.0)))
        self.points = geometry.value("Vertices")
        self.corners = geometry.value("PolygonVertexIndex")
        self.faces = sum(1 for i in self.corners if i < 0)
        self.triangles = len(self.corners) - 2 * self.faces
        materials = geometry.one("LayerElementMaterial")
        self.face_slots = materials.value("Materials") if materials else array.array("i", [0])
        normals = geometry.one("LayerElementNormal")
        self.normals = normals.value("Normals") if normals else None
        self.normal_mapping = (normals.value("MappingInformationType"), normals.value("ReferenceInformationType")) if normals else None
        self.uv_sets = [u.value("Name") for u in geometry.all("LayerElementUV")]
        self.uvs = [u.value("UV") for u in geometry.all("LayerElementUV")]
        self.uv_index = [u.value("UVIndex") for u in geometry.all("LayerElementUV")]

    def uv_density(self, wanted, samples=300):
        """{slot number: (median of UV length per metre, share of faces with no UV area)} from evenly spread faces. UV0 should be in
        metres, so the median should be near 1."""
        if not self.uvs or self.uv_index[0] is None:
            return {slot: (0.0, 1.0) for slot in wanted}
        uv, index, points, corners = self.uvs[0], self.uv_index[0], self.points, self.corners
        starts, at = {slot: [] for slot in wanted}, 0
        one = len(self.face_slots) == 1
        face = 0
        for i, corner in enumerate(corners):
            if corner < 0:
                slot = self.face_slots[0 if one else face]
                if slot in starts:
                    starts[slot].append(at)
                at, face = i + 1, face + 1
        out = {}
        for slot, all_faces in starts.items():
            ratios, empty, chosen = [], 0, all_faces[::max(1, len(all_faces) // samples)]
            for at in chosen:
                a, b, c = (corners[at + k] if corners[at + k] >= 0 else ~corners[at + k] for k in range(3))
                u = [points[3 * b + k] - points[3 * a + k] for k in range(3)]
                v = [points[3 * c + k] - points[3 * a + k] for k in range(3)]
                area = math.sqrt((u[1] * v[2] - u[2] * v[1]) ** 2 + (u[2] * v[0] - u[0] * v[2]) ** 2 + (u[0] * v[1] - u[1] * v[0]) ** 2)
                i, j, k = index[at], index[at + 1], index[at + 2]
                flat = abs((uv[2 * j] - uv[2 * i]) * (uv[2 * k + 1] - uv[2 * i + 1]) - (uv[2 * k] - uv[2 * i]) * (uv[2 * j + 1] - uv[2 * i + 1]))
                if area > 1e-10:
                    ratios.append(math.sqrt(flat / area))
                    empty += flat < 1e-6 * area
            if ratios:
                out[slot] = (sorted(ratios)[len(ratios) // 2] * (100.0 / float(self.world.get("UnitScaleFactor", 100.0))), empty / len(ratios))
        return out

    def seams(self, wanted, heading, tilt, flat=0.2, radius=0.10, bend=35.0):
        """{slot number: metres of seam} on round walls. The wall material rounds the heading and tilt of a face to steps (radians), so
        its texture jumps where two faces of one bent surface fall on different steps. Counted: shared edges with less than `bend`
        degrees between the faces and a radius over `radius` metres, so that corners and small bevels do not count."""
        m, one, wanted = self.linear(), len(self.face_slots) == 1, set(wanted)
        points = [[(r[0] * x + r[1] * y + r[2] * z) / 100.0 for r in m] for x, y, z in zip(*[iter(self.points)] * 3)]
        out, open_edges, ring, face = {}, {}, [], 0
        for corner in self.corners:
            ring.append(corner if corner >= 0 else ~corner)
            if corner >= 0:
                continue
            slot = self.face_slots[0 if one else face]
            face, corners, ring = face + 1, ring, []
            if slot not in wanted:
                continue
            p, n = [points[i] for i in corners], [0.0, 0.0, 0.0]
            for a, b in zip(p, p[1:] + p[:1]):
                n[0] += a[1] * b[2] - a[2] * b[1]
                n[1] += a[2] * b[0] - a[0] * b[2]
                n[2] += a[0] * b[1] - a[1] * b[0]
            size = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
            if size < 1e-12:
                continue
            n = [-v / size for v in n]  # the Y flip turns the winding round
            level = math.hypot(n[0], n[1])
            if level < flat:
                continue
            turn = round(math.atan2(n[1], n[0]) / heading) % round(2 * math.pi / heading)
            mine = (turn, round(math.atan2(n[2], level) / tilt), n, [sum(q[k] for q in p) / len(p) for k in range(3)])
            for i, j in zip(corners, corners[1:] + corners[:1]):
                key = (slot, min(i, j), max(i, j))
                other = open_edges.pop(key, None)
                if other is None:
                    open_edges[key] = mine
                elif other[:2] != mine[:2]:
                    angle = math.acos(max(-1.0, min(1.0, sum(a * b for a, b in zip(n, other[2])))))
                    along, start = [points[j][k] - points[i][k] for k in range(3)], points[i]
                    length = math.hypot(*along)
                    # Width of the narrower face, square to the edge: a thin bevel beside a wide wall is not a round wall.
                    width = 2.0 * min(math.hypot(*(d[k - 2] * along[k - 1] - d[k - 1] * along[k - 2] for k in range(3)))
                                      for d in ([c[k] - start[k] for k in range(3)] for c in (mine[3], other[3]))) / max(length, 1e-9)
                    if angle < math.radians(bend) and width > radius * angle:
                        out[slot] = out.get(slot, 0.0) + length
        return out

    # ------------------------------------------------ what Unreal does to a point
    def axis_matrix(self):
        """FBX file axes -> Unreal's import axes (right-handed, Z up, front -Y), as ConvertScene does with convert_scene=True,
        force_front_x_axis=False. Built from the axes the file declares, not assumed."""
        def axis(kind):
            row = [0.0, 0.0, 0.0]
            row[int(self.world[kind + "Axis"])] = float(self.world[kind + "AxisSign"])
            return row
        # A file coordinate along its own right / up / front axis becomes +X / +Z / -Y.
        right, up, front = axis("Coord"), axis("Up"), axis("Front")
        return [right, [-v for v in front], up]

    def linear(self):
        """Mesh space -> Unreal centimetres, 3 x 3: the model's own scale and turn, the unit of the file (UnitScaleFactor is the
        centimetres in one file unit; the importer applies it only with convert_scene_unit=True), and the Y flip."""
        unit = float(self.world.get("UnitScaleFactor", 1.0))
        s = [v * unit for v in self.scaling]
        turn = _euler(self.rotation)
        local = [[turn[r][c] * s[c] for c in range(3)] for r in range(3)]
        m = times(self.axis_matrix(), local)
        return [m[0], [-v for v in m[1]], m[2]]  # ConvertPos: Y flips, right-handed becomes left-handed

    def unreal_bounds(self):
        m, p = self.linear(), self.points
        x, y, z = p[0::3], p[1::3], p[2::3]
        low, high = [], []
        for row in m:
            big = [i for i in range(3) if abs(row[i]) > 1e-9 * max(map(abs, row))]
            if len(big) == 1:  # an axis swap: fast path
                values = (x, y, z)[big[0]]
                ends = (min(values) * row[big[0]], max(values) * row[big[0]])
                low.append(min(ends)); high.append(max(ends))
            else:
                values = [row[0] * a + row[1] * b + row[2] * c for a, b, c in zip(x, y, z)]
                low.append(min(values)); high.append(max(values))
        return low, high


def determinant(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
