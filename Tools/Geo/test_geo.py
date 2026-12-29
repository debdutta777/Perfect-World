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
                               ("area", "City College", False), ("area", "Call 98300 12345", False), ("road", "Private Road", False)):
            self.assertEqual(bool(names.pick(kind, {"name": text})[0]), ok, text)

    def test_one_blocked_language_blocks_all(self):
        self.assertEqual(names.pick("road", {"name": "Fine Road", "name:bn": "স্কুল রোড"}), ("", ""))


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
