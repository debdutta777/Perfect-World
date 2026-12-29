# The endless Tower

**Design, 2026-12-29. Nothing here is built.** It answers the owner's words of that day: "towwwer is the way for massive gain ---infinite tier each floors having monster and bossess".

**Revised 2026-12-30** after the owner's answers (`GAME_PLAN.md` section 10): defeat now costs a ban, levels and gear (2.4), and class powers count in the entrance examination (7).

How to read the marks. **[O]** the owner decided it. **[SECRET DECLINED]** marks a passage that leans on the secret of copied people, which the owner did not accept; nothing may be built or written from it until a new secret is chosen. **[C]** computed, and the sum can be repeated from the formula beside it. **[E]** an estimate nobody has measured. **Everything without a mark is my proposal.** Open questions are in section 11. **The order of building and all owner decisions are in [STORY_POWERS_ORDERS.md](STORY_POWERS_ORDERS.md).**

Order of authority: owner decisions in [GAME_PLAN.md](GAME_PLAN.md) section 10, then the other documents, then this one. One rule tick is 20 ms, so 24 ticks are 0.48 s and 50 ticks are one second.

---

## 1. The answer in one page

> **There is one Tower and it has no top. School and the examination use safe imitations. At 18 you go through the real door and climb.**

And for the city's fourteen Gates:

> **A Gate is a wound in the city that you go in to close. The Tower is a climb you go in to grow.**

- Every floor has monsters and a boss **[O]**. Ten floors make a **tier**. The tenth boss is the tier boss.
- **Each tier doubles you.** Two floors are worth one class level, so a tier is five levels, and five levels make you hit twice as hard and shrug off twice as much (section 3.5).
- Growth comes from **new floors**, not from repeating old ones. There is no kill experience and nothing to farm.
- You are really inside. When you are beaten, a brass weight drops and pulls you out alive. **Every defeat costs [O]:** the Tower shuts to you for days, you lose levels, and part of your gear stays behind. The higher you fall, the more it costs. All of it can be won back, except the time (section 2.4).
- A floor takes 10 to 13 real minutes **[E]**. You can stop after any floor and start again there.
- **Something new keeps coming:** a technique on floor 1, a branch of your class on 10, a fourth skill on 20, a new tier boss and a new rule in every tier, new monster families on floors 31 and 61 (sections 3.1 and 3.6).
- **Climbing is a choice [O: fighting is never forced].** Climbing costs hours that study, family and work also want. A person who never goes in loses nothing outside the Tower.

---

## 2. What the Tower is, and how everything fits

### 2.1 Six places, one table

| Place | Real or copy | Body inside? | Who | What for | What defeat costs |
|---|---|---|---|---|---|
| **School practice dungeon** [O: it exists before awakening] | Imitation, with ten floors of its own (`STORY_AND_AWAKENING.md` section 3) | No. The hall draws the floor; the body stays in the hall | School students, from the first day of Class XI | Learning to fight and move. **Skill, not power** | Points and pride |
| **School awakening instance** (`TutorialDungeon`) | Neither. A supervised hall | Yes | The whole nation at 18, one day [O] | Awakening. No fight in it | Nothing |
| **Examination tower** (exists as `Tower.*`) | Imitation with unseen floors | No | Everybody who sits, once in a life [O] | Rank and offers | Rank, as today |
| **The Tower** | **The real one** | **Yes** | Awakened adults, 18 and over | **Massive gain** [O], fame, materials | **Pulled out, shut out for days, levels lost, gear dropped [O]** (2.4) |
| **Pocket behind a Gate** | Real | Yes | Licensed crews | Protecting the city | Injury. There is no weight to pull you out |
| **Deep Realm** | Real | Yes | Expeditions through an anchor Gate | Land, travel, settling, discovery | As a pocket |

**Tower up, Deep Realm out.** The Realm is a wide world that is crossed. The Tower is a tall one that is climbed. They do not join. The Realm's generated landmark kind `RealmFeatureKind::Tower` is called a "spire" in the game, so that there is only one Tower.

**Why the imitations give no power.** An imitation has no weight. Muscles grow under load and so do awakened people, and only the real Tower puts load on them. This one line of fiction makes the practice dungeon useful, keeps the examination fair, and makes the real door worth waiting for.

### 2.2 Where it stands

- **Every one of the fifty nations has one door, and all doors lead to the same Tower.** People in Kolkata, Seoul and Lagos see the same shaft on their own skyline and climb the same named floors. That is why records can be compared across the world.
- **Its look:** a ten-sided shaft of dark basalt and red laterite. Each tier is a storey band, turned a little against the one below. The windows are bone-white. It rises into haze, and nobody has photographed the top. It is not a castle, a temple or a spire of glass.
- **An amber band of light burns at the highest tier the nation has reached.** When somebody from India breaks a tier record, the band over Kolkata moves up that night.
- **Colour rule, about light and not paint.** Teal and violet **light** belongs to Gates. A band of amber **light** on the skyline belongs to the Tower. Ordinary painted things may be teal, as the finished tram and ferry are, and ordinary lamps may be warm. A player can tell Gate and Tower apart from a bus window.
- **Size in the city:** base about 90 m across. The model is 600 m tall, and fades out above that. From 10 km away, 600 m covers about 58 picture lines at 1080p with a 90 degree view **[C: 960 x 600 / 10,000]**. The tallest Gate tower is 179 m.
- **Site, provisional:** open construction land on the eastern edge, beyond New Town. It needs its own plot, not one of the fourteen Gate sites. It must pass the same distance test from hospitals, schools, places of worship and graves as a rank B Gate (222 m or more). **I have not run that test or picked coordinates.**
- **The Landing** is the public hall at its foot: ticket counter, plumb room, clinic, workshops, tea stalls, record wall, a metro or bus stop. Most people who work there never climb.

### 2.3 Who may climb

