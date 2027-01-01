# The endless Tower

**Design, 2026-12-29. Nothing here is built.** It answers the owner's words of that day: "towwwer is the way for massive gain ---infinite tier each floors having monster and bossess".

**Revised 2026-12-30** after the owner's answers (`GAME_PLAN.md` section 10): defeat now costs a ban, levels and gear (2.4), and class powers count in the entrance examination (7). **Revised again the same day** for the owner's central idea: humanity's record is floor 21 when the player begins, and above floor 100 humanity competes with the peoples of thirteen other realms. So floors are now far harder and far larger, and growth for each floor is far greater (3.1, 3.5 to 3.8). The realms themselves are in [FOURTEEN_REALMS.md](FOURTEEN_REALMS.md). **Third revision, same day, after two checks:** the climb above the Wall is about twice as quick, above floor 100 every visit is an expedition, reckless falls teach less, work no longer climbs for you, and all tables were computed again.

How to read the marks. **[O]** the owner decided it. **[C]** computed, and the sum can be repeated from the formula beside it. **[E]** an estimate nobody has measured. **Everything without a mark is my proposal.** Open questions are in section 11. **The order of building and all owner decisions are in [STORY_POWERS_ORDERS.md](STORY_POWERS_ORDERS.md).**

Order of authority: owner decisions in [GAME_PLAN.md](GAME_PLAN.md) section 10, then the other documents, then this one. One rule tick is 20 ms, so 24 ticks are 0.48 s and 50 ticks are one second.

---

## 1. The answer in one page

> **There is one Tower and it has no top. School and the examination use safe imitations. From the day you awaken, at 18, you may go through the real door and climb.**

> **The best climbers on Earth reached floor 21 in nine years, and stood before it for three more. Below floor 100 the stair is ours. At floor 100 fourteen stairs meet, and thirteen other peoples are already there.**

And for the city's fourteen Gates:

> **A Gate is a wound in the city that you go in to close. The Tower is a climb you go in to grow.**

- Every floor has monsters and a boss **[O]**. Ten floors make a **tier**. The tenth boss is the tier boss.
- **The Tower joins fourteen realms, and above floor 100 humanity competes with the thirteen others [O].** They have names, faces and reasons (`FOURTEEN_REALMS.md`). Their signs begin on the first evening, with a lamp in the hundredth window (2.2).
- **Humanity's record is floor 21, by the USA; India, China, France and Russia stand at 20 [O].** Floor 21 is **the Wall**: five times as hard as floor 20 **[C]**. *To beat the Wall* always means floor 21. *The first new record* always means floor 22 (3.8).
- **Growth is massive.** Five class levels make you hit twice as hard and shrug off twice as much. The first tier makes you about three and a half times as strong, and from floor 21 on **every tier makes you sixteen times as strong [C]** (3.5).
- **A floor is a place, not a corridor.** It has one straight way to the boss and two to six **side ways**. Each way and each boss gives growth once, for ever. (Its seam of energy stones fills again in 28 days, with a third of what it held: 3.6.) Growth comes from what is new, never from repeating. There is no kill experience and nothing to farm.
- You are really inside. When you are beaten, a brass weight drops and pulls you out alive. **Every defeat costs [O]:** the Tower shuts to you for days, you lose levels, and part of your gear stays behind. The higher you fall, the more it costs. All of it can be won back, except the time (section 2.4).
- One visit, a side way or a boss, takes 10 to 18 real minutes **[E]**. You can stop after any of them and start again there.
- **How long it is [C from guessed visit times]:** an average climber with a job or studies beside the Tower clears floor 10 after 12 weeks of game time, beats the Wall after a year and a half, reaches floor 50 after not quite three years and **floor 100 after five, three years before the night of the Tying.** In real time that is about 32, 59, 86 and 126 hours from New Game (3.7).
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
| **Pocket behind a Gate** | Real | Yes | Awakened adults in a booked crew | Protecting the city | Injury. There is no weight to pull you out |
| **Deep Realm** | Real | Yes | Expeditions through an anchor Gate | Land, travel, settling, discovery | As a pocket |

**Tower up, Deep Realm out.** The Realm is a wide world that is crossed. The Tower is a tall one that is climbed. The two do not join by any stair or door. The Deep Realm is the shallows between the worlds, where the edges of all fourteen wash together; the Tower is the post they are tied to. The Realm's generated landmark kind `RealmFeatureKind::Tower` is called a "spire" in the game, so that there is only one Tower.

**Why the imitations give no power.** An imitation has no weight. Muscles grow under load and so do awakened people, and only the real Tower puts load on them. It is also a pillar of the story: what you carry is your own world (`FOURTEEN_REALMS.md` 2). This one line of fiction makes the practice dungeon useful, keeps the examination fair, and makes the real door worth waiting for.

### 2.2 Where it stands

- **Every one of the fifty nations has one door, and all doors lead to the same Tower.** People in Kolkata, Seoul and Lagos see the same shaft on their own skyline and climb the same named floors. **It is humanity's stair.** Each of the other thirteen realms has a stair of its own beside ours, with its own floors below 100. That is why records can be compared across the world.
- **Its look:** a ten-sided shaft of dark basalt and red laterite. Each tier is a storey band, turned a little against the one below. The windows are bone-white. It rises into haze, and nobody has photographed the top. It is not a castle, a temple or a spire of glass.
- **An amber band of light burns at the highest floor the nation has reached:** the twentieth, when the game begins, very low on so tall a shaft. When somebody from India breaks the record, the band over Kolkata moves up that night.
- **The lamp.** From Friday 10 June 2044, 18:00, one small steady white-gold light stands in the window of floor 100, about 480 m up (a floor is about 4.8 m of the outside, whatever its size within). No human has been there. It is neither the amber of the band nor a Gate colour. It goes out on 22 September 2046, when the one who lit it falls into our world, and is lit again when a human crew first beats floor 100, on 10 August 2047 at the latest. (Should somebody be there even before September 2046, `FOURTEEN_REALMS.md` 4.5 says what changes.) Two years earlier, on 13 June 2042 at 10:00, the same window is lit for one minute.
- **Colour rule, about light and not paint.** Teal and violet **light** belongs to Gates. A band of amber **light** on the skyline, and the one small lamp, belong to the Tower. Ordinary painted things may be teal, as the finished tram and ferry are, and ordinary lamps may be warm. A player can tell Gate and Tower apart from a bus window.
- **Size in the city:** base about 90 m across. The model is 600 m tall, and fades out above that. From 10 km away, 600 m covers about 58 picture lines at 1080p with a 90 degree view **[C: 960 x 600 / 10,000]**. The tallest Gate tower is 179 m.
- **Site, provisional:** open construction land on the eastern edge, beyond New Town. It needs its own plot, not one of the fourteen Gate sites. It must pass the same distance test from hospitals, schools, places of worship and graves as a rank B Gate (222 m or more). **I have not run that test or picked coordinates.**
- **The Landing** is the public hall at its foot: ticket counter, plumb room, clinic, workshops, tea stalls, record wall, a metro or bus stop. Most people who work there never climb.

### 2.3 Who may climb

