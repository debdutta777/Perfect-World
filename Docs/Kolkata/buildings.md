# Kolkata city: buildings, streets and street furniture

Survey 2026-12-29. Nothing in the project was edited. Labels: **[M]** measured here today, **[S]** sourced (link), **[src]** read in project or engine source, **[E]** my estimate.
Throwaway proof files: `D:\PWWork\results\kolkata\proto\` (`facade_grammar.py`, `measure.py`, `render_proto.py`, `look_reveal_0.png`, `look_reveal_0.18.png`, `blender_bengali.png`). They are evidence, not product code. **Nothing here was run in Unreal.**

## 0. Decisions this report supports

1. **Generate, do not model.** One rule engine in the portable core turns (footprint, building type, seed) into a list of pieces. It costs 0.17 ms a building in plain Python [M], so all 457,851 mapped buildings take about 80 s of layout [M rate, scaled].
2. **Store footprints and seeds, not placed pieces.** The whole city at 58 pieces a building [M] is 26.6 million instances before wall panels. Unreal's hard limit is 16,777,216 [src: `SceneDefinitions.h:16`, `NaniteDefinitions.h:87`]. Expand pieces only near the player.
3. **No unique mesh per building.** Walls are instanced panels with real recessed openings. Only roof outlines and blind party walls are unique, merged into one shell mesh per 128 m tile.
4. **The existing kits are good close up and too few.** Close-up detail is not the bottleneck; the number of window, balcony and ground-floor *families*, proportions, and street clutter is.
5. **Heights are nearly absent from OpenStreetMap:** 1,572 of 457,851 buildings carry storeys and 167 carry a height [M]. 453,365 are only `building=yes` [M]. Type and height must be inferred.
6. **Do not make Bengali signs in Blender.** Blender 5.3 draws broken conjuncts [M, `blender_bengali.png`]. Shape text with Unreal's Slate, which ships HarfBuzz [src], or another HarfBuzz tool.

## 1. What the map gives (count queries only, no geometry downloaded) [M]

Box 22.42-22.68 N, 88.24-88.48 E, about 28.9 x 24.7 km = 714 km2, including Howrah and Salt Lake. Source: OpenStreetMap, ODbL, through the Overpass count endpoint, data time 2026-12-29.

| Item | Count | Meaning for us |
|---|---|---|
| Building ways / building relations | 457,851 / 987 | relations are mostly courtyard outlines: the reader must support holes |
| with `building:levels` / `height` | 1,572 / 167 | 0.34 % / 0.04 % |
| `building=yes` / `apartments` / `house` | 453,365 / 1,129 / 500 | no usable type |
| Road ways, main classes | 78,371 | residential 57,301, service 11,413, tertiary 2,060, primary 1,527, secondary 1,364, footway 1,082, trunk 270, motorway 82 |
| roads with `width` / `lanes` | 270 / 1,340 | width must be inferred |
| tram ways / bridge ways / signals | 170 / 1,225 / 63 | trams and flyovers usable; signals must be generated |
| shops | 774 | shops must be generated |
| `man_made=ghat` nodes | 0 | ghats must be authored or found by another tag |

Four 1.14 km2 samples (0.01 degree squares) hold 1,219, 1,561, 966 and 1,027 buildings, or about 850-1,360 per km2 [M]. That is thin for dense north Kolkata: some outlines probably cover several houses or are missing [E]. **Rule: split any street outline wider than 14 m, unless its type is large, into plots 4.5-9 m wide.** The data survey should compare OSM with other open footprints.

## 2. What the existing kits give

Built here in Blender 5.3 from `origin/snapshot/w-real-limit`, copied to scratch. All four modules exited 0 with no `PROBLEM` line [M].

| Kit | Pieces | Build time | Triangles each | State |
|---|---|---|---|---|
| openings | 9 | 60 s | 1.7k-13.9k | on the project branch |
| facade (2 files) | 27 | 41 s | 96-24.2k | snapshot only |
| street (4 files) | 31 | 75 s | 0.3k-77k | snapshot only |
| vehicle (6 files) | 16 | 382 s | 0.9k-220k | snapshot only |
| shop, home, school, hall, tower | about 57, 31+, 41, 23, 17 registrations by text search | not built | - | snapshot only |

The snapshot also has 119 base surface rows on 50 texture sets, 92 scanned-prop rows and 149 scanned pieces recorded in its commit [src]. **All built meshes and textures were wiped** (`D:\PWWork\artlab` is gone), so my renders use flat colours.

Key sizes, cm [M]:

- Windows: 120 x 135 opening, 160-187 wide overall. Barred ground window 124 x 123. Far window 120 x 135 at 344 triangles. Far strip 160 x 120 at 96.
- Balcony 176 x 100, rail 100. Balcony door 114 x 223. House doors 124 x 251-256.
- Shutters 260 and 220 wide x 235. Awnings 222, 262, 302. Signs 300 x 45, 144 x 41, blade 67 x 47.
- Cornice, floor band, coping and plinth: 200 lengths. Pipe and conduit: 300 lengths.
- Roof: tank 133 x 130 x 155, stair room 280 x 260 x 247, aerial 260.
- Street: kerb, drain, compound wall 200 lengths; tram, power and transformer poles 900 high; lamp 600; wire bundle 300.

Quality is high at 1-3 m: real joinery, hinges, padlocks, lath dents. Limits that matter for a city:

1. **One window design.** The five upper-floor "windows" are one opening with shutters open, absent or closed, lit or not. One balcony, one cornice, one tank.
2. **No reveals and no walls.** Openings sit on the wall plane. `look_reveal_0.png` (as built) against `look_reveal_0.18.png` (18 cm recess) shows the difference. The recess helps, but recessing the current pieces buries their sills, frames and fanlights: they need a proper recessed variant.
3. **No corners.** Mouldings are straight 200 cm lengths: no mitres, ends or curves.
4. **Fixed lengths against real edges.** A 7.3 m front is not a multiple of 2 m. Stretching a moulding up to about 12 % is invisible [E]; beyond that a stop or joint piece is needed.
5. **The wall material assumes axis-aligned boxes** [src: `pw_materials.py`, `PROJECT` and `TO_WORLD`]. It projects along world X or Y. On a street at 45 degrees texture stretches 1.41 times, and curved walls jump where the axis flips. **Blocks real footprints.** Fix: `t = normalize(cross(up, N)); UV = (dot(P,t), -P.z)`, with the same frame for the normal.
6. **Ground dirt uses one global `GroundZ`** [src]. A real city needs base height per instance or tile.
7. **The tram is 5.33 m long** [M]. It is a toy-length stand-in; a Kolkata articulated tram is roughly 17 m [E, check a drawing]. New model needed.
8. Awning, tin canopy and shutters are 12-24k triangles. Fine as Nanite, expensive in any non-Nanite fallback.
9. No arcade, rowak (street ledge), open drain, parapet types, collapsible gate, bamboo scaffold, roof shed, split AC, dish aerial, wall poster or flyover parts.

**First action: move the snapshot kits onto the working branch.** They exist only on snapshot refs.

## 3. Pipeline

```
offline  open footprints + roads + height source -> clean -> type, storeys, seed -> CityPack (binary, per 128 m tile)
core     CityPack record -> facade grammar -> pieces, sign ids, doors, shop fronts     (C++20, deterministic, tested)
Unreal   worker thread expands tiles near the player -> instanced Nanite pieces + baked tile shell + simple collision
         farther tiles -> tile proxy whose shader reads the same bays, storeys and colours
