"""The test scene as numbers: Blender placements and cameras turned into Unreal ones, and the proof that nothing is mirrored.

Blender: metres, right-handed, Z up, the front of a piece looks along -Y. Unreal: centimetres, left-handed, Z up.
One rule does it all: F = diag(1, -1, 1), p_unreal = 100 F p_blender. The mesh itself goes through the same F on import, so a
placement T R S becomes location 100 F T, rotation F R F and scale S. F R F is again a pure rotation; as a quaternion
(x, y, z, w) -> (-x, y, -z, w), so a yaw of +a becomes -a. A mirror would show as a scale below zero or a determinant below zero.

  python pw_scene.py --art <Tools/Art> --fbx <family folders>      runs the proof and prints the cost of each part of the scene
"""
import argparse
import math
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pw_fbx  # noqa: E402
import pw_plan as plan  # noqa: E402

WIDTH, HEIGHT = 1920, 1080
BLENDER_ASPECT, SENSOR_MM = 1.4, 36.0  # make_view_files.py renders 1400 x 1000
SUN_TRAVEL = (-0.6, 0.6, -0.8)         # the way the light goes, Blender axes
GROUND_Z = 0.0                          # street level, where the pieces' own pivots stand. make_view_files.py has its floor at -0.2, so
#                                         in its pictures, and in the first ones from Unreal, everything on the street hangs 20 cm in the air
# name: origin of the part in the level, eye, target (Blender metres, from the part's own origin), lens in mm. The eyes and lenses are
# those of make_view_files.py. The parts stand 300 m apart along +X, which is behind or beside every camera.
PARTS = {"corner_house": ((0, 0, 0), (9, -15, 4), (-2.6, 1, 6.2), 26.0),
         "gate_tower": ((300, 0, 0), (24, -52, 20), (0, 0, 15), 32.0),
         "tram": ((600, 0, 0), (13, -13, 4.5), (0, 0, 1.6), 32.0)}
# More looks at a part, in the same terms. Only the cameras named like their part have a Blender picture to compare with.
CLOSER = {"tram_side": ("tram", (5.2, -3.1, 1.62), (3.0, -1.0, 1.42), 22.0),    # 2 m from its side, eyes at 1.62 m
          "tram_inside": ("tram", (6.9, 0.12, 2.42), (1.5, -0.12, 1.75), 17.0),  # standing behind the driver, looking back
          "shop_front": ("tram", (-1.6, 8.75, 1.62), (-4.2, 11.7, 1.15), 24.0)}  # across the footpath from the shutters
CAMERAS = {**{name: (name, *rest) for name, (_origin, *rest) in PARTS.items()}, **CLOSER}


def to_unreal(p):
    return (100.0 * p[0], -100.0 * p[1], 100.0 * p[2])


def quat_xyz(deg):
    """Blender Euler 'XYZ' (turn about X, then Y, then Z) as a quaternion (x, y, z, w)."""
    def mul(a, b):
        ax, ay, az, aw = a
        bx, by, bz, bw = b
        return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
    sx, sy, sz = (math.sin(math.radians(v) / 2) for v in deg)
    cx, cy, cz = (math.cos(math.radians(v) / 2) for v in deg)
    return mul((0, 0, sz, cz), mul((0, sy, 0, cy), (sx, 0, 0, cx)))


def turn_vector(q, v):
    x, y, z, w = q
    tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return (v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx)


def place(q, at, scale, p):
    turned = turn_vector(q, [p[k] * scale[k] for k in range(3)])
    return tuple(turned[k] + at[k] for k in range(3))


def placements(fbx):
    """Every piece of the scene: part, asset, slot swaps, and the transform in both frames."""
    house = plan.read_json(os.path.join(fbx, "northfacade", "corner_house_placements.json"))["pieces"]
    gate = plan.read_json(os.path.join(fbx, "gatetower", "placement_gatetower_rank_f.json"))["items"]
    rows = [("corner_house", plan.asset_name(p["piece"]), p["at"], (0, 0, p["yaw"]), p["scale"], p.get("skin"), p["context"], None) for p in house]
    rows += [("gate_tower", p["asset"], p["at"], p["rot"], p["scale"], None, False, (p["ue_loc"], p["ue_quat"])) for p in gate]
    rows.append(("tram", "SM_transit_tram_static", (0, 0, 0), (0, 0, 0), (1, 1, 1), None, False, None))
    out = []
    for part, asset, at, rot, scale, skin, context, given in rows:
        if min(scale) <= 0:
            raise RuntimeError(f"{asset}: scale {scale} would mirror it")
        q = quat_xyz(rot)
        world = [a + b for a, b in zip(PARTS[part][0], at)]
        out.append(dict(part=part, asset=asset, skin=skin, context=context, scale=[float(s) for s in scale], given=given, at=world, turn=q,
                        location=to_unreal(world), quat=(-q[0], q[1], -q[2], q[3])))
    return out


