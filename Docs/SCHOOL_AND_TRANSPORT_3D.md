# School and transport in realistic 3D

**Design, 2026-12-29. Nothing here is built in Unreal.** It covers the owner's request of that day: "proper classroom. transportation metro trams buses all 3d properly with realistc", and the place where students "can practice virtual duneon in school".

**Whose word is it**

| Mark | Meaning |
|---|---|
| **[O]** | The owner's decision |
| **[P]** | My proposal; it holds until the owner changes it |
| **[Q]** | An open question, listed in section 13 |
| **[M]** | Measured today from the project's map file, kit files or code |
| **[S]** | From a published source, listed in section 14 |
| **[C]** | Calculated from the numbers around it |
| **[E]** | An estimate that nobody has checked |

Sizes are in metres unless a coordinate is given in the game's centimetres. Art follows `Tools/Art/KIT_RULES.md`. Rules stay in the portable core, collision never comes from art, and stable IDs do not change. **The order of building across all four documents, and the owner's decisions, are in `STORY_POWERS_ORDERS.md`.**

---

## 1. In short

1. **The classroom is nearer than it looks.** A room of 9.4 x 10.4 m with 20 double desks, which is 40 places, already exists in the game as boxes. Realistic desks, blackboard, table, door, window and fan are already modelled in Blender. What is missing is the room itself (walls, floor, ceiling as finished art), a smart board, seated pupils, and a player who really sits down.
2. **The school has only two rooms you can enter.** The rest of the 25 x 45 m building is empty or solid. This plan fills the ground floor with a laboratory, library, staff room, toilets, a second classroom and a **practice-dungeon hall 24.4 x 12.4 x 6.9 m**, without moving the outside walls, the two present rooms or any route the tests use.
3. **The tram and the buses are already modelled with interiors.** The metro is not modelled at all: no train, no station. That is the largest gap.
4. **No vehicle can be ridden today.** Traffic is drawn on four short lanes in Nabapara.
5. **Real routes are in our own downloaded map file, but the pipeline throws them away.** One new pipeline step brings them back.
6. **First ride: tram T7** from Nabapara past Bagbazar to the Howrah Bridge stop. All 4.55 km of its mapped track is connected [M]. Then the metro from Shyambazar to Esplanade: seven stations, 5.12 km, all underground [M].
7. **You ride for real or you skip.** Look out of the window, stand, change seat, get off early, or press one button and arrive. Both cost the same game time and the same fare.
8. **Build first:** the classroom room set, the metro car with its interior, and the underground platform set (section 9.1).

---

## 2. What exists today

### 2.1 School

| Thing | State | Where |
|---|---|---|
| Site 70 x 66.5 m, gate, forecourt, playground | Playable, boxes | `PerfectWorldSchoolCampus*.cpp` |
| Classroom 9.4 x 10.4 x 3.3 m, 20 double desks, 40 seats, 4 fans | Playable, boxes. The player's "seat" is a point standing in the aisle | `PerfectWorldSchoolCampusRoom.cpp` |
| Office 9.7 x 9.7 m | Playable, boxes | `PerfectWorldSchoolCampusOffice.cpp` |
| Laboratory, library, staff room, corridor, stairs, hall, toilets | **None.** Behind the two rooms the ground floor is an unmodelled void; floors 2 and 3 are one solid box | `PerfectWorldSchoolCampusBlock.cpp` |
| Lessons | Rules, timetable, 45-minute periods, four kinds of lesson, at most two played by hand a day. Shown as a panel, not acted in the room | `SchoolSessions.h`, `Data/Content/bell_schedule`, `structure` |
| Physics practical in `nhss.science_lab` | In the Science timetable, period 6, with no room to go to | `bell_schedule.nabapara_xi_science.json` |
| Furniture, doors, window, gate, boards, fan | About 30 pieces written in Blender (`kit_school.py`, `kit_school_b.py`). In the game's art list. **I found no exported files on disk**, so they must be rebuilt from the scripts [M] | `Tools/Art/blender` |
| Awakening room pieces: floor, wall and ceiling panels, light strip, console, kiosk, eight pads, moving parts | Written (`kit_hall.py`) | same |
| Awakening room | 28 x 38 x 5.2 m, sealed, under the playground, reached by a fade | `PerfectWorldAwakeningLayout*.cpp` |

### 2.2 Transport

| Thing | Blender model | Size (m) | Triangles [M] | Inside? |
|---|---|---|---:|---|
| Tram, two bodies, separate turning bogies, gangway, pole | `kit.transit.tram_*` | 17.37 x 2.13 | 100,190 front, 91,104 rear | **Yes**, benches, fans, straps, cab |
| City bus | `kit.transit.city_bus` | 12.0 x 2.6 x 3.12 | 132,133 | **Yes**, two doors |
| Minibus | `kit.transit.minibus` | 7.2 x 2.26 x 2.86 | 126,311 | **Yes**, one door |
| Tram track, curves, points, overhead wire | `kit.transit.track_*`, `wire_*` | 1.435 gauge | 14,600 to 107,000 a piece | - |
| Stop shelter | `kit.transit.stop_shelter` | 5.0 x 1.8 x 2.7 | 64,048 | - |
| Yellow taxi | `kit.vehicle.taxi_*` | 4.35 x 1.65 x 1.55 | scripts exist, no export found | Yes |
| Auto | `kit.vehicle.auto_rickshaw_*` | 2.64 x 1.24 x 1.70 | scripts exist, no export found | Not checked |
| Ferry, pontoon, gangway, waiting shed | `kit.riverside.*` | ferry 20 x 5.7 | 120,144 ferry | Cabin and deck |
| **Metro train, station, gates** | **None** | - | - | - |
| **Suburban train, platform, foot bridge** | **None** | - | - | - |
| Traffic code | Four lanes, at most 12 vehicles, five kinds. No doors, passengers, route or ride | Tram drawn 11.0 x 2.4, bus 9.0 x 2.5 | boxes | No |

Two things to fix early: the game's tram is **11.0 m** long while the realistic one is **17.37 m**, and its bus is **9.0 m** against **12.0 m**. Stops, gaps and turning room must use the real sizes. The transit pieces are also not yet in the game's art list (`PerfectWorldArtCatalogue.cpp`) [M].

The Blender pictures I opened of the tram and bus show convincing outsides and full interiors. The tram interior is too dark at midday; it needs light from the open windows and its own lamps.

### 2.3 Map data

Read today from the private clip of the 2026-01-01 map file and its source [M]:

| Layer | In the map | In our released extract | In the packed tiles |
|---|---|---|---|
| Metro stations | 55 in the full rectangle: 22 underground, 33 elevated | Points **without names** | Same |
| Metro entrances | 60 | Points without names | Same |
| Tram stops | 40 | Points without names | Same |
| Tram track | 72.8 km in four separate nets of 35.0, 15.7, 12.7 and 9.4 km, plus three fragments | Lines | Lines |
| Bus stops | 460 | Points without names | Same |
| Railway stations and halts | 68 stations and 7 halts | Points without names | Same |
| Ferry landings | 26 | Points without names | Same |
| Route records (which way each line runs, in order) | 10 metro, 15 tram, 11 train, 88 bus, each with at least one mapped stop in the rectangle | **Dropped** | **Absent** |

**So the real routes exist, but the pipeline does not carry them.** `clip.py` keeps no route records and `strip.py` writes every stop without its name. Work order ST-1 adds a `transit.py` step.

---

## 3. The school building

### 3.1 Ground-floor plan [P]