| Rule | Detail |
|---|---|
| **Licence** | **[O, 2027-01-01] Everybody has it from the awakening on**, Friday 10 June 2044 at 10:00 for the player's year. Before it nobody, without exception. No fee, no test, no question about school or the examination. All cases are in `MONEY_AND_ESSENCE.md` section 4. School practice is open earlier, because it is an imitation |
| **The first ten days** | The door is open to the new year from the first evening, so climbing and the ten days before the examination overlap. **It earns no marks:** in the examination everything the Tower gives sleeps (section 7). That protects the owner's "everyone fair chance" without shutting anybody out *(head's reading)* |
| **Same start** | Floor 1 is made for class level 1, and everybody awakens at level 1. A modest awakening never locks a door |
| **Sat, declined, missed** | No difference |
| **Put off for a year** | May climb all year. Their one sitting follows the same rule as everybody's: level 1, lent tool, nothing from the Tower. They are told this when they choose |
| **Solo** | Always allowed |
| **Crew of four** | The normal way to climb. Companions are named people from the player's life, played by the game: classmates, family of age, colleagues |
| **Larger crews** | The Tower lets in up to twelve. A floor pays four people in full. **Five or more share what four would get,** so twelve people get a third each. The old national crews climbed like that (3.8). The player never has to, and it is not a mode of play |
| **Alone or together** | Enemy numbers at 60% alone, 75% for two, 90% for three, 100% for four. **Pay is identical for one to four, so nobody is pushed either way.** Together is safer: friends draw blows away and can raise you. Alone is slower: in the model about a quarter longer to the Wall and to floor 100 **[C]**. It has its own record board, and nothing else. No floor needs a team |
| **Never a requirement** | No job outside the Tower asks for a floor number, except climbing work itself |

### 2.4 The plumb, and what a defeat costs

**[O]** The owner's words: *"pulled out and entry bans deepending on floors higher floor entry bans time increase level drops as well and equipment also drops"*. The numbers below are my proposal to carry that out.

On the first day every climber is cast a **plumb**: a small brass builder's weight on a cord. It hangs true while its owner stands. When a climber's Resolve reaches zero, the plumb drops through the floor as if the floor were not there, and its owner goes with it, and lands in the net hall. Climbers say "I dropped". They do not say "I died".

**Every defeat counts, and one is enough.** There is no second try in the same visit. You are pulled out, the visit is over, and the price of that floor is due at once:

| Floor you fell on | Tower shut to you, game days | Whole levels lost | Pieces of gear that drop |
|---|---:|---:|---:|
| **1 to 5** | 1 | none, but all progress towards the next level | 1 |
| 6 to 10 | 3 | 1 | 1 |
| 11 to 20 | 7 | 2 | 1 |
| **21 to 30** | 10 | 3 | 2 |
| 31 to 40 | 12 | 3 | 2 |
| 41 to 50 | 14 | 4 | 2 |
| 51 to 60 | 17 | 4 | 2 |
| 61 to 70 | 20 | 4 | 3 |
| 71 to 80 | 23 | 5 | 3 |
| 81 to 90 | 26 | 5 | 3 |
| 91 to 100 | 30 | 6 | 3 |
| 101 to 150 | 35 | 7 | 4 |
| above 150 | 42 | 8 | 4 |

- **Days** end at 06:00. A fall on Monday on floor 15 opens the door again on the next Monday at 06:00. The ban holds at all fifty doors. **Side ways and bosses of a floor cost the same.**
- **Levels.** You also lose the progress inside your present level. A lost level takes its dimension points and skill points with it: they sleep, in the order you placed them, and wake when the level returns. Skills, techniques, roads, great steps, cleared floors, mastery and your certified grade stay.
- **Gear.** The pieces are drawn from what you wear: main tool, second tool, coat, boots, two fittings. Each has the same chance, so one piece in three is the main tool or the coat, the two that hurt most. **What counts is what you wore when the fight began,** and nothing can be changed during a fight, so good gear cannot be slipped off at the last moment. The draw is fixed by the life's seed, so loading again gives the same pieces. If you wear nothing that can drop, half of your field kit goes. All energy stones and materials found on this visit are gone too. Stones already at the scales or in the locker are safe.
- **A defeat by a rival crew above floor 100 costs exactly this table,** as a defeat by a monster does. The one exception is a duel on the white circle: there only the stake agreed beforehand is lost. Rivals pay by the same table, and nobody dies on either side.
- **Why it is so, in the story:** you are tied to your world, and when you fall, everybody at home is on the other end. The jerk takes your newest levels, tears off what carries load, and the strand has to rest. That is the ban. The rules need no reason; the player is told it at floor 100.
- **The table stops growing above floor 150.** The Tower does not end, but a ban longer than six weeks would only empty a life.
- **It is game time, never real time.** Nobody waits before a real clock. A ban can be lived, or skipped in seconds like any other days. **Nothing about it can be shortened with real money, or with game money.**

**A beginner on floors 1 to 5** loses the rest of the day, the unfinished part of a level, and one piece of plain starting gear. No whole level goes, because at level 1 to 5 one level is a great part of what a new climber owns, and these five floors are where the rules are learnt. From floor 6 the full price is due. In real time a beginner's fall costs about one visit, 10 to 13 minutes **[E]**.

**One fall, worked out.** A climber of level 52 falls to the boss of floor 26, which is made for level 52. Shut out for ten days. Now level 49, so the floor is hard instead of even. The coat and one fitting hang in the boss's hall; without a good coat they fight about one level weaker. Winning the three levels back takes three easy visits or twelve work blocks. In all, about three weeks of a busy life.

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

- **Each floor or side way you clear gives back one whole lost level,** if it was made for a level no more than ten below you now. Old floors count, as often as you like, and take half their usual game time, rounded up to whole two-hour blocks, because you know the way. A way or floor that is new to you also pays its experience.
- **Four blocks of assessed work** (two hours each) give back one level as well. So a ban spent at work is already a repair.
- Experience from ordinary work counts again when your highest level is reached. The bonus for climbing above yourself is reckoned from that highest level, so nobody gains by falling.

**Five brakes against a hopeless spiral:**

1. **The ground holds.** A tier boss you have beaten holds you five levels below its floor: after floor 20 you never fall below level 25, after floor 50 never below 95. It never lifts anybody up, and it never shortens the ban or saves the gear or the unfinished level. It softens little: careful and average climbers still lose practically every level the table asks, reckless ones about 93 of 100 **[C]**.
2. **You know this floor now.** Each defeat on a floor counts as one level more for you there, at most five, until you clear it. **If you were more than eight levels too weak, it takes two defeats to learn one level:** you fell before you saw anything. It is written on the door: *"You have been here three times."*
3. **The way back is short:** a lost level costs one easy floor, not two hard ones.
4. **A ban comes between two falls.** Nobody can lose ten levels in one bad evening.
5. **The third fall in a row takes no level.** Days and gear, yes. Levels are lost again as soon as anything at all has been won. **Only falls that took a level by the table are counted,** so two cheap falls on floor 3 do not protect anybody on floor 60. This is the one exception to the owner's rule that every defeat costs levels, and he is asked about it (D4b). Without this rule a reckless climber of the model sank to level 6 and stayed there for life.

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

- In a team, a climber at zero Resolve is **down, not out,** for 15 seconds. The plumb hums. An ally can put both hands on them for five seconds and bring them back, once a floor for each person. Healers do it faster, from farther away or more often, by their own skills. In a crew that joins somebody who awakened before 2043 and somebody of 2044 or later (the year 2043 counts as either), the older one can do it at once, one time a floor: a **splice** (`FOURTEEN_REALMS.md` 2.2). The model does not count it. If nobody comes, the plumb drops them. Alone there are no 15 seconds.
- **Everybody pays only for their own fall,** by the same table, reckoned from their own level. Companions too: they lose days, levels and gear like the player, and need time to come back.
- The others may go on, walk out at the next rope, or stay to win. Enemy numbers are set again for the smaller team in the next room. If the team clears the floor, they carry down what the fallen friend dropped, unscratched. The clear itself counts only for those still standing.
- If all are down, all drop.
- A companion decides for themselves. They refuse a floor called *brutal*, and they remember who led them into one. Nobody can be left behind as bait, and nobody's gear can be kept by another.

