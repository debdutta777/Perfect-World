# Realistic art inventory, from the setting

Paths: `Docs/` and `GP/` = `Source/PerfectWorld/Private/` in the owner's checkout; `ART/` = `D:\PWWork\worktrees\w-real\Tools\Art\`; `LAB/` = `D:\PWWork\artlab\`.
Tags: **[C]** canon or measured in code. **[P]** my proposal. Dimensions are cm, W x D x H, unless stated. Colours are sRGB. Triangle counts are LOD0 / Nanite source targets [P].

## 0. What an implementer must know first

1. **Art work has already started; extend it, do not restart it.** Commit `e246111` in the `w-real` worktree has 13 procedural PBR sets (`ART/textures/pw_surfaces.py`), 47 named surfaces (`ART/surfaces.json`), a Blender kit (`ART/blender/kit_openings.py`), and Unreal importers (`ART/unreal/pw_materials.py`, `pw_meshes.py`). Outputs: 13 texture triples in `LAB/tex`, 9 FBX in `LAB/fbx`. The FBX and textures are not in Unreal (the engine is not installed) and I saw only their Blender/contact sheets.
2. **There is no approved concept art.** Both concept images were deleted (`Docs/ART_PROVENANCE.md:3-8`). All 26 files in `Docs/Images` are screenshots of the block build. Written briefs are the art direction: `Docs/INDIA_WORLD_BIBLE.md:154-178`.
3. **Every emitter dimension below is real scale already** and drives collision, seats, routes and tests. New meshes must fit these envelopes. Do not rescale rooms to fit art.
4. **Documents conflict with the decision.** Blocks until M9: `GAME_PLAN.md:94-105`, `ASSET_PIPELINE.md:13,33,77,83`, `AGENTS.md`. Section 7 lists setting conflicts the owner should settle.

## 1. The look

### 1.1 Rules that apply everywhere

- **Tone [C]:** dignity is a pillar: poverty, care, failure and ordinary work are shown with respect and nobody is set dressing (`GAME_PLAN.md:45`). Poorer homes and the children's home get the same light, saturation and care as any home, "never a grime filter" (`ASSET_PIPELINE.md:97`).
- **Feeling [P]:** a warm, humid, lived-in morning that could be anyone's; strangeness is rare and quiet. Wear must read as *use and repair* (patched, repainted, swept), not neglect.
- **Near future [C]:** play opens **Monday 2 June 2042, 07:30** (`GP/PerfectWorldLaneLifeClock.cpp:144`). Gates are 18 years old in the setting (`INDIA_WORLD_BIBLE.md:15`).
- **Near future look [P]:** 80% of the lane predates 2042. Show the rest as small retrofits: a muster-point sign and drill notice, one official Gate-status display, slim LED tubes, a few rooftop solar panels, tidy bundled fibre beside old copper wire, some electric scooters. No holograms, neon or flying vehicles.
- **Muster points [C]:** every building has one (`ALTERNATE_WORLD.md`, section 4, row 4).
- **Colour [C]:** `#2FD1C4` teal and `#8A4FE0` violet belong to Gates and awakened effects only (`ASSET_PIPELINE.md:70-73`). Saturated accents at most 10% of a view. Never use colour as the only signal.
- **Weather [C]:** rain is episodic, "not a permanent gray filter"; wet concrete, drain overflow, laundry and delayed buses carry it (`INDIA_WORLD_BIBLE.md:34`). No season or rain system was found in the module by search. The lab's `MPC_PW_Weather` (Wetness, RainStreaks, GroundZ) is the intended hook.
- **Scale of detail [P]:** first-person eye is 155 cm. Budget detail for 50 cm viewing on anything between 60 and 190 cm high, and for hands-on props.

### 1.2 Place by place [P unless marked]

