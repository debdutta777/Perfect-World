"""How the practice mock-ups move. Builds no meshes.

Each clip is a function of time that returns a pose: {joint: (rx, ry, rz) added to the rest rotation in degrees, joint + "@": (x, y, z) added to
the rest place in metres}. Feet and fists on the floor are solved from where they must stand, so they do not slide: report() measures it.
A clip with speed is meant for a body that moves to -Y at exactly that speed; the clip itself stays on the spot.

export() writes every clip at 30 frames a second. The first number of a clip's marks is the moment its tell can be read."""
import json
import math
import os

from mathutils import Matrix, Vector

from kit_practice import FOOT_LEAN, HALF_HIP, HIP, L_FOOT, L_SHIN, L_THIGH, RUNNER, TOE_Z
from kit_practice_b import FIST_AT, FOOT_AT, H_FIST, H_FOOT, L_FORE, L_THIGH as RAM_THIGH, L_SHIN as RAM_SHIN, L_UP, RAM
from kit_practice_c import R, ROLLER
from kit_practice_lib import reach, rot, world

FPS = 30
TAU = math.tau


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def track(t, keys):
    """Smooth steps between (time, value) keys; a value may be a number or a tuple."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            k = ease((t - t0) / (t1 - t0))
            return tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k
    return keys[-1][1]


def shake(t, f, decay=0.0, t0=0.0):
    return math.sin(TAU * f * (t - t0)) * math.exp(-decay * (t - t0)) if t >= t0 else 0.0


def turned(m, joint_rest):
    """A rotation in the parent's frame as the numbers a pose holds: XYZ degrees on top of the rest rotation."""
    e = m.to_euler("XYZ")
    return tuple((math.degrees(a) - r + 180) % 360 - 180 for a, r in zip(e, joint_rest))


def limb(table, pose, names, end, la, lb, forward, foot=None, splay=0.0):
    """Solves a two-bone limb so that its end is at a world point. foot = (joint, length, lean, toe joint or None, toe pitch): the foot's end
    is at the point, and foot and toe keep their own pitch and point to -Y whatever the body does. splay turns the middle joint outwards
    (degrees about the line from hip to foot, + away from the body)."""
    hip, knee = names
    w = world(table, table[hip][1], pose)
    w3 = w.to_3x3()
    end = Vector(end)
    if foot:
        lean = math.radians(foot[2])
        end = end + Vector((0, -math.sin(lean) * foot[1], math.cos(lean) * foot[1]))
    v = w.inverted() @ end - Vector(table[hip][2])
    ry = math.degrees(math.atan2(-v.x, -v.z))
    a, k = reach((0, 0), (v.y, -math.hypot(v.x, v.z)), la, lb, forward)
    m = rot(a, ry, 0).to_3x3()
    if splay:
        side = 1 if table[hip][2][0] > 0 else -1
        m = Matrix.Rotation(math.radians(splay * side * forward), 3, v.normalized()) @ m
    pose[hip] = turned(m, table[hip][3])
    pose[knee] = turned(rot(k, 0, 0).to_3x3(), table[knee][3])
    if foot:
        above = w3 @ m @ rot(k, 0, 0).to_3x3()
        stand_ = rot(foot[2], 0, 0).to_3x3()
        pose[foot[0]] = turned(above.transposed() @ stand_, table[foot[0]][3])
        if foot[3]:
            pose[foot[3]] = turned(stand_.transposed() @ rot(foot[4], 0, 0).to_3x3(), table[foot[3]][3])


# ------------------------------------------------------------ Chalk Runner
STAND = {"r": (-HALF_HIP, HIP[1] - 0.03, TOE_Z), "l": (HALF_HIP, HIP[1] + 0.11, TOE_Z)}


def runner_leg(pose, s, ball, lean=FOOT_LEAN, toe=0.0, splay=0.0):
    limb(RUNNER, pose, (f"hip_{s}", f"knee_{s}"), ball, L_THIGH, L_SHIN, -1, (f"ankle_{s}", L_FOOT, lean, f"toe_{s}", toe), splay)


def crest(pose, up, spread=0.0):
    """up 0 = lying back, 1 = standing: the warning."""
    pose["crest_l"], pose["crest_r"] = (34 * up, 10 - 34 * up - spread, 0), (34 * up, -10 + 34 * up + spread, 0)


def tail(pose, a, b, lift=0.0):
    pose["tail_a"], pose["tail_b"] = (lift, 0, a), (lift * 0.6, 0, b)


