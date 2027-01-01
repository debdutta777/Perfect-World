# Gate dungeons of Kolkata

**Design, 2026-12-29. Nothing here is built.** Playable dungeons entered through the Gate towers, to be built after the city (Stage 8 of [KOLKATA_CITY_PLAN.md](KOLKATA_CITY_PLAN.md) section 6.5). One dungeon, Canal Works, is specified in full. The other thirteen sites are outlines.

Every figure is a proposal unless it is marked:

- **[C]** computed by `Tools/Dungeon/canal_works_plan.py`, which can be run again;
- **[T]** measured by `Tools/Dungeon/sluice_minder_trial.py`, the paper trial of section 5.7;
- **[E]** an estimate nobody has measured;
- **canon** means an existing document says it. Everything this document invents is listed in section 13.

> **Changed by the owner on 2027-01-01; this note wins over everything below.** (1) **Before the awakening nobody may enter a dungeon; from the awakening on everybody has the licence,** also in the ten days before the examination and also while still at school. The supervised visit at 16 or 17 is withdrawn. Until the awakening the player may work in the yard outside. After it they may join a booked crew at a rank F Gate at once; higher ranks ask for a grade letter (8.1 and `MONEY_AND_ESSENCE.md` section 4). Where the text says "E licence" or "new licence", read the grade certificate with that letter; "trainee" means a beginner of grade F. Sections 4 to 6 and 9 still speak to a sixteen-year-old and have to be rewritten for an adult. (2) **Energy stones grow in seams behind the last room** and are gathered by the crew after the Gate is eased. Still no drop, no chest and no pay for a fight. (3) The crew is paid (same file, 5.3).

Order of authority: owner decisions in [GAME_PLAN.md](GAME_PLAN.md) section 10, then the other canon documents, then this one.

---

## 1. In short

- A Gate is a rift. Behind an ordinary one lies a **pocket**: a closed, finite space made of copies of the place around the Gate, with **one thing wrong with it that can be learned**.
- The tower is a splint. It holds the rift's edges and gives people one guarded door.
- At **Canal Works** the wrong thing is this: **water goes to whatever called it last.** The player learns it in the first yard and uses it to the end.
- The task is to bring the water to rest in the last room, and to bring out Soma Haldar, a technician waiting in a side room with a twisted ankle. There is no "clear the enemies" goal, no kill count and no loot.
- There are three ways through, and five ways to be useful. All reach the same best result. **One obstacle can be fought, never has to be, and the fight is off until the owner says yes** (section 12, decision 3).
- Failing means being walked out, a few days of a sore shoulder at worst, and a neighbourhood that is wet for a few days longer. Nobody dies.
- Afterwards the player chooses, with the people it affects, where the water goes. That choice shows in the lane for days.

---

## 2. What is behind a Gate

### 2.1 Three different spaces

| | Virtual tower and school tutorial (exists) | Pocket (new word, this document) | Deep Realm (canon, [WORLD_SCALE.md](WORLD_SCALE.md)) |
|---|---|---|---|
| What it is | A simulation. "Not a real Gate" | The bounded space behind one Gate | One shared world of twelve floors |
| Size | Fixed floors | One place: 1,000 to 6,000 m² by rank | Planet-sized |
| Reached by | School and examination halls | Any contained Gate | **Only an anchor Gate. In Kolkata, River Warehouse** |
| Made of | Laterite, lever and lamp design | Copies of the streets around that Gate | Its own terrain |
| Built by | Authored data | **Authored data, one file per site** | Generated chunks |
| Risk | Feels dangerous, is safe | Feels ordinary, is dangerous | Dangerous; adults |
| Changes it keeps | Exam result | A small record (section 9) | Per-chunk changes |

**How they join.** A pocket is like a room built onto a house. Most have no other door. An anchor's pocket has a second door at the far end that stays open, and beyond it is floor 1 of the Deep Realm near the home haven. So River Warehouse is a pocket first and a way through second. The other thirteen sites never lead to the Deep Realm, and people in the game say so plainly.

### 2.2 What a pocket is like

1. **It copies.** Walls, stairs, shutters, signs and lamps from within about 100 m of the Gate, repeated, turned, floating or folded. It copies things, not people. No homes with family belongings, no places of worship, no graves, no school rooms.
2. **It keeps one job going.** The place around the Gate had a job, and the pocket goes on doing it with nobody there.
3. **It has one fault.** One everyday rule is wrong, always in the same way. It is never random and never changes during a visit. Each site has its own.
4. **It strains.** When the job and the fault pull against each other, the rift pushes outward. Teams go in to **ease** that strain. That is what "clearing" a dungeon means here: leaving it quiet.

An eased Gate is still **contained**, never sealed. Sealing stays a separate, one-way act for authorities (canon). Easing lasts 60 to 150 days by site; Canal Works 150 (section 7.3).

### 2.3 Why a tower is around it

The rift drags nearby street fabric upward (canon). If nobody holds it, the edges widen and take the next house. The two concrete shells and steel collars grip the lifted fabric. The slit lets the strain show, so that crews can read it. The foot has the only door because the ground end of the rift is the one end that holds still.

An inside bigger than the tower is normal for a pocket. The tower holds the *opening*, not the space.

### 2.4 The way in

Every enterable site uses the same order, so that the player learns it once:

**public counter → muster point → kit room → collar walk → bulkhead doors → threshold → pocket.** Leaving runs the same way back, plus the decontamination tent and a short debrief.

- The bulkhead doors are the existing `portal` piece: 2.80 x 3.00 m clear.
- The **threshold** is a plain steel room inside the shaft, 6.0 x 5.0 x 3.6 m. It fits an F tower if the inside is about 8.4 m across flats, which is my reading of the kit, not a measured figure.
- The inner end of the threshold holds the rift membrane. This is the only place inside where Gate teal and violet are strong. Deeper in, they appear only as thin seams where copied walls join.
- Technically the threshold's outer door closes, the game fades for 0.35 s, and the player stands in a separate sealed room, as the awakening floor already works.

---

## 3. Rules that hold in every dungeon

These follow from canon and from [REALISM_AND_COMBAT_PLAN.md](REALISM_AND_COMBAT_PLAN.md) section 4.3, which is binding.

1. **Nothing in a pocket is alive.** Its inhabitants are **minders**: standing equipment that the pocket uses to keep its job going. They have no face, voice, blood or body. They are never killed. They **settle**, which means they stop and stand still as ordinary equipment.
2. **A minder guards a job, not a territory.** It ignores a person who does not interfere with the job, and it never chases beyond its own room.
3. **Every obstacle that can be fought has at least two other ways past it**, one of them with no ability and no quick reactions.
4. **The best result never needs a fight, an ability or a particular Tattva.**
5. **The team can always leave.** Until the last step, the way back is open and lit. Leaving costs nothing but the afternoon.
6. **Nobody is left behind.** An adult always stands between the player and the worst of it. A stranded person is always stable and in contact by radio.
7. **No kill reward**, no drop, no chest. What comes out is information, repaired places, standing and trust, and the energy stones of the seam, which belong to the operation and not to whoever struck a blow.
8. **Warnings use shape, sound and timing.** Colour only repeats them. Text pauses the clock.
9. **No gore, nothing sexual, no religious image, no blade or firearm.** Tools are blunt: a padded setting pole, a rope, a wedge, a lamp.

---

## 4. Canal Works: the first dungeon

**Site:** `gate.kolkata.canal_works`, rank F, contained, on the canal edge of Nabapara. It is not the ward 9 Gate. `gate.kolkata_canal_ward9` is a different, E-rank event and stays out of city data.

**Two separate visits.** Stage 6 of the city plan gives the short first visit: hall, collar walk, viewing gallery and one stable chamber, no fight. That chamber is **room 2 below**. This document adds the full operation later and changes nothing in the first visit.

### 4.1 The situation

