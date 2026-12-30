"""A second test scene for pw_test_level.py: the bridge, the river bank, the vehicles and a wall with street goods, each from eye height and
from about 2 m. PW_SCENE=review puts it in the place of the scene of pw_scene.py (import_art.ps1 -Scene review).

It is built from the placement lists that the families wrote themselves. install() replaces what pw_test_level.py asks pw_scene for.
"""
import json
import os

import pw_plan as plan
import pw_scene as scene

FBX = os.environ["PW_FBX"]
base_dressing = scene.dressing


def read(name):
    with open(os.path.join(FBX, name), encoding="utf-8") as handle:
        return json.load(handle)


B, R, P = (0, 4000, 0), (1500, 4000, 5), (1000, 0, 0)  # origins of the bridge, the river bank and the wall with street goods
bridge = read("bridge/bridge_placement.json")["placements"]
bank = read("riverside/riverside_bank_placement.json")["pieces"]
decks = sorted((r["blender"]["location_m"][0], r["blender"]["location_m"][2]) for r in bridge if "deck_" in r["asset"])


def road(x):
    return min(decks, key=lambda d: abs(d[0] - x))[1]


def add(o, p): return [a + b for a, b in zip(o, p)]


def row(part, asset, at, q=None, uq=None):
    if uq is None: uq = (-q[0], q[1], -q[2], q[3])
    return dict(part=part, asset=asset, skin=None, context=False, scale=[1.0, 1.0, 1.0], given=None, at=at, turn=q, location=scene.to_unreal(at), quat=uq)


def placements(_fbx):
    out = [row("tram", "SM_transit_tram_static", (600, 0, 0), (0, 0, 0, 1))]
    for r in bridge:
        b = r["blender"]
        z, y = scene.quat_xyz((0, 0, b["yaw"])), scene.quat_xyz((0, -b["climb"], 0))
        q = (z[3]*y[0]+z[0]*y[3]+z[1]*y[2]-z[2]*y[1], z[3]*y[1]-z[0]*y[2]+z[1]*y[3]+z[2]*y[0], z[3]*y[2]+z[0]*y[1]-z[1]*y[0]+z[2]*y[3], z[3]*y[3]-z[0]*y[0]-z[1]*y[1]-z[2]*y[2])
        out.append(row("bridge", r["asset"], add(B, b["location_m"]), q))
    for r in bank:
        out.append(row("river", plan.asset_name(r["piece"]), add(R, r["at"]), scene.quat_xyz((r["pitch_x"], 0, r["rot_z"]))))
    return out


def dressing():
    out = [d for d in base_dressing() if not d[0].startswith("Town") and "corner_house" not in d[0] and "gate_tower" not in d[0]]
    out = [(a, b, "packed_earth", (600, 2000, c[2]), d, e) if a == "Ground/plain" else (a, b, s, c, d, e) for a, b, s, c, d, e in out]
    def box(label, s, lo, hi): out.append((label, "cube", s, [(a+b)/2 for a, b in zip(lo, hi)], 0, [b-a for a, b in zip(lo, hi)]))
    def put(asset, x, y, z=0.0, yaw=0): out.append(("Review/piece", asset, None, (x, y, z), yaw, (1, 1, 1)))
    for k in range(-8, 8):  # the wire over the track; without it the pole of the tram ends in the air
        put("SM_transit_wire_contact_10m", 600 + 10 * k, 0)
    # street vehicles and stop, in the tram street, on its wide side
    put("SM_transit_city_bus", 642, -6.5); put("SM_transit_minibus", 628, -6.5); put("SM_transit_stop_shelter", 652, 10.0, 0.15)
    # a wall with facade parts and the street goods in front of it
    px, py, _ = P
    box("Review/ground", "asphalt", (px-25, py-25, -.28), (px+25, py-3.0, 0)); box("Review/path", "footpath", (px-25, py-2.95, -.28), (px+25, py+2.2, .12))
    box("Review/wall", "wall_cream", (px-14, py+2.0, 0), (px+14, py+8, 7.2))
    g = .12
    for k in range(-7, 7):
        put("SM_facade_plinth_200", px+2*k+1, py+2.0, g); put("SM_facade_cornice_200", px+2*k+1, py+2.0, 6.98); put("SM_facade_floor_band_200", px+2*k+1, py+2.0, 3.4)
    put("SM_facade_shutter_closed_a", px-11, py+1.94, g); put("SM_facade_awning_canvas_260", px-11, py+1.94, g); put("SM_facade_sign_board_300", px-11, py+1.94, 2.95)
    put("SM_facade_house_door_single", px-8.2, py+1.94, .26); put("SM_facade_meter_board", px-6.9, py+1.94, 1.5); put("SM_facade_drain_pipe_300", px-6.1, py+2.0, .6); put("SM_facade_drain_pipe_300", px-6.1, py+2.0, 3.6); put("SM_facade_drain_pipe_foot", px-6.1, py+2.0, g)
    put("SM_facade_shutter_half_open", px-4.2, py+1.94, g); put("SM_facade_shop_canopy_tin_260", px-4.2, py+1.94, g); put("SM_facade_wall_conduit_bundle_300", px-2.6, py+2.0, .4)
    for x in (-11, -8, -4.5, -1, 2.5, 6, 9.5): put("SM_facade_window_barred", px+x, py+2.0, 4.3)
    for x in (-1, 9.5): put("SM_facade_window_barred", px+x, py+2.0, 1.2)
    put("SM_facade_blade_sign", px+1, py+2.0, 2.6)
    put("SM_street_tea_stall", px+3.2, py+.9, g); put("SM_street_vendor_stall", px+6.4, py+.9, g); put("SM_street_bench_street", px-.6, py+1.2, g)
    put("SM_street_bicycle", px-3, py-.6, g, 8); put("SM_street_goods_sack_stack", px-6.9, py+1.4, g); put("SM_street_goods_sack_open", px-7.6, py+.9, g)
    put("SM_street_handcart", px-9.5, py-4.5, 0, 15); put("SM_street_vendor_cart", px-1, py-4.2, 0, -10); put("SM_street_pole_transformer", px+8.6, py-2.2, g)
    put("SM_street_bus_shelter", px+11.6, py+.6, g); put("SM_street_bucket_plastic", px+1.6, py+.2, g); put("SM_street_slippers_pair", px-8.2, py+.9, g)
    put("SM_street_laundry_line_200", px-9.9, py+1.6, 6.3); put("SM_street_notice_board", px-.8, py-2.0, g, 0)
    # rivers and banks
    bx, by, _ = B
    box("Review/river", "street_water", (bx-243, by-900, -.2), (bx+243, by+900, 0))
    for a, b in ((-900, -242.4), (242.4, 900)): box("Review/bank", "packed_earth", (bx+a, by-900, -9), (bx+b, by+900, 1.1))
    rx, ry, rz = R
    box("Review/river", "street_water", (rx-250, ry-500, rz-4.6), (rx+250, ry-.5, rz-4.4)); box("Review/quay", "packed_earth", (rx-250, ry+.45, -.2), (rx+250, ry+200, rz-.02))
    return out