def runner_gait(t, T, duty, stride, bob, lean, up, reach_out, out):
    f = (t / T) % 1.0
    pose = {"body": (lean + 3.5 * math.cos(2 * TAU * f), 4 * math.sin(TAU * f), 6 * math.sin(TAU * f + 0.4)),
            "body@": (0.018 * math.sin(TAU * f), 0, -0.075 + bob * math.cos(2 * TAU * (f - duty / 2 - 0.25)))}
    pose["prow"] = (-lean * 0.6 - 5 * math.cos(2 * TAU * f + 0.7), 0, -5 * math.sin(TAU * f + 0.4))
    crest(pose, up, 3 * math.sin(2 * TAU * f))
    tail(pose, -11 * math.sin(TAU * f), -17 * math.sin(TAU * f - 0.9), -8 + 5 * math.cos(2 * TAU * f + 1.2))
    ground = []
    for s, ph in (("r", 0.0), ("l", 0.5)):
        g = (f + ph) % 1.0
        x, mid = (-0.175 if s == "r" else 0.175), HIP[1] - reach_out
        if g < duty:
            k = g / duty
            ball = (x, mid + stride * (k - 0.5), TOE_Z)
            runner_leg(pose, s, ball, track(k, [(0, -44.0), (0.45, -30.0), (1, 26.0)]), 0.0, 6.0)
            ground.append((s, ball))
        else:
            k = (g - duty) / (1 - duty)
            y = mid + stride * 0.5 + track(k, [(0, 0.0), (0.18, 0.10), (0.80, -stride * 1.04), (1, -stride)])
            z = TOE_Z + 0.17 * math.sin(math.pi * k ** 0.75) ** 1.2 + 0.07 * math.sin(math.pi * k)
            wide = 1 + out * math.sin(math.pi * k ** 0.6)                              # the foot swings past the ribs, not through them
            runner_leg(pose, s, (x * wide, y, z), track(k, [(0, 26.0), (0.28, 78.0), (0.70, 6.0), (1, -44.0)]), track(k, [(0, 0.0), (0.25, 62.0), (0.75, 12.0), (0.92, -14.0), (1, 0.0)]), 6 + 45 * math.sin(math.pi * k))
        h = -math.cos(TAU * (g - 0.05))
        pose[f"shoulder_{s}"] = (11 * h - 38, 0, 0)                               # carried forward of the knees, blades pointing ahead
        pose[f"blade_{s}"] = (-8 * h + 14, 0, 0)
    return pose, ground


def runner_run(t):
    return runner_gait(t, 0.46, 0.34, 0.80, 0.040, 9, 0.10, 0.02, 0.60)


def runner_charge(t):
    """Head down, comb up, blades spread: it cannot turn now."""
    pose, g = runner_gait(t, 0.36, 0.30, 0.86, 0.046, 12, 1.0, 0.03, 0.45)
    for s, k in (("l", -1), ("r", 1)):
        a, b = pose[f"shoulder_{s}"], pose[f"blade_{s}"]
        pose[f"shoulder_{s}"] = (a[0] - 6, k * 45, 0)
        pose[f"blade_{s}"] = (b[0] * 0.5 + 12, 0, 0)
    return pose, g


def stand(pose, shift=None, lean=None, splay=0.0):
    out = []
    for s in ("r", "l"):
        d = (shift or {}).get(s, (0, 0, 0))
        q = tuple(a + b for a, b in zip(STAND[s], d))
        runner_leg(pose, s, q, (lean or {}).get(s, FOOT_LEAN), (lean or {}).get(s + "toe", 0.0), splay)
        if q[2] <= TOE_Z + 1e-6:
            out.append((s, q))
    return out


def runner_idle(t):
    """Never quite still: it weighs its prow from side to side and the comb rattles once."""
    a = TAU * t / 2.4
    pose = {"body": (2 + 1.5 * math.sin(a), 2 * math.sin(a), 5 * math.sin(a)), "body@": (0.022 * math.sin(a), 0, -0.030 + 0.012 * math.sin(2 * a))}
    pose["prow"] = (6 + 5 * math.sin(2 * a + 0.5), 5 * math.sin(a + 1), 14 * math.sin(a - 0.4))
    crest(pose, 0.05 + 0.10 * max(0, math.sin(a)) ** 6 * (1 + math.sin(a * 24)))
    tail(pose, 9 * math.sin(a - 0.8), 15 * math.sin(a - 1.6), 2 * math.sin(2 * a))
    pose["blade_l"], pose["blade_r"] = (5 * math.sin(a + 0.3), 0, 0), (5 * math.sin(a + 2.0), 0, 0)
    return pose, stand(pose)


def runner_tell(t):
    """1.10 s. Drops low, points the prow, raises the comb and rakes the floor twice with its left foot. Then it goes, straight."""
    low = track(t, [(0, 0.0), (0.30, 1.0), (0.95, 1.0), (1.10, 0.75)])
    pose = {"body": (2 + 13 * low, 0, 0), "body@": (-0.030 * low, 0.050 * low + track(t, [(0.90, 0.0), (1.10, -0.10)]), -0.030 - 0.135 * low)}
    pose["prow"] = (6 - 14 * low + 1.6 * low * shake(t, 11), 0, 0)
    crest(pose, track(t, [(0.12, 0.05), (0.42, 1.08), (0.55, 1.0)]) + 0.03 * low * shake(t, 13))
    tail(pose, 5 * low * shake(t, 5), 8 * low * shake(t, 5, 0, 0.03), 22 * low)
    for s, k in (("l", -1), ("r", 1)):
        pose[f"shoulder_{s}"], pose[f"blade_{s}"] = (-22 * low, k * 36 * low, 0), (18 * low, 0, 0)
    y = track(t, [(0.26, 0.0), (0.38, -0.20), (0.40, -0.20), (0.54, 0.07), (0.66, -0.20), (0.68, -0.20), (0.82, 0.07), (0.90, 0.07)])
    z = track(t, [(0.26, 0.0), (0.32, 0.10), (0.39, 0.0), (0.54, 0.0), (0.60, 0.10), (0.67, 0.0), (0.90, 0.0)])
    g = stand(pose, {"l": (0, y, z)}, {"l": track(t, [(0.26, FOOT_LEAN), (0.34, -46.0), (0.40, -46.0), (0.54, -12.0), (0.62, -46.0), (0.68, -46.0), (0.82, -12.0)])})
    return pose, [q for q in g if q[0] == "r"]                                  # the raking foot is meant to slide