Canal Works drains the low lanes of Nabapara. Its pocket copied the pump house, and has been running it ever since. For three weeks, water has been coming up through a drain on Main Road on dry days. A survey team found that the pocket's own pump is calling the water the wrong way. The job is booked for a Saturday, and the player may be asked to come.

**Nobody is waiting inside when the player is invited.** On the morning itself, **Soma Haldar** goes in an hour ahead with Bikash, who sets ropes in the Bell Yard while she reads the far gauges, a routine job. While the rest of the team is at muster she slips and twists her ankle, and says so on the radio. She is dry, warm, bored and in no danger. The easing job has become an easing job with a person to bring out, and Amit asks everybody again, the player too, whether they still want to go in.

If the player is not there, the same thing happens and Jaya and Bikash bring her out before lunch. No outcome leaves her inside overnight.

The monsoon is coming in June. If the pocket is still pulling the wrong way by then, the low lanes flood. This is the "dangerous-stakes" pattern from [PATHS_AND_PROGRESSION.md](PATHS_AND_PROGRESSION.md): something entrusted, incomplete information, a closing window, a choice that cannot be undone, and a future that can be recovered.

### 4.2 The team

| Person | Role | Status |
|---|---|---|
| **Jaya Bhowmick** (new) | Team lead. E-licensed adult, eleven years in. Few words, counts heads aloud | Fictional, new |
| **Amit Roy** | NGA field officer. Runs the threshold, the clock and the radio. Can end the operation at any time | Canon |
| **Bikash Naskar** (new) | Rope and gear. Stays in the Bell Yard, always reachable, rings the bell when asked | Fictional, new |
| **Soma Haldar** (new) | Survey technician. Goes in ahead that morning; waits in the Gauge Room | Fictional, new |
| **The player** | Trainee: supervised, never first through a door | - |
| **Haradhan Sardar** (new) | Night pump attendant at the real works, outside. Knows how the pumps used to sound | Fictional, new |

One lead of rank E with one F trainee keeps canon's rule: the leader holds the Gate's rank or higher, and members are at most one grade below the Gate.

### 4.3 Plan

![Plan of the Canal Works dungeon](Images/gate-canal-works-plan.svg)

The picture is drawn by the same script that checks the numbers, so the two cannot disagree.

| # | Room | Size (m) | Clear height | Walking level | What it is |
|---|---|---|---|---|---|
| 1 | Threshold | 6 x 5 | 3.6 | 0 | Steel airlock inside the tower. Handset, first-aid box, tally board with everybody's tag |
| 2 | Folded Lane | 4 x 24 | 9.0 | 0 falling to -1.6 (1 in 15) | Nabapara's own lane pulled upward: the same shutters and drain covers, and the upper floors bend over and meet above like a tunnel. One dry stand at the end |
| 3 | Bell Yard | 14 x 12 | 7.0 | -1.6 | Works yard with a sunk court, a cast bell on a post and three ways on. Bikash stays here |
| 4 | Pump Hall | 16 x 12 | 8.0 | -1.6 | Three pumps in brick bays. Two are dead copies; one runs with no motor. **Full to the thigh at the start.** Dry ledge at one end |
| 5 | Sluice Gallery | 12 x 14 | 6.0 | -1.6 | Three sluice frames. Two stand in railed channels, 1.4 m wide and 0.9 m deep, that fill both sides of the room. **The third walks**, and keeps the one gap in the far rail. The chime is beyond the rail |
| 6 | Long Culvert | 3 x 28 | 2.8 | -1.6 | Brick barrel vault. A 1.0 m dry ledge on the right, a hand line, no opponent |
| 7 | Gauge Room | 8 x 8 | 3.4 | -1.4 | Dry, warm lamp, wall of striped level boards. Soma is here |
| 8 | Drain Passage | 3 x 22 | 2.8 | -1.6, level | The hall's outfall. A steel hatch, held shut by the pump's own rocker, closes it while the pump runs. Its water always stands at the hall's level |
| 9 | Settling Basin | 22 x 16 | 10.0 | -1.6 round a sunk basin | Large quiet brick hall, a gong on a frame, a hand wheel, and three outlet gates |

- Nine rooms, ten openings, 1,220 m² of floor [C].
- Every opening is at least 1.4 m wide and 2.4 m high [C]. That passes the player (0.68 m wide) and leaves the 2.4 m the third-person camera needs.
- Straight walking distance, tower door to the end [C]: Sluice Gallery 70 m, Long Culvert 82 m, Drain Passage 98 m, and 113 m with the Gauge Room. That is about one to two minutes of pure walking. The rest of the time is learning, deciding and helping.

### 4.4 The fault: water goes to whatever called it last

**The rule in full.** This is the whole rule. The script runs exactly this, and D1 must too.

1. The **pump never stops**. It calls the water all the time.
2. There are four other **stations**: the yard bell, the sluice chime, the culvert horn and the basin gong. One that a person strikes **rings for 60 seconds**, and while it rings it drowns the pump. Only the last one struck counts. Striking again starts the 60 seconds again.
3. **When nothing struck is ringing, the pump calls again.** If the pump is **muffled**, nothing calls and the water stands still.
4. Every 20 seconds, **one level leaves the fullest room next door and enters the calling room**, if that room has space. If two are equally full: yard, hall, gallery, culvert, basin, in that order.
5. Next door means: yard with hall, gallery and culvert; basin with gallery and culvert. **Basin and hall are next door only while the pump is muffled**, because the running pump holds the outfall hatch shut.

One level is one measure of water in every room, whatever its size, and water in neighbouring rooms does not find a common height. At an open door it stands as a low, clean step. That is the pocket, and it is meant to look wrong.

| Level in a room | Looks like | Walking |
|---|---|---|
| 0 | wet floor | normal |
| 1, about 0.25 m | over the shoes | normal; running splashes loudly |
| 2, about 0.50 m | knee | 60% speed, no running |
| 3, about 0.75 m | thigh, the most a room takes | closed: a rail light goes out and the team lead holds the player back |

The Bell Yard and the Settling Basin hold up to 8 levels in a sunk court and always have a dry walk round them. The Gauge Room is always dry.

**At the start:** yard 2, hall 3, gallery 1, culvert 2, basin 0. Eight in all. The hall is full, so the running pump moves nothing: after three weeks this is where the water has come to rest [C]. **The job is done when the basin holds 6 of the 8** and its hand wheel is closed. Closing it shuts the water in, and the pump, with nothing left to call, stops.

**How the player learns it,** without a lecture:

1. In the Folded Lane, a thin stream runs *uphill* towards the noise of the pump.
2. In the Bell Yard, Jaya strikes the bell once. The puddle turns round and comes towards it, and the hall falls from 3 to 1 in 40 seconds. When the bell fades, the pump takes the water back: the hall is full again 100 seconds after the stroke [C]. So the player sees both halves, *a sound calls* and *the pump takes back*, and nothing has been solved. She says nothing until the player has looked.
3. The first door the player chooses is half blocked by water, and a station stands in view.

**What has to be done.** The gong cannot do it alone: at best it draws the 3 levels from the gallery and the culvert. The water in the yard and the hall has to be passed on, room by room.

| Way | Quickest solution, with its order [C] | Time in the model |
|---|---|---|
| Sluice Gallery, once open | chime, gong, back to the chime, gong, gong again | 4 min 20 s |
| Long Culvert | horn, gong, back to the horn, gong, gong again | 4 min 20 s |
| Pump Hall and Drain Passage | enter while the bell rings, muffle, gong twice, go back, free the pump for 20 s, muffle again, gong | 7 min |

- These times count from Jaya's stroke of the bell, include walking at wading speed from station to station, and assume a player who already knows the answer. They leave out the lane, the minder, Soma, looking and talking.
- **No single station is enough** with the pump running, from the start or after the demonstration. On the gallery and culvert ways alone at least 5 strikes in two rooms are needed after the demonstration. The engineer needs at least 2 and must muffle the pump, without which that way never opens [C].
- **Waiting is not a plan.** The horn also draws from the basin. A player who lets every sound ring out goes round in a circle and never gets past 4 levels in the basin [C]. The trick is to leave the horn while it still rings and strike the gong before it takes the water back. After two such rounds Jaya asks one question: "What else is next door to the horn?"