def dressing():
    """A plain street round the parts, so that they can be judged: (label, mesh, surface or None, place, yaw, scale) in Blender metres. A
    mesh is a kit asset or "cube" / "plane" (1 m, centred). It is background: flat boxes with the kit's windows and shutters on them."""
    out, rng = [], random.Random(5)
    box = lambda label, surface, low, high: out.append((label, "cube", surface, [(a + b) / 2 for a, b in zip(low, high)], 0, [b - a for a, b in zip(low, high)]))
    out.append(("Ground/plain", "plane", "packed_earth", (300, 0, GROUND_Z - 0.30), 0, (12000, 12000, 1)))
    for name, ((x, y, _z), *_rest) in PARTS.items():
        if name != "tram":
            box(f"Ground/{name}", "asphalt", (x - 60, y - 60, GROUND_Z - 0.28), (x + 60, y + 60, GROUND_Z))
    # ---- the tram street: track, road, kerbs, footpaths, a row of houses behind and one opposite
    x, y, _z = PARTS["tram"][0]
    for k in range(-40, 40):
        out.append(("Street/track", "SM_transit_track_asphalt_straight", None, (x + 2.0 * k, y, 0), 0, (1, 1, 1)))
    for side in (-1, 1):
        far = 8.5 if side > 0 else 17.0  # the main camera stands in the wider half
        ends = lambda a, b: (min(side * a, side * b), max(side * a, side * b))
        a, b = ends(1.35, far)
        box("Street/road", "asphalt", (x - 80, y + a, -0.28), (x + 80, y + b, 0.0))
        a, b = ends(far + 0.06, far + 3.2)
        box("Street/footpath", "footpath", (x - 80, y + a, -0.28), (x + 80, y + b, 0.15))
        for k in range(-20, 20):
            out.append(("Street/kerb", "SM_street_kerb_200", None, (x + 2.0 * k + 1, y + side * far, 0), 0 if side < 0 else 180, (1, 1, 1)))
        at, yaw, wall = x - 80, 0 if side > 0 else 180, y + side * (far + 3.2)
        while at < x + 80:
            wide, floors = rng.choice((7.8, 10.4, 13.0)), rng.choice((2, 3, 3, 4))
            top, colour = 0.15 + 3.4 * floors, rng.choice(("wall_ochre", "wall_cream", "wall_cream", "wall_sage", "plaster_warm", "plaster_pale", "wall_terracotta", "wall_dusty_blue"))
            a, b = ends(far + 3.2, far + 12)
            box("Street/house", colour, (at, y + a, 0), (at + wide, y + b, top))
            a, b = ends(far + 3.05, far + 12.1)
            box("Street/house", "trim_light", (at - 0.05, y + a, top), (at + wide + 0.05, y + b, top + 0.25))
            bays = round(wide / 2.6)
            for bay in range(bays):
                middle = at + (bay + 0.5) * wide / bays
                shop = rng.choice(("SM_facade_shutter_closed_a", "SM_facade_shutter_closed_b", "SM_facade_house_door_double", "SM_facade_shutter_half_open"))
                if shop.endswith("half_open"):
                    box("Street/shop", "shop_interior", (middle - 1.25, wall - 0.02, 0.15), (middle + 1.25, wall + 0.02, 2.4))
                out.append(("Street/front", shop, None, (middle, wall, 0.15 if "shutter" in shop else 0.29), yaw, (1, 1, 1)))
                for floor in range(1, floors):
                    out.append(("Street/window", "SM_facade_window_barred" if floor == 1 else "SM_facade_window_far", None, (middle, wall, 0.15 + 3.4 * floor + 0.75), yaw, (1, 1, 1)))
            at += wide
        for k in range(-3, 4):
            out.append(("Street/pole", "SM_street_pole_tram", None, (x + 22.0 * k + 9, y + side * (far + 0.7), 0.15), 0 if side > 0 else 180, (1, 1, 1)))
    # ---- the town beyond: haze and distance do the rest
    for part, ((px, py, _z), *_rest) in PARTS.items():
        for _k in range(330):
            turn, away = rng.uniform(0, 2 * math.pi), 75 + 900 * rng.random() ** 0.75
            bx, by, wide, deep, tall = px + away * math.cos(turn), py + away * math.sin(turn), rng.uniform(12, 34), rng.uniform(12, 28), rng.choice((7, 10, 10, 13, 13, 16, 20)) + rng.uniform(-0.5, 0.5)
            if min(math.hypot(bx - q[0][0], by - q[0][1]) for q in PARTS.values()) < 74 or (abs(by) < 34 and abs(bx - x) < 96):
                continue
            box("Town/block", rng.choice(("wall_cream", "wall_cream", "wall_ochre", "concrete", "concrete", "wall_sage", "plaster_pale", "plaster_warm")), (bx, by, -0.3), (bx + wide, by + deep, tall))
            box("Town/block", "trim_dark", (bx + wide * 0.3, by + deep * 0.3, tall), (bx + wide * 0.55, by + deep * 0.6, tall + 2.6))
    return out


