# School campus, tutorial (Awakening) floor, tower examination spaces

Read from live code on branch `integrate/ui-phase1-lane-week` (uncommitted work included). Read only: nothing was built or run.
Paths are relative to `Source/PerfectWorld/Private/` unless stated. Units are centimetres. "Inferred" marks a conclusion not directly stated by code.

## 0. Headlines

1. **The tower has no space at all.** It is one Slate panel (`UI/SPWExaminationPanel`). "Combat" is a label suffix on one of nine routes plus a method flag; two of its three beats then show one extra text button.
2. **No Awakening situation is combat-capable.** The core, the text and the tests treat it as non-violent ("You do not have to fight", "nothing here can hurt you"). A tutorial fight needs new core rules and content, not only art.
3. **Both spaces are pure-data layouts first** (`FScBuilt`, `FAwFloorLayout`), committed as instanced engine cubes. Swap visuals at the commit step; keep the layout as the collision and coordinate authority.
4. **All static collision is `QueryOnly`.** Pawn movement and traces work; ragdolls, physics props and simulated debris would fall through the floor.
5. The awakening room has an unused **12 x 20 m west half**, clear of every driver path. It is the natural place for a fight.

Shared datum: `ScGroundZ = -185` (`PerfectWorldSchoolCampus.h:41`). Player capsule radius 34, half height 82.5, eye 155, walk 140, run 400, step 45, jump speed 420, boom 300 (120..600) (`Public/PerfectWorldPlayerCharacter.h:30-40`).

## 1. School campus

### 1.1 Build path

| Step | Where | Notes |
|---|---|---|
| Extents (frozen) | `Source/PerfectWorldCore/Private/NeighbourhoodPlan.cpp:193-197`, nodes `:210-211` | the authority; nothing is typed twice |
| Read plan | `PerfectWorldSchoolCampus.cpp:51` `ScReadCampus` | `bValid` needs gate on Site.Y0 and doors on Teaching.Y0 |
| Build data | `:147` `ScBuildCampus` -> Grounds, Gate, Block, Office, Classroom | emits named `FScPart{Id, Colour, Box}` |
| Box helper | `PerfectWorldSchoolCampusParts.h:12` `ScBox`, `:29` `ScProp`, `:51` `ScWallAlongX` | every box is recorded by Id |
| Commit | `:223` `Blocks.Commit` -> `PerfectWorldLaneBlocks.cpp` | one ISM of `/Engine/BasicShapes/Cube` per colour, `BasicShapeMaterial` tinted |
| Spawn | `:191` `SpawnSchoolCampus`, called at `PerfectWorldKolkataLane.cpp:319` | register, board, seat, signs, lights |

**Collision is chosen by colour**, not by part (`ScBlocksPlayer`, `:91`): eight wall colours, Asphalt, Footpath, Ground block everything; `PropBlock` is invisible collision; everything else has none. Recolouring a wall silently removes its collision.
Tilted boxes and wires (stair flights, fan blades, centre circle, goal stays) go straight to `Blocks` and have **no part record**.

### 1.2 Outdoor spaces (world XY)

| Space | Extent | Size | Contents |
|---|---|---|---|
| Site | X 5000..12000, Y 4850..11500 | 70 x 66.5 m | boundary wall 30 thick, 250 high, cap, plinth, piers (`CampusGate.cpp:14`) |
| Gate | centre (6500, 4850) | 400 opening, 285 clear | pillars 100 x 60 x 330, lintel, board 588 x 100, stepped arch, lamps, two folded leaves 200 wide (always open) |
| Guard booth | X 6900..7200, Y 4920..5140 | 300 x 220 x 250 | solid, not enterable (`:122`) |
| Register stand | (6750, 5000) | 64 x 52 x 107 | `APWSchoolGateActor`; interaction point Z -78 |
| Timetable board | X 5550..6050, face Y 4836 | 500 x 170 | on the road side; `APWSchoolBoardActor` |
| Forecourt | X 5500..11500, Y 4850..6050 | 60 x 12 m | assembly markings, dais, flag, terminal |
| Dais | X 8900..9700, Y 5730..6040 | 800 x 310 x 30 | lectern 60 x 40 x 90 |
| Flag post | (7100, 5700) | plinth 200 sq x 40, pole to 740 | flag 150 x 120 |
| Verandah | X 5500..8000, Y 6150..6500 | 25 x 3.5 m, 3 decks | five pillars 40 sq at X 5750, 6250, 6750, 7250, 7750 (Y 6175) + end column |
| Teaching block | X 5500..8000, Y 6500..11000 | 25 x 45 m, 3 x 360 | **only two ground rooms are hollow**; storeys 2-3 are one solid box `block.upper_mass` (`CampusBlock.cpp:66`); the ground storey behind Y 7600 is unmodelled void |
| Playground | X 8300..11700, Y 6500..11000 | 34 x 45 m | pitch 2700 x 3800, two goals 500 x 244, two benches, kerbs |
| Water tap | (8200, 7400) | trough 200 x 50 x 40 | three taps, standpipe to 105 |
| Trees | six | trunk 30 sq, 320..360 high, crown 300 | `ScTree`, `SchoolCampus.cpp:137` |