**Who climbs how, over 200 paper lives each [C],** `Tools/Classes/class_growth_check.py`. *Careful* wants to be one level ahead, two for a tier boss, and walks out in time in three of five bad visits. *Average* goes when even, one ahead for a tier boss, and walks out in two of five. *Reckless* goes for bosses even five levels too low, never walks out, wins lost levels back only when nothing else is left, and wears what is left.

| Life | Floors for each defeat | Weeks to beat the Wall, floor 21: 10% / **50%** / 90% | Median level and floor after 1 year | after 5 years | after 14 years | Time shut out |
|---|---:|---|---|---|---|---:|
| All in, careful | 7.0 | 37 / **47** / 59 | 46, floor 22 | 230, floor 114 | 362, floor 180 | 11% |
| **All in, average** | 3.5 | 39 / **51** / 73 | 38, floor 21 | 225, floor 112 | 346, floor 173 | 21% |
| All in, reckless | 0.5 | 79 / **124** / 170 | 30, floor 20 | 83, floor 45 | 187, floor 98 | 63% |
| Mixed, careful | 7.1 | 58 / **74** / 93 | 34, floor 20 | 209, floor 103 | 296, floor 146 | 8% |
| **Mixed, average** | 3.8 | 62 / **75** / 100 | 33, floor 20 | 203, floor 101 | 286, floor 142 | 14% |
| Mixed, reckless | 1.0 | 70 / **104** / 131 | 31, floor 20 | 116, floor 59 | 234, floor 119 | 43% |

- **These are lives in a crew of four that nobody has ever led.** Real times to floors 5, 10, 21, 50 and 100 are in 3.7.
- **Reckless play hurts:** 1.4 times as long to the Wall with a job, 2.4 times all in. It is quick at first, five floors in one or two weeks, and then it stops. After five years an all-in reckless climber stands at floor 45 where an average one stands at 112, has fallen two and a half times as often, and has spent more than half of that time shut out.
- **An average climber still grows strongly:** level 33 to 38 after one year, 84 to 169 times as strong as on the first day by the rule of 3.5 **[C]**. And falling is normal: about one defeat for every floor or two up to the Wall, four or five at the Wall itself, fewer later.
- **Nobody stays stuck for life.** The longest time without a new floor was 85 weeks for average and careful climbers, 264 for a reckless one. Nine of ten average climbers are past the Wall within one and a half (all in) or two years (mixed).
- **An error found and mended.** The model of the morning let somebody who was too weak at the Wall wait there for ever and never try. That one line, and no rule of the game, produced "one in ten needs three years" and "reckless takes four times as long". Both sentences are gone, and brake 2 was sharpened so that recklessness still costs what the owner wants it to cost.
- **Weak hands,** who win only 45 of 100 even fights, reach floor 14 in a year, beat the Wall after about two years and eight months, see floor 100 after not quite ten years and stand at 118 after fourteen.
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
| **Straight way** | 3 rooms, then the boss room. One family leads and one supports. One **floor law**. One visit | Floors 1 to 10 by hand; later ones from the seed |
| **Side way** | 2 or 3 rooms off the same floor, with other groups and one odd thing: a strong lone monster, a crowd, a rescue, a closed workshop. No boss. One visit, paid once. **3 on floors 1 to 10, 5 on 11 to 20, 6 on floor 21, 2 on every floor above.** Above the Wall one way and the boss are enough for the next floor; the second is a choice | From the seed, out of the floor's own rooms and families |
| **Floor** | The straight way and its side ways. **The boss door is open from the start:** nobody has to walk a side way first. They are how a climber grows ready | - |
| **Tier** | 10 floors under one theme. Tier boss on the tenth | Themes, bosses and order of tiers 1 to 10 authored (table below); later tiers drawn |
| **Tower** | No last tier | - |

**Seed.** A floor is a pure function: `hash(climb seed, generator version, floor number)`. It works like `RealmGenerator`, uses integers only and has no hidden state. The climb seed comes from the life's seed, so two lives meet different floors above floor 10, and one life always meets the same floor 37. Weekly and seasonal floors use a seed from the date.

**Why floors became larger.** The owner's record says that the best of humanity needed years for 21 floors. A floor of twelve minutes cannot explain that; a floor with many ways can. It also gives the player something new on nearly every visit instead of the same boss again.

**Every tier brings a new place, a new tier boss and one new rule, from tier 2 on.** Difficulty grows by new ideas and mixtures, not only by numbers.

| Tier | Floors | Theme | Tier boss | New rule from here on |
|---:|---|---|---|---|
| 1 | 1 to 10 | Ten places, ten lessons (section 6) | **Span**, 14 m bridge | - |
| 2 | 11 to 20 | **The Salt Stair.** White terraces, brine pools, blinding noon | **Brinewheel**, 8 m. A water-lifting wheel that circles the arena and floods whatever sector it leaves. Trial boss for D. The highest boss that India, China, France and Russia have beaten | A second group may come in behind you |
| 3 | 21 to 30 | **Cable Hall.** Winches, hanging floors, long drops | **Floor 21, the Wall: Deadweight**, 8 m. A block hung from every cable in the hall. Each cable you cut brings it lower and makes it faster. **Tier boss: Tensioner**, 7 m. Hauls the arena in, metre by metre, until its cables are cut. Trial boss for B | Three attack at once. Two floor laws on every third floor |
| 4 | 31 to 40 | **The Glasshouses.** Hot light, wet leaves, glass that sings. **New family: Glasswork** | **The Annealer**, 6 m. Soft and slow when hot, hard and deadly when cold; the climber chooses which, by where it is lured. Trial boss for A | Bosses borrow one move from another family |
| 5 | 41 to 50 | **The Dry Docks.** Hulls as big as streets, propped on timber | **Keelwalker**, 20 m long. A ship's frame on legs; you fight under it, on it and inside it. Trial boss for S | The rooms move during the fight |
| 6 | 51 to 60 | **Paper City.** Folded streets that open as you walk | **The Folded Block**, 9 m. A whole street that stands up | Two half-size bosses together |
| 7 | 61 to 70 | **The Weather Decks.** Masts, charged wire, black cloud. **New family: Stormwork** | **The Long Mast**, 16 m. Falls like a felled tree, again and again, and the lightning follows it | Four attack at once |
| 8 | 71 to 80 | **The Undercity.** Kolkata upside down, hanging from a roof of stone | **Counterweight**, 10 m. **It breaks in during the first room and hunts you through all three** before the last fight | The boss may arrive early |
| 9 | 81 to 90 | **The Regulator.** Pendulums the size of houses | **Halfbeat**, 12 m. Half the arena runs at double time, and it decides which half | The floor law changes in the middle of the floor |
| 10 | 91 to 100 | **The Breakwater.** One wall, one sea | **Breakwall**, 9 m high, 30 wide. It does not attack. It lets through wave after wave, forty monsters in all, and then it comes. **Behind it is the hall where the realms meet** (`FOURTEEN_REALMS.md`) | Great waves: up to 12 active, one following another |

