# The living city: the first part of Kolkata, 2042

2027-01-01, fourth version. **Status: plan only. Nothing in this file is built.** This version follows the owner's answers of the same day: a tall glass mall on Chittaranjan Avenue that may be taller, the clock, homes for comfortable families, and pay by job (section 7). The plan was challenged by an independent reviewer; every point was checked against code, logs, pictures and map tiles before it was accepted. What changed is listed in section 9.
Owner's order (`GAME_PLAN.md` section 10, 2027-01-01): before the people-and-graphics pass, make modern neighbourhoods, malls, markets, metro, buses and full NPC logic, mixing ultra-modern with well-kept traditional Kolkata, in the part being made first.
Build orders for the first three steps: `LIVING_CITY_ORDERS.md`. Pictures, made by `D:/PWWork/living/draw_area_map.py`: `AREA_MAP.png` (the area) and `MALL_SITE.png` (the mall, what stands round it, and its floors), in the same folder.

**Marks.** [M] measured in `KolkataGeo/river_core` (OpenStreetMap, ODbL) or read in code and logs. [C] calculated. [E] estimate, to be corrected by measuring. [P] proposal. Map positions are metres east and north of the map centre (22.555 N, 88.37 E), as in `Tools/Geo/citygeo.py`.

## 0. The plan in short

- **The area:** 88 hectares, 1.7 km from north to south, from Mahakaran to New Market. Five places in it: **Lal Dighi** (finished), **Jhilmil Para** (modern homes), **Esplanade** (metro, tram, buses), **Jhulbagan** (a glass mall 100 m tall with hanging gardens, on Chittaranjan Avenue) and **New Market** (the old covered market).
- **First thing to play:** walk down from the finished Lal Dighi square among 20 commuters, take a free cup of tea at a kiosk (there is no money in this step yet), board a metro train, ride about 1 km under the real street, and get out at Esplanade. It is half past five in the afternoon.
- **Second:** the player's own life comes along: clock, money, bag, save, and three people who remember. Today the finished Mahakaran has none of these.
- **Third:** the tall glass mall, in four small steps: one metro stop more, the food hall below, the great hall with its shops, then the tower from outside. **Fourth:** the first court of the modern neighbourhood.
- **People** come in three levels: 48 named, up to 420 regulars, and a crowd that is only calculated. How many can be drawn at once is **not decided until it is measured** (5.4).
- **The clock is settled.** One game minute lasts 10 real seconds while walking outdoors, everywhere (owner). The code still runs at one real second; LC-2 changes it.

## 1. What really exists

Checked in code, logs and files. "Tested" says how far.

| Thing | True state | What it means here |
|---|---|---|
| **Mahakaran and Lal Dighi** | Playable level, student body, 34 walkers, taxis, buses, a moving tram, opening doors, three moods. Walk tests with real key presses. The full speed run held 16.7 ms mean [M], **but with a limit of 60 frames a second and with two thirds of the pixels each way, enlarged by the engine** (`PerfectWorldPlaceMood.cpp`, 67%). **Not every view holds it:** in the tank walk 7 of 11 measured orders take 18.6 to 19.6 ms (51 to 54 frames a second); 17 orders of other walks (third person, moods, pairs, pushes) also pass 18 ms, the worst 22.2 ms [M]. Started from the Unreal editor program; **never packaged** | The base. It walks about 315 x 200 m [M] |
| Its last round walk | 45 orders done, **1 failed**: stuck at `church_kerb`, 8 m short (`step8_fixes/round/walk.json`) [M]. The job notes say all walks passed | Repair first thing in LC-1, together with the slow tank view |
| Its place in the game | `APWPlaceGameMode`: no life, no clock, no money, no save. Doors reset on each load | Nothing there can be bought or remembered yet |
| Its people and traffic | `PerfectWorldPlaceLife`: walk lines, give way, look before crossing, umbrellas, braking. In its own words: "no rule of the game knows them" | Good movement, no lives behind it. Keep the movement |
| **Baked level in this worktree** | None. It is in `w-renew`: `Content/PW` 2.0 GB, `Content/Characters` 95 MB, `Content/_Staging` 15 MB [M]. The code of `w-renew` is already part of this branch. The scripts name `w-renew` in fixed text | Copy the folders, give the scripts a worktree setting, build once |
| **Schedules** | `Schedules`: where a person is at any minute, with travel time and exceptions. Strong and tested | Keep as it is |
| `NpcBehaviour` | Work, travel, idle, chat, sleep, yield, from 16 role words [M] | Add roles |
| `NpcScheduleContent` | 18 people, all of Nabapara. **The loader accepts only a fixed list written in C++** [M] | Needs a general loader |
| `IdentityRegistry`, `Relationships`, `Threads` | Written and tested, but **not in `WorldState`, not saved** [M]. `Relationships` also needs an event log that `WorldState` does not hold | Joining them is real work, not a switch |
| `Conversation` | Works and is saved. Content is C++ catalogues for Nabapara people | New people need content from data |
| `AmbientCrowd`, `NeighbourhoodTraffic` | Good ideas, tied to the Nabapara plan. Traffic knows four lanes and 12 vehicles, no turns, no signals, no riding [M] | Keep the ideas; `StreetGraph` and `CityTraffic` are new |
| `Commerce` | Money, bag of 12 slots, 11 goods, 5 shops, opening hours, keeper must be present. Tested, saved | **Money can only come from the weekly allowance.** The save check refuses any other income, and there is no fare, service or wage [M] |
| `GateSites` | Gates can turn active on the clock. Saved | People do not react yet |
| Weather and festivals | Festival dates are in the school calendar. **No weather rule exists** in the core; the three moods are only pictures [M] | New |
| `Doors` | `PlaceDoors()` serves places, unsaved | Enough for public doors. Home doors need saving |
| **Metro models** | Train with cab and saloon, platform, tunnel, stairs, escalator, gates, hall: 37 exported FBX files and a placement list [M]. Well made, **but not the station the owner's picture shows**: beige tiled columns, a flat slatted ceiling, a boxy old train with rust and grime. The owner's picture has a green stone vault, terracotta arches, brass ring lamps, full glass doors at the edge and a smooth modern train. Track, wheels and platform edge are for Line A (1.676 m). **No glass doors, no street entrance.** Not in the game's art list, not in Unreal. `SCHOOL_AND_TRANSPORT_3D.md` 2.2 still says "none"; that is out of date | **Reuse:** car interior layout, stairs, escalators, gates, hall structure, tunnel rings, walking-floor data. **Make new:** lining, glass doors, entrance, Line B track and wheels, clean train with a new front |
| Tram, bus, minibus, stop shelter | Exported with interiors; not in the game's art list [M] | Ready to bring in |
| Riding | **No vehicle can be ridden.** `TransitPlan` and `TransitRide` are only names in a plan | New |
| Renewed fronts, shops, street floor | Scripts exist (`kit_renewhouse`, `kit_renewshop`, `kit_renewstreet`). I found no export folders with these names | Export again |
| Dharmatala models | Scripts for the domed corner store, tram yard office, column, curved mansions' parts. New Market: **no model** | Model it |
| Real map streets | `w-city`: 208 map tiles of 512 m; one walk of 1,049 m in plain colours, worst frame 442 ms. Later work there is unreviewed | Use the map data and the tile builder now. Do not wait for its streamer |
| Schools | Lalkuthi is being built as a level in `w-school` now. Until then every school is played at Nabapara | Reached by tram, step LC-11 |
| Video memory | While the Mahakaran speed test ran, the whole card used 4.1 GB on average and **7.7 GB at the peak**, of 8 [M], other programs included | The main technical risk of a larger area |

## 2. The area

### 2.1 Boundary

The exact outline used for every number below, clockwise from the north-west. The first version cut through Mahakaran itself and left the tank's west side out; this one does not. In the fourth version one corner was pushed out round the mall: 1.8 hectares more, and nothing else.

| East, north (m) | Latitude, longitude | | East, north (m) | Latitude, longitude |
|---|---|---|---|---|
| -2275, 2110 | 22.57405, 88.34788 | | -2012, 500 | 22.55951, 88.35044 |
| -2225, 2165 behind Mahakaran | 22.57455, 88.34836 | | -2012, 700 | 22.56132, 88.35044 |
| -1972, 2088 | 22.57385, 88.35082 | | -2085, 750 | 22.56177, 88.34973 |
| -1972, 1984 | 22.57292, 88.35082 | | -2155, 860 the column | 22.56276, 88.34905 |
| -1744, 1905 Lalbazar Street | 22.57220, 88.35304 | | -2160, 985 | 22.56389, 88.34900 |
| -1733, 1890 | 22.57207, 88.35315 | | -2300, 1020 | 22.56421, 88.34764 |
| -1735, 1644 Bentinck Street | 22.56984, 88.35313 | | -2285, 1120 | 22.56511, 88.34778 |
| -1607, 1441 | 22.56801, 88.35437 | | -2228, 1262 | 22.56639, 88.34834 |
| -1550, 1420 and -1462, 1426 across Chittaranjan Avenue | 22.56782, 88.35493 and 22.56788, 88.35578 | | -2165, 1456 Old Court House Street | 22.56815, 88.34895 |
| -1432, 1400 and -1462, 1322 east of the mall | 22.56764, 88.35608 and 22.56694, 88.35578 | | -2120, 1690 | 22.57026, 88.34939 |
| -1519, 1262 and -1567, 1256 south of the mall | 22.56640, 88.35523 and 22.56634, 88.35476 | | -2330, 1758 and -2335, 1830 west of Lal Dighi | 22.57087, 88.34734 and 22.57152, 88.34730 |
| -1567, 889 S. N. Banerjee Road | 22.56303, 88.35476 | | | |
| -1622, 470 behind New Market | 22.55924, 88.35423 | | | |

**88.4 hectares, 4.74 km round, 1,347 mapped building pieces, 22.2 km of mapped street and path lines** [M], double roads counted twice. "Pieces", because the map work cut long rows and large outlines into plots. Street names follow common use and each passes `NAMING.md`.

**Not all of it is finished to the same level.** The player walks freely on a spine of about **1.8 km** [C]: Mahakaran, Old Court House Street, Jhilmil Para, Esplanade Row, Esplanade, Chowringhee, Lindsay Street, New Market. **One branch is added: Chittaranjan Avenue from Esplanade Row to the last metro gate behind the mall, about 560 m** [C]. Side streets open one block deep. They end at something true: a shut gate, a lane too narrow for the player's business, road works, a parked tram. There is no invisible wall in the open.

The government house grounds west of the spine, the police building on Lalbazar Street and courts are seen from outside only: no name, no emblem, no entry, no joke.

### 2.2 What is real, what is changed, what is invented