### 1.3 Enterable rooms

| Room | Interior | Clear height | Door |
|---|---|---|---|
| Office (`CampusOffice.cpp:82`) | X 6030..7000, Y 6530..7500 = 970 x 970 | 330 | 130 x 230 at X 6500 |
| Classroom (`CampusRoom.cpp:204`) | X 7030..7970, Y 6530..7570 = 940 x 1040 | 330 | 130 x 230 at X 7500 |

There is no other enterable room: no laboratory, library, staffroom, stairs, hall or toilet. Neither doorway has a door actor; each leaf is a fixed decoration folded back (`SchoolCampus.h:32`).

| Office item | Size (w x d x h) | Place |
|---|---|---|
| High counter / low counter | 280 x 60 x 96 / 290 x 60 x 76 | Y 6900..6960; X 6120..6400 / 6640..6930; 240 gap |
| Two staff desks, chairs | 140 x 70 x 76; chair 40 x 40 x 90 | desks at X 6210, 6790, Y 7130 |
| Two almirahs | 90 x 48.5 x 180 | north wall |
| Waiting bench, notice board | 42 x 170 x 90; 230 x 90 | west wall |
| Two fans, two window panels | fan about 150 span | windows are opaque lit panels, not openings |

| Classroom item | Size (w x d x h) | Place |
|---|---|---|
| 20 double desks | 100 x 45 x 76 | 5 rows, Y 6600 + 150n; X 7200, 7340, 7560, 7700; 120 centre aisle |
| 20 attached benches | 96 x 28 x 44 | 10 south of each desk |
| Teacher's table, chair | 280 x 70 x 78; 44 x 45 x 92 | table Y 7380 |
| Blackboard | 700 x 156, frame 712 x 172, chalk tray | north wall |
| Cupboard | about 70 x 135 x 180 | north-east corner |
| Clock, three posters, two tubes, four fans, books, bell, chalk box | clock 30; posters 100..120 x 70..80; tube 120 | |
| Player's seat | point (7500, 6870, -95) | **stands in the aisle, not on a bench** (`SchoolCampus.cpp:259`) |

Both rooms are lined by `ScLineRoom` (`CampusRoom.cpp:155`): tile floor skin 1 cm, green dado to 100, plaster above, white ceiling.

## 2. Awakening floor

### 2.1 Frame

`AwSiteFromCampus` (`PerfectWorldAwakeningLayoutCommon.cpp:164`): origin **(10000, 6850, -4185)**, 40 m under the playground. World = origin + local. Room local X -1400..1400, Y 0..3800, height 520 (28 x 38 x 5.2 m), walls 30 thick, sealed; there is no door.

### 2.2 Entry and exit (always a teleport)

| Step | Code |
|---|---|
| Terminal on the forecourt: stand (7300, 5870), kiosk front (7300, 5960), body 140 x 50 x 110 | `AwakeningLayoutShell.cpp:135` |
| `HandlePad(Enter)` -> `TryEnter`: after the grant it opens the countdown panel instead; otherwise `Bridge->CanEnter`, `Enter` | `AwakeningFloorSession.cpp:63` |
| Transfer: fade 0.35 s, hold 0.10, fade 0.35; reduced motion: 1.2 s announced hold, then a cut | `AwakeningCatalogue.cpp:207`, `AwakeningFloor.cpp:247` |
| `DoEnterMove`: occupied, spawn six people, reset incomplete movers, place at local (0, 260) facing +Y | `FloorSession.cpp:103` |
| `Place` teleports, zeroes velocity, **re-anchors fall recovery** (otherwise the 3000 cm fall rule sends the player home) | `AwakeningFloor.cpp:217` |
| Return pad local (350, 260) -> `TryLeave` -> `Bridge->Leave`; refused while the core session is still open | `FloorSession.cpp:136` |
| Loading a save inside the room re-enters it through `P313ResumeAt`, which tests `Layout.Bounds` every tick | `FloorSession.cpp:122` |

