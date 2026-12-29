"""Canal Works dungeon: checks the layout in Docs/GATE_DUNGEONS.md and draws its plan.

    python -I Tools/Dungeon/canal_works_plan.py            check only
    python -I Tools/Dungeon/canal_works_plan.py --draw     check, then write Docs/Images/gate-canal-works-plan.svg

Standard library only. Metres; x to the right, y inward from the tower door, z up. A design check, not
game data: the shipped layout belongs in Data/Content once its schema exists.
"""
import math
import os
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WALK, WADE = 1.40, 0.84                    # m/s: contract walk speed; wading at 60 percent (proposal)

# name: x0, y0, x1, y1, floor at y0, floor at y1, clear height, label
ROOMS = {
    "threshold": (-3, 0, 3, 5, 0.0, 0.0, 3.6, "1 Threshold"),
    "lane": (-2, 6, 2, 30, 0.0, -1.6, 9.0, "2 Folded Lane"),
    "yard": (-7, 31, 7, 43, -1.6, -1.6, 7.0, "3 Bell Yard"),
    "hall": (-24, 31, -8, 43, -1.6, -1.6, 8.0, "4 Pump Hall"),
    "gallery": (-6, 44, 6, 58, -1.6, -1.6, 6.0, "5 Sluice Gallery"),
    "culvert": (8, 34, 11, 62, -1.6, -1.6, 2.8, "6 Long Culvert"),
    "gauge": (12, 46, 20, 54, -1.4, -1.4, 3.4, "7 Gauge Room"),
    "drain": (-16, 44, -13, 66, -1.6, -1.6, 2.8, "8 Drain Passage"),
    "basin": (-10, 63, 12, 79, -1.6, -1.6, 10.0, "9 Settling Basin"),
}
# rooms joined, opening rectangle, clear height
DOORS = [
    ("threshold", "lane", (-1.4, 5, 1.4, 6), 3.0),
    ("lane", "yard", (-1.2, 30, 1.2, 31), 2.6),
    ("yard", "hall", (-8, 36, -7, 38), 2.4),
    ("yard", "culvert", (7, 36, 8, 38), 2.4),
    ("yard", "gallery", (-1.2, 43, 1.2, 44), 2.6),
    ("gallery", "basin", (-2.2, 58, -0.8, 63), 2.4),
    ("culvert", "basin", (8.8, 62, 10.2, 63), 2.4),
    ("culvert", "gauge", (11, 49, 12, 50.4), 2.4),
    ("hall", "drain", (-15.2, 43, -13.8, 44), 2.4),
    ("drain", "basin", (-13, 64, -10, 65.4), 2.4),
]
STANDS = {"lane": (0, 28), "yard": (4.5, 33), "hall": (-10.5, 41), "gauge": (18, 52), "basin": (0, 77)}
STATIONS = {"yard": (0, 39), "hall": (-18, 37), "gallery": (4.8, 56.5), "culvert": (9.5, 58), "basin": (0, 65.4)}
ARENA_CENTRE, ARENA_HALF = (0.0, 51.0), 4.6     # encounter +X is plan +y, encounter +Y is plan -x
EXIT_X, EXIT_Y = 4.3, (0.8, 2.2)
CHANNELS = [(-6, 46.4, -4.6, 55.6), (4.6, 46.4, 6, 55.6)]       # railed sluice channels, 0.9 m deep: no way round
POSTS, HOME = [(3.4, 50), (-3.4, 50)], (-1.5, 54.7)             # knock posts; where the minder stands

ROUTES = {
    "fighter: through the gallery": ["threshold", "lane", "yard", "gallery", "basin"],
    "engineer: hall and drain passage": ["threshold", "lane", "yard", "hall", "drain", "basin"],
    "medic: culvert and gauge room": ["threshold", "lane", "yard", "culvert", "gauge", "culvert", "basin"],
    "talker or non-fighter: culvert": ["threshold", "lane", "yard", "culvert", "basin"],
}