- **Great bosses above 100,** outlines only: floor 120, two tier bosses that hate each other in one arena; floor 160, a smooth shell that answers with the climber's own four skills (the great form of the Answerer, 4.6); floor 190, a boss of five phases across a whole tier of rooms, never the same order twice.
- **Above floor 100 humanity competes with the other realms [O].** The fourteen stairs have met, and the last digit of a floor says what kind of day it will be: race, truce, market, siege, law of two worlds, white circle, tier boss (`FOURTEEN_REALMS.md` 4.6). Every floor keeps its side ways, its monsters and its boss **[O]**. **A visit is an expedition of about five days there, for every people** (3.7). The strength rule, the pay and the price of a defeat stay those of this document. First or last in a race, the first clear pays the same.
- **Signs of the others below 100,** at least one in each tier (`FOURTEEN_REALMS.md` 4.4): tier 1, footsteps overhead and a brass ring too big for our ropes; tier 2, knocking that answers; floor 22, a voice; floor 31, the slit and the spoon; tier 5, a bridge left standing by strangers; **floor 56, a page on the wall that changes the boss fight; floor 64, a race behind glass; floor 78, a crew on the other side of a hole while Counterweight hunts you both; floor 84, Corrin Vey's time in chalk;** floor 99, somebody counting down with you. They are never enemies there and never bar the way. And in the school hall, on the first morning, a knock behind the record board that answers.
- **Where the other realms stand:** the lowest at 118 when the game begins and 131 in 2052, most between 130 and 330, one woman at 402. The great bosses of floors 120, 160 and 190 therefore stand among them.
- **After tier 10** the generator draws theme, boss and rules from everything above, in pairs not met before. New authored families can be added in updates without moving old floors.
- **Endless is honest, not magic.** Floor 400 has no new monster. It has a mix that has not been met before.
- **Floors 71 to 80 are tested as a block** before anybody calls the climb endless: a tester who plays all ten must be able to say what was new in each.

**One side way in each tier is a victory run,** on the floor ending in 3. It is made for a level five lower, with twice the monsters in groups of up to 12. Crowds that were a fight some weeks ago fall in seconds. It pays as a normal side way of its floor. This is where a climber feels how strong they have become. (It was a whole floor before. As a side way it leaves no soft spot in the line of floors.)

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
- **Going back down is fun on purpose.** Eight floors below you, your hits count eight times. A boss that took four minutes falls in under half a minute. It gives materials and no growth. **After a fall, going back down is also the way to win levels back** (section 2.4), but only on floors made for at most ten levels below you.
- **A defeat on an old floor costs what that floor costs,** not what your highest floor would.

### 3.4 Weekly, seasonal, records

| Floor | How it works |
|---|---|
| **The Open Floor**, every week, Monday 06:00 to Sunday 22:00 | One floor from the date's seed, the same for the whole nation. **Power is set equal, so only play counts.** Three counted runs. Score from time, falls and marks. It is run in imitation halls at the Landing, so a fall costs points only and a ban does not close it |
| **The Season Stair**, 13 weeks, four a year | Ten floors with one weather: Heat, Monsoon, Clear Sky, Fog. Also imitation halls: no growth, no price. Results are published with the quarterly rankings |
| **The Archive** | Every past weekly and seasonal floor of this life stays open. Nothing is lost by living a busy month |

**The board of nations, when the player begins [O]:** USA floor 21; India, China, France and Russia floor 20. The other forty-five stand lower, most of them between 10 and 19; the middle nation is at about floor 14 **[C, section 3.8]**.

**The fourteen lines.** Under the nations the board has fourteen brass strips, one for each world. Ours is the lowest and shows its number, with a mark beside it that every child can draw. The other thirteen carry marks nobody can read, in the right order, and now and then one creeps upward. From the first human visit to floor 100 they show figures. The list is `FOURTEEN_REALMS.md` 3.2.

**The Hall Games.** From the eighth week after floor 100 is first beaten, 5 October 2047 at the latest, anybody of 18 may visit the Ring Hall on floor 100 by lift and race people of the other realms there at equal power, by the rules of the Open Floor: no growth, no price. Going one step higher needs floor 100 beaten.

**Boards:** highest floor (India, then world), Open Floor of the week, best team, solo, first to clear a floor. The other names are simulated climbers from the cohort system, and become lasting people when the player first hears of them (existing rule). Named classmates climb by their own calendars. A national first is announced on the phone, on the record wall and in the light of the amber band.

The boards are honest: this is an offline game and it says that the other climbers belong to its world.

### 3.5 Numbers that keep their meaning

**A floor is made for a class level.** The class document owns the climber's level and how it is earned; this document only says how strong a floor is. **This section is the only strength rule in the game. Other documents point here.** The same rule is `par` in `Tools/Classes/class_growth_check.py`.

| Floors | Made for level | In words | Strength over the whole tier [C] |
|---|---|---|---|
| **1 to 10** | the floor's number | One level a floor. Playable for anybody of 18 who can dodge | 3.5 times |
| **11 to 20** | twice the floor, less 10: 12 to 30 | Two levels a floor. The climb becomes work for years for most people | 16 times |
| **21, the Wall** | **42** | **Twelve levels above floor 20 in one step: more than five times as strong** | - |
| **22 and up** | twice the floor's number: 44, 46 ... 200 at floor 100 | Two levels a floor, each floor about a third harder than the last | 16 times |

**Five levels are a factor of two.** Let *g* be the climber's level minus the floor's level.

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
| **Gates, Deep Realm** | 3 times; damage taken never under a third | by rank: F 3, E 8, D 15, C 22, B 28 | yes, up to 2 levels, inside the same limit |
| **Open Floor, sport** | 1: everybody equal | - | no |
| **Examination** | 1: **full class powers [O], and everybody counts as level 1** (section 7) | - | no, the hall lends the plain first tool of your class |
| **Practice hall** | 1, also for lent power | - | no |

**Why the Gate levels came down.** They were set for a world in which a year of climbing gave level 45. Now the best crews on Earth stand at about level 32 **[C]**, and they are the people who hold rank B Gates today. So B is 28, and the lower ranks follow in even steps. The values are chosen, not computed. No rank A or S Gate exists in the city. Dimensions never multiply strength on top of this table. They shape *how* a class works: reach, rhythm, duration, number of targets.

### 3.6 Massive growth without a dull grind

| Source of class growth | Amount | Limit |
|---|---|---|
| **Boss of a floor,** first clear | Half of what lies between this floor and the next; two fifths from floor 21 | Once |
| **Side way,** first clear | A fifth, a sixth or a seventh of it (floors 1 to 10, 11 to 20, 21); **seven tenths from floor 22** | Once each |
| **A floor no human has beaten yet** | The first try costs one scouting visit without pay. It gives a page of the Route Book under your name | Once a floor |
| Tier boss, first clear | Two bosses | Once |
| **The Wall,** first clear | Three bosses | Once |
| Mastery mark | A tenth of the boss | Once a floor |
| Repeating a boss or a way | **Nothing.** The first draft paid a fifth, three times. That was farming with a limit | - |
| Any floor or way cleared while below your highest level | **One lost level back** (section 2.4) | Until the highest level is reached |
| Training, work, practice | Small and steady | The class document's, and a ceiling ten floors behind **the world's height** (3.8): level 30 when the player begins |
| Gear | Counts as up to 2 levels while worn (places: section 3.5) | Works fully only up to one tier above your best clear |

**The test this curve has to pass:** up to floor 20 a floor with all its side ways pays 1.1 to 1.35 times what the climber needs for the next one (two steps are steeper: from floor 10 to 11, and the Wall), and from floor 22 on the boss and **one** of the two ways pay 1.1 times **[C]**. So a careful climber stands level with each new boss, somebody who goes straight on has to come back for a way or fight uphill, and above the Wall there is always a way left to choose. There is always something unpaid left to do until the Wall, and the Wall is meant to be hard. The class script shows this for 200 paper lives of each kind, with bans, lost levels and dropped gear counted.

**A level is only half of growth.** What a player feels is new power. **This is the one table of what a floor gives; the class document points here.**

