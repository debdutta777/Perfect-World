# Kolkata city: what canon and the existing code say

Survey date 2026-12-29. Read from `D:\dev\Perfect World` (branch `upgrade/ue-5.9`, HEAD `80ba29c`) and git ref `ca567d1`. Read only: nothing was built, run or changed.

**Labels.** [src] = read in a file, line given. [measured] = computed from those files. [estimate] and [proposal] = mine. "Absent" = searched for and not found. Paths are under the project folder; `C/` = `Source/PerfectWorldCore/`, `U/` = `Source/PerfectWorld/Private/`.

## 0. Headlines

1. **No physical Gate tower exists in canon.** A Gate is a rift. "Tower" means the national examination, which is virtual. Nothing forbids a physical structure at a Gate, so the owner's "dungeon gate towers" can be added if they get a distinct meaning and name (section 5, C1).
2. **Three Kolkata Gate sites are registered in data:** River Warehouse (D, contained, the realm anchor), Canal Works (F, contained, in Nabapara), Old Dockyard (B, sealed). A fourth, `gate.kolkata_canal_ward9` (E), exists only in code and breaks on the evening of 28 January 2043.
3. **Never add `gate.kolkata_canal_ward9` to the city data.** If content Gates are then registered, saves with no countdown become invalid (section 4.3).
4. **The world's compass is inconsistent and must be fixed before any real map is imported.** The sun treats +Y as north; the map puts -Y at the top. With +X east, only -Y north is unmirrored in Unreal. Read literally, traffic also runs on the right-hand side, while the plan says left (section 3.4).
5. **The clock blocks walking a full-size city.** Free roam is one game minute per real second. A 5 km walk at 1.4 m/s takes about 60 real minutes, which is 60 game hours [estimate from src]. A big city needs travel as declared-cost scenes, or an owner decision.
6. **A save made in the wider city resumes at home.** Only `zone.street.nabapara_lane` has coordinate bindings.
7. **Nabapara is an invented place that must not replace a real locality.** Its canal, riverside works, tram road and old houses fit the Chitpur lock area best: the canal mouth on the Hooghly in north Kolkata (section 2.2).

## 1. Gates, anchors and towers: exact quotes

### 1.1 What a Gate is and how it looks

| Source | Quote |
|---|---|
| `Docs/GAME_PLAN.md:65` | "A rift to a hostile space. Ranked F (least) to S (frontier). Society contains, insures, studies and exploits them" |
| `Docs/GAME_PLAN.md:34` | "the Gates are the setting, not the job." |
| `Docs/INDIA_WORLD_BIBLE.md:174` | "Build recognizable concrete, tile, brick and plaster, steel, pipe, and signage pieces that can rotate, repeat, float, and shear under Akasha distortion. The kit requires gameplay-readable walkable edges and collision variants. Provide neutral, Prithvi, Jala, and Akasha material states; Agni and Vayu are VFX overlays in the slice." |
| `Docs/INDIA_WORLD_BIBLE.md:162` | "The familiar canal route at blue hour after the anomaly. NGA barriers redirect a bus; pump-house work lights reflect on runoff; geometry beyond the cordon repeats at an impossible angle. Civilians react at a safe distance rather than gathering inside danger." |
| `Docs/ASSET_PIPELINE.md:72-73` | `gate_teal` #2FD1C4 "**reserved:** Gates and awakened effects only"; `gate_violet` #8A4FE0 "**reserved:** Gates and Akasha only" |
| `Docs/ASSET_PIPELINE.md:75` | "a teal-violet pixel always means Gate — backed by shape and sound, never colour alone" |
| `Docs/Realism/art_inventory.md:102` | "Shader; never a flat glowing sheet" (a survey proposal, not owner canon) |
| `Docs/INDIA_WORLD_BIBLE.md:144` | Places of worship "are not generic dungeon entrances." |
| `Docs/INDIA_WORLD_BIBLE.md:178` | "Gate rank color is redundant with letter, shape, and sound." |
| `Docs/INDIA_WORLD_BIBLE.md:184` | "The Gate alert has three layers: public-device tone, spoken instruction, and local physical response." |

So the canonical look is **ordinary city fabric going wrong**, not a glowing portal, a castle or a temple.

### 1.2 Who controls Gates, and how normal they are