| Place | Materials and wear | Colour and light | Density |
|---|---|---|---|
| **Nabapara Lane** (road 500 wide, footpaths 150, 3 to 5 storeys at 300, `GP/PerfectWorldLaneBlocks.h:18-33`) | Lime wash over plaster, brushed coats, cracks at window corners, brick showing at a few chips, green algae only below leaks and at plinths, patched asphalt, iron-grille balconies, louvred shutters, black round tanks | Pale ochre, cream, butter, sage, faded pink, teal. One strong colour per building at most. Low warm sun raking one side, cool sky fill on the other; bulbs in stalls still lit at 07:30 | Per 10 m of frontage: 1 trade or door, 2 to 4 hand objects, 1 plant group, 1 vehicle or cart, 6 to 15 overhead wires. Keep the 120 cm walking route clear [C] |
| **Opening home** (1000 x 900, five rooms, ceiling 274 clear) | Distemper walls with a scuffed band at hand height, polished red-oxide floor in living and sleeping rooms, tile in kitchen and washroom, teak and steel furniture, barred windows with thin cotton curtains | Warm window light through bars, 2900 K lamps, 4000 K kitchen and washroom [C]. Clean, orderly, a little crowded | At least one personal object per room [C]: family photograph, school bag, cricket bat, kettle, tumbler |
| **Children's home** (1100 x 900) | Same quality as the family home: fresh paint, swept floor, mended bedding | Same warmth. Each of the five beds is someone's: own bedspread, trunk, object [C] (`GP/PerfectWorldLaneCareInterior.h:220-267`) | Never institutional green gloom, bars-as-prison framing or rows of identical beds |
| **Shanti Chai Corner** (700 x 900) | Terracotta walls, tiled counter, blackened stove platform, steel vessels, clay bhar cups | Steam, warm bulbs, bright door. "No theme-park clutter" [C] (`INDIA_WORLD_BIBLE.md:59`) | Crowded shelf, clear counter |
| **Nabapara Vidyalaya** | Repaired plaster in cream and butter, green oil-paint dado to 100, cement corridors polished by feet, worn hardwood double desks, chalkboard, barred windows | Bright side light from the verandah, tube fill, fans. Shaded corridors, notice boards, wet-floor mats [C] (`:58`) | 20 double desks, posters, books. Neither elite nor neglected [C] (`:89`) |
| **Awakening hall** (28 x 38 x 5.2 m, sealed) | Dark matt composite panels on a 200 grid, rubber pads, cable trays, brushed steel consoles: a government training facility under a school | Even, cool, calm light; warm light only over the teacher's safe area [C split]. Thin teal seams only where the floor is truly a Gate instance | Sparse. Safe, supervised, official; the unease comes from its silence and impossible size |
| **Virtual tower, floor 1a "Sentinel Crosswind Ridge"** [C name] | Basalt narrows, leeward parapet, bridge, stone bollard, shelter with iron shutter | High pale overcast, strong side wind, fine dust. The simulation shows itself as too-regular stone joints and a clean edge where the world stops | Open and legible; one landmark (the shelter) always in view |
| **Virtual tower, floor 1b "Laterite Weir Resonator Causeway"** [C name] | Wet red laterite, sluices, buttresses, spillway steps, timber wedge, iron floodgate | Warm grey storm light on red stone, running water | As above; sound gives the rhythm |
| **Real Gate** (canal works, F rank, contained, `city.kolkata.json` gateSites) | Familiar brick, plaster, pipe and signs that repeat, float and shear | Blue hour, work lights on runoff [C] (`INDIA_WORLD_BIBLE.md:162`) | Civilians stand back; authority barriers. Must feel worse than the tower: the real world is "ordinary-feeling and lethal" [C] (`AWAKENING_AND_EXAM.md:108-111`) |

### 1.3 Light and air targets [P]

| Moment | Sun | Air and grade |
|---|---|---|
| 07:30, first exit | elevation 15 to 25 deg, 4300 to 5000 K, soft-edged | light humid haze; far end of the lane (88 m) loses about 20% contrast |
| After rain | same sun through broken cloud | wetness 0.6 to 0.9, puddles on 5 to 10% of road, drips from chhajjas, brighter sky reflections |
| Noon | hard, 5600 K | shutters closed, awning shade as refuge |
| Evening | 2700 to 3000 K practicals against blue sky | lit windows, tea stall as the anchor |

Current shots are over-bright: indoor bulbs burn large white circles into the walls and the ceiling, and outdoor walls clip (`Docs/Images/home-living-room.png`, `farida-at-counter.png`, `walk-first-person.png`). Realistic albedo will look worse until lamp intensity and exposure are set again.

## 2. Materials

Existing sets tile at 0.25 to 3 m. "Set" names the generator function; **new** means absent today. Normal scale gives relief depth and the size of the main feature. Every set needs BC, N, ORMH, and a tint mask where paint colour varies.

### 2.1 Have a procedural set (`pw_surfaces.py` line)

| Surface | Base colour | Roughness | Normal detail | Tile m | Status and what to fix |
|---|---|---|---|---|---|
| Lime wash, aged (`limewash_aged` :136) | tint from 8 wall colours; undercoat 168,154,134 | 0.80-0.92 | 7 mm; brush 2 mm, cracks 1-3 mm | 3.0 | Good. Loss patches repeat visibly: lower coverage and move big damage to decals |
| Painted plaster (:160) | tint x 0.80-1.0 | 0.69-0.79 | 3 mm trowel | 3.0 | Good for newer blocks and school |
| Interior distemper (:171) | 232,205,160 / 186,206,190 / 240,236,226 | 0.79-0.85 | 1.3 mm stipple | 2.5 | Add hand-height scuff through a height-based material parameter |
| Exposed brick (:181) | 158,78,56 +/- 25% | 0.84-0.92 | 12 mm; brick 25 x 7.7 | 2.0 | Too clean and saturated for all-over use; keep for chips, tank stands, canal works |
| Cement render (:206) | 142,138,130 | 0.85-0.90 | 5 mm | 3.0 | Reduce the algae baked into the tile; it should follow water |
| Mosaic (terrazzo) floor (:220) | ground 206,196,172, five chips | 0.30-0.50 | 1.6 mm, 30 cm joints | 1.2 | Good |
| Red-oxide floor (:242) | 112,36,28 to 152,62,46 | 0.22-0.45 | 1.2 mm | 2.4 | Good; the most important interior surface |
| Asphalt (:256) | 52,51,50, grit 116,111,104 | 0.70-0.90 dry; 0.08-0.25 wet | 9 mm | 3.0 | Break up the dust islands; add patches and puddles as layers |
| Footpath slab (:276) | 150,143,130 and 164,122,100 | 0.80-0.88 | 10 mm, 30 cm slabs | 2.4 | Good |
| Shutter paint on teak (:297) | tint 52,104,76 (also blue, cream) | 0.40-0.85 | 1.6 mm | 1.0 | Good |
| Oiled teak (:311) | 84,50,30 to 150,100,60 | 0.32-0.60 | 0.7 mm | 1.2 | Good; needs grain-aligned UVs |
| Painted steel (:327) | tint; rust 92,46,26 to 146,82,42 | 0.27-0.85 | 0.9 mm orange peel | 1.5 | Almirah, shutters, vehicles |
| Cotton weave (:341) | tint | 0.90 | 0.35 mm, 160 threads | 0.25 | Too coarse close up for skin-near cloth; add fuzz |