| First clear of | Gives |
|---|---|
| Every floor | Experience, materials, a keepsake |
| **1, 4, 7** | **A technique**, one of three |
| **10** | **First road** of the class: the first skill changes |
| Fifth floor of tiers 2 to 10 | **A technique**, one of three |
| **20** | **Fourth skill** (second road) |
| **21, the Wall** | **Great step:** one skill reaches a whole ring. And your name on the national wall |
| **30** | **Great form** of the third skill (third road) |
| **40** | **The road not taken:** the other fourth skill, too |
| **50** | Great step: breaks walls and pillars |
| **60** | The other great form |
| 70 | Great step: follows or lasts |
| 80 | Great step: shared with the whole team |
| 90 | Great step: changes the arena |
| **100** | Great step: stops a wave 9 m wide |
| **Every side way** | Materials and one small find: a fitting, a dye, a page of the Route Book in your own hand |
| Other floors | A fitting or a dye, one of three |

- So there is a real change to how you fight on floors 1, 4, 7 and 10, inside about the first eight to nine hours in the Tower **[C from guessed visit times]**, then every five to ten floors. Between them every visit brings something to wear, mix or try.
- **Two doors open a road, whichever comes first:** the boss of floor 10, 20, 30, 40 or 60, or **level 10, 30, 60, 80 or 120** reached in any way. A climber normally gets it from the boss. Somebody who grows by work gets it by level.
- A technique offer always shows three the class can use. The number that must be written is in the class document, section 4.6.
- **It is visible.** Better gear, light on the hands, and heads turning in the lane.

**Against the grind:** no kill rewards; no experience for repeating; a repeated floor or way pays a third of a first clear for each block, once in 28 days; no floor asks for a number of anything. **Easy floors are not a wage:** materials lose a tenth of their amount for each level the floor is below you, down to a tenth, and from five levels below you a block pays at most 150 rupees. The test: a week of old, easy floors must earn less than the same hours in the lowest-paid job of the game. The rupee figures are in `MONEY_AND_ESSENCE.md` 5.2: four fifths of a haul are energy stones, bought at the posted price.

**Grades.** The grade borders of `AwakenedProgression.cpp` fall next to these bosses. Beating that boss counts as the field part of the assessment.

| Grade | E | D | C | B | A | S |
|---|---:|---:|---:|---:|---:|---:|
| Rating needed (existing) | 150 | 300 | 450 | 600 | 750 | 900 |
| Reached at about floor [C, from rating = 51 + 9 x level] | 11 | 19 | 23 | 31 | 39 | 48 |
| Trial boss | 10 | 20 | 25 | 30 | 40 | 50 |

**So on the first day no human being has passed the trial for C or higher in the Tower.** The A and S people of the national crews hold their letters by the other route, years of assessed Gate service (`CLASSES_AND_STATUS.md` 4.4). A letter says how well somebody works. The floor says how strong they are.

The licence to enter comes with the awakening. **The letter on it** still comes from the National Gate Authority, with its withdrawal and rescue test, because leading others is about their safety. Above S the climb simply goes on.

### 3.7 Climbing against the rest of life

A visit has a **fixed price in game time**, shown before entry, whatever the player's real speed. Leaving before the boss room costs half. **The journey is not inside this price.** It is a normal ride, charged once for each visit, and shown together with the floor's price before leaving home.

| Visit: one boss or one side way | Game time |
|---|---|
| Floors 1 to 10 | 2 hours |
| Floors 11 to 100 | 6 hours, a full day out |
| **Above floor 100** | **An expedition: sixteen two-hour blocks, about five days with camps.** Two weeks of an all-in climber's Tower time, four of somebody with a job. In real minutes as long as any other visit |
| Any floor or way you have cleared before | half, rounded up |

[PATHS_AND_PROGRESSION.md](PATHS_AND_PROGRESSION.md) counts twelve useful two-hour blocks in a working week. **All of the following is [C, class script], 200 paper lives for each row, crew of four, every ban, lost level and dropped piece counted.**

**Median weeks of game time after the first visit, and median real hours.** *(Calculated for somebody who starts on 21 June 2044. Since 2027-01-01 the first visit can be up to eleven days earlier, in real time up to about four and a half hours; the table has not been run again.)* Real hours are given twice: inside the Tower / from New Game. They rest on guesses **[E]**: a side way 10 minutes, a boss 12 to 18, 22 hours before the door (normal road), and 14 real minutes for each other week of life in the first two years, 7 later.

| Life | Floor 5 | Floor 10 | **Floor 21** | Floor 50 | **Floor 100** |
|---|---|---|---|---|---|
| All in, careful | 6 w; 4 / 28 h | 11 w; 9 / 33 h | **47 w; 21 / 55 h** | 89 w; 39 / 82 h | **164 w; 71 / 124 h** |
| **All in, average** | 3 w; 3 / 26 h | 9 w; 9 / 33 h | **51 w; 23 / 56 h** | 98 w; 40 / 85 h | **185 w; 71 / 126 h** |
| All in, reckless | 1 w; 1 / 24 h | 3 w; 3 / 26 h | **124 w; 24 / 73 h** | 304 w; 58 / 128 h | 780 w; 119 / 244 h (154 of 200 lives) |
| Mixed, careful | 6 w; 4 / 27 h | 14 w; 8 / 34 h | **74 w; 20 / 59 h** | 137 w; 35 / 85 h | **233 w; 61 / 122 h** |
| **Mixed, average** | 4 w; 3 / 26 h | 12 w; 8 / 32 h | **75 w; 19 / 59 h** | 143 w; 35 / 86 h | **256 w; 61 / 126 h** |
| Mixed, reckless | 2 w; 1 / 24 h | 5 w; 3 / 26 h | **104 w; 17 / 63 h** | 218 w; 36 / 96 h | 489 w; 73 / 164 h |
| Gifted hands, mixed | 4 w; 3 / 25 h | 10 w; 6 / 31 h | **62 w; 17 / 54 h** | 119 w; 31 / 79 h | **215 w; 55 / 114 h** |
| Average, mixed, alone | 5 w; 3 / 27 h | 15 w; 9 / 34 h | **96 w; 22 / 66 h** | 174 w; 39 / 93 h | **313 w; 67 / 138 h** |

*All in* is eight two-hour blocks a week in the Tower, *mixed* four beside studies or a job. The first ten floors are quick on purpose. Then a day in the Tower is a whole day.

**How long a tier takes** an average mixed climber: tier 1 about 12 weeks, tier 2 about 34 weeks, the Wall about 29 weeks by itself, and from there 20 to 30 weeks a tier up to floor 100. Above it, about two years a tier.

**Level and floor of an average climber:**

| Life | 13 weeks | 26 weeks | 1 year | 2 years | 3 years | 5 years |
|---|---|---|---|---|---|---|
| All in | L15, floor 12 | L26, floor 18 | L38, floor 21 | L109, floor 54 | L171, floor 85 | L225, floor 112 |
| Mixed | L12, floor 10 | L21, floor 15 | L33, floor 20 | L65, floor 32 | L115, floor 56 | L203, floor 101 |

Grade S comes after about 98 weeks all in and 144 mixed. The numbers sit in three small tables and can be changed after people have played.

**Can somebody let the world climb for them,** by working for years first and starting late? No longer. Whoever works two years and then goes all in is at floor 100 after 238 weeks instead of 183, after five years of work 366 **[C, 100 lives]**. They save hours in the Tower and pay for them with years.

**What the other hours buy, so the choice is real:**