def runner_skid(t):
    """0.90 s after a miss: both feet slide, the body pitches over them and rocks back. This is the opening."""
    k = track(t, [(0, 0.0), (0.16, 1.0), (0.45, 0.8), (0.90, 0.0)])
    pose = {"body": (track(t, [(0, 17.0), (0.14, -20.0), (0.42, 16.0), (0.90, 2.0)]), 4 * shake(t, 4, 3), track(t, [(0, 0.0), (0.4, 14.0), (0.9, 0.0)])), "body@": (0, 0.10 * k, -0.05 - 0.10 * k)}
    pose["prow"] = (track(t, [(0, -8.0), (0.18, 26.0), (0.50, -10.0), (0.90, 6.0)]), 0, -track(t, [(0, 0.0), (0.4, 14.0), (0.9, 0.0)]))
    crest(pose, track(t, [(0, 1.0), (0.5, 0.05)]))
    tail(pose, 18 * shake(t, 2.6, 2), 26 * shake(t, 2.6, 2, 0.06), track(t, [(0, -8.0), (0.18, 34.0), (0.6, 0.0)]))
    pose["shoulder_l"], pose["shoulder_r"] = (-30 * k, -24 * k, 0), (-30 * k, 24 * k, 0)
    y = track(t, [(0, 0.0), (0.12, -0.24), (0.50, -0.24), (0.86, 0.0)])
    stand(pose, {"r": (0, y, 0.06 * math.sin(math.pi * ease((t - 0.50) / 0.36)) if t > 0.5 else 0), "l": (0, y - 0.05 * k, 0)}, None, 26 * k)
    return pose, []


def runner_stagger(t):
    """0.70 s when a blow lands on its flank."""
    k = track(t, [(0, 0.0), (0.09, 1.0), (0.30, 0.5), (0.70, 0.0)])
    pose = {"body": (2 - 8 * k, 13 * k, 20 * k), "body@": (0.09 * k, 0.05 * k, -0.030 - 0.08 * k)}
    pose["prow"] = (6 - 22 * k, 16 * k, 30 * k + 4 * shake(t, 6, 5))
    crest(pose, 0.05 + 0.35 * abs(shake(t, 7, 5)))
    tail(pose, -26 * k, -34 * track(t, [(0.03, 0.0), (0.15, 1.0), (0.70, 0.0)]), 6 * k)
    pose["shoulder_l"], pose["shoulder_r"] = (30 * k, -20 * k, 0), (-34 * k, 30 * k, 0)
    return pose, stand(pose)


def runner_break(t):
    """1.00 s: the legs go, it falls on its keel, and is ready to be replaced by its pieces and dust."""
    k = track(t, [(0, 0.0), (0.42, 1.0)]) + 0.05 * abs(shake(t, 3.2, 6, 0.42))
    pose = {"body": (2 - 2 * k, 20 * k, 5 * k), "body@": (0.06 * k, -0.05 * k, -0.030 - 0.415 * min(k, 1))}
    pose["prow"] = (6 - 10 * k, -12 * k, 12 * k)
    crest(pose, 0.05 - 0.35 * k)
    tail(pose, 14 * k, 20 * k, -10 * k)
    pose["shoulder_l"], pose["shoulder_r"] = (-34 * k, -62 * k, 0), (-28 * k, 56 * k, 0)
    pose["blade_l"], pose["blade_r"] = (34 * k, 0, 0), (20 * k, 0, 0)
    stand(pose, {"r": (-0.16 * k, -0.20 * k, 0), "l": (0.20 * k, -0.02 * k, 0)}, {"r": FOOT_LEAN - 20 * k, "l": FOOT_LEAN - 24 * k}, 48 * k)
    return pose, []


# ------------------------------------------------------------ Slate Ram
FEET = {"arm_l": (0.50, *FIST_AT), "arm_r": (-0.50, *FIST_AT), "leg_l": (0.235, *FOOT_AT), "leg_r": (-0.235, *FOOT_AT)}
CHAIN = {"arm_l": ("shoulder_l", "elbow_l", L_UP, L_FORE, 1, ("wrist_l", H_FIST)), "arm_r": ("shoulder_r", "elbow_r", L_UP, L_FORE, 1, ("wrist_r", H_FIST)), "leg_l": ("hip_l", "knee_l", RAM_THIGH, RAM_SHIN, -1, ("ankle_l", H_FOOT)), "leg_r": ("hip_r", "knee_r", RAM_THIGH, RAM_SHIN, -1, ("ankle_r", H_FOOT))}