Plain or emissive, no texture yet: `glass_window`, `glass_lit`, `lamp_warm`, `lamp_cool`, `brass`, `steel_bare`, `iron_dark`, `rubber`, `plastic_white`, `plastic_black`, `ceramic`, `terracotta`.

### 2.2 New sets required (procedural recipes)

| Surface | Tier | Base colour | Roughness | Normal detail | Tile m | Recipe |
|---|---|---|---|---|---|---|
| Roller shutter slats | 1 | tint 122,136,144 / 72,112,152 / 52,104,76 | 0.35-0.60 | real mesh curve 7.5 pitch, 1 deep; scratch normals | 1.5 | `steel_painted` plus vertical rub streaks, hand grime at 90-120 cm, rust from the bottom edge |
| Rain-stain and algae decals | 1 | 60-110 neutral; algae 74,84,52 | 0.75-0.95 (0.3 wet) | none to 1 mm | decal 40-120 x 100-300 | Streaks by advecting noise downward from a source line; opacity masks; 6 variants |
| Plaster-loss decals | 1 | brick and undercoat | 0.88 | 12 mm with rim | decal 30-150 | Thresholded noise, brick set inside, raised lip; 6 variants |
| Oil-paint dado | 1 | 62,104,84 (school green), 96,130,140 | 0.25-0.40 | 0.8 mm brush | 2.5 | `plaster_interior` relief plus gloss, chipped edges, painted top line |
| Kitchen and wash tile | 1 | 230,222,186 / 150,196,200 | 0.10-0.20, grout 0.85 | 1 mm, 20 cm tile | 1.2 | Grid, per-tile tone and tilt, grout darkening |
| Ribbed or black stone counter | 1 | 38,38,40 with fleck | 0.18-0.35 | 0.3 mm | 1.0 | Cell noise fleck, wipe marks in roughness |
| Curtain, bedsheet, gamcha checks | 1 | stripe and check tints | 0.85-0.95 | 0.35 mm | 0.5 | Weave plus periodic colour bands; original patterns |
| Jute sack, mat and cane | 1 | 199,164,107; dark 140,108,64 | 0.92 | 2 mm, 4 mm yarn | 0.5 | Weave at coarse pitch, broken fibres |
| Awning canvas | 1 | red, blue, green with cream stripe | 0.80 | 0.8 mm | 1.0 | Weave, sun fade along the top, dust in the valance |
| Paper, newsprint, posters | 1 | 226,220,204 | 0.80 | 0.1 mm | fit | Typeset in Hind Siliguri; no generated lettering |
| Blackened stove and vessel metal | 1 | 24-60; steel 176 | 0.25-0.80 | 0.5 mm | 0.5 | Soot by height, circular brushing |
| Clay (bhar, pots) | 1 | 178,98,66 | 0.80-0.90 | 0.8 mm turning rings | 0.3 | Horizontal ridges, damp darkening at the lip |
| Leaf (neem, banyan, money plant, tulsi) | 1 | 46,94,52 to 100,146,64 | 0.40-0.60, two-sided | veins | atlas | Vein-driven leaf generator, 8 shapes, subsurface tint |
| Bark (neem, banyan) | 1 | 94,72,52 to 128,118,102 | 0.90 | 15 mm | 1.0 | Stretched cellular ridges; aerial roots for banyan |
| Packed earth and wet mud | 1 | 152,134,106; wet 84,68,48 | 0.90 / 0.25 | 12 mm | 3.0 | Footprint and tyre dips, grass at edges |
| Chalkboard | 1 | 38,48,44 | 0.75-0.85 | 0.2 mm | 2.0 | Swept chalk arcs in colour and roughness |
| Skin, hair, eye | 1 | section 4 | 0.35-0.55 skin | pore 0.2 mm | body UV | Not procedural here: use the character route chosen in `characters_camera.md` |
| School and shop cloth: twill, denim, saree cotton, knit | 1 | tints | 0.75-0.92 | 0.3-0.6 mm | 0.2 | Variants of the weave function |
| Composite wall panel | 2 | 44,48,54 | 0.55-0.65 | 0.5 mm, 4 mm joints | 2.0 | Fine grain, joint lines, boot scuffs |
| Rubber floor and pad | 2 | 30,32,34 | 0.70 | 1.5 mm studs | 1.0 | Stud grid |
| Basalt | 2 | 62,62,66 | 0.75 (0.2 wet) | 25 mm, 30-60 cm columns | 3.0 | Voronoi columns, chipped edges |
| Laterite | 2 | 142,70,44; pits 88,40,28 | 0.85 (0.25 wet) | 18 mm, 2-4 cm pores | 2.0 | Cellular pores, iron staining, cut blocks 40 x 20 |
| Sentinel ceramic and steel | 2 | 206,202,190 / 88,92,96 | 0.30 / 0.40 | 0.3 mm, machined | 1.0 | Edge wear mask from curvature |
| Gate field and shear edge | 2 | teal and violet, emissive | - | flow, 2 to 40 cm | world | Shader; never a flat glowing sheet |
| Canal water | 2-3 | 94,126,132 tinted, turbid | 0.05-0.15 | 1-20 cm ripple | 4.0 | Shader; water hyacinth meshes for edges |
| Corrugated roofing, city concrete, rail ballast, bus panel | 3 | 130-160 greys; tints | 0.4-0.9 | 2-40 mm | 2.0 | Sine profile, board-marked concrete, stone scatter |