The outside of the block stays X 5500..8000, Y 6500..11000. The front classroom and office, both doors and every existing walking line stay exactly where they are. New rooms use the void behind them. Walls are 30 cm. By the corrected compass the front of the school faces north; the words below say "front" and "back" to avoid the old labels.

```
 front verandah and forecourt (Y 6150-6500)
+-----------+--------------------+--------------------+
| STAIR HALL|  OFFICE (exists)   | CLASSROOM (exists) |   Y 6530-7570
+-----------+--------------------+--------------------+
|              CROSS CORRIDOR 2.4 m                   |   Y 7600-7840
+--------------------+--------+-----------------------+
| STAFF ROOM         |        | SCIENCE LAB           |
| 10.4 x 6.5         |  MAIN  | 10.4 x 7.2            |
+--------------------+CORRIDOR+-----------------------+
| TOILETS 10.4 x 4.2 |  3.0 m | LIBRARY               |
+--------------------+        | 10.4 x 10.8           |
| CLASSROOM 2        |        |                       |
| 10.4 x 7.0         |        |                       |
+--------------------+--------+-----------------------+
|     PRACTICE-DUNGEON HALL 24.4 x 12.4, 6.9 high     |   Y 9730-10970
+-----------------------------------------------------+
```

| Room | X, Y (cm) | Size | Area | Clear height | Holds |
|---|---|---|---:|---:|---|
| Stair hall | 5530..6000, 6530..7570 | 4.7 x 10.4 | 49 m² | open to floor 1 | Stair 3.1 wide, passage 1.6 beside it |
| Office (exists) | 6030..7000, 6530..7500 | 9.7 x 9.7 | 94 | 3.3 | 2 staff, 4 waiting |
| Classroom 1 (exists) | 7030..7970, 6530..7570 | 9.4 x 10.4 | 98 | 3.3 | 40 pupils |
| Cross corridor | 5530..7970, 7600..7840 | 24.4 x 2.4 | 59 | 3.3 | window at each end |
| Main corridor | 6600..6900, 7870..9700 | 3.0 x 18.3 | 55 | 3.3 | lockers, notice boards |
| Staff room | 5530..6570, 7870..8520 | 10.4 x 6.5 | 68 | 3.3 | 10 desks |
| Toilets | 5530..6570, 8550..8970 | 10.4 x 4.2 | 44 | 3.3 | girls, boys, one wheelchair room |
| Classroom 2 | 5530..6570, 9000..9700 | 10.4 x 7.0 | 73 | 3.3 | 40 pupils |
| Science laboratory | 6930..7970, 7870..8590 | 10.4 x 7.2 | 75 | 3.3 | groups of 20, 5 benches |
| Library | 6930..7970, 8620..9700 | 10.4 x 10.8 | 112 | 3.3 | 32 readers |
| Practice hall | 5530..7970, 9730..10970 | 24.4 x 12.4 | 303 | 6.9 | a class of 40: 8 on the floor in two lanes, 32 watching. Two ways out |

**Against real norms:** Indian school norms ask for about 8 x 6 m a classroom and 1 m² a pupil, 9 x 6 m a laboratory and 14 x 8 m (112 m²) a library [S]. Every room meets them.

Every new room except the corridor's middle has windows in an outer wall. The cross corridor is reached through the stair hall, by the passage beside the stair. The stair is 24 risers of 15 cm in two flights of 12 with 30 cm treads: 3.6 m, which is the real storey height, in 3.3 m of run a flight plus landings, so it fits the 10.4 m hall [C].

**What this changes in tests, on purpose:** `PerfectWorldSchoolCampusWalkTests` says the block interior and stair tower must be unreachable. The rooms and those tests change in one commit. `block.upper_mass` becomes the same outer shape with walls and floors inside, so the building looks the same from outside. The hall takes the space of the ground and first floors at the back.

**Upstairs, later [P]:** floor 1 gets the Commerce and Humanities home rooms over the office and classroom, a computer room and a window looking down into the practice hall. Nothing in the hall depends on it. Floor 2 stays closed. A lift beside the stair comes with floor 1, not after it.

### 3.2 The classroom, in detail

**Layout for 40.** Five rows of four double desks, 1.0 m wide, centre aisle 1.2 m, rows 1.5 m apart. This is what is already built. Two pupils a desk. Classroom 2 uses the same spacing turned a quarter: its board is on a 7.0 m wall and the rows run down the 10.4 m length.

| Item | Real size | State |
|---|---|---|
| Double desk with bench | 1.00 x 0.83, top at 0.76, bench at 0.44 | modelled |
| Blackboard | 7.12 x 1.72 with chalk tray | modelled |
| **Smart board** | screen 1.90 x 1.07 (86 inch), on a rail in front of the blackboard; slides to either end, parks at the window side | **new** |
| Teacher's table and chair, cupboard, clock, bell, bin | as listed in the kit | modelled |
| Dais under the board | 7.2 x 1.4 x 0.15, with a ramped end | **new** |
| Window with bars and wooden shutters | 2.0 x 1.3, sill at 1.0 | modelled; **real openings needed**, they are painted panels now |
| Ceiling fan | 1.5 span, turning | modelled |
| Tube light | 1.2 | **new** |
| Bags, bottles, tiffin boxes, umbrellas, open exercise books | - | bags exist as data; **new small set** |
| Pupils | 39 around the player: 11 full, 28 simple | seated, writing, turning, raising a hand, whispering |

**What makes it feel like a Kolkata classroom:** cream wall over a green painted dado to 1.0 m, worn cement floor, chalk dust in the sun, carved desk tops (in two of them, among the names, somebody has scratched a mark that is also on the record board), two mended benches, a fan that ticks, a wet umbrella row in the monsoon, a wall magazine made by the pupils. Bengali first, English second on all signs. No religious picture, real map brand or real board's crest.

**2042 without losing the place [P]:** the smart board, a sensor over the door and slim tablets in a charging cupboard are new. The desks, shutters and chalk are thirty years old. That mix is the look of the whole school.

### 3.3 The other rooms

| Room | Contents, with sizes |
|---|---|
| **Laboratory** | 5 island benches 2.4 x 1.2 x 0.90, each for four; 20 stools at 0.65; wall bench 9 m with 3 sinks; balances, meters, burner points, clamp stands; fume cupboard 1.5 x 0.8 x 2.4; glass-front cupboards; eyewash, extinguisher, first-aid box; a **crystal bench** for safe awakening-science practicals: lamp, prism, coil, resonance fork |
| **Library** | 10 cases 0.9 x 0.45 x 2.1, two deep; 8 tables 1.8 x 0.9 for four; issue desk 2.4 x 0.7; newspaper stand; ladder; two carrels for quiet reading; a globe; no real book covers |
| **Staff room** | 10 desks 1.2 x 0.6, long tea table, pigeon-holes, key board, timetable board, kettle corner. Pupils knock and wait at the door unless called |
| **Corridor** | 3.0 clear; bag hooks, lockers 0.3 x 0.45 x 1.8, notice boards, water filter, class name plates, fire bell, tactile floor line |
| **Toilets** | Cubicles 0.9 x 1.5, wheelchair room 2.0 x 2.2, basins at 0.80 and 0.60. Clean and ordinary. No camera or scene is ever placed there |

### 3.4 The practice-dungeon hall

**Its job [O]:** students practise a virtual dungeon before they awaken at 18. `STORY_AND_AWAKENING.md` section 3 owns what happens inside: ten practice floors with ten bosses, six padded weapons and six tools, teams of four, the first session on the opening morning, and for this class Monday 08:30 to 09:15 and Thursday 16:00 to 16:45. **A whole class of 40 fits one session:** two lanes, a team in each, five rounds of about seven minutes. This document supplies the place. The hall stands at the back of the teaching block, beside the school court.

