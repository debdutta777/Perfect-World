"""Builds the riverfront: every piece as FBX with its far version, the listing the bake reads, the placement list, simple shapes, test pictures.

  blender -b --factory-startup --python kit_promenade_build.py -- [--no-export] [--views target,boat | all | none] [--samples 40] [--level -2.40] [--tag x]

Writes SM_promenade_<piece>.fbx and SM_promenade_far_<group>.fbx, kit_promenade.json beside them, and ../landmarks/promenade.json (game axes:
X east, Y south before the site's yaw, centimetres). People, water, far bank, sky and the second ferry in a picture are stand-ins, never exported.
Magenta in a picture is a slot without a row. Exit code 1 with PROBLEM lines on a missing slot, a flipped scale or a missing neighbour kit.
"""
import argparse
import glob
import importlib
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import pwkit  # noqa: E402
import kit_landmark_lib as lib  # noqa: E402
import kit_promenade_ghat  # noqa: E402,F401
import kit_promenade_garden  # noqa: E402,F401
import kit_promenade_site as site  # noqa: E402
import kit_promenade_views as views  # noqa: E402
from kit_promenade_hall import shapes as hall_shapes  # noqa: E402
from kit_promenade_lib import COLLIDE, DECK_GAME_CM, PIVOT_GAME_CM, YAW_GAME, finish  # noqa: E402

FBX = "D:/PWWork/artlab/fbx"
BAD = []


def rows():
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "..", "surfaces*.json"))):
        with open(path, encoding="utf-8") as f:
            for r in json.load(f)["surfaces"]:
                out[r["id"]] = r
    return out


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def span(ob):
    return [[round(f(v.co[i] for v in ob.data.vertices) * 100, 1) for i in range(3)] for f in (min, max)]


def game(m, name):
    """[x, y, z cm, yaw, pitch, sx, sy, sz] in the site's own axes: Blender's Y becomes -Y. Pitch in degrees about the piece's X axis, positive lowers its -Y end."""
    loc, rot, sc = m.decompose()
    e = rot.to_euler("XYZ")
    if min(sc) <= 0 or abs(e.y) > 1e-3 and abs(abs(e.y) - math.pi) > 1e-3:
        BAD.append(f"{name}: mirrored or rolled")
    return [round(loc.x * 100, 1), round(-loc.y * 100, 1), round(loc.z * 100, 1), round(-math.degrees(e.z), 2) + 0.0, round(math.degrees(e.x), 2) + 0.0] + [round(s, 4) for s in sc]


def shape(s):
    """A simple shape in game centimetres: a box by two corners, a slope as the eight corners of a wedge 30 cm thick."""
    f = lambda p: [round(p[0] * 100, 1), round(-p[1] * 100, 1), round(p[2] * 100, 1)]
    if s[0] == "box":
        a, b = f(s[1]), f(s[2])
        return dict(box=[[min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]])
    (u0, u1), (a, za), (c, zc) = s[1:]
    pts = [(u, v, z - d) for u in (u0, u1) for v, z in ((a, za), (c, zc)) for d in (0, .3)]
    return dict(hull=[f(p if s[0] == "ramp" else (p[1], p[0], p[2])) for p in pts])


