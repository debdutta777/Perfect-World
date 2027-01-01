# Living city: build orders for LC-1, LC-2 and the mall: LC-3.0, 3a, 3b, 3c

2027-01-01. **Ready to use, not started.** Plan and reasons: `LIVING_CITY.md`. Maps: `D:/PWWork/living/AREA_MAP.png` and `MALL_SITE.png`. **Changed for the owner's choice of Chittaranjan Avenue:** one short step before the mall (LC-3.0) and one for its outside (LC-3c). The numbers of LC-3a and LC-3b keep their meaning, because other documents use them. Marks [M] [C] [E] [P] as there.

## 0. Rules for all steps

**Before the first Unreal or Blender job:** the schools job in `w-school` is finished or stopped by the head. Jobs marked **core** may run earlier, in a fresh build folder (`D:\b\lc1a` and so on), with low priority.

**Worktree:** `D:\PWWork\worktrees\w-living`, branch `core/living-city`. Results: `D:\PWWork\results\living\<step>\<sub-step>\`. Working files: `D:\PWWork\living\`.

**How a sub-step survives a power cut**
1. One sub-step is one job with its own script in `Scripts/pipeline/<metro|life|metro_a|jhulbagan>/`.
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
| `kit_metro*.py`, `D:/PWWork/artlab/fbx/metro/` | `hall_bay_600`, `stair_flight` (rise 3.0, run 5.7, 2.4 wide), `landing`, `escalator`, `gate_lane`, `gate_wide`, `gate_flap*`, `tunnel_ring_600`, `well_*`, `bench`, car interior layout | Tiled columns, slatted ceiling, murals, outside of the train, `track_bay_600` and `bogie` (1.676 m; LC-3.0 uses them), all rust and grime |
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
| **1.6** | Unreal | Bake, then `metro_level.py`: both stations and the tunnel at their true places; hole under the stairs in ground picture **and** in what the body meets; "opening soon" gate at the Esplanade stairs and at the passage to the Line A hall (LC-3.0 opens it); street unloaded while below | Player walks street, hall, platform, train, platform, hall without a loading screen |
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

**Needs from the owner:** nothing. The clock is answered: 10 real seconds for a game minute while walking outdoors, everywhere.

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
| **2a clock and place bridge** | The place says its free-walking rate: 100 milli-minutes a second for city places, 1,000 only in tests of the old behaviour. **Nabapara changes too,** by the owner's decision. The bridge starts a place with a life in it, and takes the life back out. Nothing is saved yet | 10 real minutes of walking are 60 game minutes, at 30 and at 144 frames a second; rate cannot be set from a screen; a pause stops it; Nabapara walks at the new rate, and for the same game minute its people, shops and lessons give the same results as before |
| **2b schedule loader** | Any well-formed person record loads: known place, no gap, no overlap, possible travel time. The fixed list in C++ stays as a list of people who **must** exist | The 18 old people give the same place for every minute of 14 days, before and after (compare by hash). 12 kinds of bad record are refused with a clear message |
| **2c the save** | `LivingCity` section `pw.living/1`: event log (last 4,096 and all that a memory needs), identities, relationships, known people, pass, slip, place. Written and hashed only when not empty. Working version name; the head gives the number at merging | **Every old save in the test set loads, with the same hash.** An old world saved again has the same bytes except the version. Damaged section: load refused, file never changed. 10,000 random lives survive save and load. Size after one played year under 300 KB |
| **2d receipts** | Kinds **fare** and **service**; `pw.commerce/2` only when one exists. Wage is left for LC-3b. There is no second purse: the rupee is the only money in the data. **But every new amount, place and receipt carries a currency id from data, and no code assumes rupees** (owner, 2027-01-01; `MONEY_AND_ESSENCE.md` 3.4). The form leaves room for later kinds (wage, stone sale; `MONEY_AND_ESSENCE.md` section 9). The check "all income is allowance" stays true | Money in equals money out plus what is left, for 10,000 random weeks; quote equals charge; no money gives the pay-later slip once a day; a test currency works in one shop by data alone; old commerce text keeps its bytes |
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

## LC-3.0. One stop more

**Goal.** Get off Line B at Esplanade, walk a bright 105 m to the Line A hall, ride one stop, and get off at **Chandni**. Through the gates and 25 m on stands a wide glass and brass door with light behind it and a board: "food hall opens next". It is the first change of trains in the game, and it brings the player to the mall's door.

**Needs from the owner:** nothing. The look is the one he approves in 1.4.

**Place** [C]. Line B hall, level (7194, 102482). Line A hall at Esplanade (15794, 108582), platform centre (15794, 107882). Chandni platform centre (55334, 66792), under the avenue; its hall lies between the four real street gates. Mall's lower door (56464, 68922). Hall floor -6, platform -12, as on Line B. Curve of the tunnel from the map, 620 m. Same speeds as LC-1 give 62 s. One fare covers both lines within the trip.

**Exact reuse:** `TransitPlan`, `TransitRide`, `PerfectWorldPlaceRide`, `PerfectWorldPlaceCommuters`; lining, arches, lamps, glass doors, kiosk parts and train of LC-1. `track_bay_600`, `bogie` and the platform edge of `kit_metro*.py` are made for this line's wide rails (1.676 m), so here they **are** used, cleaned of rust and grime. The reliefs differ: river and loom at Esplanade, shop signs, scissors and kites at Chandni.

**Files owned:** `Data/Content/transit_line/line.kolkata.metro_a.json`, `Tests/TransitChangeTests.cpp`, `kit_metro_a_station.py`, `kit_metro_a_passage.py`, `Tools/Art/landmarks/metro_a.json`, `Tools/Art/unreal/metro_a_level.py`, `Scripts/pipeline/metro_a/*`, `PLAY_ONE_STOP_MORE.cmd`.

| # | Kind | Work | Done when |
|---|---|---|---|
| **3.0.1** | core | Line A data, two stops. A trip with a change: walk, wait, one fare | 10,000 random trips: no wrong state, nobody pays twice, a late first train moves the change; LC-1 tests unchanged |
| **3.0.2** | Unreal, grey | Passage, two halls, two platforms, curved tunnel as boxes; the ride on its curve | 20 rides, each saved; feet within 1 cm; no step over 20 cm |
| **3.0.3** | Blender, two jobs | (a) passage and Esplanade platform; (b) Chandni hall, platform and covered way with the mall's door | Each sheet looked at and passed; no light leak |
| **3.0.4** | Blender | Wide wheels and track, cleaned; the train of LC-1 on them | Doors line up with the glass doors within 2 cm |
| **3.0.5** | Unreal | Bake, level, loading by parts; 15 commuters change trains. Stairs to the street: clean shutter, "opening soon" | Lal Dighi to the mall's door without a loading screen |
| **3.0.6** | tests, pictures, `.cmd` | `change_out`, `change_back`, `push`, `miss_second` (let the second train go) | 20 rides each way on one build, common finish line, LC-1 and LC-2 walks still pass |

**So that the passage is never dull:** a change every 35 m: river arch, a bench with a map of the trams, a violin player's corner with no begging bowl.

---

## LC-3a. The food hall

**Goal.** Get off at Chandni, go through the gates and 25 m on through the mall's lower door, into a busy food hall: six counters, 120 seats, steam, voices, people who know each other. Eat, share a table, go back to the train. The great hall above is seen through its stair, lit but still closed.

**Needs from the owner:** a yes to the pictures of 3a.5. The place is answered; 100 m and the name are the head's reading. **Needs a photo:** the building on the plot (`LIVING_CITY.md` 10, picture 3). Grey boxes may be built without it; nothing finer.

**Place.** Floor at -6.0, height 3.2 m. Lower door at level (56464, 68922). The food hall lies under the street base, whose corners on the level are (54244, 69862), (59024, 67342), (59934, 68222), (61454, 70242), (57874, 73542), (55644, 72512) [C]. Everything stays at least 18 m from the nearer metro track, except the covered way itself. The train line, hall and covered way are those of LC-3.0.

**Files owned**

| Kind | Files |
|---|---|
| Core | `CityWeather.*`, `DailyLife.*`, daily stock in `WorldCommerce.*`, `StreetGraph` data for the hall, tests for each |
| Data | 6 counters, about 18 foods, 8 keepers and helpers, 30 regulars' settings, short talk |
| Models | `kit_jhulbagan_below.py`, `surfaces_jhulbagan.json` |
| Unreal | `jhulbagan_level.py`, `PerfectWorldPlaceCrowd.*`, `/Game/_Staging/Jhulbagan/` |
| Scripts | `Scripts/pipeline/jhulbagan/*`, `PLAY_FOOD_HALL.cmd` |

**Exact reuse for 3a and 3b:** lining, lamps and arches of LC-1; `kit_shop*` shelves, counters, shutters; `kit_renewshop` fronts (export again, no folder exists); `kit_renewtrees` and `kit_trees`; `kit_people_umbrella`; rain and wet stone of `PerfectWorldPlaceMood`; `PerfectWorldDoorActor`; bake scripts of Mahakaran; the choice rule as tried in `D:/PWWork/living/day_choice_paper_test.py`, which is an example, not code to copy.

**Sub-steps**

| # | Kind | Work | Done when |
|---|---|---|---|
| **3a.1** | core | `CityWeather`: one of six kinds for each 3 hours from seed, date, season | Same answer every time; July has rain on 15 to 24 days and January on at most 3, over 200 seeds; no change inside a 3-hour part |
| **3a.2** | core | `DailyLife`: needs, likes, purse, score, ties, fixed meals, keepers' short breaks, "not yesterday again" | The three written people on dry, rain and late days give sensible days, and the keeper who is late is found late by others; the test against walking dolls passes for 60 people and 30 days; one day's plans under 10 ms in all |
| **3a.3** | core | Daily stock | Player and regulars draw from one number; the last one is sold once; needed goods never run out for the player |
| **3a.4** | Blender + Unreal, grey | **Whole mall in grey**: level -1, hall, garden body, tower to 100 m, all floors as boxes, stairs, lifts, sky lift to 85 m with a map-tile city below. Then the **glass test**: the three kinds of glass of `LIVING_CITY.md` 3.4 in the grey hall, on the whole grey outside seen from the avenue, and at the edge of the grey sky floor; 40 simple people, rain, night | `walk_all` in grey: no step over 20 cm, no gap, two ways out of every room, a wheelchair way to everything. Glass: table of see-through, reflection and whole frame time, by the seats, in the lift, from the street and from 85 m. Over a limit: cut in the order of 3.4, measure again. **If it still fails, stop and report; no fine glass is made** |
| **3a.5** | Blender | Four pictures: the tower from the far footpath of Chittaranjan Avenue; the hall from the seats; the food hall; the sky floor at dusk. **Show the owner** | Owner's yes, written in `STATUS.md` |
| **3a.6** | Blender, two jobs | (a) hall shell: floor, pillars, stairs, toilets; (b) six counters, no two alike, seats, water, charging shelf | Each sheet looked at and passed; no light leak at any opening |
| **3a.7** | Unreal | Bake, level, loading by parts; stair to the hall ends at a clear glass door with a board | Player goes train, covered way, food hall, train, without a loading screen |
| **3a.8** | Unreal | People: counters open, serve, rest, close; regulars come by metro only, queue, eat, talk, clear their plate | Windows below |
| **3a.9** | tests, pictures, `PLAY_FOOD_HALL.cmd` | Everything | Finish line |

**Counters** (names are proposals): Roddur Cabin (tea and cutlets), rice and fish, rolls made to order, dosa, sweets, and one with a full plate for 90 rupees. Free water. No real chain.

**Walk routes:** `walk_below` (every counter, seat and toilet); `eat` (quote, plate, receipt, clear the table); `last_plate` (buy until the keeper says "two left", watch a regular take a second choice); `push` (counters, glass wall, stair rails); `closing` (counters shut in order, people leave by real ways, the covered way is open until 22:45).

**Watching:** 13:15 and 19:30, 5 minutes each, saved on their own. Nobody appears or vanishes in view; at least 6 different actions; at least one meeting of people who know each other; no counter open without its keeper.

**Finish line.** Routes and windows on one build. Common finish line. Walks of LC-1, LC-2 and LC-3.0 still pass. The owner double-clicks and eats lunch there.

---

## LC-3b. The great hall

**Goal.** Up the stair or in a glass lift, and the building opens above you: a hall 41 m high with hanging gardens on every floor, a tree in a pond, seats as steps, rain running down brass chains. Eight shops on two floors, a print shop where one can work, up to 60 regulars living their afternoon.

**Needs from the owner:** nothing new if 3a.5 was approved. Pay is settled by his answers of 2027-01-01 (`MONEY_AND_ESSENCE.md` sections 5 and 6); the rate is data.

**Place.** Ground floor 0, first floor +6.0, upper floors at +11, +16, +23, +31, +36, glass roof of the hall at +41. Pond and tall opening 20 x 16 m, long side along the avenue, centre at map (-1521.7, 1332.7), level (57924, 70412) [C]. Floors 2 to 7 are built here only as what is seen from below.

**How far one may go outside.** Out of the doors and under the arcade, to a teak railing at its edge. A paving crew works on the footpath beyond it until LC-3c opens the street. Through the arches one sees the avenue, its trees and the old houses opposite, as one painted far view.

**Files owned**

| Kind | Files |
|---|---|
| Core | `PlaceWork.*`, wage receipts in `Commerce.*`, `StreetGraph` data for two floors and lifts, tests |
| Data | 8 shops, about 40 items, 10 keepers and helpers, 30 more regulars, short talk |
| Models | `kit_jhulbagan_hall.py`, `kit_jhulbagan_shops.py`, `kit_jhulbagan_garden.py`, `kit_avenue_view.py` |
| Unreal | `jhulbagan_level.py` (second part), `PerfectWorldPlaceLift.*` |
| Scripts | `PLAY_JHULBAGAN.cmd` |

**Sub-steps**

| # | Kind | Work | Done when |
|---|---|---|---|
| **3b.1** | core | `PlaceWork`: shift, limits, wage as rate x step. Rate, needs and weekly limits are read from data as in `MONEY_AND_ESSENCE.md` section 6; no number in code. Two jobs here: print shop, and **label maker** for dungeon crews' tags and cards. Opened by the story, and by a test switch until then | A third shift in a week, a second one on a free day, a shift past 20:00 and one in school time are refused with a reason; no week passes the limit in the data; pay slip adds up; a skipped shift pays the same |
| **3b.2** | Unreal, grey | The lift: calling, doors, moving floor by the method of LC-1, two stops (0 and +6) and the way down to -1 | 50 rides each saved, feet within 1 cm of the floor, nobody caught by a door; a stair leads everywhere the lift does |
| **3b.3** | Blender | (a) hall: pillars, verandas, iron and teak railings, arches, glass by the measured rules | Sheet passed; at most two see-through layers from 20 eye points |
| **3b.4** | Blender | (b) garden: tree, pond, seats, planters, rain chains, lift rod | Sheet passed; pond edge safe, water 25 cm deep |
| **3b.5** | Blender | (c) eight shops, no two alike. The **gear shop** sells plain goods now and shows graded pieces in a closed case with the maker's card; it sells none before gear exists in the rules | Sheet passed; every price comes from data; no graded piece can be bought by anybody |
| **3b.6** | Blender | (d) upper floors as seen from below; (e) arcade and far view | No unfinished edge from 30 eye points in the hall and 10 at the doors |
| **3b.7** | Unreal | Bake, level, chains that run when it rains, sound, light by day, evening, night | Player goes train, covered way, food hall, hall, first floor, arcade and back without a loading screen; glass limits hold |
| **3b.8** | Unreal | Keepers and regulars on two floors; the print shop shift; rain fills the hall and the arcade | Windows below |
| **3b.9** | tests, pictures, `PLAY_JHULBAGAN.cmd` | Everything | Finish line |

**Shops** (names are proposals). Ground: Khata Ghar (books and paper), flowers, a small tea counter, **Shaan Ghar (gear)**. First floor: Bunon (cloth), Kathbiral (games and toys), art supplies, and the print shop with Dipten Rakshit's sound bench and the phone bench Tarjontro in its corner.

**Walk routes**
1. `walk_all`: every shop, seat, toilet, stair, lift and both doors.
2. `buy_mend`: book and phone. Receipts and bag right. Large things wait at home.
3. `rain`: rain begins; the chains run within 20 seconds; people at the front step under the arcade; umbrellas are shaken and closed at the door; nobody stands in heavy rain.
4. `shift`: one shift at the print shop, pay by the data, a third one in the week refused.
5. `forty_rupees`: a full afternoon for 40 rupees or less.
6. `push`: railings, glass, pond edge, lift doors, arcade railing.
7. `closing`: 21:45 to 22:05. Lights go down in order, people leave by real ways.

**Watching:** five windows of 5 minutes: 10:30, 13:15, 17:45 in rain, 19:30, 21:45. Each saved on its own. Same conditions as in LC-3a.

**Pictures:** the approved views again from the game; hall in day, golden evening, rain, night; each shop front; from the lift; the avenue through the arches; the print shop shift; one keeper in four moments of the day.

**Finish line.** All routes and windows on one build. Common finish line with the number of people that LC-1 measured, and the glass table of 3a.4 repeated in the finished hall. Packaged build plays it. All earlier walks still pass. The owner spends an afternoon there.

**Not in this step:** outside of the tower, first garden and equipment yard (LC-3c); sky lift, wind garden, sky floor and stone desk (LC-5c); mending, clinic, play and study floors (LC-9); cinema, makers' floor and everything above 47 m except the sky floor (after LC-12).

---

## LC-3c. The tower from the street

**Goal.** Walk out of the great hall's doors and look up. 110 m of Chittaranjan Avenue, both footpaths, the garden corner with its rain pond, old houses opposite, and the whole tower by day, in golden evening and on a wet night. Then the lift to the first garden, 16 m up. And one real shift in the equipment yard.

**Needs from the owner:** nothing new if 3a.5 was approved. **Needs photos:** picture 3 of `LIVING_CITY.md` section 10 and the city's list of protected buildings. Without them nothing of the outside is modelled finely.

**How far one may go.** Both footpaths from Madan Street to the cross street at the east end, and the zebra crossing between them. Beyond: road works with a working crew on one side, a parked lorry being unloaded on the other. Beyond those, finished to look at: about 120 m of street each way. Cars drive past by the simple way of Lal Dighi, without turning. The bus bay is there, with a board "line C1 begins in spring"; LC-7 brings the bus.

**Files owned:** `kit_jhulbagan_outside.py`, `kit_jhulbagan_yard.py`, `kit_avenue_chandni.py`, `avenue_level.py`; data for the yard: 2 keepers, kit lists, the job record `packer`; `PLAY_TOWER.cmd`.

| # | Kind | Work | Done when |
|---|---|---|---|
| **3c.1** | Unreal, grey | Grey tower at its true place inside Lal Dighi's far view and the grey avenue. The views of `LIVING_CITY.md` 2.3 that can already be reached | Angles agree with the table within half a degree; no gap between tower and sky from the avenue |
| **3c.2** | Blender | (a) street base, arcade, back lane | Sheet passed; no blank wall over 6 m; cornice by photo |
| **3c.3** | Blender | (b) garden body, tower, crown, hanging plants: three distances of one shell | Nearest under the triangle limit of the Mahakaran kit; farthest under 5,000; no jump seen at a change |
| **3c.4** | Blender | (c) garden corner and first garden; (d) six house fronts opposite and beside, each restored, no two alike | Sheets passed |
| **3c.5** | Blender + data | (e) equipment yard: shelves, trolley, blue line, green tags. **Packer shift** through `PlaceWork`: five kits from a picture list, one in five checked | Every limit and danger rule of `MONEY_AND_ESSENCE.md` section 6 is obeyed by the data; the shift can also be done by routine with the same pay |
| **3c.6** | Unreal | Level, light in three moods, hall lift to +16, change between inside and outside at the doors | Hall, street, first garden, yard without a loading screen; tower under 2 ms of the frame [E] |
| **3c.7** | tests, pictures, `.cmd` | `street`, `corner_rain`, `garden`, `yard_shift`, `push`; windows at 08:30, 17:30 and 20:00 in rain | Finish line |

**Pictures:** the owner's approved view from the same point; looking straight up from the bay; from Madan Street along the avenue; the tower from Lal Dighi; wet night with the teal spark of the lift; the yard at work.

**Finish line.** Common finish line, all earlier walks pass, packaged build plays it. The owner walks out of the door and looks up.

**Not here:** the sky lift, wind garden, sky floor and stone desk (**LC-5c**, when there is a finished city to look at); the avenue down to Esplanade (LC-5c); mending, clinic, play and study rooms (LC-9).

---

## After each step

The maker writes in `Docs/STATUS.md`: what was built, which tests ran on which build, what was **not** run, speed with picture setting, and the next free sub-step. Then an independent check, then the owner. The next step does not start before the owner has played this one.