**The real room.** 24.4 x 12.4 x 6.9 m, two storeys high, at the back of the ground floor.

| Part | Size | What it does |
|---|---|---|
| Clear floor | 20.0 x 12.0 | 240 tiles of 1.0 m that can rise up to 1.2 m, light up and lock. Used whole, or as two lanes of 10 x 12 with a line of raised tiles between them; four students in each |
| Control bay | 4.0 x 12.0 at one end, behind a 2.4 m clear screen | Coach's desk, stop button, printer, rack for the six padded weapons and six tools, vests and headsets, water, first aid, a bench for 12 with room for wheelchairs |
| Viewing platform | over the control bay, floor at 2.7, two rows of 10 seats, its own stair 1.2 wide inside the hall | Classmates watch, call out and learn. It needs nothing from the closed upper floor. The best places for wheelchairs are below, beside the coach |
| **Record board** | 3.0 x 2.0 on the side wall, bottom at 1.6, seen from the floor, the bay and the platform | The highest floor of the five leading nations in raised figures, and above them **fourteen brass strips**: the lowest lit, with our mark and our number; thirteen lit with marks and no number. A strip can creep upward and all thirteen can dim. **The wall behind it is hollow: a knock comes from there, and the player can knock back** (a small touch point beside the board at 1.2 m, a sound and a tremble of dust, no text). Two states of light, no text a player must read from afar. In the first slice it hangs in the free half of the awakening room |
| Walls | dark matt panels of the existing `kit.hall` set, two courses | Become horizon, wall or fog |
| Doors | two: the double door 1.8 x 2.3 to the main corridor, and a fire door 1.2 x 2.1 in the outer wall at the other end, on to the court | Shut during a run; always open from inside. **The second door is part of the first build, not a later repair** |

**How a run looks [P].** Vests are buckled and headsets go on. The lamps go out from front to back. The floor drops a hand's width with one deep hum. Tiles climb into kerbs, walls and a stair while the picture grows over them, first as white lines, then slate, then dust and low red light. The far wall is suddenly two hundred metres away. The first opponent steps out **with weight**: dust, floor tremor, sound behind you. When the teacher calls stop, everything freezes, turns to white lines and folds back into the floor, and the hall is a school hall again. This should be the most exciting room in the building.

**How it works in the engine.** The hall and the dungeon are two places. The run starts in the hall, and at the moment of full darkness the player is moved with the existing 0.35 s fade into a sealed practice room of the same floor shape, which then opens out larger than the hall. `Place`, `StartTransfer` and `P313ResumeAt` already do this for the awakening room. Classmates on the platform stay visible as a window in the sky for the first five seconds, then vanish.

**Until the hall exists,** the free half of the awakening room (12 x 20 m, clear of every test path) hosts the first practice run. **That is what the first slice uses,** so the opening ten minutes do not wait for ST-9.