| Real map, kept | Changed by 2042 | Invented |
|---|---|---|
| Street lines, widths, outlines of buildings, the tank, the green, the column | Tram runs again on mapped old rails; wires gone; clean paving; trees; solar bus canopies | Jhulbagan, in place of a 4-floor shopping building; Jhilmil Para's new houses; all shop, line and building names |
| Metro tunnels: the east-west line passes under the west side of Old Court House Street, with stations at Lal Dighi and Esplanade [M] | The mapped building ground east of the tank (1717 to 1933 north) is finished as the station garden and entrance | The entrance itself: the map has none at Lal Dighi [M] |
| Six mapped metro entrances round Esplanade [M] | All joined below ground | The passage from the Line B hall to the Line A hall, the inside of Chandni station, and Jhulbagan's own door |
| New Market's outline, about 178 x 203 m with its corners, 25,900 m² [M] | Roof repaired, clear glass, cold rooms below | The stalls and their owners |

### 2.3 Where the new stands

**Homes: Jhilmil Para** (ঝিলমিল পাড়া, after slatted sunshades; name to be checked). South-east corner of Old Court House Street and Ganesh Chandra Avenue, on three mapped outlines that are low in the height data:

| Map building | Ground | Mapped height |
|---|---:|---:|
| t26_24 `5d7777c4c06c` | 1,700 m² | 5.5 m |
| t26_24 `5de196f129dd` | 1,510 m² | 6.0 m |
| t26_24 `1ecf76cc2c84` | 838 m² | 9.5 m |

Together 4,050 m² in a site of about 113 x 80 m. Neighbours are 19 to 33 m high.
**It is not one empty plot.** The box touches 18 other mapped outlines, some of them 13 to 22 m high [M]. They all stay. One matters most: t26_24 `b1e77b8b3928`, 410 m², 6.0 m high, a long low building **between** the chosen plots, where the shared court was drawn. What happens to it, decided now:

| The photo shows | Then |
|---|---|
| A shed or a yard | It goes, and its ground becomes the court |
| A decent old or mended building | It stays as the heart of the court: reading room below, club room above. The court becomes two smaller ones, one each side of it |
| People's homes or a place of worship | Nothing of it is touched, and the homes move to the second site |

**Second site, chosen now:** the low ground behind Lal Dighi, 120 m east of the square, next to the plot of the tower Jafri: t26_23 `7e9ba877a9dc` (1,510 m², 7.0 m) and `f2616edf24ba` (562 m², 3.5 m), together 2,070 m² [M]. It fits two houses in place of four.

**Warning:** heights come from satellite data, and the same data was wrong by 10 m for a mansion in the north. **Nothing is placed until photos show what stands there.** Until then only the **house type** is designed: 22 x 14 m, 7 floors, one stair and lift, two or four homes a floor, entrance on either long side. It fits both sites, so no work is lost. If an old front is found, it stays on the street and the new house stands behind it.

Two slim towers already approved in `RENEWED_CITY.md` 2.3 stand close by and carry the ultra-modern skyline: **Baithak**, 104 m, across the street, and **Jafri**, 88 m, about 220 m to the north-east, beside the second site. They replace mapped buildings of 74 and 68 m.

**Mall: Jhulbagan** (ঝুলবাগান, "the hanging garden", after the *jhul-baranda*, the hanging balcony of every old Kolkata house; name to be checked). **The owner chose Chittaranjan Avenue and a taller building** (`GAME_PLAN.md` section 10, 2027-01-01). The avenue was searched again in the map, from Esplanade to 600 m beyond the area, for every mapped outline over 2,200 m² within 80 m of it. Three stand on the avenue. (A fourth, t26_24 `201e03509b4b`, 2,407 m², lies 48 m behind its beginning; it is a block of about 10 floors, 31 m, and stays.)