**It cannot be made unwinnable.** The script walks through every position the player can bring about, with the time and the ringing counted, starting with and without the demonstration. From every one the job can still be finished: 4,824 positions while the gallery is shut, 11,946 with everything open (2 and 3 more after the demonstration), and also on each way alone [C]. This rests on two promises: the sunk yard and basin can always be crossed, and **Bikash always rings the yard bell when called by radio**.

### 4.5 Light

- **Never black.** The fill light stays at 25% of the key light or more in every room (canon). The team also carries a warm lamp, and the player always has one.
- **Folded Lane:** overcast daylight that comes from *below*, through the drain covers. It is the first sign that something is wrong.
- **Bell Yard:** neutral daylight from a slot high above, a warm work lamp on Bikash's crate.
- **Pump Hall:** tall windows with nothing behind them but pale mist, long soft shafts.
- **Sluice Gallery:** two lamps on the side walls, so that the moving frame always has a clear outline and a shadow on the floor.
- **Long Culvert:** a lamp every 6 m, dim between them. The far end is brighter than the near end.
- **Gauge Room:** the warmest room in the dungeon, on purpose.
- **Settling Basin:** dark still water, light from the three outlets. This is the one place that may use planar reflection.
- Teal and violet: strong at the threshold, thin seams elsewhere, none in the Gauge Room.

### 4.6 Sound

