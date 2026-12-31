"""Exports everything the Mahakaran level needs: the secretariat, the tank, the ground, the planting, and where each thing goes.

  blender -b --factory-startup --python build_mahakaran.py -- [--out D:\\PWWork\\artlab\\fbx\\mahakaran] [--only secretariat,tank,site,around,posthouse,plants,trees] [--check]

Writes SM_*.fbx with kit_mahakaran_<part>.json (the listing bake_kit.py reads) and ../landmarks/mahakaran_place_<part>.json (instances in
game axes round the secretariat's pivot: X east, Y south, centimetres, yaw as Unreal turns). ../unreal/mahakaran_level.py builds the level.
--check shoots rays from the review cameras and names every surface that is seen from behind: such a face is a hole in Unreal.
"""
import argparse
import json
import math
import os
import sys
import traceback

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import pwkit  # noqa: E402
import kit_landmark_lib as lib  # noqa: E402


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def row(ob):
    co = [v.co for v in ob.data.vertices]
    return dict(id="kit." + ".".join(ob.name[3:].split("_", 1)), asset=ob.name, tris=tris(ob.data), slots=[m.name for m in ob.data.materials],
                min_cm=[round(min(c[i] for c in co) * 100, 1) for i in range(3)], max_cm=[round(max(c[i] for c in co) * 100, 1) for i in range(3)])


def game(m):
    loc, rot, sc = m.decompose()
    e = rot.to_euler("XYZ")
    if abs(e.x) > 1e-3 or abs(e.y) > 1e-3 or min(sc) <= 0:
        raise ValueError("tilted or mirrored piece")
    return [round(loc.x * 100, 1), round(-loc.y * 100, 1), round(loc.z * 100, 1), round(-math.degrees(e.z), 2) + 0.0, *[round(s, 4) for s in sc]]


def save(path, data):
    with open(path + ".new", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, separators=(",", ":")).replace('{"id"', '\n{"id"').replace('{"asset"', '\n{"asset"') + "\n")
    os.replace(path + ".new", path)


def lamps_of(work, move):
    """The lights a Work asked for, in game axes: kind, place, aim, lumens, kelvin, cone, reach in metres, group."""
    out = []
    for l in work.lights:
        p, d = move @ Vector(l["at"]), move.to_3x3() @ Vector(l["aim"])
        out.append(dict(l, at=[round(p.x * 100), round(-p.y * 100), round(p.z * 100)], aim=[round(d.x, 3), round(-d.y, 3), round(d.z, 3)]))
    return out


def write(part, a, objects, placed, lights=()):
    for ob in objects:
        pwkit.export_fbx(ob, a.out)
    save(os.path.join(a.out, f"kit_mahakaran_{part}.json"), [row(o) for o in objects])
    save(os.path.join(HERE, "..", "landmarks", f"mahakaran_place_{part}.json"), dict(part=part, lights=list(lights), items=[dict(asset=k, at=v) for k, v in sorted(placed.items())]))
    size = {o.name: tris(o.data) for o in objects}
    print("PART", part, "meshes", len(objects), "own", sum(size.values()), "instances", sum(len(v) for v in placed.values()),
          "drawn", sum(size.get(k, 0) * len(v) for k, v in placed.items()), flush=True)


def finish(part, a, work, at=(0, 0), extra=None):
    """Sections, shared pieces and their places of one Work."""
    move = Matrix.Translation((at[0], at[1], 0))
    prefix = f"SM_landmark_{work.name}_"
    objects = [m.object(prefix + s) for s, m in work.sections.items() if m.f]
    placed = {o.name: [game(move)] for o in objects}
    pieces = {}
    for n in list(dict.fromkeys([*work.used(), *(d["art"] for d in getattr(work, "doors", []))])):  # the leaves of working doors are placed by the door actors
        m = lib.Mesh()
        lib.PARTS[n](m)
        pieces[n] = m.object(f"SM_landmarkpart_{n}")
    for n, m, _ in work.items:
        placed.setdefault("SM_landmarkpart_" + n, []).append(game(move @ m))
    write(part, a, objects + list(pieces.values()), placed, lamps_of(work, move))
    return objects, pieces


