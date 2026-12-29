"""Pipeline tests. python -I test_geo.py [--rebuild]
--rebuild packs the four tiles again, twice, in different windows, from the released inputs alone, and compares bytes."""
import json, math, pathlib, re, subprocess, sys, tempfile, shutil, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import citygeo as g
import names
import packfmt as pf
import shapes

REBUILD = "--rebuild" in sys.argv
TILES = g.KOLKATA_GEO / "tiles"


class Frame(unittest.TestCase):
    def test_same_numbers_as_cpp(self):
        text = (g.REPO / "Source/PerfectWorldCore/Public/CityPack.h").read_text(encoding="utf-8")
        cpp = {k: float(v) for k, v in re.findall(r"inline constexpr \S+ (\w+) = (-?[\d.]+);", text)}
        self.assertEqual((cpp["OriginE"], cpp["OriginN"]), (g.ORIGIN_E, g.ORIGIN_N))
        self.assertEqual((cpp["GridWestE"], cpp["GridNorthN"]), (g.GRID_WEST_E, g.GRID_NORTH_N))
        self.assertEqual((cpp["TileMetres"], cpp["TileColumns"], cpp["TileRows"]), (g.TILE_M, g.COLS, g.ROWS))
        self.assertIn(f"+lat_0={cpp['ProjectionLatitude']} +lon_0={cpp['ProjectionLongitude']} ", g.PROJ)

    @unittest.skipUnless((g.REPO / "Source/PerfectWorldCore/Public/CityFrame.h").exists(), "CityFrame.h is not in this branch yet")
    def test_same_numbers_as_city_frame(self):
        text = (g.REPO / "Source/PerfectWorldCore/Public/CityFrame.h").read_text(encoding="utf-8")
        pair = lambda name: [float(v) for v in re.search(name + r"\{([^}]*)\}", text).group(1).split(",")]
        self.assertEqual(pair("GameOrigin"), [g.ORIGIN_E, g.ORIGIN_N])
        lat, lon = pair("ProjectionOrigin")
        self.assertIn(f"+lat_0={lat} +lon_0={lon} ", g.PROJ)

    def test_compass(self):
        x, y = g.en_to_grid(*g.to_en(88.37, 22.60))
        x2, y2 = g.en_to_grid(*g.to_en(88.38, 22.61))
        self.assertGreater(x2, x)                      # further east is +x
        self.assertLess(y2, y)                         # further north is -y

    def test_plan_points(self):
        for lat, lon, e, n in ((22.6082, 88.3692, -82, 5892), (22.5183, 88.3077, -6407, -4064), (22.6125, 88.4637, 9636, 6368)):
            a, b = g.to_en(lon, lat)
            self.assertLess(math.hypot(a - e, b - n), 4)   # the plan's table leaves out grid curvature, up to 3 m

    def test_rectangle_is_inside_the_grid(self):
        w, s, e, n = g.rect_en()
        self.assertTrue(g.GRID_WEST_E <= w and e <= g.GRID_WEST_E + g.COLS * 512 and n <= g.GRID_NORTH_N and s >= g.GRID_NORTH_N - g.ROWS * 512)


class Names(unittest.TestCase):
    def test_rule(self):
        for kind, text, ok in (("road", "Lock Gate Road", True), ("road", "College Street", True), ("road", "Rose Garden Vista", False),
                               ("road", "ABC Pvt Ltd Road", False), ("road", "School Road", False), ("water", "Circular Canal", True),
                               ("water", "Somebody's Lake", False), ("ghat", "Babu Ghat", True), ("area", "Cossipore", True),
                               ("area", "City College", False), ("area", "Call 98300 12345", False), ("road", "Private Road", False), ("road", "Avani Oxford Road", False), ("park", "Panache Park", False)):
            self.assertEqual(bool(names.pick(kind, {"name": text})[0]), ok, text)

    def test_wrong_english_name_is_put_right(self):
        self.assertEqual(names.pick("bridge", {"name": "Vidyasagar Flyover", "name:bn": "বিদ্যাসাগর সেতু"}), ("Vidyasagar Setu", "বিদ্যাসাগর সেতু"))

    def test_one_blocked_language_blocks_all(self):
        self.assertEqual(names.pick("road", {"name": "Fine Road", "name:bn": "স্কুল রোড"}), ("", ""))


