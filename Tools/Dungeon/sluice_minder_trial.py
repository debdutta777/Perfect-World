"""Paper trial of encounter.canal.sluice_minder (Docs/GATE_DUNGEONS.md section 5.7).

    python -I Tools/Dungeon/sluice_minder_trial.py

Standard library only, about a minute and a half; add a number for fewer starts. Not game code and not the project's combat rules: a small separate
model of this one opponent, with the limits of REALISM_AND_COMBAT_PLAN.md 4.3 that touch it (20 ms ticks, walk speed,
lunge, turn rate, no turning in the last 6 ticks, one pin per opening, reset after 9000 ticks). It does not model
dodge, parry, the camera or a person. Millimetres, degrees, ticks. X points at the far door, Y to the left on the plan.
"""
import math
import random
import sys

HALF, BODY = 4600, 340                       # fight square, player body radius
EXIT_X, EXIT_Y = 4300, (800, 2200)           # the only gap in the far rail
HOME, POSTS = (3700, 1500), ((-1000, -3400), (-1000, 3400))
WALK, TURN_RATE, WIDE = 14, 1.8, 650         # minder: 0.7 m/s, 90 degrees a second, body radius
RING, LISTEN, IDLE = 500, 1300, 40           # a knock lasts 10 s; how near it must get; pause between moves
OPEN, PINS, PIN_ARC, PIN_REACH = 110, 3, 160, 1500
QUIET = 40                                   # 2.0 m/s: anything faster splashes and counts as a knock
METER, STAMINA = 100000, 100000
# name: warning, active, recovery, reach, half angle, damage, can be guarded, lunge in all
MOVES = {"turn": (60, 14, 90, 2200, 100, 16000, True, 0),
         "step": (45, 8, 45, 2200, 15, 12000, True, 500),
         "seat": (60, 6, 60, 1500, 180, 12000, False, 0)}
GUARD_SPEED, GUARD_COST, STRIKE = 14, 3000, (10, 4, 14)


def gap(a, b):
    return abs((a - b + 180) % 360 - 180)


