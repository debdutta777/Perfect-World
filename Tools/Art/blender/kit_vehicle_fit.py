"""Small fittings shared by the vehicles: steering wheels, wipers, number plates, lamps and mirrors."""
import math

from mathutils import Vector

from kit_vehicle_lib import place, sweep

CHROME, BLACK, GLASS = "vehicle_chrome", "vehicle_chassis_black", "vehicle_glass"


def steering_wheel(p, at, radius=0.20, tilt=62, mat="plastic_black", spokes=3):
    """A thin-rimmed wheel whose column leans back toward the driver."""
    obs = [p.tube([(radius * math.cos(a * math.pi / 24), radius * math.sin(a * math.pi / 24), 0) for a in range(48)], 0.0105, mat, sides=12, closed=True)]
    for k in range(spokes):
        a = math.pi / 2 + k * 2 * math.pi / spokes
        obs.append(p.tube([(0.03 * math.cos(a), 0.03 * math.sin(a), -0.022), (radius * 0.6 * math.cos(a), radius * 0.6 * math.sin(a), -0.012), (radius * math.cos(a), radius * math.sin(a), 0)],
                          0.0065, CHROME, sides=8))
    obs.append(p.lathe([(0, 0.006), (0.030, 0.004), (0.040, -0.006), (0.040, -0.030), (0.022, -0.050), (0.018, -0.42), (0, -0.42)], mat, sides=28))
    return place(obs, at, (0, -(90 - tilt), 0))


def wiper(p, base, tip, up, mat=BLACK):
    """Arm, hinge and blade lying on a screen."""
    base, tip, up = Vector(base), Vector(tip), Vector(up)
    p.cylinder(base - up * 0.01, base + up * 0.018, 0.011, mat, sides=16)
    p.tube([base + up * 0.014, base.lerp(tip, 0.55) + up * 0.022, tip + up * 0.012], 0.004, mat, sides=8)
    along = (tip - base).cross(up).normalized()
    a, b = tip - along * 0.0 - (tip - base).normalized() * 0.16, tip + (tip - base).normalized() * 0.16
    sweep(p, [a + up * 0.004, b + up * 0.004], up, [(-0.002, -0.006), (0.002, -0.006), (0.0045, 0.004), (0.0045, 0.008), (-0.0045, 0.008), (-0.0045, 0.004)], mat)


def plate(p, at, size, face=1, tilt=0.0):
    """A blank number plate on its bracket; the face is the slot sign_face."""
    w, h = size
    s = 1 if face > 0 else -1
    a = p.box((0.0, -w / 2, 0), (0.0035, w / 2, h), "sign_face", bevel=0.0012, segments=1)
    b = p.box((-0.006, -w / 2 - 0.006, -0.006), (-0.0005, w / 2 + 0.006, h + 0.006), BLACK, bevel=0.002)
    c = [p.cylinder((0.003, y, h / 2), (0.0062, y, h / 2), 0.005, "steel_bare", sides=12) for y in (-w * 0.44, w * 0.44)]
    place([a, b, *c], at, (0, -tilt, 0 if s > 0 else 180))


def round_lamp(p, at, r, lens="vehicle_lamp_head", depth=0.07, rim=CHROME, bulb=True, sides=48, yaw=0.0, sx=1):
    """A round lamp facing +X: bezel, reflector bowl, bulb and a domed glass; small ones carry a solid coloured lens."""
    obs = [p.lathe([(r * 0.93, -depth), (r * 1.02, -depth), (r * 1.09, -0.012), (r * 1.10, 0.0), (r * 1.05, 0.011), (r * 0.97, 0.012), (r * 0.94, 0.004), (r * 0.93, -0.01)], rim, sides=sides)]
    if bulb:
        obs.append(p.lathe([(0.0, -r * 0.62), (r * 0.30, -r * 0.55), (r * 0.62, -r * 0.34), (r * 0.94, 0.0)], CHROME, sides=sides))
        obs.append(p.lathe([(0.0, -r * 0.10), (r * 0.16, -r * 0.14), (r * 0.24, -r * 0.30), (r * 0.20, -r * 0.54), (0, -r * 0.56)], lens, sides=24))
        obs.append(p.lathe([(0.0, r * 0.22), (r * 0.35, r * 0.19), (r * 0.70, r * 0.10), (r * 0.95, 0.004), (r * 0.95, 0.0), (r * 0.70, r * 0.075), (r * 0.35, r * 0.165), (0, r * 0.195)], GLASS, sides=sides))
        for k in range(-3, 4):
            y = k * r * 0.235
            h = math.sqrt(max(0.0, (r * 0.88) ** 2 - y * y))
            obs.append(p.box((-h, y - 0.0012, 0.0), (h, y + 0.0012, 0.002), GLASS, bevel=0))
            place(obs[-1], (0, 0, r * 0.05))
    else:
        obs.append(p.lathe([(0.0, r * 0.45), (r * 0.40, r * 0.40), (r * 0.72, r * 0.24), (r * 0.95, 0.0), (r * 0.95, -0.01)], lens, sides=sides))
    place(obs, (0, 0, 0), (0, 90, 0))
    return place(obs, at, (0, 0, yaw))


def wing_mirror(p, foot, head, size=(0.085, 0.055), oval=True):
    """A stalk mirror whose glass faces backward (-X)."""
    foot, head = Vector(foot), Vector(head)
    p.lathe([(0, 0.010), (0.014, 0.008), (0.020, 0.0), (0.020, -0.006)], CHROME, sides=20, origin=foot)
    p.tube([foot, foot.lerp(head, 0.5) + Vector((0.01, 0, 0.01)), head + Vector((0.012, 0, -size[1] * 0.6))], 0.0055, CHROME, sides=10)
    shell = p.lathe([(0, 0.030), (0.45, 0.027), (0.80, 0.017), (0.97, 0.004), (1.0, -0.004), (0.96, -0.008), (0.93, -0.004)], CHROME, sides=40)
    glass = p.lathe([(0.0, -0.0035), (0.94, -0.0035), (0.94, -0.003)], CHROME, sides=40)
    for ob in (shell, glass):
        for v in ob.data.vertices:
            v.co.x, v.co.y = v.co.x * size[1], v.co.y * size[0]
    place([shell, glass], (0, 0, 0), (0, 90, 0))
    place([shell, glass], head, (0, 0, 0))