def neighbour(pid, cache):
    """A piece of another kit: its FBX if it is there, else built from that kit's own file. Only for the pictures."""
    if pid not in cache:
        fam = pid.split(".")[1]
        path = f"{FBX}/{fam}/{pwkit.asset_name(pid)}.fbx"
        before = set(bpy.data.objects)
        try:
            if os.path.exists(path):
                bpy.ops.import_scene.fbx(filepath=path)
                obs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
                for o in obs:
                    o.data.transform(o.matrix_world)
            else:
                importlib.import_module("kit_" + fam)
                obs = [pwkit.build(pid)[0]]
            for o in set(bpy.data.objects) - before:
                for c in list(o.users_collection):
                    c.objects.unlink(o)
            me = obs[0].data
            cache[pid] = (me, max(v.co.z for v in me.vertices))
        except Exception as e:
            print("NEIGHBOUR missing", pid, type(e).__name__, e, flush=True)
            cache[pid] = None
    return cache[pid]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-export", action="store_true")
    ap.add_argument("--views", default="all")
    ap.add_argument("--samples", type=int, default=40)
    ap.add_argument("--width", type=int, default=1344)
    ap.add_argument("--level", type=float, default=site.RIVER)
    ap.add_argument("--tag", default="")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    pwkit.reset()
    known = rows()
    site.RIVER = a.level                                          # the pictures at other tides; the exported list is made at the game's level
    groups, meshes, listing, total = [], {}, [], {}
    names = ["ferry_ramp", "ferry_wake"]
    works = {}
    for g, (fn, at) in site.GROUPS.items():
        w = lib.Work(g)
        fn(w)
        works[g] = (w, at if g != "ferry" else (at[0], at[1], a.level))
        names += w.used()
    for n in sorted(set(names)):
        m = lib.Mesh()
        lib.PARTS[n](m)
        meshes[n] = finish(m, "SM_promenade_" + n)
    extra, shells = [], {}
    for g, (w, at) in works.items():
        own = [(s, finish(m, f"SM_promenade_{g}_{s}")) for s, m in w.sections.items() if m.f]
        shells[g] = own
        placed = {}
        for n, m, group in w.items:
            placed.setdefault((n, group), []).append(game(m, n))
        total[g] = sum(tris(o.data) for _, o in own) + sum(tris(meshes[n].data) * len(p) for (n, _), p in placed.items())
        far = lib.Work(g, far=True)
        site.GROUPS[g][0](far)
        far_ob = finish(far.sections["far"], f"SM_promenade_far_{g}", 30)
        extra += [o for _, o in own] + [far_ob]
        groups.append(dict(group=g, offset_cm=[round(at[0] * 100, 1), round(-at[1] * 100, 1), round(at[2] * 100, 1)], tris=total[g], sections=[o.name for _, o in own],
                           far=dict(asset=far_ob.name, tris=tris(far_ob.data)), pieces=[dict(asset="SM_promenade_" + n, group=gr, at=p) for (n, gr), p in sorted(placed.items())],
                           lights=[dict(kind=l["kind"], group=l["group"], at_cm=[round(l["at"][0] * 100, 1), round(-l["at"][1] * 100, 1), round(l["at"][2] * 100, 1)], aim=[round(l["aim"][0], 3), round(-l["aim"][1], 3), round(l["aim"][2], 3)],
                                        lumens=l["lumens"], kelvin=l["kelvin"], cone=l["cone"], reach_m=l["reach_m"]) for l in w.lights]))
        print(f"GROUP {g} tris={total[g]} own={sum(tris(o.data) for _, o in own)} placed={len(w.items)} far={tris(far_ob.data)}", flush=True)
    for ob in list(meshes.values()) + extra:
        BAD.extend(f"{ob.name}: no surface row for {m.name}" for m in ob.data.materials if m.name not in known)
        lo, hi = span(ob)
        key = ob.name[len("SM_promenade_"):]
        listing.append(dict(id="kit.promenade." + key, asset=ob.name, tris=tris(ob.data), slots=[m.name for m in ob.data.materials], min_cm=lo, max_cm=hi,
                            collision=[shape(s) for s in (hall_shapes() if key == "hall_podium" else COLLIDE.get(key, ()))]))
        print(f"PIECE {key} tris={listing[-1]['tris']} low={lo} high={hi}", flush=True)
    if not a.no_export:
        os.makedirs(FBX + "/promenade", exist_ok=True)
        with open(FBX + "/promenade/kit_promenade.json", "w", encoding="utf-8", newline="\n") as f:
            f.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in listing) + "\n]\n")
        theirs = [dict(id=i, at=[round(x * 100, 1), round(-y * 100, 1), round(z * 100, 1), -yaw], **({"height_m": s[1]} if isinstance(s, tuple) else {"scale": s})) for i, x, y, z, yaw, s in site.theirs()]
        data = dict(landmark="promenade", tiles=["t25_23"], pivot_game_cm=[*PIVOT_GAME_CM, DECK_GAME_CM], yaw=YAW_GAME, pad=dict(z_cm=DECK_GAME_CM, x_cm=[site.WEST * 100, site.EAST * 100], y_cm=[-4000, 0]),
                    river=dict(game_cm=-640, spring_high_cm=-460, spring_low_cm=-980, bed_cm=-1030), replaces_hash=["5bc92172e518", "ffb931065915", "050921ecc00c", "440d7bbe29aa", "ff75efc258e0", "568bc76793cf", "76f51727f5f3", "079c89036f3e"],
                    follows_river=["stage: pontoon, canopy, lamps, benches, tubs, collars", "ferry", "gangway pitch = asin((river + 0.90 + 0.20) / -20.4)"],
                    boarding_ramp=dict(asset="SM_promenade_ferry_ramp", at=[round(site.RAMP[0] * 100, 1), round(-site.RAMP[1] * 100, 1), round((site.RAMP[2] + 0) * 100, 1), 180, 11.9]), groups=groups, theirs=theirs)
        with open(os.path.join(HERE, "..", "landmarks", "promenade.json"), "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, separators=(",", ":")).replace('{"asset"', '\n{"asset"').replace('{"id"', '\n{"id"').replace('{"group"', '\n{"group"') + "\n")
        for ob in list(meshes.values()) + extra:
            pwkit.export_fbx(ob, FBX + "/promenade")
        print("EXPORTED", len(meshes) + len(extra), flush=True)
    if a.views != "none":
        for ob in list(meshes.values()) + extra:
            for c in list(ob.users_collection):
                c.objects.unlink(ob)
        views.run(a, works, shells, meshes, {o.name: o for o in extra}, neighbour, known, random.Random(4))
    for line in sorted(set(BAD)):
        print("PROBLEM", line, flush=True)
    print("DONE" if not BAD else "FAILED", flush=True)
    sys.stdout.flush()
    os._exit(1 if BAD else 0)


main()
