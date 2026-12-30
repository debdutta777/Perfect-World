"""Exports everything the Mahakaran level needs: the secretariat, the tank, the ground, the planting, and where each thing goes.

  blender -b --factory-startup --python build_mahakaran.py -- [--out D:\\PWWork\\artlab\\fbx\\mahakaran] [--only secretariat,tank,site,plants] [--check]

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
    for n in work.used():
        m = lib.Mesh()
        lib.PARTS[n](m)
        pieces[n] = m.object(f"SM_landmarkpart_{n}")
    for n, m, _ in work.items:
        placed.setdefault("SM_landmarkpart_" + n, []).append(game(move @ m))
    write(part, a, objects + list(pieces.values()), placed, lamps_of(work, move))
    return objects, pieces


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
    ap.add_argument("--only", default="secretariat,tank,site,plants")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    os.makedirs(a.out, exist_ok=True)
    only = a.only.split(",")
    import kit_mahakaran_site as site
    if "secretariat" in only:
        pwkit.reset()
        import kit_landmark_secretariat as sec
        w = lib.Work("secretariat")
        sec.build(w)
        objects, pieces = finish("secretariat", a, w)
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
        site.neighbours(out)
        site.lamps(w, P)
        objects = [m.object("SM_mahakaran_" + n) for n, m in meshes.items() if m.f]
        placed = {o.name: [game(Matrix.Identity(4))] for o in objects}
        for n in w.used():
            m = lib.Mesh()
            lib.PARTS[n](m)
            objects.append(m.object(f"SM_landmarkpart_{n}"))
        for n, m, _ in w.items:
            placed.setdefault("SM_landmarkpart_" + n, []).append(game(m))
        for what, x, y, z, yaw, s in site.layout(P, None):
            key = what if what.startswith("SM_") else f"SM_mahakaran_{what}"
            placed.setdefault(key, []).append(game(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(s, 4)))
        write("site", a, objects, placed, lamps_of(w, Matrix.Identity(4)))
        print("STAGE", {k: (tuple(v) if not isinstance(v, (list, tuple)) else [tuple(q) for q in v]) for k, v in P.items() if k != "garden"}, flush=True)
    if "plants" in only:
        pwkit.reset()
        objects = []
        for n, fn in site.PLANTS.items():
            p = pwkit.Part(f"SM_mahakaran_{n}", seed=sum(map(ord, n)))
            fn(p)
            objects.append(p.join())
        write("plants", a, objects, {})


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