| Rule | Detail |
|---|---|
| **Age** | 18 and awakened. No exception, no licence, no fee. School practice is open earlier |
| **Opening day** | **The door opens to a new cohort on the morning after the examination** (Tuesday 21 June 2044 with the story document's proposed dates). Nobody can climb during the days between awakening and the examination, so money, distance and a brave friend buy no advantage. This protects the owner's "everyone fair chance" |
| **Same start** | Floor 1 is made for class level 1, and everybody awakens at level 1. A modest awakening never locks a door |
| **Declined, missed, finished** | The door opens on the same morning for them |
| **Deferred** | The door stays shut until their one sitting has been used, declined or missed. A year of real fights before the one sitting would be an unfair advantage, and the owner allowed only one sitting for that reason. They are told this **before** they choose to defer |
| **Solo** | Always allowed |
| **Team** | Up to four. Companions are named people from the player's life, played by the game: classmates, family of age, colleagues |
| **Team size and difficulty** | Enemy numbers at 60% alone, 75% for two, 90% for three, 100% for four. Rewards are identical. No floor needs a team |
| **Never a requirement** | No job outside the Tower asks for a floor number, except climbing work itself |

### 2.4 The plumb, and what a defeat costs

**[O]** The owner's words: *"pulled out and entry bans deepending on floors higher floor entry bans time increase level drops as well and equipment also drops"*. The numbers below are my proposal to carry that out.

On the first day every climber is cast a **plumb**: a small brass builder's weight on a cord. It hangs true while its owner stands. When a climber's Resolve reaches zero, the plumb drops through the floor as if the floor were not there, and its owner goes with it, and lands in the net hall. Climbers say "I dropped". They do not say "I died".

**Every defeat counts, and one is enough.** There is no second try in the same visit. You are pulled out, the visit is over, and the price of that floor is due at once:

| Floor you fell on | Tower shut to you, game days | Whole levels lost | Pieces of gear that drop |
|---|---:|---:|---:|
| **1 to 5** | 1 | none, but all progress towards the next level | 1 |
| 6 to 10 | 2 | 1 | 1 |
| 11 to 20 | 3 | 1 | 1 |
| 21 to 30 | 4 | 1 | 1 |
| 31 to 40 | 5 | 2 | 1 |
| 41 to 50 | 6 | 2 | 2 |
| 51 to 60 | 7 | 2 | 2 |
| 61 to 70 | 8 | 2 | 2 |
| 71 to 80 | 9 | 3 | 2 |
| 81 to 90 | 10 | 3 | 2 |
| 91 to 100 | 11 | 3 | 3 |
| 101 to 150 | 13 | 4 | 3 |
| 151 to 200 | 16 | 5 | 3 |
| 201 to 300 | 22 | 6 | 4 |
| 301 to 400 | 30 | 7 | 4 |
| above 400 | 42 | 8 | 4 |

- **Days** end at 06:00. A fall on Monday on floor 15 opens the door again on Thursday at 06:00. The ban holds at all fifty doors.
- **Levels.** You also lose the progress inside your present level. A lost level takes its dimension points and skill points with it: they sleep, in the order you placed them, and wake when the level returns. Skills, techniques, roads, great steps, cleared floors, mastery and your certified grade stay.
- **Gear.** The pieces are drawn from what you wear: main tool, second tool, coat, boots, two fittings. The draw is fixed by the life's seed, so loading again gives the same pieces. If you wear nothing that can drop, half of your field kit goes. All materials found on this visit are gone too.
- **The table stops growing above floor 400.** The Tower does not end, but a ban longer than six weeks would only empty a life.
- **It is game time, never real time.** Nobody waits before a real clock. A ban can be lived, or skipped in seconds like any other days. **Nothing about it can be shortened with real money, or with game money.**

**A beginner on floors 1 to 5** loses the rest of the day, the unfinished part of a level, and one piece of plain starting gear. No whole level goes, because at level 1 to 3 one level is everything a new climber owns, and these five floors are where the rules are learnt. From floor 6 the full price is due. In real time a beginner's fall costs about one floor, 10 to 13 minutes **[E]**.

**One fall, worked out.** A climber of level 26 falls to the boss of floor 47. Shut out for six days. Now level 24, so the floor is even instead of slightly easy. The coat and one fitting hang in the boss's hall; without a good coat they fight about one level weaker. Winning the two levels back takes two easy floors or eight work blocks. In all, about a week and a half of a busy life.

**What never drops, and nothing else:**

| Kept | Why |
|---|---|
| **The plumb** | It is what saves you. A climber without one could die, and nobody dies |
| **The first tool of your class,** plain, grade F, given on Awakening Day | So that everybody can always fight again. A better main tool can drop; then you go back to this one |
| **What is not climbing gear:** everyday clothes, glasses, hearing aids, artificial limbs and wheelchairs, personal keepsakes, papers, phone | It is not equipment, and taking it would hurt a person, not a climber |

**How dropped gear comes back.** It hangs in the boss's hall of the floor where you fell, on the boss itself, where you can see it.

1. **Beat that floor**, on any later day. Everything hanging there is yours again, at once.
2. **A team mate who clears that floor on the same visit** brings it down for you.
3. **The net crew** brings it to the counter at the Landing 30 days after your ban ends. You pay a quarter of what it cost to make, in game money.
4. **A maker** can build you a spare in about a week. This is what makers live from.

Each drop scratches a piece: its finish goes down by one, except when a team mate brings it. A maker can restore it. So no piece is ever gone for good, but a careless climber wears poor gear.

**Winning levels back.** While you are below the highest level you ever had:

- **Each floor you clear gives back one whole lost level,** if it was made for a level no more than five below you now. Old floors count, as often as you like, and take half their usual game time because you know the way.
- **Four blocks of assessed work** (two hours each) give back one level as well. So a ban spent at work is already a repair.
- Normal experience counts again when your highest level is reached. The bonus for climbing above yourself is reckoned from that highest level, so nobody gains by falling.

**Four brakes against a hopeless spiral:**

1. **The ground holds.** A tier boss you have beaten holds you: after floor 40 you never fall below level 20, after floor 90 never below 45. In the model nobody was ever more than five levels behind the next floor **[C]**.
2. **You know this floor now.** Each defeat on a floor counts as one level more for you there, at most five, until you clear it. It is written on the door: *"You have been here three times."*
3. **The way back is short:** a lost level costs one easy floor, not two hard ones.
4. **A ban comes between two falls.** Nobody can lose ten levels in one bad evening.

**Quitting the program does not help, and a crash does not hurt.**

- When a fight begins, room or boss, the save notes *fight open*. While it runs, a small journal keeps the state of the fight, once a second.
- If the program ends in any way during a fight, the fight goes on when the game is loaded: same Resolve, same boss phase, after a count of three. So a player who quits at the last moment comes back to the last moment, and a player whose computer lost power loses at most one second.
- If the journal is missing or damaged, the fight starts again at its door, once, with the Resolve you entered it with. A second time in the same visit it counts as a defeat.
- **Going back to an earlier point does not undo a fall.** Each life has a small *fall book* beside its saves. An older point of the same life opens with the fall already paid. Copying files by hand outside the game cannot be prevented, and this design does not try.
- **Pulling the cord** between fights is free and always allowed: you walk out with your haul, and no ban begins. Pulling it during a fight is a defeat.

**A ban is time to live, and it can be spent well:**

| Length | What people do with it |
|---|---|
| **1 to 3 days** | Supper in the net hall with those who dropped the same day. Sleep. A visit home. For the first two days your arms are heavy and training counts half |
| **4 to 10 days** | Assessed work of your class, which wins levels back. Order a spare from a maker, or make one. Lessons, a paid shift, the promise you kept putting off |
| **11 to 42 days** | A course, a tournament on the Open Floor, a journey, a real piece of work. Call the way for a friend's team from the Landing, by lamp and wire: you see what they see, and they climb better for it |
| **Any day** | **The Echo Room.** A hall at the Landing that builds an imitation of any floor you have seen. Fight the boss that beat you as often as you like. It gives no experience, no gear and no marks, and costs nothing when you lose. So a ban never stops anybody from *playing* a fight |

People notice. Somebody waits in the net hall when the day was planned with them. A rival sends one line. Family and friends get the evenings the Tower had taken, by the existing obligation and relationship rules. Nobody mocks a fall; everyone in the room has one.

**Team mates.**

- In a team, a climber at zero Resolve is **down, not out,** for 15 seconds. The plumb hums. An ally can put both hands on them for five seconds and bring them back, once a floor for each person. Healers do it faster, from farther away or more often, by their own skills. If nobody comes, the plumb drops them. Alone there are no 15 seconds.
- **Everybody pays only for their own fall,** by the same table, reckoned from their own level. Companions too: they lose days, levels and gear like the player, and need time to come back.
- The others may go on, walk out at the next rope, or stay to win. Enemy numbers are set again for the smaller team in the next room. If the team clears the floor, they carry down what the fallen friend dropped, unscratched. The clear itself counts only for those still standing.
- If all are down, all drop.
- A companion decides for themselves. They refuse a floor called *brutal*, and they remember who led them into one. Nobody can be left behind as bait, and nobody's gear can be kept by another.

**Who climbs how, over 200 paper lives each [C],** `Tools/Classes/class_growth_check.py`. *Careful* wants to be one level ahead, two for a tier boss, and walks out in time in three of five bad visits. *Average* goes when even, one ahead for a tier boss, and walks out in two of five. *Reckless* always takes the next new floor, never walks out, never wins levels back first and wears what is left.

| Life | Floors for each defeat | Weeks to grade S, 10% / **50%** / 90% | Median level and floor after 1 year | after 5 years | after 14 years | Time shut out |
|---|---:|---|---|---|---|---:|
| All in, careful | 14.8 | 94 / **127** / 179 | 44, floor 85 | 185, floor 366 | 478, floor 954 | 36% |
| **All in, average** | 9.3 | 89 / **137** / 230 | 45, floor 88 | 161, floor 318 | 401, floor 794 | 43% |
| All in, reckless | 2.0 | 168 / **231** / 316 | 36, floor 79 | 101, floor 205 | 196, floor 396 | 72% |
| Mixed, careful | 23.2 | 133 / **159** / 197 | 40, floor 75 | 150, floor 292 | 370, floor 736 | 15% |
| **Mixed, average** | 14.8 | 131 / **164** / 223 | 40, floor 76 | 145, floor 285 | 352, floor 695 | 20% |
| Mixed, reckless | 4.1 | 142 / **229** / 300 | 34, floor 67 | 105, floor 208 | 236, floor 472 | 42% |

- **Reckless play hurts:** about 40 to 70% longer to grade S, a quarter to a third fewer floors after five years, and nearly three days in four before a shut door when all in.
- **An average climber still grows strongly:** level 45 and the ninth tier after one year. Every five levels double what you can beat (3.5).
- Nobody got stuck: the longest time without a new floor was 34 weeks in any of the 1,200 lives. A separate run of 200 weak players, who win about one even fight in three, reached floor 28 in a year, 91 in five and 202 in fourteen; their worst wait was 60 weeks.
- These are invented people with invented habits. They show that the rule holds together, not that it is fun.
- **Why the danger feels real now:** the body is there, the boss is 5 m tall, your coat hangs from its neck, and everybody in the net hall sees who came down.

### 2.5 What changes in existing canon

| Existing text | Proposed change |
|---|---|
| City plan 6.1: never call a Gate tower "the Tower", which is the virtual examination | Keep the first half. "The Tower" now means the real one. The other is "the examination" |
| `AWAKENED_GRADES.md` sections 3 and 7: growth only from practice under daily and weekly ceilings | Practice keeps its ceilings. **First clears of real floors stand outside them.** The owner's decision already overrides the strict limits [O] |
| `AWAKENED_GRADES.md` section 7: never a power ladder that buys the world | Kept. Class power counts only in the Tower, Gates, the Realm and awakened sport. It never improves an ordinary skill |
| `REALISM_AND_COMBAT_PLAN.md` section 2: no kill experience | Kept. Clears give growth, kills give none |
| `AWAKENED_GRADES.md` section 6: grades never decay | Kept for the certified letter. Levels can now be lost by a defeat in the Tower [O] |
| `SYSTEMS.md` section 6: a mission left midway resumes at its entry; earlier points can be reopened | Kept everywhere else. In a Tower fight the journal of 2.4 resumes the fight itself, and the fall book follows a life to its earlier points |
| `GAME_PLAN.md` section 1: "Not a power fantasy with a life-sim coat of paint" | For the owner to reword. This design gives a full power fantasy to those who climb, inside a life that is complete without it |

---

## 3. How it stays endless

### 3.1 Building blocks

| Level | Made of | Made by |
|---|---|---|
| **Room** | 12 to 40 m, one of about 40 authored shells: hall, bridge, gallery, shaft, yard, stair | Authored |
| **Floor** | 3 rooms, then the boss room. One family leads and one supports. One **floor law** | Floors 1 to 10 by hand; later ones from the seed |
| **Tier** | 10 floors under one theme. Tier boss on the tenth | Themes, bosses and order of tiers 1 to 10 authored (table below); later tiers drawn |
| **Tower** | No last tier | - |

**Seed.** A floor is a pure function: `hash(climb seed, generator version, floor number)`. It works like `RealmGenerator`, uses integers only and has no hidden state. The climb seed comes from the life's seed, so two lives meet different floors above floor 10, and one life always meets the same floor 37. Weekly and seasonal floors use a seed from the date.

**Every tier brings a new place, a new tier boss and one new rule, from tier 2 on.** Difficulty grows by new ideas and mixtures, not only by numbers.

| Tier | Floors | Theme | Tier boss | New rule from here on |
|---:|---|---|---|---|
| 1 | 1 to 10 | Ten places, ten lessons (section 6) | **Span**, 14 m bridge | - |
| 2 | 11 to 20 | **The Salt Stair.** White terraces, brine pools, blinding noon | **Brinewheel**, 8 m. A water-lifting wheel that circles the arena and floods whatever sector it leaves. Trial boss for E | A second group may come in behind you |
| 3 | 21 to 30 | **Cable Hall.** Winches, hanging floors, long drops | **Tensioner**, 7 m. Hauls the arena in, metre by metre, until its cables are cut | Three attack at once. Two floor laws on every third floor |
| 4 | 31 to 40 | **The Glasshouses.** Hot light, wet leaves, glass that sings. **New family: Glasswork** | **The Annealer**, 6 m. Soft and slow when hot, hard and deadly when cold; the climber chooses which, by where it is lured | Bosses borrow one move from another family |
| 5 | 41 to 50 | **The Dry Docks.** Hulls as big as streets, propped on timber | **Keelwalker**, 20 m long. A ship's frame on legs; you fight under it, on it and inside it | The rooms move during the fight |
| 6 | 51 to 60 | **Paper City.** Folded streets that open as you walk | **The Folded Block**, 9 m. A whole street that stands up. Trial boss for D | Two half-size bosses together |
| 7 | 61 to 70 | **The Weather Decks.** Masts, charged wire, black cloud. **New family: Stormwork** | **The Long Mast**, 16 m. Falls like a felled tree, again and again, and the lightning follows it | Four attack at once |
| 8 | 71 to 80 | **The Undercity.** Kolkata upside down, hanging from a roof of stone | **Counterweight**, 10 m. **It breaks in during the first room and hunts you through all three** before the last fight | The boss may arrive early |
| 9 | 81 to 90 | **The Regulator.** Pendulums the size of houses | **Halfbeat**, 12 m. Half the arena runs at double time, and it decides which half. Trial boss for C | The floor law changes in the middle of the floor |
| 10 | 91 to 100 | **The Breakwater.** One wall, one sea | **Breakwall**, 9 m high, 30 wide. It does not attack. It lets through wave after wave, forty monsters in all, and then it comes | Great waves: up to 12 active, one following another |

- **Trial bosses above 100,** outlines only: floor 120 (B), two tier bosses that hate each other in one arena; floor 160 (A), a boss that uses the climber's own four skills; floor 190 (S), a boss of five phases across a whole tier of rooms, never the same order twice.
- **After tier 10** the generator draws theme, boss and rules from everything above, in pairs not met before. New authored families can be added in updates without moving old floors.
- **Endless is honest, not magic.** Floor 400 has no new monster. It has a mix that has not been met before.
- **Floors 71 to 80 are tested as a block** before anybody calls the climb endless: a tester who plays all ten must be able to say what was new in each.

**One floor in each tier is a victory run.** The floor ending in 3 is made for a level five lower, with twice the monsters in groups of up to 12. Crowds that were a fight a week ago fall in seconds. It pays as a normal floor of its number. This is where a climber feels how strong they have become.

**What never repeats too soon:** no family leads two floors running; no law within five floors; **no boss within five floors**; no room shell twice on one floor. (The first draft said no boss within ten. With ten bosses that allows only one fixed order for ever.) Span and the other tier bosses return as ordinary floor bosses one tier after they were first beaten, at half size, so the pool grows from nine to eighteen by floor 100.

### 3.2 Floor laws

One sentence shown at the door, the same for monsters and climbers. Laws make a fight different; they are not puzzles that stop it. The first twenty:

| Law | Effect |
|---|---|
| Heat stays | A struck place glows for 6 s and burns whoever stands there |
| Heavy air | Dodges are shorter, heavy hits hit harder |
| Long shadow | Standing in shadow restores stamina twice as fast |
| Hard echo | Every fourth hit on the same target repeats at half strength |
| Low tide | Ankle water; shocks travel through it |
| Loose floor | Slabs fall 2 s after a heavy hit, and return |
| Cross wind | Thrown things drift; long jumps with the wind |
| Slick | Everybody slides a little, bosses too |
| Bright metal | Parries flash and stagger everything within 3 m |
| Thin walls | Pillars can be broken, by both sides |
| Twin | The last monster of a room splits in two |
| Borrowed fire | A beaten monster leaves its element on your weapon for 10 s |
| Rising | The room climbs during the fight; the edges leave first |
| Slow dust | A cloud slows all that stands in it |
| Drumline | Hits on a marked beat are stronger; the beat is seen and heard |
| Magnet | Metal bodies pull together |
| Glass hour | Meters move twice as fast in both directions |
| Mirror | Left and right moves of monsters are swapped |
| Tether | Two monsters share damage until the thread is cut |
| Open sky | No ceiling; monsters arrive from above, always with a shadow first |

### 3.3 Coming and going

- **Rope** is the checkpoint: a thick rope with a brass ring on the wall. There is one at the entrance, one before the boss door, and one in the landing above the boss. Touching it saves.
- **A cleared floor stays cleared.** The next visit begins at any landing already reached.
- **Leaving:** walk out from a rope, or pull the cord between fights. Both are free. A cord pulled during a fight is a defeat.
- **There is no saving inside a fight.** The journal of section 2.4 only carries a fight across a quit or a crash.
- **Going back down is fun on purpose.** Three tiers below you, your hits count eight times. A boss that took four minutes falls in under half a minute. It gives materials and no growth. **After a fall, going back down is also the way to win levels back** (section 2.4), but only on floors made for at most five levels below you.
- **A defeat on an old floor costs what that floor costs,** not what your highest floor would.

### 3.4 Weekly, seasonal, records

| Floor | How it works |
|---|---|
| **The Open Floor**, every week, Monday 06:00 to Sunday 22:00 | One floor from the date's seed, the same for the whole nation. **Power is set equal, so only play counts.** Three counted runs. Score from time, falls and marks. It is run in imitation halls at the Landing, so a fall costs points only and a ban does not close it |
| **The Season Stair**, 13 weeks, four a year | Ten floors with one weather: Heat, Monsoon, Clear Sky, Fog. Also imitation halls: no growth, no price. Results are published with the quarterly rankings |
| **The Archive** | Every past weekly and seasonal floor of this life stays open. Nothing is lost by living a busy month |

**Boards:** highest floor (India, then world), Open Floor of the week, best team, solo, first to clear a floor. The other names are simulated climbers from the cohort system, and become lasting people when the player first hears of them (existing rule). Named classmates climb by their own calendars. A national first is announced on the phone, on the record wall and in the light of the amber band.

The boards are honest: this is an offline game and it says that the other climbers belong to its world.

### 3.5 Numbers that keep their meaning

**A floor is made for a class level: floors 1 and 2 for level 1, floors 3 and 4 for level 2, and so on.** Floor level = (n + 1) / 2, rounded down. The class document owns the climber's level and how it is earned; this document only says how strong a floor is. **This section is the only strength rule in the game. Other documents point here.** The rule is the one its draft check uses today (`Tools/Classes/class_growth_check.py`, function `par`).

**Five levels are one tier, and one tier is a factor of two.** Let *g* be the climber's level minus the floor's level.

- Damage dealt = 2^(g/5), held between a quarter and eight times.
- Damage taken = 2^(-g/5), never under a quarter, never over four times.

| g, levels | -10 | -5 | -2 | 0 | +2 | +5 | +10 | +15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dealt, in thousandths [C] | 250 | 500 | 758 | 1,000 | 1,320 | 2,000 | 4,000 | 8,000 |
| Taken, in thousandths [C] | 4,000 | 2,000 | 1,320 | 1,000 | 758 | 500 | 250 | 250 |

In the rules this is an integer table, not floating-point arithmetic. **Every fight therefore stays inside the combat rules' 0 to 100,000 meters.** Floor 900 needs no billion-point health bar. The screen shows your level, the floor's level, and one word: *crushing, strong, even, hard, brutal*. Nothing else has to be compared.

**One table, one limit for each place:**

| Place | Most that level can multiply your damage | Level of the place | Gear counts |
|---|---:|---|---|
| **The Tower** | 8 times | the floor's | yes, up to 2 levels |
| **Gates, Deep Realm** | 3 times; damage taken never under a third | by rank: F 3, E 12, D 32, C 47, B 62 | yes, up to 2 levels, inside the same limit |
| **Open Floor, sport** | 1: everybody equal | - | no |
| **Examination** | 1: **full class powers [O], and everybody counts as level 1** (section 7) | - | no, the hall lends the plain first tool of your class |
| **Practice hall** | 1, also for lent power | - | no |

The Gate levels are the levels at which an all-in climber passes each grade in the class script, rounded **[C, then chosen]**; F is a guess. Dimensions never multiply strength on top of this table. They shape *how* a class works: reach, rhythm, duration, number of targets.

### 3.6 Massive growth without a dull grind

| Source of class growth | Amount | Limit |
|---|---|---|
| First clear of an ordinary floor | The main source | Once a floor |
| First clear of a tier boss | Three ordinary floors | Once |
| Mastery mark | A tenth of the floor | Once a floor |
| Repeating a floor | A fifth of the floor, less when it is far below you | Three times a floor, then nothing |
| Any floor cleared while below your highest level | **One lost level back** (section 2.4) | Until the highest level is reached |
| Training, work, practice | Small and steady | The class document's |
| Gear | Counts as up to 2 levels while worn (places: section 3.5) | Works fully only up to one tier above your best clear |

**The test this curve has to pass:** somebody who clears floors in order runs **two to three levels ahead** of the Tower. Only a defeat sends them back, for as many easy floors as levels were lost. The class script shows this for 200 paper lives of each kind, with bans, lost levels and dropped gear counted [C]. Two floors pay 10 to 23% more than a level needs.

**A level is only half of growth.** What a player feels is new power. **This is the one table of what a floor gives; the class document points here.**

| First clear of | Gives |
|---|---|
| Every floor | Experience, materials, a keepsake |
| **1, 4, 7** | **A technique**, one of three |
| **10** | **First road** of the class: the first skill changes |
| Fifth floor of tiers 2 to 10 | **A technique**, one of three |
| **20** | **Fourth skill** (second road) |
| 30 | Great step: one skill reaches a whole ring |
| 40 | Great step: another skill, or the same one farther |
| **50** | **Great form** of the third skill (third road) |
| 60 | Great step: breaks walls and pillars |
| 70 | Great step: follows or lasts |
| **80** | **The road not taken:** the other fourth skill, too |
| 90 | Great step: shared with the whole team |
| 100 | Great step: stops a wave 9 m wide |
| 150 | The other great form |
| 180 | Great step: changes the arena |
| Other floors | A fitting or a dye, one of three |

- So there is a real change to how you fight on floors 1, 4, 7 and 10, inside about the first two hours of climbing (114 minutes on section 6's estimates, plus lost attempts) [E], and at least twice in every later tier.
- **Two doors open a road, whichever comes first:** the boss of floor 10, 20, 50, 80 or 150, or **level 10, 15, 30, 45 or 80** reached in any way. A climber normally gets it from the boss. Somebody who grows by work gets it by level.
- A technique offer always shows three the class can use. The number that must be written is in the class document, section 4.6.
- **It is visible.** Better gear, light on the hands, and heads turning in the lane.

**Against the grind:** no kill rewards; repeated floors give full materials once a day, then half, then a tenth; no floor asks for a number of anything. **Easy floors are not a wage:** materials lose a tenth of their amount for each level the floor is below you, down to a tenth, and the Landing buys low-tier materials only up to a weekly limit. The test: a week of old, easy floors must earn less than the same hours in the lowest-paid job of the game. The rupee figures are set in ET-3 against the job data, not guessed here.

**Grades.** The grade borders of `AwakenedProgression.cpp` fall next to tier bosses. Beating that boss counts as the field part of the assessment. Climbers usually have the rating a little earlier, because training adds to it and they run ahead, so the boss decides:

| Grade | E | D | C | B | A | S |
|---|---:|---:|---:|---:|---:|---:|
| Rating needed (existing) | 150 | 300 | 450 | 600 | 750 | 900 |
| Reached at about floor [C, from rating = 51 + 9 x level] | 22 | 56 | 90 | 122 | 156 | 190 |
| Trial boss | 20 | 60 | 90 | 120 | 160 | 190 |

The licence itself still comes from the National Gate Authority, with its withdrawal and rescue test, because a licence is about other people's safety. Above S the climb simply goes on.

### 3.7 Climbing against the rest of life

A visit has a **fixed price in game time**, shown before entry, whatever the player's real speed. Leaving before the boss room costs half. **The journey is not inside this price.** It is a normal ride, charged once for each visit, and shown together with the floor's price before leaving home.

| Floors | Game time for one floor |
|---|---|
| 1 to 30 | 2 hours |
| 31 to 100 | 4 hours |
| 101 and up | 6 hours |
| Any floor you have cleared before | half of the above, at least 2 hours |

[PATHS_AND_PROGRESSION.md](PATHS_AND_PROGRESSION.md) counts twelve useful two-hour blocks in a working week. The median level and floor of an average climber, with every ban, lost level and dropped coat counted **[C, class script]**:

| Life | Blocks a week in the Tower | 13 weeks | 26 weeks | 1 year | 2 years | 3 years | 5 years |
|---|---:|---|---|---|---|---|---|
| All in | 8 | L16, floor 32 | L26, floor 51 | L45, floor 88 | L76, floor 148 | L106, floor 209 | L161, floor 318 |
| Mixed, with study or a job | 4 | L13, floor 24 | L24, floor 43 | L40, floor 76 | L69, floor 131 | L95, floor 182 | L145, floor 285 |

Grade S comes after 137 weeks all in and 164 mixed, with about 46 to 53 real hours of climbing **[C from 12 minutes a visit]**. Before the owner's price for defeat the same model said 78 and 131 weeks. So a fall now has a real weight, and the climb is still fast compared with the older plan, where grade S is a goal of middle life. The loss table is one table and can be made harder or softer after people have played.

**What the other hours buy, so the choice is real:**

- A rested, fed climber starts with full stamina. A tired one does not. This is the existing `Condition` rule, nothing new.
- University, work and people have their own ladders that no floor replaces.
- Climbing pays in materials and money, about a skilled wage for tiers 1 to 3 and more above. A job pays every month.
- Family and friends notice absence, by the existing obligation and relationship rules.
- **People who never climb touch the Tower too:** forge and loom workshops, net crew, medics, reporters, researchers, the tea stall by the door.

**No paid power [O].** Nothing that affects play can be bought with real money.

---

## 4. Monsters

### 4.1 Common rules

- **Tower-made.** The Tower makes its monsters out of worked material: fired clay, thread, metal, river water, drum and string, stone and shadow. They are fierce, fast and big. They are not animals, not people, not spirits and not figures of any faith. No faces, no human voices, no many-armed figures, no snakes, bulls or elephants.
- **Families are named after material and motion, never after makers.** The first draft said "Kilnborn" and "Loomborn". Being born to a craft is how caste works, and craftspeople are heroes in this game, so those names are gone for good.
- **How they end:** they break into the material they were made of, in a burst of dust, thread, sparks, water, sound or light. No blood, no body.
- **Tells:** the body moves first, then a sound, then a light. The number below is the shortest tell of the main attack at normal difficulty. **None is under 24 ticks.** Shape and sound carry the warning; colour only repeats it.
- **How many attack at once:** two on tier 1 and 2, three from tier 3, four from tier 7. The others circle and threaten. The examination's rule of one at a time stays for the examination.
- **Size** is height, or length where it says long. Class S small, M middle, L large.
- **Weakness** gives half as much damage again, as a stagger does in the present rules.

### 4.2 Family 1: Kilnwork (fired clay, heat, chimneys)

| Name | Size | Behaviour | Tell, ticks | Weakness | Sound | Blender builds |
|---|---|---|---|---|---|---|
| **Cinderling** (S) | 0.6 m | Glowing lump on three stub legs. Comes in packs of 4 to 6 and leaps | Squats, cracks glow: 28 | Any hit; water | Crackle, a pop | 3 lump bodies, 3 legs, inner glow shell |
| **Kilnback** (M) | 1.5 m, 2.4 long | Low domed oven on four thick feet. Charges 6 m in a line, then must cool | Drops its front, mouth roars open: 40 | Vent at the back, open 60 ticks after a charge | Bellows breath, brick scrape | Dome with 24 loose bricks, door, vent, 4 feet |
| **Shardfan** (M) | 1.9 m | Turning clay stem with a fan of broken pot pieces. Throws three in a spread, regrows them | Fan folds shut: 30 | The stem, while the fan is empty | Rattle, whirr | Stem, fan ring, 12 shards |
| **Slipcaster** (M) | 1.7 m | Heavy jug body. Pours wet clay that slows, then sets and can be broken | Tips back on its base: 36 | Its spout, while pouring | Glug, slap | Jug, spout, arm, 3 pool shapes |
| **Chimney Strider** (L) | 4.2 m | Three-legged chimney. Stamps, and rains embers in marked circles | One leg rises high: 46 | Each knee; two broken knees bring it down | Deep draught, brick groan | Stack in 4 rings, 3 legs with knees, cap |

### 4.3 Family 2: Threadwork (thread, wood, cloth)

| Name | Size | Behaviour | Tell, ticks | Weakness | Sound | Blender builds |
|---|---|---|---|---|---|---|
| **Bobbin** (S) | 0.5 m | Rolls in pairs with a trip thread between them | Spins on the spot: 26 | Cut the thread and both stagger | Fast ticking | 2 bobbins, thread strip |
| **Shuttle** (S) | 1.4 m long | Steel-tipped wooden dart. Flies straight from post to post through your place | Hangs still and points: 28 | Sidestep and it sticks in the wall for 70 ticks | Rising hum, thunk | Body, tips, thread reel |
| **Heddle** (M) | 2.2 m | Tall comb on two feet. Drops a wall of taut thread and walks it forward | Teeth part left and right: 34 | The top bar; fire or a blade opens the wall | Comb click, string whine | Frame, 40 teeth, 2 feet, thread wall |
| **Indigo Drape** (M) | 2.0 m | A flying sheet of dyed cloth, empty inside. Wraps a target and squeezes | Spreads wide and goes flat: 32 | While wrapped round a pillar or a shield | Cloth snap, wet slap | Cloth on 24 bones, weighted hem |
| **Great Knot** (L) | 2.6 m | Ball of ship's rope. Throws an end, pulls you in, then slams | Loose end whips backward: 40 | Pull back and it unrolls to a soft core | Rope creak, thud | Ball in 6 shells, 3 rope ends |

### 4.4 Family 3: Castwork (cast iron, bell metal, wire)

| Name | Size | Behaviour | Tell, ticks | Weakness | Sound | Blender builds |
|---|---|---|---|---|---|---|
| **Rasp** (S) | 0.4 m | Hopping steel burr. Clings to armour and wears it down | Flattens like a coin: 26 | Dodge to shake it off; magnets | Grinding buzz | 2 burr shapes |
| **Anvilhead** (M) | 1.8 m | Broad two-legged slab. Overhead hammer that cracks the floor | Both forearms lock together: 44 | Back and sides; front plate stops light hits | Iron footsteps, a ring | Torso, 2 hammer arms, legs, front plate |
| **Wiredrawer** (M) | 2.0 m | Reel-bodied. Sweeps a 3.5 m wire in a half circle at knee or chest height | Wire whistles overhead twice: 34 | Step in close; the reel jams when parried | Whistle, metal zip | Reel, 2 legs, arm, wire strip |
| **Quench** (M) | 1.6 m | Trough on legs. Spits steam in a cone and hardens other metal monsters | Lid lifts and rattles: 30 | Tip it over with a heavy hit | Hiss, boil | Trough, lid, 4 legs |
| **Crucible Hauler** (L) | 3.0 m | Carries a pot of white metal. Leaves lines of fire, then pours a pool | Pot tips the other way first: 50 | The pot's hinge pin; its own pool hurts it | Chain drag, roar | Body, yoke, pot, pin, 2 legs |

### 4.5 Family 4: Siltwork (tide, silt, reed, gates)

| Name | Size | Behaviour | Tell, ticks | Weakness | Sound | Blender builds |
|---|---|---|---|---|---|---|
| **Slurry** (S) | 0.7 m | Mud with broken tile in it. Slides under blocks and grabs feet | Surface turns glassy: 26 | Cold or a heavy hit when it is still | Suck, gulp | 2 mud forms, tile pieces |
| **Eddy** (M) | 1.2 m | A standing whirl. Pulls everybody inward, then bursts | Narrows and speeds up: 30 | Throw anything heavy into it | Low swirl, a gulp | Water cone, 8 bits of drift |
| **Reedback** (M) | 2.2 m | Mound with a crest of hard reeds. Hides as a clump, fires a volley upward | Crest bends the wrong way: 32 | Its flat front, when the crest is spent | Dry rustle, twang | Mound, 30 reeds in 5 groups, 4 legs |
| **Sluicejaw** (L) | 1.7 m, 3.0 long | Two iron gate plates that snap together, dragging a tail of chain | Plates grind open: 36 | Jam the plates; the wheel on its neck | Rust squeal, clang | 2 plates, neck wheel, body, chain tail |
| **Bore** (L) | 2.4 m, 6.0 wide | A running wave full of timber. Crosses the room along a lane, turns and comes again | Water draws back from the lane: 48 | Stand high, or break it on a pillar | A long rising rush | Wave front, 10 timbers, foam |

### 4.6 Family 5: Soundwork (drum shell, string, gong)

| Name | Size | Behaviour | Tell, ticks | Weakness | Sound | Blender builds |
|---|---|---|---|---|---|---|
| **Clapper** (S) | 0.5 m | Hopping metal tongue. A ring of sound that slows | Stands bolt upright: 26 | Hit it in the air | Two quick tinks | 2 tongues, spring foot |
| **Drumhide** (M) | 1.6 m | Barrel body, a skin at each end. Beats out rings to jump or guard | Skin draws inward: 36 | The rear skin; four hits split it | Deep thump you feel | Shell, 2 skins, lacing, 3 feet |
| **String Rake** (M) | 2.3 m | Tall bent frame. Plucks thin cutting lines across the floor, one after another | A string stretches back: 30 | Parry a line and it snaps back | Plucked notes, low to high | Bow frame, 7 strings, 2 feet |
| **Answerer** (M) | 1.8 m | Smooth hollow shell. Gives back the last kind of attack used on it | Hums your blow: 32 | Change your attack; it cannot answer two kinds | Your own hit, lower | Shell in 3 plates, inner glow |
| **Gong Bearer** (L) | 3.2 m | Walks behind a great disc. Bursts of sound, then rolls the disc | Disc swings back out of the way: 48 | Behind the disc; a heavy hit makes it ring and stun itself | Huge slow swell | Disc, carrier frame, 2 legs, striker |

### 4.7 Family 6: Stonework (stone instruments, shadow, light)

| Name | Size | Behaviour | Tell, ticks | Weakness | Sound | Blender builds |
|---|---|---|---|---|---|---|
| **Tally** (S) | 0.5 m | Stone counters. Three in a row link and fire a beam along the row | They click into line: 28 | Break the middle one | Stone clicks, counting | 3 counters |
| **Gnomon** (M) | 2.0 m | Walking stone blade. **Its shadow is the weapon** and sweeps like a clock hand | Shadow darkens before it moves: 34 | Stand on its bright side; the hinge at its foot | Stone turning | Blade, base, 3 feet, shadow plane |
| **Stairling** (M) | 1.5 m | Folding steps. Becomes a wall, a ramp or a slam | Steps ripple upward: 32 | Its underside, when it stands up | Slab knocks | 6 steps on hinges |
| **Lattice** (M) | 2.4 m | Carved stone screen. Light through its holes makes a moving net of burning spots | Holes brighten one by one: 38 | Put it between you and another monster | Glassy chime | Screen, 2 feet, 3 hole patterns |
| **Meridian** (L) | 3.4 m | Three rings, one inside another. Rolls, stops, and snaps its rings shut | Rings line up flat: 50 | The hub, when all rings are level | Heavy bearing, then silence | 3 rings, hub, pointer |

### 4.8 Two later families, in outline

Three monsters each to begin with. They keep every rule of 4.1.

| Name | Size | Behaviour | Tell, ticks | Weakness | Sound |
|---|---|---|---|---|---|
| **Float** (Glasswork, S) | 0.6 m | Hollow bubbles that drift in a string; one bursts and the rest follow | Swells and clouds over: 28 | Cold makes them heavy; they drop and shatter | Wet finger on a rim |
| **Pontil** (Glasswork, M) | 2.1 m | Long iron rod with a glowing gather at the end. Swings it like a hammer, then lets it stretch into a whip | Gather droops, then pulls tight: 36 | Strike the rod when the glass is stretched | Low roar, sharp ping |
| **Cullet** (Glasswork, L) | 3.0 m | A heap of broken panes that slides, rears up and falls as a sheet | All panes turn edge-on: 46 | Its own reflection: bright light stops it for a moment | A cart of glass going over stones |
| **Spar** (Stormwork, S) | 1.2 m long | Splintered yard-arm that glides and drops on its point | Hangs level, then tips: 28 | Hit it from the side while it glides | Rope whistle |
| **Downlead** (Stormwork, M) | 2.4 m | A walking lightning conductor. Plants itself, and the next flash comes to it and leaps to whoever is nearest | Ball at the top glows, hum rises: 40 | Stand near metal and the flash takes that way | Rising hum, dry crack |
| **Reefing Frame** (Stormwork, L) | 4.0 m | Canvas on a folding frame. Catches the wind, sweeps the deck, folds round a climber | Canvas fills with a bang: 48 | Cut the reef lines and it blows away | Heavy canvas, tackle blocks |

### 4.9 What Blender has to make

- Seven files: `kit_climb_kiln.py`, `_loom`, `_foundry`, `_river`, `_sound`, `_reckon`, `_boss` (split when one passes 700 lines), under `Tools/Art/KIT_RULES.md`. IDs `kit.climb_<family>.<piece>`. One surface file each.
- **Bodies are rigid parts on a simple bone tree** (6 to 20 bones). Clay, iron and stone do not bend, so motion is cheap and looks right. Only Indigo Drape, the ropes and the drum skins need soft bones.
- Triangle targets **[E]**: small 8,000 to 15,000; middle 25,000 to 45,000; large 60,000 to 90,000; bosses 150,000 to 300,000. Three lower versions of each.
- Each monster needs these clips: idle, walk or roll, turn, one per attack, stagger, break. Breaking uses the same parts, thrown.
- Existing surfaces cover most of it: `terracotta`, `brick_old`, `iron_dark`, `riverside_silt_wet`, `riverside_rope`, `riverside_iron_rust`, `cloth_blue`, `tower_basalt`, `tower_laterite`, `tower_bronze`. New ones: hot clay cracks, white metal, drum skin, thread wall, shadow plane. Later: `kit_climb_glass.py`, `kit_climb_storm.py`.
- The examination keeps its own opponents (ridge sentinel, resonator pylon). They are never used in the real Tower, so the player can always tell which they are in.

---

## 5. The ten bosses

They guard floors 1 to 10. Later they return with new laws and new moves, among the tier bosses of section 3.1.

### 5.1 Common rules

- **Three phases.** Each has a full Resolve bar of 100,000. A new phase starts with a short safe moment: the boss changes shape and the player breathes.
- **Bulk.** The share of raw damage a boss takes is a field in its data, a new one in the rules.
  - **Before classes exist (ET-1): 150 thousandths.** The present light chain gives 51,000 in 95 ticks. Striking 35% of the time, three phases last about 213 seconds; at 50%, 149; at 25%, 298 **[C]**.
  - **With classes: 80 thousandths**, because skills count too. Alone at an even level the 24 classes need 173 to 232 seconds on paper, the slowest 1.34 times the quickest **[C, class script]**. With 150 it would have been 77 to 213 seconds and 2.8 times.
  - Target: 2.5 to 5 minutes, and at most 1.6 times between classes. The script and ET-5 both test it.
- **No boss can be held still.** Stopping effects fill its balance bar. A full bar staggers it for 60 ticks, then it cannot be stopped for 500 ticks: at most 10.7% of a fight for any team **[C]**. Moves that may be interrupted carry a mark in the data and a broken outline on screen. Test: four climbers with only control skills stay under 20%.
- **Healers and protectors can win alone** through *returned force* (class document, section 2.4a).
- **For a team, a boss is tougher:** its bars count 1.7 times for two climbers, 2.3 for three, 2.8 for four. A team is still quicker than one person.
- **No boss needs a particular class.** The arena always offers a tool for its mechanic, and every class family has its own quicker answer.
- **Two endings with equal reward.** *Break it*, or *still it*: do the named thing in phase 3 and it stops, whole. A stilled boss greets the climber later as a landmark and gives another keepsake. Growth, techniques and materials are the same. Where the table says "none", breaking is the only end.
- Class families: **Rakshi** (weapon, wrestling and shield), **Karigar** (mage-engineers), **Vidya** (science and Tattva casters), **Arogya** (menders), **Pathik** (scouts and archers), **Sabha** (rhythm, signals, leading a team).

### 5.2 The list

| # | Boss | Size | Arena, metres | Mechanic in one line |
|---:|---|---|---|---|
| 1 | **Firemouth** | 3.6 m high, 5 long | 24 x 24, four brick pillars | Lure its charge into a pillar |
| 2 | **The Walking Loom** | 5 m high, 6 wide | 28 x 20, six posts | Its threads hold it up as well as you down |
| 3 | **Floodjaw** | 3 m high, 8 long | 30 x 18, two raised walks | Two hand wheels turn the water against it |
| 4 | **The Flawed Casting** | 4.5 m | Round, 26 across, central pit | Find the crack: it moves with each blow |
| 5 | **Thunderhide** | 4 m high, 5 wide | Round, 24 across | Answer its four beats |
| 6 | **Noon** | 7 m stone blade | Round, 32 across, twelve lamps | The shadow burns, the lamps move it |
| 7 | **The Turned Stair** | 6 m | 24 x 24, five step levels to 5 m high | The floor is its body |
| 8 | **Longwave** | 5 m high, 14 wide | 40 x 16 pontoon deck | It comes from the side the deck tilts to |
| 9 | **The White Ladle** | 5.5 m | 34 x 16, moving belt down the middle | Its own metal, thrown back, freezes it |
| 10 | **Span** | 14 m high, 40 long | 36 x 14 bridge deck | The deck you fight on is what it is made of |

### 5.3 Phases and tells

Tells in ticks after each move. All can be dodged or walked out of. (G) can also be guarded.

| Boss | Phase 1 | Phase 2 | Phase 3 |
|---|---|---|---|
| **Firemouth** | Charge 48; mouth blast, cone 40; stamp 34 (G) | Roof opens: ember rain in marked circles 50; double charge 44 | Shell gone, faster: rolling fire ring 42; triple stamp 30 (G); overheat 90, a big opening |
| **Walking Loom** | Beam slam 44 (G); thread wall 38 | Shuttles fly between posts 32; web floor 46, cut a path | Hangs from its last three threads: swing across the arena 52; bobbin storm 36 |
| **Floodjaw** | Bite 38; tail chain sweep 34 (G); lunge 42 | Room floods to the knee: undertow pull 46; wave 48 | Dives and strikes from below, bubbles first 54; jaw storm, three bites 32 |
| **Flawed Casting** | Swing, wide sweep 44 (G); drop, ring of force 50 | Fills with white metal: spray 40; molten ring 48 | Cracked and ringing: pulse in three bells 60; spin 38 (G) |
| **Thunderhide** | One beat, one ring 40; body slam 44 | Four beats in a pattern shown first 48; skins launch Clappers 36 | Double time 30, with a full pattern warning of 96 before it; last great beat 100, parry it or hide |
| **Noon** | Shadow sweep 46; stone fall 42 (G) | Two shadows, opposite ways 50; light net 44 | Arena goes to dusk; the only safe place is by a lit lamp 72; blade fall 60 |
| **Turned Stair** | Steps rise under you 36; slab slap 34 (G) | The room turns a quarter 90; rolling flight of steps 44 | It stands up from the room: crush 56; stair storm 34 |
| **Longwave** | Long wave from one side 60; timber volley 38 (G) | Deck tilts, wave from the low side 54; grab and drag 40 | Three waves with one gap each 58; wall of water 90, break it or hold on |
| **White Ladle** | Pour line 46; hook sweep 36 (G) | Belt runs: moulds arrive, some explode 50; splash cone 40 | Ladle swings loose on its chain 44; full pour over half the arena 80 |
| **Span** | Leg stamp on the deck 48; cable whip 36 (G) | Pulls deck plates away 54; rivet hail 40 | Climbs on to the deck: girder clash 46; the whole bridge bucks 70; last leap 96 |

### 5.4 How each class family answers

| Boss | Rakshi | Karigar | Vidya | Arogya | Pathik | Sabha | Still it by |
|---|---|---|---|---|---|---|---|
| **Firemouth** | Bait it, brace, step off, strike the vent | Mine a pillar so it falls on it | Cool the shell to crack it | Shield the team in the ember rain | Run it round, shoot the vent | Call the charge; the whole team dodges sooner | Shutting its door during the overheat |
| **Walking Loom** | Cut leg threads, or hold one and make it stumble | Anchor its shuttles to a post | Burn the web floor | Free the wrapped quickly | Run along the thread wall | Order the cuts so that it tips | Tying its last three threads to the posts |
| **Floodjaw** | Jam the jaw, then hit the neck wheel | Rig the hand wheels to turn alone | Freeze or part the water | Keep hold in the undertow | Dive aside, turn a wheel | Two people, two wheels, one count | Opening both wheels and letting the river go |
| **Flawed Casting** | Follow the crack; take the ring on the shield | Clamp a resonator that shows the crack early | Heat, then chill the crack | Guard ears and balance in the bells | Ring it with shots to locate the crack | Sing its tone and it rings against itself | Pouring metal into the crack: whole, it falls silent |
| **Thunderhide** | Parry the great beat, strike on the off beat | Place a drum that cancels one beat | Send the ring back | The team recovers on each rest | Jump rings, cut lacing | **Take over the rhythm for four beats** | Playing its pattern back on the arena's blocks |
| **Noon** | Carry a lamp under a shield, break the foot hinge | Mirrors turn the shadow on Noon | Light lamps from afar | Heal by lamplight at double rate | Relight lamps on the run | Send each climber to a lamp in time | Lighting all twelve lamps at once |
| **Turned Stair** | Hold a slab up; strike the keystone when it stands | Prop two steps so the room cannot turn | Turn a flight aside | Catch those who fall | Climb it | Read the turn one beat early for all | Setting its keystone back in place |
| **Longwave** | Brace behind the capstan, split the crest | Raise the pontoon's breakwater | Bend or freeze one wave | Pull people from the water with a line | Ride the tilt to the high side | Move the team's weight and tilt the deck | Opening the deck gates so that it runs out |
| **White Ladle** | Knock moulds back, turn the splash aside | Reverse the belt | Chill the pour mid-air | Clear burns before they stack | Shoot the hinge pin | Signal which moulds are safe | Letting it pour into an empty mould the right way up |
| **Span** | Hold a girder clash, cut cables on a downed leg | **Rebuild the deck under the team** | Heat one joint, cool the other | Keep the team standing through the buck | Run the cable to its back | Time the great blow of all four | None. It wants to fall. Break it |

---

## 6. The first ten floors

All ten are authored and the same in every life. Rooms are length by width in metres. Numbers are for a team of four; section 2.3 gives the smaller ones. Never more than 8 monsters are active; "then" means a second group. Minutes are **entrance + room 1 + room 2 + room 3 + boss and landing [E]**.

| Floor | Name and look | Law | Room 1 | Room 2 | Room 3 | Boss | Minutes |
|---:|---|---|---|---|---|---|---|
| **1** | **The Brickfield.** Dusk, long kilns, low red sun, smoke | None: learn the basics | Drying yard 26 x 18: 5 Cinderlings, then 6 | Kiln street 34 x 10: 2 Kilnbacks, side gaps to dodge into | Potsherd heap 24 x 22, two levels: 2 Shardfans and 4 Cinderlings, then 1 Kilnback | Firemouth | 1+1.5+2+2+3.5 = 10 |
| **2** | **The Weaving Mile.** A hall without end, cloth hung like walls, daylight through dye | Tether | Thread lanes 30 x 14: 3 pairs of Bobbins | Post hall 26 x 20: 4 Shuttles, 2 pairs of Bobbins | Dye yard 28 x 22: 3 Indigo Drapes, then 1 with 2 Shuttles | Walking Loom | 1+1.5+2+2+4 = 10.5 |
| **3** | **Low Water.** River bed at ebb, boats leaning, mud and mist | Low tide | Mud steps 24 x 16: 6 Slurries | Boat row 32 x 14, decks to jump: 2 Eddies, 2 Reedbacks | Lock chamber 26 x 16: 1 Sluicejaw, 1 Reedback, 4 Slurries | Floodjaw | 1+1.5+2.5+2+4 = 11 |
| **4** | **The Casting House.** Dark, orange, tall furnaces, sparks | Heat stays | Fettling shop 22 x 18: 6 Rasps, then 1 Anvilhead | Quench line 30 x 12: 2 Quench, 2 Anvilheads | Mould floor 28 x 24: 1 Slipcaster, 1 Anvilhead, 1 Quench, 4 Rasps | Flawed Casting | 1+1.5+2+2.5+4 = 11 |
| **5** | **Drum Street.** A night street with no people, only shutters and lanterns that shake with each beat | Drumline | Lantern lane 32 x 8: 6 Clappers | Crossing 24 x 24: 2 Drumhides, 3 Clappers | Roofs 34 x 16, three heights: 3 String Rakes, then 1 Drumhide | Thunderhide | 1+1.5+2+2.5+4 = 11 |
| **6** | **The Night Observatory.** Huge open-air stone instruments under turning stars | Long shadow | Counting court 26 x 26: 6 Tallies in two rows, then 6 | Shadow walk 36 x 12: 3 Gnomons | Screen gallery 28 x 18: 2 Lattices, 3 Tallies, 1 Gnomon | Noon | 1+2+2+2.5+4 = 11.5 |
| **7** | **The Stepped Well.** Steps going down for ever, green water far below, cool echo | Hard echo | Upper steps 24 x 20, 4 m drop: 4 Stairlings | Middle landing 22 x 22: 2 Answerers, 2 Stairlings | Water court 26 x 26: 2 Eddies, 2 Answerers | Turned Stair | 1+2+2+2.5+4 = 11.5 |
| **8** | **Cyclone Deck.** A chain of pontoons in a storm, lightning, ropes, rain | Cross wind | Mooring line 40 x 8: 3 Reedbacks behind cover | Swinging barge 28 x 14: 2 Heddles, 4 Slurries | Breakwater 36 x 18: 1 Bore, twice, with 3 Reedbacks | Longwave | 1+2+2+2.5+4.5 = 12 |
| **9** | **The Rolling Mill.** Red strip racing through steel stands, heat haze, noise | Bright metal | Coil yard 28 x 20: 3 Wiredrawers | Mill line 40 x 12, belt in the middle: 1 Crucible Hauler, 4 Rasps | Turning shed 30 x 26: 1 Meridian, 2 Wiredrawers | White Ladle | 1+2+2.5+2.5+4.5 = 12.5 |
| **10** | **The First Landing.** Out in the open air on the Tower's side. Kolkata lies far below, lights coming on | Rising | Ledge road 36 x 10: 1 Chimney Strider, 5 Cinderlings | Rope yard 28 x 24: 1 Great Knot, 2 Shuttles, 2 Drumhides | Gate court 30 x 22: 1 Gong Bearer, 2 Anvilheads, then 2 Gnomons | Span | 1+2+2.5+2.5+5 = 13 |

**What each floor adds for the player**

| Floor | Teaches | Mastery mark | First clear gives |
|---:|---|---|---|
| 1 | Dodge, light chain, heavy, reading a charge | Firemouth hits three pillars | **Technique:** the first of your class |
| 2 | Cutting links, fighting flyers | Nobody is wrapped | A fitting: longer cord, quick clasp or soft sole |
| 3 | Ground that slows, being pulled | Win without a wheel | A fitting: valve, cork weight or oiled strap |
| 4 | Armour, sides and back | Never stand on glowing ground | **Technique:** a pull, a dash, or an armour-piercing blow |
| 5 | Rhythm, jumping rings | Parry the great beat | A fitting: spring, damper or bell |
| 6 | Watching the floor, not the monster | Keep six lamps lit | A fitting: lens, shutter or bright thread |
| 7 | Changing attacks, height | No falls into the well | **Technique:** a second weapon mode, a blow from the air, or a counter |
| 8 | Lanes, wind, holding on | Stay on deck for all waves | A fitting: anchor sole, storm hood or hook |
| 9 | Everything at speed | Return five moulds | A fitting: heat plate, gear or spindle |
| 10 | Team play in the open | All legs broken before phase 3 | **First road of your class:** your first skill changes for good |

**On the way up:** each landing has a window. From floor 1 the player sees the Landing's roofs, from floor 5 the river, from floor 10 the whole city, with Nabapara and every Gate tower in it. The way back down is a lift, 20 seconds long, that can be skipped.

**Accessibility:** longer tells, wider parry and lower damage are settings, as in the combat plan. They are recorded and never reduce a reward. Counted Open Floor runs show which settings were used.

---

## 7. Practice at school, and the examination

- **The practice hall belongs to `STORY_AND_AWAKENING.md` section 3.** It has ten floors, ten bosses and its own padded "mock-ups" of chalk, slate and bamboo. None of the 30 monsters or 10 bosses here appear in it, so the first real Kilnback is a shock.
- **It shares the machinery:** the same combat rules, room builder, boss phases, attack permits and ropes. What is built for floor 1 of the Tower also runs the hall, and the other way round.
- It builds **the player's own skill**. It gives no growth, because there is no class yet. In a Borrowed Hour the hall lends simulated class power, equal for everybody, which ends with the bell.
- **What a student meets again in the Tower:** charges that end in a wall (floor 1), rings to jump (floor 5), a boss that floods the room (floor 3). The lesson carries over; the fight does not.
- **The examination counts full class powers [O].** Its three floors, nine routes, six methods, one sitting and scoring shape stay. It is an imitation, so nobody is banned and nobody loses a level or a tool there: a defeat costs rank, as today. Everybody counts as level 1 and uses the plain first tool of their class, because the Tower is still shut and gear can be bought. How healers, makers, leaders and scholars score as well as fighters, the limit between the best and worst class, and the proof by bots stand in **`STORY_AND_AWAKENING.md` section 2.6a and nowhere else.**

---

## 8. Building it

### 8.1 What exists and how it is used

| Exists | Use |
|---|---|
| `Tower.*`, `TowerSession.*`, 15 `tower_scenario` files | **Examination only,** and for new lives with the additions of `STORY_AND_AWAKENING` 2.6a. Saves store choice names and are replayed to check them, and the loader refuses unknown keys. The endless Tower must not be pressed into them |
| `RealmGenerator`: seeded, integer, no state | The pattern for `ClimbGenerator` |
| `AwakenedProgression` | Grades and their thresholds. Its 1,000 ceiling and weekly limits stay for practice; class levels are stored beside it |
| `TimeContract`: mission with fixed minutes | The price of a visit |
| `Condition` | Tiredness. A floor with 40 minutes of heavy work and 80 minutes on foot costs 16,800 of 100,000 Energy at present rates **[C]** |
| Awakening floor: sealed room, fade, `Place`, recovery anchor | How rooms are entered |
| `kit_tower*.py` basalt and laterite, `surfaces_tower.json` | Walls, bridges and steps of the real Tower |
| Ranking and cohort code | Pattern for the boards. The examination's own numbers are not touched |

**Combat rules, the true state.** The combat plan's code lives in three snapshot branches and is unfinished:

| Snapshot | Holds | State |
|---|---|---|
| `351a2eb` `snapshot/w-combat` | Rules, definitions, 423 lines of tests | Complete set of files, older behaviour |
| `5e3c736` `snapshot/w-combat-sol-partial` | Same files, newer: lunges, blockers | Partial |
| `dcd2747` `snapshot/w-combat-limit` | Newest header, definitions, motion file | **`CombatRules.cpp` and the test file named in its CMake list are missing, so it cannot build as it stands** |

Start from the header of `dcd2747` and finish `CombatRules.cpp` from `5e3c736`.

**What the rules must learn for this document**

| Today (`dcd2747`) | Needed |
|---|---|
| 3 fighters: player and two opponents | 13: four climbers, eight monsters, one boss; team sides |
| One opponent acts at a time | A permitted number of attackers, by tier |
| Arena up to 12 m from the centre | 24 m |
| One body radius, 340 mm | One per fighter |
| 4 moves each | 8, with a set for each phase |
| Sweep, thrust, burst | Also: thrown, zone on the ground, travelling line, growing ring |
| Resolve bar with plating | Bulk, three phases, the level table of 3.5 |
| Reset after 9,000 ticks (3 minutes) | Off for bosses |
| Player: light chain, heavy, dodge, guard, parry | Also ability slots, filled from class data |

The club bout and the examination encounters must give the same result digests before and after.

### 8.2 New code and data

| New | Holds |
|---|---|
| `ClimbGenerator` | Floor number to rooms, monsters, law, boss |
| `ClimbState` (owner of floors cleared, repeats and falls for all documents), commands `climb.enter`, `climb.reach_rope`, `climb.finish_floor`, `climb.drop`, `climb.choose_reward` | Best floor, marks, repeats for each floor, **fight open** with its journal, day the ban ends, defeats on each uncleared floor, dropped gear (piece, floor, day the crew brings it), the fall book, weekly results. A defeat is one command, `climb.fall`, which sets the ban, the level loss and the dropped gear together or not at all. `climb.finish_floor` also credits the experience, once. Through the one command reducer |
| `ClimbBoards` | Simulated climbers, weekly and seasonal lists |
| Content types `climb_monster`, `climb_boss`, `climb_room`, `climb_floor`, `climb_law`, `climb_theme` | One file a record, one validator |
| Unreal: room builder, monster presenter, boss presenter, companion control, climb HUD | Shows rules, never decides them |

**IDs.** `climb.*` everywhere. `tower.*` already means the examination. Examples: `climb.monster.cinderling`, `climb.boss.firemouth`, `climb.floor.0001`.

**Saves.**

- Schema 15 and hash 11 belong to the timeline and Phase 6. Classes, practice, climb, transport and Gates each take the next free number when their rules have passed their tests, in the order they are merged.
- An old save loads with no floors climbed. A character under 18 finds the door closed.
- The generator version is stored for the life, so an update never changes a floor already offered.
- Size target: under 8 KB **[E]**. Marks are kept for floors, and finished tiers fold into one line.
- **No new random stream.** Streams are written in saves, so adding one is a save change. The generator hashes its own seed.

### 8.3 Frame budget, RTX 5060, 1080p

Same limits as the city: GPU 13.5 ms with a hard limit of 14, 6.5 GB of video memory, 60 frames a second. **All figures [E]. Nothing has been measured.** The city is not loaded during a climb, which frees most of its memory.

| Item | Budget |
|---|---|
| Monsters active | 8 and a boss, or 12 without one |
| Climbers | 4 |
| Triangles from fighters in view | 900,000 before lower versions |
| Bones animated a frame | 600 |
| Shadow-casting lights | 3 a room, 4 in a boss arena |
| Particles alive | 6,000, and each effect has a cut-off |
| Broken pieces | 200, gone after 6 s |
| Combat rules a tick | 0.3 ms with 13 fighters |
| GPU split | world 5.5, fighters 2.5, shadows 2.0, light 2.0, effects 1.0, screen 0.5 = 13.5 ms |
| Video memory for one floor | 3.5 GB; next floor loads behind the landing |

Lower setting: no Lumen, half the particles, 6 monsters visible with no change to the number that attack.

### 8.4 Work orders

One order at a time, on its own branch. Hours are agent hours **[E]**.

| Order | Content | Done when | Hours |
|---|---|---|---:|
| **ET-0** | Finish the existing combat rules from the snapshots, as the combat plan already orders | Its own test list in section 4.2 of that plan passes in a fresh build | 8-12 |
| **ET-1** | **One playable floor: The Brickfield.** Cinderling, Kilnback, Shardfan, Firemouth, three rooms and the arena. Combat rules for one climber, five monsters attacking two at a time, and a boss with three phases. Boxes and simple shapes are allowed, sound is not optional. Opened by a test command. The school hall's first floor can then be built on the same code | **Core:** a careful bot clears it in 200 of 200 seeds; an idle one never; an unhurt clear is possible; no tell under 24 ticks; never more than two attackers; same input, same digest; old encounters keep their digests. **Game:** a scripted run walks in, falls once at the boss, lands in a plain net hall that shows what the fall would cost, goes in again by command and wins. Nothing is saved yet. The owner plays it in under 15 minutes and says whether he wants floor 2 | 26-36 |
| **ET-2** | The Kilnwork kit and Firemouth in Blender, light, dust, embers, sound | Each piece passes the two-metre photo test; tells are readable with sound off, and with colour off; 95% of frames inside 14 ms on the RTX 5060 | 18-26 |
| **ET-3** | `ClimbState`, plumb, ropes, **bans, lost levels, dropped gear, winning back, the four brakes, fight journal and fall book**, level table, the gift table of 3.6, prices and materials, saves | Commands cover every way to leave; each way saves and loads to the same hash; **the loss table equals 2.4 and the class script for floors 1 to 1,000; the cord in a fight is a defeat; a killed process resumes the fight within one second; an earlier point of the life shows the fall as paid; the plumb, first tool and personal things never drop in 100,000 falls; nobody sinks below the ground; four work blocks or one floor give a level back, never above the highest; old saves have no ban**; a week of easy floors earns less than the lowest job; old saves load; the fourth repeat of a floor adds nothing; the table equals 3.5 | 20-28 |
| **ET-4** | The door and the Landing hall with net hall, gear counter and one Echo Room; opening day after the examination | A character of 17 and one before the examination are refused politely; one on the morning after goes in; one who never goes in finishes a scripted month normally; the Echo Room gives nothing and costs nothing; a ban of ten days can be lived and can be skipped, with the same result | 14-20 |
| **ET-5** | Companions, and the classes that exist by then on floor 1. The skills themselves are SP-6 in the joint order, not here | Every class that exists clears it with bots, alone and in a team, in 150 to 300 seconds for the boss; the slowest needs at most 1.6 times the time of the quickest; four control climbers hold the boss still under 20%; down, raised and dropped work for the player and for each companion; a companion pays by their own level | 16-22 |
| **ET-6** | Floors 2 to 5 | As ET-1 for each floor; median first clear under 15 minutes in five played runs | 45-65 |
| **ET-7** | Floors 6 to 10 | As ET-6; Span holds the frame budget | 55-80 |
| **ET-8** | `ClimbGenerator`. The 30 rooms and 10 arenas of floors 1 to 10 are its first 40 shells | 10,000 floors: all valid, all connected, no early repeats, same on two compilers; bots clear 100 drawn floors between 11 and 100 at an even level; **a printed count of how often one climber meets the same boss, room and law in floors 11 to 100** | 14-20 |
| **ET-9** | Open Floor, Season Stair, Archive, boards | A simulated year publishes on the right days; equal power is proved by tests with class levels 1 and 200 | 10-14 |
| **ET-10a** | A plain far model of the Tower on the skyline, early, so the goal is seen in the first minute of the game | Seen over the roofs from the lane in the recorded walk; no measurable frame cost | 3-5 |
| **ET-10b** | Final model, site and amber band | Site passes the importer's distance test; city frame budget unchanged | 5-7 |
| **ET-11** | Tiers 2 to 4: Brinewheel, Tensioner, The Annealer, the Glasswork family, their new rules | As ET-6 for each boss floor; a tester names what was new in each tier | 45-60 |
| **ET-12** | Tiers 5 to 10: six tier bosses, the Stormwork family, their new rules | Floors 71 to 80 played as a block by three people; each can say what was new | 80-110 |
| **ET-13** | Trial bosses of floors 120, 160 and 190 | Designed in full first, then as ET-12 | 30-42 |

**Total about 389 to 547 agent hours [E].** ET-0 to ET-10 are 234 to 335 of these; the first draft had promised the later tiers without an order for them. Players have something to enjoy after ET-1 and something beautiful after ET-2. Everything later may stop at any order and still leave a working game. **Only ET-0, ET-1 and ET-10a belong to the first slice**, with ET-3 and ET-4 in the second (`STORY_POWERS_ORDERS.md`).

---

## 9. Proposed change to the city's Gate dungeons

`GATE_DUNGEONS.md` (branch `docs/gate-dungeons`, not in this one yet) was written before the owner's decision of 29 December. It has one optional fight in fourteen sites and a list of ideas that lean on puzzles. I propose that its author changes it as follows. **I have not edited it.**

### 9.1 The new shape

> **A Gate at rank F is a strange job with danger in it. From rank E upward it is a fight to protect people, and the strange rule makes the fight better.**

1. **Two kinds of thing live in a pocket.** *Minders* stay: equipment that keeps a job going. **The Risen** are new: the rift's strain, pulled together out of rubble, iron and rain, and it wants out into the street. Minders may be passed. The Risen come for you.
2. **This settles that document's decision 4 with "both".** The five debris creatures of `Realism/art_inventory.md` 5.2 come into use, with two additions for rank E.
3. **Share of time spent fighting [E]:** F 10 to 25%, E about half, D 60%.
4. **The fault stays,** one for each site, and becomes a weapon instead of a lock. At the Foundry, heat goes to whatever was struck last: strike the wall, and the monster chasing you freezes.
5. **Every E and D site ends in a boss.**
6. **Other lives stay complete [O].** Nobody is ever sent into a Gate. On a crew, an engineer, medic or coordinator has a full task while the others fight, and the best result can still be reached by a player who strikes no blow, because the crew does.

### 9.2 Why a Gate never feels like the Tower

| | Tower | Gate |
|---|---|---|
| Reason | To grow | To protect named people and a real street |
| Beaten | The plumb pulls you out unhurt. Days shut out, levels and gear lost, all of it to be won back | The crew carries you out. One attempt. A real injury with a healing date, and the neighbourhood pays too. No levels, no gear |
| Tells | Fair and steady | Still 24 ticks or more, but no floor law, no marks, no score |
| Being stronger | Up to eight times | Held to three times, so a Gate is never a stroll (section 3.5) |
| Growth | Massive | Small. Pay, standing, licensed materials, a safer lane |
| End | A trophy | The neighbourhood changes |

### 9.3 The Risen

| Name | Rank | Shape | Fights by | Tell, ticks | Weakness |
|---|---|---|---|---|---|
| **Silt-walker** | F, packs at E | Wet silt and tile on five uneven legs, 0.8 m | Rushing low, re-forming once | Goes glassy: 32 | Any heavy hit when still |
| **Shunt** (new) | E | Wagon buffers and couplings, 2.4 m long | Straight ramming, couples to a second one | Buffers draw in: 40 | The coupling between two |
| **Polewalker** (new) | E | Scaffold poles and torn net, 3 m | Climbs walls, drops its net, spears down | Net opens: 34 | Its lashings; cut two and it falls in |
| **Stack** | E to D | Leaning brick courses, 2.2 m | Slams, throws a course of bricks | Courses line up: 44 | The one course out of line |
| **Lintel** | D | **Two crossed doorways on four posts, 3.2 m** (changed, so that it no longer resembles the sluice minder) | Pulls you through itself to somewhere worse | The view inside brightens: 48 | One post |
| **Draught** | D | Dust, leaves and paper in a turning outline, 1.8 m, wide reach | Fast cuts, lifts people | Litter circles inward: 30 | Closed rooms |
| **Kiln-heart** | C, one at D as a boss | Cracked clay round a heat source, 2.5 m | Heats the whole room, then vents | Cracks brighten from below: 60 | The vent after an attack |

They fall apart into ordinary rubble, which someone then has to sweep up.

### 9.4 Site by site

| Site | Rank | Now | Proposed |
|---|---|---|---|
| Canal Works | F | One optional minder | **As it is for a visit at 16 or 17, with no fight for the student.** From 18, the sluice minder fight is on, and two packs of three Silt-walkers come out of the culvert |
| Old Tram Yard | F | None | Three Silt-walkers and a runaway points lever |
| Cold Store | F | None | Two frost-stiff Silt-walker packs: slow, hard, brittle |
| Wetland Edge, Pond Para | F | None | **No change.** Two quiet places are worth keeping |
| Goods Shed | E | A pair, may be passed | Shunts along the platform. Boss: a coupled train of five Shunts |
| Bypass Edge | E | One | Polewalkers on bending ramps, in wind. Boss: a small Draught over the fields |
| Unfinished Block | E | One | Polewalkers climb while floors drift. Boss: a Stack four storeys tall |
| Foundry | E | Two | Three waves and a small Kiln-heart that takes heat from struck things |
| Howrah Yard | E | One, avoidable | Shunts arrive on the times shown on wrong clocks. Boss: two Stacks on two tracks |
| Newtown Junction | D | Two groups | Lintels in the plaza swap the two teams. Boss: a Draught as wide as the square |
| River Warehouse | D | One at the door | Everything above in waves, then a Lintel that **is** the realm door |
| Maidan | C | None, ever | **No change.** The owner's rule stands |
| Dockyard | B, sealed | None | No change |

### 9.5 Age, and what this needs

- Awakening is now at 18 [O], so **nobody under 18 fights in a real Gate.** This removes the hard question in that document's decision 3. A 16 or 17 year old may still make the supervised rank F visit, as observer and helper.
- E and D need: 18, a licence, a crew, the injury system, and the wider combat rules of ET-1.
- Work order D5 there becomes "minder and Silt-walkers". The order to build would be Canal Works, then **Foundry** second instead of Old Tram Yard, because it is the best fight.

### 9.6 Who may go in

Grade letters can be earned by work or by climbing, so a letter alone does not say how strong somebody is.

| Role in the crew | Needs |
|---|---|
| **Fighting or leading** | A **field** licence for the rank, and a level no more than five below the Gate's level (E 12, D 32, C 47, B 62) |
| **Engineer, medic, coordinator, scout** | A licence in their own field for the rank. No level. The crew must include enough field licences to protect them |
| **Under 18** | Rank F only, invited, as observer and helper |

---

## 10. How this fits the other documents

All earlier conflicts are settled. The table says where each shared rule is written, so that nobody writes it twice.

| Topic | Settled as | Written in |
|---|---|---|
| Is the body inside? | Yes. **[SECRET DECLINED]** The state may claim for years that it built the Tower | here, 2.1 |
| When does the door open? | Tuesday 21 June 2044, the morning after the examination. Shut for a deferred candidate until their sitting is over | here, 2.3 |
| Growth in the ten days | None, for anybody | `CLASSES_AND_STATUS` 4.2 |
| Experience, levels, mastery, grades | The curve now runs ahead of the Tower; the old warning about level 50 is out of date | `CLASSES_AND_STATUS` 3.5 and 4 |
| Strength, limits for each place, where gear counts | One table | here, 3.5 |
| **What a defeat costs, winning back, what never drops** | One set of rules | here, 2.4 |
| **Classes in the examination** | Full powers, level 1, limit of 1.5% between classes | `STORY_AND_AWAKENING` 2.6a |
| What a floor gives | One table | here, 3.6 |
| Practice floors, mock-ups, Borrowed Hour | Separate from the Tower's monsters | `STORY_AND_AWAKENING` 3 |
| **[SECRET DECLINED]** "One floor for each awakened person" and the green door. Free of it: a boss in the rail yard in 2048 | A floor can carry a story mark. Span suits the rail yard best | `STORY_AND_AWAKENING` 5 |
| Way to the Landing | Tower Bus and its stop, order ST-13 | `SCHOOL_AND_TRANSPORT_3D` |
| `GATE_DUNGEONS` | Its Canal Works rooms, crew and water rule stay. Section 9 here is a proposal to its author | - |

---

## 11. Questions for the owner

The ones that block work are in `STORY_POWERS_ORDERS.md`: **the body inside the Tower, the door after the examination, more fighting in Gates, the age rating.** The rest go ahead as recommended unless the owner says otherwise:

| # | Question | Recommendation |
|---:|---|---|
| 1 | **How fast is massive?** With the price of defeat, an average all-in climber reaches grade S after about 32 months of game time and 53 real hours | Accept, then judge by playing |
| 2 | **Does anybody ever die in the Tower?** | No. Deaths belong to real Gates, and never the player |
| 3 | **May the Tower stand visibly over Kolkata,** 600 m of it, on the eastern edge? | Yes. It is the picture people will remember |
| 4 | **Answered:** every defeat pulls you out, with a ban, lost levels and dropped gear. **Still open:** on floors 1 to 5 only the unfinished level is lost, not a whole one. Should a whole level go there too? | Keep the first five floors as they are |
| 5 | **The sentence "Not a power fantasy" in `GAME_PLAN.md`** | Reword it: "a full power fantasy for those who climb, and a full life for those who do not" |

---

## 12. Limits of this document

- Nothing was built, run in the game or drawn. Fight lengths, floor times, hours, triangle counts and frame costs are estimates or sums based on estimates.
- The site of the Tower has not been tested against map data.
- Names of monsters, bosses and laws were checked against existing games and stories **from memory only**. They need a proper search before anything is announced, and the craft and culture references need a reader from Kolkata.
- Tiers 2 to 10, the two later families and the gift table were added in the last revision and nobody has reviewed them.
- The loss table, the four brakes, the fight journal and the Echo Room are new on 30 December and nobody has reviewed them. Whether a fight can be carried over a crash exactly depends on the combat rules staying free of hidden state; ET-3 has to prove it.
- The class script's growth, defeat and boss times are paper models. Its shares were chosen so that the limits hold.
- Balance between class families cannot be judged before ET-5 has been played.