# Water. Section 4.4 in full:
#   - a station a person strikes calls the water for RING steps; only the last one struck counts;
#   - when no struck station is ringing the pump calls, because it never stops, unless it is muffled;
#   - each step one level leaves the fullest neighbouring room and enters the calling room, if that has space;
#   - hall and basin are neighbours only while the pump is muffled: the running pump holds the outfall hatch shut.
# The drain passage is the hall's outfall and always has the hall's level. The gauge room is dry.
WATER = ("yard", "hall", "gallery", "culvert", "basin")            # also the order used when two are equally full
AT = {n: i for i, n in enumerate(WATER)}
CAP = {"yard": 8, "hall": 3, "gallery": 3, "culvert": 3, "basin": 8}
START = (2, 3, 1, 2, 0)
PIPES = [("yard", "hall"), ("yard", "gallery"), ("yard", "culvert"), ("gallery", "basin"),
         ("culvert", "basin"), ("hall", "basin")]
STRUCK = ("yard", "gallery", "culvert", "basin")                   # the pump itself can only be muffled or freed
STEP, RING, GOAL = 20, 3, 6
WALKS = {"gallery": [("yard", "gallery"), ("gallery", "basin")],
         "hall": [("yard", "hall"), ("hall", "basin")],
         "culvert": [("yard", "culvert"), ("culvert", "gauge"), ("culvert", "basin")]}

errors, checks = [], 0


def check(ok, text):
    global checks
    checks += 1
    if not ok:
        errors.append(text)


def centre(r):
    return ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)