**Tiling rule [P]:** use world-aligned mapping for walls, roads and floors; mesh UVs for wood, steel and cloth. Break repetition with a 9 to 15 m macro variation, vertical splash to 60 cm (already in `surfaces.json` as `GroundSplash`), and decals. **Texel density:** 10 px/cm for hands-on props and characters, 5 px/cm walls and floors near the player, 2.5 px/cm above 4 m.

## 3. Meshes

Slots use the ids in `surfaces.json`. Hard-surface pieces: Nanite on. Keep skinned characters, glass and thin wires outside the Nanite assumption until tested. Every building and prop must match its existing collision box within 5 cm [C] (`ASSET_PIPELINE.md:218`).

### 3.1 Tier 1: the first ten minutes

**Facade kit** (source `GP/PerfectWorldLaneBuildings.cpp`, `PerfectWorldLaneShops.cpp`)

| Mesh | Real size | Features | Slots | Tris | Code / state |
|---|---|---|---|---|---|
| Window, 5 variants | opening 120 x 135, sill 75, chhajja 45 deep, shutters 36 each | bars, casements, louvres | 5-6 | 5k-13k | `AddWindow` :29. **FBX exists** |
| Balcony, iron | 176 x 100, rail 100, slab 14 | scroll bars, teak rail, brackets | 4 | 14k | `AddBalcony` :47. **FBX exists** |
| Balcony door | leaf 90 x 210 | louvres, fanlight | 6 | 6k | **FBX exists** |
| Roof tank | body about 110 dia x 110 on 130 x 130 x 40 stand | ribs, lid, pipe | 5 | 5k | `AddRoof` :95. **FBX exists** |
| Window air conditioner | 60 x 34 x 45 | bracket, drip hose | 4 | 2k | :155. **FBX exists** |
| Wall bay module | 200-300 wide x 300 (360 older) | real 25 deep reveals; plain, window, balcony versions | 2-3 | 1k-4k | **needed**: `AddWallVolume` :178 is a solid box |
| String course, cornice, coping, plinth | 5-14 projection; coping 26 x 10; plinth to 75 | moulded profile, chipped corners | 1 | 300-1.5k per 200 | :271-273, :82 |
| Corner, drain pipe, meter board, conduits | pipe 11 dia x storey; board 60 x 90 | clamps, joints, cable bundles | 2-3 | 1k-5k | mostly absent |
| House door, double leaf | clear 90 x 210, frame 7, step 124 x 42 | panels, iron ring, hasp, name plate | 4 | 6k | `AddResidence` :191 |
| Roller shutter, closed and half open | 200-320 x 225, slat pitch 7.5 | guides, drum box 17, lock hasp | 3 | 8k | `AddShutterBay` :70 |
| Sign board | bay width x 26; enamel, painted wood, flex | Bengali and Latin typeset texture | 2 | 500 | `AddSign` :52 draws blank dashes |
| Stall set | counter top 90 (deep 55), shelves at 85/147/209 | awning projection 125-165, edge 210 clear, poles | 5 | 15k | `AddOpenStall` :100 |
| Stair room, aerial, parapet dressing | 260 x 240 x 235; aerial 260 | | 3 | 3k | :113-126 |

**Street** (`GP/PerfectWorldLaneProps.cpp`)