def ram_plant(pose, shifts=None, skip=(), tip=None):
    """tip: how much a fist or foot is tilted while it is in the air, in degrees."""
    out = []
    for n, q in FEET.items():
        if n in skip:
            continue
        d = (shifts or {}).get(n, (0, 0, 0))
        q = tuple(a + b for a, b in zip(q, d))
        a, b, la, lb, fw, (end, high) = CHAIN[n]
        limb(RAM, pose, (a, b), q, la, lb, fw, (end, high, (tip or {}).get(n, 0.0), None, 0.0))
        if d[2] <= 1e-6:
            out.append((n, q))
    return out


def ram_idle(t):
    a = TAU * t / 3.0
    pose = {"pelvis@": (0.012 * math.sin(a), 0, -0.030 + 0.008 * math.sin(2 * a)), "waist": (1.5 * math.sin(2 * a), 1.5 * math.sin(a), 3 * math.sin(a))}
    pose["head"] = (4 + 3 * math.sin(2 * a - 0.6), 3 * math.sin(a), 9 * math.sin(a - 0.5))
    return pose, ram_plant(pose)


def ram_walk(t):
    """A heavy walk: each fist leaves the floor just before the foot behind it comes down, so the foot never treads on it. 0.86 m/s."""
    T, duty, stride = 1.05, 0.62, 0.56
    f = (t / T) % 1.0
    pose = {"pelvis@": (0.026 * math.sin(TAU * f + 0.6), 0, -0.055 + 0.014 * math.cos(2 * TAU * f)), "pelvis": (2 * math.sin(2 * TAU * f), 3 * math.sin(TAU * f + 0.6), 5 * math.sin(TAU * f)),
            "waist": (2.0 * math.cos(2 * TAU * f), -4 * math.sin(TAU * f + 2.0), -9 * math.sin(TAU * f + 1.4))}
    pose["head"] = (5 - 4 * math.cos(2 * TAU * f + 0.8), 0, 5 * math.sin(TAU * f + 1.4))
    shifts, tip, ground = {}, {}, []
    for n, ph in (("leg_l", 0.0), ("arm_l", 0.90), ("leg_r", 0.5), ("arm_r", 0.40)):
        g = (f + ph) % 1.0
        fore = -0.02 if n[0] == "l" else 0.10
        if g < duty:
            shifts[n] = (0, fore + stride * (g / duty - 0.5), 0)
        else:
            k = (g - duty) / (1 - duty)
            shifts[n] = (0, fore + stride * (0.5 - ease(k)), (0.13 if n[0] == "l" else 0.17) * math.sin(math.pi * k) ** 1.3)
            tip[n] = track(k, [(0.08, 0.0), (0.45, 18.0), (0.80, 0.0)])
    ground = ram_plant(pose, shifts, tip=tip)
    return pose, ground


def ram_twist(pose, yaw):
    pose["pelvis"] = (pose.get("pelvis", (0, 0, 0))[0], 0, 0.28 * yaw)
    pose["waist"] = (pose.get("waist", (0, 0, 0))[0], pose.get("waist", (0, 0, 0))[1], 0.72 * yaw)


def ram_strike_arm(pose, lift, back, bend):
    """The right arm in the air: lift outward, back = shoulder pitch, bend = elbow."""
    pose["shoulder_r"] = (back - RAM["shoulder_r"][3][0], lift, 0)
    pose["elbow_r"] = (bend - RAM["elbow_r"][3][0], 0, 0)


def ram_tell(t):
    """1.20 s. The left fist steps across, the whole upper body winds to its right and the right fist goes up and back. Chalk runs from the joints."""
    k = track(t, [(0.10, 0.0), (0.85, 1.0), (0.95, 0.97), (1.20, 1.05)])
    pose = {"pelvis@": (-0.040 * k, 0.040 * k, -0.030 - 0.040 * k), "waist": (-4 * k, -7 * k, 0)}
    ram_twist(pose, -66 * k)
    pose["head"] = (4 + 10 * k + 0.8 * shake(t, 9), 0, 24 * k)                    # turned back towards the target as far as the shoulder lets it
    step = track(t, [(0.05, (0.0, 0.0, 0.0)), (0.22, (-0.12, -0.17, 0.10)), (0.42, (-0.40, -0.34, 0.0))])
    a, b = CHAIN["arm_r"][:2]
    g = ram_plant(pose, {"arm_l": step}, skip=("arm_r",) if t > 0.12 else ())
    if t > 0.12:
        up = track(t, [(0.16, 0.0), (0.85, 1.0), (1.20, 1.06)])
        m = dict(pose)
        q = ease((t - 0.12) / 0.36)                                                # first straight up off the floor, then out to the side
        ram_plant(m, {"arm_r": (-0.08 * q, 0.06 * q, 0.34 * q)}, skip=("arm_l", "leg_l", "leg_r"))
        s0, e0 = m[a][0] + RAM[a][3][0], m[b][0] + RAM[b][3][0]
        ram_strike_arm(pose, m[a][1] * (1 - up) + 74 * up, s0 * (1 - up) + 26 * up, e0 * (1 - up) - 58 * up)
        pose["shoulder_r"] = (*pose["shoulder_r"][:2], m[a][2] * (1 - up))
        pose["wrist_r"] = tuple(c * (1 - up) for c in m["wrist_r"])
    return pose, g