### 2.3 Stations (local coordinates; stands at X 300)

| | 1 Stalled crossing | 2 Shifting corridor | 3 Shared delivery |
|---|---|---|---|
| Bay base Y / stand Y | 700 / 820 | 1650 / 1770 | 2600 / 2720 |
| Person | Mira (1060, 1060) | Ishan (1000, 2050) | Tara (720, 3020) |
| Fixed geometry | hazard strip X 700..940, Y 760..1400 (painted; **no real gap**), soft barriers both sides | two walls X 650..1250 at Y 1900..1930 and 2170..2200, 220 high; corridor 240 wide; strip X 1205..1265, Y 1660..1900 | desk 120 x 80 x 80 at (1150, 3020); marker area X 860..940, Y 3160..3280 |
| Primary mover | platform 240 x 150 x 12, Y 1060 <-> 1320 | wall 30 x 240 x 220, Y 2050 <-> 1780, cycles every 7 s | crates 200 x 80 x 70, (800, 2850) -> (985, 3020) |
| Secondary mover | route light 20 x 20 x 110, rises from the floor | barrier 20 x 140 x 140, three poses | marker 24 x 24 x 140, flickers |
| Console | 240 x 60 x 126 at Y 1400 | same at Y 2350 | same at Y 3300 |
| Choices | help, observe, wait | protect, brace, lead | coordinate, check, decline |
| **Combat-capable** | **no** | **no** | **no** ("decline confrontation" refuses an argument) |

Sources: `AwakeningLayoutStations.cpp:142,167,194`; choices `AwakeningCatalogue.cpp:26-84`.
Every station also has six pads (42 cm plates on a 95 cm arc at -75..75 degrees): three choices, Withdraw, Advance, Reset. A choice is one press; the core decides, then a mover changes pose. A hazard only triggers a polite reset (`TickHazards`, `AwakeningFloor.cpp:396`, 0.2 s poll).
Safe area: X -1400..-700, Y 150..1350, teacher at (-1100, 950), two classmates, table 200 x 60 x 70, stand (-950, 400), soft posts with no collision.

The core state is only a completed prefix 0..3 plus a recovery flag. The header says no failure state exists (`Source/PerfectWorldCore/Public/TutorialDungeon.h:50`). There is no health, enemy, damage or hit data.

## 3. Tower examination

### 3.1 Walkable space: absent

No tower actor, layout, map or light was found. `PerfectWorldExaminationLive.cpp` builds text rows and `UI/SPWExaminationPanel.cpp` draws them. The panel opens over wherever the pawn stands, from the school presenter (`PerfectWorldSchoolPresenterExamination.cpp:11`) or the pause menu (`UI/SPWPauseMenuExamination.cpp:9`). The drivers expect it to open by itself on examination morning, 2 February 2043 06:00.

Screens (`PerfectWorldExaminationBridge.h:10`): Decision (Sit / Defer / Decline) -> Routes -> Beat -> Result.

### 3.2 What a combat route does today

| Step | Behaviour | Code |
|---|---|---|
| Route list | `tower.route.encounter` (floor 1) appears twice, the second with "(combat method)" | `ExaminationLive.cpp:135-139` |
| Only route with `AllowsCombat` | "Read tells and reach shelter by evasion or engagement"; own method is Endurance | core `Private/Tower.cpp:26` |
| Choices | combat-only choices are hidden unless `run.Method == Combat` | core `TowerSession.cpp:215`, refusal `:153` |
| Beats | 3 beats; combat choices exist only in beats 1 and 2 | `Data/Content/tower_scenario/p2.encounter.json`, `p2.encounter_p404.json` |
| Beat 3 | common judgment; combat is forbidden by the content validator | `TowerScenarioContent.cpp:140` |
| Button | "label, N mission minutes, N strain"; a press submits the whole beat | `ExaminationLive.cpp:112-120` |
| Cost | a combat success costs 0 strain; a mistake costs 4; strain above reserve is defeat (ejection) | `TowerRunnerContent.cpp` `P405Adapt`; `TowerSession.cpp` Choose |
| Reserve | base 4, up to +4 preparation, +2 composure | `TowerSession.h:46` |
| Score | combat and endurance share one ceiling | `Tower.h:39`, validated in `TowerScenarioContent.cpp:263-276` |