| Mesh | Real size | Features | Slots | Tris | Code |
|---|---|---|---|---|---|
| Electricity pole | 28 x 28 x 900, arm 150; transformer 60 x 60 x 100 | tapered concrete, insulators, junction boxes, wire coils | 4 | 12k | `AddPole` :28 |
| Wires | 2-2.5 dia, sag 3.5% | spline tubes, bundled variants | 1 | 200 per m | :46, :83 |
| Yellow taxi | 435 x 165 x 155, roof sign +10, wheelbase 236 | original rounded saloon, no badge | 7 | 90k | `AddTaxi` :133 |
| Scooter, 2 | 183 x 69 x 113, wheelbase 133 | original body, one electric | 6 | 45k | `AddScooter` :162 |
| Handcart | 240 x 104 x 92, deck 60 high | timber deck, spoked wheels, load | 4 | 18k | `AddHandcart` :185 |
| Bicycle | 180 x 60 x 105 | roadster, carrier | 5 | 25k | absent |
| Neem or street tree | trunk 26 dia, clear 300, crown 240-300, total 560 | open crown | 3 | 60k-150k | `AddTree` :115 |
| Potted plants, 5 | pot 32 dia x 32, plant to 99 high | money plant, tulsi, hibiscus, croton | 3 | 6k-20k | `AddPot` :84 |
| Kerb, open drain, cover, patch, manhole | kerb 12 x 17; path 15 high | | 2 | 500-3k | `BuildFull` :210, `GP/PerfectWorldNeighbourhoodRoads.cpp:141,181` |
| Bunting | 17 flags, 22 square | cloth or paper | 2 | 2k | :96 |
| Bench, notice board, lamp post | 42 deep, seat 47, back 88; board 100 high at 110; post 600, arm 90 | | 3 | 3k-6k | `GP/PerfectWorldNeighbourhoodProps.cpp:16,103,62` |
| Goods, crates, fruit, jars, sacks | crate 50 x 38 x 20-34; sack 60 x 40 x 30 | 20 originals; no brand labels | 1-3 | 500-5k each | stalls |
| Laundry, umbrellas, slippers, broom, buckets | bucket 30 x 30 | monsoon signals | 1-2 | 1k-4k | mostly absent |

**Home** (`GP/PerfectWorldLaneHomeFurniture.cpp`, line of placement)

| Mesh | Size | Slots | Tris | Line |
|---|---|---|---|---|
| Divan with cushions | 150 x 70 x 42, back 85 | 3 | 10k | :96 |
| Dining table and two chairs | 120 x 70 x 76; chair 38 x 38, seat 45, back 90 | 1-2 | 4k + 5k | :103-119 |
| Steel almirah; wardrobe | 100 x 60 x 180; 120 x 56 x 185 | 3 | 8k | :122, :174 |
| Plank bed (taktaposh), mattress, pillow, sheet | 90 x 190, top 48 | 3 | 15k | :159 |
| Study desk, chair, books, lamp | 140 x 56 x 76 | 5 | 15k | :165-171 |
| Bookshelf; shoe rack; bag hooks and school bag | 100 x 25 x 120; 90 x 34 x 38; bag 30 x 10 x 52 | 2-3 | 3k-12k | :175, :138, :144 |
| Kitchen counter 329 x 61 x 90 with stove, sink, tap, kettle | hob 80 x 40 | 7 | 30k | :183-191 |
| Low cabinets; fridge | 184 x 62 x 90; 90 x 62 x 175 | 3 | 8k | :194-196 |
| Washing machine; water pot and stand | 60 x 52 x 85; pot 30 dia | 4 | 12k | :150-152 |
| Basin, mirror, toilet, shower pipe, bucket, mug | basin 50 x 38, rim 90; toilet 34 x 73 x 95 | 4 | 20k | :203-216 |
| Ceiling fan | 140 span, blades 240 above floor | 2 | 6k | :320 |
| Interior and front door, window bars, curtains, skirting, switchboard, tube light | door 90 x 210; tube 120 | 2-4 | 1k-8k | interiors, `HomeLightSpecs` :325 |
| Family photograph, newspaper, tiffin, calendar, cricket bat, rug | paper 40 x 32; bat 72 as built (real about 85) | 1-2 | 0.5k-4k | :99, :113, :162 |

Care home adds: staff desk 130 x 60 x 76, bench 120 x 28 x 47, long table 220 x 80 x 76, cubby rack 130 x 36 x 160, five beds with trunks 50 x 40 x 50, blackboard 130 x 80, noticeboard, two basins (`GP/PerfectWorldLaneCareInterior.h:130-289`).
Tea shop adds: counter 550 x 60 x 90 with glass snack case 120 x 33 x 38, wall benches 184 x 40 x 50, low tables 140 x 60 x 58, stove platform 184 x 80 x 82, kettle 40 x 20 x 38, gas cylinder 34 dia x 72, basin counter, steel rack 230 x 38 x 180, sacks, cot, clay cups 8 x 8 (`GP/PerfectWorldLaneTeaShop.h:106-208`).

**School** (measured by the sibling report, `school_and_dungeon.md` section 8)

| Mesh | Size | Slots | Tris |
|---|---|---|---|
| Bay: wall, door, window, verandah pillar, parapet | storey 330-360; window 200 x 130; pillar 40 x 40 | 3-4 | 2k-10k |
| Gate leaves, pillars, name board | leaf 200 x 205; pillar 100 x 60 x 330; board 588 x 100 | 4 | 25k |
| Double desk with bench (20 instances) | 100 x 83 x 76 | 2 | 8k |
| Teacher's table, blackboard, cupboard, clock, bell | 280 x 70 x 78; 712 x 172; 70 x 135 x 180 | 3 | 3k-8k |
| Flag post, dais, lectern, tap trough, goal | 740; 800 x 310 x 30; 60 x 40 x 90 | 2-3 | 2k-8k |

