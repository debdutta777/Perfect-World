"""Paper check for Docs/MONEY_AND_ESSENCE.md: energy stones, pay, prices. Not game code; changes nothing.

Run:  python Tools/Economy/money_check.py
The climbers are the 200 paper lives of Tools/Classes/class_growth_check.py, with a note taken at every visit.
"""
import inspect, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Classes"))
import class_growth_check as G

SIZE = {"chip": 1, "palm": 5, "fist": 20, "block": 100}        # in chips
GRADE = {g: i + 1 for i, g in enumerate("FEDCBAS")}            # bright lines = multiplier
UNITS, STD, LOW, HIGH, STEP = 100, 300, 240, 360, 3            # a plain chip: units of electricity, rupees, limits, most a week
LOCKER = .015                                                  # locker fee a week after the first, share of the worth
# rupees for a two-hour block on new ground: last floor of the row, pay
PAY = [(5, 1500), (10, 3000), (20, 5500), (30, 10000), (50, 17000), (70, 26000), (100, 38000), (10 ** 6, 50000)]
STONES = .8                                                    # part of a haul that is stones; the rest is other material
OLD = 150                                                      # most for a block five or more levels below you; a repeat nearer pays a third
MAKE = {"F": 3000, "E": 9000, "D": 20000, "C": 40000, "B": 75000, "A": 130000, "S": 220000}
IN_GEAR = {"F": 1, "E": 3, "D": 6, "C": 13, "B": 25, "A": 43, "S": 73}        # chips used in making a piece
TAX = [(25000, 0), (75000, .10), (250000, .20), (600000, .30), (10 ** 12, .40)]
med = lambda v: sorted(v)[len(v) // 2]
q = lambda v, p: sorted(v)[int(p * (len(v) - 1))]


def rate(f): return next(p for top, p in PAY if f <= top)
def gear(f): return "F" if f <= 10 else "E" if f <= 20 else "D" if f <= 30 else "C" if f <= 40 else "B" if f <= 50 else "A" if f <= 70 else "S"
def tax(m):
    t = low = 0
    for top, part in TAX:
        t += max(0, min(m, top) - low) * part; low = top
    return round(t)


def haul(kind, f, level):
    """Rupees for one won visit, and its blocks."""
    below = max(0, level - G.par(f))
    if kind == "again":
        b = (G.visit_blocks(f) + 1) // 2
        return (min(OLD, rate(f) / 3) if below >= 5 else rate(f) / 3 * (1 - .1 * below)) * b
    b = G.visit_blocks(f)
    return (min(OLD, rate(f)) if below >= 5 else rate(f) * (1 - .1 * below)) * b


def note_taker():
    src = inspect.getsource(G.simulate)
    a = '                row = 0\n'
    b = '                o["falls"] += 1;'
    assert src.count(a) == 1 and src.count(b) == 1
    src = src.replace(a, a + '                LOG.append((day, kind, f, level, 0))\n').replace(b, '                LOG.append((day, "fall", f, level, pieces))\n' + b)
    env = dict(G.__dict__); env["LOG"] = []
    exec(src, env)
    return env


def climbers(mode, lives=200, years=14):
    env, out = note_taker(), []
    for s in range(lives):
        env["LOG"].clear()
        o = env["simulate"](s, mode, "average", weeks=52 * years)
        got, cost, have = [0.0] * years, [0.0] * years, ""
        for day, kind, f, level, pieces in env["LOG"]:
            y = min(years - 1, int(day // 364))
            g = gear(f)
            if kind == "fall": cost[y] += pieces * .35 * MAKE[g]       # fetched, or a spare: about a third of the making price
            else:
                got[y] += haul(kind, f, level)
                cost[y] += .012 * MAKE[g] * 6                          # wear of six pieces, one visit
            if "FEDCBAS".index(g) > ("FEDCBAS".index(have) if have else 0):
                cost[y] += 2 * MAKE[g]; have = g                       # two bought pieces at each new grade; the others are found
        out.append((got, cost, o))
    return out


def main():
    print("== stones: rupees at the standard price")
    for g in GRADE: print(g, {s: SIZE[s] * GRADE[g] * STD for s in SIZE}, "units", {s: SIZE[s] * GRADE[g] * UNITS for s in SIZE})
    print("== city of 12 million, 5 units a head a day")
    u = 12e6 * 5
    print("chips a day", u / UNITS, "rupees a day to those who bring them, million", u / UNITS * STD / 1e6,
          "| weight at mean grade D, tonnes", u / UNITS / 3 * .05 / 1000)
    sold, free = .8 * u, .2 * u
    print("public part of the bill 2.5 x sold", 2.5 * sold / 1e6, "M; cost of the free fifth at 7.5, cables included", 7.5 * free / 1e6, "M; left for lamps and clinics", (2.5 * sold - 7.5 * free) / 1e6)
    for who, month in (("average of year 3", 423000), ("repeating near floor 20", 45400)):
        print("full-time climbers needed for the city,", who, round(u / UNITS * STD * 30 / (month * STONES), -3))

    print("== price board: 1,000 lives of 50 years, and waiting")
    worst, lo, hi, normal, weeks = 0, 999, 0, 0, 0
    for s in range(1000):
        r, days, p = random.Random(s), 90.0, STD
        path = []
        for w in range(52 * 50):
            shock = r.gauss(0, 1.5) + (r.choice((-25, 25)) if r.random() < .004 else 0)
            days = max(0, min(200, days + (90 - days) * .04 + shock))
            goal = max(LOW, min(HIGH, STD + 2 * (90 - days)))
            p += max(-STEP, min(STEP, round(goal - p)))
            path.append(p); lo = min(lo, p); hi = max(hi, p); weeks += 1; normal += 285 <= p <= 315
        for a in range(0, len(path), 13):                            # sell later instead of today
            for d in (1, 2, 4, 8, 20, 40):
                if a + d < len(path): worst = max(worst, path[a + d] * (1 - LOCKER * max(0, d - 1)) / path[a] - 1)
    print("lowest", lo, "highest", hi, "weeks within 285-315: %.0f%%" % (100 * normal / weeks), "| most won by waiting %.2f%%" % (100 * worst))
    best = max((LOW + STEP * d) * (1 - LOCKER * max(0, d - 1)) / LOW - 1 for d in range(0, 41))
    print("most that could ever be won, price rising every week from 240: %.2f%%" % (100 * best))
    print("bill for a unit: 7 + chip/100:", 7 + LOW / 100, 7 + HIGH / 100)

    print("== full month of 22 blocks on new ground, and its net")
    for (top, p), n in zip(PAY, (5, 10, 20, 30, 50, 70, 100, 110)):
        m = 22 * p; print(top, "block", p, "visit", p * G.visit_blocks(n), "month", m, "three quarters", .75 * m, "tax on it", tax(.75 * m), "left", .75 * m - tax(.75 * m))

    for mode in ("all in", "mixed"):
        out = climbers(mode)
        print("== 200 paper climbers,", mode, ": rupees a month, by year: haul 10/50/90, gear cost, take-home after tax and gear; floor at the end is the median life")
        for y in (0, 1, 2, 3, 4, 7, 13):
            g = [o[0][y] / 12 for o in out]; c = [o[1][y] / 12 for o in out]
            n = [a - tax(a - min(b, .4 * a)) - b for a, b in zip(g, c)]
            print("year", y + 1, *(round(q(g, p), -3) for p in (.1, .5, .9)), "| gear", round(med(c), -3), "| left", round(q(n, .1), -3), round(med(n), -3), round(q(n, .9), -3))
        life = [sum(o[0]) - sum(o[1]) for o in out]
        print("14 years after gear, before tax, crore: 10/50/90", *(round(q(life, p) / 1e7, 1) for p in (.1, .5, .9)))

    print("== somebody who only repeats, never goes on")
    for f in (10, 20, 50, 75, 100):
        L, tot, spots = G.par(f), 0, []
        for k in range(f, 0, -1):
            if L - G.par(k) >= 5: break
            spots += [(haul("again", k, L), (G.visit_blocks(k) + 1) // 2)] * (G.ways(k) + 1)
        spots.sort(key=lambda s: -s[0] / s[1]); left = 34.7 * .8
        for pay, b in spots:                                         # a seam fills again after 28 days, so each place counts once a month
            if left < b: break
            tot += pay * 1.08; left -= b
        rest = left * OLD
        print("floor", f, "places", len(spots), "month", round(tot + rest), "against going on", 22 * rate(f) * (.75 if f > 20 else 1))
    print("lowest wage for two hours", 180, "old floors at most", OLD)

    print("== 30 years from 18, crore, before tax, after gear and training")
    Y = 12 / 1e7
    print("nurse", round((2 * 15000 + 28 * 85000) * Y, 1), "doctor mean", round((6 * 15000 + 24 * 190000) * Y, 1), "doctor best", round((6 * 15000 + 12 * 220000 + 12 * 350000) * Y, 1),
          "weapon maker mean", round((2 * 20000 + 28 * 170000) * Y, 1), "weapon maker best", round((12 * 180000 + 18 * 350000) * Y, 1),
          "gate crew mean", round((1 * 15000 + 19 * 230000 + 10 * 90000) * Y, 1), "coach after the Tower, 16 years", round(16 * 120000 * Y, 1))

    print("== budgets")
    for name, got, outs in (("climber, first year, all in", 81000, dict(gear=13000, tax=None, home=8000, food=9500, fares=600, cover=3000, coach=5000, family=6000, outings=5000)),
                            ("climber, fifth year, all in", 840000, dict(gear=78000, tax=None, home=90000, food=25000, fares=3000, cover=25000, coach=40000, family=50000, outings=40000)),
                            ("nurse, fifth year", 60000, dict(gear=0, tax=None, home=14000, food=12000, fares=800, cover=3700, clothes=2500, course=4000, outings=6000)),
                            ("gate crew medic, licensed", 190000, dict(gear=6000, tax=None, home=38000, food=14000, fares=1500, cover=8000, course=6000, family=12000, outings=12000))):
        outs["tax"] = tax(got - min(outs["gear"], .4 * got))
        print(name, got, outs, "saved", got - sum(outs.values()))
    print("== pupils")
    for name, r in dict(stall=60, clinic=65, print=70, depot=80, workshop=85, teach=100, label=70, wash=70, stock=75, sorter=75, pack=75, records=80, canteen=65, shop=70, count=90).items():
        print(name, r, 2 * r, 3 * r, 5 * r, end=" | ")
    print("\nmost with the step of 10, never over 100:", 5 * 100, "rank 3 pocket money 600")

    print("== gear: stones as part of the making price at 300")
    for g in MAKE: print(g, MAKE[g], "quarter", MAKE[g] / 4, "chips", IN_GEAR[g], "%.0f%%" % (100 * IN_GEAR[g] * STD / MAKE[g]), end=" | ")
    print("\n== tax", {m: tax(m) for m in (60000, 90000, 121000, 200000, 350000, 420000, 627000, 836000)})
    print("== workshop owner: 12 pieces of D a month at 15% over making price", 12 * .15 * MAKE["D"], "| 2 of A", 2 * .15 * MAKE["A"])
    print("== Ring Hall: 500 counts a week =", 500 * STD, "rupees; one expedition of 16 blocks carries", round(16 * 50000 * STONES / STD), "counts")


if __name__ == "__main__": main()
