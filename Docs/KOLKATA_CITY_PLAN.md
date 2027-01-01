# Kolkata: the full city plan

2026-12-29, revised the same day after two independent reviews (appendix B). **Status: planned. Nothing here has run in Unreal.** The owner has not yet answered section 12.
Based on five surveys in `Docs/Kolkata/`: `canon.md`, `mapdata.md`, `landmarks.md`, `engine.md`, `buildings.md`. Graphics list: `Docs/Kolkata/GRAPHICS_TARGETS.md`.
**Labels:** [M] measured, [S] sourced (links are in the named survey, or given here), [E] estimate, [C] calculated from the other numbers. All frame-time, memory and bake numbers are estimates until Stage 0 measures them.
Where this plan and a survey disagree, this plan is the newer one.

## 1. What the player gets

- **The real Kolkata, full size.** Every mapped street, lane, bridge, canal, rail line and pond from Dakshineswar to the southern suburbs, and from Howrah across the river to New Town. One metre in the game is one metre in the city.
- **You can walk out of your lane in Nabapara and keep going** with no loading screen. Buses, trams, metro, ferries and autos cover long distances.
- **Real 3D buildings** on their mapped outlines. The famous places are modelled one by one.
- **Fourteen Gate towers**, each standing over a dungeon Gate and changing its neighbourhood: cordons, detours, inspectors, markets for the crews, warning lamps, and a shape on the skyline that you learn to steer by.
- **A map** with real street and area names, your position, transport and the Gate towers.
- **Your present game stays.** Nabapara, home, school, shops and saves keep working. Nobody has to go near a Gate.

**Three things to know before saying yes**

1. **It will not be bigger than every other game.** Some driving and generated games are larger. Section 2 gives the claim we can defend.
2. **The first full city will look plain.** Until Stage 4, most buildings have the right place, outline and height, but flat fronts with drawn windows. Recessed windows, balconies, wires, signs and stalls come first to one finished showcase area, which now comes early (section 10), and then spread out.
3. **This plan does not contain a playable dungeon.** The towers are full exteriors, plus one guided, no-fight visit inside the first one. Real dungeon play needs creatures, an age rating and injury rules that do not exist yet (decision 10).

Also not included: every building open inside (section 5.6), real shop or company names, or a survey-accurate copy.

## 2. Area, scale and honest size

| Item | Value |
|---|---|
| Rectangle | 22.43-22.68 N, 88.22-88.52 E: 30.86 x 27.68 km, **854 km²** [M] |
| Contains | All of the Kolkata municipal area (206 km² [S]), Howrah city (64 [S]), Salt Lake and its corporation area (61 [S]), New Town (93 [S]); together about 423 km² [E]. The rest is river, wetland and outer suburb |
| Mapped content | 465,610 buildings, 12,109 km of roads and paths [M]; plan for up to 800,000 buildings after gap filling [E] |
| Scale | 1:1. Walking its width in a straight line takes about 6 real hours [E] |

**Size claim.** "Bigger than any other game" is not true and we should not print it. The Crew (about 5,000 km²), FUEL (14,400) and Daggerfall are larger [S]. True Crime: Streets of LA is reported at 622 km² [S]. The claim the research supports is: **"a full-scale Kolkata, larger than any city map we know of in a walkable open-world game"**. It becomes true only when all 854 km² can be walked (end of Stage 2c). The 423 km² core alone is smaller than True Crime's city. Decision 9 asks the owner to accept this.

## 3. Four foundations to settle first

Points marked * replace an older rule and need a dated line in `Docs/GAME_PLAN.md` §10.

1. **Compass.** East = +X, north = **-Y**. Any other choice mirrors Kolkata in Unreal. The sun code (`PerfectWorldSky.h:24`) and traffic sides (`NeighbourhoodPlan.cpp:82-86`) use the opposite and must be fixed, with a test that a car going east keeps to the north side. That is left-hand traffic.
2. **Origin.** Nabapara's centimetre coordinates do not change, because saves, routes, tests and interiors use them. The city is placed around it: `X = (E - E0) x 100`, `Y = -(N - N0) x 100`. E and N are metres in the project's own projection (`+proj=tmerc +lat_0=22.555 +lon_0=88.37 +k=1 +ellps=WGS84`). Provisional `E0 = -65, N0 = 6164`, frozen in Stage 1. The far corner is about 25 km away, which Unreal's large coordinates handle.
3. **Streaming.*** The project's own streamer, not World Partition. One continuous city, not one map per district. World Partition would need an estimated 26-105 hours of baking for 206 km² alone and survives power-offs badly.
4. **Real map data.*** OpenStreetMap is used for streets, water, landmarks and skyline. Businesses, institutions, people and incidents stay invented.


## 4. Data pipeline

### 4.1 Sources

| Layer | Source | Size [M] | Licence |
|---|---|---|---|
| Streets, rail, water, outlines | OpenStreetMap, Geofabrik eastern-zone, **first-of-year file** 2026-01-01 (or 2027-01-01 once it is served) | 239 MB | ODbL |
| Missing buildings | Google Open Buildings v3, tiles 3a03 and 39f9 | 1.77 GB | CC BY 4.0 / ODbL |
| Heights | Google Open Buildings 2.5D 2023, 16 tiles | 12.85 GB in full; reading only parts is untested | CC BY 4.0 / ODbL |
| Trees | Meta/WRI canopy height v2, 4 tiles | 837 MB | CC BY 4.0 |
| Ground cover | ESA WorldCover 2021 | 82 MB | CC BY 4.0 |
| Ground level | Copernicus GLO-30, 1 tile | 51 MB | Free with notice |

Exact files are in appendix A. Total about 15.8 GB, or about 3 GB plus parts of the height files.

**Why a first-of-year file.** Geofabrik deletes ordinary daily files. Checked today: 28 and 27 December are served; 20 and 15 December, 1 September and 1 August return 404; 1 January 2026 and 1 January 2025 are still served [M]. Even so, we do not rely on it (section 9).

Rejected: Google Maps, Earth and Street View; stock photos; GlobalBuildingAtlas heights (non-commercial).

### 4.2 Steps (`Tools/Geo/`, Python 3.13, each step resumable, output renamed only when complete)