The opponents already written are **machines, not people**:
- `p2.encounter`: ridge sentinel on basalt narrows; strike the shoulder latch after its sweep. Then twin sentinels on a wind-gap bridge; parry the baton. Then a closing shutter and a tired runner.
- `p2.encounter_p404`: resonator pylon on a wet laterite weir, three-bell cycle, 3 s safe trough; strike the pawl ring. Then paired pylons on a spillway; deflect the coupling rod. Then an iron floodgate.

These texts are ready-made fight specifications: telegraph, safe window, weak point, two phases, rescue.

## 4. Lighting

| Space | Lights | Code |
|---|---|---|
| Outdoors | sun pitch -15, yaw 30, sky atmosphere, real-time sky light, height fog 0.012 | `PerfectWorldBlockTestGameMode.cpp:216-260` |
| Verandah | two unshadowed points, 700 lm, radius 650 | `CampusBlock.cpp:114` |
| Gate | one unshadowed point, 1400 lm, radius 900 | `CampusGate.cpp:113` |
| Office | one shadowed point, 900 lm, radius 650 | `CampusOffice.cpp:74` |
| Classroom | three shadowed points, 900 lm, radius 700 | `CampusRoom.cpp:143` |
| Awakening room | seven at Z 440: 2500 lm, radius 900, cool; two over the safe area at Z 400: 2000 lm, radius 700, warm; **all unshadowed** | `LayoutShell.cpp:106`, `AwakeningSpawn.cpp:16` |
| Tower | none (no space) | |

`Config/DefaultEngine.ini` sets `r.DynamicGlobalIlluminationMethod=0`, `r.ReflectionMethod=0`, `r.RayTracing=False`, so there is no Lumen. No post-process volume or exposure setting was found by search in the module.
Inferred: with no global illumination, sky light is likely to leak into the sealed underground room, and fog applies there too. Tubes, teal strips and "lit" windows are plain coloured boxes that emit nothing. The room's west half beyond Y 2000 receives almost no point light.

## 5. Where a fight can happen

### 5.1 Awakening room

| Candidate (local) | Size | Verdict |
|---|---|---|
| **West hall, X -1350..-150, Y 1600..3600** | 12 x 20 m, 5.2 m high | **Best.** Holds only grid lines. Clear of the safe area, pads (west edge about X 187) and the X 300 walking aisle |
| Any bay, X 400..1390 | about 10 x 9.5 m | Poor: consoles, movers, hazards and a classmate |
| Station 2 corridor | 240 wide | Too narrow for a 300 boom and two capsules |

Needed: arena floor marking, four to six solid cover pieces (100 high low cover, 220 high pillars), a soft visual boundary, an enemy spawn, four or more lights, a trigger volume and a retreat line to the safe area. Keep an entry gap on the east side.
Add it as a fourth, optional thing. Making it a fourth *situation* would break `SituationCount`, `TutorialSituationCount`, saves and most floor tests.
**Rules conflict to settle first:** the tutorial promises no injury and no failure. A fight there must be a supervised practice drone with a reset and no wound, or the text, tests and design documents must change.

### 5.2 Tower

A new space is required. Suggested shape, from the authored text (dimensions are proposals, not existing data):

| Part | Suggested size | Beat |
|---|---|---|
| Entry platform | 600 x 600 | after route choice |
| Causeway / narrows with one opponent | 1200 x 2000, parapet 100 high, buttress niches every 500 | 1 |
| Bridge / spillway with a pair | 1200 x 1600, 17.5 cm steps, dividing pier | 2 |
| Shelter with shutter 300 x 260 and lever | 800 x 800 | 3 |

Placement: another sealed room in the same pattern. Keep it at least 1000 clear of the awakening room, whose outer box is world X 8570..11430, Y 6820..10680, Z -4225..-3635. Reuse the `Place`, `StartTransfer` and `P313ResumeAt` patterns. Two differences: the player can enter **from anywhere**, so store the return point; and `P407UAtSchool` (`PerfectWorldExaminationFollowup.cpp:8`) needs the pawn within 300 of ground Z, so follow-ups are unavailable until the player is returned.

### 5.3 Combat to rules seam

The fight must end by submitting **one existing `ChoiceId` per beat** through `IWorld::Submit` (`ExaminationLive.cpp:146`), with the current runner nonce and beat:
- win -> the combat choice (`opt.unseat_pawl_ring`, then `opt.deflect_coupled_arm`; the older scenario has its own ids);
- loss or bad timing -> the mistake choice, which costs 4 strain;
- slipping past -> the endurance choice.