def ram_swing(t):
    """0.46 s. The fist sweeps from its right to its left at the height of a person's chest; 0.10 to 0.30 s can hit. Guard it."""
    y = track(t, [(0.0, -69.0), (0.06, -72.0), (0.30, 62.0), (0.46, 74.0)])
    pose = {"pelvis@": (track(t, [(0, -0.042), (0.30, 0.050)]), 0.040 - 0.10 * ease(t / 0.3), -0.072 - 0.02 * math.sin(math.pi * t / 0.46)), "waist": (track(t, [(0, -4.0), (0.22, 7.0), (0.46, 5.0)]), track(t, [(0, -7.0), (0.3, 3.0)]), 0)}
    ram_twist(pose, y)
    pose["head"] = (track(t, [(0, 14.0), (0.2, 2.0), (0.46, 12)]), 0, track(t, [(0, 25.2), (0.14, -20), (0.46, -25)]))
    ram_strike_arm(pose, track(t, [(0, 78.0), (0.12, 72.0), (0.30, 58.0), (0.46, 46.0)]), track(t, [(0, 28.0), (0.12, 34.0), (0.24, -34.0), (0.46, -46.0)]), track(t, [(0, -61.0), (0.14, -40.0), (0.24, -8.0), (0.46, -22.0)]))
    m, b = dict(pose), ease((t - 0.03) / 0.20)                                    # the left fist leaves the floor where the tell put it
    ram_plant(m, {"arm_l": (-0.40, -0.34, 0.30 * ease(t / 0.14))}, skip=("arm_r", "leg_l", "leg_r"))
    for n, end in (("shoulder_l", (44, -30, 0)), ("elbow_l", (-54, 0, 0)), ("wrist_l", (0, 0, 0))):
        pose[n] = tuple(x * (1 - b) + y_ * b for x, y_ in zip(m[n], end))
    return pose, ram_plant(pose, None, skip=("arm_l", "arm_r"))


def ram_recover(t):
    """1.10 s. Carried round by its own weight, it stands with its side open, then drags the arm back."""
    k = track(t, [(0.0, 1.0), (0.34, 1.06), (1.05, 0.0)])
    pose = {"pelvis@": (0.050 * k, -0.060 * k, -0.030 - 0.042 * k), "waist": (5 * k, 3 * k, 0)}
    ram_twist(pose, 74 * k)
    pose["head"] = (4 + 8 * k, 0, -25 * min(1, 1.6 * k))
    e = track(t, [(0.26, 0.0), (0.72, 1.0)])
    m, high = dict(pose), track(t, [(0.66, 0.34), (1.05, 0.0)])                   # both fists come round above the floor and are set down last
    g = ram_plant(m, {"arm_l": (0, 0, high), "arm_r": (0, 0, high)})
    for n in ("shoulder_r", "elbow_r", "wrist_r", "shoulder_l", "elbow_l", "wrist_l"):
        rest = RAM[n][3]
        start = {"shoulder_r": (-46 - rest[0], 46, 0), "elbow_r": (-22 - rest[0], 0, 0), "shoulder_l": (44, -30, 0), "elbow_l": (-54, 0, 0), "wrist_r": (0, 0, 0), "wrist_l": (0, 0, 0)}[n]
        pose[n] = tuple(a * (1 - e) + b * e for a, b in zip(start, m[n]))
        if n.startswith("elbow"):                                              # folded on the way back, so the fist clears the floor
            pose[n] = (pose[n][0] - 150 * e * (1 - e), *pose[n][1:])
        if n.startswith("shoulder"):                                           # and wide of the hips
            pose[n] = (pose[n][0] - (140 if n[-1] == "l" else 0) * e * (1 - e), pose[n][1] + (-200 if n[-1] == "l" else 60) * e * (1 - e), pose[n][2])
    for n in ("hip_l", "knee_l", "ankle_l", "hip_r", "knee_r", "ankle_r"):
        pose[n] = m[n]
    return pose, [q for q in g if q[0].startswith("leg")]


def ram_stagger(t):
    """0.80 s when a guard throws the swing back, or a heavy blow lands."""
    k = track(t, [(0, 0.0), (0.12, 1.0), (0.40, 0.55), (0.80, 0.0)])
    pose = {"pelvis@": (0, 0.060 * k, -0.030 - 0.050 * k), "pelvis": (-3 * k, 0, 0), "waist": (-12 * k, 2 * k, -14 * k)}
    pose["head"] = (4 + 3 * shake(t, 6, 5), 0, 0)
    lift = lambda a, b: track(t, [(0, 0.0), (a, 1.0), (b, 0.0)])
    return pose, ram_plant(pose, {"arm_r": tuple(c * lift(0.14, 0.46) for c in (-0.06, 0.05, 0.24)), "arm_l": tuple(c * lift(0.18, 0.52) for c in (0.05, 0.04, 0.16))})


