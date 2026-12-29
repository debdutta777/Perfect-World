"""Write sources.json, the pinned list of the 24 approved source files (city plan, appendix A)."""
import json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ODBL, CCBY, BOTH = "ODbL-1.0", "CC-BY-4.0", "CC-BY-4.0 or ODbL-1.0"
OSM = "https://download.geofabrik.de/asia/india/"
POLY = "https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_6_gzip_no_header/"
TEMP = "https://storage.googleapis.com/open-buildings-temporal-data/v1/geotiffs/"
CHM = "https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/"
ESA = "https://esa-worldcover.s3.amazonaws.com/v200/2021/map/"
DEM = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N22_00_E088_00_DEM/"

files = []


def add(layer, base, name, size, licence, sub=""):
    files.append({"layer": layer, "url": base + sub + name, "path": f"{layer}/{sub}{name}",
                  "bytes": size, "licence": licence})


# Order is download order: streets and outlines first, big height tiles last.
add("osm", OSM, "eastern-zone-260101.osm.pbf", 239375590, ODBL)
add("buildings", POLY, "3a03_buildings.csv.gz", 683327763, BOTH)
add("buildings", POLY, "39f9_buildings.csv.gz", 1083248243, BOTH)
add("dem", DEM, "Copernicus_DSM_COG_10_N22_00_E088_00_DEM.tif", 50532585, "Copernicus GLO-30, free with notice")
add("landcover", ESA, "ESA_WorldCover_10m_2021_v200_N21E087_Map.tif", 81771213, CCBY)
for name, size in (("1231333212", 145135973), ("1231333213", 233528913),
                   ("1231333230", 228876900), ("1231333231", 229338606)):
    add("canopy", CHM, name + ".tif", size, CCBY)
for sub, names in (
    ("3a024_2023_06_30/", "2HLVGgE588Q 7DDFHXvWOd8 Rzy3kb7_Y2U TBtjaPTq9tw gVzuclRtHww m0a5ekVvF5M "
                          "pmtDoAzrQo8 qO3pu8BiVlU rtE3KMmlIuo sHh_doD-bTo tuazah8QWXA y4LzTxnuGGc"),
    ("39f8c_2023_06_30/", "5AFcBTYQkOQ AWd_TK7xrzI P5ZVx2IESiU yQh4ZZb6AMo")):
    for n in names.split():
        # The plan gives only the sum of the 16 sizes; each size is pinned in sources.lock.json when fetched.
        add("heights", TEMP, f"tile_{n}.tif", None, BOTH, sub)

doc = {"schema": 1, "heightTilesTotalBytes": 12845439596, "totalBytes": 15820575382, "files": files}
(HERE / "sources.json").write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
print(len(files), "files")
