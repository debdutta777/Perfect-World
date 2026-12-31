# Kolkata map pipeline

Makes the real-geography map pack from open data (`Docs/KOLKATA_CITY_PLAN.md` sections 2-4 and 9, work order WO-3).
Data and results live outside git in `D:/PWWork/geo`; only scripts, hashes, four test tiles and reports are committed.

## Rebuild from nothing (after a disk wipe)

```
python -m venv D:\TOOLS\venvs\geo
D:\TOOLS\venvs\geo\Scripts\python.exe -m pip install --only-binary :all: -r Tools\Geo\requirements.txt
$py = "D:\TOOLS\venvs\geo\Scripts\python.exe"       # always run with -I: scripts and data stay apart
& $py -I Tools\Geo\fetch.py          # 25 files (the plan says 24, its own table lists 25), 15.82 GB, resumes; hashes in sources.lock.json
& $py -I Tools\Geo\clip.py           # regional OSM file -> work/clip.osm.pbf (private: still has names)
& $py -I Tools\Geo\strip.py          # -> release/osm_extract.jsonl.zst (names and closed ground removed)
& $py -I Tools\Geo\google_clip.py    # two big outline files -> work/google_raw.jsonl.zst
& $py -I Tools\Geo\gaps.py           # -> release/gap_outlines.jsonl.zst
& $py -I Tools\Geo\heights.py --tiles first   # -> release/building_heights.jsonl.zst
& $py -I Tools\Geo\ground.py  --tiles first   # -> release/ground_trees.jsonl.zst
& $py -I Tools\Geo\pack.py    --tiles first --out KolkataGeo\tiles   # reads the four released inputs only
& $py -I Tools\Geo\verify.py  --source --pack KolkataGeo\tiles --out KolkataGeo\reports\verify.json
& $py -I Tools\Geo\heightcheck.py ; & $py -I Tools\Geo\density.py
& $py -I Tools\Geo\gates.py          # tests the 14 Gate sites, writes Data/Content/city_site/
& $py -I Tools\Geo\draw.py tiles KolkataGeo\tiles ; & $py -I Tools\Geo\draw.py overview
& $py -I Tools\Geo\test_geo.py --rebuild   # also packs twice again and compares every byte
```

## A whole area (stage 2a: the river core)

```
& $py -I Tools\Geo\area.py run river_core      # areas.json; two workers; start it again after a power-off
& $py -I Tools\Geo\verify.py --source --pack D:\PWWork\geo\pack\river_core --out KolkataGeo\reports\river_core.verify.json --picture river_core_source.png
& $py -I Tools\Geo\landmarks.py river_core      # known places, and where the bridge model replaces the map
& $py -I Tools\Geo\area_report.py river_core    # density, bytes, worst tiles
& $py -I Tools\Geo\draw.py area river_core
& $py -I Tools\Geo\area.py testset river_core   # the four test tiles in git come from the finished area
```

`area.py` works in blocks of 4 x 4 tiles, also takes one ring of tiles around the area for heights, and publishes
`D:/PWWork/geo/pack/river_core/` only when every tile is there. **That folder is not in git**; its hash list is
`KolkataGeo/reports/river_core.manifest.json`. Its own `building_ids.lock.jsonl` starts from the one in git, which holds
the four test tiles only. Keep the big one with the released pack: IDs can be made again from this map file, but not
after a map refresh without it. `area.py bundle river_core` makes one zip in `D:/PWWork/geo/bundle/` with the pack, the ID
lock and the four released inputs; store it off this disk. After a map refresh unpack the lock and run
`area.py run river_core --ids <lock>`.

`KolkataGeo/overlays/landmark_masks.json` says where a landmark model takes the place of map geometry. The pack is never
changed for it.

`--tiles` takes `first` (the four canal-mouth tiles), `all`, or names such as `29_15,30_15`. Long steps save each
tile or block and go on where they stopped. Every output gets its real name only when it is complete.
Saved parts are thrown away by themselves when an input file or the code that made them changes.

## Rules worth knowing

- **Compass:** east = +X, north = -Y. Tile columns count from the west, rows from the NORTH. Local points are whole
  centimetres from a tile's north-west corner, y south, so nothing is ever flipped. Constants: `citygeo.py`;
  in C++ the projection and origin are in `CityFrame.h` and the tile grid in `CityPack.h`. `test_geo.py` compares them.
- **Names** pass only by class and form (`names.py`). `work/dropped_names.txt` and `kept_names.txt` are for review and
  must not be committed.
- **Pack = real geography.** Nabapara, Gate sites and landmarks never go in. Plot cuts, street widths and default
  heights are rules, and each building says which rule gave its height.
- **Compression is raw deflate, not zstd** as the plan says: the portable core has no zstd decoder, and deflate needs
  about 200 lines. The released inputs use zstd.
- **Closed ground** is what the map tags as defence, port, airport, power, prison or water works, plus the outlines in
  `closed_ground.json`, because the Kolkata docks are tagged only as works land. `strip.py` stops if a listed outline is
  missing from a newer map, and `test_geo.py` checks named spots. A person who knows the city should review that list.
- **Street widths** never go below `shapes.FLOOR`. Machine-drawn houses are cut back to `shapes.CLEAR`, tracks and mapped
  houses. A mapped house inside the least width marks the street `Tight`; the `.tight.csv` report lists every such street
  with its real free width. Only bridges and tunnels are left out, never a street because of its layer number.
- **A mapped house on the middle of a main street** (within 20 cm of its line) is cut back to the street's `FLOOR` width.
  Minor streets become covered passages there. Nothing else ever changes a mapped outline.
- **Towers** (8 mapped floors or more) are never cut into plots. Mapped heights more than three times off the raster are
  listed in `<area>.density.json` under `mappedHeightFarFromRaster`.
- **Trees** stand clear of every carriageway and track; `verify.py` checks it.
- **Gate sites** are in `city_site.kolkata.json.draft`. The name is deliberate: the content loader reads every `*.json`
  under `Data/Content` and would refuse the unknown type `city_site`. Rename it when `ContentSchemas.cpp` knows the type
  and `manifest.json` is made again.