def ram_break(t):
    """1.30 s: knees, then fists, then the whole stack comes down on its breast slab."""
    k = track(t, [(0, 0.0), (0.30, 0.35), (0.80, 1.0)]) + 0.03 * abs(shake(t, 3, 6, 0.80))
    k1 = min(k, 1.0)
    pose = {"pelvis@": (0, -0.02 * k, -0.030 - 0.26 * k1), "pelvis": (-2 * k, 3 * k, 0), "waist": (8 * k, -5 * k, 6 * k)}
    pose["head"] = (4 - 26 * k, 6 * k, 0)
    ram_plant(pose, {"arm_l": (0.34 * k1, -0.30 * k1, 0.03 * k1), "arm_r": (-0.30 * k1, -0.12 * k1, 0.03 * k1), "leg_l": (0.10 * k1, 0.12 * k1, 0.03 * k1), "leg_r": (-0.12 * k1, 0.16 * k1, 0.03 * k1)})
    return pose, []


# ------------------------------------------------------------ Old Roller
def roller(drum, bounce=0.0, pitch=0.0, jaw=0.0, claw=0.0, ta=0.0, tb=0.0, sway=0.0, side=0.0):
    """A drum that sways stands on one edge, so the frame rises by it. claw 0 = folded back, 1 = dug in. jaw in degrees up. The drum's own turning is in degrees; + rolls towards -Y."""
    return {"frame": (pitch, sway, 0), "frame@": (0, 0, bounce + 0.9 * abs(math.sin(math.radians(sway)))), "drum": (drum - pitch, 0, 0), "scraper": (-jaw, 0, 0), "claw_l": (34 - 34 * claw, 0, 0), "claw_r": (34 - 34 * claw, 0, 0),
            "tail_a": (ta, side, 0), "tail_b": (tb, 0, 0)}


def turn_of(metres):
    return math.degrees(metres / R)


def roller_idle(t):
    a = TAU * t / 3.6
    return roller(turn_of(0.045 * math.sin(a)), jaw=3 + 2 * math.sin(2 * a), ta=-6 + 4 * math.sin(a), tb=-8 + 7 * math.sin(a - 0.7), side=5 * math.sin(a + 1), claw=0.35), []


def roller_tell(t):
    """1.40 s. Claws down, tail up, jaw open: then the drum grinds on the spot and throws chalk. It leaves in the lane it points along."""
    k = track(t, [(0, 0.0), (0.45, 1.0), (1.28, 1.0), (1.40, 0.6)])
    spin = 0.0 if t < 0.50 else 620 * (t - 0.50) ** 1.5
    buzz = ease((t - 0.45) / 0.3)
    p = roller(spin, 0.003 * buzz * shake(t, 13), 1.5 * k + 0.5 * buzz * shake(t, 13, 0, 0.02), 40 * k + 2 * buzz * shake(t, 10), 0.35 + 0.65 * k, -6 - 22 * k + 14 * ease((t - 1.22) / 0.18), -8 - 34 * k + 22 * ease((t - 1.22) / 0.18), 0.5 * buzz * shake(t, 9),
               3 * buzz * shake(t, 5))
    return p, []


def roller_charge(t):
    """Loop of one turn of the drum: 4.40 m in 0.55 s, 8.0 m/s."""
    f = t / 0.55
    p = roller(360 * f, 0.010 * abs(math.sin(TAU * 3 * f)) + 0.004 * math.sin(TAU * 7 * f), 1.6 * math.sin(TAU * 2 * f), 14 + 6 * math.sin(TAU * 4 * f), 0.0, 10 + 4 * math.sin(TAU * 2 * f), 14 + 9 * math.sin(TAU * 2 * f - 0.9), 1.0 * math.sin(TAU * f), 5 * math.sin(TAU * f))
    return p, []


BRAKE_FROM, BRAKE_TIME = 8.0, 1.10


def roller_brake(t):
    """1.40 s. At the wall or the lane's end the claws rake the floor; the tail whips over. Its hubs stand still at 1.10 s: hit them now."""
    u = min(t, BRAKE_TIME)
    way = BRAKE_FROM * (u - u * u / 2 / BRAKE_TIME)
    k = track(t, [(0, 0.0), (0.14, 1.0), (1.00, 1.0), (1.40, 0.35)])
    p = roller(turn_of(way), 0.004 * k * shake(t, 15), 5 * k * (1 - t / 1.4) + 0.8 * k * shake(t, 11, 1.5), 14 + 20 * k * (1 - t / 1.6), k, track(t, [(0, 10.0), (0.35, 18.0), (0.90, -12.0), (1.40, -6.0)]), track(t, [(0, 14.0), (0.42, 17.0), (1.00, -20.0), (1.40, -8.0)]))
    return p, []