Choose by `P405CombatOnly` in the core catalogue; the view given to the UI does **not** expose that flag, so add a read-only field to `TowerSessionView::Choice` or a lookup. Saves replay choice ids, so hits and health must stay outside them.

## 6. What must stay fixed

### 6.1 Coordinates used by drivers

| Path or point | Used by |
|---|---|
| Plan route home -> gate node (6500, 4850) | every school scenario (`AcceptanceSchoolR7Steps.cpp:414`) |
| (6500, 5000) -> (6500, 5400) -> (7300, 5400) -> (7300, 5870) | `awakening_round9` and all examination scenarios (`AcceptanceAwakening.cpp:162-167`) |
| Sign-in stand (6640, 5000), board stand (5800, 4685) | `AcceptanceSchoolR7.cpp`, `AcceptanceSchool.cpp:122` |
| Seat route (6500, 5850) -> (6500, 6350) -> (7500, 6350) -> (7500, 6460) -> (7500, 6560) -> (7500, 6800) | `ScClassroomSeatRoute`, `SchoolCampus.cpp:78`; four driver files |
| Office inside (6500, 6750); classroom front (7500, 7300); (8200, 6250) -> playground centre (10000, 8750) | `school_round7` |
| Pupil waiting bays X 7600..7840, from Y 5350, step 80; lane X 8100 | core `AmbientCrowd.cpp` `P315StudentBay` |
| Local (300, 260), (300, 820), (300, 1770), (300, 2720), (300, 400), (350, 190) | `AcceptanceAwakening.cpp:37-62` |
| Arrival within 20 of local (0, 260); return within 40 of the terminal stand | same, `:201`, `:121` |

Arrival tolerances are 20 to 60. Realistic props must keep a 34 radius capsule clear along these lines.

### 6.2 Actors and tags drivers find

`ScBlocksActorTag` ("school.nabapara.campus_blocks"), `AwBlocksActorTag`, `APWSchoolGateActor`, `APWSchoolBoardActor`, `APWSchoolSeatActor`, `APWAwakeningFloorActor`, `APWAwakeningPadActor` (by id: `pad.entry`, `pad.return`, `pad.sN.*`), `APWAwakeningMoverActor` (pose and `IsMoving` are read after each choice), `SPWExaminationPanel` (through `P406Trigger*`).
Interaction needs 200 reach, or 100 regardless of facing, plus line of sight on Visibility (`Public/PerfectWorldInteractionComponent.h:23-32`). A detailed mesh that blocks Visibility in front of a pad breaks the prompt.

## 7. Tests that pin geometry

| Test | Pins |
|---|---|
| `Tests/NeighbourhoodPlanTests.cpp:119-125` (portable) | site, forecourt, block, playground, three storeys, 400 gate |
| `PerfectWorldSchoolCampusTests.cpp:42` PlanExtents | the same, plus door X 6500 / 7500 |
| `:79` Components | exact wall, pillar, lintel (285), deck and block boxes **by part id**; 20 desks, 40 seats, 4 fans, 5 pillars, 5 assembly columns, 20+ Bengali runs, 3 taps |
| `:264` Spawn | `Instances > 1000`, `Components > 10`, **every built box is an ISM instance on the blocks actor** |
| `PerfectWorldSchoolCampusWalkTests.cpp:234` Reachability | 17 free standing points; block interior, stair tower and booth **must stay unreachable** |
| `:316` SeatRoute | capsule-clear route with the spawned campus, the awakening floor and 27 pupils; the old diagonal must still hit the pillar at X 7250. Reads component collision **bounding boxes** |
| `PerfectWorldAwakeningFloorTests.cpp:83` LayoutAuthoredPositions | stands, consoles, pad arc, six people (three safe), soft barriers `Visual`, all parts inside the room |
| `:202` AssetCoverage | every part uses one of 14 `arch.gatekit.*` ids, and every id is used |
| `:244` CampusSite | terminal place; floor more than 3000 below ground, under the site |
| `PerfectWorldAwakeningFloorWorldTests.cpp:73` Spawn | `Instances == Parts.Num()`, 20 pads, 6 movers, 0 people before entry |
| `PerfectWorldAwakeningFloorMotionTests.cpp` | glide, reduced-motion jump, fade or cut |
| `PerfectWorldExaminationPanelTests.cpp`; `Tests/Tower*`, `Exam*`, `WorldExam*`, `WorldSaveExam*` | panel and rules, no geometry |