def cameras():
    """name -> Unreal location, pitch, yaw, horizontal field of view. The height of the picture matches the Blender one, so the
    middle 1512 x 1080 pixels show what its 1400 x 1000 show."""
    out = {}
    for name, (part, eye, target, lens) in CAMERAS.items():
        origin = PARTS[part][0]
        eye, target = ([a + b for a, b in zip(origin, p)] for p in (eye, target))
        a, b = to_unreal(eye), to_unreal(target)
        d = [b[k] - a[k] for k in range(3)]
        tall = SENSOR_MM / BLENDER_ASPECT / 2 / lens
        out[name] = dict(location=a, pitch=math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), yaw=math.degrees(math.atan2(d[1], d[0])),
                         fov=2 * math.degrees(math.atan(tall * WIDTH / HEIGHT)), eye=eye, target=target, lens=lens)
    return out


def sun():
    d = to_unreal(SUN_TRAVEL)
    return dict(pitch=math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), yaw=math.degrees(math.atan2(d[1], d[0])))


def box_after(row, low, high):
    """World box of the turned mesh box, as Unreal computes a component's bounds."""
    points = [place(row["quat"], row["location"], row["scale"], (x, y, z)) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]
    return [min(p[k] for p in points) for k in range(3)], [max(p[k] for p in points) for k in range(3)]


# ------------------------------------------------------------------ the proof
def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    size = math.sqrt(sum(v * v for v in a))
    return tuple(v / size for v in a)


def blender_screen(cam, p):
    """Screen position of a Blender point in pixels from the middle of a 1080-high picture; x to the right, y up. Right-handed axes."""
    f = unit([b - a for a, b in zip(cam["eye"], cam["target"])])
    right = unit(cross(f, (0, 0, 1)))
    up = cross(right, f)
    d = [a - b for a, b in zip(p, cam["eye"])]
    depth = sum(x * y for x, y in zip(d, f))
    k = cam["lens"] / (SENSOR_MM / BLENDER_ASPECT / 2) * HEIGHT / 2 / depth
    return k * sum(x * y for x, y in zip(d, right)), k * sum(x * y for x, y in zip(d, up)), depth


def unreal_screen(cam, p):
    """The same for Unreal: axes of FRotationMatrix(pitch, yaw, 0), where X looks forward, Y is to the right and Z is up."""
    sp, cp = math.sin(math.radians(cam["pitch"])), math.cos(math.radians(cam["pitch"]))
    sy, cy = math.sin(math.radians(cam["yaw"])), math.cos(math.radians(cam["yaw"]))
    x, y, z = (cp * cy, cp * sy, sp), (-sy, cy, 0.0), (-sp * cy, -sp * sy, cp)
    d = [a - b for a, b in zip(p, cam["location"])]
    depth = sum(a * b for a, b in zip(d, x))
    k = WIDTH / 2 / math.tan(math.radians(cam["fov"] / 2)) / depth
    return k * sum(a * b for a, b in zip(d, y)), k * sum(a * b for a, b in zip(d, z)), depth / 100.0


