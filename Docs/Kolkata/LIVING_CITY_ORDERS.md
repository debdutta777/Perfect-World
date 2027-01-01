# Living city: build orders for LC-1, LC-2 and LC-3

2027-01-01. **Ready to use, not started.** Plan and reasons: `LIVING_CITY.md`. Map: `D:/PWWork/living/AREA_MAP.png`. Marks [M] [C] [E] [P] as there.

## 0. Rules for all three

**Before the first Unreal or Blender job:** the schools job in `w-school` is finished or stopped by the head. Jobs marked **core** may run earlier, in a fresh build folder (`D:\b\lc1a` and so on), with low priority.

**Worktree:** `D:\PWWork\worktrees\w-living`, branch `core/living-city`. Results: `D:\PWWork\results\living\<step>\<sub-step>\`. Working files: `D:\PWWork\living\`.

**How a sub-step survives a power cut**
1. One sub-step is one job with its own script in `Scripts/pipeline/<metro|life|patalbagan>/`.
2. On success it writes `D:\PWWork\living\state\<sub-step>.done` with the commit, the time and a hash of its inputs. A starting job reads these and does only what is missing or has changed inputs.
3. Every output is written as `*.part` and renamed when complete.
4. Test runs add one line for each ride, walk or window to `runs.jsonl`. The next start reads how many passed **with this same build** and continues. A new build starts the count again.
5. A half-made `.exe` after a power cut is deleted before building.
6. One commit for each finished sub-step. No push without the owner's word.

**Positions.** The Mahakaran level has its zero at the old secretariat, X east, Y **south**, centimetres. From map metres: **X = (east + 2100.94) x 100, Y = (2036.82 - north) x 100** [C, from `mahakaran_level.py`]. New places use the same zero at their true position, so nothing has to be moved later.

**Walk scripts** use the orders of `PerfectWorldPlaceWalk.h` (`walk`, `run`, `door`, `shot`, `push` and the rest). Coordinates below are first values; the grey test fixes them. Each route file is run in parts of at most 10 minutes.

**Common finish line:** fresh-build CTest passes; walk test 0 falls, 0 stuck, 0 failed orders; whole frame 16.6 ms mean, at most 1 in 100 over 20 ms, none over 50 ms, **with the picture setting written beside the number**; the earlier place still passes its `round`, `doors`, `speed` and `tank` walks; an independent check; the owner has played it.

**Never:** real brands, persons or institutions; a goddess or other sacred picture as decoration (the owner's station picture has one: leave it out); rule maths in Unreal; a person who appears in plain view.

---

## LC-1. Go down and ride

**Goal.** It is 17:30 at Lal Dighi. The player walks down a new glass and teak entrance, past two kiosks with keepers, through the gates, onto a green stone platform with glass doors. About 20 commuters do the same by the timetable. The train comes, everybody boards, it runs 0.97 km under Old Court House Street, and the player gets off at Esplanade, looks round its hall and rides back. Free of charge, no life, no save. Each visit starts again at 17:30.

**Needs from the owner:** a yes to one picture of the station (sub-step 1.4). Nothing else.

**Files owned**

| Kind | Files |
|---|---|
| Core | `TransitPlan.h/.cpp`, `TransitRide.h/.cpp`, `StreetGraph.h/.cpp`, `Tests/TransitPlanTests.cpp`, `Tests/TransitRideTests.cpp`, `Tests/StreetGraphTests.cpp`, their lines in `CMakeLists.txt` |
| Data | `Tools/Geo/transit.py`, `KolkataGeo/transit/metro_b.json` (open data, ODbL), `Data/Content/transit_line/line.kolkata.metro_b.json` (ours) and its schema lines |
| Models | `kit_metro_b_station.py`, `kit_metro_b_train.py`, `kit_metro_b_entrance.py`, `surfaces_metro_b.json`, `Tools/Art/landmarks/metro_b.json` |
| Unreal | `Tools/Art/unreal/metro_level.py`, `PerfectWorldPlaceRide.h/.cpp`, `PerfectWorldPlaceCommuters.h/.cpp`, `/Game/_Staging/MetroB/` |
| Scripts | `Scripts/pipeline/metro/*`, `PLAY_METRO.cmd` |
| May touch lightly | `PerfectWorldPlaceWalk.*` (two new orders), `PerfectWorldPlaceLife.*` (take goals from outside), `Scripts/pipeline/mahakaran/*.ps1` (worktree setting), `mahakaran_level.py` (hole for the stairs, kerb repair) |

**Exact reuse**

| From | Take | Do not take |
|---|---|---|
| `kit_metro*.py`, `D:/PWWork/artlab/fbx/metro/` | `hall_bay_600`, `stair_flight` (rise 3.0, run 5.7, 2.4 wide), `landing`, `escalator`, `gate_lane`, `gate_wide`, `gate_flap*`, `tunnel_ring_600`, `well_*`, `bench`, car interior layout | Tiled columns, slatted ceiling, murals, outside of the train, `track_bay_600` and `bogie` (1.676 m), all rust and grime |
| `deck/deck_metro.json` | Walking floor, seats, blockers and door gaps. Floor 1.13 and platform 1.10 above the rail, track centre 5.95 m from the middle, cars 19.5 m [M] | - |
| `PerfectWorldPlaceLife` | Bodies, walking, giving way, sitting | Its own choice of where to go |
| `PerfectWorldPlaceMood` | Light for the entrance in all three moods | - |
| `Doors`, `PerfectWorldDoorActor` | The leaves' movement | - |
| `RENEWED_CITY.md` 5.2 | Entrance: 7 x 3.2 m, glass roof on teak ribs, 2.6 m high, four iron columns | - |
| Owner's `17_metro_station.png` | Green stone, terracotta arches, brass ring lamps, glass doors, pale vault, train front | The face in the second arch; any real emblem |

**Fixed numbers** [P]: hall floor 6 m and platform 12 m below the street. Platform 180 x 9 m. Train of 6 cars, 117 m. Lal Dighi platform centre at level (9794, 14582); Esplanade platform centre at (7194, 102482); entrance near (8500, 12000), in the strip between the old tram rails and the road, clear of the three small mapped buildings. Speed up and down at 1.0 m/s², top 12.5 m/s, which gives the 90 s [C]. Each direction every 4 game minutes at 17:30, so every 40 real seconds. Doors open 20 real seconds. Trains come from and go on into tunnels that are out of sight.

**Two kinds of time, kept apart.** Platform, queue and timetable run on the visit's clock. While the player is inside a moving train that clock stands still: the train's place comes from the ride (0 to 90 real seconds), and 3 minutes are added once on arrival. Commuters on that train travel with the player; those on other trains arrive 3 minutes later by the clock.

**Sub-steps**

| # | Kind | Work | Done when |
|---|---|---|---|
| **1.1** | core | `TransitPlan`, `TransitRide`, small `StreetGraph` (two stations, stairs, hall, gates, queue places, seats). Ask: where is train N at this moment; which departures come next; what does this passenger do now | Tests below pass twice from a fresh folder with the same results |
| **1.2** | Unreal, grey boxes | The moving floor with plain boxes: a box 19.5 m long on a curved line; walk, sit, stand, turn, leave. Position of vehicle first, then player, then camera | 50 rides, each saved: feet never more than 1 cm from the floor, no camera shake, no fall. **If it fails twice, stop and report; no models are made** |
| **1.3** | Unreal | Copy `Content/PW` (2.0 GB), `Content/Characters`, `Content/_Staging` from `w-renew` with a checked list of hashes; scripts take `-Worktree`; build the editor once. Repair `church_kerb`. Repair the tank view (18.6 to 19.6 ms). **Stress test** at Lal Dighi: 12 full figures; plus 40 simple; plus 150 far; plus 20 vehicles; each 2 minutes, frame parts and memory of the game process alone | `round` 45 of 45; every `tank` order under 17 ms at the same setting; the table of `LIVING_CITY.md` 5.4 corrected with the measured numbers |
| **1.4** | Blender | One finished 12 m piece of the station with the front of the train behind the glass; one picture from eye height in the same place as the owner's picture. **Show the owner. Wait for the yes** | Owner's yes, written in `STATUS.md` |
| **1.5** | Blender, four jobs | (a) lining, arches with river, loom, kite and tram reliefs, lamps; (b) glass doors: 24 door places and fixed panes, 1.435 m track and wheels; (c) train refit; (d) entrance, hall finish, two kiosks (`kit_shop*` parts) | Each sheet looked at and passed; openings line up with car doors within 2 cm; deck check by rays passes |
| **1.6** | Unreal | Bake, then `metro_level.py`: both stations and the tunnel at their true places; hole under the stairs in ground picture **and** in what the body meets; "opening soon" gate at the Esplanade stairs; street unloaded while below | Player walks street, hall, platform, train, platform, hall without a loading screen |
| **1.7** | Unreal | `PerfectWorldPlaceRide` and `PerfectWorldPlaceCommuters`: clock at 17:30; 20 commuters asked from `TransitPlan`; two keepers who pour, hand over, wipe, rest; boards, chime, tunnel wind, announcements as text with the sound | Routes below |
| **1.8** | tests, pictures, `PLAY_METRO.cmd` | All routes, 40 rides, pictures, speed, independent check | Finish line |

**Core tests**
- No departure outside hours; the next two departures are right at every minute of a day; the train's place is the same whether asked step by step or after a jump.
- Each of 20 commuters: enters, passes one gate once, queues, boards only through an open door, sits or stands on a free place, leaves at their stop. Two people never have one seat.
- A late train moves everybody who waits for it, by the same minutes.
- 10,000 random rides with early exits, full trains and skipped trains: no wrong state.
- Doors never close on a person: they wait, and the delay is carried on.

**Walk routes** (new orders: `ride LINE STOP NAME`, which waits, boards and gets off; `seat NAME`)
1. `down`: Lal Dighi bench, entrance, stairs, hall, kiosk one, gates, platform, both ends of it.
2. `ride_out`, `ride_back`: one file for one ride. In the train: first car to last, sit, stand, look out, get off.
3. `push`: run and jump against every glass door, gate, pane, stair rail and the edge of the platform. Nobody reaches the track.
4. `crowd`: stand in the door, in the queue and on the stairs for 30 seconds each. People go round, nobody is stuck.
5. `miss`: let two trains go, board the third.
6. `up`: back to the square in day, golden evening and rain.

**Pictures** (in `results/living/lc1/`): entrance with the old palace behind, in three moods; hall with a kiosk; platform from the owner's picture point, side by side with it; train arriving; inside the car with people; tunnel through the window; Esplanade hall; **each of the stair openings from below and above, for the light-leak check**. Leak check: with all station lamps off, no point of a covered wall is brighter than the black level of the same picture plus 2%.

**Finish line.** 20 rides out and 20 back, each saved, all passed on one build. Common finish line. Game memory for the underground within 250 MB over the street picture's, or the reason written down. The owner double-clicks `PLAY_METRO.cmd`.

---

## LC-2. Your life comes along

**Goal.** Start or load a life, arrive at Lal Dighi, and be yourself: your clock, money, bag and name. Buy tea from Tapati Hazra, pay a fare, ride, talk to three people, save, quit, load: everything is as it was, and they remember.

**Needs from the owner:** the answer to question 1, the clock. 2b, 2c and 2d can be done without it.

**This step changes saves. It does nothing else.** No new models except what three people hold in their hands.

**Files owned**

| Part | Files |
|---|---|
| 2a | `TimeContract.*` (rate of the place), `PlaceClock.*`, `PerfectWorldPlaceBridge.h/.cpp`, `PerfectWorldPlaceGameMode.*` |
| 2b | `NpcScheduleContent.*`, its schema lines, `Data/Content/npc_schedule/` for three new people |
| 2c | `LivingCity.h/.cpp`, `WorldState.*`, `WorldSave.*`, `WorldHash.*`, `WorldReducer.*` |
| 2d | `Commerce.*`, `WorldCommerce.*`, `Data/Content/commerce_shop/` and `commerce_item/` for the stall |
| 2e | `PerfectWorldPlacePeople.*`, talk data for three people, `Scripts/pipeline/life/*`, `PLAY_LIFE.cmd` |

No other branch may change `WorldSave.*` while 2c is open. The head confirms this first.

**Exact reuse:** `Schedules` unchanged; `IdentityRegistry`, `Relationships`, `EventLog`, `Threads` unchanged, only joined; `Conversation`; `Commerce` quote and purchase path; `NpcPresence` ideas; zone ID that every save already has for where the player stands; the migration style of schema 14.

**Sub-steps**

| # | Work | Test and result of its own |
|---|---|---|
| **2a clock and place bridge** | The place says its free-walking rate: 100 milli-minutes a second for city places, 1,000 for old behaviour. The bridge starts a place with a life in it, and takes the life back out. Nothing is saved yet | 10 real minutes of walking are 60 game minutes, at 30 and at 144 frames a second; rate cannot be set from a screen; a pause stops it; Nabapara's old results are unchanged until the owner says otherwise |
| **2b schedule loader** | Any well-formed person record loads: known place, no gap, no overlap, possible travel time. The fixed list in C++ stays as a list of people who **must** exist | The 18 old people give the same place for every minute of 14 days, before and after (compare by hash). 12 kinds of bad record are refused with a clear message |
| **2c the save** | `LivingCity` section `pw.living/1`: event log (last 4,096 and all that a memory needs), identities, relationships, known people, pass, slip, place. Written and hashed only when not empty. Working version name; the head gives the number at merging | **Every old save in the test set loads, with the same hash.** An old world saved again has the same bytes except the version. Damaged section: load refused, file never changed. 10,000 random lives survive save and load. Size after one played year under 300 KB |
| **2d receipts** | Kinds **fare** and **service**; `pw.commerce/2` only when one exists. Wage is left for LC-3. The check "all income is allowance" stays true | Money in equals money out plus what is left, for 10,000 random weeks; quote equals charge; no money gives the pay-later slip once a day; old commerce text keeps its bytes |
| **2e three people** | **Tapati Hazra** (tea stall, 07:05 to 18:30), **Nirupam Sanyal** (bench, tank walk, tea), **Sahil Gazi** (station helper at Esplanade, tells about delays). 12 short lines each for hour, rain and how well you know them, one longer talk each, one small thing each wants. Cards at the metro gate now cost 5 rupees for a student | The written days of `LIVING_CITY.md` 8.1 come out of the schedules; play test below. **First packaged build**, started outside the editor |

**Walk routes**
1. `new_life`: make a life, go to Lal Dighi, read the clock, drink tea, see the price before paying.
2. `remember`: promise Nirupam to come for tea tomorrow. Save, quit, load, sleep, come. He knows. Second run: do not come. He knows that too, and is kind.
3. `fare`: ride once by walking, once with Arrive. Both saves are the same except for the place inside the day.
4. `empty_purse`: no money, slip, ride home, pay the next day.
5. `closed`: reach the stall at 18:40. Shut, board with tomorrow's hour, Tapati is on the way to the metro and can be met on the platform.
6. `old_save`: load five old saves; go to Lal Dighi and back to Nabapara.

**Pictures:** stall at 07:05, 13:10 and 18:25; the three people at work in day, evening and rain; clock and money on the screen; receipt on the phone; the same talk before and after loading.

**Finish line.** All six routes in the editor build and in the packaged build. Full CTest from a fresh folder. All old saves. Common finish line. The owner plays `PLAY_LIFE.cmd`, quits and comes back.

---

## LC-3. Patal Bagan

**Goal.** From the metro hall at Esplanade a short passage leads into a sunken garden open to the sky, with a tree, a pond and wide seats as steps. Round it, level -1 with 8 shops and a food hall. It can rain in. Above the rim one sees the domed store, trees and sky, finished. Up to 60 regulars live their afternoon here.

**Needs from the owner:** question 2 (mall in the ground); a photo of the low building with a round end at the north of the bus ground, or leave to treat it as a shed.

**Place** (map metres): (-2112, 967), (-2066, 954), (-2066, 908), (-2100, 908). Level -1 floor at -6.0, the same as the metro hall. Court 24 x 16 m, its bottom at -6.0 in this step; the two lower levels are a later choice. The passage from the Line B hall is about 70 m long, 5 m wide, under the avenue, lit, with a tile line of trams and kites. It stays 3 m clear of the metro tunnels.

**Files owned**

| Kind | Files |
|---|---|
| Core | `CityWeather.*`, `DailyLife.*`, `PlaceWork.*`, wage receipts in `Commerce.*`, daily stock in `WorldCommerce.*`, `StreetGraph` data for the mall, tests for each |
| Data | 8 shops, about 40 items, 10 keepers and helpers, 60 regulars' settings, short talk |
| Models | `kit_patalbagan.py`, `kit_patalbagan_shops.py`, `kit_patalbagan_garden.py`, `kit_esplanade_rim.py`, `surfaces_patalbagan.json` |
| Unreal | `patalbagan_level.py`, `PerfectWorldPlaceCrowd.*`, `/Game/_Staging/PatalBagan/` |
| Scripts | `Scripts/pipeline/patalbagan/*`, `PLAY_PATAL_BAGAN.cmd` |

**Exact reuse:** `kit_shop*` shelves, counters, shutters; `kit_renewshop` fronts (export again, no folder exists); `kit_renewtrees` and `kit_trees`; `kit_people_umbrella`; `kit_landmark_esplanade*` for the domed store seen over the rim; rain and wet stone of `PerfectWorldPlaceMood`; `PerfectWorldDoorActor`; bake scripts of Mahakaran; the choice rule as tried in `D:/PWWork/living/day_choice_paper_test.py`, which is an example, not code to copy.

**Sub-steps**

| # | Kind | Work | Done when |
|---|---|---|---|
| **3.1** | core | `CityWeather`: one of six kinds for each 3 hours from seed, date, season | Same answer every time; July has rain on 15 to 24 days and January on at most 3, over 200 seeds; no change inside a 3-hour part |
| **3.2** | core | `DailyLife`: needs, likes, purse, score, ties, fixed meals, keepers' short breaks, "not yesterday again" | The three written people on dry, rain and late days give sensible days, and the keeper who is late is found late by others; the test against walking dolls passes for 60 people and 30 days; making one day's plans under 10 ms in all |
| **3.3** | core | Daily stock; `PlaceWork` with wage: print shop, 35 rupees an hour, two shifts a week, end by 20:00. The job is opened by the story, and by a test switch until then | Player and regulars draw from one number; the last one is sold once; a third shift, a late shift and a shift in school time are refused with a reason; 175 rupees is the most in any week |
| **3.4** | Blender + Unreal, grey | Grey mall with passage, stairs, court, counters, rim. Walk it | `walk_all` passes in grey: no step over 20 cm, no gap, two ways out of every room, a wheelchair way to everything |
| **3.5** | Blender | Three pictures: court from the lowest seat; gallery with shops; looking up at the rim in rain. **Show the owner** | Owner's yes |
| **3.6** | Blender, five jobs | (a) galleries, ceiling, railings, daylight lenses; (b) garden, pond, tree, steps; (c) eight shops, no two alike; (d) food hall, toilets, water, benches; (e) **rim and far view**: canopy edge, trees, avenue, domed store, sky, finished for every eye position in the court | Each sheet passed; no unfinished edge visible from 30 eye points in the court |
| **3.7** | Unreal | Bake, level, rain falling in the court only, wet near the edge, dry under the roof; sound of rain; light by day, evening, night | Player goes metro, passage, mall, back, without a loading screen |
| **3.8** | Unreal | People: keepers open, serve, rest, close; regulars come by metro, passage and lift only, go to the counter, eat, read, sit, mend, draw; rain changes them | Windows below |
| **3.9** | tests, pictures, `PLAY_PATAL_BAGAN.cmd` | Everything | Finish line |

**Shops of this step** (names are proposals): Khata Ghar (books and paper), print shop (no name yet), Tarjontro (phones; Dipten Rakshit has the sound bench here), Bunon (cloth), Kathbiral (games and toys), Roddur Cabin (tea and cutlets), an art-supply shop, a sport shop. Food hall: six counters, one of them with a full plate for 90 rupees and free water.

**Walk routes**
1. `walk_all`: every shop, counter, toilet, seat, stair, lift and both ends of the passage.
2. `buy_eat_mend`: book, plate, phone. Receipts and bag right. Large things wait at home.
3. `rain`: sit on an open step, rain begins, people move under the roof within 30 seconds, umbrellas near the edge, nobody is left standing in heavy rain.
4. `last_patty`: buy until the keeper says "two left"; watch a regular take a second choice.
5. `shift`: one shift at the print shop, pay, a third one in the week refused.
6. `forty_rupees`: a full afternoon for 40 rupees or less.
7. `push`: rails, glass, pond edge, counters. The pond is 25 cm deep.
8. `closing`: 21:45 to 22:05. Lights go down in order, people leave by real ways, the passage stays open until 22:45.

**Watching:** five windows of 5 minutes: 10:30, 13:15, 17:45 in rain, 19:30, 21:45. Each is saved on its own. In each: nobody appears or vanishes in view; at least 6 different actions; at least one meeting of people who know each other; no shop open without its keeper.

**Pictures:** the three approved views again from the game; court in day, golden evening, rain, night; each shop front; food hall full; rim from below; passage; the print shop shift; one keeper in four moments of the day.

**Finish line.** All routes and windows on one build. Common finish line with the number of people that LC-1 measured. Packaged build plays it. The `LC-1` and `LC-2` walks still pass. The owner double-clicks and spends an afternoon there.

---

## After each step

The maker writes in `Docs/STATUS.md`: what was built, which tests ran on which build, what was **not** run, speed with picture setting, and the next free sub-step. Then an independent check, then the owner. The next step does not start before the owner has played this one.