| Source | Quote |
|---|---|
| `INDIA_WORLD_BIBLE.md:15` | "Gates first appeared eighteen years before the opening." and "By the present, routine low-rank Gates are handled like a hybrid of hazardous-material incident, disaster response, scientific site, and licensed contract work. Alerts are ordinary; casualties are not." |
| `INDIA_WORLD_BIBLE.md:17` | "State and city offices coordinate cordons, evacuation, health response, material handling, and school closures. Private guilds can supply licensed specialists, but police powers and public safety remain governmental." |
| `INDIA_WORLD_BIBLE.md:118` | "The NGA registers incidents, sets response zones, licenses specialists, secures artifacts, and coordinates research." |
| `INDIA_WORLD_BIBLE.md:126` | Vanguard Guild "can contract licensed adult Hunters and equipment, but has no legal authority over civilians." |
| `INDIA_STAGE_ONE.md:21` | "Each city has registered Gate sites ..., each with a rank from F to S. Most are F–D and contained by the National Gate Authority; a few higher-rank sites are sealed zones. Onsets are scheduled world events" |
| `INDIA_STAGE_ONE.md:22` | "Each city's major Gate is an **anchor**: a fixed, surveyed entry point in the realm." |
| `AWAKENED_GRADES.md:56` | "a Gate of rank X is entered by teams led by grade X or higher, with members no more than one grade below. Entering beyond that is legal only in declared emergencies." |
| `CHARACTER_CREATION.md:20` (as it stood then) | "Formal Gate licenses and unrestricted contracts are adult systems. The opening Gate is an accident; later slice access is supervised." The "accident" clause is stale: `AWAKENING_AND_EXAM.md:126` replaced it |
| `ALTERNATE_WORLD.md:89` | "**Property value follows Gate-risk maps.** Districts are rated." |
| `ALTERNATE_WORLD.md:92` | "**Construction code is written around containment**" and "Every building has a muster point." |
| `C/Public/GateSites.h:19-25` | A Gate's onset "cannot be prevented, only scheduled"; "contained -> sealed is one way, and a seal holds against onset" |
| `MASTER_PLAN.md:69-70` | "No open world, procedural city, vehicles..."; real Gate disasters are "**not a second combat campaign.**" (older plan, overtaken in part by later decisions) |

### 1.3 Named Kolkata Gates

| ID | Name | District | Rank | Status | Anchor | Where defined |
|---|---|---|---|---|---|---|
| `gate.kolkata.river_warehouse` | River Warehouse Gate | riverfront | D | contained | **yes** | `Data/Content/city/city.kolkata.json:53`; `realm_region/realm.region.india.json:7` |
| `gate.kolkata.canal_works` | Cordoned Canal Works | nabapara, `loc_canal_works` | F | contained | no | `city.kolkata.json:61` |
| `gate.kolkata.dockyard` | Old Dockyard Gate | riverfront | B | sealed | no | `city.kolkata.json:70` |
| `gate.kolkata_canal_ward9` | "A Gate breaks in the canal ward" | none | E | active from its onset | no | `C/Private/CountdownContent.cpp:119` (code only) |

- The ward 9 Gate closes the canal road and adds 90 minutes to the examination-morning journey unless mitigated (`CountdownContent.cpp:117-119`). It must be **invisible in the city until that date**. "Ward 9" is a municipal-style label, while the bible says Nabapara is not a ward; keep it vague on any map.
- The validator requires **exactly one realm anchor per city** (`C/Private/ContentSchemas.cpp:365-370`), and each Gate's district must belong to its city.
- `gate_site` has no coordinates, footprint, height or structure field (`ContentSchemas.cpp:40-46`).

### 1.4 Towers: what exists

| Kind | Canon | Physical? |
|---|---|---|
| Tower Examination | `GAME_PLAN.md:69`: "a climb of a government-run *virtual* tower. Defeat costs rank, not life." `AWAKENING_AND_EXAM.md:77`: "**Virtual is not a technicality — it is the design solving a real problem.**" | **No.** In the game it is a Slate panel with no space (`Docs/Realism/school_and_dungeon.md:120`) |
| Examination halls | `INDIA_STAGE_ONE.md:24`: "virtual and run centrally from Delhi, with a certified hall in every stage-one city." `nation.india.json` has `certifiedHallPerCity: true` | Yes, a building. **Only Delhi's has a record. Kolkata's is missing: no name, no site** |
| Towers inside the Deep Realm | `WORLD_SCALE.md:55`: "Landmarks and dungeons inside the dungeon (ruins, towers, lairs, settlements of other explorers)" | Yes, but inside the realm |
| Tower at a city Gate | Absent. No use of "gate tower" or "dungeon gate" in Docs, Data or Source | Undecided: new canon |
| School tutorial dungeon | `INDIA_STAGE_ONE.md:23`: a supervised F-rank instance; "It is not part of the Deep Realm." | A sealed hall under the school. **Every senior school has one, so it is not a city Gate and gets no tower** |