def locks(w):
    """A padlock on every door that is drawn shut, and the list of them, so that trying one is answered."""
    import kit_landmark_mahakaran_hall as hall
    w.locked = []
    for n, m, _ in list(w.items):
        if (n.startswith("doors_") and m.translation.z < 2) or (n.startswith("hall_shut_") and m.translation.z < .5):
            for turn in ((0, 180) if n.startswith("hall") else (0,)):
                t = m @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((0, -.052 if n.startswith("hall") else -.066, 1.18))
                w.items.append((hall.padlock(), t, ""))
                w.locked.append(t @ Matrix.Translation((0, -.05, 0)))


def doors_file(w, objects, a):
    """Doors that work (hinge, leaf, art) and doors that are locked (the padlock), in game axes."""
    rows = [dict(id=d["id"], at=game(d["m"]), leaf=round(d["leaf"] * 100, 2), high=round(d["high"] * 100, 1), thick=d["thick"] * 100, art="SM_landmarkpart_" + d["art"]) for d in w.doors]
    # The point one looks at must stand in free air before the door: the collision plan rounds deep porches. A door nobody can come to needs none.
    path = os.path.join(a.out, "solid_plan.json")
    walls = json.load(open(path))["building"] if os.path.exists(path) else []

    def inside(p, ring):
        return sum((c[1] > p.y) != (d[1] > p.y) and p.x < (d[0] - c[0]) * (p.y - c[1]) / (d[1] - c[1]) + c[0] for c, d in zip(ring, ring[1:] + ring[:1])) % 2 == 1

    def full(p):
        return any(inside(p, r["ring"]) and not any(inside(p, h) for h in r["holes"]) for r in walls)
    locked = []
    for m in w.locked:
        out = next((k * .05 for k in range(20) if not full((m @ Matrix.Translation((0, -k * .05, 0))).translation)), None)
        if out is not None:
            locked.append(m @ Matrix.Translation((0, -out - (.10 if out else 0), 0)))
    save(os.path.join(HERE, "..", "landmarks", "mahakaran_place_doors.json"), dict(doors=rows, locked=[game(m)[:4] for m in locked]))
    print("DOORS", [(r["id"].split("_")[-1], r["at"][:4], r["leaf"]) for r in rows], "locked", len(w.locked), "within reach", len(locked), flush=True)


def solid_works(site):
    """The models once more, not exported: secretariat, tank, site."""
    import kit_landmark_secretariat as sec
    import kit_landmark_tank as tank
    w, t = lib.Work("secretariat"), lib.Work("tank")
    sec.build(w)
    tank.build(t)
    meshes = {}
    P = site.ground(lambda name, far=False: meshes.setdefault(name, lib.Mesh(far)))
    return w, t, meshes, P


def solid_raw(a, site):
    import numpy as np
    import kit_mahakaran_solid as ks
    w, t, _, _ = solid_works(site)

    def parts(n):
        m = lib.Mesh()
        lib.PARTS[n](m)
        return m
    inside = ("hall_bench", "hall_chair", "hall_desk", "hall_table", "hall_palm", "hall_shelves", "hall_counter", "hall_flowers", "hall_lantern", "hall_padlock")
    skip = ("glass", "room_", "lamp_", "figure", "lion") + inside
    low = [i for i in w.items if i[1].translation.z < 2.6 and not i[0].startswith(skip)]
    building = ks.triangles(w.sections.values(), low, parts)
    move = Matrix.Translation((*site.TANK_AT, 0))
    tank = ks.triangles(t.sections.values(), [i for i in t.items if not i[0].startswith("lamp_glow")], parts) + np.array([*site.TANK_AT, 0])
    open_ = []
    for d in w.doors:                                             # from post to post, through the wall
        deep = {"front": (.42, .34), "court": (.42, .95), "rear": (.5, .5)}.get(d["id"].split("_")[-1], (.24, .24))
        wide = 2 * d["leaf"]
        open_.append([tuple((d["m"] @ Vector((x, y, 0)))[:2]) for x, y in ((-.02, -deep[0]), (wide + .02, -deep[0]), (wide + .02, deep[1]), (-.02, deep[1]))])
    keep = dict(shapes=w.solids, seen=len(low))
    meta = dict(bands=dict(building=(ks.LOW, ks.HIGH), tank=(.30, 1.0)), open=dict(building=open_), seeds=dict(tank=[(site.TANK_AT[0], site.TANK_AT[1])]), keep=keep)
    np.savez(os.path.join(a.out, "solid_raw.npz"), building=building, tank=tank, meta=json.dumps(meta))
    print("SOLID_RAW", len(building), len(tank), "shapes", len(w.solids), flush=True)