- A rested, fed climber starts with full stamina. A tired one does not. This is the existing `Condition` rule, nothing new.
- University, work and people have their own ladders that no floor replaces.
- Climbing pays in energy stones and materials, and **more than any other work** (owner, 2027-01-01): a good wage in the first year, several times a doctor's after the fifth, with gear, bans and lean months in between (`MONEY_AND_ESSENCE.md` 5.2). A job pays every month.
- Family and friends notice absence, by the existing obligation and relationship rules.
- **People who never climb touch the Tower too:** forge and loom workshops, net crew, medics, reporters, researchers, the tea stall by the door.

**No paid power [O].** Nothing that affects play can be bought with real money.

### 3.8 The record, the Wall, and how the player can pass it

**[O]** When the player begins, the highest human floor is 21, by the USA. India, China, France and Russia follow at 20. The rest of this section is my proposal to make that true in the rules. *Floor* here means a floor whose boss has been beaten.

**How the climb ended at floor 21.** National crews have climbed in earnest since January 2032. The USA beat floor 21 after nine years, in March 2041. When the game begins it is ten and a half years, when the player gets the licence twelve and a half. They were, and are, the best climbers on Earth. In a contest at equal power they would beat the player for years, and on the Open Floor they do. Four things held them, and none of them is a failing:

| What held them | The rule behind it |
|---|---|
| **They went first.** No map, no name for any monster, nobody to ask. Every floor was scouted for months before anybody touched its boss | In the model 14 to 36 weeks of survey for each floor, longer higher up. They were inventing how to scout. Today a scouting visit is a skill taught in school, and costs one visit (3.6) |
| **They went as twelve.** Nobody knew yet whether four could come home. So twelve people shared what a floor pays, and each got a third of what a crew of four gets | 2.3, larger crews |
| **A floor pays once.** When the way was safe and four would have been enough, the lower floors had nothing left to give them | 3.6 |
| **They had a country to guard.** The same people hold the rank B Gates. A ban or three lost levels in the wrong week means a street without its best crew. So they try the Wall about once a year, and walk out early | A year of plans after each try |

So they stand before the Wall at about level 32, ten levels too low, with nothing left below that makes them grow. **The USA beat it once,** on 9 March 2041, after eleven months in which a whole nation worked for four people. Nobody has repeated it.

**The world's height.** It is **the floor that five nations hold:** 20 when the player begins. Work and training outside the Tower carry a person up to **ten floors behind it, and never less than level 30.** So a nurse, a builder or a teacher can always reach level 30, and as the fifth nation climbs, they can grow on. Three things follow:

- **It is why a rising world matters to everybody.** The ceiling moves when five nations have risen, not when one person sets a record. A record pulls the others after it, about half a year later.
- **It is why no strong worker simply walked past floor 21.** Everybody on Earth meets the Wall from below.
- **Nobody has to wait for the player.** If the player never climbs, others beat the Wall, and the ceiling rises all the same.

| [chosen] | June 2044 | Sept 2045 | June 2046 | July 2047 | Feb 2048 | Aug 2052 |
|---|--:|--:|--:|--:|--:|--:|
| Human record without the player | 21 | about 34 | 56 | 97 | about 103 | 134 |
| Floor held by five nations | 20 | 21 | 38 | 78 | 100 | 124 |
| Highest level by work alone | 30 | 30 | 56 | 136 | 180 | 228 |

The ceiling is high from 2047 on, but work is slow: by work alone a person stands at about level 48 after three years, 76 after five and 146 after ten **[C]**.

**Why the player can do it, and who else.** Not by being chosen. The year of 2044 is the first that has everything together: two school years in the practice hall; **the Route Book**, in which the national crews wrote down every floor they had scouted, opened to all in the spring of 2044; crews of four from the first day, so full pay; every side way still unpaid; and no Gate to guard. **Without the older crews none of this would exist.** The story gives a deeper reason as well: older climbers took up the line late (`FOURTEEN_REALMS.md` 2.2). It adds no number here. The story says why, this section says how much.

**The Wall in play.**

- An average climber arrives at level 32. Floor 21 is made for 42. Its six side ways pay half as much again to somebody so far below, and each defeat teaches one level's worth, or half of one if you came far too early (2.4).
- It takes 15 to 29 weeks and three to five defeats, for careful and average climbers alike **[C]**. That is a season of the player's life with one goal in it: friends, makers, a better coat, a plan.
- Deadweight is harder than its level says. In the model its win chance is 30 points lower than at an ordinary boss.

**What happens when somebody beats it.**

| Event | In the world |
|---|---|
| **An Indian crew beats floor 21** | The band over Kolkata moves. India stands level with the USA. The lane hears it before the player is home. The American captain sends the first message |
| **Anybody beats floor 22** | **The first new human record in four years.** If the player is not first, a national crew of old and young climbers is, on Saturday 29 April 2045. Every channel in fifty countries, that night. The floor carries the names of the crew |
| **Within the next two years** | The old crews start again: fours instead of twelves, young and old together, on ways they had never walked. National crews remain rivals and become teachers. Several of them go past the player for a while |
| **Five nations have beaten the Wall,** about September 2045 | The world's height moves for the first time in the player's life |

**The road to 100 without the player [chosen, not computed].** 22 on Saturday 29 April 2045, 56 in June 2046, **100 on Saturday 10 August 2047**, 134 on 1 August 2052. It is a little slower than the most gifted lives of the model could be, on purpose, and `FOURTEEN_REALMS.md` 4.2 says why. A player who gives everything can take both great firsts: floor 22 in 11 (average) to 18 (careful) of 100 paper lives, floor 100 in 14 to 48 of 100 **[C]**.

**Above floor 100 the climb is slow for every people.** Visits are expeditions (3.7). An average all-in climber gains about seven floors a year there, one with a job about five. The other realms, whose lines are at rest, gain one or two. Why, and what it does to the race, is in `FOURTEEN_REALMS.md` 4.8.

**Does the model produce the owner's board?** Forty paper worlds of fifty national crews each **[C]**:

| Date | Best floor, 10% / **50%** / 90% of worlds | Crews at 20 | Middle nation | Somebody at 21 |
|---|---|---|---|---|
| June 2042, the game begins | 19 / **20** / 20 | 0 / **1** / 3 | floor 12 | 0 of 40 worlds |
| **June 2044, the player gets the licence** | 20 / **20** / 21 | 1 / **4** / 7 | floor 14 | 9 of 40 worlds |

Four nations at 20 is what the model expects in June 2044. The one crew at 21 is a rare feat in it, about one world in four, and in 2041 it is rarer still. That is right for what the story calls it: a floor borrowed once. The board itself is the owner's and is written into the data, not drawn.

**Not one nation is made small.** No crew fails through stupidity, cowardice or vanity. The five captains are people others would like to be. Rules for them are in `GLOBAL_WORLD.md` section 8.

---

## 4. Monsters

### 4.1 Common rules