**Hall Day** (the story's match against two other schools) needs more than 32 watchers. The run is shown on a large screen in the court, where the whole school can stand [P].

**Everybody has something to do [P].** Fighter, spotter who calls the tells, medic who restarts a fallen friend, controller at the desk who chooses the next room, or watcher. A student who never fights can still pass the period with full marks.

### 3.5 Light and sound

| Place | Light | Sound |
|---|---|---|
| Classroom, day | Sun through barred windows as the main light; Lumen bounce; tubes on in haze or rain. Target 300 lux on desks [E] | Fan tick, chalk, benches, distant traffic, a class next door reciting |
| Classroom, storm | Grey light, six cool tubes, lightning | Rain on the sunshade drowns the back rows; teacher speaks louder |
| Corridor | Bright ends, darker middle | Steps and voices with a hard echo, bell from both ends |
| Library | Table lamps, high sun | Close and quiet; pages, one creaking chair |
| Laboratory | White, even | Water, glass, burner |
| Practice hall, idle | Six high lamps, daylight from high windows | Large and empty |
| Practice hall, running | Only the dungeon's own light | Deep hum, floor clacks, then the dungeon's sound |

At most two shadowed lamps a room. Sun gives the rest. There is no audio file in the project yet, so the first bells, steps, chalk and fan are generated in code, as the realism plan already says.

### 3.6 How a lesson is played in the room

The rules do not change: 45-minute periods, four lesson kinds, at most two hand-played a day, and "attend using established routine" when a topic is mastered. What changes is that it happens **in the room**.

1. **Arrive.** Bell. Walk to any free place in your class. Sit: the camera goes down to a seated eye height of 1.20 m and you can look round freely. Standing up is always possible.
2. **Opening, about 40 real seconds.** The teacher writes the question on the blackboard; the smart board shows the thing itself (a tank filling, a tram fare table, a sonnet, a cracked coil). Heads turn, somebody whispers a wrong answer.
3. **Your turn, 3 to 6 real minutes**, shown with real objects:

| Lesson kind (exists) | In the room |
|---|---|
| Model a system | Drag quantities on your tablet; the smart board runs your model in front of the class |
| Construct an explanation | Paper slips on the desk: claim, evidence, limit. You stand and say it, or hand it in |
| Investigate a fault | At the laboratory bench or with the teacher's fan regulator: pick a test, see a real result |
| Coordinate a group | The front bench turns round. Four faces, four pieces of information, one sheet |

4. **Result.** The teacher answers what you did, not a score. Marks and learning are the existing rules' output.
5. **Leave** by the door, with someone who wants to talk about it.

**Awakening-science periods** use the same four kinds with the crystal bench and the smart board: energy, resonance, safe limits. They prepare for all classes in `CLASSES_AND_STATUS`; no student has a power before Awakening Day.

**Text safety:** everything on a board is also available as large text on a panel. Nobody must read small chalk in 3D.

---

## 4. The transport network

### 4.1 Names and look [P]

The city is real; operators are invented. Line letters and names below are proposals and need a name check.

| Mode | Operator name | Colours | Marker |
|---|---|---|---|
| Metro | **Dheu Metro** ("wave") | Pearl grey body, brick-red doors, cream line above the windows | White wave in a brick-red square |
| Tram | **Ghanti Tram** ("bell") | Teal below, cream above, orange band: the existing kit colours | Bell shape |
| City bus | **Pothik Bus** ("traveller") | Petrol blue, off-white, amber sweep: existing kit colours | Arrow |
| Minibus | Private owners' association | Maroon, cream, green: existing kit colours | Hand-painted number |
| Ferry | **Kheya Ferry** ("crossing") | Cream with a teal line: existing kit colours | Boat |
| Suburban rail | **Purba Local** ("eastern local") | Dark green lower body, warm grey, yellow front | Two rails |

**Teal is only paint here.** Teal *light* is reserved for Gates and an amber band of light on the skyline for the Tower (`ENDLESS_TOWER.md` 2.2). The tram and ferry are already painted teal and stay so; nothing on them glows teal. The only new thing in teal is the larger ferry, in the same colours. `KOLKATA_CITY_PLAN.md` 6.2 says teal is used nowhere else in the city; its wording must follow if the owner agrees.

No real operator name, logo, livery, advert or train design is copied. Route numbers are ours: the bus along a mapped street route may be called 7B, never the real number.

Station names are a question [Q1]: many real metro stations are named after real people. Recommended: use the area name instead, for example "Shyambazar", "Girish Park" and "Esplanade" stay, and stations named after persons take their neighbourhood's name.

### 4.2 Lines to open first

Distances are along mapped track where marked [M]. Ride times are [C] from the stated speeds.

| # | Line | Stops, in order | Length | Ride |
|--:|---|---|---:|---:|
| 1 | **Tram T7** | Nabapara, Bag Bazar Depot, Bag Bazar, Sobha Bazar, Nimtala, Barabazar, Howrah Bridge | 4,554 m from the depot [M] + about 0.7 km of invented join [E] | 25 min |
| 2 | **Metro Line A**, central part | Shyambazar, Shobhabazar, Girish Park, Mahatma Gandhi Road, Central, Chandni Chowk, Esplanade | 5,121 m [M] | 9 min |
| 3 | **Bus 7B** | Nabapara, over the Chitpur bridge, Jatindra Mohan and Chittaranjan Avenues, Esplanade | whole mapped route 11.9 km [M]; Nabapara is on its northern half | about 30 min [E] |
| 4 | **Ferry K1** | Bagbazar, Shobhabazar, Ahiritola, Howrah | 3,281 m straight [M] | 20 min |
| 5 | **Riverside rail** | Tala, Sovabazar Ahiritola, Barra Bazar, BBD Bagh, Eden Gardens, Prinsep Ghat | 8,210 m [M] | 16 min |
| 6 | **Metro Line A**, north: comes out of the tunnel after Belgachia, elevated at Dum Dum | Shyambazar, Belgachia, Dum Dum | 3,652 m [M] | 6 min |
| 7 | **Metro Line B**, under the river | Howrah Maidan, Howrah, Mahakaran, Esplanade, Sealdah | about 5.8 km: 2,891 m of track to Mahakaran [M], then 2,904 m in straight lines, because my track search found no joined path there | 10 min |

Times use: tram 14 km/h between stops and 25 s a stop; metro 43 km/h average between stations and 25 s a stop; ferry 12 km/h and 2 min a landing; rail 35 km/h and 30 s a stop. The published metro average is 40 km/h with an 80 km/h top speed [S].

**Why T7 first.** The map's nearest tram track passes 364 m from the middle of Nabapara [M]. The model with an interior exists. It runs in the street, so the owner sees the city moving from the first day. The game's tram already carries the sign "T7 NABAPARA". Line 1 and most of 2 to 5 lie inside the already packed river core.

**Honest notes on the map:**
- The tram track from Shyambazar to Esplanade is **broken in the map**: the northern net ends 1,051 m short of Esplanade [M]. That is a real present-day route [S], so a hand-made join is needed before it can open. T7 has no such gap.
- In 2026 only two tram routes really run and the future of trams is before a court [S]. In our 2042 they came back. That is a story choice [Q2].
- Metro stations nearest to Nabapara are Shyambazar at 1.0 km and Belgachia at 1.8 km, in a straight line [M]. The Bagbazar ferry landing is 0.9 km away, Tala rail station 1.0 km. The nearest railway track is about 70 m from the provisional centre of Nabapara [M], so trains will be heard, and the parcel must respect it.
- The bus route's street line passes 122 m from the centre of Nabapara [M]. Only 5 or 6 mapped stops lie within 25 m of its path, so stops are **placed by rule**: mapped ones first, then gaps filled every 350 to 600 m at crossings, never on a bridge.

### 4.3 Hours, frequency and fares [P]

| Mode | First and last | Rush | Day | Evening |
|---|---|---|---|---|
| Metro | 06:30 to 22:45, close to today's hours [S] | 4 min | 7 | 10 |
| Tram | 05:30 to 22:00 | 10 | 15 | 20 |
| City bus | 05:00 to 23:00 | 6 | 10 | 15 |
| Minibus | 06:00 to 21:30 | 5 | 9 | 15 |
| Ferry | 06:00 to 20:30, none in storm or dense fog | 12 | 20 | 30 |
| Suburban rail | 04:30 to 23:30 | 15 | 30 | 40 |
| Auto | 06:00 to 22:00, leaves when four are in | - | - | - |
| Taxi | all night | - | - | - |

| Fare in rupees | Cash | Student |
|---|---:|---:|
| Tram, any distance | 7 | 4 |
| Bus zone A / B | 8 / 12 | 4 / 6 |
| Minibus | 10 | 10 |
| Metro up to 3 / 7 / 12 km and above | 10 / 15 / 25 | half |
| Ferry | 8 | 4 |
| Suburban rail | 8 to 15 | half |
| Shared auto | 12 | 12 |
| Taxi | 60, then 18 a km | - |
| **Monthly student pass**, bus and tram | - | **110** |

The bus fare of 8 and the pass of 110 are already written in the game's lesson "The new student fares at the bus stand", so the city and the classroom agree. The starting wallet and the weekly allowance are 120 rupees each. Fares can never strand anyone: with no money, the conductor or the station clerk gives a stamped "pay later" slip once a day, without shame and without interest.

**The clock.** Free walking runs one game minute a real second. A real-time tram ride of 25 minutes would then cost 25 game hours. So a ride is a **scene**: the world clock stops, and the timetable cost is charged as each stop is reached. Light outside moves from the departure time to the arrival time during the ride, so the sun and the street lamps stay right. This is the existing time contract and the city plan's rule "charges once".

---

## 5. Riding, step by step

The same six steps for every mode, so it is learnt once.

| Step | What the player does | What happens |
|---|---|---|
| 1. Find | Walk to a stop, or tap it on the map | Board shows line, next two departures, fare, crowding and arrival time **before** any payment |
| 2. Pay | Metro and rail: tap a card at the gate. Bus and tram: the conductor comes to you. Ferry: counter. Auto, taxi: say where | Paid once; receipt kept in the phone |
| 3. Wait | Sit, look, talk to someone, or press Wait | Wait jumps to the arrival; the vehicle is heard first |
| 4. Board | Walk in through an open door | Doors have a chime and a light. Nobody is ever caught |
| 5. Ride | Sit, stand and hold, move along, look out, open the shutter, talk, read, give up a seat, ring the bell | The city moves outside |
| 6. Leave | Walk out at any stop, or press Arrive at any time | A short fade, the same time and the same fare |

**Per mode**

| Mode | What makes it itself |
|---|---|
| **Metro** | Stairs down from the hot street into cool air; bag scan table; gates; tiled hall; wind from the tunnel **before** the headlamp; doors; tunnel lamps passing; your own reflection in the black window; elevated part bursts into daylight above the roofs |
| **Tram** | Step up 0.40 m from the road; wooden benches along the walls; bell by a foot pedal; slats rattle; the bodies bend on curves; sparks at the pole on a wet night; slow enough to read shop signs |
| **City bus** | Low, quiet, electric; two doors; front for getting off; standing room; amber next-stop sign |
| **Minibus** | Conductor leaning out calling stops; tight seats; hard corners; original music from a small speaker |
| **Auto** | Three behind, one beside the driver; open sides; fixed route; rain sheet rolled down |
| **Taxi** | Any address on an open street; window down; driver talks or does not, as you choose |
| **Ferry** | Pontoon that moves with the tide, gangway angle changes; deck rail; horn; Howrah Bridge grows overhead; river mist at dawn |
| **Suburban train** | Open doorways, benches, vendors with trays between stations, hands on the overhead rail; gates and bells at road crossings. The player rides inside, never hanging from a door |

**Crowding.** Four levels from line, hour and stop: quiet, seats taken, standing, packed. It decides who is drawn and whether a seat is free. At packed, the next one is always offered with its waiting time. Passengers keep a hand's space from the player and step aside; there is no pushing, no touching and no pickpocket scene. Reserved seats for elderly, disabled and pregnant passengers, and a women's section, are ordinary parts of the vehicle. Giving up a seat is noticed by people, never scored on screen.

**Things that happen on the way [P].** About one ride in six has a small event, never blocking, and never the same one twice in a season: a classmate two rows ahead, an exam rumour, a power dip that leaves the tunnel dark for ten seconds, a tram held by a procession of schoolchildren, **once, the bell of the T7 answered from nowhere, by the same two strokes**, a Gate alert that sends the bus the long way round, crew in gear going to a Gate tower, and after awakening, people who recognise you from the news, or from a licence badge if you wear one. Nobody can see a status window. The view itself is the main event: Gate towers over the roofs are on the T7, ferry and elevated-metro lines.

**The Tower.** The Tower document asks for a stop at its Landing, provisionally beyond New Town. No station in the map can be promised there, so it gets its own bus line first (**ST-13, the Tower Bus**, from Nabapara by Shyambazar to the Landing) and, if its plot allows, a short invented metro branch in the overlay later [Q3]. The ride is quoted and paid like any other. It is not part of the fixed time price of a floor, and both are shown together before leaving home.

---

## 6. Stations and stops to build

### 6.1 Underground station (Shyambazar type)

| Part | Size | Basis |
|---|---|---|
| Street entrance | 5 x 7, roof at 3.2, stair 2.4 wide, one lift box 2.2 x 2.4 | position from the map: 35 entrances in the river core [M]; size [E] |
| Hall below the street | floor 6.0 under the road, 40 x 16 x 3.4 clear | [E] |
| Gates | 6 lanes of 0.55 and one wide lane of 0.95 | [E] |
| Platform | 180 x 9.0, edge 1.10 above the rail, clear height 4.2 | train is 156 m [S]. No published platform length was found; one mapped line-A station outline at Baranagar measures 193 x 17.6 m [M] |
| Platform level | 12 under the road, 20 for map layer -2 | [E]; Howrah station is 34 m deep [S] |
| Tracks | 1.676 m gauge on Line A, 1.435 on Line B | map and [S] |
| Tunnel | round, 5.2 inside, rings of 1.2 | [E] |
| Edge doors | Line B only, 1.5 high glass or full height | reported for Line B [S] |

Look: original tile murals of river, loom, kite and number patterns, one theme a station. Drums, boats, bridges and mathematics are free to use. No portraits of real people, no copied real mural, no religious picture.

### 6.2 Elevated station (Dum Dum or Baranagar type)

Deck about 10 m above the road on single piers every 25 m, side platforms 180 x 5 m, curved roof with open sides, hall under the track, stairs, escalator and lift. All [E] except positions. From the platform you see the skyline and Gate towers: it is the best free viewpoint in the city.

### 6.3 Stops, landings and halts

- **Tram and bus stop:** the existing shelter, a pole with line plate, a raised kerb 0.20 m high and 12 m long, tactile strip, bench, lamp. In narrow streets only a pole.
- **Bus stand in Nabapara:** four bays 14 x 3.5 m, ticket kiosk, tea stall, route board.
- **Ferry landing:** existing pontoon 18.0 x 6.3 m, gangway 20.5 m, waiting shed, added ticket window. The gangway moves with a tide of 2 to 5 m.
- **Local halt:** two platforms 270 x 5 x 0.84 m, foot bridge, open shed, ticket window, water tap. Many suburban trains are twelve coaches of 20.7 m, 249 m [C].

---

## 7. How riding works technically

### 7.1 Data and rules

| Part | Holds | Where it lives |
|---|---|---|
| `KolkataGeo/transit/` | Real lines, ordered stops, track shapes, entrances, licence note | **Open data under ODbL**, made by `Tools/Geo/transit.py` from the map |
| `Data/Content/transit_line/` | Our operator, line name, timetable, fare, vehicle, crowding, invented joins, keyed to the open stop IDs | Our own files; nothing invented is written into the open pack |
| `TransitPlan` (core, C++20) | Reads both; next departures, fare, cost in minutes, where a vehicle is at a time | Portable, tested without Unreal |
| `TransitRide` (core) | Waiting, Boarded, Riding, AtStop, Left; charges each stop once; quote before payment | Portable |
| `PerfectWorldTransit*` (Unreal) | Draws vehicles, moves the player with them, sound, boards | Presents only |

Stop IDs: `stop.kolkata.<mode>.<map node>`; line IDs: `line.kolkata.tram_t7`. They never change when a display name does. A vehicle's position is a function of line, departure number and time, so nothing about traffic has to be saved.

**Saves.** New optional fields: transit pass and "pay later" slip. A ride cannot be saved halfway. The game saves at the stop just before the fare is paid, so loading returns to that moment with nothing charged. An old save has none of these fields and loads as now. The present save schema is 14; 15 belongs to the timeline and Phase 6, so transport takes the next free number when its rules have passed their tests.

### 7.2 Moving the player

**The vehicle really moves through the real city.** The player is carried in the vehicle's own frame:

1. Each vehicle has a **deck map**: a walkable floor outline, steps, seats, standing places and door gaps in vehicle coordinates. It is data, tested in the core.
2. On crossing an open door the player's position changes from world to vehicle coordinates. Walking inside is solved on the deck map. **It does not use collision on a moving mesh**, which is the usual cause of jitter and of falling through.
3. Each frame the vehicle is placed first, then the player, then the camera.
4. On leaving, the exit point is checked against real ground collision. If the kerb is not ready, the doors wait. The player can never step into a hole.
5. The "fallen 30 m, take the player home" rule must be re-anchored while riding, as the awakening room already does.

The tram needs one extra rule: two deck maps joined at the gangway, because its bodies bend.

### 7.3 With the city streamer

| Case | What the streamer does |
|---|---|
| Bus, tram, taxi, ferry | Loads **along the known route**, 400 m ahead and 150 m to each side, in place of a circle. The streamer's test speed is 20 m/s (72 km/h); trams run at 6 to 8 and buses at up to 12, so there is room |
| Elevated metro and suburban rail | Speed in view is capped at 18 m/s. Beyond the rails only plain fronts and far blocks are needed, since nobody can step out |
| Underground metro | City tiles stop loading while the train is in the tunnel. The tunnel is a handful of repeated ring pieces along the mapped line. The next station and the street above it load during the ride |
| Tile not ready | The vehicle slows, up to 20 real seconds, as if held by a signal. If still not ready it fades to the stop. This is counted in tests; a ride should almost never need it |
| Arrive button | Fade, load the full circle at the stop, fade in |

**Holes in the ground.** Station entrances need an opening in the baked street mesh **and** in collision, under the stairs. The city work already has a mask file for landmarks (`KolkataGeo/overlays/landmark_masks.json`, in the city worktree); entrances use the same method in their own file.

**Traffic.** The present traffic rules know four lanes in Nabapara. The city's lane graph is Stage 4 work. Until then, a scheduled vehicle owns its lane and other traffic keeps clear of it, so T7 does not have to wait for city traffic.

### 7.4 Frame budget

Limits are the city plan's: 14 ms GPU, 11 ms game thread, 6.5 GB video memory, 1080p on the RTX 5060. The share for transport, all [E] until measured:

| Item | Budget |
|---|---|
| The player's vehicle, inside and out | 1.0 ms GPU; one mesh per car, Nanite, at most 18 materials |
| Other trams and buses in view | 6 full, 12 far versions, inside the plan's 40 moving vehicles |
| Passengers | 10 full, 24 simple in the player's car; seated far figures in other cars. Inside the plan's 12 full and 40 simple |
| Station | 25,000 instances, 40 meshes, 2 shadowed lamps, the rest emissive strips and unshadowed lamps |
| Classroom | 40 pupils: 11 full, 28 simple and the teacher full. 2 shadowed lamps |
| Practice hall | Hall and dungeon are never drawn together |
| Moving the ride frame | 0.3 ms game thread |
| Video memory for one mode at a time | 250 MB; metro art unloads above ground |

**Underground is cheaper than the street,** because no city is drawn. **Glass** is the risk: a full bus has two layers of it on both sides. Side windows use a thin, unlit-tint glass and only the nearest pane gets reflections.

**Lower setting:** no Lumen, fewer passengers, no glass reflections, tunnel lamps as light cards. Every ride must still work.

---

## 8. Graphics effects

The owner's fourteen effects (`Kolkata/GRAPHICS_TARGETS.md`) are all required [O].

| # | Effect | School | Transport |
|--:|---|---|---|
| 1 | Displacement | Plaster damage, floor cracks, brick wall outside | Tram setts, tactile paving, river steps |
| 2 | Clear coat | Varnished teacher's table, new lockers | Metro doors, bus, taxi and tram paint |
| 3 | Ambient occlusion | Under benches, shutters, shelf backs | Seats, steps, bogies, platform edge |
| 4 | HDRI sky | Reference for window light | Reference for elevated stations and river |
| 5 | Roughness map | Chalk smears, hand-worn desk edges | Polished handrails, wet platform, worn bench slats |
| 6 | Planar reflection | None | One place only: the river at one ferry landing. Metro floors and black windows use Lumen reflections |
| 7 | Particles | Chalk dust, laboratory steam, practice-hall sparks | Rain at doors, tram sparks, tunnel dust, exhaust, ferry wake |
| 8 | Volumetric fog | Sun shafts through shutters, dungeon opening | Headlamp in the tunnel, river mist, winter street |
| 9 | Depth of field | Talks with teacher and friends, reading | Talks on board, photo mode |
| 10 | Colour grading | Warm noon, green-grey storm, cold practice hall | Cool underground, sodium street, gold elevated evening |
| 11 | Procedural instancing | Desks, books, lockers, tiles | Track, sleepers, wire, tiles, tunnel rings, seats |
| 12 | PBR materials | All | All |
| 13 | Emissive lighting | Smart board, tubes, exit signs, hall floor lines | Line signs, saloon lamps, tunnel lamps, station boards |
| 14 | Motion blur | Thrown chalk, fast hits in practice | Wheels, passing tunnel lamps and poles. Off inside the vehicle and on text |

---

## 9. Models to build in Blender

Existing pieces are not repeated. Budgets follow `KIT_RULES.md`: furniture 3,000 to 20,000 triangles, large objects 10,000 to 60,000, vehicles 40,000 to 120,000 for each separate body. Columns: "fx" gives effect numbers from section 8.

### 9.1 The first three, and why

1. **`kit.schoolroom.*`, the classroom room set.** Every piece of furniture is ready and still stands in a box. This set turns the existing playable room into the "proper classroom" the owner asked for, and the same set builds every other school room.
2. **`kit.metro.car_*`, the metro car, outside and inside.** Everything else that rides has a model. The metro has none, and it is the one the owner named first.
3. **`kit.metro.platform_*`, the underground platform set.** The train needs somewhere to arrive. One 6 m bay repeated 30 times makes a complete station.

They can be made side by side by three people, since each is its own family file. **In the joint order of `STORY_POWERS_ORDERS.md` the practice mock-ups come between 1 and 2,** because they are the player's first fight, and the platform set becomes the fourth.

### 9.2 Ordered list

| Order | Piece | Size (m) | Source of size | Triangles | Main surfaces | fx |
|--:|---|---|---|---:|---|---|
| **1a** | `kit.schoolroom.wall_200` with dado, plain, window and door versions | 2.0 x 0.30 x 3.30 | game walls [M] | 2-6k each | cream limewash, green dado, plaster damage | 1,3,5,11,12 |
| 1b | `kit.schoolroom.floor_200`, `ceiling_200`, `beam_940` | 2.0 square; beam 9.4 x 0.3 x 0.3 | room span [M] | 1-3k | worn cement, white ceiling | 1,5,11 |
| 1c | `kit.schoolroom.smart_board` with rail | 2.05 x 1.25 x 0.09 | 86-inch 16:9 screen [C] | 9k | black glass, aluminium, emissive | 5,12,13 |
| 1d | `kit.schoolroom.dais_720`, `tube_light_120`, `switch_board` | 7.2 x 1.4 x 0.15; 1.2 | [E] | 1-4k | teak, painted steel, emissive | 5,13 |
| 1e | `kit.schoolroom.pupil_set`: bottle, tiffin box, open book, umbrella, tablet | real | [E] | 0.5-3k | steel, plastic, paper, cloth | 5,12 |
| **2a** | `kit.metro.car_end`: cab car, outside and inside | 19.5 x 2.74 x 3.65, floor 1.13 | published coach [S] | 120k | pearl paint, clear coat brick red, glass, vinyl | 2,3,5,12,13,14 |
| 2b | `kit.metro.car_middle` | same; 4 door pairs a side, 1.3 clear, long side benches | size [S], doors [E] | 110k | same | same |
| 2c | `kit.metro.door_leaf`, `bogie`, `gangway`, `pantry_step` for the driver's cab | leaf 0.70 x 1.95; wheelbase 2.2 | [E] | 2k, 18k, 6k, 1k | steel, rubber | 3,14 |
| **3a** | `kit.metro.platform_bay_600` island, with edge, tactile strip, column, ceiling | 6.0 x 9.0 x 4.2 | platform [E] | 25k | terrazzo, tile, granite edge | 1,3,5,11,12 |
| 3b | `kit.metro.track_bay_600`, third rail, trackside wall | 6.0 long, 1.676 gauge | gauge [S] | 14k | concrete, rust, polished rail | 3,5,11 |
| 3c | `kit.metro.tunnel_ring_600` straight and curve | 5.2 inside, 6.0 long | [E] | 8k | stained concrete, cable, lamp | 5,8,11,13 |
| 3d | `kit.metro.bench`, `sign_hanging`, `next_train_board`, `tile_mural_a..d` | bench 2.4; board 2.0 x 0.5; mural 6.0 x 2.4 | [E] | 2-15k | steel, tile, emissive | 5,12,13 |
| 4a | `kit.metro.stair_flight`, `escalator`, `lift_box`, `landing` | 2.4 wide; escalator 1.0 step; lift 2.2 x 2.4 | [E] | 10-50k | granite, steel, glass | 3,5,14 |
| 4b | `kit.metro.gate_lane`, `gate_wide`, `ticket_counter`, `card_machine`, `scan_table` | lanes 0.55 and 0.95 clear | [E] | 5-15k | steel, glass, emissive | 5,12,13 |
| 4c | `kit.metro.entrance_a`, `entrance_b` | 5 x 7 x 3.2 | position [M], size [E] | 40k | brick, steel, glass | 1,2,12,13 |
| 5a | `kit.schoollab.island_bench`, `stool`, `wall_bench`, `fume_cupboard`, `glass_cupboard` | section 3.3 | [E] | 5-20k | acid-stained teak, tile, steel, glass | 3,5,12 |
| 5b | `kit.schoollab.apparatus_a..h`, `crystal_bench` | bench tops 0.90 | [E] | 1-12k | glass, brass, coil, emissive | 5,7,13 |
| 6 | `kit.schoollib.bookcase`, `reading_table`, `issue_desk`, `ladder`, `book_row_a..f`, `globe` | section 3.3 | [E] | 3-20k | teak, cloth covers, brass | 3,5,11 |
| 7a | `kit.practice.floor_tile_100` with raising column | 1.0 x 1.0, lift 1.2 | hall plan [P] | 3k | dark composite, steel, emissive line | 7,11,13,14 |
| 7b | `kit.practice.control_desk`, `clear_screen`, `tool_rack`, `slip_printer`, `viewing_platform`, `fire_door`, `hall_wall_200x690` | screen 2.4 high | [P] | 5-25k | steel, glass, rubber, matt panel | 3,8,13 |
| 7c | `kit.practice.padded_*`, the story's list: long bamboo, short pair, board, practice hammer, throwing line, chalk launcher; and chalk line, wedge, lens lamp, hand bell, folding bridge, field dressing; vest and headset | bamboo 1.8, short stick 0.75, board 0.6 x 0.9 | [E] | 2-6k | canvas, cane, leather | 5,12 |
| 7d | `kit.practice.record_board` | 3.0 x 2.0 x 0.12, 14 strips 2.6 long | [P] | 8k | slate, brass, emissive | 13 |
| 8 | `kit.school.stair_flight_12`, `lift_small`, `toilet_set`, `locker`, `water_filter`, `staff_table` | 3.3 run, 1.8 rise, 1.45 wide | storey height [M] | 3-20k | cement, terrazzo, steel, ceramic | 1,3,5 |
| 9 | `kit.transit.stop_pole`, `boarding_kerb_300`, `route_board`, `ticket_kiosk` | pole 3.0; kerb 0.20 high | [E] | 1-15k | steel, enamel, concrete | 1,5,13 |
| 10a | `kit.railway.emu_end`, `emu_middle` with interior | 20.73 x 3.66, floor 1.20 | published coach [S] | 120k, 110k | painted steel, slatted benches | 3,5,12,14 |
| 10b | `kit.railway.platform_600`, `foot_bridge`, `canopy`, `track_600`, `mast_wire`, `crossing_gate` | platform 0.84 high; mast wire 5.5 | height range [S for Mumbai], rest [E] | 8-50k | brick, concrete, corrugated iron | 1,3,11,12 |
| 11 | `kit.metro.viaduct_span_2500`, `pier`, `platform_elevated_600`, `roof_600` | span 25; deck at 10 | [E] | 15-40k | concrete, steel, translucent roof | 5,10,11,12 |
| 12 | `kit.riverside.ferry_seats`, `ferry_large`, `ticket_window` | larger ferry 28 x 8 for 200 people | capacity [S], size [E] | 120k | gloss cream, teal, teak | 2,5,6,7 |
| 13 | `kit.vehicle.e_rickshaw`, second and third colours for auto and taxi | 2.8 x 1.0 x 1.8 | [E] | 60k | painted steel, vinyl | 2,12,14 |

New surfaces wanted, each a row in its family's JSON: `schoolroom_limewash`, `schoolroom_dado_green`, `schoolroom_floor_cement`, `metro_coat_pearl`, `metro_coat_brick`, `metro_terrazzo`, `metro_tile_white`, `metro_tile_glaze`, `metro_seat_vinyl`, `metro_tunnel_concrete`, `practice_panel_matt`, `practice_line_emissive`, `railway_coat_green`, `railway_brick_soot`. Chalkboard, worn steel, teak, glass and cream lining already exist.

**Vehicles need a second file with the art:** the deck map, seat points with facing and height, door gaps, step heights and lamp points, exported from the same script. Without it a beautiful car cannot be ridden. The existing tram, bus and minibus need this added; their scripts already hold the numbers.

---

## 10. Accessibility and comfort

- **Skip is always there**, for every wait, ride and lesson, at no extra cost.
- **Motion:** in the vehicle the camera takes 0 to 100% of the sway, default 30%. Reduced motion gives none, a fixed frame around the view, cuts for fades, and no motion blur. No head bob while carried.
- **Seeing:** announcements also as text; line letters, shapes and stop order, never colour alone; signs readable in a panel; high-contrast seat and door markers.
- **Hearing:** captions with direction for bell, door chime, conductor, horn and practice-hall warnings. Doors also flash.
- **Moving:** ramp or lift on every school route that is needed for play; wide gate; raised kerb; wheelchair place on metro, city bus and ferry. The old tram has steps, so its stop offers the parallel bus and says so before payment.
- **Flashing:** tunnel lamps pass at less than three flashes a second or are blended into a steady glow. The practice hall's start has a no-flash version.
- **Reading time:** boards wait for the reader; the game clock is stopped on a ride.
- **Dignity:** poverty, crowding, disability and gender are never the joke. School scenes keep modest uniforms and neutral cameras.

---

## 11. Work orders

Hours are model working time [E], without waiting for builds. A step is finished only when its test ran. Only one Unreal build at a time; Blender work can run beside the core work.

| ID | Work | Finish test | Hours | Needs |
|---|---|---|---:|---|
| **ST-0** | Rebuild the school, hall and vehicle kits from their scripts; add transit pieces to the art list; bake all | Every sheet opened and passed; sizes match the brief; bake check finds each mesh with the right bounds and slots | 6-9 | Unreal 5.9 build |
| **ST-1** | `Tools/Geo/transit.py`: keep route records, ordered stops, entrances and allowed names; write `KolkataGeo/transit/` | Seven lines of section 4.2 come out with these stop orders and lengths within 1%; the T7 track is one connected path; the blocked-name test passes; same bytes twice | 5-7 | Q1 |
| **ST-2** | Classroom room set, smart board, small set | Built room matches the existing walls within 3 cm; seat, door and test routes stay clear; owner says yes to four pictures: noon, storm, dusk, seated view | 8-12 | - |
| **ST-3** | Sit in class: seated camera, 39 classmates, teacher, one lesson of each kind played in the room | Same input gives the same result as the panel version in core tests; 5 lessons without a stuck state; 14 ms at 95% with a full class | 12-16 | ST-0, ST-2 |
| **ST-4** | `TransitPlan` and `TransitRide` in the core, with quote, pay once, stop charging, pass, pay-later slip | Every quoted minute and rupee equals the charge; early exit, skip and full ride agree; no departure outside hours; old saves load; 10,000 random rides leave no illegal state | 8-11 | ST-1 |
| **ST-5** | **First ride: tram T7.** Deck map, boarding, seat, stand, walk, conductor, leave, skip | 20 full rides in a packaged game: no fall, no jitter above 1 cm against the car, no empty tile in view, worst frame 33 ms; skip and ride give identical saves; reload in mid ride returns to the stop. Owner rides it | 16-22 | ST-0, ST-4, city Stage 2a |
| **ST-6** | Metro car and underground platform set in Blender | Both pass the two-metre photo test; 8 cars are 156 m; doors line up with the platform; deck map exported | 18-24 | - |
| **ST-7** | Shyambazar to Esplanade: seven stations from one kit, entrances cut into the street, gates, train ride | Street to platform to street with no loading screen at Shyambazar and Esplanade; 20 rides both ways; no light leak into tunnels; station theme tells seven stations apart in a blind picture test | 24-32 | ST-5, ST-6 |
| **ST-8** | Rest of the ground floor: corridors, laboratory, library, staff room, toilets, classroom 2, stair | A 34 cm radius body reaches every room and leaves by two ways where the plan has them; old school scenarios pass; the physics practical happens in the laboratory | 18-24 | ST-2 |
| **ST-9** | Practice-dungeon hall and its opening, with 32 places to watch and both doors | Hall to dungeon to hall 50 times without loss; **40 people leave by either door alone in under 60 seconds in a crowd test**; a wheelchair reaches a watching place; stop works at every moment; no-flash version; a run plays the first practice floor, the Chalk Yard, from `STORY_AND_AWAKENING.md` | 16-22 | ST-8, the shared fight rules |
| **ST-10** | Bus 7B, minibus, auto, taxi | One continuous 60-minute automatic ride mix; stops at real kerbs on the left side; taxi reaches 50 random addresses | 16-22 | ST-5, city lanes |
| **ST-11** | Ferry K1 | Boarding works at low and high tide; bridge view passes the owner's picture check; no departure in storm | 10-14 | ST-5 |
| **ST-12** | Suburban train and halts; elevated metro; Line B under the river | 20 rides each; far city holds the frame limit at 18 m/s | 34-46 | ST-7, city Stage 2b |
| **ST-13** | Tower Bus: line, timetable, stop and bay at the Landing | From the home door to the Landing and back with no loading screen; quote equals charge; the floor's price and the journey appear on one page | 8-12 | ST-10, ET-4 |
| **ST-14** | Three work places for class work: a depot bay, a control room, a repair workshop, built from existing kits | One assessed work of a maker, a leader and a healer class can be done in them; no new vehicle or station model | 10-14 | ST-8, SP-13 |

**Total about 209 to 287 hours [E].** The first things the owner can enjoy are the finished classroom (ST-2) and the tram ride (ST-5). The metro, which the owner named first, follows directly after the tram. **ST-10 to ST-12 and ST-14 wait** until the owner has played the second slice. Because the school years are now lived, **variety comes before more places:** the lived days (SP-20, SP-21) need at least three weathers, three states of the school (ordinary, crowded, quiet) and twelve different afternoon uses of the rooms and lines that exist.

**If only one thing can start now:** ST-2. It needs no map, no Unreal build for the modelling and no answer from anybody.

---

## 12. Fit with the other documents

| Document | What I assume | If it is different |
|---|---|---|
| `STORY_AND_AWAKENING` | The practice hall is by the court and separate from the awakening room. Ten practice floors, four to a team, two 45-minute sessions a week for a class of 40. Practice opens on the first morning, 2 June 2042. The school needs ordinary, crowded and quiet summer states. Rides work on Awakening Day and are free that day for those on the register. **The owner chose a longer school life:** about seventy lived days on the normal road, each with a period in the room, a way to school and often an outing, so classroom, tram and metro are used every hour of play, not once | Rooms do not move. **Until the hall is built, the opening morning uses the free half of the awakening room** |
| `CLASSES_AND_STATUS` | Nobody has a class or a status window before Awakening Day. The twelve training weapons and tools of the story document include something for every class family. Depots, control rooms and workshops where technical classes work are ST-14. Awakening-science lessons use general equipment that suits every class. **In the ten days after awakening the practice hall and the laboratory are open 07:00 to 20:00 for class training,** and the examination uses class powers, so the hall needs six simple task corners: loose wall, patient dummy, quarrel, charging mock-up, sealed box, pump. After awakening, status shows as an overlay, so vehicles and rooms need no change | The crystal bench gets other props |
| `ENDLESS_TOWER` | Practice shares its fight rules and room builder, but none of its monsters. The Landing has a bus stop, ST-13. Its hall also needs a net hall, a gear counter and an Echo Room for climbers who fell (ET-4) | The hall floor is 20 x 12 m; larger rooms are drawn beyond its walls |
| `FOURTEEN_REALMS` | The record board hangs in the hall from the first morning (order RL-1). From September 2046 one guest, 1.9 m tall, uses doors, trams and the depot; from autumn 2047 others. Guests from Bramolde are 0.9 m wide and take a door one at a time; riders from Kotterane leave their 3 m frames at the depot. Wennoth's people are 2.5 m. Doors of 2.1 m and tram roofs are too low for the tall people of Wennoth, so they stay in the open: courts, ghats, and the open platform of a goods tram | No room changes size |
| `KOLKATA_CITY_PLAN` | Compass, streamer, tiles, traffic on the left, time contract | Its Stage 0 speed test must pass before ST-5 |
| `GATE_DUNGEONS` | Gate alerts may divert a line. No line runs through a cordon | - |

**Older text that now conflicts, not changed by me:** `AWAKENING_AND_EXAM.md` and `calendar.nabapara_2042_43.json` place the awakening in Class XI on 23 January 2043 at 16 to 17. `Realism/school_and_dungeon.md` says the tutorial has no combat; practice is a separate place, so both can stand. `KOLKATA_CITY_PLAN.md` section 7 calls rides "travel scenes"; this document makes them real rides that can also be skipped.

---

## 13. Questions for the owner

None of these blocks the first slice. They go ahead as recommended unless the owner says otherwise:

1. **Station names** [Q1]. Many real metro stations are named after real people. Use area names for those? *Recommended: yes.*
2. **Trams in 2042** [Q2]. In real life they are almost gone. May our city have brought them back on the old tracks? *Recommended: yes.*
3. **A way to the Tower** [Q3]. A Tower Bus first, an invented short metro branch later? *Recommended: yes, clearly marked as invented.*
4. **First ride: tram T7 or metro?** *Recommended: tram first*, because its model is finished and the city is visible from it. The metro follows directly.
5. **Operator names** (Dheu, Ghanti, Pothik, Kheya, Purba Local): do you like them? They still need the name check of order SP-0.
6. **Free look at the class.** May a weaker computer show 20 classmates and leave the back rows empty? *Recommended: yes, on the low setting only.*

---

## 14. Sources and what was checked

**Published sources**

| For | Link |
|---|---|
| Metro coach 19.5 x 2.74 x 3.65 m, floor 1.13 m, 8 cars; Line B car 20 x 2.88 x 3.84 m, 6 cars | https://en.wikipedia.org/wiki/Kolkata_Metro_rolling_stock |
| Gauges, 750 V third rail, hours, average and top speed, Howrah depth | https://en.wikipedia.org/wiki/Kolkata_Metro |
| Edge doors planned for Line B | https://www.kmrc.in/press_brief_23jun17.pdf (search summary only) |
| Tram routes running, court case, gauge, 550 V | https://en.wikipedia.org/wiki/Trams_in_Kolkata |
| Tram and bus body sizes | named in `kit_transit.py` and `kit_transit_b.py` |
| Classroom 8 x 6 m and 1 m² a pupil; laboratory 9 x 6 m; library 14 x 8 m | https://cbse.gov.in/cbsenew/infra.html and https://jhajha.kvs.ac.in/sites/default/files/CBSE%20Norms%20Of%20Affiliations_2.pdf (search summaries). These are national-board norms, not West Bengal's own |
| Suburban coach 20,726 x 3,658 mm | https://alumni.bemlindia.in/writereaddata/Downloads/2017082510404804cat_SS%20EMU.docx (search summary; a stainless steel type, not confirmed for Kolkata) |
| Suburban floor 1.196 to 1.206 m; Mumbai platforms 0.76 to 0.84 m | https://eparlib.nic.in/bitstream/123456789/65556/1/16_Petitions_36.pdf (search summary) |
| Ferry capacities of 100 and 200 | https://www.latestly.com/agency-news/india-news-grse-signs-pact-with-west-bengal-govt-for-13-hybrid-ferries-6429010.html (search summary) |

Map figures: © OpenStreetMap contributors, Open Database License.

**Checked today:** the campus, traffic, session and content files named above; parts of the kit scripts and build reports; three Blender pictures; the map clip, the source file's route records and the released extract, by read-only scripts. Track lengths are shortest paths along mapped track. The room sums were done by hand from the coordinates.

**Known weak spots in the plan:** the second door of the practice hall opens on to the court side and its exact place must be checked against the present walls and walking lines; the rooms' air, drains and structure are not designed. A Bengali reader is needed for every sign and announcement.

**Not checked:** anything in Unreal; any frame time; platform and tunnel sizes; whether mapped bus routes are current; headroom of a tram in Nabapara's streets; Bengali wording; name conflicts.