foot = lambda x: road(x) + .21 + 1.6
CAMS = {
 "tram": ("tram", (13, -13, 4.5), (0, 0, 1.6), 32.0),
 "tram_side": scene.CLOSER["tram_side"], "tram_inside": scene.CLOSER["tram_inside"], "shop_front": scene.CLOSER["shop_front"],
 "bus": ("tram", (52, -14, 2.0), (41.5, -5.5, 1.5), 24.0), "bus_close": ("tram", (46.5, -10.2, 1.62), (44, -7.8, 1.4), 24.0),
 "minibus": ("tram", (35, -12.5, 1.9), (27.5, -6, 1.3), 28.0), "shelter": ("tram", (55.2, 5.4, 1.62), (52, 9.9, 1.35), 26.0),
 "facade_wall": ("props", (-4.5, -7.5, 1.62), (-7.6, 2, 2.4), 24.0), "facade_close": ("props", (-6.2, -.6, 1.62), (-7.3, 2, 1.45), 24.0),
 "street_goods": ("props", (6.6, -7.6, 1.62), (3.2, 1.2, 1.5), 24.0), "tea_close": ("props", (2.2, -1.5, 1.62), (3.4, .9, 1.1), 26.0), "canopy": ("props", (-2.4, -1.4, 1.62), (-4.4, 2, 1.9), 22.0),
 "bridge_hero": ("bridge", (128, -112, 2.6), (196, 0, 33), 21.0), "bridge_footway": ("bridge", (92, -12.9, foot(92)), (30, -11.2, 12.4), 22.0),
 "bridge_road": ("bridge", (205, 3.2, foot(205)), (120, -1.5, 17), 20.0), "bridge_2m": ("bridge", (44, -13.9, foot(44)), (42.6, -11.6, 11.3), 26.0), "bridge_tower": ("bridge", (205, -13.5, foot(205)), (231, -9, 20), 20.0),
 "river_hero": ("river", (-23, -27, -2.3), (-1, 3, 1.9), 26.0), "river_gate": ("river", (-9.5, 1.6, 1.6), (.5, 13, 3.3), 24.0), "river_quay": ("river", (-12.6, 3.2, 1.6), (-24, 8.5, 2.2), 24.0),
 "river_step2m": ("river", (-4.6, -4.2, -.2), (-3.4, -1.2, -1.0), 30.0), "river_banyan": ("river", (22.4, -1.4, 1.6), (27, 6.5, 2.9), 26.0), "river_boats": ("river", (-7.9, -21.5, -2.7), (-3.5, -16.5, -3.6), 26.0)}


def install():
    scene.placements, scene.dressing, scene.CAMERAS = placements, dressing, CAMS
    scene.PARTS = dict(tram=((600, 0, 0), (13, -13, 4.5), (0, 0, 1.6), 32.0), bridge=(B, None, None, 0), river=(R, None, None, 0), props=(P, None, None, 0))