`AWAKENING_AND_EXAM.md:111` protects the contrast: "the real world must never be balanced like the tower."

## 2. Where fictional places should sit

### 2.1 Binding rules

- `INDIA_WORLD_BIBLE.md:7`: "Nabapara is a composite neighborhood, not an asserted municipal ward or a map of a real locality."
- `NAMING.md:9`: copy should not "claim that it replaces a real locality, or place a fictional scandal at a real school."
- `NAMING.md:17`: "Use real geography selectively and label fictionalized routes clearly."
- `INDIA_WORLD_BIBLE.md:11`: "Kolkata retains its identity without forcing a one-to-one city replica." `WORLD_SCALE.md:27`: "**Real, but not a replica.**"
- `GLOBAL_WORLD.md:183-192`: cities, regions and landmarks are real. Institutions, companies, schools, media, governments in office and incidents are invented. "A real university, company or government body never appears under its real name."
- `INDIA_WORLD_BIBLE.md:9`: "Do not merge hills, industrial districts and delta environments into one supposedly typical Kolkata street."
- `NAMING.md:30`: treat Howrah "as its own city context; do not reduce it to a Kolkata transit backdrop."

### 2.2 Nabapara

What the site must supply [src: `INDIA_WORLD_BIBLE.md:48-70`]: a canal with a pump and works; a riverside light-industrial yard; an old market; older houses beside flats; a maidan with a banyan; a bus stand; a short walk between them. The built main road also carries a tram line.