1. **fetch**: read `sources.json` (dated URL, bytes, hash, licence), resume partial files, verify.
2. **clip** to the rectangle plus 500 m.
3. **strip**: allow-list of names for streets, areas, water, bridges, parks, ghats and approved monuments. Every other name, operator, brand, phone and website is dropped here. Defence, port, airside, power and water-plant interiors are blanked and become a wall, trees and a closed gate.
4. **project** to metres and repair shapes.
5. **buildings**: OSM first, Google fills gaps; split street outlines wider than 14 m into 4.5-9 m plots unless the type is large. Height order: OSM height, floors x 3.1 m, 2.5D raster median, neighbourhood default. Record which rule was used. **The height raster stops at 100 m** [S: https://sites.research.google/gr/open-buildings/temporal/], so any value of 95 m or more counts as unknown and comes from OSM or a hand-made list of tall buildings.
6. **roads**: one graph with bridge and tunnel levels; width from tags or class, then narrowed to the real gap between buildings. Never cut a building to fit a road.
7. **ground, water, trees**: heavily smoothed ground of 1-10 m, river banks by rule, trees from canopy peaks.
8. **pack**: 512 m tiles, 61 x 55 = 3,355, 1 cm local coordinates, zstd, hashes, a pinned revision number. About 30-60 MB in total [E]. **Real geography only.** Nothing invented is written here.
9. **overlay**: Nabapara, Gate sites and landmarks stay in separate files. Each has its own mask outline and replacement content, keyed by game ID. The bake and the game apply them on top of the pack; the released pack is never changed by them.
10. **verify**: counts against the survey, no road through a building, no blocked name, all public streets connected, no Gate near a protected place (section 6.3), one overview picture.

Building IDs are `bldg.kolkata.<tile>.<hash>`, frozen in a lock file so a map refresh cannot renumber them.

**Height check before Stage 2.** Test set: the 177 OSM buildings with a height and the 1,762 with a floor count [M]. Pass: median error below 3.1 m (one floor) for buildings under 95 m. At least ten towers above 100 m are checked by hand. If it fails, use neighbourhood defaults adjusted by the raster and tell the owner that the skyline is approximate.

**Density check before any budget is fixed.** Run the plot splitter on the three densest cells first and report buildings and instances per render tile at the median, 95th percentile and maximum.

## 5. Engine and city systems

### 5.1 How a tile is drawn

One 512 m data tile holds four 256 m render tiles. The key idea is that **the plain city is a finished layer, and detail replaces it near the player**. That is why all streets can be walkable early.

| Layer | Made by | Shown |
|---|---|---|
| A. Ground, roofs, blind walls, bridge decks | Editor bake, one Nanite mesh per render tile | wherever the tile is loaded |
| B. Plain fronts: true outline and height, windows drawn by the material from bays, floors and seed | **A separate** baked Nanite mesh per render tile | loaded tiles without detail |
| C. Detailed fronts: recessed panels, balconies, signs, wires | Runtime instances from the C++20 facade rules | tiles touching 0-384 m (Stage 3 on) |
| D. Far blocks: everything in A and B, simplified, 1,024 m | Baked, about 31 x 28 = 868 blocks | beyond the loaded tiles, to about 6 km |
| E. Light proxies: 1-4 simple boxes per building, coloured from the record, invisible to the camera | Runtime instances | about 0-250 m |
| F. Collision | Built from tile data, one body per tile in 64 m parts. Never from art | 0-192 m |
| G. Skyline landmarks, bridges, Gate towers | Own meshes, always loaded in a far version | to the horizon |

**One owner per area, so nothing is drawn twice.** A far block is shown only when all of it is more than 640 m from the player. Otherwise it is hidden and all 16 of its render tiles are loaded. That is at most 5 blocks, or 80 render tiles [C]. Inside a loaded tile, either B or C is shown, never both, with a dithered change-over. A new layer must be ready before the old one is hidden.

**Drawing and lighting are separate.** A 256 m building mesh would get distance-field cells of about 2 m and 12 light cards by default [engine source: `MeshDistanceFieldUtilities.cpp`, `DistanceFieldAtlas.cpp`, `EngineTypes.h`]. Lanes here are 2.5-3 m wide, so they would leak light or fill in. Cutting the city into 64 m pieces would mean 214,720 meshes [C] and is not planned. So building meshes (B, C, D) have their distance field and light cards switched off, and Lumen sees the simple boxes in layer E and the ground in layer A. Roofs and blind walls in A follow the same rule: if Stage 0 shows leaks, they move to B. Whether hidden boxes light the scene well enough is unproven; Stage 0 tests it against 256, 128 and 64 m meshes.

Near and far versions read the same record, so floors, colours and window counts do not change at the switch.
Baked meshes are needed because packaged games cannot build Nanite meshes [engine source]. Whole-city detail must never be placed at once: about 27 million pieces before wall panels, or about 64 million with them [E], against a limit of 16.8 million [engine source].

### 5.2 Budgets for the RTX 5060, 1080p at 67% internal with TSR [E]

| Item | Budget |
|---|---|
| GPU / game thread | 13.5 ms, limit 14 / 10.5 ms, limit 11 (60 frames a second) |
| Video memory / RAM | 5.8 GB, limit 6.5 / 8 GB, limit 10 |
| Loaded instances | 460,000, limit 800,000 |
| Detailed instances per render tile | **Provisional:** 15,000, limit 20,000 |
| Nanite materials / other draw calls | 60 / 1,500 |
| Texture pool / Nanite pool | 1,500 MB / 512 MB |
| Publishing tiles in one frame | 1.5 ms, limit 2 |
| Moving / parked vehicles | 40 / 150 |
| People: full / simple / far | 12 / 40 / 150 |

The densest mapped cell averages about 105 buildings per render tile. At 140 pieces each that is about 14,800 instances before gap filling, plot splitting and street props [C]. Real peaks may pass 20,000; the density check in section 4.2 sets the final cap. Tiles above it lose rear and flank pieces first.

**All fourteen required effects have a place in the budget.**

| GPU cost while walking | ms [E] | Extra memory [E] |
|---|---:|---:|
| Nanite and PBR materials, roughness and occlusion maps, procedural instancing | 3.2 | in the base 5.5 GB |
| Shadows | 2.2 | " |
| Lumen light and reflections, including emissive (Medium setting) | 2.2 | " |
| Lamps, sky, clouds, volumetric fog | 1.8 | " |
| People, glass, other | 1.2 | " |
| TSR, colour grading, other post effects | 1.5 | " |
| Displacement, near the camera only | 0.6 | 150 MB |
| Clear coat | 0.2 | 10 MB |
| Particles | 0.4 | 50 MB |
| Motion blur | 0.2 | 20 MB |
| **Total** | **13.5** | **about 5.8 GB with the two lines below** |
| Reserve, not to be spent | 0.5 | 700 MB |

- **What pays for it:** Lumen starts at Medium instead of High, and shadows and Nanite are trimmed by 0.3 ms each from the engine survey's figures.
- **Depth of field** (0.6 ms, 20 MB) runs only in conversations, photo mode and close inspection, where displacement and motion blur are off.
- **Planar reflection** (about 1.5 ms, 60 MB) runs at one hero place at a time. There the limit is 16 ms, with detail range cut to 256 m.
- **HDRI skies** are the reference for the live sky, so they cost nothing while playing.

**Planar reflection needs two packaged builds.** Its project switch is read-only, recompiles all shaders and adds cost to every frame [engine source: `BasePassRendering.cpp:117-123`]. Stage 0 measures one build with it and one without. If it costs more than 0.3 ms everywhere, the recommendation is Lumen reflections instead, and the owner is asked.

Start with software Lumen; ray tracing stays off. Experimental plugins (FastGeo, Mass crowd, Water, Nanite Foliage) are not relied on.

**If it is too slow**, in this order: 58% internal resolution, lower shadows, 256 m of detail, fewer props. Never a smaller map first. If tiles cause hitches: save each tile as a small streamed level, still without World Partition.

### 5.3 Buildings

- C++20 rules turn outline, type and seed into parts. A prototype took 0.17 ms per building [M].
- Eleven types: old north row house, courtyard mansion, colonial commercial block, deco house, plain walk-up, developer flats, tower estate, low settlement house, warehouse, institution, market hall. A hand-painted era map, outline size, road class and height choose the type; 55% of a street shares one type.
- Party walls are blank, street sides get whole bays, spare width goes into piers. Openings are never stretched.
- Target kit: 12 window, 9 balcony, 8 cornice and 14 ground-floor families, 24 colours, each window family with 3 ages. No neighbour within 4 plots repeats the same window and colour. 5-8% of plots are oddities.
- **Fix first:** the wall material stretches on angled walls (1.41 times at 45°) and uses one global ground height.
- The survey's test street looked clean and Mediterranean. **Wires, signs, stains, stalls, laundry and people come before more building types.**
- Bengali text is shaped in Unreal, not Blender 5.3, which breaks conjuncts [M]. A 250-word atlas gives about 28,800 invented names. A Bengali reader checks it (decision 11); until then every sign is marked provisional.

### 5.4 Streets, bridges and water

- Road areas are merged first, so any junction shape works. Pavement is what is left between road and buildings; lanes under 4 m have a drain edge and no pavement.
- Trams run on mapped track with 1,435 mm gauge [S] and a new full-length model; the present one is 5.33 m long [M].
- Flyovers follow mapped levels, 5.5 m clearance, piers moved off crossing roads. You can walk above and below.
- The Hooghly is one moving-water mesh with tide levels, mud line and 12-16 hand-made ghats. Without a swimming system, falling in returns the player to the nearest bank.
- Ponds, canals and eastern fish lakes come from the 5,613 mapped water areas [M].

### 5.5 Trees, traffic, people

- Trees stand where the canopy data shows them: banyan, peepal, neem, rain tree, krishnachura, radhachura, debdaru, coconut and banana, plus peepal saplings in walls and water hyacinth.
- Traffic uses our own lane graph, on the left. Buses, trams, yellow saloon taxis, autos, e-rickshaws, cycle vans and lorries, all unbranded. Density follows road class, hour and district.
- People follow pavements and lanes, with daily rhythms: school, office, market, prayer times without mockery, evening adda. Only people near the player are full characters.
- Default light is winter haze, since the examination is on 2 February. Monsoon is the second full look.

### 5.6 Interiors

Present Nabapara interiors stay. Open shops within 60 m have real shallow interiors. Walk-in generated interiors start with 300-500 near stations, markets and Gates. Other doors stay closed; a bell may be answered.

### 5.7 Landmarks

First ten: Howrah Bridge, Victoria Memorial, Shaheed Minar, the old red secretariat (renamed), Howrah station, Vidyasagar Setu, Prinsep Ghat, New Market, Dakshineswar (outside only), trams.
Second group: the domed post office (renamed), court building (renamed), cathedral, book street, wholesale bazaar, Tallah tank, lake park, idol-makers' quarter, Nakhoda mosque (outside only), Vivekananda Setu.
Recent designs are **replaced by originals**: New Town gate ring, tallest tower, both stadiums, science centre, theme park, modern temple and planetarium.
Bridges should look right even at 2 m. Carved marble and statues will be weak under 10 m without scans [E].

## 6. The Gate towers

### 6.1 What they are, and how that fits canon

Canon says a Gate is a rift ranked F to S, registered and cordoned by the invented National Gate Authority (NGA). Its look is ordinary city fabric that repeats, floats and shears. No physical tower existed in canon, so this is an addition for the owner to confirm:

> **A containment tower is what the NGA builds around a Gate.** The rift pulls the street upward: brick, slab, pipe, stair, a shop shutter, repeating at wrong angles. Two unequal concrete half-shells stand either side of it like a splint on a broken bone, held by riveted steel collars. Between them runs an open slit where the rift can be seen. The dungeon is entered at the foot.

Player words: **"Gate tower"** or "containment tower". Never "the Tower", which is the virtual examination. Nothing about it is a temple, castle or glowing portal.

This matches the look of the "splint" kit in `Tools/Art/blender/kit_gatetower*.py`. **Those files are not in git yet** [M today: untracked, and in no commit], so they must be committed before the next disk wipe. **Missing from the kit:** the pulled-up city fabric inside the slit, which carries the canon idea. Add 6-8 pieces: brick wall strip, slab with balcony, stair flight, pipe run, shutter, window bay, blank sign and tram pole.

### 6.2 Reading a tower at a glance

**The kit's layout script is the authority for size.** F, D and B are read from `kit_gatetower_layout.py`; E and C are new layouts to write to the same rules in Stage 5.

| Rank | Total height | Sides, base upward | Base width | 4 m lifts | Crown rings | Fenced plot | Street cordon |
|---|---:|---|---:|---:|---:|---|---:|
| F (kit) | 36 m | 8 | 9.7 m | 6 | 1 | 40 x 44 m | 30 m |
| E (to write) | about 56 m [E] | 12, 8 | 14.9 m | 11 | 2 | 48 x 56 m | 40 m |
| D (kit) | 93 m | 16, 12, 8 | 20.1 m | 18 | 3 | 56 x 72 m | 60 m |
| C (to write) | about 133 m [E] | 24, 16, 8 | 30.4 m | 28 | 4 | 72 x 80 m | 80 m |
| B (kit) | 179 m | 24, 16, 12, 8 | 30.4 m | 39 | 5 | 80 x 84 m | 110 m |

- "Street cordon" is the distance from the fence. Fences follow the kit's own yard. Taller towers on smaller plots than the first draft, so they fit a dense city better.
- The kit's collars do **not** count the rank (F has 3 levels, D 8, B 11). **The rank signal is a new piece: a crown of 1 to 5 thick rings on the headframe.** Ring height grows with rank: 1, 1.5, 2.5, 3.5 and 5 m, which is about 4 picture lines at 160, 240, 400, 560 and 800 m [C, at 67% internal 1080p and a 90° view]. A letter board and a tone pattern repeat it, so colour is never needed.
- **Contained:** thin, slow teal light in the slit, warm crew windows, red obstacle lamps. **Sealed:** black lacquered plates, pinned lift wheels, chains, no teal, almost silent. **Alert:** public-device tone, then spoken instruction, then barriers and staff.
- Teal and violet are used nowhere else in the city.

### 6.3 Fourteen provisional sites

**No position is final until the importer passes it.** Test: no hospital, school, place of worship, grave, active military site or other protected place within **half the plot diagonal + cordon + 50 m**. That is 118 m for F, 133 for E, 162 for D, 188 for C and 222 for B. The test runs again on the final plot outline. A site that fails is moved, and **dropped if no plot is found nearby**.

I ran this test today with map queries around all 14 points. "Nearest" is the distance to the edge of the nearest protected place found [M]. OpenStreetMap misses many small temples, mosques and schools, so a pass is not proof. E and N are metres from the projection centre [C].

| # | Stable ID | Name | Lat, lon | E, N | Rank, state | Why here | Needs / nearest |
|--:|---|---|---|---|---|---|---|
| 1 | `gate.kolkata.canal_works` (exists) | Cordoned Canal Works | 22.6082, 88.3692 | -82, 5892 | F contained | Canal edge of Nabapara; the first tower seen | 118 / 486 hospital |
| 2 | `gate.kolkata.river_warehouse` (exists) | River Warehouse Gate | 22.5912, 88.3532 | -1728, 4009 | D contained, **realm anchor** | Mapped industrial strip near the river, north of the big bridge. Crowded: 132 mapped buildings inside the test circle | 162 / 308 worship |
| 3 | `gate.kolkata.dockyard` (exists) | Old Dockyard Gate | 22.5183, 88.3077 | -6407, -4064 | B **sealed** | Invented dead basin on industrial land about 2 km south of the mapped docks; dark shape on the south-west skyline | 222 / none in 600 |
| 4 | `gate.kolkata.maidan` | Maidan Gate | 22.5565, 88.3480 | -2262, 166 | C contained | Open grass, visible across the centre. **Army-owned land: decision 4** | 188 / 341 monument, 347 fort boundary |
| 5 | `gate.kolkata.goods_shed` | Goods Shed Gate | 22.5690, 88.3740 | 411, 1550 | E contained | Rail sidings; commuters pass it daily | 133 / 299 church |
| 6 | `gate.kolkata.tram_depot` | Old Tram Yard Gate | 22.5994, 88.3805 | 1080, 4917 | F contained | Invented yard on mapped industrial land, 1.6 km from Nabapara | 118 / 497 hospital |
| 7 | `gate.kolkata.cold_store` | Cold Store Gate | 22.5833, 88.3508 | -1974, 3134 | F contained | Market lanes; loads now go round it by handcart | 118 / 402 worship |
| 8 | `gate.kolkata.bypass_edge` | Bypass Gate | 22.5444, 88.4023 | 3322, -1174 | E contained | Open fields beside the eastern flyover ramps, seen by all bypass traffic | 133 / 502 science museum |
| 9 | `gate.kolkata.wetland_edge` | Wetland Gate | 22.5450, 88.4300 | 6170, -1107 | F contained | Reflected in fish lakes. The point is on water; it must move onto an **existing** embankment | 118 / none in 600 |
| 10 | `gate.kolkata.newtown_junction` | New Town Gate | 22.5786, 88.4718 | 10469, 2614 | D contained | Replaces the real gate ring with our own structure | 162 / 202 palliative care unit |
| 11 | `gate.kolkata.unfinished_block` | Unfinished Block Gate | 22.6125, 88.4637 | 9636, 6368 | E contained | Mapped construction land; empty frames stand around it | 133 / 368 park museum |
| 12 | `gate.kolkata.pond_edge` | Pond Para Gate | 22.4870, 88.3760 | 617, -7531 | F contained | Southern colony lanes; daily life at its closest. 102 buildings in the circle, so the plot must be found or the site dropped | 118 / 448 hospital |
| 13 | `gate.kolkata.foundry` | Foundry Gate | 22.5231, 88.3190 | -5245, -3533 | E contained | South-west works belt, mapped industrial land | 133 / 451 college |
| 14 | `gate.kolkata.howrah_yard` | Howrah Yard Gate | 22.5896, 88.3335 | -3754, 3832 | E contained | Edge of the mapped Howrah rail yard; gives the west bank its own Gate | 133 / 568 college |

Result: 5 F, 5 E, 2 D, 1 C, 1 B. Sites 2, 3, 6, 7, 8, 13 and 14 moved after the reviews; site 11 moved slightly.

- **Site 1** lies about 80 m south of the Nabapara parcel drawn in section 8, so the final parcel is stretched to the canal or the Gate gets its own small patch.
- **Sites 8 and 9** are in or near the East Kolkata Wetlands, an internationally protected area [S: https://en.wikipedia.org/wiki/East_Kolkata_Wetlands]. The free map data returned no boundary for it, so the real outline must be found before the plots are drawn. In the story the NGA works there under strict, visible limits: no new filling, no new causeway. If that cannot be shown well, the site is dropped.
- **Site 3:** the map does not name who runs this industrial land. The importer must also show it is outside any port estate.

**Rejected after checking:** the real dock coordinate (houses and temples), the first river point (temple and public ferry), the first Howrah point (housing, no rail), the science centre grounds, the real Belgachia tram depot, the workshop tram depot (cemetery), Garden Reach (power station and dock), Behala, Salt Lake offices, and the roofless arts hall (a real protected monument).

### 6.4 How each tower changes the city around it

- **Streets:** the site overlay removes the fenced plot, closes or narrows roads inside the cordon, and reroutes the lane graph, buses and people. Site 7 leaves only a handcart lane; site 5 runs trains past at walking speed; site 2 always keeps a public path to the ghats and the riverside railway open.
- **Places at every site:** guard post, public counter, rank board, muster point, decontamination tent, crew entrance, ambulance bay. From D upward: stay-cable anchors, power yard and a viewing gallery.
- **Daily life:** shift changes at 06:00, 14:00 and 22:00; tea stalls and tiffin carts for crews; permit queues; children told to go round; drills; faded "to let" boards nearby, because property values follow Gate risk; quieter birdsong close in.
- **Views:** towers are always loaded in a far version. From Nabapara, site 1 rises over the roofs. From the big bridge, 2, 4 and in clear air 3 should be visible [E; check in Stage 2].
- **Dignity:** no Gate, fight or damage at places of worship, graves, hospitals, schools or active military sites. The Maidan is allowed only if the owner makes it a named exception (decision 4).

### 6.5 Entry order

1. **Stages 1-2:** outside only, for everyone.
2. **Stage 6, first entry: Canal Works (F).** **Only after the awakening at 18, which gives everybody the licence (owner, 2027-01-01); before it there is work in the yard outside** (`MONEY_AND_ESSENCE.md` sections 4 and 6). A supervised NGA visit: public hall, collar walk, viewing gallery, then one short, stable chamber made of Nabapara's own lane pulled upward. No fight. Refusing costs nothing.
3. **Next:** Old Tram Yard (F), then Wetland (F), supervised.
4. **With the grade letter for it:** E and D. River Warehouse opens to the Deep Realm when the realm streamer (M1-28) exists.
5. **Not enterable:** C until canon defines it; B is sealed.

Real dungeon play still needs creature canon, a content rating and an injury system. None exists, and this plan does not invent them. Decision 10 asks whether to start that design now, so that a **Stage 8, first playable dungeon**, can follow.

### 6.6 Data rules

- The three registered records (sites 1-3) keep their IDs, ranks and state. The **validator allows one realm anchor per city**, so all new sites have `realmAnchor: false`.
- Position, sides, lifts, collars and plot go in a new separate file, `Data/Content/city_site/`, keyed by Gate ID. Optional fields only; required ones would break many test fixtures.
- Adding Gate records does not register them in saves. `RegisterContentGates` changes the world hash and stays a separate, tested migration.
- **`gate.kolkata_canal_ward9` must never be added to city data.** Listing it can make existing saves invalid. It stays invisible until its onset on 28 January 2043, then shows as barriers and rough scaffolding on the canal road, with no tower.

## 7. The in-game map

- Drawn from the same tiles as the streets, so it cannot disagree with them: city, district and street zoom, north up or turning with the player.
- Shows position, home, school, transport, water, parks, places visited, and Gate towers by letter and shape. Names come from the allow-list, in English and Bengali where the source has both.
- Existing minimap and full-map widgets are kept; the lane-only map source is replaced.
- **Travel scenes** from stops: bus, tram, metro, ferry, auto. Each shows its time and fare first and charges once.
- Credit in the map corner: "© OpenStreetMap contributors". The full licence sentence is on the credits page (section 9). Nabapara is marked as fictional there.

## 8. Nabapara, school, saves and IDs

- **Place:** an invented parcel of about 350 x 300 m at 22.6103, 88.3700, beside the Chitpur canal lock. The lock, canal, tram track to the canal crossing, rail line and river are all mapped there today [M]. A mapped industrial plot covers much of it, but **78 buildings lie within 170 m [M]**, so the final polygon must avoid homes. The large works farther north may be defence land and are left out.
- **Orientation works after the compass fix:** Main Road's open end (Y = 14,000) then faces south, about 190 m from the canal crossing and its tram road [E]. That is the natural way out into the city.
- **Unchanged:** lane, home, children's home, school, shops, interiors, NPC routes and local coordinates. IDs containing "north" or "south" also stay, even where the corrected compass disagrees.
- **Still to build inside the parcel:** Canal Works, NGA Ward Annex, clinic, old market, Banyan Maidan, riverside works, primary school, bigger bus stand.
- **District IDs:** keep all 13 (`nabapara`, `north_core`, `riverfront`, `market_belt`, `apartment_belt`, `rail_yard`, and from commit `ca567d1`: `port`, `campus`, `civic`, `industrial`, `suburb`, `park`, `canal_side`). They become areas with polygons; the archetype means building style. Add `district.kolkata.howrah_bank`.
- **Old prototype:** the invented 2 x 1.5 km `KolkataPlan` and its streamer are retired. Its worker-thread idea, connectivity test and Main Road opening are reused. The district generator remains for other cities.
- **Saves:** add `zone.city.kolkata` with position and map revision. Existing `zone.street.nabapara_lane` saves load exactly as now. If a map update puts a saved position inside something, use the nearest public street. Phase 6 owns save schema 15; this work must not claim it.
- **Fictional institutions:** river Gate academy and research unit near site 2; university in the north on an invented campus; second school in the apartment belt; the examination hall needs a name and site.

## 9. Licences, credits, and what is kept where

| Item | Rule |
|---|---|
| Map pack (real geography only) | Derived from OpenStreetMap, so **published free under ODbL** in its own folder and release file with licence and attribution |
| Nabapara, Gate sites, landmarks, code, story, art | Never written into the pack. Separate overlay files, joined at bake or run time, so our reading is that ODbL does not reach them. Not legal advice |
| Google, Meta, ESA, Copernicus | Credit page with each required notice |
| Photos | CC BY-SA photos: **look only**, never cropped into textures or used for scans. Textures come from CC0, the owner's photos or our own work. Each entry logged in `ART_PROVENANCE.md` |

**Credits page text:**
- "Map data © OpenStreetMap contributors, available under the Open Database License", with links to openstreetmap.org/copyright and opendatacommons.org/licenses/odbl, and a link to our published map pack.
- "Contains modified data: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved", plus the licence's no-liability sentence, copied word for word when the page is built.
- Google Open Buildings, Meta/WRI canopy height and ESA WorldCover, each CC BY 4.0, marked as modified.

**Legal check before any commercial release:** 3D models of recent buildings in India, ODbL limits, India's 2021 geospatial rules, trademark search.

| In git (public) | Release files (public) | Rebuilt, never in git |
|---|---|---|
| Geo and kit scripts, `sources.json`, hashes, licences, building-ID lock, a 1 km² test tile set, city rules, Gate site data, tests | **Required:** the compiled map pack; the clipped and name-stripped OSM extract; the gap-filling outlines; the per-building height table. Each pinned by hash with its licence. **Required:** finished tile bakes, uploaded batch by batch in parts below 2 GB | Source downloads, FBX, textures, cooked game |
| | **Private storage:** the owner's original photos and textures made from them | |

**After a disk wipe:** restore the tools, fetch the map pack and finished bakes, rebuild the kits, bake only what is missing. Every bake writes a temporary file, checks it, renames it and logs the hash of its inputs, so a power-off costs minutes. The pack must also rebuild from the four released input files alone, without the original downloads. Stage 2 tests both once for real.

Tile bakes contain only plain city built from open data. They never contain the owner's photos or engine source assets. Uploads happen only with the owner's yes (decision 1).

## 10. Stages

"Agent" is model working time, "machine" is unattended time. All [E]; usage limits and power-offs stretch the calendar. This computer started 204 times between 28 October and 29 December [M], so **every long test is cut into parts of 10 minutes or less, with a log that resumes after a restart**. Every stage runs core tests, a packaged build and the existing street and school scenarios, and records only what really ran. File names marked + are new. Unreal builds never overlap with a bake.

**Order: 0, 1, 2a, 3, 2b, 2c, 4, 5, 6, 7.** The showcase area (3) comes before the whole plain city, so the owner sees and judges final quality early.

### Stage 0. Fix the compass, then measure
A synthetic 3 x 3 km city, no map download: 144 render tiles at the instance budget, at least 60 real kit meshes, **40 cars and 50 people as stand-ins, a far ring to 6 km with all 14 towers, and 868 far blocks**. Packaged **Test** build. Each run repeated 3 times: walk, drive at 20 m/s, rooftop view, 40 teleports, soak as three 10-minute parts. Compare normal instances, the async-physics switch and FastGeo. Measure each graphics effect, then **all walking effects together**. Second packaged build for planar reflection.

| Must pass, with the full walking effect set on | Limit |
|---|---|
| GPU 95th percentile, walking | 14 ms or less |
| Game thread 95th percentile, driving | 11 ms or less |
| Worst frame while driving | 33 ms or less |
| Publishing in one frame | 2 ms or less |
| Video memory / RAM | 6.5 GB / 8 GB or less |
| Missing collision in 10,000 traces | 0 |
| Kill the bake and restart | 5 of 5 clean |
| Light leak: a closed test room beside a sunlit 2.5 m lane | room brightness under 2% of the lane at noon; lane neither black nor filled |
| Detail change-over at 384 and 640 m | no hole, double wall or flicker in a recorded pass |
| Bake time | measured with fronts; average 3 s a mesh or less, so the whole city stays under 24 hours |
| Compass | North-up map, sun and left-hand traffic agree in tests and one picture |

- **Files:** `CityFrame.*`+, `CityTile.*`+ (core); `PerfectWorldCityStream.*`+, `PerfectWorldCityRenderer.*`+, `PerfectWorldCityCollision.*`+; editor-only `PerfectWorldCityBake`+ (no editor module exists today, so one is added); `PerfectWorldSky.*`; `NeighbourhoodPlan.cpp` traffic sides.
- **Time:** agent 16-22 h, machine 12-18 h.

### Stage 1. Walk out of Nabapara into real Kolkata (first thing to see)
Four 512 m tiles around the canal mouth, plus river and skyline shapes: real streets, plain buildings at real outlines, canal, tram road, one ghat, and the **Canal Works tower** assembled outside.

- **Done when:** the owner walks from the home door along Main Road, over the canal and to the river without loading; sees the tower from the lane; no fall-through in an automatic walk of every street in the four tiles; the tiles match the source map and are not mirrored; old saves open in the same place; frame limits hold; packaged build sent.
- **Before it starts:** decisions 1-5; all 14 sites re-tested by the importer; the answers written in `GAME_PLAN.md` §10.
- **Files:** `Tools/Geo/`+, `KolkataGeo/`+ (licence and test tiles), `CityPack.*`+, Nabapara perimeter and road-end files, `Data/Content/city_site/`+, gatetower fabric and crown pieces, `GAME_PLAN.md` §10, `ROADMAP.md`. **Time:** agent 16-22 h, machine 5-8 h.

### Stage 2. The whole real city, plain but walkable
Three public steps: **2a** river core, about 50 km²; **2b** the four urban areas, about 423 km²; **2c** all 854 km². Plain buildings with drawn windows, all roads, bridges, water and trees; the map; travel scenes; saving anywhere; simple versions of all towers and the five largest landmarks.

- **Checked offline, for every tile, in the C++ core:** every public street belongs to one connected network or is on an explained exception list; every walkable surface has collision under it; no road runs through a building; no blocked name; every spawn point is safe. Walking every tile in the game would take 24-340 real hours [C], so it is not asked for.
- **Checked in the packaged game, resumable tile by tile:** 600 teleports spread over all areas (about 2.5 h), 60 drives of 3 minutes (3 h), 40 long journeys, 40 save-and-reload tests, no fall-through, soak growth under 200 MB. The height check in section 4.2 passes.
- **Restore test:** one full restore from release files, and one pack rebuild from the released inputs.
- **Size [C]:** 13,420 ground meshes + 13,420 fronts + 868 far blocks = 27,708 meshes, fewer where tiles are empty. At 1-5 s each that is 8-38 hours; Stage 0 must show 24 or less. Disk 3-8 GB [E], so several release parts.
- **Files:** geo pipeline, stream, bake, `CityMap.*`+, map widgets, `CityTravel.*`+, save zone binding.
- **Time:** agent 26-36 h (2a 10-14, 2b 10-14, 2c 6-8), machine 22-48 h including one restore. **Each later wipe costs about 5-10 machine hours more.**

### Stage 3. One place that looks real
400 x 400 m next to Nabapara at final quality: facade rules, wires, signs, stains, stalls, trees, traffic, people, and all fourteen graphics effects. Kit work in Blender can start beside Stage 1, since it owns only `Tools/Art/`.

- **Done when:** the owner says yes to 20 screenshots and a walk, in day, night and rain; the owner circles repeats in those 20 pictures and none are next door to each other; budgets hold with all effects; walls at any angle show no stretched texture; a Bengali reader has passed the word list of about 250 words. **Without a reader the stage can still finish, but every sign stays marked provisional and is not shown in public material.**
- **If not:** fix this place before spreading it.
- **Files:** `FacadeGrammar.*`+, `SignNames.*`+, facade, northfacade, street, transit and riverside kits, `pw_materials.py`. **Time:** agent 25-35 h, machine 6-10 h.

### Stage 4. Spread the detail over the city
River core, urban areas, then the rest. Eleven building types, era map, full trees, trams, left-hand traffic, crowds, open shops.

- **Done when:** no plain front lies within 250 m of the player anywhere inside the urban areas; the repeat meter passes on every tile; each city district has an approved picture set; 50 random places meet the frame budget.
- **Files:** facade and street rules, `CityTraffic.*`+, `CityCrowd.*`+, kits, era map. **Time:** agent 30-45 h, machine 15-30 h.

### Stage 5. Landmarks and life around the towers
Twenty landmarks, every finished tower site with cordon and daily life, the new E and C tower layouts, ghats, the examination hall and other fictional institutions.

- **Done when:** each landmark is within 2% of its dimensions **where the survey has a sourced figure**, and otherwise passes a side-by-side picture review marked "proportions estimated"; each Gate site passes the protected-place test on its final outline; in a blind review of 20 fixed pictures at the distances in section 6.2, at least 18 ranks are read correctly without colour; detours never disconnect a street.
- **Files:** bridge, landmark and gatetower kits, `city_site` data, site rules. **Time:** agent 28-39 h, machine 5-8 h.

### Stage 6. First door into a Gate
The supervised Canal Works visit for adults with a card (section 6.5) and the first 300-500 generated interiors.

- **Done when:** the visit can be accepted, refused or left at any time without penalty; it saves and reloads at every step; it is available only by the permitted route; all generated rooms are reachable in tests.
- **Files:** `GateVisit.*`+, `InteriorLayout.*`+, shop and hall kits. **Time:** agent 15-22 h, machine 3-5 h.

### Stage 7. Finish
Monsoon, dawn, dusk and night over the whole city; sound by district; performance; credits; cultural and legal review.

- **Done when:** twelve logged 10-minute automatic tours, 2 hours in total, have no crash, hole or frame over 50 ms caused by streaming; credits and map data offer are complete; reviewers' required changes are done.
- **Time:** agent 12-18 h, machine 8-12 h.

**Total: about 170-240 agent hours and 75-140 machine hours [E].** The showcase area is reached after about 65-95 agent hours, and the whole plain city after about 85-115, showcase included.

## 11. Main risks

| Risk | Response |
|---|---|
| Hitches when tiles appear | Measured first; small streamed levels as fallback |
| City correct but looks generic | Stage 3 is a stop-or-go gate; clutter and proportions before more types |
| Heights wrong, false skyline | Height check with a pass limit, list of tall buildings, hand-corrected landmarks |
| Real names leak into a public repository | Strip before anything is saved, plus an automatic blocked-name test |
| Disk wipe or power-off | Section 9; small resumable steps |
| 22 GB RAM | About 50 tiles per bake process; never bake during a C++ build |
| Light boxes do not look right | Stage 0 compares four mesh sizes; the fallback is ambient light from simpler sources, not a smaller map |
| Dense tiles break the instance cap | Density check before budgets are fixed; rear and flank pieces go first |
| Map data misses a temple or school near a Gate | Test on the final outline, then a person who knows the city looks at every plot |
| Gate tower kit is not in git | Commit it before anything else |
| 5.9 build not yet proven | Stage 0 does not start until the upgrade build passes |

## 12. Decisions for the owner

**Answered 2026-12-29:** 1 yes, all files; 2 yes; 3 yes, and playable dungeons are designed now (answers the first half of 10); 4 yes, on the Maidan. 5 is taken as recommended until the owner says otherwise. The rest are open.

Each has a recommendation. Stage 0 can start without any of them.

| # | Question | Recommendation | Needed by |
|--:|---|---|---|
| 1 | May we download the map data in appendix A (about 3 GB, or about 16 GB if heights cannot be read in parts), and upload the finished map files to the GitHub releases page? | **Yes** | Stage 1 |
| 2 | May the processed map of real streets and buildings be free for anyone to use, with an OpenStreetMap credit in the game? The licence requires it | **Yes.** Story, code, art, Nabapara and Gates stay outside | Stage 1 |
| 3 | Is a Gate tower an NGA "splint" around the rift, at up to 14 sites, from 36 m (F) to 179 m (B), with B the highest rank? | **Yes** | Stage 1 |
| 4 | The Maidan is public open grass, but the army owns it. May our C tower stand there? | **Yes, as one named exception**: a public park, no soldiers, no fighting, nothing shown of the fort. If you prefer caution, we move C to an invented plot and lose the best skyline spot | Stage 1 |
| 5 | Is Nabapara beside the Chitpur canal in the north? | **Yes** | Stage 1 |
| 6 | Real names for places and old monuments, invented names for institutions and businesses, original designs in place of recent buildings, and places of worship shown outside only? | **Yes to all four** | Stage 2 |
| 7 | One real second is one game minute, so a 1 km walk costs about 12 game hours. Slow the clock outdoors? | **Yes: one game minute per 10 real seconds while walking freely outdoors**, so 1 km costs about 70 minutes. Travel scenes cover the rest. Until answered, no change | Stage 2 |
| 8 | Is Howrah part of this map, with its own character? | **Yes**, as its own district, not a backdrop | Stage 2b |
| 9 | "Bigger than any other game" cannot be done honestly. Accept "larger than any city map we know of in a walkable open-world game", said only once all 854 km² are open? | **Yes** | Stage 2c |
| 10 | This plan ends with one guided visit inside a tower. Start designing real dungeons now: what lives inside, age rating, injury rules? And may the 16-year-old go in? | **Start the design on paper now, build it as Stage 8.** ~~At 16, only invited, supervised visits to F towers~~ **Answered 2027-01-01: nobody goes in before the awakening; from then on everybody has the licence** | Design now; Stage 6 |
| 11 | Who can read Bengali signs for us: about 250 words, an hour or two? | **You or someone you know** | Stage 3 |
| 12 | The whole city looks plain first and one area looks finished first. Is that order right? | **Yes** | Stage 2a |
| 13 | Can you take photos in Kolkata, and may we use a private store for the originals? | **Items 3, 2 and 12 first** (section 13); a private repository you create | Stage 3 |
| 14 | If the mirror effect (planar reflection) slows every frame, may we use Lumen reflections instead? | **Yes** | after Stage 0 |

Later, not now: name and place of the examination hall (Stage 5); a Bengali cultural reviewer for the whole city, including the wetland and river sites (before release).

## 13. Pictures needed

Landmarks, bridges, stations, trams, temples and skyline are **not needed**: free reference is good enough. What is missing is ordinary walls and streets.

**How:** normal phone lens, no zoom, no filter, original files. Cloudy light or open shade. Hold the phone square to the wall or straight above the ground. Put an A4 sheet in one frame for scale. No faces, number plates, brand names, house numbers, posters or religious images. Stay in public places or ask permission. **Do not photograph bridges, metro, stations, port, police or army sites.** Only photos you took yourself, or have written permission to use.

If only three can be done: **3, 2 and 12**.

| # | Subject | What | Count |
|--:|---|---|--:|
| 1 | Old plaster walls | 2 m patches from 2 m away: sound ochre, faded pink or blue, flaking to brick, black damp at the foot | 12 |
| 2 | Green louvred shutters | Closed, half open, close-up of slats and hinge; one tall door | 8 |
| 3 | Whole old lane house | Straight on from across the lane, overlapping by half; ledge, balcony bracket, cornice | 24 (2 houses) |
| 4 | 1970s-1990s flats | Whole front from 10-15 m; one flat's window, sunshade, grille and stains | 16 (2 buildings) |
| 5 | Window grilles | Six patterns square on; one collapsible gate open and shut | 8 |
| 6 | Lane surface and drain | Straight down: cement, broken tar, brick on edge, drain slab, plain covers | 20 |
| 7 | Footpath and painted kerb | Paving from above; kerb from the side, worn and new | 8 |
| 8 | Wires, poles, meter boxes | Whole pole from 8 m against pale sky, pole top, wall of meters, cables from below | 10 |
| 9 | Red cement floor and stair | From above, dry; black border; stair side; one mosaic floor | 8 |
| 10 | Rooftop | Parapet, tank stand, stair room, surface, view over roofs without people | 12 |
| 11 | Shop front | Roller and plank shutters closed, tea stall counter, tarpaulin joints, no names | 10 |
| 12 | One lane walk | 60-90 s slow 4K video in an empty early morning, then stills every half step along one wall | 1 video, 60 stills |

**No photo possible? Paste these into an image generator** whose terms allow commercial use, at 2048 px or larger, and tell us the tool and date. Generated pictures look plausible but are not accurate.

1. **Plaster.** `Seamless tileable texture, orthographic front view of an old lime plaster wall in Kolkata, faded ochre distemper, hairline cracks, small patches flaked away to thin red-orange brick, soft vertical rain stains, slight green-black damp, perfectly flat even diffuse light, no shadows, no perspective, no objects, no text, uniform detail to all edges, covers 2 metres by 2 metres, photorealistic albedo map, 4K` (Repeat with "faded pink", "pale blue", and "black monsoon damp rising from the bottom".)
2. **Shutter.** `Orthographic reference sheet of an old Bengal louvred timber window, bottle green peeling paint, two leaves each with an upper and a lower panel of horizontal movable slats, central control rod, iron hinges and hook, shown closed, half open and fully open side by side, front view only, neutral grey background, even studio light, no text, no people, photorealistic`
3. **Lane house.** `Orthographic architectural elevation, photorealistic, of an ordinary three-storey terraced house in an old north Kolkata lane, about 7 metres wide and 11 metres high, lime plaster in faded yellow, green louvred shutters, raised cement sitting ledge beside the door, narrow cast-iron balcony on brackets at first floor, simple cornice, small peepal sapling in a crack, rainwater pipe, even overcast light, no perspective, no shadows, no people, no signs, no text, plain background`
4. **Flats.** `Orthographic front elevation, photorealistic, four-storey walk-up apartment block, India, 1980s, painted cement plaster in pale cream with dark rain streaks, projecting concrete sunshades, box window grilles, small balconies with washing lines, outside drain pipes, black water tanks on the roof, ground floor with closed roller shutters, overcast flat light, no people, no text, no logos`
5. **Grilles.** `Reference sheet of eight different Indian mild-steel window grille patterns from the 1950s to 1980s, each a 1.2 metre square panel, geometric and floral bar designs, flat black silhouette on pure white, exact front view, even spacing, no text` (Clean black on white can become opacity masks directly.)
6. **Lane surface.** `Seamless tileable top-down texture of a worn cement lane in an old Indian city, patched concrete, fine cracks, damp dark joints, a little grit, no leaves, no litter, no markings, flat diffuse light, no shadows, 2 metres by 2 metres, photorealistic albedo, 4K` (Repeat with "herringbone brick on edge" and "broken tar over old brick".)
7. **Footpath.** `Seamless tileable top-down texture of an Indian city footpath, interlocking grey and dull red concrete pavers, uneven joints with dirt, some chipped, flat diffuse light, no shadows, no objects, 2 metres by 2 metres, photorealistic albedo, 4K` and `Horizontal strip texture, front view of a concrete street kerb painted in alternating blue and white blocks, scuffed and dusty, tileable left to right, flat light, no text`
8. **Wires.** `Reference sheet, photorealistic, Indian street electricity pole in concrete, front, side and top detail views, bundles of black cables, ceramic insulators, small grey junction boxes, coiled spare cable, plain light grey background, even light, no signs, no text, no logos`
9. **Floor.** `Seamless tileable top-down texture of an old polished red oxide cement floor from a Bengal house, deep brick red, subtle trowel marks, fine crazing, worn paler path, flat diffuse light, no reflections, no shadows, 2 metres by 2 metres, photorealistic albedo, 4K` (Repeat with "grey terrazzo with black and white marble chips".)
10. **Roof.** `Reference sheet, photorealistic, flat roof of an old Kolkata house, waist-high plastered parapet with moss, black plastic water tank on brick piers, small stair room with tin door, clothes line, cracked lime terracing, four views on neutral background, overcast light, no people, no text`
11. **Shop front.** `Orthographic front view, photorealistic, row of three small closed shops in an Indian lane, one rusty grey roller shutter, one blue wooden plank shutter, one tea stall with clay cups on a cement counter and a tarpaulin on bamboo poles, blank painted signboards with no writing, flat overcast light, no people, no logos`
12. **Lane.** `Five consistent views of the same narrow old Kolkata lane, about 3 metres wide, early winter morning haze, two and three storey plaster houses in ochre, pink and blue, green louvred shutters, open side drain, overhead cables, bicycle against a wall, no people, no vehicles, no readable text, eye-level, photorealistic concept reference` (Mood reference only. It cannot replace a real scan.)

## Appendix A. Downloads

Nothing has been downloaded. Sizes are from the servers today [M].

| File | From | Bytes | Licence |
|---|---|---:|---|
| `eastern-zone-260101.osm.pbf` (use `270101` if it is served when work starts) | `https://download.geofabrik.de/asia/india/` | 239,375,590 | ODbL 1.0 |
| `3a03_buildings.csv.gz` | `https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_6_gzip_no_header/` | 683,327,763 | CC BY 4.0 or ODbL |
| `39f9_buildings.csv.gz` | same folder | 1,083,248,243 | CC BY 4.0 or ODbL |
| 16 height tiles, listed below | `https://storage.googleapis.com/open-buildings-temporal-data/v1/geotiffs/` | 12,845,439,596 | CC BY 4.0 or ODbL |
| `1231333212.tif`, `1231333213.tif`, `1231333230.tif`, `1231333231.tif` | `https://dataforgood-fb-data.s3.amazonaws.com/forests/v2/global/dinov3_global_chm_v2_ml3/chm/` | 145,135,973; 233,528,913; 228,876,900; 229,338,606 | CC BY 4.0 |
| `ESA_WorldCover_10m_2021_v200_N21E087_Map.tif` | `https://esa-worldcover.s3.amazonaws.com/v200/2021/map/` | 81,771,213 | CC BY 4.0 |
| `Copernicus_DSM_COG_10_N22_00_E088_00_DEM.tif` | `https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N22_00_E088_00_DEM/` | 50,532,585 | Copernicus, free with notice |

**Total 15,820,575,382 bytes, about 15.8 GB.** Without the height tiles, 2.98 GB.

Height tiles, folder `3a024_2023_06_30/`: `tile_2HLVGgE588Q`, `tile_7DDFHXvWOd8`, `tile_Rzy3kb7_Y2U`, `tile_TBtjaPTq9tw`, `tile_gVzuclRtHww`, `tile_m0a5ekVvF5M`, `tile_pmtDoAzrQo8`, `tile_qO3pu8BiVlU`, `tile_rtE3KMmlIuo`, `tile_sHh_doD-bTo`, `tile_tuazah8QWXA`, `tile_y4LzTxnuGGc`. Folder `39f8c_2023_06_30/`: `tile_5AFcBTYQkOQ`, `tile_AWd_TK7xrzI`, `tile_P5ZVx2IESiU`, `tile_yQh4ZZb6AMo`. All end in `.tif`.

Also needed: Python packages from PyPI (osmium, shapely, pyproj, rasterio, numpy, scipy, mapbox-earcut, zstandard), open-source licences, sizes not measured, versions to be pinned. CC0 sky pictures for Stage 3 will be listed by file and size before they are fetched.

## Appendix B. What the reviews changed

Two reviews, 29 problems, some raised twice. I checked them against the engine source, the kit script, the servers or the map where that was possible. **Accepted: 28. Rejected in part: 1.**

| Problem | Result |
|---|---|
| 256 m building meshes and Lumen; 64 m fallback not budgeted | Confirmed in engine source. Lighting split from drawing (5.1); numeric leak and bake limits (Stage 0) |
| Tests that cannot run on this host | Confirmed: 204 starts [M]. Offline checks, teleport samples, 10-minute parts |
| Maidan on army land | Confirmed: the listed owner is the Ministry of Defence. The mapped fort boundary is 347 m away [M]. Decision 4 |
| Dockyard point among houses and temples | Moved 2.2 km and re-tested |
| Pinned map file will vanish | Confirmed with server checks. First-of-year file, plus our own released inputs |
| Tower table contradicts the kit (both reviews) | Confirmed. **The kit's sizes win**; rank is now shown by a crown of rings, because collars cannot do it |
| Screening missing and too small (both reviews) | One formula for all sites; all 14 tested; sites can be dropped |
| Sites 2, 6, 8, 13, 14 | Moved and re-tested. Site 7 also moved, to stay clear of the new site 2 |
| Wetland protection | Limits written in; site 8 has the same question, which the review did not raise |
| Fourteen effects had no budget; planar reflection switch; moving load missing | Budget table, two packaged builds, cars, people and skyline restored |
| Plain and detailed layers overlap | One owner per area; fronts are their own mesh |
| Instance budget too low; 26.6 million wrongly marked as measured | Relabelled; density check first; cap provisional |
| Bake backups optional | Required and incremental; a restore is timed and tested |
| Bengali reader and repeat judge unassigned; criteria without limits | Decision 11, owner judges repeats, numeric limits added |
| Invented places written into the ODbL pack | Overlays kept separate |
| No playable dungeon; size claim; plain look not stated clearly | Section 1, decisions 9, 10 and 12; showcase moved earlier |
| Heights capped at 100 m | Confirmed on the source page. Rule added |
| Map credit too short | Full text in section 9 |
| **Rejected in part:** "the gate tower kit is committed (b837937)" | Not so in this project folder: the files are untracked, and that commit does not contain them [M]. The rest of that point was right and is fixed |

**Still unproven:** anything in Unreal, real frame times, bake seconds, light boxes, height accuracy in Kolkata, reading height files in parts, and the state of small temples and schools missing from the map.

## Appendix C. First three work orders

Do these in order. None starts until the Unreal 5.9 upgrade build passes. Before WO-1, commit the untracked kit scripts, including `kit_gatetower*.py`.

**WO-1. Compass and city frame.** No downloads. About 3-4 agent hours [E].
- **Owns:** `Source/PerfectWorldCore/Public/CityFrame.h`+, `Private/CityFrame.cpp`+, `Private/NeighbourhoodPlan.cpp` (vehicle sides, stop lines, bus-stop links only), `Source/PerfectWorld/Private/PerfectWorldSky.h` and `.cpp` (sun direction only), `Tests/CityFrameTests.cpp`+, `Tests/NeighbourhoodPlanTests.cpp`, `Tests/NeighbourhoodTrafficTests.cpp`.
- **Done when:** latitude and longitude convert to game position and back within 1 cm across the whole rectangle, checked against stored reference points; a known north-east point lands at +X and -Y; a car going east keeps to the north side; the noon sun in Kolkata's winter stands in the south; no saved coordinate or ID changes; all core tests pass; one north-up picture shows map, sun and traffic agreeing.

**WO-2. Speed-test city.** No downloads. The rest of Stage 0, about 13-18 agent hours [E], best split into three parts: tile data and streamer; bake and lighting test; effects and packaged runs.
- **Owns:** `CityTile.*`+ (core) with `Tests/CityTileTests.cpp`+; `PerfectWorldCityStream.*`+, `PerfectWorldCityRenderer.*`+, `PerfectWorldCityCollision.*`+; editor module `Source/PerfectWorldCityBake/`+ with its entry in the project file; `Scripts/city/`+ for runs and logs.
- **Done when:** every row of the Stage 0 table has a measured number from a packaged Test build with 3 repeats; the four mesh sizes and light boxes are compared in pictures; planar reflection is measured in two builds; a killed bake resumes 5 of 5 times; results are in `Docs/STATUS.md`, including any failure; budgets in section 5.2 are corrected.

**WO-3. Real map pipeline, first four tiles.** Needs decisions 1, 2 and 5. May run beside WO-2, since it touches no Unreal file. About 6-9 agent hours [E].
- **Owns:** `Tools/Geo/`+ (steps, `sources.json`, pinned requirements, tests), `KolkataGeo/`+ (`LICENSE`, `ATTRIBUTION`, test tiles, building-ID lock), `CityPack.*`+ (core reader) with `Tests/CityPackTests.cpp`+, `Data/Content/city_site/`+ (separate Gate positions).
- **Done when:** the fetch resumes after being killed and checks every hash; four 512 m tiles at the canal mouth are packed and match a top-down picture of the source, not mirrored; the blocked-name test finds nothing; streets are connected; all 14 Gate sites are re-tested and reported as pass, move or drop; the density and height checks are reported; the same input gives identical bytes twice; the whole pack rebuilds from the four released inputs alone.