class Caches(unittest.TestCase):
    def test_changed_input_empties_the_folder(self):
        with tempfile.TemporaryDirectory(dir=g.WORK) as d:
            d = pathlib.Path(d)
            (d / "in.txt").write_text("one")
            folder = g.cache_for(d / "parts", __file__, d / "in.txt")
            (folder / "t00_00.json").write_text("[]")
            g.cache_for(folder, __file__, d / "in.txt")
            self.assertTrue((folder / "t00_00.json").exists())
            (d / "in.txt").write_text("two")
            g.cache_for(folder, __file__, d / "in.txt")
            self.assertFalse((folder / "t00_00.json").exists())


class ClosedGround(unittest.TestCase):
    @unittest.skipUnless(shapes.EXTRACT.exists(), "needs D:/PWWork/geo/release")
    def test_released_extract_shows_nothing_inside(self):
        """Independent of strip.py's own helper: reads the released file back."""
        import shapely
        closed, rest = [], []
        for r in g.read_lines(shapes.EXTRACT):
            if r["k"] == "closed":
                closed += shapes.parts_of(shapes.decode_area(r["g"]))
            elif r["k"] in ("building", "land") or r["k"] == "water" and r["c"] not in ("river", "canal"):
                rest += [(r["k"], r["i"], p.representative_point()) for p in shapes.parts_of(shapes.decode_area(r["g"]))]
            elif r["k"] == "point":
                rest.append((r["k"], r["i"], shapely.Point(shapes.decode_line(r["g"])[0])))
        self.assertGreater(len(closed), 20)
        whole = shapely.STRtree(closed)
        for spot in json.loads((g.HERE / "closed_ground.json").read_text(encoding="utf-8"))["mustBeClosed"]:
            x, y = g.en_to_grid(*g.to_en(spot["lon"], spot["lat"]))
            self.assertTrue(len(whole.query(shapely.Point(x, y), predicate="intersects")), spot["what"])
        inner = shapely.STRtree([p.buffer(-100) for p in closed])   # 1 m inside, away from rounding
        hits = inner.query([p for *_, p in rest], predicate="intersects")[0]
        self.assertEqual([rest[i][:2] for i in hits[:20]], [])