- On crossing the membrane the low rumble of traffic disappears, then the drips fall out of step with each other, and only then comes any musical sound (canon's order).
- Each station has its own sound and rhythm. Bell: one slow stroke. Pump: steady four-beat knock, always there; under a struck station it drops to a murmur, and muffled it is a dull thud that calls nothing. Chime: three thin notes. Horn: one long low note. Gong: a swell with a long tail.
- A struck station fades audibly over its 60 seconds, with a ring on the subtitle that empties. A subtitle names the source, the direction and the distance in rooms.
- Moving water has a direction the player can hear. When the hand wheel is closed the pump stops, and for ten seconds there is almost nothing. That silence is the reward sound.

### 4.7 Hazards

| Hazard | Warning | What it does | Way round |
|---|---|---|---|
| Rising water | Level boards, a low note, rail light goes out at 3 | Slows, then closes a room. **It never drowns anyone.** At level 3 the player is on a dry stand or is pulled up to one | Strike another station, or have Bikash ring the bell |
| Slippery algae on the ledge | Green shine, Jaya points | Slow walking only. Running on it makes the player sit down hard: 2 s lost, small energy cost | Walk, or use the hand line |
| Loose shoring in the culvert | Creak, dust, a leaning prop | A knee-high spill of brick blocks the *ledge*, not the way | Prop it (30 s), or wade round |
| Cold and tiredness | Breath, slower idle pose | Energy falls faster in level 2 water, using the existing heavy-exertion rate | Dry stands, Farida's tea flask |
| The walking sluice | Section 5.7 | Shoves | The two other ways, or step out |

### 4.8 Inhabitants

All three are original equipment shapes from the canal, assembled from the kit in section 10.

- **Sluice minder** (one). A wooden sluice frame 1.9 m high and 1.3 m wide: two tarred posts, a rusty gate plate between them, a spoked valve wheel on top. It walks by rocking from one sill to the other, with a knock at each step. It has one job, keeping the gap in the far rail shut, so it goes back there whenever it is left alone. Like the water, **it goes to what it heard last**.
- **Level boards** (about twenty, harmless). Striped wooden gauge boards that stand in water and lean together, like reeds, towards the station that is calling. They are the dungeon's own instrument: look at them and you know where the water is going.
- **Drift mat** (one, harmless). A flat raft of water hyacinth, rope and float drums, 2 x 3 m, that follows the sound along the culvert and chokes the grating. Somebody has to lead it away with a sound, or unhook it.

They do not attack, plan, hate or suffer, and the game never pretends that they do.

### 4.9 Beats and length

| Beat | What happens | Real minutes [E] |
|---|---|---|
| 1. Muster | Tags, kit, a withdrawal drill the player performs once | 3-4 |
| 2. Threshold and lane | Crossing, the uphill stream | 3-4 |
| 3. Bell Yard | The rule, choice of way | 3-5 |
| 4. The chosen way | One of three routes: the obstacle, then the first two stations | 6-10 |
| 5. Soma | From any route, before or after the basin | 3-5 |
| 6. Settling Basin | Between gong and the room behind it until 6 levels are in; close the wheel; silence | 3-5 |
| 7. Where it goes | The decision, with voices on the radio | 2-3 |
| 8. Out | Walk back through a changed, quiet dungeon, tent, debrief | 3-4 |

**About 26 to 40 minutes for a first visit [E].** Beats 4 and 6 together are 9 to 15 minutes. The only computed part is the floor under them: 4 min 20 s (7 min by the hall) for somebody who knows the answer. The rest is a guess that D4 and D10 must measure. The operation charges a **fixed 180 game minutes**, Saturday 10:00 to 13:00 including the walk, whatever the player's real speed. Reading, thinking and standing still are never punished.

---

## 5. Five ways to be useful

Way through and role are separate: any role may take any way. "Best result" means the basin settled, Soma out, nobody hurt, a decision made with the people affected. **All five reach it.**

### 5.1 The fighter: Sluice Gallery
Knock on one of the two iron posts with the pole, let the minder come to the sound and swing, then pull one of its pins from behind. After three pins it settles in the open position and the way is clear for everybody. Or call it to a post and walk quietly out through the gap it has left. Details in 5.7.

**Nobody goes through alone.** Jaya stands one pace nearer the gap and steps through first; the player follows in the same few seconds. If she is not through, the player's step is held at the rail. Bikash and the way back are then reached by the culvert, since a minder that was only passed goes back to its gap.

*If the owner says no to a fighting minor:* Jaya does this and the player knocks on the rail to call it and speaks the timing. The scene, the way and the result are the same.

### 5.2 The engineer: Pump Hall and Drain Passage
The hall is full and closed. The bell opens it for about a minute, and then the pump fills it again. So the engineer's problem is the pump, and it has two halves.

1. **Get in and stay in.** Enter while the bell rings and take the dry ledge. The water may rise again below; the ledge stays dry, and Bikash rings again on call.
2. **Find out why a pump with no motor runs.** Three things could keep it going: the belt, the valve, or the sound itself. The player has a budget of three tests, out of five on offer. This is the existing *investigate* structure, and the clock pauses for it as for all reading. The answer is that it runs because it is being listened to. **Muffle its bell housing with sacking** (needs the hall at 2 or less): it stops calling, its rocker drops, and the outfall hatch falls open.

That opens the Drain Passage and joins the hall to the basin, so the gong can now draw the hall's water directly. The sacking can also be taken off again for a moment, to make the pump fetch the yard's water. That is a tool only this way offers, and the quickest solution uses it. A second small task at the basin, the hand wheel with a stripped tooth, may be fixed with a wedge.

### 5.3 The medic: Culvert and Gauge Room
Reach Soma. Observe before acting: is she warm, can she feel her toes, how does the ankle look beside the other one, does she want to stand? Choose support, then choose how she travels: walking with a shoulder, seat carry with Jaya, or waiting for the water to drop. A wrong choice costs time and comfort, never her health. She has a say, and a player who asks her first gets the better plan. This is the existing *coordinate* structure with real facts. It follows ordinary first-aid advice and is checked by a qualified reader before release.

### 5.4 The negotiator: the radio and the yard
Two groups need different things. The stall holders on the canal side do not want the water let out there. Haradhan needs the works running and is tired of being told what his pumps do. **Before** the visit or from the Bell Yard, the player can talk to both. Haradhan's knowledge of the old pump rhythm, once he is listened to, gives the order of stations and the one thing that is hard to see: *do not wait for the horn to finish*. With it the water takes about four and a half minutes; without it a player can go round in circles until they notice, or until Jaya's question (4.4). An agreement reached here opens the best form of the final decision. Influence never works on a person's will (canon), so there is no "persuade" button, only questions, facts and offers.

### 5.5 The one who never fights
Not a lesser version of the others. This player goes by the Long Culvert, reads the level boards, leads the drift mat away with the horn, holds the lamp for Jaya, walks out beside Soma. No opponent appears on this way. With no combat, no ability, and at walking pace, the whole job can be done. It is also the way that shows the most of the place.

### 5.6 One helpful use for each ability
A person has exactly one ability for life, and none is needed. Each only shortens something.

| Ability | Helpful use here |
|---|---|
| Assay Flame | Dry a water sample and read what the silt is: canal or drain |
| Fine Heat | Free the stripped tooth of the hand wheel |
| Warmth | Warm Soma's hands; free a stiff catch |
| Open Sense | Notice the leaning prop before it creaks |
| Quiet Focus | Hear how many seconds a station will still ring |
| Survey Sense | See that the Drain Passage joins the basin before anyone has gone |
| Common Ground | Haradhan and the stall holders understand each other sooner; they still have to agree |
| Ease | Turn the wheel or a stuck pin without force |
| Make Do | A setting pole serves as the missing crank for a few minutes |
| Shoring | Hold the leaning prop while the team passes |
| Steady Hold | Keep the ledge stone still under a carried load |
| Tally Stone | Always know how much water is in which room |
| Light Step | Carry Soma's instrument case without tiring |
| Relay | Send a note or a wedge across the basin to a place already visited |
| Swiftline | Walk the planned way back quickly |

### 5.7 The one optional encounter

`encounter.canal.sluice_minder`: one opponent, in the 9.2 x 9.2 m marked in the plan. Railed channels close both sides and a rail closes the far edge, with **one gap, 1.4 m wide**, in line with the door behind. The near side is open to the yard.

**It is the pocket's own fault in small.** The minder goes to the last thing it heard and strikes there. It has no rhythm to wait for and no safe moment that comes by itself: **the player makes every opening, by making a sound**. Left alone it stands in its gap and nothing happens.

- **What it hears:** a knock on either iron post, a pulled pin, and anybody moving faster than 2 m/s through the shallow water. A sound lasts 10 seconds for it. **Walking is silent; running calls it to you.**
- These small sounds do not move the water. Only the five stations do.
- **Water in the gallery stays at 0 or 1 for the whole encounter** [C]. Only the chime can raise it, and the chime stands beyond the rail. So the player always has normal walking speed here, and nobody ever fights in knee-deep water.

| Move | When | Shape | Warning | Reach | Answer |
|---|---|---|---|---|---|
| **Turn** | it has reached a sound | sweep of the gate plate | 1.20 s, wheel creaks round | 2.2 m | be behind it, or guard. **Bares its rear pins for 2.2 s** |
| **Step** | somebody stands within 2.5 m in front | straight shove with a 0.5 m lunge | 0.90 s, sill lifts | 2.2 m | guard, or step aside |
| **Seat** | somebody crowds it within 1.3 m | drops on its sills, a jolt all round | 1.20 s, rises on one sill | 1.5 m | cannot be guarded: step away |

- **Settled** after three pins, one pin for each opening. Fight plan 4.3 already demands this ("one strike per opening counts"); the old code snapshots do not do it yet.
- **Passed** by walking out through the gap while it is away.
- **Stepped out** at any time by going back through the door. No cost.
- **Waiting** gives no result: after 9,000 ticks (3 minutes) it resets, as 4.3 says.
- Hitting its body does nothing useful. It is stopped by understanding it.
- The player holds a padded setting pole in both hands. A contact is a push, a dull knock, dust and water.
- Warnings are 1.9 to 2.5 times the shortest that the rules allow (0.48 s), because this is the first one.

**All parameters.** Position 0,0 is the middle of the square, X towards the far door, Y to the player's left; millimetres and 20 ms ticks. These are the trial's values and the start values for D5.

| Group | Values |
|---|---|
| Square | 4,600 each way; player starts near (-3000, 0). Gap in the far rail at X 4,300, Y 800 to 2,200 |
| Minder | body radius 650; stands at (3700, 1500) facing the door; **walks 700 mm/s; turns 90 degrees a second; lunge 500 mm (Step only)**; stops turning 6 ticks before its strike; 40 ticks between moves |
| Knock posts | (-1000, -3400) and (-1000, 3400); player within 1,000; the knock takes 15 ticks |
| Hearing | sound lasts 500 ticks; it is "reached" at 1,300; own footsteps heard above 40 mm a tick |
| Turn | warning 60, active 14, recovery 90; 100 degrees to each side; push 16,000 |
| Step | warning 45, active 8, recovery 45; 15 degrees to each side; push 12,000 |
| Seat | warning 60, active 6, recovery 60; all round; push 12,000; cannot be guarded |
| Pins | open 110 ticks; centred on its back, 160 degrees wide; pulled from within 1,500; three needed |
| Player | body radius 340; meter 100,000; stamina 100,000, back 500 a tick after 40 quiet ticks; pull 10 + 4 + 14 ticks, stamina 9,000; raising the guard 3,000; walking 700 mm/s while guarding; a guarded push takes a fifth from the meter and four fifths from stamina |

**Speeds.** The game's walk is 1.4 m/s and its run 4 m/s (`PerfectWorldPlayerCharacter.h`). **The encounter is designed for walking.**

**Paper trial [T].** `Tools/Dungeon/sluice_minder_trial.py`, 400 starts for each simple automatic player (20 for the two in which nothing varies much). It is a small separate model of this opponent, not the project's combat code:

| Automatic player (reacts in 0.5 s unless said) | Result | Mean time | Unguarded pushes |
|---|---|---|---|
| Waits by the door | no result, 20 of 20 | 180 s | 0 |
| Stands in front of it | loses 400 of 400 | 49 s | 9 |
| Only guards in front of it | no result, 20 of 20, a quarter of the meter left | 180 s | 0 |
| Pushes straight at the gap | loses 400 of 400 | 30 s | 9 |
| **Settles it, walking 1.4 m/s** | settles 400 of 400 | 51 s | 0 |
| Same, reacts in 0.8 s and misses 1 warning in 4 | settles 400 of 400 | 43 s | 0.5 |
| Same, 0.84 m/s (wading, cannot happen here) | settles 400 of 400 | 65 s | 0.05 |
| Settles it while **always running**, 4 m/s | settles 40, no result 360 | 164 s | 0 |
| **Passes, walking 1.4 m/s** | passes 400 of 400 | 8 s | 0 |
| Same, 0.8 s and misses 1 in 4 | passes 400 of 400 | 8 s | 0 |
| Same, 0.84 m/s | passes 400 of 400 | 13 s | 0 |
| Passes, running 4 m/s | passes 400 of 400 | 4 s | 0 |

So on paper it can be settled, passed and lost at every speed a player can have, slowness is no handicap, and waiting or only guarding wins nothing. Running all the time mostly fails to settle it, because every step calls it round again. That is intended, and Jaya says so: "Walk. It can hear you." **Passing may be too easy:** 8 seconds of simple play. That suits a first visit, but D5 should watch whether anybody then bothers with the pins.

What it does **not** show: whether a person finds it fair or fun, the camera, dodge and parry, or the behaviour of the final combat rules.

---

## 6. When it goes wrong

The aim is that failing matters and nobody is mocked or trapped by it.

| What happened | Straight away | Afterwards |
|---|---|---|
| **Player leaves**, or Amit ends it | Walked out, thanked, tea. No loss | The adults finish three days later. The player may be asked again at the next easing |
| **Water closed the way**, time used up | Short scene: the team climbs to a dry stand, waits, goes back with Soma | As above, plus wet-clothes tiredness that evening |
| **Meter empty in the encounter** | The pole is knocked away, Jaya steps in and shuts the gate against the minder. She says one useful thing | Strain (below). The fight is not offered again on this visit; the other ways stay open |
| **Soma left for the adults** | She is brought out safely the same evening | She thanks nobody falsely. Her trust starts lower |

**Strain** is the only injury possible here: a shoulder or wrist. Shown by posture, a sling or a support bandage, never by a wound.

- Heals in **3 to 7 days**, shorter after a visit to Dr. Ananya Chatterjee's clinic. The exact date is shown.
- While it lasts: no sparring, no carrying, no further operation. School, homework, talking and examinations are not affected.
- One strain at most per visit. Health is never taken below the existing floor.
- It is never permanent and never kills. Loss of life does not happen to anybody in this dungeon.

**Not trivial**, because the outside world moves: three more days of water in the lane, a named person who did it instead, an entry in the record saying what happened. **Not cruel**, because nothing already earned is taken away, an easier second try is offered, and the record also says what went right.

**No reload trick is needed.** Whatever ends the visit is kept, and every ending leads somewhere worth playing.

---

## 7. What the player gets, and what the lane gets

### 7.1 For the player

- **Supervised practice:** the real 90 minutes inside count towards the 20 hours that grade E asks for (canon).
- **A line in the record**: what they did, signed by Amit. It supports later applications: Hunter, clinic volunteer, engineering, civic work, journalism.
- **No new permission is needed:** the licence came with the awakening. Refusing the visit never closes any door.
- **People:** Jaya, Soma, Haradhan and the stall holders remember specific acts.
- **A study case:** the water rule becomes a stock-and-flow problem the player can write up at school, in the format eight such cases already use.
- **Operation pay** like everybody on the crew, 10,000 rupees at rank F (`MONEY_AND_ESSENCE.md` 5.3). Nobody under 18 is here.
- **No private material.** The crew hands stones and materials to the yard scales. The sample goes to the NGA registry. The player may read its card.

### 7.2 For Nabapara: where the water goes

The last act is to open one of three outlets. It cannot be undone.

| Outlet | Good | Cost |
|---|---|---|
| **Canal mouth** | Finished today | Canal-side stalls stand in water for 2 days and lose trade |
| **Old settling tank** | Stalls stay dry | The works is shut for 4 days: a detour on the canal path, Haradhan loses four nights' pay |
| **Slow release** | Nobody is flooded, nobody loses pay | The strain only drops by half. A second visit is needed after 14 days (an eligible Saturday for the player, or the adults without them); until it is done the drain is damp on some mornings |

With an agreement from 5.4 the first two costs shrink: stalls moved up onto trestles the evening before, or paid leave for Haradhan. There is no secret perfect answer.

### 7.3 What can be seen

- The drain on Main Road runs dry, or stays wet until the adults are done.
- Stalls on trestles, or a closed works gate with a notice, for the stated days.
- The tower's tone slows and its rank board gets a new date. Rank stays F, state stays contained.
- Fewer "to let" boards near the canal over the next month; the ward's risk rating eases one step for 90 days, and insurance and rents follow slowly.
- People talk about it. If the player did not go, they talk about Jaya's team.
- **In June**, the first heavy rain tests it: low lanes dry, or ankle deep for a day in the one case below. See the table below. The ward is never destroyed to punish a player who stayed away.

**One timeline for every case.** The regular slot for Canal Works is in May. The crew books an earlier Saturday only when it can be a training visit, so an invitation means such a day has been booked and will go ahead.

| What the player did | Who eases it, and when | Drain on Main Road | June rain |
|---|---|---|---|
| Finished the job | The team, that Saturday | dry the next morning | lanes dry |
| Left, failed or ran out of time | The adults, three days later | wet three days longer | lanes dry |
| Said no | The adults, that same Saturday | dry the next morning | lanes dry |
| Never invited (conditions in 8.2 not met) | The adults, on the regular slot, the second Saturday in May | wet until May | ankle deep for one day, because the outlet work was not finished |
| Slow release, second visit not done by the player | The adults, on the 15th day | damp until then | lanes dry |

**An easing at Canal Works lasts 150 days.** From any Saturday between 7 February and May it therefore covers all of June. After that the Gate is due again: a new, shorter booking, with other water levels.

---

## 8. Rank, licence, team, preparation, time

### 8.1 Who may enter what

| Gate | Smallest team (proposal) | Leader | Members (canon rule) | Youngest |
|---|---|---|---|---|
| F | 4 | Grade E (canon needs F or higher) | Grade F: every licence holder | 18 and awakened (owner, 2027-01-01) |
| E | 4 | Grade E | F or better | 18 and awakened |
| D | 6 in two groups | Grade D | E or better | 18 and awakened |
| C | 8 in three groups | Grade C | D or better | adult; closed until canon defines it |
| B | - | - | - | sealed, nobody |

**The licence to enter comes with the awakening and is the same for all [owner].** The letter is the grade. It says which rank of Gate somebody may help in or lead *(head's reading)*. Grade E needs a rating of 150, every dimension at 60 and 20 supervised hours. Grade D needs 300, 120 and an independent field assessment. All of that is canon and is reused unchanged.

**A new letter is never a combat test only.** Canon asks a 16-18 F trainee to demonstrate "withdrawal, rescue, team communication" (`PATHS_AND_PROGRESSION.md`) and asks for a withdrawal and a rescue again at grade C (`AWAKENED_GRADES.md`). Asking everybody who applies for a letter above F for all three, and accepting them from an engineer, medic or negotiator, is **an addition** (13.1).

### 8.2 How an invitation comes

*(Since 2027-01-01 only after the awakening; yard shifts count as one of the three. No parent's consent is needed then. Everybody has the licence, so after the awakening the player may also ask Amit for a place themselves. The crew lesson of two hours is part of that first day.)* The player is asked, once, by Amit, after any three of these: the Stage 6 visit; good attendance at school; practice at Udaan Fitness Hall; a first-aid afternoon at the clinic; helping Debashis Pal; talking with Haradhan. None requires fighting.

Consent comes from the parent or guardian, or **the care home's staff on equal terms**. They may ask questions, and one honest answer is enough. A refusal by the player is accepted the first time and does not come back unless the player raises it.

### 8.3 Preparation

- **One evening, 60 game minutes**, optional. Three of six preparations: read the old pump log, borrow dry shoes, check the rope with Bikash, the clinic's general first-aid hour (bandages, carries, what to ask), talk to the stalls, sleep early. They are the same six for any F visit. Nobody knows yet that somebody will need help.
- Each gives a small, visible advantage. **None is required.** With no preparation the best result is still possible.
- Muster checks: Energy at least 40%, no current injury, consent on file. If not, the player stays behind the counter that day and the crew goes without them. Nobody waits inside for the player to be ready: the booking stands, and this counts as "said no" in 7.3, without any blame.

### 8.4 School and home come first

*(This list was written for a pupil of 16. Since 2027-01-01 it is only Canal Works' ordinary booking habit, not a limit on anybody's licence. Somebody awakened who still goes to school may go in on any booked day; a missed lesson counts as missed. In the ten days before the examination Amit reminds a candidate of the date and refuses nobody, and a strain never touches the examination.)*

- **Saturdays only**, 10:00 to 13:00. Never on a school day, a festival, in an examination week, or in the seven days before a school test.
- At most **one operation in 14 days** while at school.
- It costs a real Saturday morning: the repair workshop, study or a friend are given up for it.
- That evening the household reacts. Tiredness follows the normal rules. A player who also skipped homework hears about it at school.
- **First possible date:** the first booked operation after the player's awakening, 10 June 2044 for the usual life. The rule is written as conditions, not as a date.
- The fixed 180 minutes never overlap a compulsory lesson.

---

## 9. What is saved

### 9.1 A conflict that has to be settled

- [SYSTEMS.md](SYSTEMS.md): no manual save in a mission; quitting resumes at mission entry.
- City plan Stage 6: the visit "saves and reloads at every step".

**Proposal:** both, by means of **checkpoints at the five dry stands**. The game saves by itself at each one and after the outlet decision. Quitting resumes at the last one. Manual saving stays closed inside. Nobody loses more than a few minutes, and nobody can undo a decision by reloading a manual save made inside. Older manual saves made outside stay usable, as everywhere in the game.

### 9.2 State

| Kept | Fields |
|---|---|
| **During an operation** (one at most) | operation id, site, started minute, last stand, room water levels (5 small numbers), what is ringing and for how long, pump muffled or not, gates and wheel, minder state, tests used, Soma's place and support, injuries this visit, consent and agreements, assistance used |
| **For each site, for good** | last eased minute, eased until, outlet chosen, visits, best facts learnt, helpers settled or not |
| **For the player** | permission level, supervised minutes, injuries with healing minute, record entries |

- Under 1 KB for a running operation [E]. The dungeon's shape is content, not save data.
- Everything goes through the one command reducer and clock. Commands: invite, answer, prepare, begin, step, sound a station, use a route, resolve performance, choose an outlet, withdraw, finish.
- An encounter returns only a result (settled, passed, lost, stepped out) and simple counts. The fight itself is never saved.
- **Save version:** this work takes the next free schema *after* the one Phase 6 has reserved (15, with hash 11). It must not claim 15.
- An old save loads with every site untouched and no permission. Nothing is granted or lost backwards.

---

## 10. Reused and new

### 10.1 Systems

| Reused | For |
|---|---|
| `TimeContract` mission mode with fixed minutes | the 180-minute charge |
| `TutorialDungeon` pattern: withdraw, assist, recover, no fail screen | structure of the operation |
| `StructureInvestigate`, `StructureCoordinate`, `StructureExplain` | engineer, medic, write-up |
| `Condition`, `LearningCredits`, `AwakenedProgression`, `ConductLedger`, `Relationships` | costs and results |
| `GateSites`, city site data | where, which rank and state |
| Checkpoints, conversation, `Commerce` | saves, talks, stall effects |
| Awakening floor room pattern, `Place`, 0.35 s fade | the sealed room and safe entry |
| `CombatRules`, **once finished and merged** | the one encounter |

| New | Notes |
|---|---|
| `GateOperation` (core) | the state in 9.2 and its commands |
| `PocketWater` (core) | the five-point rule of 4.4, about 100 lines, tested like the script tests it |
| `Injuries` (core) | named in the catalogue, not built. Kind, severity, healing minute, what it blocks |
| `Permissions` (core) | named in the catalogue for M5. First only the licence (awakened, 18) and the grade letter |
| `gate_pocket` content type | rooms, openings, stands, stations, hazards, people. Needs a schema, a manifest entry and staging |
| Pocket presenter (Unreal) | builds the room from data; shows water, minder, boards |
| An opponent that follows sounds | An addition to `CombatRules`: sound sources, hearing, a home place, pins behind instead of at the side. **Not** new: one pin per opening, walk speed, lunge and turn rate. Fight plan 4.3 already requires those of the final rules; snapshot `351a2eb` lacks the one-pin rule |

**Not built already, and needed first:** Stages 1 to 7 of the city, the Stage 6 visit, finished combat rules (only for the encounter), and Phase 6 merged.

`gate.join` in [SYSTEMS_CATALOGUE.md](SYSTEMS_CATALOGUE.md) is for everybody awakened, by grade letter. The separate command for trainees, `gate.accompany`, is no longer needed.

### 10.2 Blender models

New family `pocket`, two files of at most 700 lines each: `kit_pocket_canal.py` and `kit_pocket_canal_b.py`. Rules as in `KIT_RULES.md`. Triangle counts are targets [E].

| Piece (`kit.pocket.`) | Size (m) | Triangles | Surfaces |
|---|---|---|---|
| `threshold_shell` | 6 x 5 x 3.6 | 20k | gatetower_oxide_steel, steel_tread, gatetower_galvanised |
| `tally_board` | 1.2 x 0.9 | 3k | steel_worn, brass, riverside_tar_wood |
| `lane_front_a`, `_b`, `_c` | 4 x 9, 4 deep curve | 25k each | wall_peeling, brick_old, sheet_rusted |
| `lane_paving_rise` | 4 x 4, 1 in 15 | 6k | stone_setts, drain |
| `lane_canopy` (floors that meet overhead) | 4 x 6 | 30k | wall_mossy, riverside_iron_rust |
| `wall_bay` | 4 x 4 | 8k | riverside_brick_tidal, brick_mossy_dado |
| `wall_bay_door` | 4 x 4, opening 2.4 x 2.6 | 10k | same, stone lintel |
| `wall_bay_window` (tall, mist behind) | 4 x 8 | 14k | brick_old, iron_dark |
| `floor_wet` | 4 x 4 | 2k | concrete_stained, riverside_silt_wet |
| `court_edge` straight, corner | 2 long, 0.4 high | 3k | riverside_stone_algae |
| `bell_post` | 2.6 high | 12k | brass (dull), riverside_tar_wood |
| `pump_dead`, `pump_live` | 2.2 x 1.4 x 2.0 | 35k each | iron_dark, riverside_iron_green, brass |
| `pump_sacking` (off, on) | 0.9 x 0.6 | 4k | street_jute |
| `pump_plinth` | 2.8 x 2.0 x 0.5 | 3k | concrete_stained |
| `pipe_run` straight, bend, valve | 0.35 diameter | 4k | riverside_iron_rust |
| `sluice_frame` (still) | 1.3 x 0.5 x 1.9 | 18k | riverside_tar_wood, riverside_iron_rust |
| `sluice_channel` with rail, `rail_gap`, `knock_post` | 1.4 x 9.2 x 0.9 deep; 1.4 gap; 1.1 high | 12k in all | riverside_stone_algae, riverside_iron_rust |
| `minder_post`, `minder_plate`, `minder_wheel`, `minder_sill`, `minder_pin` | parts of the moving one | 25k in all | same as above |
| `level_board` | 1.6 high | 1k | painted wood, new surface |
| `drift_mat` | 2 x 3 | 20k | new hyacinth surface, riverside_rope |
| `culvert_ring` | 3 wide, 2 long, 2.8 high | 9k | riverside_brick_tidal |
| `culvert_ledge` with hand line | 1.0 x 2 | 4k | riverside_stone_algae, riverside_rope |
| `culvert_horn` | 0.8 | 6k | brass, iron_dark |
| `prop_leaning` and `prop_set` | 2.6 high | 4k | riverside_tar_wood |
| `gauge_wall` | 4 x 3 | 16k | painted wood, brass |
| `drain_ring`, `drain_hatch` | 3 wide, 2 long, 2.8 high; hatch 1.4 x 2.4 | 9k, 5k | concrete_stained, riverside_iron_rust |
| `basin_wall`, `basin_corner` | 4 x 1.6 | 6k | riverside_brick_tidal |
| `basin_gong` | 2.4 high | 10k | brass, riverside_tar_wood |
| `hand_wheel` | 1.1 | 9k | iron_dark, brass |
| `outlet_gate` | 2.4 x 2.8 | 14k | riverside_iron_green |
| `basin_vault_rib` | 22 span, 10 high | 22k | brick_old |
| `setting_pole` | 1.7 | 3k | gatetower_bamboo, rubber |
| `rope_bag`, `wedge_set`, `lamp_hand` | props | 3k each | street_jute, steel_worn, lamp_warm |

- **New surfaces, `surfaces_pocket.json`:** `pocket_board_paint` (cream wood with rust-red bars, no numbers), `pocket_hyacinth`, `pocket_plaster_bent` (plaster with stretched cracks), `pocket_mist` (window backing). Water uses the existing `riverside_water` with a separate parameter set.
- No letters, brands or religious objects on any piece. Signs repeated by the pocket are blurred shapes.
- The exam tower's lever, sentinel and pylon shapes are **not** used here, so that a real Gate never looks like the examination.

**Budget [E]:** at most 1.5 million triangles in view, two shadow-casting lights a room, one planar reflection (Settling Basin), volumetric fog only in the Pump Hall. Same limits as the city: GPU 14 ms at the 95th percentile, 6.5 GB of video memory. Depth of field is off during the encounter.

---

## 11. The other thirteen sites

Only the idea of each. All need their own full design before anybody builds them. "Lead role" means who shines first, not who is needed.

| Site | Rank | Inside | Fault (what is wrong) | Lead role | Encounter | Mood |
|---|---|---|---|---|---|---|
| Old Tram Yard | F | Depot lanes and one tram car | Going out is long, going home is short | planner | none | patient, wooden, evening |
| Cold Store | F | Aisles of crates, breath in the air | Cold gathers on whoever carries most | medic, porter | none | tense, white, quiet |
| Wetland Edge | F | One embankment through still water | Reflections show ten minutes ago | observer | none | open, slow, dawn |
| Pond Para | F | Back gardens round a pond | The pond gives back the thing lost *before* the one you ask for | negotiator | none | warm, sad, funny |
| Goods Shed | E | Endless platform and wagons | Anything uncoupled goes back to where it was first | logistician | one pair, may be passed | heavy, rhythmic |
| Bypass Edge | E | Road and fields under ramps | A road bends round anyone who stands still | team coordinator | one, moving | wide, windy, fast |
| Unfinished Block | E | Concrete frames with no walls | A floor stays only while something rests on it | builder | one, on a stable floor | high, dusty, exposed |
| Foundry | E | Casting floor and belts | Heat goes to whatever was struck last | fighter, Agni user | two, the most combat of all | loud, hot, orange |
| Howrah Yard | E | Signal cabins and platforms | Every sign is true, for a different minute | dispatcher | one, may be avoided by timing | night, voices, radio |
| Newtown Junction | D | A white plaza with too many exits | Walking with the crowd's old path is easy, against it is hard | crowd leader, medic | two groups at once | bright, orderly, wrong |
| River Warehouse | D | Sheds, scales and a customs hall, then the realm door | A thing weighs what its label says | trader, engineer, scout | one at the door | grand, departure |
| Maidan | C | Not entered | From outside: some sounds arrive before their cause | researcher | **none, ever** | public, uneasy, green |
| Dockyard | B sealed | Never entered | Unknown on purpose | watchkeeper | none | silence |

**Old Tram Yard (F).** Second dungeon. A tram that moves only when its bell and its points agree. The team plans a round trip in which the way out takes six stops and the way back two, so what is carried matters. Inhabitants: points levers that change by themselves in a fixed order. About 30 minutes.

**Cold Store (F).** Medicine crates have to come out within one shift. The fault punishes the strongest carrier, so the load must be shared and swapped. A person who insists on carrying alone is the problem to solve. Inhabitants: slow sack trolleys that queue politely in the way.

**Wetland Edge (F).** Almost nothing moves except in the reflection. The team works out where a missing boat went by watching the water. No hurry, no opponent, birdsong that is ten minutes late. Outside, strict limits: on an existing embankment, nothing filled. The owner may drop this site.

**Pond Para (F).** Families want back things lost years ago. The pond returns the previous loss each time, so people must agree on an order, and some things are private. Mostly conversation, one short visit inside. May be dropped (city plan).

**Goods Shed (E).** A sorting puzzle at walking speed, with wagons that weigh tonnes. Inhabitants: a pair of buffer frames that push from both sides. They can be coupled to each other, which ends the matter without a blow.

**Bypass Edge (E).** Members of the team act as survey poles: stand here and the road curves there. Talking clearly over the radio in wind is the skill. The encounter follows the moving road.

**Unfinished Block (E).** Vertical. Sandbags, people and tools hold floors in place. Take one away and a slab drifts off, slowly and with warning. Falls are caught by nets and end the attempt. The game never shows an impact.

**Foundry (E).** The site for players who enjoy the fight. Strike one thing and the heat leaves another, so rhythm and place matter more than force. Also the best site for Agni crafts. Workers in the real foundry outside have their own opinion about the rent.

**Howrah Yard (E).** West bank, its own voice and people. Every clock and board is right about some minute. The dispatcher sits outside and is a full player role by radio.

**Newtown Junction (D).** The first two-group operation. The plaza replays yesterday's crowd as pressure, with no figures shown. A team that goes along with it gets far. The person who needs help is always against the flow.

**River Warehouse (D).** The customs hall teaches the fault: relabel a crate and it can be lifted. The far door is the anchor to the Deep Realm and opens only when the realm streamer (M1-28) exists. Before that, the pocket can be played and the door is honestly closed.

**Maidan (C).** The owner's exception: a public park, no soldiers, **no fighting there**, nothing of the fort shown. Until canon defines rank C it is a place for walking, listening posts and argument about public space. If it is ever opened, it is for research, and still has no fight.

**Dockyard (B, sealed).** Never opened. A night with the watch crew: checking chains, logging a tone that has not changed in years. Its mystery is what it is for. Any plan to open it needs its own owner decision.

**Order to build:** Canal Works, Old Tram Yard, Cold Store, Goods Shed, Foundry, then River Warehouse. Decide the rest after players have tried three.

---

## 12. Decisions only the owner can make

| # | Question | Recommendation |
|---|---|---|
| 1 | **Age rating.** What audience do these dungeons aim at? | Aim for **a 12-13 style rating**: threat and mild physical contact, no blood, no death shown. This is a target, not a promise. Only the rating boards decide |
| 2 | **Injury and death.** How bad can it get? | Yes to a small injury system. F: strain only, 3 to 7 days. E and D: up to a hospital stay and a lasting but workable effect, always announced beforehand. **Nobody dies inside an F dungeon. The player never dies.** This makes rank F gentler than the canon line that the real world is "ordinary-feeling and lethal"; accept that for F only, and let E and D carry the danger |
| 3 | **What may a sixteen-year-old do?** **Answered 2027-01-01: not enter at all before the awakening at 18; safe work outside. From the awakening on everybody may.** | *(Old recommendation, declined:)* May enter supervised **F** Gates by invitation, with consent. May help in every role. **May turn aside a non-living minder with a padded pole, with an adult beside them.** E and higher only from 18, with the letter. If this is refused, the adult does it and nothing else changes |
| 4 | **Creatures.** What lives in Gates? | **Nothing living: minders**, equipment that keeps a job going and settles rather than dies. This fits a story without killing, and keeps every site different. **The alternative is already written and also waits for your approval:** `Docs/Realism/art_inventory.md` 5.2 proposes five moving-debris creatures (Silt-walker, Stack, Lintel, Draught, Kiln-heart). Choose one or the other for city Gates. With minders, those five are dropped or kept for the Deep Realm |

If decision 3 or 4 is no, order D5 is dropped or redrawn and nothing else changes.

These also answer the open half of city plan decision 10 and part of GAME_PLAN section 12 E. **Until 1 to 4 are answered, order D0 stops the rest,** except the paper and greybox work marked in section 14.

---

## 13. Additions to canon, and conflicts

### 13.1 Added by this document (none is in force until accepted)

1. The word **pocket**, and that every Gate except an anchor opens on a closed one.
2. That a pocket copies fabric, continues one job, and has **one fixed fault**.
3. **Easing** a Gate, lasting 60 to 150 days (Canal Works 150), as something different from sealing.
4. The physical reason for the tower: a splint that stops the rift from widening.
5. The common way in: threshold, tally board, withdrawal drill.
6. **Minders**, and the rule that nothing in a pocket is alive.
7. New people: Jaya Bhowmick, Bikash Naskar, Soma Haldar, Haradhan Sardar. A search of `Docs`, `Data` and `Source` found none of the four surnames in use. They were not checked against real people.
8. The three weeks of drain trouble on Main Road, Soma's accident on the morning of the visit, the regular May slot, and the June test.
9. ~~Trainee permission level 1 and the command `gate.accompany`.~~ Not needed since 2027-01-01.
10. Strain as an injury with a healing date.
11. The faults, moods and stories of the other thirteen sites.
12. Minimum team sizes, one operation in 14 days, Saturdays only.
13. Checkpoints at dry stands inside a mission.
14. The three conditions for an invitation (8.2), and that it is asked once.
15. A register at the NGA for samples, with cards the public can read.
16. The ward's risk rating easing one step for 90 days, with rents and insurance following.
17. Youngest age 18 for all Gates, since the awakening is at 18. Canon says only that licences and contracts are adult systems.
18. "The player never dies" stated as a rule **inside Gates**, and "nobody dies inside an F dungeon". Canon already rules out permadeath in general.
19. That pockets never copy family homes, places of worship, graves or school rooms. Canon says it only of places of worship as dungeon entrances.
20. Withdrawal, rescue and team communication asked of **everybody who applies for a letter above F**, not only of F trainees and at grade C.
21. Eligibility checks (Energy 40%, no injury, consent) and the care home's staff as equal to a parent for consent to a Gate visit.
22. Crew practice: booked Saturdays, muster, two-person rule at a rail.

### 13.2 Conflicts found, not silently solved

| Conflict | What this document does |
|---|---|
| Fight plan 4.1: real Gates are for **adult characters only**, after creature canon and an injury system | Decision 3. The fight is off for a minor until the owner answers |
| City plan 6.5: first visit has **no fight** | Unchanged. The operation here is a later, separate visit |
| SYSTEMS section 6 against city plan Stage 6 on saving | Section 9.1 proposes checkpoints |
| `gate.join`: licensed roles only | Settled 2027-01-01: everybody awakened is licensed; the letter decides the role |
| Gate materials: licensed collection only | No material reward |
| Canon calls a Gate a rift to a "hostile space", and `AWAKENING_AND_EXAM.md` line 102 lists "monster incursions" | Here the hostility is the strain and the fault, not a creature. If decision 4 is accepted, "monster" there needs rewording |
| `AWAKENING_AND_EXAM.md` lines 109-111: a real Gate has "no respawn, no rank, and no examiner", the real world is "ordinary-feeling and lethal" and "must never be balanced like the tower" | The first version of the minder worked like the examination's ridge sentinel: a timed sweep, a latch bared by it, a safe interval after every second sweep. **Changed:** no cycle, no timed safe moment, no score, one attempt a visit, a real strain afterwards; the opponent follows sound. **What remains alike:** a warned sweep that bares a weak place, three openings to win, and leaving by a gap. That is the shared fight system. And rank F stays far from lethal. Both parts are put to the owner in decision 2 |
| `Docs/Realism/art_inventory.md` 5.2 proposes five Gate creatures, not yet approved. One, **Lintel** (rank D), is "a doorway that walks: two posts and a beam" of 260 cm | The sluice minder, two posts with a gate plate, 190 cm, is close to it and came later. If minders are accepted, Lintel should go; if the creatures are accepted, the minder needs another shape. Decision 4 |
| `CHARACTER_CREATION.md` line 20 still has an old accident clause | Reported only. Not used here |

### 13.3 Edits other documents would need after acceptance

`GAME_PLAN.md` sections 10 and 12; `KOLKATA_CITY_PLAN.md` sections 6.5 and 10 (Stage 8); `Docs/Kolkata/canon.md`; `SYSTEMS.md` section 6; `SYSTEMS_CATALOGUE.md`; `REALISM_AND_COMBAT_PLAN.md` section 4.1; `ROADMAP.md`; `STATUS.md`. **None has been edited.**

---

## 14. Work orders

One order at a time, each with its own branch. Hours are agent hours [E]. "May start" shows what does not have to wait.

| Order | Content and files | Done when | Hours | May start |
|---|---|---|---|---|
| **D0** | Owner answers section 12; accepted canon goes into `GAME_PLAN.md` | Every answer is written with its date | 1 | now |
| **D1** | Core water rule: `PocketWater.*`, tests | The C++ test visits the same numbers of positions as the script (4,824 with the gallery shut, 11,946 open, from the start at rest) and every one can finish; the start is at rest; the demonstration gives the levels of the script; no single station is enough; quickest times equal the table in 4.4; the shut gallery never passes level 1; water is never lost | 3-4 | now |
| **D2** | Core `GateOperation.*`, `Injuries`, `Permissions` | Full play-through by commands for all five roles, each reaching the best result; withdraw works from every state; save and load at each stand gives the same hash; old saves open; hazards never pass the health floor | 12-16 | after D0 and Phase 6 |
| **D3** | Content type `gate_pocket` and `pocket.canal_works.json` | Validator refuses an overlapping room, a narrow opening, an unreachable stand and an unknown key, each shown by a test; the shipped file passes; packaged build finds it | 5-7 | after D2 |
| **D4** | Greybox in Unreal, pocket presenter | A scripted walk takes all three ways and back, first and third person, no fall-through and no camera inside a wall; quitting at each stand resumes there; walking times within 20% of the script | 10-14 | after D3 and city Stage 6 |
| **D5** | Encounter | Combat rules merged with their own tests; the automatic players of 5.7, at 0.84, 1.4 and 4 m/s and with missed warnings, reach the same kinds of ending on the *final* rules; walk speed, lunge and turn rate as in the table; Jaya is through the gap before the player; step-out costs nothing; every warning readable with sound off and with colour off | 8-12 | after combat, D4 and decisions 3 and 4 |
| **D6** | Blender kit `pocket` | All pieces build from the script twice with the same result; sizes match the table within 10 mm; triangle limits kept; contact sheet approved by the owner | 14-20 | after D0 |
| **D7** | Light, water, sound | Fill at least 25% of key in every room, measured; frame budget of 10.2 held in a recorded walk; pocket reads as Nabapara in a blind look at five pictures | 8-12 | after D4, D6 |
| **D8** | People, talks, first-aid content, preparations, consent, care-home version | Every line reviewed for tone; care home and family homes have equal length and choices; a qualified reader has checked the first aid; no role gets a worse ending | 10-14 | text may start after D0 |
| **D9** | Consequences in the lane: drain, stalls, works gate, rank board, talk, June rain | Each of the three outlets and "did not go" gives the listed visible result on the listed days, checked by a scenario | 8-10 | after D2, D8 |
| **D10** | Final test | Five complete packaged runs, one for each role, with real times written down; one run with no preparation, no ability and no fight reaching the best result; 20 save-and-resume tests; the owner plays it | 6-8 | last |

**Total about 85 to 118 agent hours [E]**, of which the kit is the largest part. Later F sites should cost clearly less, since D2 to D4 are shared. No figure is offered for them before Canal Works is measured.

**If time is short:** leave out D5. The dungeon is complete without the fight.

---

## 15. Checked, and not checked

**Run on 2026-12-29, second version:**

- `Tools/Dungeon/canal_works_plan.py`: 99,211 checks, 0 failures. Rooms do not overlap, openings join the rooms they claim, slopes and heights are within limits, the fight square and its two side channels fill the gallery's width, and everything marked [C] above.
- `Tools/Dungeon/sluice_minder_trial.py`: the table in 5.7, no unexpected ending, no value out of range.
- The plan picture was drawn again and looked at.

**Changed after an independent check.** In the first version one stroke of the gong solved the water, the demonstration bell opened the engineer's way by itself, and the rule did not say whether the running pump counted. The first encounter was run on combat commit `351a2eb` with a player jogging at 4 m/s; it resembled the examination, and at wading speed it could hardly be won. Those results no longer apply and that trial file has been removed.

**Not done:** no game code, no Unreal, no Blender model, no light or sound, no frame-time figure, no play by a person. The new encounter has not been run on any version of the project's combat code. Walkway edges, heights in section, the steps of water at doors and the camera are described but not modelled. Walking times in the water model are rounded up to 20 seconds. First-aid content, ratings and names have not been reviewed by anyone qualified. Similarity to existing games was judged from memory, not searched.