def solid_meshes(a, site):
    """SM_mahakaran_solid_*: see kit_mahakaran_solid.py."""
    import kit_mahakaran_solid as ks
    pwkit.reset()
    plan = json.load(open(os.path.join(a.out, "solid_plan.json")))
    w, t, drawn, P = solid_works(site)
    import kit_mahakaran_around as around
    import kit_mahakaran_street as street
    # the girth at breast height, as grown in kit_mahakaran_trees.py
    trees = dict(tree_rain_a=.62, tree_rain_b=.50, tree_fig=.74, tree_front_a=.20, tree_front_b=.16, tree_front_c=.24, tree_front_d=.20, tree_neem=.24, tree_radha=.25, tree_krishna=.28, tree_small=.09, tree_palm_a=.16, tree_palm_b=.17, tree_palm_c=.15)
    out = {n: lib.Mesh() for n in ("ground", "steps", "building", "roof", "tank", "furniture", "planting", "near", "edge")}

    def copy(m, src, keep=lambda pts, n: True, move=None):
        for f in src.f:
            pts = [Vector(src.v[i]) for i in f]
            if move:
                pts = [move @ p for p in pts]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            if n.length > 1e-9 and keep(pts, n.normalized()):
                # A rounded edge of a step: a slow foot meets its lower line and is refused. The tread runs out flat to the riser instead.
                top = max(p.z for p in pts)
                if .2 < n.normalized().z < .95 and top - min(p.z for p in pts) < .06:
                    pts = [Vector((p.x, p.y, top)) for p in pts]
                m.add([tuple(p) for p in pts], [tuple(range(len(pts)))], "mahakaran_line", [[(0, 0)] * len(pts)])
    for name, m in drawn.items():
        if name.startswith("ground"):
            copy(out["ground"], m)
    # floors and steps of the building: whatever looks up below the knee, with the risers under it
    low = lambda pts, n: max(p.z for p in pts) < .36 and min(p.z for p in pts) > -.5 and (n.z > .7 or abs(n.z) < .1)
    for name in ("portico", "hall", "passage", "hall_rooms", "roof", "forecourt", "rear3"):
        copy(out["steps"], w.sections[name], low)
    for n, m in w.sections.items():
        if n.startswith("rear") and n != "rear3":
            copy(out["steps"], m, low)
    # the bottom of the doorways: one sill from the outer step to the floor of the room
    for d in w.doors:
        deep = {"front": (.45, .40), "court": (.45, 1.0)}.get(d["id"].split("_")[-1])
        if deep:
            c, wide = d["m"], 2 * d["leaf"]
            z = c.translation.z
            ring = [tuple((c @ Vector((x, y, 0)))[:2]) for x, y in ((-.3, -deep[0]), (wide + .3, -deep[0]), (wide + .3, deep[1]), (-.3, deep[1]))]
            ks.prism(out["steps"], ring, -.2, z)
    for r in plan["building"]:
        ks.prism(out["building"], r["ring"], -.4, 17.5, r["holes"])
    # ceilings, so that the camera behind the player stays in the room
    with out["roof"].at(-103.61, 39.83, 0, math.degrees(math.atan2(-79.65, 207.21))):
        for x0, y0, x1, y1, z in ((94, 1.2, 129.6, 13.3, 4.95),):
            out["roof"].box((x0, y0, z), (x1, y1, z + .5), "mahakaran_line", 0)
    for s in plan["shapes"]:
        ks.prism(out["furniture"], s["ring"], s["z0"], s["z1"])
    tank = Matrix.Translation((*site.TANK_AT, 0))
    copy(out["ground"], t.sections["steps"], lambda pts, n: True, tank)
    for n, m in t.sections.items():
        if n.startswith("side"):
            copy(out["ground"], m, lambda pts, n: max(p.z for p in pts) < .32, tank)
    for r in plan["tank"]:
        ks.prism(out["tank"], r["ring"], -1.5, 1.12, r["holes"])
    # The way out of the water: it is knee deep, and from the bed two steps under water, no higher than a stair, lead to the lowest stone step
    # on every side. (The drawn stone drops 65 cm there, unseen below the surface.)
    m, bed, rings = out["ground"], -1.25, (site.tank_ring(-.72), site.tank_ring(-1.6))
    m.poly([(x, y, bed) for x, y in site.tank_ring(-.6)], "mahakaran_line", (0, 1))
    m.poly([(x, y, -.95) for x, y in rings[0]], "mahakaran_line", (0, 1), [[(x, y, -.95) for x, y in rings[1]]])
    for p, q in zip(rings[1], rings[1][1:] + rings[1][:1]):
        m.add([(*p, bed), (*q, bed), (*q, -.95), (*p, -.95)], [(0, 1, 2, 3)], "mahakaran_line", [[(0, 0)] * 4])
    ring = site.tank_ring(0)
    sides = list(zip(ring, ring[1:] + ring[:1]))
    for p, q in sorted(sides, key=lambda e: -math.dist(*e))[:2]:
        p, q = Vector(p), Vector(q)
        d, c, half = (q - p).normalized(), (p + q) / 2, (13 if p.y + q.y > -300 else 4.5)
        n = Vector((-d.y, d.x))                                   # anticlockwise ring: the water is on the left
        ks.prism(m, [tuple(c + d * u + n * v) for u, v in ((-half, 2.2), (half, 2.2), (half, 3.5), (-half, 3.5))], -1.5, -1.03)
    # planting, street pieces, lamps, trees
    m = out["planting"]
    circle = lambda x, y, r, k=10: [(x + r * math.cos(2 * math.pi * i / k), y + r * math.sin(2 * math.pi * i / k)) for i in range(k)]
    for what, x, y, z, yaw, s in site.layout(P, None):
        if what in trees:
            ks.prism(m, circle(x, y, max(.10, trees[what] * s)), z - .3, z + 7 * s)
            continue
        if what not in ks.SIZES or z > .2:                        # low cushions, fallen leaves, the plant in a pot: nothing to run into
            continue
        kind, size, high = ks.SIZES[what]
        if kind == "disc":
            ks.prism(m, circle(x, y, size * s), z - .1, z + high * max(.9, min(1.3, s)))
            continue
        c, q = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        rect = lambda x0, y0, x1, y1: [(x + p * c - r * q, y + p * q + r * c) for p, r in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        u, v = size
        ks.prism(m, rect(-u, -v, u, v), z - .1, z + high)
        if kind == "bench":
            ks.prism(m, rect(-u, .12, u, .26), z, z + .87)
    F = site.lamps(lib.Work("site"), P)
    for x, y, r, high in F.discs:
        ks.prism(m, circle(x, y, r, 8), -.3, high)
    for p, q, half, high in F.lines:
        d = (q - p).normalized()
        n = Vector((-d.y, d.x)) * half
        ks.prism(m, [tuple(v) for v in (p - n, q - n, q + n, p + n)], -.3, high)
    for n, t0, _ in [(n, tank @ q, g) for n, q, g in t.items]:
        if n.startswith("lamp_post"):
            p = t0.translation
            ks.prism(m, circle(p.x, p.y, .20, 8), p.z - .2, p.z + 5)
    # what stands in the road: the size of the model, a little less round the edges
    sizes = {}
    for f in ("vehicle/kit_vehicle.json", "transit/kit_transit.json", "transit/kit_transit_b.json"):
        f = "D:/PWWork/artlab/fbx/" + f
        if os.path.exists(f):
            sizes.update({x["asset"]: x for x in json.load(open(f))})
    for what, x, y, z, yaw in street.traffic():
        lo, hi = sizes[what]["min_cm"], sizes[what]["max_cm"]
        c, q = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        x0, x1, w0 = lo[0] / 100 + .06, hi[0] / 100 - .06, max(abs(lo[1]), abs(hi[1])) / 100 - .08
        ks.prism(m, [(x + u * c - v * q, y + u * q + v * c) for u, v in ((x0, -w0), (x1, -w0), (x1, w0), (x0, w0))], z - .1, z + hi[2] / 100)
    # neighbours: their walls, grown to the sills and the lowest string
    for i, (ring, h) in around.footprints().items():
        ks.prism(out["near"], site.grown(ring, .10), -.5, h + .9)
    # the church: steps one can climb, columns, the front wall
    F0 = around.church_frame
    for k in range(4):
        z = .15 * (k + 1)
        x, y = 7.8 - k * .3, -1.7 + k * .34
        ks.prism(out["steps"], F0([(-x, y), (x, y), (x, 5.3), (-x, 5.3)]), z - .3, z)
    for x in (-6.0, -2.15, 2.15, 6.0):
        c, = F0([(x, .75)])
        ks.prism(out["near"], circle(*c, .70, 12), 0, 10)
    ks.prism(out["near"], F0([(-6.9, 0), (6.9, 0), (6.9, 5.3), (-6.9, 5.3)]), 9.6, 12)
    # the post office: round steps, the walk behind the columns, the walls
    import kit_landmark_posthouse as post
    pw = lib.Work("posthouse")
    post.build(pw)
    at = Matrix.Translation((*around.POST_AT, 0))
    copy(out["steps"], pw.sections["corner"], lambda pts, n: max(p.z for p in pts) < post.STEP + .03 and min(p.z for p in pts) > -.5 and (n.z > .6 or abs(n.z) < .2), at)
    ring = [q for q in lib.outline("posthouse") if math.hypot(*q) > 19 or q[0] < 0]
    k = min(range(len(ring)), key=lambda i: math.dist(ring[i], (.4, -21.4)))
    ring = ring[k + 1:] + ring[:k + 1] + lib.arc(0, 0, post.R_WALL - .1, post.a0r(), post.a1r(), 24)
    ks.prism(out["near"], [(x + around.POST_AT[0], y + around.POST_AT[1]) for x, y in ring], -.5, 26)
    for i in range(10):
        a_ = math.radians(post.AXIS - post.HALF + i * 2 * post.HALF / 9)
        ks.prism(out["near"], circle(around.POST_AT[0] + post.R_COL * math.cos(a_), around.POST_AT[1] + post.R_COL * math.sin(a_), .85, 12), 0, 18)
    # the end of the modelled world
    x0, y0, x1, y1 = -400, -450, 400, 310
    for r in ((x0 - 2, y0 - 2, x1 + 2, y0), (x0 - 2, y1, x1 + 2, y1 + 2), (x0 - 2, y0, x0, y1), (x1, y0, x1 + 2, y1)):
        ks.prism(out["edge"], [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])], -2, 40)
    objects = [m.object("SM_mahakaran_solid_" + n) for n, m in out.items() if m.f]
    write("solid", a, objects, {o.name: [game(Matrix.Identity(4))] for o in objects})


