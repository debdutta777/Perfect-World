"""The second file of the metro family: where people can walk, sit, hold on and get in, for each piece (order ST-6, section 9.2 of
Docs/SCHOOL_AND_TRANSPORT_3D.md). The numbers come from the same constants as the meshes.

  blender -b -t 2 --factory-startup --python kit_metro_deck.py -- [--out D:/PWWork/artlab/fbx/metro] [--no-check]

It writes deck/deck_metro.json and then holds it against the exported FBX files with rays: floors and seats must be where the file says, and
nothing may stand on a floor outside the blockers. Metres, the axes of the piece, as in placement_metro_station.json. In Unreal a point is
(100 x, -100 y, 100 z) and a yaw changes its sign. facing_deg: the way a seated person looks, 0 = +X, 90 = +Y."""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import kit_metro as car  # noqa: E402
import kit_metro_c as sta  # noqa: E402
import kit_metro_d as up  # noqa: E402

F, IN, P = car.FLOOR_Z, car.IN, car.SEAT_PITCH
r3 = lambda v: [round(float(q), 4) for q in v]


def rect(x0, x1, y0, y1):
    return [r3(q) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def box(name, x0, x1, y0, y1, z0, z1):
    return dict(name=name, lo=r3((min(x0, x1), min(y0, y1), min(z0, z1))), hi=r3((max(x0, x1), max(y0, y1), max(z0, z1))))


def coach(front):
    ins, end = car.spans(front), car.BULKHEAD if front else car.END
    d = dict(floors=[dict(name="saloon", z=F, polygon=rect(-car.END, end - 0.02, 0.035 - IN, IN - 0.035))], blockers=[], seats=[], doors=[], holds=[], lamps=[], places=[])
    for side in (-1, 1):
        look = -90 if side > 0 else 90
        for i, (a, b) in enumerate(ins):
            if 0 < i < 4:
                x0, n, first = (a + b) / 2 - 3.5 * P, 7, (0,) if i == 1 else (6,) if i == 3 else ()
            elif i == 0:
                x0, n, first = b - 0.10 - 2 * P, 2, (0, 1)
            elif not front and side > 0:
                x0, n, first = a + 0.10, 2, (0, 1)
            else:
                if not front:
                    d["places"].append(dict(name="wheelchair", at=r3(((a + b) / 2, side * 0.88, F)), polygon=rect(a + 0.12, b - 0.12, *sorted((side * 0.52, side * 1.20))), facing_deg=180))
                    d["blockers"].append(box("wheelchair_rest", a + 0.12, b - 0.10, side * (IN - 0.10), side * IN, F + 0.4, F + 1.4))
                continue
            d["blockers"].append(box("bench", x0 - 0.02, x0 + n * P + 0.02, side * (IN - 0.50), side * IN, F, F + 0.90))
            for k in range(n):
                d["seats"].append(dict(at=r3((x0 + (k + 0.5) * P, side * (IN - 0.27), F + 0.402)), feet=r3((x0 + (k + 0.5) * P, side * (IN - 0.72), F)), facing_deg=look, priority=k in first))
        for x in car.DOORS:
            d["doors"].append(dict(centre=r3((x, side * car.W, F)), clear_width=2 * car.HALF, clear_height=round(car.DOOR_TOP - F, 3), outward_deg=90 * side, slide=car.DOOR_TRAVEL,
                                   edge_of_sill_y=round(side * 1.378, 4), gap_to_platform=round(sta.GAP - 1.378, 4), step_down_to_platform=round(F - sta.HEIGHT, 4), leaves=["kit.metro.door_leaf_l", "kit.metro.door_leaf_r"]))
            d["lamps"].append(dict(name="door_open", at=r3((x + 0.76 * side, side * (car.W + 0.02), 2.945)), slot="metro_lamp_door"))
            for s in (-1, 1):
                if front and x == car.DOORS[-1] and s > 0:
                    continue
                d["blockers"].append(box("draught_screen", x + s * car.SCREEN - 0.045, x + s * car.SCREEN + 0.045, side * 0.735, side * IN, F, 3.2))
                d["holds"].append(dict(kind="pole", at=r3((x + s * car.SCREEN, side * car.RAIL_Y, F + 1.2))))
        d["holds"].append(dict(kind="rail_with_straps", line=[r3((-9.2, side * car.RAIL_Y, car.RAIL_Z)), r3((end - 0.12, side * car.RAIL_Y, car.RAIL_Z))]))
    for x in car.DOORS:
        d["blockers"].append(box("pole", x - 0.045, x + 0.045, -0.045, 0.045, F, 3.2))
        d["holds"].append(dict(kind="pole", at=r3((x, 0, F + 1.2))))
    for s in (-1,) if front else (-1, 1):
        x = s * car.END
        q = [box("end_wall", x, x - s * 0.06, a * 0.55, a * IN, F, 3.2) for a in (-1, 1)] + [box("extinguisher", x, x - s * 0.22, -0.99, -0.80, F + 0.2, 2.0)]
        d["blockers"] += q
        d["doors"].append(dict(centre=r3((x, 0, F)), clear_width=0.98, clear_height=1.84, outward_deg=0 if s > 0 else 180, through="kit.metro.gangway"))
    for x in (-8.0, -4.0, 0.0, 4.0) + (() if front else (8.0,)):
        for y in (-0.687, 0.687):
            d["lamps"].append(dict(name="ceiling", at=r3((x, y, 3.17)), slot="metro_light"))
    d["bogies"] = [r3((s * car.BOGIE_X, 0, 0)) for s in (-1, 1)]
    if front:
        d["floors"].append(dict(name="cab", z=F, polygon=[r3(q) for q in ((8.09, -1.20), (8.70, -1.20), (8.70, 1.20), (8.09, 1.20))]))
        d["blockers"] += [box("bulkhead", 8.03, 8.07, a, b, F, 3.2) for a, b in ((-IN, -0.33), (0.33, IN))] + [box("cab_door", 8.03, 8.07, -0.33, 0.33, F, 3.0), box("driver_seat", 8.12, 8.68, -1.00, -0.48, F, 2.25), box("breakers", 8.07, 8.14, -1.21, -0.45, F, 2.9), box("extinguisher", 8.07, 8.23, 1.02, 1.18, F, 1.9)]
        d["seats"].append(dict(at=r3((8.42, -0.74, F + 0.445)), feet=r3((8.80, -0.74, F)), facing_deg=0, driver=True))
        for s in (-1, 1):
            d["lamps"] += [dict(name="head", at=r3((9.62, s * y, 1.75)), slot="metro_lamp_head", facing_deg=0) for y in (0.70, 0.85)] + [dict(name="tail", at=r3((9.60, s * 1.08, 1.75)), slot="metro_lamp_tail", facing_deg=0)]
        d["lamps"].append(dict(name="cab", at=r3((8.6, 0, 2.95)), slot="metro_light"))
    return d


def platform(stair):
    E, w = sta.EDGE, 3.0
    col = [box("column", -0.345, 0.345, s * sta.COLUMN_Y - 0.345, s * sta.COLUMN_Y + 0.345, 0, sta.CLEAR) for s in (-1, 1)]
    return dict(floors=[dict(name="platform", z=0, polygon=rect(-w, w, -E, E))], blockers=col, edges=[dict(line=[r3((-w, s * E, 0)), r3((w, s * E, 0))], drop=round(sta.HEIGHT - sta.BED, 3), wait_behind_y=round(s * (E - 0.70), 3)) for s in (-1, 1)],
                opening_y=[-2.10, 2.10] if stair else None, lamps=[dict(name="ceiling", at=r3((x, y, sta.CLEAR - 0.05)), slot="metro_light") for x in (-1.5, 1.5) for y in ((-3.35, 3.35) if stair else (-3.35, -1.05, 1.05, 3.35))])


def pieces():
    out = {"car_middle": coach(False), "car_end": coach(True), "platform_bay_600": platform(False), "platform_bay_600_stair": platform(True)}
    out["gangway"] = dict(floors=[dict(name="bridge_plate", z=F + 0.0085, polygon=rect(-0.30, 0.30, -0.46, 0.46))], blockers=[box("side", -0.38, 0.38, s * 0.465, s * 0.70, F, 3.1) for s in (-1, 1)])
    out["track_bay_600"] = dict(floors=[dict(name="track_bed", z=sta.BED, polygon=rect(-3, 3, -1.45, -1.20), note="nobody walks here; a fall ends here")], rails_y=[-0.874, 0.874], live_rail=dict(y=1.375, z=0.277), lamps=[dict(name="wall_washer", at=r3((x, 1.83, 4.36)), slot="metro_light") for x in (-1.5, 1.5)])
    out["tunnel_ring_600"] = dict(floors=[dict(name="walkway", z=0.93, polygon=rect(-3, 3, -2.28, -1.83))], lamps=[dict(name="tunnel", at=r3((0.6, -1.99, 3.45)), slot="metro_light")])
    run = up.GOING * (up.STEPS - 1)
    w = up.STAIR_W / 2
    out["stair_flight"] = dict(steps=dict(count=up.STEPS, rise=up.RISER, going=up.GOING, width=up.STAIR_W, direction_deg=90), ramp=[r3((0, 0, up.RISER)), r3((0, run, 3.0))], floors=[dict(name="step", z=round(up.RISER * (i + 1), 3), polygon=rect(-w + 0.12, w - 0.12, up.GOING * i + 0.03, up.GOING * i + 0.27)) for i in range(up.STEPS)],
                               blockers=[box("parapet", s * (w - 0.09), s * (w + 0.16), -0.20, run + 0.30, 0, 4.0) for s in (-1, 1)])
    out["landing"] = dict(floors=[dict(name="landing", z=0, polygon=rect(-w, w, 0, 1.5))], blockers=[box("parapet", s * (w - 0.09), s * (w + 0.16), 0, 1.5, 0, 1.0) for s in (-1, 1)])
    T = up._track()
    out["escalator"] = dict(path=[r3((0, y, z)) for y, z in T], step_width=up.ESC_W, step_depth=up.STEP_D, speed_m_s=0.5, floors=[dict(name="lower_plate", z=0.0056, polygon=rect(-0.45, 0.45, 0.06, 0.74)), dict(name="upper_plate", z=up.RISE + 0.0056, polygon=rect(-0.45, 0.45, up.ESC_LEN - 0.74, up.ESC_LEN - 0.06))],
                            blockers=[box("balustrade", s * 0.50, s * 0.77, -0.25, up.ESC_LEN + 0.25, 0, up.RISE + 1.0) for s in (-1, 1)], note="speed is estimated; the steps are part of the mesh")
    out["hall_bay_600"] = dict(floors=[dict(name="hall", z=0, polygon=rect(-3, 3, -4, 4))], blockers=[box("column", -2.945, -2.255, s * 2.4 - 0.345, s * 2.4 + 0.345, 0, 3.4) for s in (-1, 1)], lamps=[dict(name="ceiling", at=r3((x, y, 3.33)), slot="metro_light") for x in (-1.5, 1.5) for y in (-2.6, 0, 2.6)])
    for name, clear in (("gate_lane", 0.55), ("gate_wide", 0.95)):
        out[name] = dict(lane=dict(clear=clear, walks_along_deg=90), blockers=[box("cabinet", -clear / 2 - up.CAB_W, -clear / 2, -up.CAB_L / 2, up.CAB_L / 2, 0, up.CAB_H)], card_fields=[r3((-clear / 2 - up.CAB_W / 2, s * (up.CAB_L / 2 - 0.30), up.CAB_H)) for s in (-1, 1)])
    out["gate_end"] = dict(blockers=[box("cabinet", -up.CAB_W / 2, up.CAB_W / 2, -up.CAB_L / 2, up.CAB_L / 2, 0, up.CAB_H)])
    out["bench"] = dict(blockers=[box("bench", -1.20, 1.20, -0.31, 0.31, 0, 0.87)], seats=[dict(at=r3(((k - 1.5) * 0.585, -0.05, 0.425)), feet=r3(((k - 1.5) * 0.585, -0.45, 0)), facing_deg=-90) for k in range(4)])
    out["wall_tiled_300"] = dict(blockers=[box("wall", -1.5, 1.5, -0.012, 0.15, 0, sta.CLEAR)])
    out["platform_end_wall"] = dict(blockers=[box("wall", -0.012, 0.16, -2.95, 2.95, 0, sta.CLEAR + 0.2)])
    return {"kit.metro." + k: v for k, v in out.items()}


def inside(p, poly):
    s = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1])]
    return min(s) > 0 or max(s) < 0


