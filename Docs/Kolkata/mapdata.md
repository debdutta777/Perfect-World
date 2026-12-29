# Kolkata map data survey (mapdata)

Survey date: 2026-12-29. Tags: **[M]** measured by me today (HEAD request, bucket listing, Overpass aggregate query, or arithmetic); **[S]** sourced, URL given; **[E]** my estimate. Nothing was downloaded as a data set. I did stream one index file (Microsoft's list of links), the headers (first 4 KB) of 92 raster tiles, and one boundary outline file, without keeping data. Licence notes are a reading of published terms, not legal advice.

## 1. Answer

- Build from **OpenStreetMap** (roads, rail, metro, tram, water, parks, building footprints), fill missing buildings from **Google Open Buildings v3**, take heights from **Google Open Buildings 2.5D Temporal 2023**, trees from **Meta/WRI canopy height v2**, ground cover from **ESA WorldCover**, and shape the nearly flat ground from a smoothed **Copernicus GLO-30**.
- **Rectangle: latitude 22.43 to 22.68 N, longitude 88.22 to 88.52 E. 30.86 km x 27.68 km = 854 km2 [M].**
- **465,610 buildings and 12,109 km of roads and paths are already in OSM inside it [M].**
- Heights are the weak point: only 177 OSM buildings have a height and 1,762 a floor count [M]. The 2.5D raster is the only usable per-building source found, and nobody has published a Kolkata accuracy figure that I could find.
- "Bigger than any other game" is **not true without a qualifier** (section 7).

## 2. Rectangle, projection, areas

| Item | Value |
|---|---|
| South, west, north, east | 22.43, 88.22, 22.68, 88.52 |
| Size | 30.857 x 27.684 km, 854.2 km2 [M, WGS84 arithmetic] |
| Contains | All of the KMC boundary in OSM (lat 22.4335-22.6326, lon 88.2421-88.4590 [M]), the Howrah level-6 boundary (lat 22.549-22.641, lon 88.269-88.365 [M]); Salt Lake, the airport and most or all of New Town by coordinates [E; check against the boundary] |
| Excluded | Barrackpore belt, Serampore/Chandannagar, Kalyani, Uluberia, Baruipur |

**Projection.** Use a custom transverse Mercator: `+proj=tmerc +lat_0=22.555 +lon_0=88.37 +k=1 +x_0=0 +y_0=0 +ellps=WGS84 +units=m`. Scale error at the east and west edges is about 3 parts per million (5 cm over the half width) [E, formula]. EPSG:32645 (UTM 45N) is good for reading the rasters, but its grid north is turned about 0.5 degrees here [E], so do not use it as the world frame. Unreal: X = east, Y = -north, centimetres. At 15 km from the origin, use Large World Coordinates (the default in UE5) and store tile-local coordinates.

**Areas**

| Area | km2 | Source |
|---|---:|---|
| Kolkata Municipal Corporation | 206.08 | [S] https://en.wikipedia.org/wiki/Kolkata |
| Howrah city | 63.55 | [S] https://en.wikipedia.org/wiki/Howrah |
| Bidhannagar Municipal Corporation (Salt Lake and parts of Rajarhat) | 60.5 | [S] https://en.wikipedia.org/wiki/Bidhannagar_Municipal_Corporation |
| New Town | 93.3 (another passage: 93.9 proposed) | [S] https://en.wikipedia.org/wiki/New_Town,_Kolkata |
| **KMC + Howrah + Bidhannagar + New Town** | **about 423** | [E] sum; the last two may overlap in Rajarhat |
| Kolkata urban area | 1,056.13 | [S] https://en.wikipedia.org/wiki/Kolkata_metropolitan_area |
| Metropolitan area | 1,876 / 1,886.67 / 1,888 | [S] the same two Wikipedia pages disagree; 1,888 is attributed to KMDA |

Salt Lake township alone was not sourced; the figure above is the whole corporation.

## 3. OpenStreetMap

**Files [M, HEAD]**
- `https://download.geofabrik.de/asia/india/eastern-zone-latest.osm.pbf` redirects to `.../asia/india/eastern-zone/eastern-zone-261228.osm.pbf`: **248,857,132 bytes**, dated 2026-12-28. Its outline contains central Kolkata [M, point-in-polygon]. An `.md5` sits beside it.
- No separate West Bengal file was found. The shapefile and GeoPackage URLs I guessed returned 404. BBBike lists no Kolkata extract.
- Save the dated file name and md5 in the pipeline: "latest" changes daily, so rebuilds after a disk wipe will differ. Dated files may not be kept forever, so keep the clipped, compiled result as a release asset.
- Overpass (`overpass-api.de`) works for small checks and answered every query here. Do not use it for the full extract.

**Contents of the rectangle [M, Overpass]**

Rows marked * were counted on a slightly smaller box (south edge 22.44).

| Feature | Count | Length |
|---|---:|---:|
| Buildings | 465,610 (2,502,636 outline nodes) | mean perimeter 46 m |
| All `highway` ways | 82,927 | **12,109 km** |
| motorway to tertiary, with links | 5,917 | 2,014 km |
| residential, living street, unclassified | 62,382 | 8,445 km |
| service, footway, path and similar * | 14,410 | 1,608 km |
| One-way ways * | 4,582 | 1,073 km |
| Railway track | 1,088 | 819 km |
| Metro track (each track counted; includes yards) | 230 | 194 km |
| Railway under construction | 29 | 148 km |
| Tram track | 170 | 73 km |
| Disused or abandoned rail | 53 | 27 km |
| Water areas (ways) | 5,613 | about 4,900 tagged pond * |
| Waterways | 412 | 473 km |

Dual carriageways are drawn as two ways, so road centreline length is roughly **11,500 km [E]**. Inside KMC: 213,969 buildings and 4,569 km of ways [M].

**Completeness, read from tags [M] ***
- Geometry strong: the street net is dense everywhere, including lanes. 
- Attributes weak: names on 5,638 of 81,228 ways (7%), lanes on 1,346, surface on 3,214, width on 270. Only 4,815 buildings have a type other than `yes`; 6,807 have a name.
- Street objects are almost absent: 1,623 trees, 907 lamps, 73 traffic signals, 500 bus stops. These must be generated by rule.
- 1,320 parks, gardens and pitches; 1,306 road bridges; 207 metro entrances; 114 stations.
- Tram track in OSM includes lines that may no longer run. I did not establish which routes operate; the design should choose.

**Building count per cell** (about 4.4 x 5.1 km each, south edge 22.44 [M]; columns start at longitude 88.22, step 0.05)

| South edge | 88.22 | 88.27 | 88.32 | 88.37 | 88.42 | 88.47 |
|---|---:|---:|---:|---:|---:|---:|
| 22.64 | 98 | 5,423 | 19,622 | 31,417 | 19,365 | 2,043 |
| 22.60 | 2,849 | 15,613 | 19,815 | 32,442 | 25,574 | 6,212 |
| 22.56 | 1,186 | 14,449 | 23,354 | 24,243 | 15,951 | 3,888 |
| 22.52 | 67 | 979 | 18,375 | 19,095 | 1,185 | 243 |
| 22.48 | 224 | 26,121 | 36,826 | 27,348 | 95 | 77 |
| 22.44 | 17 | 21,965 | 25,302 | 26,555 | 107 | 0 |

The core and south are well covered. The west column (outer Howrah) and the cell at 22.52/88.27 (Metiabruz, Garden Reach, Botanic Garden side) look under-mapped [E]; the east column is mostly wetland, so low counts there are partly real. Fill the gaps from Google.

## 4. Licence consequences

**ODbL (OSM, Overture buildings/transport/base/divisions).** Commercial use is allowed.
- Attribution: a game may credit on a start-up splash screen, credits page, menu or in the interface [S: https://osmfoundation.org/wiki/Licence/Attribution_Guidelines]. Text: "Map data (c) OpenStreetMap contributors, available under the Open Database License", with both URLs.
- Share-alike: the clipped, merged and simplified tile files are a derivative database. When the game ships, they (or the full method and changes) must be offered free under ODbL [S: https://opendatacommons.org/licenses/odbl/1-0/ sections 4.4 and 4.6].
- This does **not** by itself reach code, rules, story, or art. The OSMF FAQ does not address game assets directly [S: https://osmfoundation.org/wiki/Licence/Licence_and_Legal_FAQ]. Procedural meshes made from the tiles are best argued as Produced Works [E].
- Restricted packaging: section 4.7 needs an equally accessible unrestricted copy. Publishing the tiles openly on GitHub satisfies this [E].
- Mixing: if OSM and other data are both used for the **same feature type** in the same region, share-alike covers the mix [S: https://osmfoundation.org/wiki/Community_Guidelines/Horizontal_Map_Layers_-_Guideline]. So treat merged buildings as ODbL throughout.
- Repository layout: `KolkataGeo/` with its own ODbL `LICENSE` and `ATTRIBUTION`; keep gameplay data (gate sites, quests, invented names) in **separate files keyed by game ID**, so it remains an independent collection. Do not write quest data into the geo tiles.

**CC BY 4.0 (Google, WorldCover, Meta canopy).** Credit and state changes. Keep each as its own layer.
**CDLA-Permissive 2.0 (Microsoft).** Pass on the licence text; no share-alike.
**Copernicus DEM.** The licence grants reproduction, distribution, public communication, adaptation and combination, free of charge, and does not limit commercial use. It requires the notice "produced using Copernicus WorldDEM-30 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved" plus a no-liability sentence [S: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf].

**Indian geospatial rules.** The 2021 guidelines restrict data finer than 1 m horizontal / 3 m vertical for foreign entities, and reserve street-level survey for Indian entities [S: https://dst.gov.in/sites/default/files/Final%20Approved%20Guidelines%20on%20Geospatial%20Data.pdf, found through secondary summaries; I did not read the original]. The sources chosen here are public and generally coarser [E], but a commercial release should get a legal check.

**Names.** OSM holds real shops, schools, hospitals, offices and brands (3,674 amenities, 900 shops, 6,807 named buildings [M]). The importer must use an allow-list: keep only names of roads, localities, water, bridges and stations that pass `NAMING.md`; **drop every other name, operator, brand, website and phone tag before anything is written to the repository.** Keep the amenity class only.

## 5. Buildings and heights

| Source | URL and size [M unless noted] | Licence | Verdict |
|---|---|---|---|
| OSM | in the 249 MB file | ODbL | **Primary footprints** |
| Google Open Buildings v3 polygons | `https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_6_gzip_no_header/3a03_buildings.csv.gz` 683,327,763 bytes; `.../39f9_buildings.csv.gz` 1,083,248,243 bytes | CC BY 4.0 or ODbL, your choice [S: https://sites.research.google/gr/open-buildings/] | **Gap filler.** Both files are needed. (Level-4 files are 1.80 and 8.42 GB; avoid.) Confidence, area and outline; no height. Contiguous roofs merge, and tall roofs shift [S] |
| Google 2.5D Temporal v1 | Bucket `open-buildings-temporal-data`, `v1/geotiffs/3a024_2023_06_30/` and `39f8c_2023_06_30/` | CC BY 4.0 or ODbL [S: https://sites.research.google/gr/open-buildings/temporal/] | **Primary heights** |
| Microsoft footprints | quadkeys 123133321 (177.8 MB) and 123133323 (160.0 MB), region India, listed in `https://minedbuildings.z5.web.core.windows.net/global-buildings/dataset-links.csv` | CDLA-Permissive 2.0 [S: https://github.com/microsoft/GlobalMLBuildingFootprints] | Backup and cross-check. South Asia precision 94.8%, recall 76.7% [S]. Heights for Kolkata not verified |
| Overture Maps | `s3://overturemaps-us-west-2/release/2026-12-16.0/` (current; only two releases are listed, so old ones disappear) | Buildings ODbL [S: https://docs.overturemaps.org/attribution/] | Convenient pre-merged OSM + Google + others with stable IDs. **Good alternative to merging ourselves**; Kolkata count not checked |
| GlobalBuildingAtlas | https://github.com/zhu-xlab/GlobalBuildingAtlas | LoD1, polygons and heights **CC BY-NC 4.0** [S] | **Reject: non-commercial.** Only its ODbL polygon subset is usable |
| GHS-BUILT-H R2023A | GHSL, 100 m, 2018 | reuse with acknowledgement [S: https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_BUILT_H] | Coarse sanity check only |

**2.5D Temporal details.** Files are 12.5 x 12.5 km, 0.5 m pixels, 3 bands, UTM 45N [M]. Effective detail is about 4 m [S]. **16 files overlap the rectangle: 12.85 GB for 2023 [M]** (measured on the box with south edge 22.44; the same files cover 22.43). The two S2 folders overlap, so use nodata-aware merging. Each file is a GeoTIFF, so rasterio can probably read only the needed window over HTTP; tiling was not checked.
- Accuracy: Google states 1.5 m mean absolute error, evaluated only in North America, Europe and Japan [S]. An independent study of three cities reports a tendency to overestimate [S: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12354800/]. No Kolkata evaluation found.
- Expect towers in New Town and along the eastern bypass to be the worst cases [E]. Check about 30 known buildings and hand-correct landmarks.

**Height rule.** (1) OSM height; (2) OSM floors x 3.1 m; (3) robust median of the 2.5D height over the footprint shrunk by 1-2 m; (4) neighbourhood default from footprint area. Snap to whole floors and store which rule was used.

**Building count for planning: 465,610 confirmed in OSM [M]; 550,000 to 800,000 after gap filling [E, low confidence].** Budget for 800,000. One OSM outline can cover several joined houses, so visible frontages may be higher.

## 6. Ground, land cover, trees, lights

| Layer | Source, size | Licence | Use |
|---|---|---|---|
| Elevation | `https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N22_00_E088_00_DEM/Copernicus_DSM_COG_10_N22_00_E088_00_DEM.tif`, 50,532,585 bytes [M]. One tile covers the rectangle | Copernicus, above | 30 m **surface** model: it includes roofs and trees. Accuracy under 4 m (90%) [S: EEA catalogue], comparable to the city's whole relief of 1.5-9 m [S: Wikipedia]. Mask buildings and trees, take low percentiles, smooth over 300-500 m, clamp to about 1-10 m. Author river banks, ghats, embankments and bridge ramps by rule |
| FABDEM (bare-earth version) | not checked today | Non-commercial, from memory | Avoid unless the licence is checked |
| Land cover | `https://esa-worldcover.s3.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N21E087_Map.tif`, 81,771,213 bytes [M]; 10 m, 2021 | CC BY 4.0 [S: Overture attribution page] | Wetland, grass, crop, bare ground |
| Water history | `https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_80E_30Nv1_4_2021.tif`, 83,431,512 bytes [M]; 30 m | Copernicus programme, free with credit; not re-checked today | Optional check on ponds and wetlands |
| Trees | `https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/` files 1231333212 (145,135,973), 1231333213 (233,528,913), 1231333230 (228,876,900), 1231333231 (229,338,606 bytes): **837 MB** [M]; about 1 m | CC BY 4.0 [S: https://registry.opendata.aws/dataforgood-fb-forestsv2/] | Canopy peaks become tree positions and heights. OSM trees are far too few |
| Night lights | VIIRS annual VNL v2.2, about 500 m | CC BY 4.0 for many products [S: https://eogdata.mines.edu/products/vnl/]; an account may be needed | **Skip.** About 60 x 55 pixels over the whole map. Derive lighting from road class and building density. NASA Black Marble VNP46A4 is the open alternative, same detail |

**Raw input total: about 16 GB** with full 2.5D tiles, about 3 GB plus window reads otherwise [E from measured sizes]. This fits D:. It cannot go in the repository.

## 7. How big is "bigger than any other game"?

Published sizes are mostly press or fan estimates, and they conflict. Water is often included.

**Hand-built city games**

| Game | km2 | Source |
|---|---:|---|
| Watch Dogs: Legion | 11-12 with water, about 9 land | https://progameguides.com/guides/watch-dogs-legion-map-size-comparisons/ |
| Spider-Man 2 | 20.8, 25% water | https://www.ggrecon.com/guides/spider-man-2-map-size/ |
| L.A. Noire | about 21 | https://lanoire.fandom.com/wiki/Los_Angeles |
| Cyberpunk 2077 | about 24 (pre-release estimate); another article says 110 | https://twinfinite.net/features/heres-how-big-cyberpunk-2077s-map-is-measured/ |
| GTA V (city and country) | 48-80 | https://stevivor.com/guides/gta-6-map-size/ |
| GTA 6 (state) | no official figure; estimates 81-160, one outlier 300-340 | same |
| **True Crime: Streets of LA (2003)** | **622** | https://en.wikipedia.org/wiki/True_Crime:_Streets_of_LA |

**Large landscape or driving maps**

| Game | km2 | Source |
|---|---:|---|
| Red Dead Redemption 2 | about 75 | https://screenrant.com/biggest-open-world-video-games-ranked-size/ |
| Just Cause 3 and 4 | about 1,020-1,035, much of it sea | https://whatculture.com/gaming/10-biggest-open-world-maps-in-video-games-2 |
| Test Drive Unlimited (Oahu, 1:1) | about 1,545 (forum figure) | https://steamcommunity.com/app/1249970/discussions/0/6163789298342158272 |
| Assetto Corsa EVO Eifel (region, planned) | about 1,550 (600 sq mi) | https://www.gtplanet.net/assetto-corsa-evo-eifel-map-20241210/ |
| The Crew (scaled-down USA) | about 5,000 | https://whatculture.com/gaming/10-biggest-open-world-maps-in-video-games-2 |
| FUEL (largely generated) | 14,400, Guinness | https://www.guinnessworldrecords.com/world-records/110300-largest-playable-area-in-a-racing-videogame |

**Procedural or whole-planet:** Daggerfall, about 160,000-210,000 (press figures vary). Microsoft Flight Simulator covers the whole Earth, and No Man's Sky and Elite Dangerous are effectively unlimited (common knowledge, not sourced today).

**Honest wording.** At 854 km2 the map is about 10 times the usual GTA V figure and larger than every city game in this list, including True Crime. Supported phrase: "a full-scale Kolkata, larger than any city map we know of in a walkable open-world game". Not supported: "the biggest map of any game". Even the whole 1,888 km2 metropolitan area would not beat The Crew or FUEL. The claim also depends on the full 854 km2 being open to walk: the four urban bodies cover about 423 km2, and the rest is river, wetland and outer suburb. If only that core ships, True Crime is larger.

## 8. Processing pipeline (Python 3.13, Windows)

Machine has Python 3.13.14 and 358 GB free on D: [M].

**Wheels confirmed on PyPI for cp313 or abi3 win_amd64, or pure Python [M]:** osmium 4.4.0, shapely 2.2.0, pyproj 3.8.0, rasterio 1.5.2, pyogrio 0.13.0, geopandas 1.2.1, duckdb 2.0.1, pyarrow 27.0.0, numpy 2.6.0, scipy 1.18.1, numba 0.68.1, mapbox-earcut 2.1.0, zstandard 0.26.0, rtree 1.4.1, opencv-python-headless 5.1.0.95, scikit-image 0.26.0, s2sphere 0.2.5, overturemaps 2.2.0, pyrosm 0.29.1, manifold3d 4.0.0. **No matching wheel for s2geometry** (use s2sphere). `triangle` declares LGPL; use mapbox-earcut. Whether these newest versions work together was not tested; pin and test them. No separate GDAL install should be needed: rasterio and pyogrio wheels bundle it.

Steps (each resumable, output written to a temporary name and then renamed):
1. **fetch**: read `sources.json` (URL, bytes, hash, licence); resume partial downloads; verify; write a lock file.
2. **clip**: one osmium pass to the rectangle plus 500 m. Assemble multipolygons (river, large buildings).
3. **sanitise**: apply the tag and name allow-list. Nothing with a real business name goes past here.
4. **project** to the local metric frame; repair geometry.
5. **buildings**: keep OSM; add Google outlines with confidence at or above the tile's 80% precision threshold and overlap below 0.2 with any OSM building; cut against roads, rail and water; simplify by 0.3 m; assign height and floors.
6. **roads**: build a graph; width from tags, else class defaults; detect dual carriageways; compute junctions, bridge and tunnel levels from `layer`.
7. **ground, water, trees**: rasters to a 16 m height grid, 8 m land-cover grid and tree points outside roads and buildings.
8. **tile**: split into **512 m tiles: 61 x 55 = 3,355** [M arithmetic]. A building belongs to the tile holding its centroid; roads are split with shared edge vertices.
9. **pack**: versioned little-endian binary, 16-bit tile-local coordinates at 1 cm (512 m = 51,200 steps, fits), zstd per tile, with an index and content hashes. Stable feature ID = source plus source ID, so gate sites and saves survive a rebuild.
10. **verify**: counts per tile against section 3, no overlaps with roads, no blocked real names, and a rendered overview PNG.

**Output size [E]:** 800,000 buildings at 6 vertices x 4 bytes plus 24 bytes of attributes is about 38 MB raw; roads (648,370 nodes [M]) about 6 MB; trees, ground and water about 20-40 MB. After zstd, **30-60 MB in total**. That is large beside an 80 MB repository and every regeneration would add to history. Commit scripts, `sources.json`, licences and a small test area; publish the full pack as a **GitHub Release asset**, which also meets the ODbL offer.

**Run time [E]:** downloads depend on the link; processing perhaps 1-3 hours on 8 cores. Work tile by tile to stay inside 22 GB RAM.

## 9. Risks and open items

1. **Downloads need owner approval**: about 3 GB minimum, 16 GB with full rasters.
2. Owner should accept that the map tiles will be public under ODbL.
3. Heights unverified for Kolkata. Do a spot check before generating the city.
4. OSM gives shape, not appearance. Facades, shopfronts and street clutter need archetype art; none of these sources supplies photos.
5. Tram and under-construction metro status need a design decision for the near-future setting.
6. Nabapara is fictional: reserve a place for it and replace the real tiles there.
7. Docs still say Howrah should be its own city context (`NAMING.md`); this rectangle includes it, so the docs need an owner decision.
8. Legal review before commercial release: ODbL boundary, Indian geospatial rules.