| Place on the avenue, centre (east, north) | Ground and height | What it is | Result |
|---|---|---|---|
| **South side, Madan Street to the next cross street** (-1532, 1332), t27_24 `07383f755c06` | 4,020 m², 80 m along the avenue [M]; 4 floors, so about 12 m [C from the floors in the map] | Already a shopping building, by its map tags | **Chosen.** The same use as today, the biggest plot without an old front that we know of, and the metro runs under the road before its door |
| South side, one plot nearer (-1653, 1259), t26_25 `2f683e17cae7` | 4,303 m², 7 floors, about 22 m | One large office block, probably from before 1950 (head's general knowledge, no photo) | No. It is kept and restored |
| Where the avenue begins (-1765, 1206), t26_25 `f428cb2bfe10` | 3,169 m², 19.5 m by satellite | Large old corner block, probably the same age | No. Kept |

Nothing better was found, so the site already measured stays. **No photo of it is in our folders.** What stands there is read from the map only.

**The ground, in map metres.** (-1584.3, 1331.4), (-1513.3, 1368.8), (-1504.1, 1361.1), (-1496.5, 1352.3), (-1480.5, 1333.6), (-1521.8, 1295.5), (-1554.4, 1310.9), (-1571.7, 1318.4), (-1581.5, 1325.4) [M]. It is a wedge: 80 m along the avenue, only 7 m deep at Madan Street and 61 m deep near the east end. The avenue front looks **north-north-west**, the back south-south-east.

| Around it | Distance from the edge of the plot [M] |
|---|---|
| Metro Line A, nearer track | **12 m from the front, under the avenue.** Four real street gates: 75 and 91 m to the west, 87 and 91 m to the east |
| Metro Line B, hall at Esplanade | 546 m in a straight line |
| Tram T2, Esplanade stop | 647 m. The nearest old rail, unused, is 263 m away on Lenin Sarani: a later stop is possible |
| Bus | No bus stop on the avenue in the map. Bus C1 is brought here (4.1) |
| Main walk, Esplanade Row corner | 390 m along the avenue |
| Clock dome, column, Mahakaran | 505 m, about 715 m, about 785 m to its nearest wall [C] |
| Houses across the avenue | 29 to 43 m from our front, 6 to 19 m high |
| Houses behind and beside | 7 to 15 m away, 5 to 21 m high. One modern block of 13 floors, about 40 m, stands 28 m to the east |
| Eye hospital / small place of worship, both south | 24 m / 62 m |

Two small sheds (17 and 28 m²) touch the back line; a photo decides about them.

**How the ground is used** [C]. Distances below are "along" the front from the Madan Street corner and "in" from the avenue.

| Part | Size | Corners in map metres |
|---|---:|---|
| **Street base**, 0 to 16 m | 2,507 m² | (-1558.5, 1338.2), (-1510.7, 1363.4), (-1501.6, 1354.6), (-1486.4, 1334.4), (-1522.2, 1301.4), (-1544.5, 1311.7) |
| **Garden body**, 16 to 47 m | 44 x 32 m, 1,408 m² | (-1548.6, 1336.6), (-1509.7, 1357.1), (-1494.8, 1328.8), (-1533.7, 1308.3) |
| **Tower**, 47 to 100 m | 30 x 28 m, 840 m² | (-1536.6, 1339.6), (-1510.1, 1353.5), (-1497.0, 1328.8), (-1523.6, 1314.8) |
| **Left open** | 1,513 m² | **Garden corner** on Madan Street, 26 m long; 6 m more footpath in front; back lane widened from about 2 m to about 6 m for fire engines and deliveries |

**Why 100 metres.** The head's reading of "may be taller":

| Reason | What it says |
|---|---|
| **The clock dome and the column** | From the foot of the column the dome stands at 70° and its top at 8.2°. The tower stands at 51° to 54°, and its top at 7.3°. It would pass the dome there only above **105 to 111 m**, depending on which side of the foot one stands [C, computed twice]. The dome's own height is not exact, so this is a small margin: the grey test of LC-3c checks it, and the tower comes down a little if it fails |
| **The street** | The avenue is about 30 m wide between fronts. Nobody should stand in front of a 100 m wall: 16 m at the footpath, the garden body 6 m behind that front, the tower 9 m behind it |
| **Old houses and sun** | A thin shadow moves quickly. At noon the shadow is 104 m long on 21 December, 42 m in March and September, 2 m in June, and falls north, over the avenue [C]. A point 90 m away is in it for about 1 hour and a quarter in winter. A broad tower would take half a day |
| **Fire and lifts** | No floor is more than 25 m below or above an **open garden floor** (16, 41, 63, 85 m), where people wait in fresh air. Two stairs in separate shafts, a lift for the fire crew, water tanks at 63 and 93 m. This is our own rule for a believable building; the real code was not checked |
| **The skyline** | It is the third-tallest in this part: Baithak is 104 m, Jafri 88 m. It is broader and greener than both, and the only one you can go up |
| **The RTX 4060** | Height costs little: from the street the tower is one simple shell. What costs is depth of glass and a deep hall, so the great hall still ends at 41 m, and the sky floor is its own small place. To be measured (3.4) |

**What it does to the famous views** [C], eye at 1.65 m, clock dome 34 m:

| Standing at | Clock dome | Tower | Judgement |
|---|---|---|---|
| Crossing, 66 m from the store (owner's picture) | 52° from north, top at 26° | 45° to 48°, top at 9° | **Hidden behind the store,** whose wall stands higher than that |
| Foot of the column | 70°, 8.2° | 51° to 54°, 7.3° | Beside it, 16° of sky between, and lower |
| Middle of the bus ground | 66°, 10.0° | 49° to 52°, 7.7° | Beside it, and lower |
| Tram lawn | 147°, 11.4° | 61° to 64°, 10.2° | Another direction |
| Lal Dighi, east walk | 172°, 1.9° | 135° to 138°, 7.2° | Seen over the roofs, far from Mahakaran's front. From there it is the sign "the new side is that way" |
| **Maidan, on one line south-west of the dome** | 45° | 44° to 46°, behind it | **The honest price.** From about 270 m away the tower's top stands above the dome: 0.4° at 300 m, 1.5° at 450 m. A few steps to one side and they are apart |
| The avenue, 200 m before it | behind us | 68° to 76°, 23° | It fills the south side of the sky. This is its own picture |

**Checked by photo before anything is modelled:** (1) the building on the plot from the avenue, Madan Street and the back lane: nothing old, nobody's home, no worship; (2) the real height and cornice of the five nearest houses; (3) the two sheds; (4) **the city's own list of protected buildings,** for the plot and its neighbours, and any height rule. Nobody has looked at it yet. If an old front is found, it stays as the street front and the tower keeps its place behind it. If people live there, the question goes back to the owner; the mall does not move by itself. Real names of building, shops and owners never appear.

**The people who trade there today** [P]: in our story they came back. Twelve small counters on the ground floor and first floor are kept for them at the old rent, one of them run by someone who has stood in the same spot since 1999.

**What stands on the Chowringhee plot now.** Nothing new. **The present white block stays** (t26_25 `d052d1456d89`, 1,284 m², between the old grand hotel and the old corner row) and is restored plainly: same outline and height (22.5 m by satellite, about 40 m by a photo; decided by photo), clean lime-white walls, mended windows, plants on the sills, no sign and no real name. One sees it from outside only, in LC-5. The two lanes stay. The old arcaded corner row beside it is restored as before; **the map draws that row wrongly**, as small loose pieces, so it needs the photo in section 10.

**The bus ground stays a bus ground, now all of it,** 818 to 967 north. No pit, no roof garden, no building over it. The short passage under the avenue is dropped. The low round-ended building at its north end (about 500 m², 4.5 m high; the map cuts it in three) is checked by photo in LC-5: if sound it becomes the ticket office and tea room, if a poor shed it gives way to shade trees. Buses share the edge with the trams like this (real one-way streets, all joined in the map [M]):

| Movement | Way |
|---|---|
| **In** | From the avenue, westbound side, at (-2134, 983), down the west lane |
| **Bays** | 4 slanting bays between 825 and 895 north, under three canopies of 42 x 9 m. The north part, 902 to 967, is the waiting garden |
| **Out** | East by the link at 896 north, **across the tram rails at a signal where the tram always goes first**, up the east lane to the avenue at (-2038, 965), over the gap to the eastbound side, to the main crossing, south on Chowringhee |
| **Trams** | Their loop stays where the rails are, east of the bays |
| **On foot** | The mapped metro gate at (-2004, 844) joins the bus ground to the Line A hall below, so bus, tram and both metros are reached without crossing a road |

**The covered way to the mall.** The nearest hall is Line A, under the avenue. Real gates stand 75 to 91 m off at both ends of the plot, so the real station lies under this stretch of road; its exact hall and depth are not known. We draw the hall between those four gates. From its ticket gates to Jhulbagan's lower door is **about 25 m** under the footpath, at hall level, 6 m down, 5 m wide, with a level floor [C]. The mall's own lower floor keeps 18 m away from the nearer track. Working name of the station: **Chandni**, after the market quarter round it (to be checked).

**How one comes there from Lal Dighi:** Line B to Esplanade, **105 m of bright passage** from the Line B hall (-2029, 1012) to the Line A hall (-1943, 951), then one stop of Line A, 620 m [C from the mapped tunnel], about 62 seconds. Or on foot from Esplanade up the avenue once LC-5c is built, and by bus C1 from LC-7. The old plan of a 245 m walkway to Chowringhee is dropped.

**The bus stop** is a real bay in front of the mall: 35 m long and 3 m deep. The near side of the avenue is one-way towards Esplanade and traffic keeps left, so the doors open onto our footpath [M]. Between the bay and the shop windows there are still 7 m of footpath and 4 m of arcade.

### 2.4 Rules for the mix

These add to `RENEWED_CITY.md`. **One thing is changed, and it is listed:** that file (2.3) asks a new house in a gap to match the lower neighbour's cornice within 0.4 m. Here this stays true for the street front, but a part set back behind it may be taller.

| Subject | Rule |
|---|---|
| **Tall** | Over 30 m only where the map already has a building of 60 m or more: Baithak and Jafri. At least 120 m from Mahakaran, the post office and the column. **One exception, from the owner's choice:** Jhulbagan, 100 m, where the map has a building of 4 floors, about 715 m from the column and 505 m from the clock dome. Its tower is 30 x 28 m, a little more than the 24 x 24 m of slim towers in `RENEWED_CITY.md` 2.3, because two stairs and six lifts need the room. Its street base keeps the cornice line |
| **Middle** | **Street front: cornice within 0.4 m of the lower neighbour,** as in `RENEWED_CITY.md` 2.3. Behind it, set back at least 6 m, up to 8 floors or 26 m, and only as high as cannot be seen from the opposite footpath. Each design carries that sight line as a drawing |
| **Low** | Round the tank, along the Mahakaran front, round the column, on the Maidan side of Chowringhee: nothing new above 4.6 m |
| **Old meets new** | The old front always stays on the street. New work is behind it, below it, or one light room on top. Between an old wall and a new one: a 1.2 m glass or garden joint. Same cornice line for the first 6 m of depth |
| **Every street view** | Something from before 1930, something from 1950 to 1990, something after 2025, and somebody living there |
| **Materials** | Old: lime, brick, teak, iron, red oxide. New: pale lime concrete, terracotta screens, timber, clear glass. No mirror glass |
| **Green** | Shade tree every 8 m where the footpath is over 3 m. Each new home has a planted balcony. New roofs: half garden, half solar |
| **Signs** | Bengali first, English below. Hindi or Urdu where the street has it. All names invented. No screen over 2 m² on a street; none on an old front |
| **Light** | Warm lamps, 2700 K. Shops brightest at eye level. Towers 18 to 30% lit |
| **Gate teal** | Small working devices only, as in `RENEWED_CITY.md` 2.2. School campuses may be bolder |
| **Upkeep** | Swept, dry, mended. 1 wall in 15 due for paint, 8% of fronts under repair. One sweeper, one gardener and one repair crew are at work in every place every day |

**Two conflicts settled here, open to correction.** (1) Names: this plan uses **Dheu Metro**, **Ghanti Tram** and **Pothik Bus** from the transport plan; "Patal Path" and "Pathrail" in `RENEWED_CITY.md` are dropped. (2) Colours: no teal paint on vehicles, as `RENEWED_CITY.md` says. Tram bottle green and cream, bus cream and red, metro pearl and brick red.

## 3. Places

### 3.1 What each place is

| | Jhilmil Para | Jhulbagan | New Market | Metro | Bus and tram |
|---|---|---|---|---|---|
| **Look** | Four houses of 7 floors round a garden court; slatted shades, terracotta screens, ferns; one old front kept on the street if there is one; a club ledge with a carrom board | Tall clear glass behind deep planted verandas and terracotta louvres; a street base of brick, lime and arches; a great hall 41 m high, open gardens between three stacks of glass, a sky floor (3.4) | Red brick, green louvres, iron and glass roof, stone floor, striped awnings (owner's picture `23_new_market_inside`) | Terracotta reliefs, green stone, brass ring lamps, glass doors at the platform edge (owner's picture `17_metro_station`). Reliefs of river, loom, kites, trams: **no goddess face** | Timber and glass canopies 42 x 9 m; grass tram track; cream shelters |
| **Size** | Site 113 x 80 m; 4 houses, 56 to 112 homes [C] | Plot 4,020 m²; 18 floors above the street and one below; 100 m; about 23,000 m² of floor [C] | First hall 60 x 14 m with 24 stalls; whole outline later | Platform 180 x 9 m; hall 40 x 16 m | 4 bus bays, 2 tram tracks |
| **Rooms that open first** | Court, one stair and lift, one family flat (3 rooms), roof garden, reading room, club room | Food hall of 6 counters (LC-3a); ground and first floor with 8 shops (LC-3b); equipment yard, first garden (LC-3c); sky floor (LC-5c) | One hall, 24 stalls, 6 worked by people one can talk to | Entrance, hall, both platforms, train | Waiting canopy, ticket window, vehicle inside |
| **Hours** | Court always; reading room 08:00 to 21:00; roof 06:00 to 21:30 | 10:00 to 22:00; food hall from 08:00; sky floor 06:00 to 21:30 | Mon to Sat 09:00 to 20:00, Sun 09:00 to 14:00; flowers from 06:00 | 06:30 to 22:45 | Bus 05:00 to 23:00, tram 05:30 to 22:00 |
| **Buy** | Tea, milk, vegetables from a cart | Clothes, books, toys, art supplies, plain gear | Flowers, sweets, bakery, cloth, spices, fish, second-hand books | Ticket, pass | Ticket from the conductor, snacks |
| **Work, from 16** | None | Print shop and label maker, first floor; packer in the equipment yard; clinic desk, second floor (later) | Helping for thanks, not wages | Tea stall at Lal Dighi | None |
| **Eat** | At a friend's home | Food hall | Bakery tables, tea | Nothing on the train | Tea stall |
| **Meet** | Carrom, roof evenings, lending club | Steps round the indoor pond, board-game table, open stage on Fridays | Regular stallholders | The same commuters on the same train | The stop's regulars |
| **Repair** | Cycle corner | Phone and headset bench | Watch, umbrella and shoe menders | - | - |
| **Watch** | Cricket in the court, rain from a balcony | Film, music, dance practice | Morning unloading, baker at work | Trains | Trams turning |

**Useful without money.** Each place has a free seat, drinking water, a toilet, shade, something to watch and somebody to talk to. No guard asks a poorly dressed person to leave.

**Worship.** The mosque at the Dharmatala crossing and the church at Lal Dighi: outside only, kept clear of stalls, no activity marker.

### 3.2 Names, all proposals, all to pass the name filter and a Bengali reader

Roddur Cabin (tea and cutlets), Khata Ghar (books and paper), Bunon (cloth), Kathbiral (toys and games), Shalik Clock House (watches), Jhinuk Talkies (cinema), Moydar Gondho (bakery), Ful Tola (flower row), Tarjontro (phone repair), Chhatar Daktar (umbrella mender, "umbrella doctor"), Shaan Ghar (gear shop, "whetstone house"), Chandni (metro station, after the market quarter).

### 3.3 Prices

All go through `Commerce` as whole paise, with a quote first; new amounts carry a currency id from data, and no code assumes rupees (`MONEY_AND_ESSENCE.md` 3.4). Existing prices stay. New ones are [E] and are starting values: **wages, big prices and energy stones are decided in `Docs/MONEY_AND_ESSENCE.md`**, and where the two differ that file wins. The rupee is the only money in the city:

| Thing | Rupees | | Thing | Rupees |
|---|---:|---|---|---:|
| Tea, existing | 25 | | Cinema, student | 120 |
| Rasgulla, existing | 30 | | Cotton shirt | 650 |
| Bakery patty | 45 | | Used book / new book | 80 / 220 |
| Plate lunch | 90 | | Umbrella mended | 60 |
| Food hall meal | 160 | | Phone screen mended | 450 |
| Flowers, bunch | 40 | | Watch battery | 90 |

Weekly pocket money today is 120, 150, 300, 600 or 1,200 rupees by household. **On 120 a week the city must still be enjoyable,** so a test checks that one full, interesting Saturday costs 40 rupees or less.

**Work at 16 follows `STORY_AND_AWAKENING.md`:** three small jobs in Class XI (**tea stall, print shop, clinic desk**), at most **two shifts a week, only one of them on a free day**, 2 hours on a school day and 3 on a free day, finished by 20:00, nothing dangerous, never needed for the story. In the story the first paid work belongs to early 2043; the rule is built in LC-3b and opened by the story. **Pay depends on the job.** The flat 35 rupees was declined by the owner. Ten safe jobs around dungeons stand beside these, under the same two shifts a week (owner, 2027-01-01). These limits are for the time before the awakening. Rates, limits and danger rules are in `MONEY_AND_ESSENCE.md` section 6; this file adds only the places: the **label maker** works in the print shop of Jhulbagan (LC-3b), the **packer** and later the **stock keeper** in its equipment yard (LC-3c), the **stone counter** in the Stone House at Esplanade (LC-5).

**Stock.** Every shop item has a daily number that is brought in the morning: for example 24 patties, 40 plate lunches, 6 umbrellas mended. Named people and regulars buy from the same number as the player. At two left the keeper says so; at none, people take their second choice or come back tomorrow. Goods that are needed (water, bread, notebook, medicine) never run out for the player.

**What commerce needs.** Three new kinds of receipt: **wage**, **service** (meal, repair, film) and **fare**. The present validity check proves that all income is allowance, so it must be rewritten with its tests. New text form `pw.commerce/2`, written only once a life has such a receipt; older saves keep their exact bytes. Clothes and large things do not go in the 12-slot bag; they go to the wardrobe or home, which is later work. Until then shirts are sold for delivery and shown as "waiting at home".

### 3.4 Jhulbagan, the tall glass mall

**In one picture.** Three stacks of glass stand one on another, each a little slimmer and each pushed a little to the side, like the balconies of an old lane. Between them lie open gardens with real trees, 41, 63 and 85 metres up, and long plants hang down from each garden over the glass below. At the foot there is no glass wall but arches of brick and lime, a bench, a tea smell. A brass and glass lift climbs the side that looks to Esplanade. It is plainly of 2042, and it could stand in no other city.

**Outside**

| Part | Design |
|---|---|
| **The kind base**, 0 to 16 m | Three floors of hand-made brick and lime with tall arches; a covered walk 4 m deep and 4.2 m high; teak shop windows; canvas blinds; seats in the thickness of the wall. Main cornice within 0.4 m of the lower neighbour, measured by photo; 16 m is the working value. No blank wall longer than 6 m, on the lane side either |
| **Garden corner**, Madan Street | The narrow end of the wedge is given to the street: three shade trees, a shallow rain pond, free water, the bus shelter. Open day and night |
| **First garden**, 16 m | On the roof of the base, about 1,100 m², like a terrace over the avenue |
| **Garden body**, 16 to 41 m | Clear glass **behind** hanging verandas 2.4 m deep, round the great hall |
| **Wind garden**, 41 m | An open floor 6 m high between body and tower. The breeze goes through, and the sky shows through the building |
| **Tower**, 47 to 85 m | 30 x 28 m, two glass parts with the **rain garden** at 63 m between them. The upper part stands 1.5 m further out towards the avenue, so the tower seems to lean and listen |
| **Sky floor and crown**, 85 to 100 m | Trees under a light roof of timber and solar glass that folds like a paper kite. No name, logo or screen on top. One red lamp for aircraft |

**Sun and heat.** Each side differs, because each has another sun.
- **The avenue side, north-north-west:** hardly any strong sun except late on summer days. The clearest glass, so the street sees life inside.
- **The Esplanade side, west-south-west:** the hard sun from two o'clock. Deep verandas, the thickest hanging plants, and movable terracotta louvres made like *khorkhori*, the old shutter. They close from 13:30 to 17:30. **This is the face one sees from Esplanade, so the face of the tower is green and clay.**
- **The back, south-south-east:** high sun. Verandas throw their own shade; solar glass above eye level. Fixed slats below it, so nobody looks down into the hospital or the court of the place of worship.
- **The east side:** stores, stairs, service lift, small windows.

All glass has a fine white dot pattern drawn from *alpona*, thick at the top and open at eye height: less heat, and birds see it. Warm air rises through the hall and leaves at the wind garden. Setbacks, arcade and trees break the wind that falls down a tall front.

**Rain.** Roof water runs from garden to garden and then down six brass chains in glass tubes into the pond of the great hall: **when it rains outside, the chains sing inside.**

**Gate energy, tamed and teal.** Small working things only, as the city rules ask (`RENEWED_CITY.md` 2.2 and 6):
- **The heart of each lift:** one still-glass rod, 0.35 x 1.2 m, whose bands empty going up and fill coming down. The sky lift's rod is the one people remember: by night one teal spark climbs the dark side of the tower.
- A bead at each planter's water valve, lit while it drinks.
- A charging shelf for phones and cycle packs by the lower door, free for 20 minutes.
- Trays of settled stones behind the glass of the stone desk.
- Dark rods in the lamp necks. No teal glass, paint or sign.

The electricity comes from energy stones; still-glass only stores it. Who pays, and what happens when stones are scarce (fewer lifts, less cooling, windows dark at 21:00), is in `MONEY_AND_ESSENCE.md` section 2.

**Day and night.** By day leaves, clay and sky. At golden evening the louvres open one after another and the Esplanade side glows from inside. By night it is a stack of warm lanterns, 2700 K, 18 to 30% lit, with three dark bands of leaves and small lamps along the garden edges; the base is brightest at eye level. In rain the avenue carries long warm lines. No colour show. The south side is dim after 22:00 for the hospital.

**Floor by floor.** 18 floors above the street and one below; about 23,000 m² [C]. Heights are above the street. The lower floors keep the levels of the earlier design, so no room is planned twice.

| Floor | Level | What is there | What the player does | Opens |
|---|---:|---|---|---|
| **-1 Metro floor** | -6 | Door of the covered way; **food hall** of six counters and 120 seats; free water, toilets, lockers, charging shelf | Eat, share a table, charge, shelter from rain or a Gate alert | **LC-3a** |
| **0 Great hall** | 0 | Pond, kadam tree, wide seats as steps, Friday stage; books, flowers, tea; **gear shop** | Sit free of charge, read, meet, buy, look at real gear | **LC-3b** |
| **0, back side** | 0 | **Equipment yard** with its own door to the lane; **stone desk** | Work a packing shift; watch stones being counted | Yard **LC-3c**, desk **LC-5c** |
| **1 Cloth and paper** | +6 | Cloth, games and toys, art supplies, **print shop** | Buy, try the board-game table, work a shift | **LC-3b** |
| **2 Mend and care** | +11 | Eight open repair benches where one can watch. Quiet side with its own lift stop: **clinic** of four rooms and a desk | Have a phone, watch or umbrella mended, learn to solder or sew, work at the clinic desk | LC-9 |
| **3 First garden and play** | +16 | Garden terrace; inside carrom, table tennis, one badminton court, climbing wall, dance floor | Sit among plants above the avenue; play, practise | Garden **LC-3c**; rooms LC-9 |
| **4 Cinema** | +23 | Two halls of 90 seats, a room within a room | Watch a short film made for this world | After LC-12; first on the cut list |
| **5 Study and work** | +31 | Free reading tables, group rooms, a quiet room | Study before an examination, join a group | LC-9 |
| **6 Small makers** | +36 | Twelve little studios: sound, maps, toys, tailoring, games | Visit a maker, place an order, later have a studio of one's own | After LC-12 |
| **7 Wind garden** | +41 | Open garden, glass floor ring over the hall, lift change | Look down into the hall and out to the city at once | **LC-5c** |
| **8 to 11** | +47, 51, 55, 59 | Workshops and offices for rent | As an adult: one's own workshop, office or firm, with a street door plate | After LC-12, with adult work |
| **12 Rain garden** | +63 | Small garden with ferns, water tank, seats | Quiet place for the people who work here | With floors 8 to 11 |
| **13 to 16** | +69, 73, 77, 81 | Guest rooms for patients' families and for climbers from other towns; two floors of firms | Visit someone; later rent a floor | After LC-12 |
| **17 Sky floor** | +85 | Trees, grass, tea counter, telescope, seats on all four sides. **Free entry** | See Mahakaran, tank, tram lawn, column, clock dome and Maidan in one turn; an evening with a friend | **LC-5c** |

Every floor has free seats, water and a toilet. Two stairs reach all of them; a wheelchair can go everywhere. Nobody must buy to stay, and the cheapest plate and the best view are for everyone. **Floors that are not open yet are honest:** lit verandas and plants seen from the hall, and a small board with the month. Their lift buttons are covered. No door pretends.

**The lifts.** Three glass lifts with brass frames in the great hall, -1 to 41 m. **Two sky lifts** on the Esplanade side, street to 85 m: blind brass shaft to 16 m, then glass and the falling city, at 4 m a second, about 25 seconds [C]. One service lift, also for the fire crew.

**Three places for the dungeon economy.** All names, prices, grades, wages and limits are in `MONEY_AND_ESSENCE.md`; only the rooms are described here.

| Place | What it is | For a pupil, before the awakening | For everybody awakened |
|---|---|---|---|
| **Gear shop**, ground floor, working name *Shaan Ghar*, "the whetstone house" | Oak racks, leather, a mirror made by camera. Plain goods for everyone: boots, gloves, rope, lamps, bags. Graded pieces in a closed case, each with its maker's card | Buy plain goods; hold blunt pieces; hear who made what. Later the "maker's shop help" job in the front room | Graded gear, sold by the shop rule of that file, once gear exists in the game |
| **Equipment yard**, back of the ground floor, glass wall to the hall, its own door to the lane | Store of a crew supplier: shelves of field kits, rope, lamps, water. Blue line and green tags | **Packer**, and **stock keeper** from Class XII: two of the ten student jobs. Nothing fresh, sharp or loose is ever brought here | Collects a packed kit before a climb |
| **Stone desk**, beside the yard's street door | A small branch of the Stone House at Esplanade: a counter behind glass, scales, this week's price, a dial with the city's days of light. **It is an exchange from stones into rupees and nothing else:** nobody can buy or bet on stones here | Look, ask, learn to count lines. Nobody owns or sells a stone before the awakening | Sells numbered stones at the posted price |

The **label maker** works in the print shop on the first floor, as already written there. A player who never climbs has the same use of every floor, and can one day own the shop, the yard's contract or a workshop upstairs.

**Glass that a RTX 4060 can carry.** Glass is the danger of this building. Rules [P], to be measured in the grey test before any fine modelling:

| Rule | Value |
|---|---|
| **Three kinds of glass** | (1) **Real see-through glass,** one thin layer, only within 15 m of the player: shop windows, entrance, lift, edge of the sky floor. (2) **Picture glass** beyond that: solid, with a room drawn behind it by the material. (3) **Shell glass** for the whole outside from the street: solid, part of one simple model |
| Layers | At most two see-through layers in any line of sight. **Gallery railings are iron and teak, not glass** |
| Dot pattern | Solid dots in the material. No extra layer |
| Reflections | No planar mirror here; the one mirror of the city stays at Lal Dighi. Lumen at the normal setting; glass shines at roughness 0.08 or more, floors at 0.25 or more. Pond: 0.05, at most 60 m² |
| Light bending | None. Edges get a pale green line |
| Hall | 41 m high and no more. Floors 2 to 7 as seen from below are one light model with painted rooms and at most 12 moving figures |
| **Tower above 47 m** | From outside: one shell in three distances, hanging plants as cards beyond 60 m. Inside: floors 8 to 16 do not exist until their step |
| **Sky floor** | Its own small place. The hall is not loaded while one stands there. The city below is a far shell: the built places at middle detail, all other roofs plain from the map, haze from 1.5 km. At most 40 figures drawn in the streets, as dots that walk |
| **Changing between them** | In the sky lift's blind shaft below 16 m, so nobody sees it and there is no loading screen |
| Inside and outside | Never both at full detail. From the street only the ground floor is a real room |
| Limits [E] | See-through layers 1.5 ms, reflections 2.5 ms, whole frame 16.6 ms at the picture setting of Mahakaran; 300 MB of card memory for the hall above the underground place; the sky floor no more than Lal Dighi uses today |
| If too slow | Picture glass from 8 m; reflections at half size; lift glass becomes a brass grille; painted rooms lose their figures; sky haze from 900 m. Plants and people go last. **The height is never the first cut: it costs least** |

## 4. Transport

### 4.1 First lines

| ID | Line | Stops | Length | Ride |
|---|---|---|---:|---:|
| `line.kolkata.metro_b` | Dheu Metro B (the transport plan calls the first stop "Mahakaran") | **Lal Dighi, Esplanade**; then Sealdah, Howrah | 0.97 km of mapped tunnel between the two [M] | 90 s in motion, charged 3 min |
| `line.kolkata.tram_t2` | Ghanti Tram T2 | **Lal Dighi, Jhilmil Para, Esplanade**; later north by Lalbazar Street and the mapped working track to the Lalkuthi school stop | 1.14 km on mapped old and working rails, one joined path [M] | 6 min |
| `line.kolkata.bus_c1` | Pothik Bus C1, **one loop in one direction** | **Lal Dighi, Jhilmil Para, Chandni** (bay before the mall)**, Esplanade, New Market** (45 m from the market's west side), then back by Chowringhee, the avenue, the west circle and the north side of Old Court House Street, round the tank | **6.1 km** [M], because most of these streets are one-way | about 15 min out, 13 min back [C] |
| `line.kolkata.metro_a` | Dheu Metro A | **First part, LC-3.0: Esplanade, Chandni.** Later north to Shyambazar for Nabapara | 0.62 km of mapped tunnel; whole line 5.1 km | 62 s in motion, charged 2 min; whole line 9 min |

Speeds and stop times are those of `SCHOOL_AND_TRANSPORT_3D.md` 4.2. That plan puts tram T7 first. **Here the metro comes first** because much of its structure can be reused, a tunnel needs no street around it, and it starts at the one finished place. T7 follows later.

**How the bus reaches the mall** [M]: from Esplanade Row East 60 m on along Lenin Sarani, left by Bentinck Street, right onto the far side of the avenue, over the gap at the cross street behind the mall, and back along the near side past its front. That is 1.0 km more than the old loop. All joined and allowed in the map; no ban on turning is mapped there. **To be tested in LC-7:** the turn at the gap is tight (the two sides are 17 m apart), so a 9 m bus, and a signal. If it fails, the bus stops where the avenue begins and people walk 400 m or take the metro one stop.

**Honest gap:** the train model belongs to Line A, on wide 1.676 m rails. Line B has 1.435 m. New for Line B: wheels, track, glass platform doors, lining, entrance, and a clean train with a new front (section 1). The same wide-rail parts, cleaned, then serve Line A in LC-3.0. **The owner approves one picture of the station before the level is built.**

**Who decides what in traffic.** `StreetGraph` holds the lanes, `TransitPlan` the timetable, and a new core part, **`CityTraffic`**, everything that moves on the road: lane order, who goes first at a junction, signals with a walking phase, zebra crossings, turning, no overtaking except past a stopped bus, parking and pulling out, the stop bay, and the tram. The tram has priority everywhere except over people already on a crossing. Left-hand traffic, real one-way streets. Its test is one full fast day without two vehicles in one place and without anybody waiting more than 4 game minutes at a clear junction. It passes before the bus is made (LC-7).

### 4.2 Timetable, fares, passes

| | First, last | Rush | Day | Evening | Cash | Student |
|---|---|---:|---:|---:|---:|---:|
| Metro | 06:30, 22:45 | 4 min | 7 | 10 | 10 | 5 |
| Tram T2 | 05:30, 22:00 | 10 | 15 | 20 | 7 | 4 |
| Bus C1 | 05:00, 23:00 | 10 | 15 | 20 | 8 | 4 |

Rush is 08:00 to 10:30 and 17:00 to 19:30 on weekdays. The monthly student pass is 110 rupees for bus and tram. With no money, the "pay later" slip works once a day, without interest or shame. Bus C1 runs less often than the transport plan's city bus because its street is short and would fill with buses.

### 4.3 From stop to stop

1. **Find.** A board shows line, next two departures, fare, crowding and arrival time. Always before paying.
2. **Pay.** Metro: card at the gate. Tram and bus: the conductor comes to you. Once per trip; receipt on the phone.
3. **Wait.** Sit, talk, watch, or press Wait.
4. **Board.** Doors open for 20 real seconds and never shut on anyone.
5. **Ride.** Walk, sit, stand, look out. Or press Arrive: same minutes, same fare.
6. **Leave** at any stop.

The world clock stands still in the vehicle and is charged at each stop reached. The game saves at the stop before paying; a ride is never saved halfway.

**Inside a moving vehicle** there is one method for metro, tram and bus, the one of `SCHOOL_AND_TRANSPORT_3D.md` 7.2: **the vehicle really moves**, and the player walks on a floor plan kept in the vehicle's own coordinates, not on a moving mesh. The idea of a standing train with a moving tunnel is dropped: it would prove nothing for the tram, and platform and waiting people could not leave and arrive honestly in the window. The method is proven with plain boxes before any model is made (LC-1, sub-step 2). What LC-1 does **not** prove: a vehicle among other traffic, and loading the city while riding. LC-6 and LC-7 prove those.

**Crowding** comes from line, hour and stop: quiet, seats taken, standing, packed. At packed, the next one is always offered.

**Delays** are a pure result of world seed, day and line: on 1 day in 12, one line runs 5 to 12 minutes late [E]. Heavy rain adds 3 to tram and bus. A Gate alert can turn a bus the long way round. The board says so first, and the school accepts a delay slip.

### 4.4 Time in the street

**Decided by the owner:** one game minute lasts 10 real seconds while walking freely outdoors, **in every outdoor place, Nabapara included**. This also answers number 7 of `KOLKATA_CITY_PLAN.md`. Inside open places such as the metro halls and the mall the same rate runs, so that going through a door never changes the clock [P]. The rate belongs to the place, in the core and with a test; no screen may change it. Then:

- Everybody, player and NPC, walks **14 m in a game minute**. 500 m costs 36 minutes.
- A 4-minute wait is 40 real seconds.
- Rides charge their true minutes.
- A whole day of 24 hours with nothing skipped lasts 4 real hours; 16 waking hours last **2 hours 40 minutes**.
- The story plans a lived day of about 14 real minutes. That stays possible: 14 minutes of free walking are 84 game minutes, and lessons, work, rides, waiting, meals and sleep are scenes with a stated price in time. Nobody has to live through 2 hours 40.

So riding is quicker than walking by the clock, which is right. **The flaw:** a bus seen in the street also moves at real speed, so somebody following it on foot for the whole line would see it arrive later than its timetable. The board at the stop where the player stands is always right. That is the promise, and nothing else is promised.

### 4.5 Home, school, and places not built yet

- **Home.** Nabapara stays the normal start and the home of every present life. Its stop leads to Esplanade by Metro A, entered through a short scene until that line is built. **Decided by the owner: a new life from a comfortable family may also begin in Jhilmil Para.** It comes after LC-9, as a choice in creation, never forced; it needs its own flat, neighbours and way to school, and present lives do not move. Comfortable means household ranks 3 and 4: three rooms there cost 38,000 rupees a month, which rank 2 cannot pay (`MONEY_AND_ESSENCE.md` 8.1 and 8.2, a proposal).
- **School morning begins at home, in Nabapara,** not at Lal Dighi: the short Metro A scene to Esplanade, then the real lines from there. School gates open at 09:30 and assembly is at 10:00 [M]. Players choose among twelve schools:

| School | What the player gets in LC-11 |
|---|---|
| Lalkuthi | The whole way: home, Metro A scene, tram T2 north, the campus level |
| The other eleven | The right board and line for that school, the same walk and wait, an honest short travel scene with the true minutes and fare, and arrival at the place where that school is played now (Nabapara, or its own campus once built). Nothing pretends to be a campus that is not there |

  The exact plot of Lalkuthi is not chosen; 11 hectares will not fit among real houses without an invented site.
- **Everywhere else.** A line board may list only stops that can be visited. Other stations are drawn on the map in grey with "not open yet". No fake doors.

## 5. People

### 5.1 Three levels

| | Named people | Regulars | Crowd |
|---|---|---|---|
| **Who** | Written by hand: name, home, family, work, habits, wants | Made by rule: same face, home door, job and habits every day | Nobody in particular |
| **How many** | 48 in the whole game at first: 18 in Nabapara now, **30 new here**. Hard limit 64, as `SYSTEMS.md` | **420** in this area [E] | Up to 240 worked out near the player |
| **Where they are** | `Schedules`, always, anywhere | A day plan from seed, person, day and weather | A place on a street at a minute |
| **Memory** | Relationship, up to 32 memories, story | None until something matters. Then they become **known** and keep a relationship and a name. Up to 120 known | None |
| **Talk** | Full conversations | Short talk that fits job, hour, weather and how well you know them | One line, never recorded |
| **Shop, ride, queue** | Yes, for real | Yes, for real | Only looks like it |
| **Saved** | What changed | Only the known ones | Nothing |

**First twelve new named people** [P], names to be checked: Nasreen Laskar, flower seller; Gopal Adhya, sweet maker; Ronnie D'Cruz, baker; Imtiaz Gazi, watch mender; Tapati Hazra, tea stall at Lal Dighi; Jhumur Naskar, tram conductor; Shefali Mondal, station officer; Biman Kundu, caretaker of Jhilmil Para; Lakhi Soren, gardener; Mitali Dutta, reading-room keeper; Arko Rakshit, 16, neighbour and cricketer; Tiyasha Nandy, 17, weekends at the print shop. Two surnames were changed because Bagchi and Pal already belong to people of the story. They live in real homes of the area or come by metro. At least half know one another.

### 5.2 A day, by rule

Each person has fixed parts of the day (work, school, family meal, sleep) and **free windows** between them. In a free window the person picks one thing at a time by the rule below. **The numbers are a first proposal [P]**; they were tried on paper with a small script (`D:/PWWork/living/day_choice_paper_test.py`), and the days it gave are in section 8.

**Needs,** 0 to 100, for named people and regulars alike:

| Need | Grows an hour | Falls by |
|---|---:|---|
| Food | 8 | Snack 30%, tea 35%, full meal 80 to 90% |
| Rest | 3; 7 while working | Bench 40%, reading 50%, nap 70%, sleep to 0 |
| Company | 4 | Talk 60%, carrom 70%, cricket 80%, family supper 60% |
| Errands | a list with a day on it: 60 on its day, 10 more each day late | Doing it |

**Likes.** Each person has up to six, from -20 (avoids) to +22 (loves): sport, game, book, tea, garden, quiet, walk, music, shop, cinema. **Money.** Each has a purse for the day, from their own household; what costs more than is left is not possible. **Friends.** Ties, below.

**Score of each thing that is open, in reach and fits before the next fixed part:**

| Part | Points |
|---|---|
| Each need it helps | need x need / 100 x the share it takes away |
| Liking | the person's number |
| A friend is there | 8 to 15, by the tie; 25 if they agreed to meet |
| Walk | minus half a point a minute; nothing further than 25 minutes |
| Price | minus 30 x price / purse of the day |
| Open air in rain | minus 25; in heavy rain minus 40 |
| Done already today | minus 15 each time |
| Chance | -4 to +4, fixed by seed, person, day and hour, so a reload gives the same answer |

The highest wins. Below 10 points the person stays and does something small there: looks at the water, folds a paper, waters a pot, calls somebody.

**Ties between regulars.** Two people who share a counter, bench, court or train for 10 minutes gain 2 points, once a day. At 20 they nod, at 40 they chat, at 60 they are friends: they sit together and count as a friend in the score. Each regular has at most 6 ties. On a day when both are tired (rest over 70), 1 meeting in 40 becomes a quarrel: minus 25, they keep apart for 3 days, and then it mends by 5 a day, or sooner if a common friend brings them together. Ties are saved; 420 people with 6 ties each are about 10 KB.

**Test against walking dolls.** In a fast core test of 30 days it is a **failure** if any regular has a day with fewer than 4 different actions, or spends more than 35% of free time walking or standing without purpose, or has the same free windows 3 days in a row, or if nobody in the whole area made a friend, quarrelled, bought the last of something or changed a plan because of rain.

| What | Rule |
|---|---|
| **Opening hours** | Nobody walks to a shut shop. A keeper who is late opens late, and the board says so |
| **Weather** | New rule `CityWeather`: one of clear, hot, cloudy, rain, heavy rain, fog for each 3 hours, from seed, date and season. Rain: umbrellas, arcades, mall and metro fuller, carts covered, cricket off |
| **Festival** | From the school calendar. Puja week: lights, shopping before, late trains, empty offices. The player sees lights and people, no worship scene |
| **Rush hour** | 3 in 5 workers travel in the two rush periods |
| **Shopping** | Named people and regulars have a list on set days, and go to the shop that sells it. They take turns at the counter with the player and buy from the same daily stock (3.3) |
| **Commuting** | A trip is walk, wait, ride, walk, from the real timetable. If the line is late, they are late |
| **Goals** | Each named person has one thing they want this term, such as a second stall, an exam or a lost letter, told through `Threads`. It moves on without the player and never fails because the player was away |
| **Families** | A family shares a home, one evening meal and news. What one person tells another takes a day to spread |

**Limits on people.** Children are never alone at night. No theft, harassment or begging scenes as street colour. Community, faith or language is never a cause of behaviour. Old and disabled people have lives, not roles.

### 5.3 How they react

| To | Reaction |
|---|---|
| Player near, 2 m | Look, step aside, perhaps greet. A known person uses the name |
| Player runs into them | Small step back, "careful", no fight |
| Player waits in a queue | The queue moves and keeps the player's turn |
| Rude words, broken promise | That person remembers. Friends may hear after a day |
| Help | First help of a kind counts; repeats do not, as `Relationships` already rules |
| Rain begins | Nearest cover within 40 m, umbrella, or quicker walk |
| Late metro | Look at the board, phone, sigh, talk to a neighbour |
| **Gate alert** | Spoken warning first. People finish at counters, help children and the old, follow the arrow discs into the metro and mall. Buses stop at the next stop. Nobody tramples, nobody fights. 30 minutes after the all-clear, life returns [E] |

### 5.4 Numbers that run at once

**These numbers are wishes until the stress test at the start of LC-1 has run.** Today 34 people walk, and some views are already over the limit. The test puts 12, then 40 full and simple figures, then 150 far ones, and 20 vehicles at Lal Dighi, and measures frame time and the memory of the game process alone. The table is then corrected once, downwards if need be. Limits are for the RTX 4060 with 8 GB at 1080p, with the same picture setting as Mahakaran (67%, stated every time a speed is reported). People counts come from `RENEWED_CITY.md` 10.

| Drawn as | Distance | Most at once | How often it thinks |
|---|---|---:|---|
| Full: face, hands, looks at you, collision | to 20 m | **12** | every frame |
| Simple: same body, fewer bones moving, collision to 30 m | 20 to 60 m | **40** | 15 times a second, then 8 |
| Far: shared instanced figure | 60 to 180 m | **150** | moves each frame, thinks twice a second |
| Rules only | everywhere else | all 48 and 420 | at events, not each frame |
| Vehicles moving / parked | to 250 m | 20 / 60 | every frame to 80 m |

Underground or in the mall nobody in the street is drawn, and the reverse.

| Cost | Limit |
|---|---|
| Rules, average / at a busy moment | 0.5 ms / 2 ms |
| Movement, animation, choosing who is drawn | 3.0 ms |
| Whole game thread | 9 ms; today 3.0 to 3.9 at Lal Dighi with 34 people |
| Whole frame | 16.6 ms mean; at most 1 frame in 100 over 20 ms; none over 50 ms |
| Graphics card memory used by the game | 6.5 GB |
| Making the day's plans for all regulars | 10 ms in all, spread over 20 frames, at 03:00 or after a jump |
| Living data in a save | 300 KB after one year; 1.5 MB at most |

**If it is too slow**, in this order: far figures 150 to 90, simple 40 to 28, shadows of simple people off, parked vehicles. Never the named people, never the 12.

### 5.5 No popping

1. People come and go **only** through doors, stairs, vehicles, or a street corner the player cannot see.
2. A change between far, simple and full keeps the same place, step, clothes, height and direction. It happens out of view if possible. In view: a 0.4-second dissolve, at most 3 at a time.
3. The rule says where somebody **should** be. If that is in plain view and the body is elsewhere, the body walks there. It jumps only when unseen.
4. After sleep, a ride or a skip, the scene is built behind the fade.
5. Nobody in talk, in a queue or on a stair is removed.

The present `CrowdPresenter` already waits until a figure is hidden. That part is kept.

### 5.6 People can be replaced later without touching logic

The rules give only: person ID, **look ID**, place, direction, speed, **action word** (walk, stand, sit, serve, read, queue, hold rail, umbrella, talk, sweep, carry) and who is being looked at. One table turns a look ID into a body, clothes and animation. Today it points to the seven Blender bodies; after the graphics pass it points to MetaHumans. Height, step length and seat height are numbers in data, not read from a mesh. A test runs the same day with two different tables and demands identical rules, positions and saves.

### 5.7 What is extended and what is new

| Existing | Change |
|---|---|
| `Schedules` | None. Weather, delay and festival enter as the exceptions it already has |
| `NpcBehaviour` | About 20 new role words: selling, baking, mending, queueing, commuting, conducting, gardening, shopping, playing |
| `NpcScheduleContent` | General loader for any record that passes the checks. The 18 frozen people keep their exact rules and results |
| `IdentityRegistry` | None. Regular N of this area is a cohort slot: `kolkata.central.regular.y2042`, slot N, so the ID is fixed forever |
| `Relationships` | Joined to the world and saved. Needs a small saved event log: last 4,096 entries plus every one a memory points to |
| `Commerce`, `WorldCommerce` | Wage, service, fare; shops and keepers of any place |
| `Conversation` | Catalogues from data files; short-talk table for regulars |
| `AmbientCrowd`, `NeighbourhoodTraffic` | Stay for Nabapara. Their rules are used again, not their fixed map |
| `GateSites` | None. `CityReactions` listens to it |
| `TimeContract` | Free-roam rate becomes a tested value of the place instead of one constant |
| `PerfectWorldPlaceLife` | Keeps moving bodies and vehicles, but takes people, goals and lanes from the core |

| New in the core | Holds |
|---|---|
| `StreetGraph` | Footpaths, crossings, doors, stairs, lanes and stops of a place, from the map. A small one in LC-1 (two stations and stairs), grown in each later step |
| `CityTraffic` | Section 4.1: junctions, signals, turns, stop bays, tram priority |
| `TransitPlan`, `TransitRide` | Lines, timetable, fares, delays; one ride step by step |
| `CityWeather` | Weather by date |
| `DailyLife` | Needs, likes, purse, score, free windows, ties, regulars' day plans, trips |
| `CityReactions` | The table of 5.3 |
| `LivingCity` | The saved part, and the one question Unreal asks: who is near this point now? |
| `PlaceWork` | Shifts, limits and pay |

**IDs.** `person.<name>`, `place.kolkata.<name>`, `shop.kolkata.<name>`, `line.kolkata.<name>`. Stop IDs use the map's node number, as the transport plan says. Our packed tiles have dropped those numbers, so they are read once from the private map clip and frozen before step LC-1 ends. Regulars use the `p_` scheme that exists.

**Saves.** One new section, `pw.living/1`: event log, identities, relationships, known regulars, pass, pay-later slip, shifts, and where the player stands. It is written and hashed **only when it is not empty**. As with schema 14 before it, an old save then keeps its bytes **apart from the version number**, and its hash, because an empty section adds nothing to the hash text and the hash version does not change. The first save with something in the section is certified with it. An old save loads with no one known, at its old place.

**Who gives the number.** 14 is in use and 15 belongs to the timeline and Phase 6. Practice, classes, climb, transport, Gates and this work all wait for "the next free number". **The head of the project gives it on the day of merging, in the order of merging, and writes it in `STATUS.md`.** In this branch the version has a working name, never a number above 15. Transport's fields (pass, slip) travel in this section, so the two do not need two numbers.

Positions, crowds, weather, vehicles and day plans are never saved, because they can be worked out again.

## 6. Build order

**How every step works**
- One step at a time, one visible result. It ends with a `PLAY_*.cmd` the owner can double-click, and pictures by day, golden evening and rainy night.
- Each step is cut into small jobs. Each writes its state to a file when it ends, so a power cut costs one job. **Long tests are made of short ones:** every single ride, walk or window of watching writes its own result, and the next start continues after the last one. Nothing needs the PC on for more than 20 minutes.
- **Long lives are tested fast, in the core:** days and years run at high speed without a picture. In Unreal we watch short windows.
- A step is finished only when: fresh-build CTest passes; the walk test has 0 falls, 0 stuck and 0 failed orders; the speed limits of 5.4 hold; the earlier places still pass; an independent check has looked at it; the owner has played it.
- Nobody starts Unreal or Blender while the schools job uses the PC. Core rules and tests can be done meanwhile.
- No time estimates: nobody has measured a comparable step on this PC.

**Changed in the fourth version.** The mall is farther away, so a short step comes before it (LC-3.0), its outside has a step of its own (LC-3c), and the avenue and the sky floor come in LC-5c. The numbers 3a and 3b keep their meaning.

**Changed order.** The first version had ten steps. The modern neighbourhood now comes earlier, weather comes before the mall, traffic has its own step before the bus, and big steps are divided.

| Step | The owner sees and plays | Files it owns | Finish line, besides the common one |
|---|---|---|---|
| **LC-1 Go down and ride** | 17:30 at Lal Dighi. A new glass and teak entrance, stairs, hall with two kiosks and their keepers, gates, platform. About 20 commuters come down, queue, board, sit, get off and leave, by the timetable. Ride to Esplanade, see its hall, ride back. Free. The clock of this visit starts at 17:30 each time; no life yet | `TransitPlan.*`, `TransitRide.*`, small `StreetGraph.*`; `kit_metro_b_*.py`; `metro_b.json`; `metro_level.py`; `PerfectWorldPlaceRide.*`; `Scripts/pipeline/metro/` | 20 rides each way, **each saved on its own**; walking inside while moving; a picture at every stair opening shows no light leak; nobody caught by a door; 10,000 random rides in the core. `church_kerb` and the tank view repaired |
| **LC-2 Your life comes along** | Start or load a life, go to Lal Dighi, see the clock, buy tea from Tapati Hazra, pay a fare, save, quit, load, still there. Three people who remember you | **Five parts:** 2a clock and place bridge; 2b general schedule loader; 2c event log, identities, relationships in the save; 2d fare and service receipts; 2e three people, play and save | Each part has its own test and result. All old saves load with the same hash; a talk is remembered after reload; quote equals charge; ride and skip give the same save. First packaged build |
| **LC-3.0 One stop more** | At Esplanade walk the bright passage to the Line A hall, ride 620 m, get off at Chandni, go through the gates to a wide glass door: behind it lights, and a board "food hall opens next" | `line.kolkata.metro_a.json`, `kit_metro_a_*.py`, `metro_a_level.py` | 20 rides each way, each saved on its own; Lal Dighi to the mall door in one go without a loading screen; commuters change trains by the timetable |
| **LC-3a The food hall** | Through that door: six counters, 120 seats, full at 13:15 and 19:30; eat, share a table, go back. **First the whole tower in grey boxes, with the glass test** | `CityWeather.*` **first**; `DailyLife.*`; `kit_jhulbagan_below.py`; `jhulbagan_level.py`; food data | Up to 30 regulars with daily stock; grey glass test passed; two windows of 5 minutes |
| **LC-3b The great hall** | Up the stairs or by glass lift into the tall hall: pond, tree, eight shops on two floors, among them the gear shop, a print shop shift, rain running down the chains | `PlaceWork.*`; `kit_jhulbagan_hall.py`, `_shops.py`, `_garden.py`; shop and item data | 8 shops with keepers who come and go; up to 60 regulars; glass limits of 3.4 hold; five windows of 5 minutes watched, nobody appears in view |
| **LC-3c The tower from the street** | Out of the doors: 110 m of Chittaranjan Avenue with both footpaths, the garden corner, and the whole tower above you by day, evening and rainy night. The first garden at 16 m. **A packing shift in the equipment yard** | `kit_jhulbagan_outside.py`, `kit_avenue_chandni.py`, `avenue_level.py`; yard data | The tower costs no more than 2 ms of the frame from any point of the street [E]; the view table of 2.3 repeated with the grey tower; one shift paid by the data |
| **LC-4 First court of Jhilmil Para** | Walk 250 m south from Lal Dighi: one new house behind a mended street front, its court, stair, lift, **one flat with the Rakshit family at supper**, a carrom board, cricket until dusk | `kit_jhilmil_house.py`, `kit_oldcourt_north.py`, `jhilmil_level.py`, family and talk data | Photo check done first. The family's whole day passes in the core; in the game five windows of 5 minutes. Visiting hours and knocking work |
| **LC-5 Esplanade above ground** | 5a up the stairs into the open: domed corner store, old corner row, the white block restored plainly. 5b column, tram yard, whole bus ground with canopies, the green, Stone House. **5c Chittaranjan Avenue as one walk of 390 m to the mall, then the sky lift: wind garden, sky floor and stone desk** | `kit_esplanade_site.py`, `kit_avenue*.py`, `kit_jhulbagan_sky.py`, `esplanade_level.py`, more `StreetGraph`, far city from map tiles | Same picture points as the owner's Esplanade picture, side by side; the view table of 2.3 repeated in the game; 20 sky lift rides, each saved; no empty ground in view from 85 m on any side; the measured number of people at 18:30 inside the limits |
| **LC-6 The street between, and the tram** | 6a the street as one walk. 6b places load while you walk. 6c ride tram T2 and look out of the window | `kit_oldcourt*.py`, `oldcourt_level.py`, `PerfectWorldPlaceStream.*`, tram deck data | 10 walks each way and 20 tram rides, each saved on its own; no empty ground in view; no frame over 50 ms when a place loads |
| **LC-7 City traffic and the bus** | Signals, crossings, taxis that turn and park; **ride bus C1 round its loop, with its stop before the mall** | `CityTraffic.*` and its full-day test **first**; bus deck data, stop bays | One fast day with no deadlock; 20 bus rides, each saved on its own; 20 crossings on foot with no near miss |
| **LC-8 New Market** | The old market hall at full life: flowers at dawn, bakery, menders, cloth | `kit_newmarket*.py`, `newmarket_level.py`, stall data, 8 named people with the Gazi family | 24 stalls, no two alike; Saturday for 40 rupees passes; owner's market picture side by side |
| **LC-9 More rooms** | 9a the rest of Jhilmil Para: four houses, roof garden, reading room, lending club. 9b three more floors of Jhulbagan: mend and care, play, study | `kit_jhilmil*.py`, `kit_jhulbagan_upper.py`, more families | 9a all homes have people who really live there by the rules. 9b a phone is mended, a game played, a clinic shift worked, an evening studied |
| **LC-10 The city breathes** | Same street at 07:00, 09:00, 14:00, 18:30 and 22:30, in rain, in Puja week, with a late metro, and during a Gate alert | `CityReactions.*`, rest of `DailyLife.*`, goals in `thread_template` data | 420 regulars for 365 days in a fast core test: nobody lost, stuck or in two places. In the game: five windows of 5 minutes, not seven days |
| **LC-11 School morning** | Wake at home in Nabapara, Metro A scene, tram north, arrive before the bell, come home with a friend | T2 northern part, `ResolveSchoolSite`, join to Lalkuthi | Table in 4.5 holds for all twelve schools; a late line gives a slip; both levels keep the same life |
| **LC-12 One whole week** | A packaged game: seven free days with no fight, no gap and no bug list | Fixes only | Eight sessions of 15 to 20 minutes, added up, without a crash; then MetaHuman people and graphics begin |

**Why LC-1 first.** It is new, it moves, and it can be played soon. It proves the moving floor, the timetable and people who follow it, in the easiest place. Its weakness is that the other end is only a station. LC-3.0, LC-3a and LC-5 open it.

### After LC-12: the rest of the first part

Order and purpose only; each gets its own plan when its turn comes.

| Order | Place | Link | Why one goes there |
|--:|---|---|---|
| 1 | **Maidan** and the memorial garden | Tram from Esplanade; on foot from the column | Grass, kites, practice, football, morning walkers, winter picnics. No soldiers, no fights |
| 2 | **College Street** | Metro A to Mahatma Gandhi Road, then a short walk | Used books for school, coffee and talk, print and paper |
| 3 | **Riverfront** | Bus from Lal Dighi; ferry between landings | Cool air, ferries, ghat steps, a slow evening with a friend |
| 4 | **Chosen North Kolkata streets** | Tram T7 and Metro A | Ledges, courtyards, sweets, theatre, the way home to Nabapara |

### Main risks

| Risk | What we do |
|---|---|
| **Video memory.** The card already peaks at 7.7 GB at one place | Measure the memory of the game process alone at the start of LC-1. One place at full detail, the next as a far shell. Underground places unload the street. Packaged build tested at LC-2, not at the end |
| Clock change disturbs Nabapara | The owner has decided it for every place. LC-1 still uses its own clock from 17:30. LC-2a changes the rate with tests, and old results stay equal when asked at the same game minute |
| **Glass costs too much** | Grey test with real glass rules in LC-3a, before fine models; order of cuts in 3.4 |
| The plot on the avenue is not what the map says | Photo and heritage list first. An old front would stay, with the tower behind it. Homes on it: back to the owner. Steps LC-3.0 and the grey test do not depend on it |
| The mall needs a metro line the old plan did not have | LC-3.0 uses the same train, ride code, lining and lamps as LC-1, on 620 m of tunnel |
| The sky floor shows a city that is not built | It opens last (LC-5c), with haze and plain far roofs; honest about what is near and finished |
| Joining places to saves breaks old lives | LC-2 does nothing else. Every old save in the test set must load |
| Two jobs on one PC | Order of work in `GAME_PLAN.md`: schools first, then this |
| Homes stand where an old house is | House type fits both sites; photo check before anything is placed; second site chosen |
| The new station does not please the owner | One picture for approval before the level |
| 420 regulars look like robots | Written days (section 8), ties, likes and the test against walking dolls. Watch one person in every step from LC-3. Fewer regulars with better habits beats more |
| Talk runs out | 12 short lines for each role, hour band and weather before a role is used. A Bengali reader checks tone |
| Seven bodies repeat | Clothes, height, hair and walk vary now; real variety waits for MetaHuman |
| Too much in total | Cut list below |

### Cut first, in this order

1. Cinema.
2. Bargaining, Friday stage, board-game table.
3. Small makers' floor, then the play hall of Jhulbagan (keep food hall, great hall, first floor and sky floor). Floors 8 to 16 may stay closed for ever: they are seen from outside only.
4. 24 stalls to 14.
5. 420 regulars to 250.
6. Two of the four houses of Jhilmil Para.

**Never cut:** clock and save, named people with memory, one full metro ride, **one bus line to ride**, one neighbourhood court with a family, one tall mall with its food hall, great hall and sky floor, one market hall, rain.

## 7. The owner's answers, and what is still open

**Answered on 2027-01-01** (`GAME_PLAN.md` section 10):

| Subject | Answer | Where it is worked out |
|---|---|---|
| Clock | One game minute is 10 real seconds while walking outdoors, everywhere | 4.4; built in LC-2a |
| Mall | A tall glass mall, not the sunken garden, **on Chittaranjan Avenue, and it may be taller** | 2.3 and 3.4; built in LC-3.0, 3a, 3b, 3c, 5c, 9 |
| Home | Comfortable families may start in Jhilmil Para once it is built, as a later addition; Nabapara stays the normal start | 4.5; after LC-9 |
| Pay and money | Pay depends on the job. Energy stones come only from the Tower and Gates and are bought for rupees at a posted price; climbers earn most. Nobody enters before the awakening, and pupils may work around dungeons; from the awakening on everybody has the licence. Rupees stay the money at home, and each place names its currency in data | `MONEY_AND_ESSENCE.md` |

**Nothing is open now.** Three things are the **head's reading** of his words and stand unless he says otherwise: the height (100 m), the name Jhulbagan, and that the present white block on Chowringhee simply stays. The look is asked once more with pictures, before fine models are made (LC-3a).

## 8. People, written out

### 8.1 Three people, three days each

These days came out of the paper test of the rule in 5.2, all on a Thursday in July 2042. Fixed parts are in plain type, **chosen parts in bold**. Times are game time. Small human details were added by hand.

| | Dry day | Heavy rain | Metro 12 minutes late |
|---|---|---|---|
| **Tapati Hazra**, 41, tea stall at Lal Dighi; comes from Sealdah | 06:30 first metro. 07:05 opens. 13:00 eats her tiffin behind the counter. **13:25 buys milk and matches from the cart.** 14:00 to 18:30 open again | The same hours, but the queue moves under the arcade edge, she sells more tea and fewer biscuits, and the boy from the post office helps hold the cover | Opens **07:17**. The board at the stall says so. Three regulars wait, one goes away and says so tomorrow |
| **Arko Rakshit**, 16, Jhilmil Para; school by metro | 06:40 breakfast with the family. 08:40 leaves; lessons until 15:50; 16:35 back at Lal Dighi. **16:35 cricket in the court. 17:44 carrom. 18:30 roof garden.** 19:00 homework. 20:30 supper | **No cricket. 16:35 carrom, and carrom again until 18:30.** Homework, supper, **21:15 reads at home** | Reaches school 12 minutes late with a delay slip. Home 16:47. **Cricket until the light goes, then carrom.** No roof garden: no time left |
| **Nirupam Sanyal**, 71, retired tram driver; lives with his sister in Jhilmil Para | 05:45 tea and radio. **06:30 talks with the flower seller. 07:09 tea at Tapati's. 07:36 his errand. 07:46 round the tank. 09:58 tea again.** 13:00 lunch, nap. **15:30 roof. 16:06 carrom with the young ones. 19:23 a snack** | **06:40 straight to Tapati's under cover. 10:35 sits in the arcade and watches the rain.** Lunch, nap. **16:00 carrom** | **06:30 roof. 06:56 walks to Tapati's and finds her shut until 07:17, so he waits and tells the others why.** Then as on a dry day |

**What the paper test taught us,** and what the rule must still get:
1. A keeper who works eleven hours ends the day at 81 of 100 for rest. Each keeper needs two short sitting breaks, with a sign "back in 10 minutes", and one helper.
2. A worker who does not have a fixed meal starves, because no free window is long enough. **Every routine has a fixed meal.**
3. The test did not know that the stall was still shut on the late day; the waiting above was added by hand. The real rule reads the keeper's true place, so this must come out by itself.
4. One free window gave the same two games in all three days. The "done yesterday" part (minus 5) must be added.

### 8.2 Two families

| **Rakshit**, Jhilmil Para, third floor | |
|---|---|
| Sharmila, 44 | Nurse at the clinic in Jhulbagan (it opens in LC-9; until then she leaves for work out of sight), one week of early shifts, one of late. Wants to sit one more examination |
| Dipten, 47 | Repairs sound equipment at Jhulbagan: one bench on the first floor from LC-3b, his own on the mending floor from LC-9. Talks too long, forgets the shopping |
| Kabita, 74, his mother | Knows every house that stood here before. Decides what is cooked. Carrom champion, denies it |
| **Arko**, 16 | Cricket, loud, loyal, often late. Wants to be taken seriously |
| Mithi, 9 | Collects bus tickets. Asks questions nobody can answer |
| **Together** | Supper 20:30 when Sharmila is early, 21:15 when she is late. One long worry this term: whether the building's old front is kept or sold. One good surprise |

| **Gazi**, behind New Market, second floor above a cloth shop | |
|---|---|
| Imtiaz, 58 | Watch and clock mender. Mends the market clock every Friday evening and never asks for money for it |
| Rumana, 54 | Tailor at home. Her regulars come for the talk |
| Sahil, 24 | Station helper at Esplanade metro. He is the one who tells people about delays |
| **Zoya**, 16 | The player's age, first in mathematics, sells no excuses. Wants a place at a good university and has not told her father which city |
| **Together** | Supper 21:00 after Sahil's shift. One long worry: Imtiaz's eyes. Both families know each other through the market clock |

News goes through a family at supper and to a friend's family the next day.

### 8.3 Four friends of the player's age

They go to different schools, so the player always has somebody in the city whatever school was chosen.

| | Arko Rakshit, 16 | Zoya Gazi, 16 | Tiyasha Nandy, 17 | Neil D'Cruz, 16 |
|---|---|---|---|---|
| **Where** | Jhilmil Para | New Market | Jhulbagan, weekends at the print shop | His uncle's bakery, New Market |
| **Invites to** | Cricket, carrom | Library, the clock room | Steps by the pond, later the sky floor, drawing the city | First bread at 06:30, music |
| **Invites, chance a free day** | 1 in 3 | 1 in 6 | 1 in 5 | 1 in 5 |
| **Says no when** | Homework late, or asked twice the same day | Week before a test; after 19:00 | On shift; heavy rain | Before 10:00 on Sundays |
| **Comes late** | 2 in 5, 5 to 20 minutes, and says sorry | Almost never | When the metro is late | 1 in 5 |
| **Waits for you** | 30 minutes | 10 minutes, then a message | 20 minutes | 25 minutes |
| **Remembers most** | That you came to his match | That you told the truth | That you asked about her drawings | That you ate the burnt one and laughed |

Rules for all four: an invitation has a place, a time and an easy "no". **A "no" costs nothing;** not coming after a "yes" costs, and a word of apology within two days mends most of it. They invite each other too and sometimes go without the player. After three months without meeting they write once. They know one another: Arko and Neil are old friends; Zoya and Arko quarrelled over a borrowed book and make up in the first winter, with or without the player.

Things to do with other people: cricket, carrom, music, drawing, cooking, study, repair, kites on the Maidan later, and walking home together.

## 9. What the challenge changed

| # | Point | Result |
|--:|---|---|
| 1 | LC-1 showed too little | Accepted: 17:30 clock, 20 commuters, two kiosks; first court of Jhilmil Para straight after the mall |
| 2 | Metro models differ from the owner's picture | True, seen in both pictures. Section 1, one picture for approval |
| 3 | Tests too long for this PC | Accepted: every ride saved, fast core days, short windows |
| 4, 5 | Order and size of steps | Accepted: twelve steps, LC-2 in five parts |
| 6 | People too thin | Accepted: 5.2 and section 8 |
| 7, 8 | No owner for traffic; bus could be cut | Accepted: `CityTraffic`; the bus is on "never cut" |
| 9 | Speed told too kindly | True. One small correction: the tank walk has 7 slow orders of 11 that were measured, not of 14 |
| 10 | Mall crosses a road | True. New outline; since then replaced by the owner's choice of a tall mall, now on Chittaranjan Avenue. Correction: the "three buildings" are one round-ended building that the map work cut in three |
| 11 | Homes site not empty | True: 18 other outlines. Three cases and a second site |
| 12 | Jobs against the story | True. Story rule kept |
| 13 | Against `RENEWED_CITY.md` | True. 0.4 m kept on the street front, the change is listed |
| 14 | Standing train proves nothing | Accepted: really moving, one method for all |
| 15 | Two clocks | Accepted: one question for all outdoor places |
| 16 | One school only | Accepted: starts at home, table for all twelve |
| 17 | Rest of the first part missing | Accepted: table after LC-12 |
| 18 | Small corrections | Numbers of the old outline were indeed wrong (82.5 ha, 4.05 km, about 1,290 by my count). The outline itself also cut through Mahakaran, which the challenge did not say; it is redrawn |
| New | Found in the third version | The map's property outline, tags and photos show that the clock dome of the corner store stands at its **south-west** corner, at about (-1913, 945). `RENEWED_CITY.md` 8.4 said north-west, and called the long street front north. **Checked again and corrected there:** the long front is the south one, 91 m, on S. N. Banerjee Road; no street runs along the north edge. The model script already had it right |
| New | Found in the fourth version | The real station of Line A lies under the avenue right before the new plot: gates at both ends, tracks 12 m away. So the covered way is 25 m, not 245 m. The earlier text gave the gate as "about 75 m" off; 75 m is the one across the road, the nearest on our side is 91 m. And the plot's "12.4 m" is 4 floors times a fixed number, not a measured height |
| New | Found while checking | **Bus C1 cannot go "and back" in 1.7 km:** most streets are one-way in the map, so it is a loop: 5.1 km, and 6.1 km with the stop at the mall |

## 10. Pictures that would help

REAL = photo from a public street or a free-licence site, avoiding faces. MAKE = made with your picture tool; add the style line of `PICTURES_NEEDED.md`. Look only; no pixel is copied.

| | Type | Picture |
|--:|---|---|
| 1 | REAL | Old Court House Street at Ganesh Chandra Avenue, south-east corner, the whole row about 120 m long and the lane behind it: **what stands there today?** And the low buildings behind Lal Dighi off R. N. Mukherjee Road (second site). This decides where the homes go |
| 2 | REAL | New Market: whole front with the clock tower, and two inside lanes |
| 3 | REAL | **Chittaranjan Avenue at Madan Street: the 4-floor shopping building** from across the road, from the Madan Street corner, from the cross street on its east side and from the back lane; and the houses on both sides and opposite. **This decides what the mall may replace** |
| 3b | REAL | Chowringhee, east side, from the old grand hotel to the S. N. Banerjee Road corner: the white block that stays, and the old arcaded corner row beside it |
| 3c | REAL | Esplanade bus ground, looking north, south and towards the column, and the low building with a round end at its north side |
| 4 | MAKE | The mall from the far footpath of Chittaranjan Avenue, looking south-west to north-east along it, golden evening: brick and lime arches for three floors with a covered walk, then three slim stacks of clear glass one above another, 100 m tall, open gardens with trees between them, long plants hanging over the glass, terracotta louvres on the right side, a brass glass lift climbing, a light folded roof on top, low old houses round it. No logo, no screen, no teal glass |
| 5 | MAKE | Three more of the same mall: the great hall from the seats by the pond (planted balconies, one kadam tree, brass glass lifts with a small teal rod, rain chains, families and students); the sky floor at dusk with the old city, the domed store and the Maidan below; the front in rain at night |
| 6 | MAKE | Modern Kolkata housing court: four seven-floor houses, slatted shades, terracotta screens, children playing cricket, one restored old house on the street side |
| 7 | MAKE | Small glass and teak metro entrance beside a pond garden, red-brick palace behind |
| 8 | MAKE | One family flat in that neighbourhood at supper time, rain on the balcony plants |

You already gave the market inside, the metro platform, the bus, the tram and the high-rises. They are used above.