def bearing(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def toward(a, b, step):
    d = math.dist(a, b)
    return b if d <= step else (a[0] + (b[0] - a[0]) * step / d, a[1] + (b[1] - a[1]) * step / d)


class Fight:
    def __init__(self):
        self.p, self.m, self.face = (-3000.0, 0.0), HOME, 180.0
        self.meter, self.stamina, self.rest = METER, STAMINA, 0
        self.noise, self.ring = None, 0
        self.phase, self.move, self.t, self.idle = "idle", None, 0, IDLE
        self.open, self.used, self.pins, self.hit = 0, False, 0, False
        self.guard, self.strike, self.knock = False, 0, 0
        self.tick, self.hits, self.end = 0, 0, None

    def sound(self, where):
        self.noise, self.ring = where, RING

    def turn_to(self, where):
        want = bearing(self.m, where)
        d = (want - self.face + 180) % 360 - 180
        self.face += max(-TURN_RATE, min(TURN_RATE, d))

    def step(self, goal, speed, guard=False, strike=False, knock=None):
        """One 20 ms tick. goal is where the player wants to walk."""
        self.tick += 1
        # the player
        if guard and not self.guard:
            if self.stamina < GUARD_COST:
                guard = False
            else:
                self.stamina -= GUARD_COST
        self.guard = guard and not self.strike and not self.knock
        self.rest = 0 if self.guard or self.strike else self.rest + 1
        if self.rest > 40:
            self.stamina = min(STAMINA, self.stamina + 500)
        if self.strike:
            self.strike += 1
            if self.strike == STRIKE[0] and self.open and not self.used and math.dist(self.p, self.m) <= PIN_REACH \
                    and gap(bearing(self.m, self.p), self.face + 180) <= PIN_ARC / 2:
                self.pins, self.used = self.pins + 1, True
                self.sound(self.p)                                   # a pulled pin rings too
            if self.strike > sum(STRIKE):
                self.strike = 0
        elif self.knock:
            self.knock -= 1
            if not self.knock:
                self.sound(self.post)
        elif strike and self.stamina >= 9000:
            self.strike, self.stamina = 1, self.stamina - 9000
        elif knock and math.dist(self.p, knock) <= 1000:
            self.knock, self.post = 15, knock
        else:
            pace = min(speed, GUARD_SPEED) if self.guard else speed
            q = toward(self.p, goal, pace)
            inside = EXIT_Y[0] + BODY / 2 <= q[1] <= EXIT_Y[1] - BODY / 2
            q = (max(-HALF, min(HALF if inside else HALF - BODY, q[0])), max(-HALF + BODY, min(HALF - BODY, q[1])))
            if math.dist(q, self.m) >= WIDE + BODY or math.dist(q, self.m) > math.dist(self.p, self.m):
                if math.dist(q, self.p) > QUIET:
                    self.sound(q)
                self.p = q
        # the minder
        self.ring = max(0, self.ring - 1)
        self.open = max(0, self.open - 1)
        self.idle = max(0, self.idle - 1)
        d = math.dist(self.p, self.m)
        if self.phase == "idle":
            target = self.noise if self.ring else HOME
            if math.dist(self.m, target) > (LISTEN - 200 if self.ring else 5):
                self.turn_to(target)
                q = toward(self.m, target, WALK)
                if gap(bearing(self.m, target), self.face) < 60 and math.dist(q, self.p) >= WIDE + BODY:
                    self.m = q
            else:
                self.turn_to(self.p if d < 3000 else (-HALF, 0) if not self.ring else target)
            if not self.idle:
                if self.ring and math.dist(self.m, self.noise) <= LISTEN:
                    self.begin("turn")
                elif d <= 1300:
                    self.begin("seat")
                elif d <= 2500 and gap(bearing(self.m, self.p), self.face) <= 35:
                    self.begin("step")
        else:
            tell, active, recovery, reach, half, damage, soft, lunge = MOVES[self.move]
            self.t += 1
            if self.t <= tell - 6:
                self.turn_to(self.noise if self.move == "turn" else self.p)
            elif tell < self.t <= tell + active:
                if lunge:
                    a = math.radians(self.face)
                    q = (self.m[0] + math.cos(a) * lunge / active, self.m[1] + math.sin(a) * lunge / active)
                    if math.dist(q, self.p) >= WIDE + BODY:
                        self.m = (max(-HALF + WIDE, min(HALF - WIDE, q[0])), max(-HALF + WIDE, min(HALF - WIDE, q[1])))
                if not self.hit and math.dist(self.p, self.m) <= reach and gap(bearing(self.m, self.p), self.face) <= half:
                    self.hit = True
                    if self.guard and soft:                          # the guard always faces the minder in this model
                        self.stamina -= damage * 4 // 5
                        damage //= 5
                        if self.stamina <= 0:
                            self.stamina, self.guard = 0, False
                    else:
                        self.hits += 1
                    self.meter = max(0, self.meter - damage)
            elif self.t == tell + active + 1 and self.move == "turn":
                self.open, self.used, self.ring = OPEN, False, 0      # the knock has been answered
            if self.t >= tell + active + recovery:
                self.phase, self.idle = "idle", IDLE
        if self.pins >= PINS:
            self.end = "settled"
        elif not self.meter:
            self.end = "lost"
        elif self.p[0] >= EXIT_X and EXIT_Y[0] <= self.p[1] <= EXIT_Y[1]:
            self.end = "passed"
        elif self.tick >= 9000:
            self.end = "no result"
        assert abs(self.p[0]) <= HALF and abs(self.p[1]) <= HALF and abs(self.m[0]) <= HALF and abs(self.m[1]) <= HALF
        assert 0 <= self.meter <= METER and 0 <= self.stamina <= STAMINA

    def begin(self, move):
        self.phase, self.move, self.t, self.hit = "tell", move, 0, False


class Player:
    """mode: wait, stand, guard, settle, pass, push. miss: share of warnings not noticed at all."""
    def __init__(self, mode, speed, react, miss, rng):
        self.mode, self.speed, self.react, self.miss, self.rng = mode, speed, react, miss, rng
        self.side, self.seen, self.late, self.blind, self.called = rng.randrange(2), 0, react, False, False

    def act(self, f):
        warned = f.phase == "tell" and f.t <= MOVES[f.move][0] + MOVES[f.move][1]
        if warned and f.t <= 1:
            self.late, self.blind = self.react + self.rng.randint(-5, 5), self.rng.random() < self.miss
        away = math.radians(bearing(f.m, f.p))
        out = (f.m[0] + math.cos(away) * 3000, f.m[1] + math.sin(away) * 3000)
        if self.mode == "wait":
            return f.p, 0
        if self.mode == "stand":
            return (1700, 1500), self.speed
        if self.mode == "guard":
            return ((1700, 1500), self.speed, math.dist(f.p, (1700, 1500)) < 50)
        if self.mode == "push":
            return (4600, 1500), self.speed
        if warned and f.t >= self.late and not self.blind:
            tell, active, _, reach, half, _, soft, lunge = MOVES[f.move]
            danger = math.dist(f.p, f.m) <= reach + lunge + 150 and gap(bearing(f.m, f.p), f.face) <= half + 15
            if danger:
                return out, self.speed, soft
        # behind the minder, just out of reach of the turn
        back = math.radians(f.face + 180)
        behind = (f.m[0] + math.cos(back) * 1250, f.m[1] + math.sin(back) * 1250)
        if self.mode == "settle" and f.open > 15 and not f.used:
            if math.dist(f.p, f.m) <= PIN_REACH - 100 and gap(bearing(f.m, f.p), f.face + 180) < 70:
                return f.p, 0, False, True
            return self.round(f, behind), self.speed
        if f.ring or f.phase != "idle":
            self.called = True
            if self.mode == "pass" and f.m[0] < 1500 and math.dist(f.m, HOME) > 3200:
                return self.round(f, (4600, 1500)), self.speed
            far = (f.m[0] + math.cos(back) * 2600, f.m[1] + math.sin(back) * 2600)
            return self.round(f, far), self.speed
        if self.mode == "pass" and math.dist(f.p, HOME) < math.dist(f.m, HOME) - 400:
            return (4600, 1500), self.speed
        post = POSTS[self.side]
        if math.dist(f.p, post) <= 900:
            self.side = 1 - self.side if self.mode == "settle" else self.side
            return f.p, 0, False, False, post
        return self.round(f, post), self.speed

    @staticmethod
    def round(f, goal):
        """Walk to goal but keep about 2.3 m from the minder unless the goal itself is nearer."""
        keep = min(2300, max(1000, math.dist(goal, f.m)))
        here, there = bearing(f.m, f.p), bearing(f.m, goal)
        turn = (there - here + 180) % 360 - 180
        if abs(turn) < 25 or math.dist(f.p, f.m) > keep + 900 and math.dist(f.p, goal) < math.dist(f.p, f.m):
            return goal
        a = math.radians(here + math.copysign(25, turn))
        r = max(keep, min(math.dist(f.p, f.m), 3000))
        return (f.m[0] + math.cos(a) * r, f.m[1] + math.sin(a) * r)


# name, mode, speed in mm a tick, reaction in ticks, share of warnings missed, results that are allowed
CASES = [
    ("waits by the door", "wait", 0, 25, 0, {"no result"}),
    ("stands in front of it", "stand", 28, 25, 0, {"lost"}),
    ("only guards in front of it", "guard", 28, 25, 0, {"lost", "no result"}),
    ("pushes straight at the gap", "push", 28, 25, 0, {"lost"}),
    ("settles it, 1.4 m/s", "settle", 28, 25, 0, None),
    ("settles it, 4.0 m/s", "settle", 80, 25, 0, None),
    ("settles it, 1.4 m/s, 0.8 s, misses 1 warning in 4", "settle", 28, 40, .25, None),
    ("settles it, 0.84 m/s (wading)", "settle", 17, 25, 0, None),
    ("passes, 1.4 m/s", "pass", 28, 25, 0, None),
    ("passes, 4.0 m/s", "pass", 80, 25, 0, None),
    ("passes, 1.4 m/s, 0.8 s, misses 1 warning in 4", "pass", 28, 40, .25, None),
    ("passes, 0.84 m/s (wading)", "pass", 17, 25, 0, None),
]

if __name__ == "__main__":
    bad, seeds = 0, int(sys.argv[1]) if len(sys.argv) > 1 else 400
    for name, mode, speed, react, miss, allowed in CASES:
        ends, ticks, hits, left = {}, 0, 0, 0
        n = seeds if mode not in ("wait", "guard") else min(20, seeds)            # nothing random happens to these two
        for seed in range(n):
            f = Fight()
            player = Player(mode, speed, react, miss, random.Random(seed))
            f.p = (-3000.0 + seed % 7 * 100, -1500.0 + seed % 31 * 100)
            while not f.end:
                goal, *rest = player.act(f)
                if mode == "settle":
                    goal = (min(goal[0], 3900), goal[1])             # this one is not trying to leave
                f.step(goal, *rest)
            ends[f.end] = ends.get(f.end, 0) + 1
            ticks, hits, left = ticks + f.tick, hits + f.hits, left + f.meter
        if allowed and set(ends) - allowed:
            bad += 1
            print("FAIL", name)
        print(f"{name}: {ends} of {n} | mean {ticks / n * .02:.1f} s | unguarded hits {hits / n:.2f} | meter left {left / n / 1000:.0f}", flush=True)
    print("unexpected results", bad)
    sys.exit(bool(bad))