### 3.2 Tier 2: awakening hall, tower, combat

| Mesh | Real size | Features | Slots | Tris |
|---|---|---|---|---|
| Hall panel kit | 200 x 200 floor; 520 wall; light strip 12 | seams, vents, conduits | 3 | 500-3k |
| Console; entry kiosk; pads (8 shapes) | 248 x 68 x 126; 156 x 56 x 122; 42 x 42 x 6 | physical keys, readable icons | 5 | 12k; 10k; 1k |
| Moving platform, sliding wall, barrier, crates | 240 x 150 x 12; 30 x 240 x 220; 20 x 140 x 140; 200 x 80 x 70 | rails, edge lights | 3 | 3k-10k |
| Rift frame | 240 x 20 x 300 [C] (`Data/Assets/arch/gatekit/rift_frame.json`) | instrumented frame round an uneven opening | 4 | 20k |
| Basalt kit (12 pieces) | columns 30-60; parapet 100 high; bridge 300 wide [P] | walkable edges clean | 2 | 5k-60k |
| Laterite kit (10) | block 40 x 20; steps 17.5 rise; buttress 120 x 200 [P] | wet line, sluice slots | 2 | 5k-60k |
| Shelter, iron shutter, ratchet lever, warning lamp | opening 300 x 260 [P] | animated separately | 4 | 25k |
| Ridge sentinel | 210 high, 90 wide [P] | section 5 | 5 | 60k-90k |
| Sentinel baton | 130 long [P] | detachable | 2 | 5k |
| Resonator pylon | base 120, 340 high, arm sweep 320 [P] | weight, pawl ring, coupling rod | 5 | 50k-70k |
| Practice drone | 70 dia, floats at 130 [P] | padded, school-issue | 4 | 25k |
| Training staff, short baton, forearm guard | 150; 65; 28 [P] | plain equipment, no blades in tier 2 | 2-3 | 3k-8k |
| Cover: low, tall, bollard | 100 high; 220 high; 45 dia x 90 [P] | | 1-2 | 1k-5k |
| Gate shear kit | bay 400 of brick, tile, pipe, sign [C idea] | neutral, Prithvi, Jala, Akasha states | 4 | 5k-40k |
| Authority barrier, cone, work light, sensor mast | 200 x 110; 70; 180; 250 | invented emblem | 3 | 3k-15k |

### 3.3 Tier 3: wider city

| Group | Meshes and size | Tris |
|---|---|---|
| Main road (1400 wide) and tram bed | rail sections, tram 1700 x 250 x 330 original livery, stop, overhead wire | 150k tram |
| City bus; shared auto; cycle rickshaw van | about 1000 x 250 x 310; 264 x 130 x 170 real (built 132 high, too low); 330 x 92 x 148 | 120k; 40k; 25k |
| Bus shelter, route board | 300 x 160 x 270; board 160 x 100 | 10k |
| Shop interiors: sweets, pharmacy, tailor, cloth, hardware, repair, market hall, community hall | counters 90-96 high; hall arch 300 x 240, 400 x 250 | 5k-30k a piece |
| Club hall and pandal ground | hall 435 high; bamboo posts | 40k |
| Banyan at the maidan | crown 25-30 m, prop roots | 500k-1M |
| Generated city lots | 670 x 670 footprint in an 800 cell, storeys x 300 (`GP/PerfectWorldKolkataStream.cpp:39-135`): 6 facade sets x 4 ground floors, distant proxies | 20k-80k near |
| Canal works, clinic, authority annex, riverside works, gym, row houses | catalogue `INDIA_WORLD_BIBLE.md:56-70`; no built space found for most | later |
| Railway, dock, ghat, campus, civic, suburb, canal-side sets | archetypes in `Data/Content/city/city.kolkata.json` | later |

## 4. People and clothing

**Existing choices [C]** (`Source/PerfectWorldCore/Private/Appearance.cpp:12-35`): 4 faces, 4 hair styles, 3 builds, 2 outfits, free skin, hair and eye colour. IDs are permanent. Player height is not a field yet; the player is 165.

| Group | Clothing |
|---|---|
| **School uniform** [C colours] | sky shirt `#9FC4E6`, short sleeves, paper-white collar, navy trousers or skirt `#263B67`, dark belt and shoes, light socks, small invented crest. Offer trousers, knee-length pleated skirt, and salwar-kameez with dupatta [P], open to any player. Practical for heat and rain; shirt tails and creases vary. Backpack 30 x 15 x 45 |
| **Casual, teenagers** | T-shirt (default terracotta), loose shirt, kurta over jeans, track pants, salwar-kameez, sandals, canvas shoes, rain jacket |
| **Adults** | cotton saree (Bengali drape on some, everyday drape on others), salwar-kameez, kurta with pyjama or trousers, shirt and trousers, lungi and vest or shirt for home and manual work, office shirt with lanyard, maxi or housecoat indoors, gamcha on the shoulder, umbrella, cloth bag |
| **Work** | Farida's terracotta apron, leather repair apron, sage workwear, dispatch vest, doctor's cream coat, authority work shirt and ID clip |
| **Heads and faith** | headscarf, skullcap, turban, sindoor, shankha bangles, or none, on people with names, jobs and jokes; never on the villain or the poor alone |