- **Tower-made.** The Tower makes its monsters out of worked material: fired clay, thread, metal, river water, drum and string, stone and shadow. They are fierce, fast and big. They are weight with legs: the Tower leaning on whoever ties a knot higher. They are not animals, not people, not spirits and not figures of any faith. Below floor 100 the material is our own world's worn-out work. Above it, things of other worlds may appear, under the same bans. **The people of the other realms are never monsters.** No faces, no human voices, no many-armed figures, no snakes, bulls or elephants.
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
- **From floor 101 the largest fight is four climbers, four rivals, four monsters and one boss:** thirteen again, the limit of 8.1.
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
- **The examination counts full class powers [O].** Its three floors, nine routes, six methods, one sitting and scoring shape stay. It is an imitation, so nobody is banned and nobody loses a level or a tool there: a defeat costs rank, as today. Everybody counts as level 1, uses the plain first tool of their class and the skill ranks trained in the hall. Levels, points, techniques, roads and gear from the Tower sleep for that morning, because some candidates will have climbed in the ten days, or for a year, and others not. How healers, makers, leaders and scholars score as well as fighters, the limit between the best and worst class, and the proof by bots stand in **`STORY_AND_AWAKENING.md` section 2.6a and nowhere else.**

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
| `ClimbState` (owner of floors and side ways cleared, falls and falls in a row for all documents), commands `climb.enter`, `climb.reach_rope`, `climb.finish_floor`, `climb.drop`, `climb.choose_reward` | Best floor, marks, side ways walked on each floor, falls in a row, **fight open** with its journal, day the ban ends, defeats on each uncleared floor, dropped gear (piece, floor, day the crew brings it), the fall book, weekly results. A defeat is one command, `climb.fall`, which sets the ban, the level loss and the dropped gear together or not at all. `climb.finish_floor` also credits the experience, once. Through the one command reducer |
| `ClimbBoards` | Simulated climbers, weekly and seasonal lists, the board of fifty nations with the owner's five records as data, the record without the player, the world's height |
| `RealmState` (order RL-2; rules in `FOURTEEN_REALMS.md`) | The fourteen lines and their yearly pace, the human record without the player, the slip and the night of the Tying, standing, treaties, landings held, rival crews. Takes its own next free save number |
| Content types `climb_monster`, `climb_boss`, `climb_room`, `climb_floor`, `climb_law`, `climb_theme`, `realm`, `realm_crew` | One file a record, one validator |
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
| **ET-3** | `ClimbState`, plumb, ropes, **bans, lost levels, dropped gear, winning back, the five brakes, fight journal and fall book**, level table, the gift table of 3.6, prices and materials, saves | Commands cover every way to leave; each way saves and loads to the same hash; **the loss table equals 2.4 and the class script for floors 1 to 1,000; the third counted fall in a row takes no level, and falls on floors 1 to 5 are not counted; a floor more than eight levels above a climber teaches half; each side way and boss pays once and repeats pay nothing; the cord in a fight is a defeat; a killed process resumes the fight within one second; an earlier point of the life shows the fall as paid; the plumb, first tool and personal things never drop in 100,000 falls; nobody sinks below the ground; four work blocks or one floor give a level back, never above the highest; old saves have no ban**; a week of easy floors earns less than the lowest job; old saves load; the level of floors 1 to 1,000 equals `par` in the class script, with the step at 21; work stops at level 30 on the first day and then ten floors behind the world's height, as 3.8 says; whoever works first and climbs later is never at floor 100 sooner; the first try on a floor no human has beaten costs a scouting visit; a visit above floor 100 costs sixteen blocks | 20-28 |
| **ET-4** | The door and the Landing hall with net hall, gear counter and one Echo Room; the first evening after the awakening | Somebody not awakened is refused politely, at 17 and at 18; everybody awakened of 18 goes in, also in the ten days, still at school, or with the examination put off; one who never goes in finishes a scripted month normally; the Echo Room gives nothing and costs nothing; a ban of ten days can be lived and can be skipped, with the same result | 14-20 |
| **ET-5** | Companions, and the classes that exist by then on floor 1. The skills themselves are SP-6 in the joint order, not here | Every class that exists clears it with bots, alone and in a team, in 150 to 300 seconds for the boss; the slowest needs at most 1.6 times the time of the quickest; four control climbers hold the boss still under 20%; **with the striking time each reach really gets, not the 35% of the paper, the same limits hold, and a class of long reach takes no less than two thirds of the hits a close one takes;** down, raised and dropped work for the player and for each companion; a companion pays by their own level | 16-22 |
| **ET-6** | Floors 2 to 5 | As ET-1 for each floor; median first clear under 15 minutes in five played runs | 45-65 |
| **ET-7** | Floors 6 to 10 | As ET-6; Span holds the frame budget | 55-80 |
| **ET-8** | `ClimbGenerator`. The 30 rooms and 10 arenas of floors 1 to 10 are its first 40 shells | 10,000 floors: all valid, all connected, no early repeats, same on two compilers; bots clear 100 drawn floors between 11 and 100 at an even level; **a printed count of how often one climber meets the same boss, room and law in floors 11 to 100, side ways included: that is up to 304 visits [C], so this count decides whether more room shells are needed** | 14-20 |
| **ET-7b** | Side ways of floors 1 to 10: thirty, drawn from the rooms and families those floors already have, each with one odd thing. Until then the bosses of floors 1 to 10 pay double, which comes to the same | No way feels like the floor again: a tester names the odd thing of each; bots clear all thirty at an even level | 24-36 |
| **ET-9** | Open Floor, Season Stair, Archive, boards | A simulated year publishes on the right days; equal power is proved by tests with class levels 1 and 200 | 10-14 |
| **ET-10a** | A plain far model of the Tower on the skyline, early, so the goal is seen in the first minute of the game | Seen over the roofs from the lane in the recorded walk; no measurable frame cost | 3-5 |
| **ET-10b** | Final model, site and amber band | Site passes the importer's distance test; city frame budget unchanged | 5-7 |
| **ET-11** | Tiers 2 to 4: Brinewheel, **Deadweight at the Wall**, Tensioner, The Annealer, the Glasswork family, their new rules | As ET-6 for each boss floor; a tester names what was new in each tier; **the Wall takes a careful bot crew at level 32 to 38 several tries and is never impossible at level 40** | 53-70 |
| **ET-12** | Tiers 5 to 10: six tier bosses, the Stormwork family, their new rules | Floors 71 to 80 played as a block by three people; each can say what was new | 80-110 |
| **ET-13** | Great bosses of floors 120, 160 and 190 | Designed in full first, then as ET-12 | 30-42 |

**Rivals and the Ring Hall** are the RL orders of `FOURTEEN_REALMS.md` section 10: a grey first race (RL-P) right after ET-1, so that the owner meets a realm in the first slice; signs (RL-3) beside ET-8 and ET-11; the hall (RL-5) and the first race on floor 102 (RL-6a) after ET-5 and ET-8, from a prepared test life, long before tiers 5 to 10 exist. ET-10a carries the lamp. Their hours are not in this total.

**Total about 421 to 593 agent hours [E].** ET-0 to ET-10 are 258 to 371 of these; the first draft had promised the later tiers without an order for them. Players have something to enjoy after ET-1 and something beautiful after ET-2. Everything later may stop at any order and still leave a working game. **Only ET-0, ET-1 and ET-10a belong to the first slice**, with ET-3 and ET-4 in the second (`STORY_POWERS_ORDERS.md`).

---

## 9. Proposed change to the city's Gate dungeons

`GATE_DUNGEONS.md` (branch `docs/gate-dungeons`, not in this one yet) was written before the owner's decision of 29 December. It has one optional fight in fourteen sites and a list of ideas that lean on puzzles. I propose that its author changes it as follows. **I have not edited it.**

### 9.1 The new shape

> **A Gate at rank F is a strange job with danger in it. From rank E upward it is a fight to protect people, and the strange rule makes the fight better.**

**Why a site has its fault:** our loose world knocks against a neighbour there, and one of the neighbour's laws rubs off. `FOURTEEN_REALMS.md` 3.16 names the neighbour of each site. Nothing in the sites has to be rebuilt, and nobody there can explain it before the winter of 2046.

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
| Canal Works | F | One optional minder | **No visit at 16 or 17 any more:** nobody enters before the awakening (owner, 2027-01-01). Until then there is work in the yard outside. After it, the sluice minder fight is on, and two packs of three Silt-walkers come out of the culvert |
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