def proof(fbx, listed):
    """Follows real corner points of every placed mesh down both roads. Returns a list of failures and prints the numbers."""
    rows, cams, failures = placements(fbx), cameras(), []
    worst = dict(point=0.0, given=0.0, screen=0.0)
    seen, turned = 0, 0
    for row in rows:
        entry = listed[row["asset"]]
        low, high = entry["min_cm"], entry["max_cm"]
        # Four corners that are not in one plane: any mirror would change where they land.
        for corner in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)):
            local = [(high if c else low)[k] / 100.0 for k, c in enumerate(corner)]
            blender = place(row["turn"], row["at"], row["scale"], local)
            unreal = place(row["quat"], row["location"], row["scale"], to_unreal(local))
            worst["point"] = max(worst["point"], math.dist(unreal, to_unreal(blender)))
            a, b = blender_screen(cams[row["part"]], blender), unreal_screen(cams[row["part"]], unreal)
            if a[2] > 0.5:
                worst["screen"] = max(worst["screen"], abs(a[0] - b[0]) / max(1.0, abs(a[0]) / 1000), abs(a[1] - b[1]) / max(1.0, abs(a[1]) / 1000))
                seen += abs(a[0]) <= WIDTH / 2 and abs(a[1]) <= HEIGHT / 2
        if row["given"]:
            at, q = row["given"]
            origin = to_unreal(PARTS[row["part"]][0])
            same = abs(sum(a * b for a, b in zip(q, row["quat"])))
            worst["given"] = max(worst["given"], math.dist([a + b for a, b in zip(at, origin)], row["location"]), (1 - min(same, 1.0)) * 1000)
            turned += 1
    limits = dict(point=0.001, given=0.02, screen=0.01)
    failures += [f"{k}: {v:.6f} is over {limits[k]}" for k, v in worst.items() if v > limits[k]]
    print(f"PROOF {len(rows)} placements x 4 corners: largest difference {worst['point']:.6f} cm between 'Blender, then convert' and 'convert, then Unreal'")
    print(f"PROOF {turned} placements against ue_loc / ue_quat written by the gate tower's own exporter: largest difference {worst['given']:.6f}")
    print(f"PROOF same corners seen by the Blender camera and by the Unreal camera: largest difference {worst['screen']:.6f} px; {seen} corners in the picture")
    uneven = [sum(abs(r["min_cm"][k] + r["max_cm"][k]) > 2.0 for r in listed.values()) for k in range(2)]
    print(f"PROOF {uneven[0]} meshes are lopsided in X and {uneven[1]} in Y by more than 2 cm: for these the size check itself would catch a mirror")
    flat = pw_fbx.determinant([[1, 0, 0], [0, -1, 0], [0, 0, 1]])
    print(f"PROOF determinant of the axis change {flat:+.0f} (the change of handedness, applied once to meshes and once to placements); every scale is above 0")
    return failures


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--art", required=True)
    ask.add_argument("--fbx", required=True)
    args = ask.parse_args()
    listed = {}
    for family in plan.families(args.fbx):
        listed.update(plan.manifest(args.fbx, family))
    failures = proof(args.fbx, listed)
    for part in PARTS:
        for label, rows in ((part, [r for r in placements(args.fbx) if r["part"] == part and not r["context"]]),
                            (part + " neighbours", [r for r in placements(args.fbx) if r["part"] == part and r["context"]])):
            if rows:
                pieces = {r["asset"] for r in rows}
                heavy = sorted(((sum(listed[a]["tris"] for a in [r["asset"] for r in rows] if a == p), p) for p in pieces), reverse=True)[:6]
                slots = {s for p in pieces for s in listed[p]["slots"]}
                print(f"PART {label}: {len(rows)} instances, {len(pieces)} meshes, {sum(listed[r['asset']]['tris'] for r in rows)} triangles placed, "
                      f"{sum(listed[p]['tris'] for p in pieces)} in memory, {len(slots)} surfaces; most: {[f'{p} {n}' for n, p in heavy]}")
    for name, cam in cameras().items():
        print(f"CAMERA {name}: at {[round(v, 1) for v in cam['location']]} cm, pitch {cam['pitch']:.3f}, yaw {cam['yaw']:.3f}, horizontal field {cam['fov']:.3f}")
    print("SUN", sun())
    for line in failures:
        print("PROBLEM", line)
    print("SCENE_BAD" if failures else "SCENE_OK")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