Two traps: a unit test that counts cube instances fails as soon as real meshes replace them, unless the cubes stay as hidden collision. And the walk test treats any blocking component as its full bounding box, so one large campus mesh with complex collision reads as a solid block.

## 8. Meshes and materials needed

Dimensions are the authored boxes (w x d x h).

**School, structure:** wall module 30 thick x 330 and 360 high; door frame 130 x 230 with a wooden leaf; window 200 x 130 with three bars, sill at 100; east window 140 x 130; pillar 40 x 40 x 330 per storey, base 48 x 48 x 30; deck slab 30 with 100 parapet; roof parapet 70; stair-tower glazing 180 wide x about 950; grille door 120 x 200; boundary wall 250 with cap and pier; gate pillar 100 x 60 x 330; gate leaf 200 x 205; signboard 588 x 100 with real Bengali lettering; booth 300 x 220 x 250; water tank 190 x 190 x 140.
**School, furniture:** double desk with bench 100 x 83 x 76 (20); teacher's table 280 x 70 x 78; chair 44 x 45 x 92; blackboard 712 x 172; cupboard 70 x 135 x 180; almirah 90 x 50 x 180 (2); counters 280 x 60 x 96 and 290 x 60 x 76; staff desk 140 x 70 x 76 (2); waiting bench 170 x 42 x 90; notice boards 230 x 90 and 500 x 170; ceiling fan 150 span, 46 drop (6); tube 120; clock 30; posters; register stand 64 x 52 x 107.
**School, grounds:** flag post 740 with cloth flag 150 x 120; dais 800 x 310 x 30; lectern 60 x 40 x 90; goal 500 x 120 x 244; field bench 50 x 180 x 85; tap trough 200 x 50 x 40; neem trees about 550 tall, 300 crown (6); painted-line decals.
**Awakening:** floor panel tileable at 200; wall panel 520 high; ceiling panel; light strip 12; barrier post 6 x 6 x 90 and rail; console 248 x 68 x 126; pad 42 x 42 x 6 in eight distinct shapes; platform 240 x 150 x 12; sliding wall 30 x 240 x 220; corridor wall 600 x 30 x 220; barrier 20 x 140 x 140; crates 200 x 80 x 70; marker 24 x 24 x 140; desk 128 x 88 x 86; kiosk 156 x 56 x 122.
**Tower and fight (new):** sentinel, resonator pylon with sweep arm and pawl ring, coupling rod, basalt and laterite kits, parapet, bridge, spillway steps, floodgate shutter, ratchet lever, practice drone, cover blocks.
**Materials:** cream and butter limewash with damp staining; green oil-paint dado; plaster; cement and terrazzo floor; red oxide; worn wood; painted steel; chalkboard; barred glass; packed earth; footpath concrete; leaf and bark; emissive gate teal `#2FD1C4` and violet `#8A4FE0`; dark matt composite panel; hazard stripe; wet laterite; basalt.

Asset records exist for only a few of these, including `Data/Assets/arch/school/gate_main.json` (400 x 220), `gate_pillar.json` (60 x 60 x 280, **not** the built 100 x 60 x 330) and `prop/furniture/desk_school_bench.json`, `almirah_steel.json`. A search for `Data/Assets`, `AssetRegistry` or `AssetResolver` in the game module's source found nothing, so no runtime link from id to mesh was seen.

## 9. Recommended order

1. Keep `ScBuildCampus` and `AwBuildLayout` unchanged as the hidden collision and test authority.
2. Add a visual layer beside each commit call: part-id prefix or `AssetId` -> static mesh, fitted to the box; hide the cube when a mesh loads, keep it when none does.
3. Start with the classroom and the awakening room: both are closed and well covered by tests.
4. Give `APWAwakeningMoverActor` a mesh by `Spec.AssetId` (`AwakeningMover.cpp:22`); keep the box for collision. Add emissive materials and shadowed lights.
5. Build the tower encounter as a new layout with the bridge seam in 5.3. Keep the panel as the fallback: the drivers and players who do not fight need it.
6. Add the tutorial practice arena only after the owner decides the no-injury question.

## 10. Not checked

Line-by-line contents of `PerfectWorldAcceptanceExamSittings.cpp`, `PerfectWorldAwakeningHud`, the result and countdown bridges, and the portable tower tests. Nothing here was run, and sky-light leak and darkness in the west hall are inferences from code.