- Awakening is now at 18 [O], so **nobody under 18 fights in a real Gate.** This removes the hard question in that document's decision 3. **The supervised rank F visit at 16 or 17 is withdrawn:** nobody enters a dungeon before the awakening (owner, 2027-01-01). Until then they can work outside it (`MONEY_AND_ESSENCE.md` section 6).
- E and D need: the licence everybody has, the grade letter of 9.6, a booked crew, the injury system, and the wider combat rules of ET-1.
- Work order D5 there becomes "minder and Silt-walkers". The order to build would be Canal Works, then **Foundry** second instead of Old Tram Yard, because it is the best fight.

### 9.6 Who may go in

Grade letters can be earned by work or by climbing, so a letter alone does not say how strong somebody is.

| Role in the crew | Needs |
|---|---|
| **Fighting or leading** | The grade letter for the rank, in the **field** (leading: the Gate's own letter; fighting: at most one below), and a level no more than five below the Gate's level (E 8, D 15, C 22, B 28) |
| **Engineer, medic, coordinator, scout** | The same letter in their own field. No level. The crew must include enough people with field letters to protect them |
| **Everybody** | The licence, which comes with the awakening, and the two-hour crew lesson on the day of the first operation (`MONEY_AND_ESSENCE.md` 4.3). **A Gate of rank F takes a beginner with the letter F** |
| **Not yet awakened, or under 18** | **Nobody, at any rank.** Yard work outside the blue line only |

---

## 10. How this fits the other documents

All earlier conflicts are settled. The table says where each shared rule is written, so that nobody writes it twice.

| Topic | Settled as | Written in |
|---|---|---|
| Is the body inside? | Yes | here, 2.1 |
| **Humanity's record, the Wall, the world's height** | USA 21; India, China, France, Russia 20 **[O]**; rules proposed | here, 3.8 |
| **The other realms, the race above floor 100, the board of fourteen, acts and endings** | The owner's idea **[O]**, worked out there on the numbers of this document | `FOURTEEN_REALMS` |
| Who may enter, and when? | Everybody, from their awakening on: 10 June 2044, 10:00 **[O]** | here, 2.3; `MONEY_AND_ESSENCE` 4 |
| Growth in the ten days | From the Tower only, and it sleeps in the examination | `CLASSES_AND_STATUS` 4.2 |
| Experience, levels, mastery, grades | The curve now runs ahead of the Tower; the old warning about level 50 is out of date | `CLASSES_AND_STATUS` 3.5 and 4 |
| Strength, limits for each place, where gear counts | One table | here, 3.5 |
| **What a defeat costs, winning back, what never drops** | One set of rules | here, 2.4 |
| **Classes in the examination** | Full powers, level 1, nothing from the Tower, limit of 1.5% between classes | `STORY_AND_AWAKENING` 2.6a |
| What a floor gives | One table | here, 3.6 |
| Practice floors, mock-ups, Borrowed Hour | Separate from the Tower's monsters | `STORY_AND_AWAKENING` 3 |
| A boss in the rail yard on 22 September 2046 | A floor can carry a story mark. Span suits the rail yard best. A climber of another realm falls out of the same tear | `STORY_AND_AWAKENING` 5 |
| Way to the Landing | Tower Bus and its stop, order ST-13 | `SCHOOL_AND_TRANSPORT_3D` |
| `GATE_DUNGEONS` | Its Canal Works rooms, crew and water rule stay. Section 9 here is a proposal to its author | - |

---

## 11. Questions for the owner

The ones that block work are in `STORY_POWERS_ORDERS.md`: **more fighting in Gates, the age rating.** (The body inside the Tower and the door are answered.) The rest go ahead as recommended unless the owner says otherwise:

| # | Question | Recommendation |
|---:|---|---|
| 1 | **How fast is massive?** An average climber beats the Wall after about a year (all in) or a year and a half (mixed) and sees floor 100 after three and a half or five years, about 126 real hours into the game. The slower first version stands in 11.1 | D12 in `STORY_POWERS_ORDERS.md`: keep the quicker one |
| 1b | **Is floor 21 a floor beaten, or a floor reached?** I read it as beaten, so floor 22 is the first new human record | Beaten |
| 1c | **The world's height:** work alone carries nobody nearer than ten floors to the floor that five nations hold. It is the only rule here that also touches people who never climb | Yes. It explains why no strong worker passed the Wall, and keeps the Tower the way of massive gain |
| 2 | **Does anybody ever die in the Tower?** | No. Deaths belong to real Gates, and never the player |
| 3 | **May the Tower stand visibly over Kolkata,** 600 m of it, on the eastern edge? | Yes. It is the picture people will remember |
| 4 | **Answered:** every defeat pulls you out, with a ban, lost levels and dropped gear. **Still open:** on floors 1 to 5 only the unfinished level is lost, not a whole one. Should a whole level go there too? | Keep the first five floors as they are |
| 5 | **The sentence "Not a power fantasy" in `GAME_PLAN.md`** | Reword it: "a full power fantasy for those who climb, and a full life for those who do not" |

### 11.1 The slower climb this replaces

Until the evening of 30 December this document gave every floor above the Wall six side ways. The owner's contest above floor 100 would have come after most of the game, for most players after the night that decides it. Three things were changed: **two side ways instead of six above the Wall, each worth about five of the old ones; expeditions above floor 100; and brake 2.** The Wall, the strength of floors, the bosses and the price of a defeat stayed. Medians **[C]**:

| Life | Floor 100, weeks: slow / **now** | Floor 100, real hours: slow / **now** | Height on 1 Aug 2052, now |
|---|---|---|---|
| All in, average | 481 / **185** | 231 / **126** | 134 |
| All in, careful | 348 / **164** | 203 / **124** | 137 |
| Mixed, average | 717 / **256** | 252 / **126** | 116 |

It is also cheaper to build: a third as many side ways above the Wall. **`GAME_PLAN.md` plans 60 to 120 hours for a whole life. Floor 100 lies just beyond that even now.** What brings the realms inside it are the knock in the first hour, Howrah at about 50 to 95 hours and the open hall at about 55 to 120, which come by date and need no height. A single side way instead of two would save only about three hours **[C, 40 lives]**. Whoever wants it shorter still must shorten the visits themselves or the weeks of ordinary life between them, and both are guesses until somebody has played.

---

## 12. Limits of this document

- Nothing was built, run in the game or drawn. Fight lengths, floor times, hours, triangle counts and frame costs are estimates or sums based on estimates.
- The site of the Tower has not been tested against map data.
- Names of monsters, bosses and laws were checked against existing games and stories **from memory only**. They need a proper search before anything is announced, and the craft and culture references need a reader from Kolkata.
- **Section 3.8, the side ways, the Wall, Deadweight and all numbers of the second revision of 30 December are new and nobody has reviewed them.** Four guesses carry most of the result: 75 of 100 even fights are won, a quarter of falls in a crew are caught by a friend, the survey times of the national crews, and the minutes of a visit. If players win only 45 of 100, everything takes about twice as long.
- The script leaves out good gear (only its loss is counted), which makes real climbers up to two levels stronger than its people.
- **The third revision** (climb above the Wall, expeditions, the table of the world's height, the changed brakes) has been run through the script and read by nobody but its author and, in part, GPT-6 (`STORY_POWERS_ORDERS.md` 7).
- Tiers 2 to 10, the two later families and the gift table were added in the last revision and nobody has reviewed them.
- The loss table, the five brakes, the fight journal and the Echo Room are new on 30 December and nobody has reviewed them. Whether a fight can be carried over a crash exactly depends on the combat rules staying free of hidden state; ET-3 has to prove it.
- The class script's growth, defeat and boss times are paper models. Its shares were chosen so that the limits hold.
- Balance between class families cannot be judged before ET-5 has been played.