def roller_blinded(t):
    """1.50 s. The lens lamp's beam: it brakes short, rears its tail before itself and swings it about."""
    k = track(t, [(0, 0.0), (0.20, 1.0), (1.15, 1.0), (1.50, 0.0)])
    p = roller(turn_of(0.30 * ease(t / 0.35) - 0.42 * ease((t - 0.35) / 0.7)), 0.0, 6 * k * math.exp(-2 * t) - 2 * k, 30 * k, 0.35 + 0.35 * k, -6 + 18 * k + 5 * k * shake(t, 2.0), -8 + 22 * k + 8 * k * shake(t, 2.4), 1.5 * k * shake(t, 1.6), 24 * k * shake(t, 1.35))
    return p, []


def roller_wedged(t):
    """1.60 s. The drum meets the wedge: the frame pitches over it, falls back and the drum cannot turn. The longest opening."""
    k = track(t, [(0, 0.0), (0.16, 1.0), (0.46, 0.0)])
    p = roller(turn_of(track(t, [(0, 0.0), (0.12, 0.16), (0.40, 0.0), (0.80, 0.03), (1.2, 0.0)])), 0.10 * k, 9 * k + 2.0 * shake(t, 5, 5, 0.46), 14 * k + 8 * abs(shake(t, 6, 3, 0.46)), 0.5 * ease((t - 0.3) / 0.4), track(t, [(0, 10.0), (0.20, 18.0), (0.60, -16.0), (1.1, -4.0), (1.60, -6.0)]),
               track(t, [(0, 14.0), (0.26, 20.0), (0.70, -24.0), (1.60, -8.0)]), 0, 8 * shake(t, 2, 1.5, 0.3))
    return p, []


def roller_break(t):
    """1.40 s: the frame drops to its claws, the tail falls over the back, the jaw hangs."""
    k = track(t, [(0, 0.0), (0.50, 1.0)])
    fall = track(t, [(0.15, 0.0), (0.75, 1.0)]) + 0.05 * abs(shake(t, 3, 5, 0.75))
    return roller(turn_of(0.12 * k), 0, -3.0 * k, 2 * (1 - k), 0.35 * (1 - k), -6 + 31 * fall, -8 + 10 * fall, 0, 3 * fall), []


# ------------------------------------------------------------ the list
CLIPS = {  # family: (table, {clip: (function, seconds, loop, speed m/s, marks)})
    "runner": (RUNNER, {
        "idle": (runner_idle, 2.4, True, 0.0, {}), "run": (runner_run, 0.46, True, 0.80 / (0.34 * 0.46), {"foot_down_s": [0.0, 0.23]}),
        "tell": (runner_tell, 1.10, False, 0.0, {"readable_s": 0.40, "rake_s": [0.42, 0.70], "leaves_s": 1.10}), "charge": (runner_charge, 0.36, True, 0.86 / (0.30 * 0.36), {"foot_down_s": [0.0, 0.18]}),
        "skid": (runner_skid, 0.90, False, 0.0, {"open_s": [0.15, 0.85]}), "stagger": (runner_stagger, 0.70, False, 0.0, {}), "break": (runner_break, 1.00, False, 0.0, {"burst_s": 0.45})}),
    "ram": (RAM, {
        "idle": (ram_idle, 3.0, True, 0.0, {}), "walk": (ram_walk, 1.05, True, 0.56 / (0.62 * 1.05), {}), "tell_swing": (ram_tell, 1.20, False, 0.0, {"readable_s": 0.45, "leaves_s": 1.20}),
        "swing": (ram_swing, 0.46, False, 0.0, {"hits_s": [0.10, 0.30]}), "recover": (ram_recover, 1.10, False, 0.0, {"open_s": [0.0, 0.70]}), "stagger": (ram_stagger, 0.80, False, 0.0, {}),
        "break": (ram_break, 1.30, False, 0.0, {"burst_s": 0.80})}),
    "roller": (ROLLER, {
        "idle": (roller_idle, 3.6, True, 0.0, {}), "tell": (roller_tell, 1.40, False, 0.0, {"readable_s": 0.40, "grinds_s": [0.50, 1.28], "leaves_s": 1.40}), "charge": (roller_charge, 0.55, True, TAU * R / 0.55, {}),
        "brake": (roller_brake, 1.40, False, 0.0, {"from_speed_mps": BRAKE_FROM, "travel_m": round(BRAKE_FROM * BRAKE_TIME / 2, 3), "stands_s": BRAKE_TIME}), "blinded": (roller_blinded, 1.50, False, 0.0, {"open_s": [0.25, 1.15]}),
        "wedged": (roller_wedged, 1.60, False, 0.0, {"open_s": [0.46, 1.60]}), "break": (roller_break, 1.40, False, 0.0, {"burst_s": 0.80})}),
}
BLEND_IN = {"runner.charge": 0.13, "runner.skid": 0.13, "runner.break": 0.06, "ram.stagger": 0.06, "runner.stagger": 0.06}         # seconds of cross-fade the game needs into a clip; 0.10 for the rest
ENDS = {"runner": {"r": ("toe_r", (0, 0, 0)), "l": ("toe_l", (0, 0, 0))},
        "ram": {"arm_l": ("wrist_l", (0, 0, -H_FIST)), "arm_r": ("wrist_r", (0, 0, -H_FIST)), "leg_l": ("ankle_l", (0, 0, -H_FOOT)), "leg_r": ("ankle_r", (0, 0, -H_FOOT))}}