**Named cast is the first character batch.** Heights and silhouettes are fixed: `GP/PerfectWorldNpcLooks.cpp:9-33` (25 people, 154 to 181 cm) and `:104-125` (hair, garment, accessory, build). Identity text for the twelve core people: `LANE_LIFE_PLAN.md:79-92`. Keep any pair different in at least two of hair, height, build, accessory, main colour.
**Crowd [C]:** six cohorts (`AmbientCrowd.h:15`), heights 122-134 child, 156-168 student, 157-169 elder, 162-174 others, only three skin tones (`GP/PerfectWorldCrowdFigures.cpp:25-50`). Widen to at least eight tones [P], roughly 224,178,140 to 92,58,40, mixed across every job and class.
**Ages [P]:** 6 to 80. Show grey hair, stoop, spectacles, pregnancy, a cane, a wheelchair, a hearing aid as ordinary.
**Minimum set [P]:** 8 base heads x 3 age ranges, 3 builds, 14 hair styles, 22 garments with tint and pattern, 12 accessories. Hero 45k tris and NPC 20k are the written proxies (`ASSET_PIPELINE.md:311`).
**Wet state:** darker, glossier cloth and hair; never clinging or revealing. The player and classmates are 16: modest cuts, neutral framing, no sexualised detail anywhere.

## 5. Opponents

Canon gives only machines so far: **ridge sentinel** and **resonator pylon** (`Data/Text/en/phase2_a7.json`, keys `p2.a7.encounter*`). No creature species, name or picture was found in the documents searched. "Monster incursions" are mentioned once (`AWAKENING_AND_EXAM.md:102`). Everything marked [P] needs owner approval.

### 5.1 Virtual tower: precise, fair, bloodless

| Opponent | Canon behaviour | Design [P] | Reads by |
|---|---|---|---|
| **Ridge sentinel** | Sweeps on a two-chime cycle; 2.5 s blind arc on the leeward side; shoulder latch opens just after the sweep; a tap puts it in standby | Surveying instrument given legs, not a knight or robot soldier. Tripod-like stone-weighted legs, a plumb-bob torso, a hooded lens instead of a face, one long baton arm. Pale ceramic over grey steel, engraved measuring marks. The **right shoulder latch** is a hand-sized brass collar that visibly springs 6 cm outward | Wind-up: torso rotates away 0.6 s, hood opens, rising chime. Weak point: brass collar, click, light, 1.2 s. Standby: kneels, arm folds |
| **Twin sentinels** | Chimes alternate by half a beat; parry the near baton to break the shared barrier | Mirror images: hood shape round and square, one low and one high chime. A thin cable of light joins the batons | Barrier drops when either baton is beaten aside |
| **Resonator pylon** | Three-bell cycle; 3 s dead-air trough; strike the counterweight pawl ring; coupling rod trips a pair | A water-mill and bell-tower hybrid: laterite foot, iron mast, long horizontal arm with a stone counterweight, stack of resonator discs. Fixed in place | Discs ring upward one, two, three; arm lags; brass pawl ring lifts at the end of the arc |
| **Practice drone** (awakening hall) | Absent in canon; the tutorial has no fight | Padded training ball with paddle arms and a school number stencil | Only if the owner approves a supervised, wound-free drill |

Effects: visible air ripples and flat light arcs; hits show as stagger, dust and a "standby" state. Defeat fades the scene to the examination hall; no blood, no corpse.
The tower should **not** use Gate teal or violet as its main accent, because it is a simulation. Use bone-white and amber with shape and sound [P]; the documents already ask for a separate material family (`ASSET_PIPELINE.md:376`).

### 5.2 Real Gates: the place goes wrong [P]

Canon idea: concrete, tile, brick, pipe and sign pieces that rotate, repeat, float and shear (`INDIA_WORLD_BIBLE.md:174`). So make creatures from **ordinary infrastructure behaving with intent**, not from mythology or animals with extra teeth.

| Working name | Rank | Shape | Tattva behaviour | Tell and weak point |
|---|---|---|---|---|
| **Silt-walker** | F | Knee-high cluster of wet silt and broken tile on five uneven legs, 60-80 cm | Jala: flows round obstacles, re-forms | Goes glassy-smooth before a rush; brittle when still |
| **Stack** | E-D | 220 cm leaning column of repeated brick courses that slide out of line | Prithvi: slow, hard, blocks routes | Courses line up before a slam; strike the misaligned one |
| **Lintel** | D | A doorway that walks: two posts and a beam, 260 cm, empty in the middle | Akasha: the space inside is somewhere else | The view inside brightens before it pulls; break a post |
| **Draught** | D-C | Hollow of dust, leaves and paper held in a 180 cm turning outline | Vayu: fast, seen by what it carries | Litter circles inward before it strikes; loses shape indoors |
| **Kiln-heart** | C-B | Cracked clay shell round a heat source, 250 cm | Agni: heats, then vents | Cracks brighten bottom to top; vents after attacking |