**Recommendation [proposal]:** the Chitpur lock and Circular Canal mouth area of north Kolkata (Bagbazar, Chitpur, Cossipore edges). The Circular Canal meets the Hooghly at Chitpur, where a lock and tidal basin were built ([Wikipedia: Chitpur](https://en.wikipedia.org/wiki/Chitpur), seen through a search summary only). It is the one part of the city I know of where canal, river industry, old houses and historic tram routes lie together. The geodata survey must confirm this on the map.

- **Do not paste it over named homes or a real para.** Use a parcel of low-identity land (yard, warehouse or vacant plot), join it by invented connector streets, and show "Nabapara (fictional)" in the map credits.
- **Parcel size:** the built plan spans X -4000..about 17000 and Y -6000..14000 cm, about **210 x 200 m** [measured]. Allow about 350 x 300 m [estimate] so the missing named places also fit.
- **Keep Nabapara's local coordinates unchanged** and place the city around it. Saves, routes, tests and interiors use them.

### 2.3 Named places

| Place | Built today? | Where it should sit |
|---|---|---|
| Nabapara Vidyalaya `loc_nhss` | Yes: site X 5000..12000, Y 4850..11500 (`C/Private/NeighbourhoodPlan.cpp:193`) | Unchanged |
| Home lane, children's home, Shanti Chai, stationery, clubs, two shops | Yes | Unchanged |
| Bus stand `loc_bus_hub` | Two stops only | Expand on the main road |
| Canal Works `loc_canal_works` + F Gate | **No** | Canal edge of Nabapara: the first Gate the player sees |
| NGA Ward Annex, clinic, old market, Banyan Maidan, Sen Riverside Works, Udaan gym, staff quarters, Maitri Lane, Cooperative Housing | Not found as sites in the plan | New authored lots within the 350 x 300 m parcel |
| Chandrabindu Primary | No (data: nabapara) | Same parcel |
| River Warehouse Gate | No | Invented warehouse plot on the east river bank, clearly outside Nabapara |
| Old Dockyard Gate | No (data: riverfront) | Invented disused dock, in the south-western dock area; it can keep its district ID if "riverfront" covers it |
| Astra Research unit, Hooghly Tide Gate Academy | No (riverfront) | Near the River Warehouse Gate |
| Bhagirathi State University | No (north_core) | Invented campus; not on a real university's plot |
| Shalbon Heights School | No (apartment_belt) | Eastern apartment belt |
| Certified examination hall, Kolkata | **No record at all** | New `institution` of kind `examination_hall`; the owner names it. The player must reach it by 06:00-07:00 on 2 February 2043 |
| Vanguard Guild city office | Bible says "small city office"; data has Mumbai only | Optional |

No real clinic, school, place of worship, government seat or company plot may host a Gate or incident.

## 3. What exists today, and what to do with it

### 3.1 Inventory

| Part | What it does | State | Verdict |
|---|---|---|---|
| `C/Public/DistrictGenerator.h` and layouts | Pure function (archetype, seed) to a 64 x 64 grid of 8 m cells, 512 m a side; 12 archetypes; connected streets | Done and tested | **Keep** for other cities and as filler where map data is thin. **Not** the Kolkata street plan |
| `C/Public/CityData.h` | Typed city, district and Gate records | Done | **Extend** (optional georeference, bounds, Gate structure) |
| `C/Public/GateSites.h` | Rank, status, onset, contain, seal | Done, 79,559 checks per `ROADMAP.md`. `RegisterContentGates` has **no caller in the Unreal module** | **Keep**; register only after 4.3 is settled |
| `C/Private/NeighbourhoodPlan.cpp` | Authored Nabapara: lane, cross street, para road (8 m), main road (14 m), school, shops, walk graph, stops | Playable | **Keep** as the hero district |
| `U/PerfectWorldNeighbourhood*` , `Lane*`, `SchoolCampus*` | Presents it, with interiors, traffic and crowd | Playable; mesh swap written, not compiled | **Keep**; open the perimeter |
| `KolkataPlan.*` (`ca567d1`) | 12 generated districts in a fixed 4 x 3 grid, **2,048 x 1,536 m** (3.1 km²), one entrance | Portable tests passed; 17,859 reachable street cells (STATUS, not re-run) | **Replace.** Invented layout, not Kolkata. Its connectivity test is worth reusing |
| `PerfectWorldKolkataStream.*` (`ca567d1`) | 128 m tiles built on worker threads, 5 x 5 loaded, one published per 0.12 s, water fences | **Never compiled**; not on `upgrade/ue-5.9` | **Replace, reuse ideas:** pure-data tile, publish on game thread, keep-alive ring. 256 m of visibility is far too short for a skyline |
| `ca567d1` edits to `Commit`, `NsPerimeter`, `NsRoadEnd` | Bulk instancing and the opening at the Y=14000 end of Main Road | Never compiled | **Port the opening** and its `CityEntrance` test; `Commit` has since been rewritten |
| `ca567d1` city data: port, campus, civic, industrial, suburb, park, canal_side | Seven more district IDs | Only on the snapshot and in the owner's uncommitted C: checkout | **Keep the IDs**, change what they cover. IDs are permanent once merged |

No water, bridge, rail, metro, tram-network or skyline system exists beyond cells, one tram corridor and backdrop strips. `C/Public/LaneMap.h` states that the map covers only the lane, so the **city map is new work**. The minimap and full-map widgets can be reused.

### 3.2 Recommended shape [proposal]

- Real street geometry goes in new portable, derived data ("city tiles"), generated by a script from a public download. The repository keeps the script and a checksum, not the bulk data.
- Real districts keep the 12 stable `district.kolkata.*` IDs as **zones with polygons**. An archetype then means building style, not street layout.
- `kind: generated` requires an archetype and a seed (`ContentSchemas.cpp:333-340`). Add a third kind (for example `mapped`) or keep `generated` and add an optional `source` field. The second changes fewer tests.
- Three detail rings: hero (walkable interiors), street (full exteriors), skyline (cheap).

### 3.3 What depends on the current city

| Item | Dependency |
|---|---|
| Saved player | `zone.street.nabapara_lane` plus centimetre coordinates (`U/PerfectWorldBlockTestGameMode.cpp:165-186`). Limit is +-100,000 km (`WorldSave.h:162`), so size is no problem. **Any other zone sends the player home** |
| Saved Gates | `world.gates` map by ID: rank, status, since, onsets (`WorldSaveReader.cpp:112-142`), also in the world hash. Save schema is 14; Phase 6 has claimed 15 |
| District, Gate and institution IDs | `Data/Content/manifest.json` (regenerate with `pwcontent manifest`), five institution records with districts, `realm.region.india` |
| Tests | `NeighbourhoodPlanTests` (exact rectangles), `NeighbourhoodTrafficTests`, `DistrictGeneratorTests` (all real cities), `GateSitesTests`, `ContentManifestTests`, `Neighbourhood.Streets.*`, all packaged street and school walks |
| Fixtures | Many `Tests/Fixtures/Content/*/city/city.kolkata.json` copies; a new **required** schema field breaks all of them, so make new fields optional |
| Not dependent | `district.kolkata.*` IDs other than Nabapara were not found in Unreal code |

### 3.4 Compass and mirror fault (fix first)

- `U/PerfectWorldSky.h:24`: "north is +Y and east is +X". Plan IDs agree (`main_north_edge` is Y 14000; the school's "south gate" is on its low-Y side).
- `C/Public/LaneMapView.h:44`: north-up heading is **-90**, so -Y is the top of the map and +X is on the right.
- Unreal is left-handed. Seen from above with +X to the right, +Y points **down**. So "+X east, +Y north" is a mirror image. Importing real data that way gives a mirrored Kolkata.
- Traffic: a vehicle going +X uses the +Y side (`NeighbourhoodPlan.cpp:82-86`). In Unreal +Y is the right-hand side of +X, so it **drives on the right**, although the comment says "Indian left-running traffic". The portable test uses the opposite handedness, so it passes. [src and geometry; not observed on screen]

**Resolution:** east = +X, **north = -Y**, true to the map widget. Flip the sun's Y term. Swap the forward and reverse vehicle sides, the stop lines and the bus-stop links. Leave IDs containing "north" or "south" alone. Then Nabapara's Main Road exit at Y=14000 leads **south**, and the school gate faces **north**. The alternative is to rotate Nabapara 180 degrees when placing it, but its internal saves and labels then still disagree with the map.

## 4. Traps for whoever builds this

1. **Time.** `GAME_PLAN.md:196` "One game minute per real second"; `SYSTEMS.md:137` lists travel as a `scene` with a declared cost. Bus, tram, auto, metro and ferry trips must therefore be scenes that charge their cost once. Free walking keeps the roaming rate, so far districts are reached mostly by transport.
2. **Streaming.** `ROADMAP.md:46`: "No World Partition: the project streamer stays." `SYSTEMS_CATALOGUE.md:200` still says each district is a separate small map. The city needs one ruling: extend the project streamer (canon) or lift the ban. The engine survey should decide on evidence.
3. **Ward 9 Gate.** `C/Private/WorldSaveAwakeningRules.cpp:125-127` rejects a world that has no countdown but does have `gate.kolkata_canal_ward9`. If it were listed as a `gate_site`, `RegisterContentGates` would add it to every new life and make such saves invalid. Mark its future place in presentation data only.
4. **Registering Gates changes the world hash.** Do it once, as a deliberate step with migration tests, or let the city read Gate records straight from content until M6.
5. **Budgets** were written for a 6 GB card: 2,500 draws, 4 M triangles, 2.0 GB textures (`ASSET_PIPELINE.md:300-309`). They remain unmeasured, and the triangle line predates Nanite.
6. **Imported names.** Map data carries brands, schools, clinics, parties, offices and places of worship. Use a **positive list** (street, area, water, bridge names) and drop every other name by default.
7. **Religion.** Temples, mosques and churches stay as respectful lived places without Gates; art needs cultural review (`INDIA_WORLD_BIBLE.md:144`, reviewer R8 still unbooked).
8. **Informal settlements:** "never a grime filter" (`ASSET_PIPELINE.md`, §1.7). `canal_side` uses this archetype.

## 5. Conflicts between the request and canon

| # | Request | Canon | Recommended resolution |
|---|---|---|---|
| C1 | "dungeon gate towers integrated in various places" | Gates are rifts; the only tower is virtual | Add a physical **Gate spire**: city fabric (brick, slab, pipe, signs) pulled upward by the rift, sheared and repeating, held inside an NGA containment frame with cordon, public counter and rank board. The dungeon is entered at its foot. Player-facing words: "Gate spire" or "containment tower", never "the Tower", which stays the examination |
| C2 | Towers in "various places" | 3 sites; most F-D; sealed ones rare | Grow to about **8-10** sites [proposal]: keep the 3 and add 5-7 with new IDs, mostly F-E, one C at most, never at real institutions or places of worship. Keep one anchor. Height by rank [proposal]: F 10-15 m, E 20, D 35-45, C 60, B 90-120 (sealed, dark skyline landmark) |
| C3 | Dungeons at the towers | Player is 16, and nobody enters before the awakening at 18, which gives everybody the licence (owner, 2027-01-01); no Gate creatures defined; no injury system; realm streamer (M1-28) not started | **Phase 1:** exteriors, cordon life, alerts and a public gallery. **Phase 2:** first visit at the Canal Works, after the awakening. **Later:** adult entry into the Deep Realm. Entry stays optional |
| C4 | "full kolkata city", real | "forcing a one-to-one city replica" is rejected (bible :11; `WORLD_SCALE.md:27`); no OpenStreetMap yet (:98) | The new request supersedes both for street layout, water, landmarks and skyline. Businesses, institutions, residents and incidents stay invented. Log it in `GAME_PLAN.md` §10 |
| C5 | "bigger than any other game" | The realm is already planned at 5.1 billion km² | Not provable: some published games claim whole planets or very large generated maps. Treat it as "as large as possible": aim for the municipal city, about 206 km² [from memory, verify], built in rings. Make no public "biggest" claim |
| C6 | Size versus time | One real second = one game minute | Travel scenes with declared costs; optional owner ruling on a slower outdoor clock |
| C7 | "rela world photo" | Provenance and licence rules; no brands or identifiable people | Openly licensed or owner-taken photos only, as texture or reference. Blur or remove faces, number plates, signs and logos. Owner photos need a record in `ART_PROVENANCE.md` |
| C8 | Full city "first task" | Roadmap order puts M4/M5 and Phase 6 ahead; the bible opens the wider city "after the first district is proven" | The owner has set the order. Extend M1-30 and M1-31 with lettered rows. Keep Nabapara playable at every step |
| C9 | Real government city | "Governments in office ... invented" | No party flags, state emblem, police or municipal logos. NGA uses its own invented emblem |
| C10 | Howrah across the river | Must be its own context | Skyline and bridges only at first; bridge ends closed with an honest reason |

`MASTER_PLAN.md:69` ("No open world, procedural city, vehicles") and `NAMING.md:52` ("one contained district") need dated superseded notes.

### Suggested new Gate placements [proposal, plots to be chosen on invented lots]

Old north lane house (F) · market-belt cold store (E) · rail-yard goods shed (E) · eastern canal pumping plot (F) · apartment-belt unfinished block (D) · southern suburb pond edge (F) · central arcade basement (C, contained). With the three registered sites that makes ten.

## 6. Owner decisions

Only the owner can settle these. Work can start on the default.

| # | Question | Default until answered |
|---|---|---|
| Q1 | Is a "dungeon gate tower" a real structure standing over each Gate? | Yes: Gate spire inside NGA containment (C1) |
| Q2 | How many, and may there be higher ranks (A or S) in Kolkata? | Ten, none above B |
| Q3 | May the 16-year-old enter one? | **Answered by the owner, 2027-01-01: no.** Nobody enters a Gate or the Tower before the awakening at 18; they may work outside. From the awakening on everybody has the licence, also while still studying (`../MONEY_AND_ESSENCE.md` 4 and 6) |
| Q4 | Where is Nabapara, seen on a real map? | Invented parcel near the Chitpur canal mouth |
| Q5 | OpenStreetMap with on-screen credit and its share-alike terms? | Yes, credited; keep derived map data separate and publishable. Licence survey to confirm |
| Q6 | Size: whole municipal area, or a dense core first? | Core plus Nabapara corridor first, then rings outward |
| Q7 | Does the clock slow down outdoors? | No change; travel scenes |
| Q8 | Name and place of Kolkata's certified examination hall | Working label only, not committed as an ID |
| Q9 | May real landmarks appear by name (bridges, monuments, parks)? | Yes for geography and monuments; buildings used by real institutions appear unnamed |
| Q10 | What comes out of a Gate? Still undefined, along with content rating | **Answered 2027-01-01: energy stones** (`../MONEY_AND_ESSENCE.md` 2). Content rating still open |
| Q11 | Bengali cultural reviewer | Needed before release, not before building |

## 7. Not checked

No build, test or play session was run. Traffic side and mirror are from source and geometry. The Chitpur suggestion rests on general knowledge and one search summary. City area, heights, Gate count and parcel allowance are proposals or estimates. Remote branches were not searched in full.