class Shapes(unittest.TestCase):
    def test_cut_points_are_on_the_edge_and_shared(self):
        T = g.TILE_CM
        runs = list(shapes.cut_at_tiles(np.array([[T - 1000, 500], [T + 777, 1501], [T + 900, T + 40]])))
        self.assertEqual([r[:2] for r in runs], [(0, 0), (1, 0), (1, 1)])
        self.assertEqual(runs[0][2][-1], runs[1][2][0])
        self.assertEqual(runs[0][2][-1][0], T)
        self.assertEqual(runs[1][2][-1][1], T)
        diagonal = list(shapes.cut_at_tiles(np.array([[T - 100, T - 100], [T + 100, T + 100]])))
        self.assertEqual([r[:2] for r in diagonal], [(0, 0), (1, 1)])
        along = list(shapes.cut_at_tiles(np.array([[T, 10], [T, 500]])))
        self.assertEqual(len(along), 1)

    def test_plots(self):
        from shapely import STRtree
        from shapely.geometry import LineString, box
        import shapely
        street = [LineString([(-5000, -400), (9000, -400)])]
        row = box(0, 0, 4000, 1200)
        plots = shapes.split_plots("osm:w1", {}, row, street, STRtree(street))
        self.assertGreater(len(plots), 3)
        self.assertAlmostEqual(sum(p.area for p in plots), row.area, delta=10)
        self.assertLess(shapely.union_all(plots).symmetric_difference(row).area, 10)
        for p in plots:
            wide = p.bounds[2] - p.bounds[0]
            self.assertTrue(445 <= wide <= 905, wide)
        self.assertEqual(plots, shapes.split_plots("osm:w1", {}, row, street, STRtree(street)))
        self.assertEqual(len(shapes.split_plots("osm:w1", {"c": "flats"}, row, street, STRtree(street))), 1)
        self.assertEqual(len(shapes.split_plots("osm:w1", {}, box(0, 0, 1300, 1200), street, STRtree(street))), 1)

    def test_street_is_narrowed_not_the_house(self):
        from shapely.geometry import box
        edge = dict(r={"c": "residential", "i": "w1"}, a=1, b=2, pts=np.array([[0, 0], [20000, 0]]), island=False)
        house = box(9000, 110, 9500, 900)
        got, stats = shapes.narrow([edge], [house])
        self.assertEqual({e["width"] for e in got}, {450, 210})
        self.assertEqual(sum(np.hypot(*np.diff(e["pts"], axis=0).T).sum() for e in got), 20000)
        self.assertEqual([e["b"] for e in got[:-1]], [e["a"] for e in got[1:]])


    def test_main_street_keeps_its_floor_width(self):
        from shapely.geometry import box
        edge = lambda c: dict(r={"c": c, "i": "w1"}, a=1, b=2, pts=np.array([[0, 0], [4000, 0]]), island=False)
        for away in (0, 15, 40):                       # a mapped house on the line, against it, and 40 cm from it
            got, _ = shapes.narrow([edge("primary")], [box(1000, away, 2000, 900)])
            self.assertEqual([(e["width"], e["passage"], e["tight"]) for e in got], [(550, False, True)])
        got, _ = shapes.narrow([edge("residential")], [box(1000, 15, 2000, 900)])
        self.assertEqual([(e["width"], e["passage"], e["tight"]) for e in got], [(180, True, False)])

    def test_machine_outline_is_cut_back_or_dropped(self):
        from shapely.geometry import LineString, box
        import gaps
        street = LineString([(-5000, 0), (5000, 0)]).buffer(365, quad_segs=4)
        q = gaps.cut_back(box(0, 100, 1000, 1100), [street], 1000 * 1000)
        self.assertGreaterEqual(q.distance(LineString([(-5000, 0), (5000, 0)])), 364.9)
        self.assertIsNone(gaps.cut_back(box(0, -500, 1000, 500), [street], 1000 * 1000))


class Tiles(unittest.TestCase):
    def test_round_trip_and_names(self):
        paths = sorted(TILES.glob("*.pwtile"))
        self.assertEqual(len(paths), 4)
        manifest = json.loads((TILES / "manifest.json").read_text(encoding="utf-8"))
        for p in paths:
            data = p.read_bytes()
            t = pf.decode(data)
            self.assertEqual(pf.encode(t), data, p.name)
            self.assertEqual(manifest["tiles"][p.name]["sha256"], g.sha256(p))
            for pair in t["names"]:
                for text in pair:
                    self.assertFalse(text and names.blocked(text) and text not in names.WELL_KNOWN, text)

    @unittest.skipUnless(REBUILD, "needs D:/PWWork/geo/release; run with --rebuild")
    def test_same_bytes_from_released_inputs(self):
        with tempfile.TemporaryDirectory(dir=g.WORK) as folder:
            folder = pathlib.Path(folder)
            shutil.copy(g.KOLKATA_GEO / "building_ids.lock.jsonl", folder / "kept.lock")
            for out, tiles, lock in (("a", "first", "new.lock"), ("b", "30_16,29_15", "kept.lock")):
                subprocess.run([sys.executable, "-I", str(g.HERE / "pack.py"), "--tiles", tiles, "--out", str(folder / out),
                                "--lock", str(folder / lock)], check=True, stdout=subprocess.DEVNULL)
                for p in sorted((folder / out).glob("*.pwtile")):
                    self.assertEqual(p.read_bytes(), (TILES / p.name).read_bytes(), f"{out} {p.name}")
            self.assertEqual((folder / "new.lock").read_bytes(), (g.KOLKATA_GEO / "building_ids.lock.jsonl").read_bytes())


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0], "-v"])
