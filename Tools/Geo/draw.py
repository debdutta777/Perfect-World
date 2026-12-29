"""North-up pictures. draw.py tiles: the packed tiles, read back from the tile files.
draw.py area NAME: a whole finished area at 1 m a pixel, and small, with Gate sites, landmark masks and known places.
draw.py overview: the whole rectangle from the released inputs, with the 14 Gate sites.
Both are drawn with north at the top and east to the right; nothing is flipped by hand."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import citygeo as g
import packfmt as pf

LAND = {"closed": "#cfc6cf", "park": "#b9dba0", "pitch": "#a5d6a7", "grass": "#cfe6b4", "scrub": "#c5d9a5", "wood": "#9cc98a",
        "farm": "#e9e6bd", "wetland": "#c3dcc9", "mud": "#ddd0b0", "cemetery": "#b5cdb0", "industrial": "#e3dbe6",
        "railway": "#dcd8d8", "construction": "#dccfb4", "commercial": "#f1dcd8", "residential": "#ebe8e3", "paved": "#e4e4e8"}
ROAD = {"motorway": "#e07a5f", "trunk": "#e8895a", "primary": "#f2a65a", "secondary": "#f7d774", "tertiary": "#fff3b0"}
WATER = "#8fbfe0"
ORDER = ["residential", "commercial", "industrial", "farm", "construction", "railway", "grass", "wetland", "mud", "scrub", "wood", "park",
         "cemetery", "pitch", "paved", "closed"]


def font(size, bengali=False):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("Nirmala.ttc" if bengali else "arial.ttf"), size)


def label(d, xy, text, size, fill="#222"):
    d.text(xy, text, fill=fill, font=font(size), anchor="mm", stroke_width=max(2, size // 8), stroke_fill="white")


def scale_and_north(d, w, h, px_per_m, metres, note):
    y = h - 40
    d.rectangle([30, y - 34, 50 + metres * px_per_m + 420, y + 24], fill="white")
    d.line([40, y, 40 + metres * px_per_m, y], fill="black", width=6)
    d.text((40, y - 32), f"{metres} m", fill="black", font=font(22))
    d.text((60 + metres * px_per_m, y - 24), note, fill="black", font=font(20))
    d.polygon([(w - 60, 30), (w - 85, 100), (w - 60, 82), (w - 35, 100)], fill="black")
    label(d, (w - 60, 120), "N", 34)
    text = "Map data \u00a9 OpenStreetMap contributors (ODbL); Google Open Buildings, Meta/WRI, CC BY 4.0, modified"
    d.rectangle([w - 24 - d.textlength(text, font=font(20)), h - 40, w, h], fill="white")
    d.text((w - 12, h - 20), text, fill="black", font=font(20), anchor="rm")


def tiles_picture(folder, out, px_per_m=3.0, everything=False):
    """everything: all tiles of the folder in a small scale, with fewer words; else only the four test tiles."""
    tiles = {}
    for p in sorted(folder.glob("*.pwtile")):
        t = pf.decode(p.read_bytes())
        if everything or (t["col"], t["row"]) in g.FIRST_TILES:
            tiles[t["col"], t["row"]] = t
    c0, r0 = min(c for c, r in tiles), min(r for c, r in tiles)
    cols, rows = max(c for c, r in tiles) - c0 + 1, max(r for c, r in tiles) - r0 + 1
    s = px_per_m / 100
    W, H = int(cols * g.TILE_M * px_per_m), int(rows * g.TILE_M * px_per_m)
    im = Image.new("RGB", (W, H), "#ebe8e3")
    d = ImageDraw.Draw(im)

    def at(t, p):
        return ((t["col"] - c0) * g.TILE_CM + p[0]) * s, ((t["row"] - r0) * g.TILE_CM + p[1]) * s

    def area(t, rings, fill, under="#ebe8e3", outline=None):
        d.polygon([at(t, p) for p in rings[0]], fill=fill, outline=outline)
        for hole in rings[1:]:
            d.polygon([at(t, p) for p in hole], fill=under, outline=outline)

    every = list(tiles.values())
    for kind in ORDER:
        for t in every:
            for a in t["land"]:
                if pf.LAND_KINDS[a["kind"]] == kind:
                    area(t, a["rings"], LAND[kind])
    for t in every:
        for a in t["water"]:
            area(t, a["rings"], WATER, "#ebe8e3")
        for a in t["waterways"]:
            if not a["flags"] & pf.L_IN_WATER_AREA:
                d.line([at(t, p) for p in a["pts"]], fill=WATER, width=max(2, round(2 * px_per_m)))
        for x, y, h in t["trees"]:
            px, py = at(t, (x, y))
            r = h / 10 * 0.22 * px_per_m
            d.ellipse([px - r, py - r, px + r, py + r], fill="#8fbf78")
    for level in (False, True):
        for t in every:
            for e in sorted(t["edges"], key=lambda e: e["layer"]):
                if bool(e["flags"] & pf.R_BRIDGE) != level:
                    continue
                pts = [at(t, p) for p in [t["nodes"][e["a"]][:2], *e["inner"], t["nodes"][e["b"]][:2]]]
                w = max(2 if px_per_m > 2 else 1, round(e["width"] * s))
                fill = ROAD.get(pf.ROAD_CLASSES[e["class"]].removesuffix("_link"), "#ffffff")
                if e["flags"] & pf.R_PASSAGE:
                    fill = "#d22"
                if level:
                    d.line(pts, fill="#444", width=w + round(2 * px_per_m), joint="curve")
                d.line(pts, fill=fill, width=w, joint="curve")
                for q in (pts[0], pts[-1]) if w > 3 else ():
                    d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=fill)
        for t in every:
            for a in t["rails"]:
                if bool(a["flags"] & pf.L_BRIDGE) == level and not a["flags"] & pf.L_TUNNEL:
                    d.line([at(t, p) for p in a["pts"]], fill="#a0207a" if pf.RAIL_CLASSES[a["class"]] == "tram" else "#333", width=round(px_per_m) or 1)
        if not level:
            for t in every:
                for b in t["buildings"]:
                    shade = max(60, 200 - b["floors"] * 14)
                    colour = (shade + 30, shade, shade - 25) if not b["flags"] & pf.B_GOOGLE else (shade - 10, shade, shade + 30)
                    area(t, b["rings"], colour, "#d8d4cc", (90, 70, 60) if px_per_m > 2 else None)
    for i in range(1, cols):
        d.line([i * W / cols, 0, i * W / cols, H], fill="#c00", width=1)
    for i in range(1, rows):
        d.line([0, i * H / rows, W, i * H / rows], fill="#c00", width=1)
    seen = set()
    if everything:
        words_on_area(d, every, at, W, H, cols, rows, c0, r0, s)
        scale_and_north(d, W, H, px_per_m, 1000, "tan: OpenStreetMap, blue-grey: machine outline")
        im.save(out)
        im.resize((W // 4, H // 4), Image.LANCZOS).save(out.with_name(out.stem + "_small.png"))
        print(out, im.size)
        return
    for t in every:
        label(d, ((t["col"] - c0) * W / cols + 80, (t["row"] - r0) * H / rows + 24), g.tile_name(t["col"], t["row"]), 24, "#c00")
        for key in ("edges", "waterways", "water", "land"):
            for e in t[key]:
                if key == "waterways" and (t["col"], t["row"]) != max(tiles):
                    continue                           # the source runs the canal line on into the river
                name = t["names"][e["name"]][0]
                if name and name not in seen:
                    pts = e.get("pts") or (e["rings"][0] if "rings" in e else [t["nodes"][e["a"]][:2], t["nodes"][e["b"]][:2]])
                    mid = np.mean(pts, axis=0) if key != "edges" else ((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2)
                    seen.add(name)
                    label(d, at(t, mid), name, 22, "#114" if key != "waterways" else "#046")
        for kind, x, y, name in t["points"]:
            if name:
                label(d, at(t, (x, y)), t["names"][name][0] or "·", 28, "#633")
    for site in gate_sites():
        x, y = g.en_to_grid(site["e"], site["n"])
        px, py = (x - c0 * g.TILE_CM) * s, (y - r0 * g.TILE_CM) * s
        if 0 <= px < W and 0 <= py < H:
            gate_mark(d, px, py, site, 26)
    scale_and_north(d, W, H, px_per_m, 200, "tan: OpenStreetMap, blue-grey: machine outline")
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print(out, im.size)


def words_on_area(d, every, at, W, H, cols, rows, c0, r0, s):
    for t in every:
        d.text(((t["col"] - c0) * W / cols + 6, (t["row"] - r0) * H / rows + 4), g.tile_name(t["col"], t["row"]), fill="#c00", font=font(20))
        for kind, x, y, name in t["points"]:
            if name and pf.POINT_KINDS[kind] in ("suburb", "neighbourhood", "quarter", "ghat", "locality", "city"):
                ghat = pf.POINT_KINDS[kind] == "ghat"
                label(d, at(t, (x, y)), t["names"][name][0] or "\u00b7", 22 if ghat else 38, "#046" if ghat else "#633")
    place = lambda e, n: tuple((v - o * g.TILE_CM) * s for v, o in zip(g.en_to_grid(e, n), (c0, r0)))
    for site in gate_sites():
        x, y = place(site["e"], site["n"])
        if 0 <= x < W and 0 <= y < H:
            gate_mark(d, x, y, site, 34)
    masks = g.KOLKATA_GEO / "overlays" / "landmark_masks.json"
    if masks.exists():
        for m in json.loads(masks.read_text(encoding="utf-8"))["masks"]:
            pts = [place(*p) for p in m["outlineEN"]]
            d.line(pts + pts[:1], fill="#e000c0", width=6)
            label(d, (pts[2][0], pts[2][1] + 30), "model: " + m["name"], 30, "#a00090")
    for p in json.loads((g.HERE / "landmark_points.json").read_text(encoding="utf-8"))["places"]:
        x, y = place(*g.to_en(p["lon"], p["lat"]))
        d.line([x - 22, y, x + 22, y], fill="#0033cc", width=5)
        d.line([x, y - 22, x, y + 22], fill="#0033cc", width=5)
        label(d, (x, y - 40), p["name"], 30, "#0033cc")


def gate_sites():
    path = next((g.REPO / "Data/Content/city_site").glob("*"), None)
    return json.loads(path.read_text(encoding="utf-8"))["sites"] if path else []


def gate_mark(d, x, y, site, r):
    colour = {"pass": "#008a2e", "move": "#d07000", "ask": "#c00000"}.get(site["result"], "#555")
    d.ellipse([x - r, y - r, x + r, y + r], outline=colour, width=6, fill="white")
    d.text((x, y), site["rank"], fill=colour, font=font(int(r * 1.2)), anchor="mm")
    label(d, (x, y + r + 16), f"{site['number']} {site['name']}", max(16, int(r * 0.8)), colour)


def overview(out, metres_per_px=4.0):
    import shapes
    s = 1 / (metres_per_px * 100)
    W, H = int(g.COLS * g.TILE_M / metres_per_px), int(g.ROWS * g.TILE_M / metres_per_px)
    im = Image.new("RGB", (W, H), "#efede8")
    d = ImageDraw.Draw(im)
    kinds = {k: [] for k in ("land", "closed", "water", "waterway", "rail", "road", "place")}

    def poly(rings_list, fill):
        for rings in rings_list:
            pts = shapes.decode_line(rings[0]) * s
            if len(pts) < 3:
                continue
            if len(rings) == 1:
                d.polygon(pts.ravel().tolist(), fill=fill)
            else:                                      # real holes, so islands and yards stay
                x0, y0 = np.floor(pts.min(axis=0)).astype(int) - 1
                x1, y1 = np.ceil(pts.max(axis=0)).astype(int) + 2
                x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
                if x1 <= x0 or y1 <= y0:
                    continue
                mask = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0)
                m = ImageDraw.Draw(mask)
                m.polygon((pts - [x0, y0]).ravel().tolist(), fill=255)
                for hole in rings[1:]:
                    q = shapes.decode_line(hole) * s - [x0, y0]
                    if len(q) >= 3:
                        m.polygon(q.ravel().tolist(), fill=0)
                im.paste(fill, (int(x0), int(y0)), mask)

    for r in g.read_lines(shapes.EXTRACT):
        if r["k"] in kinds:
            kinds[r["k"]].append(r)
    for kind in ORDER[:-1]:
        for r in kinds["land"]:
            if r["c"] == kind:
                poly(r["g"], LAND[kind])
    for r in kinds["closed"]:
        poly(r["g"], LAND["closed"])
    for r in kinds["water"]:
        poly(r["g"], WATER)
    for r in kinds["waterway"]:
        d.line((shapes.decode_line(r["g"]) * s).ravel().tolist(), fill=WATER, width=3 if r["c"] in ("canal", "river") else 1)
    machine = mapped = 0
    if shapes.GAPS.exists():
        for code, ring in g.read_lines(shapes.GAPS):
            d.polygon((shapes.decode_line(ring) * s).ravel().tolist(), fill="#9fb0c8")
            machine += 1
    for r in g.read_lines(shapes.EXTRACT):
        if r["k"] == "building":
            poly(r["g"], "#a89478")
            mapped += 1
    for r in sorted(kinds["road"], key=lambda r: -packfmt_index(r["c"])):
        major = r["c"].removesuffix("_link") in ROAD
        if r.get("tu"):
            continue
        d.line((shapes.decode_line(r["g"]) * s).ravel().tolist(), fill=ROAD.get(r["c"].removesuffix("_link"), "#ffffff"),
               width=4 if r["c"] in ("motorway", "trunk", "primary") else 3 if major else 1)
    for r in kinds["rail"]:
        if not r.get("yd"):
            d.line((shapes.decode_line(r["g"]) * s).ravel().tolist(), fill={"tram": "#a0207a", "subway": "#1559c0", "construction": "#7aa0d8"}.get(r["c"], "#333"), width=2)
    for r in kinds["place"]:
        if r["c"] in ("suburb", "town", "city") and r.get("nm"):
            x, y = shapes.decode_line(r["g"])[0] * s
            label(d, (x, y), r["nm"], 26, "#443")
    from shapely.geometry import box
    lon = [g.WEST] * 40 + [g.EAST] * 40 + [g.WEST]
    lat = list(np.linspace(g.SOUTH, g.NORTH, 40)) + list(np.linspace(g.NORTH, g.SOUTH, 40)) + [g.SOUTH]
    x, y = g.en_to_grid(*g.to_en(np.array(lon), np.array(lat)))
    d.line((np.column_stack([x, y]) * s).ravel().tolist(), fill="#c00", width=3)
    for site in gate_sites():
        x, y = g.en_to_grid(site["e"], site["n"])
        gate_mark(d, x * s, y * s, site, 30)
    c0, r0 = min(t[0] for t in g.FIRST_TILES), min(t[1] for t in g.FIRST_TILES)
    d.rectangle([c0 * 512 / metres_per_px, r0 * 512 / metres_per_px, (c0 + 2) * 512 / metres_per_px, (r0 + 2) * 512 / metres_per_px], outline="#c00", width=5)
    scale_and_north(d, W, H, 1 / metres_per_px, 2000, f"{mapped} mapped, {machine} machine outlines")
    im.save(out)
    im.resize((W // 4, H // 4), Image.LANCZOS).save(out.with_name(out.stem + "_small.png"))
    print(out, im.size, "mapped", mapped, "machine", machine)


def packfmt_index(c):
    return pf.ROAD_CLASSES.index(c)


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else g.PACK
    if sys.argv[1] == "area":
        tiles_picture(g.PACK / sys.argv[2], g.PICTURES / (sys.argv[2] + ".png"), 1.0, True)
    elif sys.argv[1] == "tiles":
        tiles_picture(folder, g.PICTURES / "first_four_tiles.png")
    else:
        overview(g.PICTURES / "whole_rectangle.png")
