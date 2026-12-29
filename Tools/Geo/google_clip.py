"""Step 5a. Streams the two big outline files once and keeps rows inside the rectangle.
Output: work/google_raw.jsonl.zst, sorted by plus code. One row at a time, so memory stays small."""
import gzip, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import citygeo as g


def main():
    out = g.WORK / "google_raw.jsonl.zst"
    if out.exists():
        print("already done")
        return
    rows = []
    for name in ("3a03", "39f9"):
        with gzip.open(g.SRC / f"buildings/{name}_buildings.csv.gz", "rb") as f:
            seen = 0
            for line in f:
                seen += 1
                a, b, rest = line.split(b",", 2)
                try:
                    lat, lon = float(a), float(b)
                except ValueError:
                    continue
                if g.SOUTH <= lat <= g.NORTH and g.WEST <= lon <= g.EAST:
                    rows.append(line)
            print(name, "rows", seen, "kept so far", len(rows), flush=True)
    table = []
    for line in rows:
        text = line.decode("ascii")
        head, poly, code = text.split('"')
        lat, lon, area, conf, _ = head.split(",")
        table.append((code.strip().strip(","), float(conf), poly))
    del rows
    table.sort()
    with g.LinesOut(out, 6) as f:
        for code, conf, poly in table:
            rings = [[[round(float(v) * 1e7) for v in p.split()] for p in r.split(",")]
                     for r in re.findall(r"\(([^()]+)\)", poly)]
            f.write([code, conf, rings if poly.startswith("POLYGON") else [rings[0]]])
    print("kept", len(table))


if __name__ == "__main__":
    main()