def report():
    """Slip of every planted foot against the floor, and the jump between the end and the start of loops."""
    lines = []
    for fam, (table, clips) in CLIPS.items():
        for name, (fn, sec, loop, speed, marks) in clips.items():
            n, worst_miss, worst_slip, last = max(2, round(sec * 120)), 0.0, 0.0, {}
            for i in range(n + 1):
                t = sec * i / n
                pose, ground = fn(min(t, sec - 1e-6) if loop else t)
                now = {}
                for foot, want in ground:
                    joint, off = ENDS[fam][foot]
                    q = world(table, joint, pose) @ Vector(off)
                    worst_miss = max(worst_miss, (q - Vector(want)).length)
                    now[foot] = q + Vector((0, -speed * t, 0))
                    if foot in last:
                        worst_slip = max(worst_slip, (now[foot] - last[foot]).to_2d().length * 120)
                last = now
            gap = 0.0
            if loop:
                a, b = fn(0.0)[0], fn(sec - 1e-7)[0]
                gap = max(abs((x - y + 180) % 360 - 180) if not k.endswith("@") else abs(x - y) * 100 for k in a for x, y in zip(a[k], b[k]))
            lines.append(f"CLIP {fam}.{name} {sec:.2f} s speed {speed:.2f} m/s, foot misses its mark by {worst_miss * 1000:.1f} mm at most, slips {worst_slip * 100:.1f} cm/s at most, loop gap {gap:.3f}")
    return lines


def joins():
    """The largest jump of any joint where one clip hands over to the next: degrees and centimetres."""
    out = []
    for fam, a, b in (("runner", "idle", "tell"), ("runner", "tell", "charge"), ("runner", "charge", "skid"), ("runner", "skid", "idle"), ("ram", "idle", "tell_swing"), ("ram", "tell_swing", "swing"),
                      ("ram", "swing", "recover"), ("ram", "recover", "idle"), ("roller", "idle", "tell"), ("roller", "tell", "charge"), ("roller", "charge", "brake"), ("roller", "brake", "idle")):
        table, clips = CLIPS[fam]
        p, q = clips[a][0](clips[a][1] - 1e-6)[0], clips[b][0](0.0)[0]
        worst = {}
        for n in {*p, *q}:
            if n == "drum":
                continue
            u, v = p.get(n, (0, 0, 0)), q.get(n, (0, 0, 0))
            worst[n] = max(abs(x - y) for x, y in zip(u, v)) * (100 if n.endswith("@") else 1)
        top = sorted(worst.items(), key=lambda i: -i[1])[:3]
        out.append(f"JOIN {fam} {a} -> {b}: " + ", ".join(f"{n} {d:.1f}{' cm' if n.endswith('@') else ' deg'}" for n, d in top))
    return out


def export(folder):
    """One JSON a being: joints with rest places, and clips as keys of rest rotation plus pose, in degrees and centimetres."""
    os.makedirs(folder, exist_ok=True)
    for fam, (table, clips) in CLIPS.items():
        out = dict(axes="Blender space: right-handed, Z up, front -Y, X to the being's left. Unreal: flip Y, and with it the sign of rx and rz", euler="XYZ (x first), local to the parent joint",
                   fps=FPS, joints={n: dict(part="kit.practice." + r[0] if r[0] else None, parent=r[1], place_cm=[round(c * 100, 3) for c in r[2]], rest_deg=[round(c, 3) for c in r[3]]) for n, r in table.items()}, clips={})
        for name, (fn, sec, loop, speed, marks) in clips.items():
            n = round(sec * FPS)
            poses = [fn(min(sec * i / n, sec - 1e-6) if loop else sec * i / n)[0] for i in range(n + 1)]
            keys = {}
            for j, row in table.items():
                if any(j in q for q in poses):
                    keys[j] = dict(rot_deg=[[round(a + b, 2) for a, b in zip(row[3], q.get(j, (0, 0, 0)))] for q in poses])
                if any(j + "@" in q for q in poses):
                    keys.setdefault(j, {})["place_cm"] = [[round((a + b) * 100, 2) for a, b in zip(row[2], q.get(j + "@", (0, 0, 0)))] for q in poses]
            out["clips"][name] = dict(seconds=sec, loop=loop, speed_mps=round(speed, 3), marks=marks, blend_in_s=BLEND_IN.get(f"{fam}.{name}", 0.10), note=(fn.__doc__ or "").strip(), frames=n + 1, keys=keys)
        path = os.path.join(folder, f"motion_{fam}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(out, f, separators=(",", ":"))
        print(f"MOTION {path} {len(clips)} clips {os.path.getsize(path) // 1024} KB", flush=True)