def check(work, objects, pieces, views):
    """Which surfaces does a viewer in the street see from behind?"""
    sc = bpy.context.scene
    for o in pieces.values():
        sc.collection.objects.unlink(o)
    for n, m, _ in work.items:
        o = bpy.data.objects.new(n, pieces[n].data)
        o.matrix_world = m
        sc.collection.objects.link(o)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for name, v in views.items():
        cam, look = Vector(v["cam"]), Vector(v["look"])
        f = (look - cam).normalized()
        r = f.cross(Vector((0, 0, 1))).normalized()
        u = r.cross(f)
        wide, hit, back = 18 / v["lens"], 0, {}
        for i in range(260):
            for j in range(146):
                d = (f + r * wide * (2 * (i + .5) / 260 - 1) + u * wide * .565 * (1 - 2 * (j + .5) / 146)).normalized()
                ok, loc, nor, idx, ob, mw = sc.ray_cast(dg, cam, d)
                if not ok:
                    continue
                hit += 1
                if nor.dot(d) > 1e-4:
                    key = (ob.name.split(".")[0], ob.data.materials[ob.data.polygons[idx].material_index].name)
                    e = back.setdefault(key, [0, tuple(round(c, 2) for c in loc), tuple(round(c, 2) for c in nor)])
                    e[0] += 1
        print("CHECK", name, "hits", hit, "from behind", sum(e[0] for e in back.values()), sorted(back.items(), key=lambda e: -e[1][0])[:14], flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="D:/PWWork/artlab/fbx/mahakaran")
    ap.add_argument("--only", default="secretariat,tank,site,around,posthouse,plants,trees")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--solid", action="store_true", help="only write what the collision plan needs")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    os.makedirs(a.out, exist_ok=True)
    only = a.only.split(",")
    import kit_mahakaran_site as site
    if a.solid:
        return solid_raw(a, site)
    if "solid" in only:
        solid_meshes(a, site)
    if "secretariat" in only:
        pwkit.reset()
        import kit_landmark_secretariat as sec
        w = lib.Work("secretariat")
        sec.build(w)
        locks(w)
        objects, pieces = finish("secretariat", a, w)
        doors_file(w, objects, a)
        if a.check:
            check(w, objects, pieces, {k: sec.VIEWS[k] for k in ("water", "close", "centre")})
    if "tank" in only:
        pwkit.reset()
        import kit_landmark_tank as tank
        w = lib.Work("tank")
        tank.build(w)
        finish("tank", a, w, site.TANK_AT)
    if "site" in only:
        pwkit.reset()
        w, meshes = lib.Work("site"), {}

        def out(name, far=False):
            return meshes.setdefault(name, lib.Mesh(far))
        P = site.ground(out)
        site.lamps(w, P)
        objects = [m.object("SM_mahakaran_" + n) for n, m in meshes.items() if m.f]
        placed = {o.name: [game(Matrix.Identity(4))] for o in objects}
        for n, m in w.sections.items():                            # the tram wires
            if m.f:
                objects.append(m.object("SM_mahakaran_street_" + n))
                placed[objects[-1].name] = [game(Matrix.Identity(4))]
        for n in w.used():
            m = lib.Mesh()
            lib.PARTS[n](m)
            objects.append(m.object(f"SM_landmarkpart_{n}"))
        for n, m, _ in w.items:
            placed.setdefault("SM_landmarkpart_" + n, []).append(game(m))
        import kit_mahakaran_street as street
        rows = site.layout(P, None)
        blades = site.lawn(P, rows)
        print("LAYOUT", len(rows), "square metres of grass", len(blades), flush=True)
        for what, x, y, z, yaw, s in [*rows, *blades, *((*t, 1.0) for t in street.traffic())]:
            key = what if what.startswith("SM_") else f"SM_mahakaran_{what}"
            placed.setdefault(key, []).append(game(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(s, 4)))
        write("site", a, objects, placed, lamps_of(w, Matrix.Identity(4)))
        print("STAGE", {k: (tuple(v) if not isinstance(v, (list, tuple)) else [tuple(q) for q in v]) for k, v in P.items() if k != "garden"}, flush=True)
    if "around" in only:
        pwkit.reset()
        import kit_mahakaran_around as around
        w = lib.Work("around")
        around.build(w)
        around.ends(w)
        finish("around", a, w)
    if "posthouse" in only:
        pwkit.reset()
        import kit_landmark_posthouse as post
        import kit_mahakaran_around as around
        w = lib.Work("posthouse")
        post.build(w)
        finish("posthouse", a, w, around.POST_AT)
    if "plants" in only or "trees" in only:
        import kit_mahakaran_trees as kt
        for part, table in (("plants", {**site.PLANTS, **kt.GREEN}), ("trees", kt.TREES)):
            if part in only:
                pwkit.reset()
                objects = []
                for n, fn in table.items():
                    p = pwkit.Part(f"SM_mahakaran_{n}", seed=sum(map(ord, n)))
                    fn(p)
                    objects.append(p.join())
                write(part, a, objects, {})


try:
    main()
    print("MAHAKARAN_OK", flush=True)
    sys.stdout.flush()
    os._exit(0)
except Exception:
    traceback.print_exc()
    print("MAHAKARAN_FAIL", flush=True)
    sys.stdout.flush()
    os._exit(1)
