# World geometry map: exterior and home (cubes to realistic meshes)

Read-only survey, 2026-12-25. No build, test or run was done. Files are in `Source/PerfectWorld/Private/`, prefix `PerfectWorld` omitted (`LaneBlocks.cpp` = `PerfectWorldLaneBlocks.cpp`). Units cm.
Evidence tags: **[src]** read in source; **[log]** from an old packaged-run log; **[calc]** from a Python copy of the layout hash (it reproduces the logged 151 frontage lots and the 19 lane fronts, so window and balcony counts are trustworthy, but it is not a run of the game).

## 0. Five facts that decide the design

1. **One funnel.** Static world cubes go through `PWLane::FLaneBlocks` (LaneBlocks.h:142). Exceptions with their own components: doors, vendor cart, traffic vehicles, crowd and NPCs, awakening floor (`AwakeningBlocks.cpp`), sign actors.
2. **Collision is chosen by COLOUR** (ColourTable, LaneBlocks.cpp:27-89). Recolouring a box can silently change what is solid.
3. **Semantics exist only inside emitter functions.** After `Box()` nothing knows that a box was a window. The one place a name already reaches the presenter is `LaneInterior::Furniture::AssetId` (core `LaneInteriorLayout.h:153`), which is ignored today.
4. **Half the lane is mirrored.** Any frame with U x V = -Z cannot be a pure rotation (section 3.3).
5. **Generic shop fronts are nearly dead code.** All 19 first-row lane lots and both end halls have special builders, so `AddShutterBay`, `AddOpenStall`, `AddPot` and the visible part of `AddResidence` emit **0 instances** in the normal lane [calc + src]. Do not model from them first; the live equivalents are in sections 1.2 and 1.4.

Constants: GroundZ -200, RoadHalfWidth 250, FootpathOuter 400, FootpathHeight 15, StoreyHeight 300, GroundFloorZ 15, FloorZ(n) = 15 + 300n, lane X -2400..6400, alleys -Y 4300-4900 and +Y 2800-3400.
Frame: `FLaneFrame` {Origin,U,V}; U along the frontage, V into the building, W up. Face plane is V = 0; street-side detail has **negative V**. `Box` drops anything thinner than 0.5 cm; `Tilted` and `Wire` do not.

## 1. Emitters

"Coll" = collision produced by the call: W = World colour, P = PropBlock, B = Barrier, - = decoration only.

### 1.1 Primitives and commit

