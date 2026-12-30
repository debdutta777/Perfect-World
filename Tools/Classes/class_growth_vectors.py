#!/usr/bin/env python3
"""Writes what class_growth_check.py answers, so that the C++ rules can be compared with it number by number (order SP-5).

  python Tools/Classes/class_growth_vectors.py            write Tests/Fixtures/ClassProgress/class_growth_vectors.txt
  python Tools/Classes/class_growth_vectors.py --check    exit 1 when that file is not what the script answers today

Nothing is worked out here. Every value comes from the script's own functions, and the paper lives are its own simulate(),
with a line added at five places that writes down what just happened. If simulate() changes at one of these places, this tool
stops and says so. Standard library only, a few seconds. Read by Tests/ClassProgressTests.cpp and Tests/ClassOfferTests.cpp.
"""
import inspect
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import class_growth_check as g  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[2] / "Tests" / "Fixtures" / "ClassProgress" / "class_growth_vectors.txt"
KEYS = sorted(g.C)
#        seed, mode, manner, weeks, party, share
RUNS = [(3, "all in", "careful", 160, 4, None), (5, "all in", "reckless", 160, 4, None), (8, "mixed", "average", 160, 4, None),
        (13, "mixed", "reckless", 160, 1, None), (21, "works only", "average", 200, 4, None), (2, "all in", "reckless", 420, 4, None),
        (34, "all in", "average", 300, 4, "team of twelve")]


def traced(events):
    """simulate(), telling `events` about every clear, fall and work block."""
    source = inspect.getsource(g.simulate)

    def add(anchor, line, before=False):
        nonlocal source
        if source.count(anchor) != 1:
            raise SystemExit(f"class_growth_vectors: simulate() no longer holds exactly one line {anchor!r}")
        indent = anchor[:len(anchor) - len(anchor.lstrip())]
        extra = "\n".join(indent + part for part in line.split("\n"))
        source = source.replace(anchor, extra + "\n" + anchor if before else anchor + "\n" + extra)

    add('                if kind == "way":', 'if kind == "again": tell("again", f, 0, 0, level, xp, peak, owed)', before=True)
    add("                    gain(way_xp(f) * gap_permille(max(level, peak) if peak <= par(f) else level, par(f)) // 1000 * share // 1000)",
        'tell("way", f, 0, 0, level, xp, peak, owed)')
    add("                    cleared = n; left[n + 1] = ways(n + 1)", 'tell("boss", n, 0, 0, level, xp, peak, owed)')
    add("                level, xp = new, 0",
        'tell("fall", f, ahead, min(KNOWN, known.get(f, 0) // 2) if f > cleared else 0, level, xp, peak, owed)')
    add("            elif level < top: owed = 0; gain(work_xp(level))", 'tell("work", week, 0, 0, level, xp, peak, owed)')
    space = dict(vars(g))
    space["tell"] = lambda *what: events.append(what)
    exec(compile(source, "simulate, traced", "exec"), space)
    return space["simulate"]


def vectors():
    out = ["# Written by Tools/Classes/class_growth_vectors.py from class_growth_check.py. Do not edit; run the tool again.",
           "# floor: n, level it is made for, yardstick, side ways, boss XP, way XP, blocks, blocks again, days shut, levels, pieces"]
    for n in range(1, 401):
        out.append("floor " + " ".join(map(str, (n, g.par(n), g.between(n), g.ways(n), g.floor_xp(n), g.way_xp(n), g.visit_blocks(n),
                                                 (g.visit_blocks(n) + 1) // 2, *g.loss(n)))))
    out.append("# ground: best boss floor, level nobody falls below")
    out += [f"ground {n} {g.ground(n)}" for n in range(0, 401)]
    out.append("# level: L, XP to the next, XP of a work block")
    out += [f"level {n} {g.need(n)} {g.work_xp(n)}" for n in range(1, 401)]
    out.append("# pay: level, level of the floor, permille")
    out += [f"pay {a} {b} {g.gap_permille(a, b)}" for a in range(1, 41) for b in range(1, 41)]
    out.append("# week: weeks after 21 June 2044, floor five nations hold, level work alone can reach")
    out += [f"week {w} {g.common(w)} {g.work_ceiling(w)}" for w in range(0, 501)]
    out.append("# row: costly falls in a row that take levels")
    out.append(f"row {g.IN_A_ROW}")
    out.append("# spread: sum of weights, sum of squares, value")
    out += [f"spread {t} {n} {v}" for (t, n), v in sorted(g.SPREAD.items())]
    out.append("# class: key, family, two Tattvas, six dimension points, thirteen signal weights, chain ticks and damage, solo boss ms")
    for key in KEYS:
        name, family, tat, w, sig, skills = g.C[key]
        _, reach, dmg, ticks, charge = g.BASIC[key]
        out.append(f"class {key} {family} {tat[0]} {tat[1]} " + " ".join(map(str, w)) + " " +
                   " ".join(str(sig.get(s, 0)) for s in g.SIGNALS) + f" {ticks} {dmg * 1000} {round(g.solo_seconds(key) * 1000)}")
        for (sname, ch, stam, cd, su, ac, rec, far, hit, prot, ctl) in skills:
            out.append(f"skill {key} {ch * 1000} {stam * 1000} {cd * 50} {su} {ac} {rec} {far * 1000} {hit * 1000} {prot * 1000} {ctl * 1000}")
    out.append("# life: conduct seen, thirteen readings, five affinities, wish, a tie among the offered, 24 fits by key, number of cards, the cards")
    for kind in ("ordinary", "absent", "quiet", "busy", "year only"):
        for seed in range(120):
            r = random.Random(f"vector/{kind}/{seed}")
            s, aff = g.life(r, kind)
            wish = r.choice(KEYS)
            picks, ranked = g.offers(s, aff, wish)
            fits = {k: g.fit(k, s, aff, wish) for k in KEYS}
            # The script breaks ties by name, the game by a draw from the world seed, so a tied life proves nothing about the cards.
            tied = any(sum(fits[k] == fits[p] for k in KEYS) > 1 for p in picks[:3])
            out.append(f"life {int(kind != 'absent')} " + " ".join(str(s.get(n, 0)) for n in g.SIGNALS) + " " +
                       " ".join(str(aff[t]) for t in g.TATTVA) + f" {wish} {int(tied)} " + " ".join(str(fits[k]) for k in KEYS) +
                       f" {len(picks)} " + " ".join(picks))
    out.append("# run: seed, people who share the pay. Then each event: floor or week, levels ahead, levels learnt there; level, XP, highest, blocks owed")
    for seed, mode, manner, weeks, party, team in RUNS:
        events = []
        nation = dict(g.NATION, blocks=0, share=333, want=(-9, -10)) if team else None
        traced(events)(seed, mode, manner, weeks, party=party, nation=nation)
        out.append(f"run {seed} {12 if team else party}")
        out += [" ".join(map(str, e)) for e in events]
    return "\n".join(out) + "\n"


def main():
    text = vectors()
    if "--check" in sys.argv[1:]:
        same = OUT.is_file() and OUT.read_text(encoding="ascii") == text
        print("class growth vectors:", "current" if same else "OUT OF DATE, run Tools/Classes/class_growth_vectors.py")
        return 0 if same else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(text.encode("ascii"))
    print(f"{OUT}: {text.count(chr(10))} lines")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