Rules: silhouette readable at 15 m in rain; one tell each in pose, sound and light; weak point 15 cm or larger; no human face or voice; dissolves into ordinary rubble, which leaves honest clean-up work for the city. The lower-rank ones should look almost like street debris: that is where the fear comes from. Tattva names are fiction-science categories, not claims about faith (`INDIA_WORLD_BIBLE.md:138-144`).

## 6. Avoid

- **Real brands and designs.** No badges, bottle shapes, phone or vehicle copies. The taxi comment names a real model (`PerfectWorldLaneProps.cpp:129`) and the scooter comment another (:158): design original bodies.
- **Names already in the world that need a check** (`GP/PerfectWorldNeighbourhood*.cpp`): "SURYA CEMENT", "SHAKTI BATTERY", "SAGAR OIL", "NABANNA PAINTS", "PRAGATI BANK", "BUS S10", "BUS 3C/1" may match real companies, places or routes. Not verified here.
- **Real people, schools, clinics, parties, police or army insignia.** Use the invented National Gate Authority with an invented emblem, never the state emblem.
- **Religion.** No deities, scripture, ritual objects or cremation imagery as enemies, loot, puzzles or random dressing; places of worship are not dungeon entrances [C] (`INDIA_WORLD_BIBLE.md:144`). Shop names such as "MAA TARA HARDWARE", "KALI CYCLE STORE" and "LAXMI JEWELLERS" are believable, but want cultural review; do not add matching pictures. Festival items and garlands only in reviewed scenes.
- **National colours.** No saffron, white and green as decoration [C] (:178). The school's flag is a real use: today it is 150 x 120 with a square for the wheel (`GP/PerfectWorldSchoolCampusGrounds.cpp:78-83`). The Indian flag is 3:2 with a 24-spoke wheel, so model 180 x 120 correctly, clean and undamaged, and never tint, tear or fight over it.
- **Poverty clichés.** No rubbish heaps as scenery, sepia or yellow filter, begging children, cows for colour, snake charmers, or "slum" as danger zone. The city's canal-side district is typed `informal_settlement`: show pride, planning and repair.
- **Exotic mash-ups.** No South Indian temple towers, forts or palaces from old references [C] (`ART_PROVENANCE.md:20`), no hills or desert, no "Indian" font. No curry, sari or sitar shorthand.
- **AI lettering or machine translation.** Bengali text is typeset from reviewed strings.
- **Combat tone.** No gore, comic ragdolls, fighting among crowds, or student-on-student injury.

## 7. Conflicts and gaps to settle

| Item | Evidence | Suggested answer |
|---|---|---|
| Season at opening | Bible: late June, monsoon started (:34). Code: 2 June 2042 | First morning after a pre-monsoon shower: clear, warm, some puddles; steady monsoon by mid-June |
| School shirt | Player canon is sky blue; crowd students wear white shirts and blue (`AmbientCrowd.h:18`, `CrowdFigures.cpp:35`) | Same school should share one uniform; make the crowd sky blue, or define the white one as another school |
| Awakening hall fight | Tutorial: safe, no powers, no failure (`AWAKENING_AND_EXAM.md:65-67`) | Put first combat in the tower encounter |
| Tower has no space | No tower level or actor (`school_and_dungeon.md` section 3) | Build floor 1a first; its text is already a fight specification |
| Facade depth | Upper windows are panels on solid boxes, no opening (`PerfectWorldLaneBuildings.cpp:29-44,187`) | Wall bay modules with holes or a backing-room glass material |
| Auto height | Built 132 high; a real one is about 170 (`LANE_LIFE_PLAN.md:259`) | Model at 170 and raise collision, or mark as a known change |
| Signs | Lane signs are dashes; neighbourhood signs are 5 x 7 Latin block letters (`PerfectWorldNeighbourhoodText.cpp:18`) | Typeset texture per sign, Bengali first with Latin |
| Gate kit missing in Unreal | Only a block definition | Tier 2 |

## 8. Order of work [P]

1. Import the 13 sets and 9 FBX, light one 10 m stretch of lane, and get the owner's approval of the look before making more.
2. Wall bay, door, shutter, sign, stall, pole and wires. This completes most of the first view.
3. Home furniture and lighting, with the care home at the same time and quality.
4. Uniformed player, household adult, Farida, Mira.
5. School gate, corridor and classroom.
6. Street vehicles, trees, plants, small goods.
7. Tower floor 1a with one sentinel; then the twin pair; then the weir and pylons.
8. Gate creatures only after the owner approves the direction in 5.2.

**Not checked:** nothing was rendered or built. Proposed sizes and triangle counts are estimates and need profiling. I did not read `ASSET_INTEGRATION.md` or inspect the FBX files beyond their metadata and preview sheet.