```

- **Record size.** About 80-120 bytes a building [E], so 35-55 MB raw for the whole box. Check the compressed size before deciding git or rebuild. **An ODbL-derived footprint file in a public repository must be published under ODbL with attribution.** The game itself is most likely a "produced work" needing attribution ([OSMF licence FAQ](https://osmfoundation.org/wiki/Licence_and_Legal_FAQ)); take legal advice before release.
- **Drop every `name`, `operator` and `brand` tag at import**, except geography and approved landmarks.
- **Stable IDs.** `bldg.kolkata.<tile>.<hash of cleaned centroid>` frozen in a lock file. A map refresh must not renumber buildings, or saves break.
- **Rules in the core.** Doors, plots, shops and interiors affect play, so C++20 owns them. Epic's PCG plugin has grammar nodes [src: `PCG/Public/Elements/Grammar`] but would put layout in Unreal assets. Use it only for dressing, if at all.

### Memory check
- 250 m around the player is 0.196 km2: 170-270 buildings at measured density. At about 140 instances each (58 pieces plus panels) that is 24-38k instances [E].
- 1 km radius fully expanded: about 4,300 buildings, 0.6 million instances. An instance is 48 bytes of compressed transform [src: `InstanceUniformShaderParameters.h:75`] plus extras, say 100 bytes: 60 MB [E]. Possible but unnecessary; use 250-350 m of full detail.
- Epic documents the [16 million streamed-in instance cap](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine) [S].
- 50 texture sets x 3 maps at 2K BC7 with mips: about 0.8 GB if all resident [E]. Fits 8 GB if props stay at 1K.
- Why no mesh per building: 457,851 unique Nanite meshes at even 0.2 s each is 25 hours of import after every wipe [E].

## 4. Facade grammar

### 4.1 Any footprint
1. Clean: remove self-crossings, merge points under 0.35 m deviation (in the prototype), keep holes.
2. Class each edge. **Party**: another building within 0.6 m and parallel: blind wall. **Street**: first hit within 12 m is a road or lane. **Flank**: a gap 0.6-3 m wide: few small windows, pipes, AC. **Rear**: washing, pipes, service balconies. **Court**: edge of a hole: verandah on every floor.
3. Split a street edge into whole bays: `n = round((L - 2 x pier) / target)`. Spare length goes into piers. **Openings are never stretched.** Edges under 1.2 m stay blank.
4. Storeys use five panel heights: 2.6, 3.0, 3.3, 3.6, 4.2 m.
5. Panel = one opening type at one storey height with a 15-25 cm reveal and dark inner box. Plain pier strips between panels stretch in width only.
6. Edges turning more than 25 degrees get a corner post; under 25 degrees the mouldings overlap. Curved fronts become 1.2-1.8 m facets with narrow windows.
7. Balcony width follows bay width. My render shows 176 cm balconies overlapping when bays fall under 1.9 m [M]. Two neighbours merge into one long balcony; one alone needs a 2.1 m bay.
8. A projection is cut back if it reaches another building, a wire corridor or a tram envelope. Kolkata's 2009 rules limit cornices and weather shades over required open space to 0.6 m ([rules, copy](https://www.myhmc.in/wp-content/uploads/2020/02/Building_-Rules2009.pdf), seen only as a search extract).

### 4.2 Building types (dimensions are design targets [E]; correct them from owner photos)

| Type | Where | Storeys x height | Bay | Ground floor | Upper floors | Roof |
|---|---|---|---|---|---|---|
| Old north row house | lanes of the north | 2-4 x 3.6 | 1.9 | rowak, double door, barred window, tiny shop | tall louvred doors to a thin iron balcony, coloured fanlight | balustrade or pierced parapet |
| Courtyard mansion | north | 2-3 x 4.3 | 2.4 | gate passage, columns, let-out shops | full-height louvres, columned verandah, stucco | urn posts, broken cornice |
| Colonial commercial block | centre | 3-5 x 4.2 | 2.8 | pavement arcade, shops, mezzanine | arched or pedimented windows, long balcony | heavy cornice, corner turret |
| Deco house | south, corners | 2-4 x 3.3 | 2.6 | garage, grille gate | curved balcony, stair strip window, porthole, sunrise grille | stepped parapet |
| Plain walk-up | everywhere | 3-4 x 3.0 | 2.7 | shutters and stair gate | small balcony, box grille, chajja | tanks, one-room addition |
| Developer flats | infill | 4-8 x 3.0 | 3.0 | stilt parking, shops | wide balconies, half enclosed, sliding aluminium | lift room, tanks |
| Tower estate | east edge, bypass | 12-30 x 3.0 | 3.2 | podium, gate, guard room | repeating stacks of balconies | plant, crown |
| Low settlement house | canal and rail edges | 1-2 x 2.6 | 2.4 | door, small window, tap | tin or brick room | tile or tin with weights |
| Warehouse or works | river, docks | 1-2 x 5.0 | 4.0 | big sliding doors, loading step | high vents, iron ties | sheet or north-light roof |
| Institution | scattered | 2-4 x 3.8 | 3.2 | porch, verandah | regular shutters | flag post, invented name panel |
| Market hall | markets | 1-2 x 4.5 | 3.0 | open stalls | clerestory | lantern roof |

Deco features (semicircular balconies, vertical stair glazing, portholes, sunrise grilles, 1930s-60s) are supported by [Art Deco in Kolkata](https://en.wikipedia.org/wiki/Art_Deco_in_Kolkata) [S]; the rowak by [this article](https://homegrown.co.in/homegrown-voices/kolkatas-disappearing-rowaks-once-shaped-a-culture-of-conversation) [S].

**Choosing the type.** A hand-painted district mask of eras, then footprint size, road class, distance to rail, canal or river, and gaps to neighbours. Storeys come from measured height where an open source gives it, else the type's range. 55 % of plots in a run share the street's main type, so streets feel built in one period.

### 4.3 Rules for the parts
- **Corner:** the longer or more important road gets the main door; the corner bay gets a cut or curve (30 %), a shop open on both sides (40 %) or a balcony wrap.
- **Courtyard:** use holes in the data. Otherwise an old-type plot deeper than 16 m gets a light court. Visible from roofs, open gates and enterable houses.
- **Roof:** parapet 0.9-1.1 m, stair room against a party wall, tank on or beside it, 0-3 clutter groups (clothes line, pots, broken furniture, aerial, solar panel, tin shed, bamboo frame). Fall-guard collision follows the parapet.
- **Tanks:** 1 per 2-4 households: 60 % black plastic, 25 % concrete, 15 % steel [E]. Three shapes, colour per instance, a pipe always leads down.
- **Shutters:** open by hour and trade from the core's opening data. Closed / half / open share: about 85/5/10 at 06:00, 15/10/75 at 18:00 [E].
- **Balcony:** each may be enclosed later (grille 25 %, glass 10 %, boarded 3 %). Contents from the household seed: clothes, plants, bucket, chair, AC.
- **Wires:** pole to pole along the street, pole to a bracket at 4-6 m on each building, bundles along the facade. Sagging splines, one mesh a tile. A bundle never crosses a window.
- **Signs:** one per shop bay, clipped to the bay. Blade signs only at 2.4 m or higher.
- **Weathering:** each building has age, last-painted year and maintenance. Causes, not noise: dark run-off under chajjas, sills and pipe joints; algae on north faces and parapet tops; damp to 0.8 m; repaired patches; a differently painted shop floor; exposed brick only at broken edges. Lighter care for all classes of home: no grime filter on the poor, as `KIT_RULES.md` demands.

## 5. Streets, tram, flyovers, bridges, ghats

1. **Width.** Starting table [E]: motorway or trunk 7.0 per lane-pair side plus median, primary 14, secondary 11, tertiary 8, residential 5, lane 2.5-3. Then measure the free gap between footprints each 5 m and take the smaller. If a road hits a building, narrow the road; never cut the building.
2. **Carriageway.** Buffer all centrelines, union, then round inner corners 3-9 m by road class. The union makes every junction, star or skew crossing correct without junction pieces.
3. **Pavement** = union grown by pavement width, minus carriageway, minus buildings. Under 0.8 m it becomes a drain edge. Lanes under 4 m have none: walls meet the road through a drain strip.
4. **Kerb.** Sweep along the carriageway boundary, height 0.15-0.20, dropped at gates and crossings. The 200 cm kerb covers straights; make a swept mesh per tile for curves.
5. **Surface.** Crown 2 %, patches, manholes, broken edges, puddles at low points, markings only on tertiary roads and above, worn by traffic lines.
6. **Tram.** Two rails, 1,435 mm gauge, 550 V overhead, pole collector ([Trams in Kolkata](https://en.wikipedia.org/wiki/Trams_in_Kolkata)) [S]. Rails flush in concrete or stone setts, 0.6 m beyond each rail, groove modelled, contact wire 5.5-6 m, span wires to poles or building hooks. Curves use the real centreline smoothed to 15 m radius or more. Points at joins.
7. **Flyovers.** 1,225 bridge ways: order by `layer`, clearance 5.5 m, ramps at 5-6 % with smooth starts, piers each 25-30 m moved off crossing roads, box deck, crash barrier, expansion joints, drain pipes. Life underneath: parking, stalls, murals without real slogans.
8. **Ghats.** Author 12-16 by hand on the river line: steps 0.15 x 0.35 m to below low water, side walls, columned pavilion, iron ring, bamboo jetty, silt line. Generic plots of 5-20 steps elsewhere.
9. **Furniture.** By rule per road class: lamp 25-30 m, pole 30-35 m, bus stop from data or 350 m, hand pump, letter box without markings, stall clusters at junctions, trees with broken pavement, waste point, barricades. Keep a 0.9 m walking path free, except where a gap is forced deliberately.

## 6. Variation actually achieved [M]

20,000 synthetic buildings, 10 types, streets of similar era. Two piece libraries: what exists now, and the proposed one (12 window, 9 balcony, 8 cornice, 14 ground, 12 sign, 24 wall colour, 8 joinery colour options).

| | Kit today | Planned kit |
|---|---|---|
| Layout time per building | 0.18 ms | 0.17 ms |
| Pieces per building, mean / median / 95 % | 59 / 50 / 122 | 58 / 50 / 120 |
| Different front layouts, colours ignored | 87.6 % | 99.5 % |
| Different "at a glance" (type, storeys, window family, colour, rhythm, bays) | 43.0 % | 88.0 % |
| A look-alike within the next 30 plots, at a glance | 0.57 % | 0.06 % |
| Same next door, at a glance | 0.03 % | 0.01 % |

**Do not trust these figures alone.** They count combinations. People notice repeated *parts*. The model counts today's shutter positions as three window families, though they share one frame, one sill and one hood: nearly every upper window on a street is the same design, and the render shows it at once. With 12 families, about 480 windows visible along 150 m still means 40 copies of each. So:

- choose from what neighbours did not use: no shared window family *and* colour within 4 plots, no shared balcony within 2;
- each family needs 3 damage or age meshes, plus per-instance leaf position, glass tilt, curtain and light;
- 5-8 % of plots are oddities: half-demolished, under scaffold, empty with trees, over-decorated, one new tower between old houses;
- **test:** a repeat meter in CTest over the real tiles, and a person who sees 20 screenshots and circles repeats.

## 7. Entering buildings

| Class | Share | Content |
|---|---|---|
| Authored | all present Nabapara interiors, school, quest and Gate places | existing layouts, unchanged |
| Shallow shops | every open shop bay within 60 m | real 2-3 m deep geometry from the shop kit, keeper, goods; bought from at the counter |
| Walk-in generated | 2-3 % of buildings: shop halls, clinics, cafes, libraries, stair halls, friends' homes | laid out on demand |
| Shell | the rest | closed door; bell or knock may answer; windows show shader rooms |

Even 2 % is about 9,000 enterable buildings [scaled from M]. Make 300-500 around stations, markets and quest areas first; the rule can cover the rest later.

**On demand.** At 25 m the core lays out the ground floor and the next floor from building ID and type: stair against a party wall, rooms on the bay grid so windows agree with outside, corridor, wet rooms by the pipe, then furniture from the existing room templates. Unreal spawns it behind the closed door. Drop it beyond 40 m. Save only changes, keyed by building ID. A CTest walks thousands of layouts and checks that every room is reachable, stairs have 2.0 m headroom and doors do not collide. An enterable door must *look* enterable: light, open leaf, mat or shop sign.

## 8. Names and lettering

- **Generator:** owner or auspicious first word + trade noun + optional suffix, with matched Bengali and English pairs. 120 x 60 x 4 patterns = 28,800 names. Examples to clear: Nabin Bastralay (cloth), Matrismriti Sweets, Day & Night Medicines, Durgapada Lock & Key.
- **Filters:** reject a name matching any `name` in the local OSM extract, a list of known brands, or a real institution. Generic family names may still equal some small shop; no filter is proof. Never copy a real sign from a photo.
- **No unique sign textures.** 50,000 signs at 1024 x 128 cost about 9 GB [E]. Use a **word atlas**: about 250 words in 4 styles fits one 4096 map [E]. The sign material places Bengali word, English word, number and border using instance data. Distance-field edges keep letters sharp at 1 m.
- **Fonts.** Hind Siliguri is in the project under OFL 1.1 with its licence [src: `ART_PROVENANCE.md`]. Add three or four OFL Bengali display faces after checking each licence file. Styles: brush-painted board, cut letters, printed vinyl, lightbox, LED line, tin plate.
- **Bengali check.** A Bengali reader must proof all 250 words and conjuncts.
- Posters, bus destinations and number plates are invented too. No real party symbols or slogans.

## 9. Distance

| Range | What is drawn |
|---|---|
| 0-60 m | all pieces, shop interiors, household clutter, wires |
| 60-300 m | panels, windows, balconies, signs, roof parts; Nanite reduces triangles |
| 300-1,500 m | one proxy mesh per 128 m tile: true outline, height, setbacks and parapet; shader draws windows from the same bay count, colour and seed |
| 1.5 km and beyond | merged roof masses per 512 m, towers, chimneys, cranes, trees, haze |
| always | Howrah Bridge, second bridge, tallest towers, Gate structures |

The near and far versions must share the same record, so colour, storeys and bays do not change at the switch. Cross-fade over 20 m with dither. Test by flying a fixed path and comparing frames across 280-320 m.

## 10. Landmarks by script

Real landmarks are allowed by `GLOBAL_WORLD.md` section 8. Real government, company and university names are not.

| Landmark | Facts | Realistic result without scans |
|---|---|---|
| Howrah Bridge | main span 1,500 ft, anchor arms 325 ft, cantilever arms 468 ft, suspended 564 ft, deck 71 ft plus 15 ft paths, 39 hanger pairs, towers about 280 ft ([summary](https://en.wikipedia.org/wiki/Howrah_Bridge)) [S]; 468 x 2 + 564 = 1,500, consistent | **Very good even at 2 m**: rolled sections, lattice, rivets and gussets are rule-based |
| Second Hooghly bridge | 823 m long [S] | very good: cables, deck, pylons |
| Victoria Memorial | 103 x 69 x 56 m, Makrana marble ([source](https://en.wikipedia.org/wiki/Victoria_Memorial)) [S] | good from 30 m; carving and statues weak below 10 m |
| River temples with stacked curved roofs | needs drawings | good shape from 20 m; terracotta relief needs photos |
| Railway terminus, old market clock tower, column monument, colonial offices, metro entrances | needs photos | good from 15-20 m; invented name panels |

**Limit.** Geometry with straight, turned or repeated parts can pass at 2 m. Sculpture, acanthus leaves, faces and worn relief cannot be made convincingly by script. Place them high, in shade, or behind railings, or use relief from the owner's own photos. A single photo gives colour and proportion, not a clean 3D surface; 60-150 overlapping photos of one object could give a scan.

**Rights.** India's sections 52(1)(s)-(t) cover drawings and photographs of buildings and permanently public sculpture; 2D murals are not covered ([Commons summary](https://commons.wikimedia.org/wiki/Commons:Copyright_rules_by_territory/India)) [S]. It does not settle 3D models in a commercial game. Old landmarks are low risk; recent towers and artworks should be redesigned.

## 11. Cost

All [E]. "Agent" is model working time including renders and fixes; "machine" is unattended. Basis: git shows about 1 MB of kit scripts written in at most 1.6 hours by several parallel agents on 25 December, unfinished; kit builds timed today. A usage limit or power-off can multiply elapsed time.

| Step | Agent h | Machine h |
|---|---|---|
| Recover kits, rebuild textures and meshes, fix wall projection and ground height | 2-3 | 1 |
| CityPack reader, cleaning, plot splitting, edge classes, tests | 3-5 | 0.5 |
| Facade grammar in C++ with tests and repeat meter | 4-6 | 0.5 |
| Recessed panels, corner parts, 12 windows, 9 balconies, 8 cornices, ground floors | 6-9 | 2 |
| Streets, kerbs, junctions, tram, drains | 5-7 | 1 |
| Flyovers, generic bridges, ghats | 3-5 | 1 |
| Streaming expansion, collision, tile shell | 5-8 | 3-6 a full bake |
| Far proxies and shader windows | 3-5 | 2-4 |
| Signs, names, word atlas | 2-3 | 0.5 |
| Shallow shops and 300-500 interiors | 5-8 | 1 |
| Weathering, wires, roof and household clutter | 4-6 | 1 |
| Howrah Bridge / second bridge / Victoria Memorial / 8 lesser landmarks | 2 / 1.5 / 4 / 8 | 2 |
| Look review and performance work in Unreal | 8-12 | 6+ |
| **Total** | **about 65-95** | **about 20-25** |

**Do one proof tile first:** 400 x 400 m near the Chitpur edge that the canon survey ties to Nabapara, with a tram road, one ghat and a view of the bridge. About 15-20 agent hours [E]. Go on only if it looks right and holds the frame-time target on this card.

## 12. Ten things that would make it look fake

| # | Weak point | Fix |
|---|---|---|
| 1 | Flat fronts: windows pasted on the wall (seen in my render) | recessed panels, 15-25 cm reveals, dark rooms, deep shade under chajjas |
| 2 | Same window, balcony and tank everywhere | 12+ families, neighbour exclusion, 3 age variants, repeat meter |
| 3 | Clean empty street: my render looks like a painted Mediterranean row, not Kolkata | wires, signs, stalls, goods, laundry, AC, bikes, posters, trees and people budgeted *before* more building types |
| 4 | Texture stretched or jumping on angled walls | wall-tangent projection |
| 5 | Wrong proportions: guessed storeys and one opening size | storey classes by era, tall 1.1 x 2.4 m old windows, height data, owner photos |
| 6 | Buildings float or cut the ground; clean contact line | snap base to ground, plinth skirts below grade, drains, damp band, dirt decals; my render had a visible gap [M] |
| 7 | Dirt as random noise | cause-based run-off, algae, damp, repairs, paint age |
| 8 | Perfect road ribbons and identical kerbs | union roads, patches, broken edges, varying width, heaved pavement |
| 9 | Broken or font-perfect Bengali, repeated shop names | HarfBuzz shaping, native reader, 6 sign styles, brush variation, name exclusion within 500 m |
| 10 | Far city changes or goes blank; dead windows at night | shared record near and far, dither fade, seeded room light by hour, haze and skyline |

## 13. Photos to ask the owner for

Taken by the owner, on public streets, overcast light, no recognisable faces or number plates, original files, with written permission to use them in the game and the public repository. Private storage is better than git for originals.

1. **Straight-on fronts (about 40):** 8 each of old north house, commercial block, deco house, walk-up, developer flats. Whole front, plus a door or a person-high stick for scale.
2. **Wall textures (30):** 1-2 m patches, square on: fresh paint, old lime wash, damp base, algae, broken plaster over brick, mosaic, red oxide.
3. **Parts (40):** louvred shutter, balcony rail, grille, cornice, tank, meter board, pipe, collapsible gate, rowak, shop shutter.
4. **Street (30):** junction corners, kerb, drain, patches, tram rail in the road, manholes, wire bundles, pole tops.
5. **Shop interiors from the street (15)** and sign *styles* (20), for lettering style only; names will be invented.
6. **Landmarks (20 each):** Howrah Bridge truss joints and deck, Victoria Memorial sides and details, ghat steps and pavilions.

If photos are not possible, a generated texture prompt works for item 2: "square-on seamless photo texture of old lime-washed plaster wall, Kolkata, flat overcast light, faint vertical rain stains, no objects, no text, no shadows, 2 metres wide". Generated *front elevations* are reference only, not textures.

## 14. Blocks and owner questions

1. **Heights and types** are missing from OSM. Needs an open height source from the data survey; otherwise the skyline is invented.
2. **Religious buildings.** `KIT_RULES.md` forbids religious images and objects, but a real Kolkata has temples, mosques and churches on many streets and on the river. Proposed: permit exterior architecture, no deity images, no interiors, no fighting there. The owner must decide.
3. **Government and institutional landmarks:** real building shape with an invented name panel, or a redesigned building? `NAMING.md` and `GLOBAL_WORLD.md` do not settle it.
4. **Public repository and ODbL:** accept publishing the derived footprint file under ODbL, or commit only the scripts.
5. Unreal behaviour is unproven: instance streaming cost, Nanite memory and shell bake time are estimates until the proof tile runs in 5.9.