| Where | Symbol | Does | Must change |
|---|---|---|---|
| LaneBlocks.cpp:106 | `Box` | AABB to a bucket; logs P and B boxes into `BlockingBoxList` (non-shipping) | suppress visual when a mesh stands in |
| LaneBlocks.cpp:125 | `Tilted` | rotated box (awnings, wheels, canopy) | same |
| LaneBlocks.cpp:130 / :143 | `Wire` / `SaggingWire` | stretched cubes, N segments | spline or cylinder mesh |
| LaneBlocks.cpp:156 | `Commit` | actor + root `LaneRoot`, one ISM `Lane_<Colour>` per used colour, engine cube, one MID | add mesh buckets |
| LaneBlocks.cpp:231 | OutActor branch | bulk `AddInstances` before register (**owner's uncommitted work**) | keep; lane path still adds one by one (:239) |
| NeighbourhoodSink.h:52 | `FNsSink` | forwards; optional log of `FNsBox{Colour,Min,Max}`; `Tilted` and wires not logged | forward mesh calls, keep log unchanged |
| LaneHomeFurniture.cpp:17 / :23 | `FFit::Deco` / `FFit::Solid` | visual / visual + identical P + FHomeSolid log | scope per object |

### 1.2 Lane facades

| Where | Symbol (params) | Dimensions | Boxes | Coll |
|---|---|---|---|---|
| LaneBuildings.cpp:29 | `AddWindow(K,F,Uc,Z,bLit,bShutters)` | frame 120x135 at Z+75..210, 3 proud; glass 106x121; mullion, transom; sill 132x7x8; chhajja 140x45x6 at Z+212; shutters 2 of 36x135x5 | 6 (+2) | - |
| LaneBuildings.cpp:47 | `AddBalcony(K,F,Uc,Z,R)` | door 90x210 in 104x217; slab 176x100x14 (top = floor); rail top +100; 6 balusters; option pot, option 2 cloths | 14 (+2,+2) | - |
| LaneBuildings.cpp:82 | `AddRoof(K,F,B,H,bClutter)` | 4 parapets 90 high x14; coping 10; tank stand 130x130x40, tank 110x110x110, lid 70x70x10; stair room 260x240x235 + slab + door; aerial 260 | 8-19 | parapets and stair room W |
| LaneBuildings.cpp:131 | `AddUpperFloors` | bays floor(W/230); AC 60x34x45 at Z+22; 2 stains 24 x 100-219 | - | - |
| LaneBuildings.cpp:178 | `AddWallVolume(..Recesses)` | full-height wall blocks, plinth fascia, niches | 1+ | W |
| LaneBuildings.cpp:202 | `BuildFull` | dispatch; footpath slab, kerb 12 wide; band 12 high x5; cornice 22 high x14 | - | footpath W |
| LaneBuildings.cpp:280 | `BuildMedium` | block + frame + glass, bays W/300 | 2 per window | block W |
| LaneBuildings.cpp:307 | `BuildLow` | block + glass strip 160x120, bays W/420 | 1 per bay | block W |
| LaneBuildings.cpp:340 | `BuildStrip` | second/third rows and skyline; skips lots reserved by the neighbourhood plan | - | - |
| LaneShops.cpp:52, :70, :84, :100, :191, :243 | `AddSign`, `AddShutterBay`, `AddPot`, `AddOpenStall`, `AddResidence`, `BuildLaneGroundFloor` | generic ground floor (**0 live instances**, fallback only) | - | stall counter/crates/poles P, pot 2 P |
| LaneKitFrontages.cpp:20 / :98 | `KfBuildFront` / `BuildKitFrontage` | plinth, threshold 124x42, canopy, lamp; refuses to a solid block | ~6 | via kit |
| LaneKitStalls.cpp:85 | `KsAddStall(S,B,Bay,Windows)` | shelves 5x62 pitch, goods, counter top +105, crates 20-33 high, bulb, striped awning 285 to edge, reach min(165,125+setback) | ~30 | counter 1 P + 1 P per crate |
| LaneKitStalls.cpp:166 | `KsAddSignBoard` | board 144x40 at W242-282, V -38 | few | - |
| LaneEndInteriors.cpp:32 / :91 | `LeiBuildFront` / `BuildLaneEndHall` | shutter box, lamps; hall 2600x900 | - | via kit |
| LaneTeaShop.cpp:271 | `TsBuildFront` | sign, blue striped awning reach 110, barred hatches 170x105 | - | shell W/P |
| LaneStationeryShop.cpp:157 | `StBuildFront` | plinth, sign W238-280 with 10 letter blocks, striped awning, 2 stay rods | ~30 | - |
| LaneCareInterior.cpp:237 | `CareBuildStreet` | name board 220x36, windows | - | - |
| LaneInteriors.cpp:362 | `BuildStreetDressing` | home door trim, lamp | - | - |

### 1.3 Lane street and props (world space, no frame)

| Where | Symbol | Dimensions, facing | Coll | Live |
|---|---|---|---|---|
| KolkataLane.cpp:48 | `AddGroundAndRoad` | ground slab top -205, asphalt, drains 25 wide, 8 patches, 3 manholes 70x70 | W | 1 |
| LaneProps.cpp:28 | `AddPole` | 28x28x900, cross-arm 150 at 825, 3 insulators, option transformer 60x60x100 at 590 | P 30x30x900 | 7 |
| LaneProps.cpp:46, :83, :96 | `AddPoleWires`, `AddFacadeWires`, `AddBunting` | 180+168, 64, 2x(12+17 flags) segments | - | ~470 cubes |
| LaneProps.cpp:115 | `AddTree(K,X,Side)` | trunk 26x26x330, canopy 240 wide to 560 | P trunk | 4 |
| LaneProps.cpp:133 | `AddTaxi(K,X,Y)` | 435x165x155, wheelbase 236, faces +X | 3 P (stepped) | 1 |
| LaneProps.cpp:162 | `AddScooter` | 183x69x113 | 6 P | 2 |
| LaneProps.cpp:185 | `AddHandcart` | deck 180x90 top 60, 3 crates | P | 1 |
| LaneBarriers.cpp:14 / :41 | `SealGap` / `BuildLaneBarriers` | invisible 400 high fences | B | - |

### 1.4 Neighbourhood streets (all through `FNsSink`)

| Where | Symbol | Dimensions | Coll |
|---|---|---|---|
| NeighbourhoodFacadeUpper.cpp:11 | `NsWindow(K,F,Uc,Z,bLit,Mode,Shutter)` | same 120x135 opening, no transom; Mode 0 bare (5 boxes), 1 open pair (9), 2 closed (12) | - |
| ..FacadeUpper.cpp:40 | `NsBalcony` | as lane + folded leaf 34x210; 15 boxes (+2,+2) | - |
| ..FacadeUpper.cpp:73, :111, :154, :182 | `NsUpperFloors`, `NsRoof`, `NsMediumBlock`, `NsFlankFace` | bays W/260; roof as lane; bays W/300; rain pipe 8x8 | walls W |
| NeighbourhoodFacade.cpp:42 | `NsGroundShutterShop` | piers min(45, W/10); shutter W15-250 full width; 9 slats; housing; padlock; signboard W266-310; option blade sign 62x44 | walls W |
| NeighbourhoodFacade.cpp:85 | `NsGroundHouse` | double door 96x213 in 110x223; fanlight; lamp; step 124x14; barred window 110x115 | wall W |
| NeighbourhoodFacade.cpp:118 / :123 | `NsUpperVolume` / `NsHoarding` | solid storeys from W255 / wall 240 high x30 | W |
| NeighbourhoodSigns.cpp:54 | `NsSignboard` + `NsDrawText` | pixel-block letters, a large share of instances | - |
| NeighbourhoodFurniture.cpp:70 | `NsBusStop` | shelter 300x160, roof 262, bench, posts, route post 300 + panel 160x100 | P (3+ boxes per stop) |
| NeighbourhoodFurniture.cpp:129 | `NsBuildStreetFurniture` | para: slot 1200 with lamp, pole or tree; main: tram pole pairs every 2600 with span and contact wire; trees every 5200 | - |
| NeighbourhoodProps.cpp:16, :51, :62, :77, :97, :103 | `NsBench`, `NsTree`, `NsLampPost`, `NsPowerPole`, `NsCompoundWall`, `NsNoticeBoard` | bench Lx42 seat 47 back 88; lamp 600 with 90 arm (faces ENsFace) | P |
| NeighbourhoodStalls.cpp:50, :87, :117, :139 | `NsTeaStall`, `NsVendorStall`, `NsAuto`, `NsRickshaw` | auto 264x124x132 nose -V; rickshaw 334x92x148 | P |
| NeighbourhoodShopLots.cpp:42, :66, :82, :144 | `NsShopShell`, `NsAwning`, `NsCounterAndGoods`, `NsShopSign` | sweet shop opening 1100, pharmacy 900; hollow shell with lintel at 255 | shell W, counter P |
| NeighbourhoodClub.cpp:14 / :80 | `NsClubHall` / `NsClubGrounds` | 435 storey, verandah; 4 benches, board, 4 bamboo posts, tree | W, P |
| NeighbourhoodRoads.cpp:141, :181, :272, :285 | `NsDrains`, `NsPatches`, `NsEmitPaving`, `NsBuildRoads` | slabs cut around obstacles, stepped ramps | W |
| NeighbourhoodMarkings.cpp:32, :54, :74, :84 | `NsZebra`, `NsArrow`, `NsDashes`, `NsBuildMarkings` | bars 40 at pitch 80, up to 1.6 high; rails at +-71.75 | - (decal candidates) |
| NeighbourhoodBoundaries.cpp:15, :95, :140 | `NsRoadEnd`, `NsPerimeter`, `NsBuildBoundaries` | striped boards 100x40x110, hazard sign 460 wide; perimeter; city opening (**owner WIP**, :165-175) | P, B, W |

### 1.5 Streamed Kolkata tiles (`KolkataStream.cpp`, untracked owner WIP)

`MakeCityTile` :35 runs on a **worker thread**. Cell 800, tile 16x16 cells (128 m).

| Lines | Meaning | Geometry | Coll |
|---|---|---|---|
| :52-58 | cell floor, water + fence | 800x800; water top -25 | W, B 400 high |
| :61-64 | building | 670x670xStoreys*300; roof slab 696x696x22; tank 150x150x153 when (H&3)==1 | W |
| :71-85 | street faces only | shutter 230x220x6; awning 336x17x75 at 225; per floor window strip 484x133x5 and shade 508x12x30 | - |
| :88-97 | rail pair, 10x10 section at 320/480 | 800 long | - |
| :98-104 | park tree (H%3==0) | trunk 60x60x410, canopy 380 wide to 640 | P trunk |
| :105-126 | crossing sign | post 14x14x470, board 736x125 + 2 text renders | - |
| :127-131 | city parapet | 25 thick, 210 high | W |

`Publish` :145, `Update` :167 (load 5x5 tiles, keep up to 7x7, one publish per 0.12 s), `StartKolkataStream` :209.

### 1.6 Opening home (-Y, X -300..700, 1000x900)

| Where | Symbol | Object: dimensions |
|---|---|---|
| LaneInteriors.cpp:121, :180, :221, :294 | `FShell::Emit`, `Dress`, `BuildRun`, `BuildWalls` | 25 cm perimeter (W) + 1 cm veneer; partitions 12 cm (P); front windows U 170, 450, 880; back 300, 560, vent 860 (60x60); invisible 2 cm window blocker; **no visible pane** |
| LaneInteriors.cpp:278 / :384 | `AddDoorSpec` / `BuildOpeningHome` | 5 doors: home_front, home_living, home_bedroom, home_kitchen, home_washroom |
| LaneHomeFurniture.cpp:42 / :59 | `AddFan` / `AddCeilingLight` | r70, underside 240 / 22x22; 2 fans, 6 lights |
| LaneHomeFurniture.cpp:93 | `FurnishLiving` | divan 70x150 h42 (back 85); photo 60x40; table 120x70x76; 2 chairs 38x38 h45/90; almirah 60x100x180; rug 200x90 |
| LaneHomeFurniture.cpp:132 | `FurnishEntry` | shoe rack 34x90x38; doormat; school bag on hook; washing machine 52x60x85; pot stand 55x42x85 |
| LaneHomeFurniture.cpp:156 | `FurnishSleeping` | bed 90x190x48; desk 140x56x76; chair 42x42; wardrobe 56x120x185; bookshelf 25x100x120; bat |
| LaneHomeFurniture.cpp:180 | `FurnishKitchen` | counter 61x329x90; stove 40x80; sink 40x60; cabinet 62x184x90; fridge 62x90x175 |
| LaneHomeFurniture.cpp:200 | `FurnishWashroom` | basin 38x50 top 90; toilet 30x40x40 + cistern to 95; shower; bucket 30x30x30 |

Mesh tops must equal: divan 42, chair 45 (:248), table 76 with newspaper top 77.8 (:282), care seats 48/47/47.

### 1.7 Other interiors

| Where | Driver | Seam |
|---|---|---|
| LaneInteriorKit.cpp:236, loop :279-288 | `BuildInteriorKit` over `Layout.Pieces` | **best seam**: one piece = one object with AssetId, Footprint, H0/H1, Solid |
| LaneInteriorKit.cpp:57, :90, :133, :199 | `IkVeneers`, `IkDressOpening`, `IkAddLight`, `KitDoorSpec` | window pane is visible here (GlassDusk + P) |
| LaneCareInterior.h ~:130 | `CareData::PieceTable`, ~157 rows, colour + box + bSolid | one object = several rows, no name: needs an object column |
| LaneTeaShop.h:106 | `TeaShopData::PieceTable`, same shape | same |
| LaneStationeryShop.cpp:69, :119, :135 | `StDressShelf`, `StDressCounter`, `StDressTop` | books and goods, hashed; good set-dressing meshes |
| LaneTallFlats.cpp:66 | `BuildTallFlatsUpstairs` | stair, landings, guards all solid |

### 1.8 Component-based objects (not in the funnel)

| Where | Object | Swap |
|---|---|---|
| DoorActor.cpp:16-26 | leaf 90x210x4, hinge pivot, leaf along +X, centre at 45; handles X78 Z105 | hide `Leaf` but keep it as collision; add mesh child of `Pivot` |
| VendorCart.cpp:51-56 | `AmCartBounds` is the only collision; 6 cubes | one mesh |
| TrafficVehicles.cpp:46, :68, :84, :168 | bus, tram x2 cars, taxi, auto, rickshaw; root box `R72PBody`; forward +X; all parts NoCollision; `SetNight` lamps | one mesh per kind, keep the root box and lamp hooks |

## 2. Collision classes

| Class | Colours | Response | Visible |
|---|---|---|---|
| World | 8 `Wall*`, Asphalt, Footpath, Ground | BlockAll, QueryOnly | yes: **visual and collision are the same box** |
| Prop | PropBlock | Pawn, Camera, Visibility | no |
| Boundary | Barrier | Pawn only | no |
| None | the other 48 | NoCollision | yes |

- Prop and Boundary boxes need no change: replace the visible boxes beside them.
- World boxes need a split, because hiding the wall removes nothing but its picture only if the collision instance stays.
- `BlockingBoxes()` holds only Prop and Barrier. Emitting wall collision as PropBlock would break exact-count tests.
- Decorative but reachable today: balcony slabs, awnings, chhajjas, AC units, signs. The player passes through them. Keep that unless the owner decides otherwise.

## 3. How a semantic call becomes a mesh (proposal)

### 3.1 API

```cpp
struct FLaneMeshPiece { FName Piece; FTransform At; ELaneColour Tint; };   // plain data, safe off-thread
void FLaneBlocks::Piece(FName Id, const FTransform& At, ELaneColour Tint); // second list beside Instances[]
struct FLanePieceScope { FLanePieceScope(FLaneBlocks&, FName, const FTransform&, ELaneColour); }; // tags boxes until destroyed
```

- Inside a scope, `Box`, `Tilted` and `Wire` tag each visible instance with the scope index. Collision and logging do not change.
- `Commit` resolves each Id **on the game thread**. Found: one ISM `Mesh_<Id>`, NoCollision, and the tagged None-colour boxes are skipped. Missing: boxes draw as today. So art can land piece by piece.
- A tagged World-colour box goes to a new hidden bucket with the same World response instead of being skipped.
- Tint: per-instance custom data, not one MID per colour, or component counts multiply.

### 3.2 Which call takes a scope

One line at the top of: `AddWindow`, `AddBalcony`, `NsWindow`, `NsBalcony`, `AddTree`, `NsTree`, `AddTaxi`, `AddScooter`, `AddHandcart`, `AddPole`, `NsLampPost`, `NsPowerPole`, `NsBench`, `NsBusStop`, `NsAuto`, `NsRickshaw`, `NsTeaStall`, `NsVendorStall`. Split into sub-scopes: `AddRoof`/`NsRoof` (tank, stair room, aerial), `NsGroundShutterShop`, `NsGroundHouse`, each `Furnish*`. Table-driven rooms need an object column first.

### 3.3 Transform rule

Mesh axes: +Y into the wall, -Y toward the street, +Z up. With s = sign((U x V).Z): mesh X = s*U, mesh Y = V.

| Frame | s | Effect |
|---|---|---|
| lane +Y side; west closing hall (LaneX0) | +1 | mesh +X = +U |
| lane -Y side; east closing hall (LaneX1) | -1 | mesh +X = -U; symmetric pieces fine, handed pieces need a swapped variant |
| every `NsFaceFrame` | +1 | rotation only |
| `BuildStrip` along X | Sign | -Y strips are mirrored |

Do not use negative scale by default: it flips winding and splits instancing batches.

### 3.4 Walls and ground

Keep boxes as collision. For the picture either (a) keep the scaled cube with a **world-aligned** material (cube UVs stretch with scale), good for second rows and skyline, or (b) place modular wall panels for the 21 lane and 78 street full-detail buildings. Bay pitch is W/floor(W/230) or W/floor(W/260), so it varies per building: panels must stretch or use a filler strip.

## 4. Mesh-kit vocabulary

Pivot: wall pieces at bottom centre on the V = 0 plane, facing -Y; floor pieces at footprint centre on the floor; doors at the hinge. Counts: L = lane, N = neighbourhood, S = back rows.

| Piece id | W x D x H | Pivot | Instances | Emitter |
|---|---|---|---|---|
| window_frame_a | 140 x 45 x 151 (opening 120x135) | wall, sill line at Z+75 | L 204 + N 333 + flank 4 [calc] | `AddWindow`, `NsWindow` |
| window_shutter_leaf | 36 x 5 x 135 | hinge edge | L 292 + N 224 leaves [calc] | same |
| window_shutter_closed | 116 x 5 x 135 | wall | N 107 [calc] | `NsWindow` Mode 2 |
| window_far (cheap) | 120 x 5 x 135 | wall | N 783 + S 418 [calc] | `NsMediumBlock`, `BuildMedium` |
| window_strip_far | 160 x 2 x 120 | wall | S 527 [calc] | `BuildLow` |
| balcony_a (slab, rail, door) | 176 x 100 x 233 (Z-14..219) | wall at floor level | L 56 + N 57 [calc] | `AddBalcony`, `NsBalcony` |
| balcony_pot, balcony_washing | 36x36x76; 100x2x80 | floor; rail | L 27; L 16 pairs [calc]; N not counted | same |
| ac_unit_window | 60 x 34 x 45 | wall | L 22 + N 40 [calc] | upper floors |
| roof_tank_stand | 130 x 130 x 160 | floor | L 28 + N 204 + S 43 [calc] | `AddRoof`, `NsRoof` |
| roof_stair_room | 280 x 260 x 247 | floor | L 8 + N 24 [calc] | same, keep W box |
| roof_aerial | 70 x 4 x 260 | floor | L 12 + N 34 [calc] | same |
| parapet_coping | 100 module x 14 x 100 | wall | 209 roofs [calc] | same, keep W box |
| cornice, floor_band | 100 module, 22x14; 12x5 | wall | per facade | `BuildFull`, `NsUpperFloors` |
| shutter_shop_front | stretch x 235 high | wall | N 46 [calc] | `NsGroundShutterShop` |
| signboard + text | stretch x 44 | wall | ~62 lettered [log] | `NsSignboard`; TextRender or atlas |
| blade_sign | 62 x 5 x 47 | wall | N 10 [calc] | same |
| door_double_house | 110 x 16 x 223 + step | wall | N 32 [calc] | `NsGroundHouse` |
| window_barred | 124 x 9 x 123 | wall | N 32 [calc] | `NsGroundHouse` |
| door_leaf_wood | 90 x 4 x 210 | hinge | per door actor | `DoorActor` |
| kit_shop_front, threshold | 124 x 42 step, canopy, lamp | wall | 15 catalogue lots | `KfBuildFront` |
| stall_front (shelf, counter, awning) | bay about 220-330 x 165 x 270 | wall | at most 8, on market_stalls_a/b and corner_stalls | `KsAddStall` |
| awning_striped | stretch x reach 110-165 | wall | stalls, stationery, tea shop, 2 shops | several |
| tree_street_a | canopy 240, trunk 26, h 560 | floor | L 4 + N (absent count) | `AddTree`, `NsTree` |
| tree_park | canopy 380, trunk 60, h 640 | floor | per tile | `MakeCityTile` |
| pole_power, pole_tram | 28 x 28 x 900 | floor | L 7 + N | `AddPole`, `NsPowerPole` |
| lamp_post | 600 high, 90 arm | floor, arm -Y | N | `NsLampPost` |
| wire_segment | cylinder, 100 long | end | L ~410 cubes | `SaggingWire` |
| bus_shelter | 300 x 160 x 262 | floor | 2 | `NsBusStop` |
| bench_street, notice_board | L x 42 x 88 | floor | club 4 + 1 | `NsBench`, `NsNoticeBoard` |
| tea_stall, vendor_stall | 500 x 400 pitch | floor | 1 + 1 | Stalls |
| taxi, scooter, handcart | 435x165x155; 183x69x113; 240x104x92 | floor, +X forward | 1, 2, 1 | LaneProps |
| auto, rickshaw | 264x124x132; 334x92x148 | floor | 2, 2 | `NsAuto`, `NsRickshaw` |
| traffic bus, tram_car, taxi, auto, rickshaw | from `LengthCm`/`WidthCm`; h 290, 290, 160, 190, 190 | floor, +X | live | `APWTrafficVehicle` |
| home furniture | section 1.6 | floor centre | 1 each (chair 2, fan 2, light 6) | `Furnish*` |
| city_building_face | 484 wide floor bay; 336 awning; 230 shutter | wall | per street face | `MakeCityTile` |

Interior kit ids already in the core (`asset.lane.furniture.` prefix; the list may not be complete): bench_hall, stool_wood, table_wood, carrom_board, chair_wood, papers, cupboard_steel, water_pot, stage_dais, curtain_stage, lectern, notice_board, display_table, counter_shop, bed_frame, shelf_wall, rack_steel, table_weigh, bin_grain, sack_stack, carton_stack, rack_tools, bench_work, table_finishing, bolts_cloth, bin_offcut, desk_packing, trunk_wood. The same id is used at more than one size (shelf_wall 100 and 150 long), so meshes scale to Footprint x (H1-H0).

## 5. Counts today

| Scene | Instances | Components | Source |
|---|---|---|---|
| Lane | 9292 (another run 9476) | 60 (61) | [log] |
| Neighbourhood streets | 20649 | 55 | [log]; 151 lots (78 full, 73 medium [calc]), 3 walls, 62 signs |
| School campus | 897 | 37 | [log], older build: the current test demands > 1000 |
| Awakening floor | 220 | 17 | [log] |
| City tile | absent | up to 25 colours each, up to 49 tiles = 1225 worst case | [src] |

Windows and balconies account for roughly 2.4k lane cubes (window 6-8, balcony 14-18 each) and about 3.7k street cubes; one mesh each removes most of them [calc].

## 6. What pins the geometry

| Test | Pins | Effect |
|---|---|---|
| LaneInteriorKitTests:77-90, LaneKitFrontagesTests:288-300, ShopFurnitureTests:207,412-420, LaneStairTests:278 | **exact count** and exact size of `BlockingBoxes()` | never add or drop a Prop or Barrier box |
| LaneKitFrontagesTests:408 | a refused frontage emits 0 | same |
| LaneKitStallsFaceTests:53-62 | stall adds counter + crates only, 120 cm route | awning mesh must be NoCollision |
| CareInteriorTests:107, FurnitureTests:331, HomeLayoutTestSupport:92, TeaShopTests:389, LaneEndInteriorsTests:142,252, LaneKitDoorsTests:103, the NPC `*BindingsTests` and `ResidentsR5/R6` | clearances against `BlockingBoxes()` | same |
| NeighbourhoodStreetsTests:66-81, :93, :109, :119, :133 | colour log: Asphalt, Footpath, Concrete, Chrome at points; >= 3 TrimLight zebra bars <= 1.6 high; PropBlock counters; >= 4 walls; >= 3 posts per stop | keep logging original boxes even when a mesh draws |
| NeighbourhoodStreetsTests:138-139 | > 100 lots, SignCount >= 40 | keep SignCount if text becomes TextRender |
| NeighbourhoodStreetsTests:144-178 (owner WIP) | Asphalt top exactly NsGround through the city opening | same |
| NeighbourhoodStreetsTests:189-207; StreetsRouteTests:74; StreetsTestSupport:47-71 | alley stops, 10 + 9 fronts, `SolidAt` by colour | keep colours in the log |
| SchoolCampusTests:283-295 | sum of ALL ISM instances on the blocks actor == `Spawned.Instances`, > 1000, > 10 components | mesh instances must be counted in `OutInstances`, or put on another actor |
| SchoolCampusWalkTests:71-103 | every Pawn-blocking ISM instance, by mesh bounds | mesh ISMs must be NoCollision; hidden World bucket is still found |
| CareInteriorTests:238; wall colours in fixtures | hash to WallButter | do not reorder the enum |
| CrowdTests:122, AwakeningFloorTests:219-220 | CubeInstanceCount > 0; GateTeal/GateViolet | separate systems |
| LaneBlocks.cpp:91 | static_assert table rows == ColourCount | a new bucket needs a row; keep Barrier last |

No test pins `Lane_<Colour>` component names. Saves are not tied to geometry directly, but `Pb2StandingCentre` (BlockTestGameMode.cpp:44) re-traces ECC_Pawn on load, so changed collision can move a saved player; `PlacePlayerAtOpeningHome` (:112) hard-codes the home and care frames.

## 7. Gaps in this map

- `asset.lane.*` resolver, mesh registry, any world mesh in `Content/`: **absent** (Content holds only `UIResources`). `Docs/ASSET_PIPELINE.md` is a plan; its line 3 says nothing is implemented. It also says real art waits for M9, which the owner's new direction contradicts: the document needs updating.
- Not counted: street trees, lamps and poles; balcony options in the neighbourhood; per-tile city instances; school pieces (another report).
- Budgets for realistic meshes (triangles, draw calls): absent, nothing measured.