def check(folder, deck):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bad = 0
    for pid, d in deck.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=os.path.join(folder, "SM_" + pid[4:].replace(".", "_") + ".fbx"))
        ob = next(o for o in bpy.data.objects if o.type == "MESH")
        ob.data.calc_loop_triangles()
        tree = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in ob.data.vertices], [t.vertices[:] for t in ob.data.loop_triangles])
        down, lift = Vector((0, 0, -1)), Vector((0, 0, 1))
        blocks = d.get("blockers", [])
        clear = lambda x, y, z: not any(b["lo"][0] <= x <= b["hi"][0] and b["lo"][1] <= y <= b["hi"][1] and b["lo"][2] < z + 1.55 and b["hi"][2] > z + 0.03 for b in blocks)
        n, off, hit, worst = 0, [], [], 0.0
        for f in d.get("floors", []):
            q = np.array(f["polygon"])
            (x0, y0), (x1, y1) = q.min(0) + 0.012, q.max(0) - 0.012
            for x in np.linspace(x0, x1, max(2, int((x1 - x0) / 0.11))):
                for y in np.linspace(y0, y1, max(2, int((y1 - y0) / 0.11))):
                    x, y = x + 0.0043, y + 0.0037      # off the lines of symmetry, where the joints between slabs lie
                    if not inside((x, y), f["polygon"]) or not clear(x, y, f["z"]):
                        continue
                    n += 1
                    a = tree.ray_cast(Vector((x, y, f["z"] + 0.03)), down, 0.2)[0]
                    e = 9.0 if a is None else a.z - f["z"]
                    if e < -0.012:      # down a 2 mm joint between two slabs: a foot rests on the edges, so look just beside it
                        q = [tree.ray_cast(Vector((x + u, y + v, f["z"] + 0.03)), down, 0.2)[0] for u, v in ((0.008, 0.008), (-0.008, -0.008))]
                        e = max([e] + [w.z - f["z"] for w in q if w is not None], key=lambda w: -abs(w))
                    worst = max(worst, abs(e)) if e < 9 else worst
                    if abs(e) > 0.012:
                        off.append((round(x, 2), round(y, 2), f["name"], round(e, 3)))
                    b = tree.ray_cast(Vector((x, y, f["z"] + 0.03)), lift, 1.52)[0]
                    if b is not None:
                        hit.append((round(x, 2), round(y, 2), f["name"], round(b.z - f["z"], 2)))
        seat = []
        for s in d.get("seats", []):
            x, y, z = s["at"]
            a = tree.ray_cast(Vector((x, y, z + 0.12)), down, 0.4)[0]
            if a is None or abs(a.z - z) > 0.02:
                seat.append((x, y, None if a is None else round(a.z - z, 3)))
        for g in d.get("doors", []):      # a person's width through the open doorway, knee, hip and chest
            c, a = Vector(g["centre"]), math.radians(g["outward_deg"])
            o, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            for u in np.linspace(-g["clear_width"] / 2 + 0.02, g["clear_width"] / 2 - 0.02, 9):
                for z in (0.10, 0.45, 0.95, 1.45, g["clear_height"] - 0.03):
                    if tree.ray_cast(c - o * 0.25 + t * u + Vector((0, 0, z)), o, 0.40)[0] is not None:
                        hit.append((g["outward_deg"], round(float(u), 2), "doorway", z))
        ok = not (off or hit or seat)
        bad += not ok
        print(f"DECK {'ok ' if ok else 'BAD'} {pid:34s} floor points {n}, worst {1000 * worst:.1f} mm; off {len(off)} {off[:4]}; in the way {len(hit)} {hit[:6]}; seats {len(d.get('seats', []))} wrong {seat[:4]}", flush=True)
    print("DECK CHECK", "PASS" if not bad else f"FAIL {bad}", flush=True)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=r"D:\PWWork\artlab\fbx\metro")
    ap.add_argument("--no-check", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    deck = pieces()
    os.makedirs(os.path.join(a.out, "deck"), exist_ok=True)      # a folder of its own: the import check reads every json beside the meshes
    with open(os.path.join(a.out, "deck", "deck_metro.json"), "w", encoding="utf-8") as f:
        json.dump(dict(about=__doc__.split("\n\n")[2].strip(), train=dict(coupled_length=car.LENGTH, cars=8, floor_above_rail=F, platform_above_rail=sta.HEIGHT, track_centre_y=sta.TRACK_Y), pieces=deck), f, indent=1)
    print("DECK FILE", len(deck), "pieces,", sum(len(d.get("seats", [])) for d in deck.values()), "seats")
    if not a.no_check and check(a.out, deck):
        sys.exit(3)


if __name__ == "__main__":
    main()