def overlap(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 1e-9 and min(a[3], b[3]) - max(a[1], b[1]) > 1e-9


def touches(door, room):
    """The opening shares a full edge with the room."""
    x0, y0, x1, y1 = door
    a, b, c, d = room[:4]
    return ((abs(y1 - b) < 1e-9 or abs(y0 - d) < 1e-9) and x0 >= a - 1e-9 and x1 <= c + 1e-9) or \
           ((abs(x1 - a) < 1e-9 or abs(x0 - c) < 1e-9) and y0 >= b - 1e-9 and y1 <= d + 1e-9)


def check_layout():
    names = list(ROOMS)
    for i, a in enumerate(names):
        ra = ROOMS[a]
        check(ra[6] >= 2.4, f"{a}: ceiling under 2.4 m")
        check(abs(ra[5] - ra[4]) / (ra[3] - ra[1]) <= 1 / 12, f"{a}: steeper than 1:12")
        for b in names[i + 1:]:
            check(not overlap(ra, ROOMS[b]), f"{a} overlaps {b}")
    for a, b, r, height in DOORS:
        check(touches(r, ROOMS[a]) and touches(r, ROOMS[b]), f"opening {a}-{b} does not join both rooms")
        width = (r[2] - r[0]) if (touches(r, ROOMS[a]) and (abs(r[3] - ROOMS[b][1]) < 1e-9)) else (r[3] - r[1])
        check(width >= 1.4 - 1e-9, f"opening {a}-{b} is {width:.2f} m wide")
        check(height >= 2.4, f"opening {a}-{b} is too low")
        for n in names:
            check(not overlap(r, ROOMS[n]), f"opening {a}-{b} cuts into {n}")
    for table in (STANDS, STATIONS):
        for n, (x, y) in table.items():
            r = ROOMS[n]
            check(r[0] + 0.5 <= x <= r[2] - 0.5 and r[1] + 0.5 <= y <= r[3] - 0.5, f"point outside {n}")
    # The threshold must fit the F shaft: an octagon with about 4.2 m clear apothem (estimate).
    check((3 + 2.5) / math.sqrt(2) <= 4.2, "threshold does not fit the shaft")
    g, (cx, cy) = ROOMS["gallery"], ARENA_CENTRE
    check(cx - ARENA_HALF >= g[0] and cx + ARENA_HALF <= g[2] and cy - ARENA_HALF >= g[1] and cy + ARENA_HALF <= g[3],
          "arena does not fit the gallery")
    check(abs(CHANNELS[0][0] - g[0]) < 1e-9 and abs(CHANNELS[0][2] - (cx - ARENA_HALF)) < 1e-9
          and abs(CHANNELS[1][0] - (cx + ARENA_HALF)) < 1e-9 and abs(CHANNELS[1][2] - g[2]) < 1e-9
          and all(abs(c[1] - (cy - ARENA_HALF)) < 1e-9 and abs(c[3] - (cy + ARENA_HALF)) < 1e-9 for c in CHANNELS),
          "a gap is left beside the fight square")
    check(STATIONS["gallery"][1] > cy + ARENA_HALF, "the chime can be reached before the minder")
    door = DOORS[5][2]
    check(abs(cx - EXIT_Y[1] - door[0]) < 1e-9 and abs(cx - EXIT_Y[0] - door[2]) < 1e-9, "exit strip misses the door")


def opening(a, b):
    return next(d[2] for d in DOORS if {d[0], d[1]} == {a, b})


def route_length(path):
    points = [(0, 0)]
    for a, b in zip(path, path[1:]):
        points += [centre(opening(a, b))]
        if b in STATIONS or b == "gauge":
            points += [STATIONS.get(b, STANDS.get(b))]
    return sum(math.dist(p, q) for p, q in zip(points, points[1:]))


def flow(levels, target, muffled):
    if target is None or levels[AT[target]] >= CAP[target]:
        return levels
    near = [b if a == target else a for a, b in PIPES if target in (a, b)
            and (muffled or {a, b} != {"hall", "basin"})]
    source = max(near, key=lambda n: (levels[AT[n]], -AT[n]))
    if levels[AT[source]] == 0:
        return levels
    out = list(levels)
    out[AT[source]] -= 1
    out[AT[target]] += 1
    return tuple(out)


def step(levels, ringing, left, muffled):
    """20 seconds pass. Returns the levels and what is still ringing."""
    if left:
        levels, left = flow(levels, ringing, muffled), left - 1
    elif not muffled:
        levels = flow(levels, "hall", muffled)
    return levels, ringing if left else None, left


def passable(levels, room):
    return room not in ("hall", "gallery", "culvert") or levels[AT[room]] <= 2


def walk_steps(a, b):
    """Steps needed from station to station, wading all the way: the slowest case."""
    spot = {**STATIONS, "gauge": STANDS["gauge"]}
    path = [a, "drain", b] if {a, b} == {"hall", "basin"} else [a, b]
    points = [spot[a]] + [centre(opening(p, q)) for p, q in zip(path, path[1:])] + [spot[b]]
    return math.ceil(sum(math.dist(p, q) for p, q in zip(points, points[1:])) / WADE / STEP)


def moves(state, ways):
    """What a player can do, each with the time it takes. State: levels, room, ringing, steps left, muffled, walk."""
    levels, room, ringing, left, muffled, walk = state

    def later(ring, count, quiet, to=None, more=0):
        l, r, c = step(levels, ring, count, quiet)
        if to and not more:                                        # arriving at a closed room means turning back
            return (l, to if passable(l, to) else room, r, c, quiet, None)
        return (l, room, r, c, quiet, (to, more) if to else None)

    if walk:
        yield "walk on", later(ringing, left, muffled, walk[0], walk[1] - 1)
        return
    yield "wait", later(ringing, left, muffled)
    yield "yard bell", later("yard", RING, muffled)                # Bikash rings it on call, or the player does
    if not passable(levels, room):
        return                                                     # on a dry stand until the water falls
    if room in STRUCK and room != "yard":
        yield f"strike {room}", later(room, RING, muffled)
    if room == "hall":
        yield "free the pump" if muffled else "muffle the pump", later(ringing, left, not muffled)
    for a, b in ways:
        if room in (a, b):
            to = b if a == room else a
            if passable(levels, to) and ({a, b} != {"hall", "basin"} or muffled):
                yield f"walk to {to}", later(ringing, left, muffled, to, walk_steps(a, b) - 1)


def explore(ways, demonstration, stations=STRUCK, may_muffle=True):
    """Every state that can be brought about. Returns counts, the quickest solution and the fewest strikes."""
    begin = (START, "yard", "yard" if demonstration else None, RING if demonstration else 0, False, None)
    came, edges, order = {begin: None}, {}, deque([begin])
    while order:
        s = order.popleft()
        edges[s] = []
        for name, n in moves(s, ways):
            struck = name.removeprefix("strike ").removesuffix(" bell") if "bell" in name or "strike" in name else None
            if (struck and struck not in stations) or (name == "muffle the pump" and not may_muffle):
                continue
            edges[s].append((name, n, 1 if struck else 0))
            if n not in came:
                came[n] = (s, name)
                order.append(n)
    done = [s for s in came if s[0][AT["basin"]] >= GOAL and s[1] == "basin" and not s[5]]
    back = {}
    for s, out in edges.items():
        for _, n, _ in out:
            back.setdefault(n, []).append(s)
    able, order = set(done), deque(done)
    while order:
        for p in back.get(order.popleft(), []):
            if p not in able:
                able.add(p)
                order.append(p)
    if not done:
        return came, 0, None, None, None
    fewest, order = {begin: 0}, deque([begin])
    while order:
        s = order.popleft()
        for _, n, cost in edges[s]:
            if fewest[s] + cost < fewest.get(n, 10 ** 6):
                fewest[n] = fewest[s] + cost
                (order.append if cost else order.appendleft)(n)
    plan, s = [], done[0]                                          # the first one reached is a quickest one
    while came[s]:
        s, name = came[s]
        plan.append(name)
    return came, len(able), len(plan), min(fewest[s] for s in done), plan[::-1]


def short(plan):
    out = []
    for name in plan:
        if name in ("wait", "walk on") and out and out[-1][0] in ("wait", name) or out and out[-1][0] == name == "wait":
            out[-1][1] += 1
        elif name == "walk on":
            out[-1][1] += 1
        else:
            out.append([name, 1])
    return ", ".join(f"{n} {c * STEP} s" for n, c in out)


def check_water():
    shut, everything = WALKS["hall"] + WALKS["culvert"], sum(WALKS.values(), [])
    levels = START
    for _ in range(50):
        levels, _, _ = step(levels, None, 0, False)
        check(levels == START, "the start is not at rest under the pump")
    print("demonstration bell, levels", dict(zip(WATER, START)))
    levels, ringing, left = START, "yard", RING
    for i in range(1, 8):
        levels, ringing, left = step(levels, ringing, left, False)
        print(f"  {i * STEP:3d} s {'bell' if i <= RING else 'pump'} {levels}")
    check(levels[AT["hall"]] == 3, "the pump does not take the hall back after the demonstration")
    for name, ways in [("gallery only", WALKS["gallery"]), ("hall only", WALKS["hall"]),
                       ("culvert only", WALKS["culvert"]), ("gallery shut", shut), ("all open", everything)]:
        for demonstration in (False, True):
            came, able, steps, strikes, plan = explore(ways, demonstration)
            check(able == len(came), f"{name}: {len(came) - able} states cannot finish")
            for s in came:
                check(sum(s[0]) == sum(START), "water is lost")
                check(all(0 <= s[0][AT[n]] <= CAP[n] for n in WATER), "a level is out of range")
                if ("yard", "gallery") not in ways:
                    check(s[0][AT["gallery"]] <= 1, "the gallery is deeper than 1 while the minder stands")
            check(strikes and strikes + demonstration >= 3, f"{name}: fewer than three strikes are enough")
            print(f"{name}{', after the demonstration' if demonstration else ''}: {able} of {len(came)} states can finish; "
                  f"quickest {steps * STEP} s, fewest strikes {strikes}")
            if demonstration:
                print("  quickest:", short(plan))
    # No single station is enough on any way unless the pump is muffled, and the hall way needs the muffling.
    for only in STRUCK:
        _, able, *_ = explore(everything, True, (only,), False)
        check(able == 0, f"{only} alone solves it")
    came, able, *_ = explore(WALKS["hall"], True, STRUCK, False)
    check(able == 0, "the hall way works without the engineer's task")
    print("one station alone, pump running: never enough; hall way without muffling: never open")
    # Somebody who knows the rule but not the best order: strike, listen until it is quiet, go to the next room.
    for room in ("gallery", "culvert"):
        levels, ringing, left, seconds = START, "yard", RING, 0
        queue = [("yard", walk_steps("yard", room))] + [(room, walk_steps(room, "basin")), ("basin", walk_steps(room, "basin"))] * 20
        for here, walk in queue:
            if here != "yard":
                ringing, left = here, RING
            for _ in range(RING + walk):
                levels, ringing, left = step(levels, ringing, left, False)
                seconds += STEP
                if levels[AT["basin"]] >= GOAL:
                    break
            if levels[AT["basin"]] >= GOAL:
                break
        over = levels[AT["basin"]] >= GOAL
        print(f"waiting out every sound, {room} and basin in turn: "
              + (f"{seconds} s" if over else f"still not finished after {seconds} s, levels {levels}"))
    for a, b in everything:
        print(f"  {a} to {b}: {walk_steps(a, b) * STEP} s in the model")


def draw(path):
    s, ox, oy = 11, 27.5, 82
    px = lambda x: (x + ox) * s
    py = lambda y: (oy - y) * s
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {int(51 * s)} {int(90 * s)}" font-family="sans-serif">',
           f'<title>Canal Works dungeon, plan</title><rect width="100%" height="100%" fill="#f4f1ea"/>']

    def rect(r, fill, stroke="#33413f", width=2, extra=""):
        out.append(f'<rect x="{px(r[0]):.1f}" y="{py(r[3]):.1f}" width="{(r[2] - r[0]) * s:.1f}" height="{(r[3] - r[1]) * s:.1f}" '
                   f'fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>')

    def text(x, y, t, size=12, anchor="middle", weight="normal"):
        out.append(f'<text x="{px(x):.1f}" y="{py(y):.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="#1d2625">{t}</text>')

    for n, r in ROOMS.items():
        rect(r, {"threshold": "#dcd6c8", "gauge": "#e6dfcd"}.get(n, "#cfdcd8" if n in WATER or n == "drain" else "#e6dfcd"))
    for _, _, r, _ in DOORS:
        rect(r, "#ffffff", width=1)
    rect((-6, 67, 8, 75), "#c3d3cf", width=1)                                   # open water of the basin
    rect((-3.5, 34, 3.5, 36.6), "#8fb3ad", width=1)                             # sunk court of the yard
    rect((ARENA_CENTRE[0] - ARENA_HALF, ARENA_CENTRE[1] - ARENA_HALF, ARENA_CENTRE[0] + ARENA_HALF, ARENA_CENTRE[1] + ARENA_HALF),
         "none", "#a4552f", 1.5, 'stroke-dasharray="6 4"')
    for c in CHANNELS:
        rect(c, "#8fb3ad", width=1)
    ey = ARENA_CENTRE[1] + ARENA_HALF                                           # far rail with its one gap
    for a, b in ((-4.6, -2.2), (-0.8, 4.6)):
        out.append(f'<line x1="{px(a):.1f}" y1="{py(ey):.1f}" x2="{px(b):.1f}" y2="{py(ey):.1f}" stroke="#a4552f" stroke-width="4"/>')
    for x, y in POSTS:
        out.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="4" fill="#a4552f"/>')
    out.append(f'<rect x="{px(HOME[0] - .65):.1f}" y="{py(HOME[1] + .25):.1f}" width="{1.3 * s:.1f}" height="{.5 * s:.1f}" fill="#33413f"/>')
    for x, y in STATIONS.values():
        out.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="6" fill="#b8862b" stroke="#33413f"/>')
    for x, y in STANDS.values():
        out.append(f'<rect x="{px(x) - 6:.1f}" y="{py(y) - 6:.1f}" width="12" height="12" fill="#ffffff" stroke="#33413f" stroke-width="2"/>')
    label = {"threshold": None, "lane": None, "yard": (-3.6, 41.4), "hall": (-16, 33), "gallery": (0, 52), "gauge": (16, 50),
             "basin": (1, 71), "culvert": None, "drain": None}
    for n, at in label.items():
        if at:
            text(*at, ROOMS[n][7], 12, weight="bold")
            r = ROOMS[n]
            text(at[0], at[1] - 1.3, f"{r[2] - r[0]:g} x {r[3] - r[1]:g} m", 10)
    text(4, 3, "1 Threshold", 12, "start", "bold")
    text(4, 1.7, "6 x 5 m, inside the tower", 10, "start")
    text(3, 18, "2 Folded Lane", 12, "start", "bold")
    text(3, 16.7, "4 x 24 m, falls 1.6 m", 10, "start")
    text(12, 58, "6 Long Culvert", 12, "start", "bold")
    text(12, 56.7, "3 x 28 m, no opponent", 10, "start")
    text(-17, 56, "8 Drain Passage", 12, "end", "bold")
    text(-17, 54.7, "3 x 22 m", 10, "end")
    text(0, -1.4, "tower door", 11)
    y = -3.6
    out.append(f'<rect x="{px(-26) - 6}" y="{py(y) - 10}" width="12" height="12" fill="#ffffff" stroke="#33413f" stroke-width="2"/>')
    text(-24.8, y, "dry stand, automatic checkpoint", 11, "start")
    out.append(f'<circle cx="{px(-8.5)}" cy="{py(y) - 4}" r="6" fill="#b8862b" stroke="#33413f"/>')
    text(-7.4, y, "sounding station", 11, "start")
    out.append(f'<line x1="{px(3)}" y1="{py(y) - 4}" x2="{px(5)}" y2="{py(y) - 4}" stroke="#a4552f" stroke-width="2" stroke-dasharray="6 4"/>')
    text(5.6, y, "optional encounter; dots: knock posts", 11, "start")
    out.append(f'<rect x="{px(-6.7):.1f}" y="{py(-6) - 6:.1f}" width="14.3" height="6" fill="#33413f"/>')
    text(-4.8, -6.4, "sluice minder at its gap; thick line: rail", 11, "start")
    out.append(f'<line x1="{px(-26)}" y1="{py(-6)}" x2="{px(-16)}" y2="{py(-6)}" stroke="#1d2625" stroke-width="3"/>')
    text(-15.4, -6.4, "10 m", 11, "start")
    out.append("</svg>")
    temporary = path.with_suffix(".tmp")
    temporary.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    os.replace(temporary, path)


check_layout()
area = sum((r[2] - r[0]) * (r[3] - r[1]) for r in ROOMS.values())
print(f"rooms {len(ROOMS)}, openings {len(DOORS)}, floor {area:.0f} m2")
for name, path in ROUTES.items():
    m = route_length(path)
    print(f"{name}: {m:.0f} m one way, {m / WALK:.0f} s walking, {m / WADE:.0f} s wading all the way")
check_water()
print(f"checks {checks}, failures {len(errors)}")
for e in errors:
    print("FAIL", e)
if errors:
    sys.exit(1)
if "--draw" in sys.argv:
    target = ROOT / "Docs" / "Images" / "gate-canal-works-plan.svg"
    draw(target)
    print("wrote", target)
