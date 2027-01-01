# Classes, stats and status windows

**Design, 2026-12-29. Nothing here is built.** It answers the owner's decision of the same day ([GAME_PLAN.md](GAME_PLAN.md) section 10, "Story and powers"). Companion documents, written at the same time by others: `STORY_AND_AWAKENING.md`, `ENDLESS_TOWER.md`, `SCHOOL_AND_TRANSPORT_3D.md`. How they fit together is in section 10. **The order of building, and everything the owner still has to decide, is in [STORY_POWERS_ORDERS.md](STORY_POWERS_ORDERS.md).**

| Mark | Meaning |
|---|---|
| **[O]** | The owner decided it |
| **[P]** | Proposal of this document. Everything without a mark is also a proposal |
| **[?]** | Open question for the owner, listed in section 11 and in `STORY_POWERS_ORDERS.md` |
| **[C]** | Computed by `Tools/Classes/class_growth_check.py`, which can be run again |
| **canon** | An existing document or the present code says it |

**Revised 2026-12-30** after the owner's answers: classes count fully in the entrance examination, and a defeat in the Tower costs days, levels and gear. **Revised again the same day** to fit the owner's record, floor 21 as the highest human floor when the player begins: floors ask for more levels, work has a ceiling, and grade S comes later. The same day the fourteen realms of [FOURTEEN_REALMS.md](FOURTEEN_REALMS.md) were worked in: 4.3, 4.6, 6.1, 6.2, 6.4 and 7.2. **A last revision that day** made the climb above the Wall about twice as quick, so 4.3 to 4.5 were computed again, and took back what the paper check of the examination had promised too much (4.2a).

## 1. In short

- **[O]** At 18, on one day, the whole nation awakens. Each person receives a **class** and a **status window**. The endless Tower is the main way to grow strongly.
- **24 starting classes in six families.** Seven are mage-engineers. The others are fighters, healers, scouts, scholars and leaders. Each has a real job outside the Tower.
- The awakening offers **three classes that fit the life you lived, plus the one you wished for**. You choose. Any of the 24 can always be chosen, and none is a bad result.
- **[O] Full class powers count in the entrance examination,** so all classes have to be equal in it (section 4.2a).
- **[O] A defeat in the Tower takes levels and drops gear,** more the higher you fall. Both can be won back (section 4.7a).
- **Your level has no upper limit, and it belongs to you, not to one class.** Levels raise the six power dimensions the game already has. The grades F to S and their ten stages stay as the certified scale.
- **New power comes early and often:** a technique on floor 1, the first road on floor 10, a fourth skill on floor 20, a great step for beating the Wall at 21, the third skill's great form on floor 30.
- With the price of defeat counted, a dedicated average climber reaches grade S in about two years of game time and one with a job or studies in not quite three, both at about level 103. Somebody who never enters the Tower needs nearly seven, and somebody who only trains, as in the old rules, more than seven [C]. **On the player's first day the best crews on Earth stand at about level 32 [C].**
- The status window is **your own new sense, drawn as a stitched cloth-bound page**. It never speaks, gives orders or hands out quests. Other people cannot see yours.

## 2. Classes

### 2.1 How a class is made

A class is **a way of working**: a tool, three signature skills, a passive, and a split of growth over six dimensions. It never raises an ordinary skill, a school mark or a vote. A Splintwright with no medical training still cannot operate (canon).

Three sources join in each class:

| Source | What it gives | Examples used |
|---|---|---|
| **Science** | How it works | circuits, hydraulics, chemistry, optics, weather, ballistics |
| **Magic** | What makes it possible: the five Tattvas in the game | Prithvi structure, Jala adaptation, Agni transformation, Vayu motion, Akasha space and perception |
| **Indian knowledge and craft** | Its shape, tool and manner | crucible steel, handloom, stepwells and sluices, stick play, wrestling, infinite series from Kerala, rhythm cycles, block survey, ferries, monsoon lore |

**Limits kept.** No deity, scripture, mantra, sacred object, ritual diagram or caste is a class, skill, tool, enemy or reward. Tattva words are the game's scientific labels (canon).

### 2.2 The six families

| Family ID | Name, script, say it | Meaning | What it is for |
|---|---|---|---|
| `class_family.karigar` | **Karigar**, কারিগর, KAH-ri-gor | artisan, skilled maker | mage-engineers |
| `class_family.rakshi` | **Rakshi**, রক্ষী, ROK-khi | guard | fighters |
| `class_family.arogya` | **Arogya**, আরোগ্য, ah-ROHG-gyo | recovery, health | healers and growers |
| `class_family.pathik` | **Pathik**, পথিক, POH-thik | traveller | scouts and archers |
| `class_family.vidya` | **Vidya**, বিদ্যা, BID-da | learning | scholar-mages |
| `class_family.sabha` | **Sabha**, সভা, SHO-bha | assembly | commanders and mediators |

Families have no rank. Each has its own edge stitch in the window (section 6.3), so that colour is not needed to tell them apart.

### 2.3 The 24 starting classes

"Works" is what the class is known for outside fighting. It earns experience, grade and reputation (section 5). Branches: the **first road** changes one signature skill, the **second** adds a fourth skill, the **third** gives the third skill its great form. At each road the player takes one of two; a branch can be changed later (section 3.5). **The fourth and fifth roads open what was not taken:** first the other fourth skill, then the other great form. They are the same skills as below, so nothing extra has to be made.

| Road | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Opens with this boss floor | 10 | 20 | 30 | 40 | 60 |
| or, if it comes first, at this level reached in any way | 10 | 30 | 60 | 80 | 120 |

#### Karigar: seven kinds of mage-engineer

**1. Bastukar, `class.bastukar`, structures and wards.** Sounding hammer and marking line.
- *Raise Buttress:* a brick pier slams up out of the ground and stops a charge. *Load Line:* snap a chalk line; anything crossing it is dragged down by its own weight. *Keystone Ward:* a ribbed dome closes over the party.
- Passive **Sound Footing:** after half a second standing still, pushes move you half as far.
- Roads: first, Bridge Hand (buttress becomes a ramp) or Wall Hand (two smaller piers); second, *Falling Arch* (drop a vault on a marked spot) or *Safe Room* (a doorway nothing can cross for six seconds); third, Ward that marches with you or Ward that bursts outward.
- Works: inspects and braces houses, bridges and Gate towers.

**2. Ispatkar, `class.ispatkar`, metal and forge.** Forge hammer and tong gauntlet.
- *Quench Blow:* strike white-hot, then snap the metal cold so it cracks. *Crucible Spill:* a tongue of molten light along the floor. *Folded Steel:* fold glowing plates over your arms and an ally's.
- Passive **Temper:** each parry heats the tool for 6 seconds, +4% strike power, five times at most.
- Roads: first, Heavy Hammer or Twin Hammers; second, *Drop Forge* (leap and land as the anvil) or *Rivet Storm* (short-range burst of rivets); third, plates that explode off or plates that repair themselves.
- Works: tools, joints, machine parts, the strongest gear in the game.

**3. Tanabana, `class.tanabana`, textiles and drones.** A folding loom frame on the back, shuttle drones, threads.
- *Shuttle Drone:* a drone darts out and back, cutting both ways. *Weft Net:* four drones carry a net over a group. *Sky Loom:* twelve drones weave a burning lattice over the field.
- Passive **Spare Thread:** a drone lost returns half its charge.
- Roads: first, Needle Drones or Lantern Drones (they light and mark); second, *Pull Tight* (all threads snap shut) or *Wing Cloth* (glide for the whole party); third, a loom that follows one giant target or one that covers the ground.
- Works: rescue lines, sails, bandage cloth, drone surveys, clothing.

**4. Sluicewright, `class.sluicewright`, water and hydraulics.** A long sluice key and a pressure pack.
- *Open Valve:* a jet that shoves and cuts. *Counterflow:* the water runs back and pulls everything to the middle. *Flood Gate:* a standing wave crosses the arena.
- Passive **Head of Pressure:** three seconds without attacking make the next skill 15% stronger.
- Roads: first, Narrow Jet or Wide Jet; second, *Lock Chamber* (trap one foe in a column of water) or *Undertow* (allies slide with the current); third, a wave you ride or a wave that returns.
- Works: pumps, drains, clean water, flood defence.

**5. Taritkar, `class.taritkar`, electricity and signals.** Switch-rod and throwing pins.
- *Earth Fault:* lightning leaps from pin to pin. *Relay Step:* you become the spark and arrive at a pin. *Load Shed:* every pin lets go at once.
- Passive **Grounded:** your own current never hurts you or your party; a parry plants a free pin.
- Roads: first, Long Lines (pins farther apart) or Close Lines (arcs jump twice); second, *Dead Circuit* (silence a machine or a caster's charge) or *Overdrive* (an ally's cooldowns run faster for five seconds); third, one great bolt or a storm that lasts.
- Works: grids, metro signals, radio, alarms.

**6. Splintwright, `class.splintwright`, medical devices.** A brace gauntlet and a field pump.
- *Quick Brace:* a frame snaps round an ally and takes the next blows. *Pacer Pulse:* a steady beat: allies move faster, foes in the ring slow down. *Walking Frame:* a powered frame lifts a tired ally or yourself back into the fight.
- Passive **Fitted:** a device on somebody gives 10% more if it stayed on for five seconds first.
- Roads: first, Light Braces (two at once) or Load Braces; second, *Iron Lung* (keep a fallen ally stable without standing beside them) or *Grip Arm* (a third arm that holds a foe); third, frames for all four or one giant frame.
- Works: artificial limbs, braces, hearing aids, ward equipment.

**7. Gatikar, `class.gatikar`, vehicles and gears.** A ratchet lance and a folding rail sled.
- *Ratchet Rush:* a clicking charge, stronger with distance. *Flywheel:* spin a wheel that stores the blows it takes, then release them. *Last Tram:* lay fourteen metres of rail and send a tram-car's weight down it.
- Passive **Momentum:** moving in a straight line builds up to 12% strike power.
- Roads: first, Sled Rider or Lance Runner; second, *Turntable* (turn a big foe round) or *Couple Up* (the party holds on and moves together); third, a tram that carries the party or two trams that meet.
- Works: trams, metro, buses, workshops, racing teams.

#### Rakshi: fighters

**8. Lathi Hand, `class.lathi_hand`.** Bamboo staff shod with iron.
- *Long Arc:* a full-reach sweep. *Twirl Guard:* the staff becomes a wheel that turns blows and shots aside. *Hundred Steps:* a running storm of strikes, every step a hit.
- Passive **Measure:** a strike in the last half metre of reach does 12% more.
- Roads: first, Long Staff or Two Short Staffs; second, *Pole Vault* or *Break the Line* (one blow through a whole row); third, endless flurry while stamina lasts or one perfect strike.
- Works: teaches sport and self-defence, stewards crowds and fairs.

**9. Dhalbahak, `class.dhalbahak`.** Broad shield and baton.
- *Shield Step:* close the gap behind the shield. *Stand Behind Me:* everything aimed at the party meets the shield. *Rooted Wall:* plant it and nothing passes.
- Passive **Shared Weight:** 15% of the harm to an ally within four metres comes to you, reduced by half.
- Roads: first, Tower Shield or Thrown Shield; second, *Return Post* (send the stored force back) or *Open Lane* (a protected corridor for people to run through); third, wall that walks or wall that never breaks for eight seconds.
- Works: evacuation, fire and flood crews, protection of public events.

**10. Kushtigir, `class.kushtigir`.** Wrapped hands and a climbing hook.
- *Clinch:* catch a limb and stop its blow. *Throw Through:* throw a foe, or climb a huge one and pull it off balance. *Ring of Dust:* drag everything into a ring and slam it down.
- Passive **Low Centre:** you cannot be knocked down while your stamina is above a quarter.
- Roads: first, Holds or Strikes; second, *Giant's Knee* (bring a boss to one knee) or *Roll Out* (take an ally out of danger in a tumble); third, a second ring or one mountain-breaking throw.
- Works: wrestling pits, physiotherapy gyms, dock and rescue lifting.

**11. Ribbonblade, `class.ribbonblade`.** A long flexible steel band, after South Indian flexible swords.
- *Uncoil:* the band lashes round a guard. *Silver Circle:* a ring of steel around you. *Storm Ribbon:* a dance that fills the air with edges of light.
- Passive **Never Still:** each second of movement adds 3% strike power, up to 15%; standing still loses it.
- Roads: first, One Long Band or Two Bands; second, *Snare* (bind a weapon) or *Skip Rope* (leap the band and strike behind); third, a wider storm or a storm you throw.
- Works: stage and film, sport, fine cutting, metal inspection.

#### Arogya: healers and growers

**12. Pulsekeeper, `class.pulsekeeper`.** Listening glove and field bag.
- *Read the Pulse:* mend an ally, and see a foe's next weak point. *Steady Hands:* a strong, slow healing that can be interrupted. *Second Breath:* bring a fallen ally back to their feet.
- Passive **Bedside:** an ally you healed in the last eight seconds regains stamina 20% faster.
- Roads: first, Many Hands (weaker, two people) or One Patient; second, *Hold the Line* (nobody near you can fall for four seconds) or *Pressure Point* (your knowledge opens a boss's balance); third, revive two or revive at a distance.
- Works: clinics, ambulances, night wards.

**13. Bheshajbid, `class.bheshajbid`.** Vial sling and an iron pestle.
- *Bitter Draught:* throw a vial that harms a foe or mends an ally. *Leaf Smoke:* a cloud that slows foes and clears poisons from friends. *Three Vessels:* throw three at once; what lands together reacts.
- Passive **Right Dose:** a third vial on the same target within ten seconds works 25% better, a fourth 25% less.
- Roads: first, Remedies or Toxins (against monsters only); second, *Long Brew* (prepare one effect before a floor) or *Shatterglass*; third, five vessels or one great vessel.
- Works: pharmacies, food safety, botanical research. The game gives no real medical advice.

**14. Krishibid, `class.krishibid`.** Seed staff and soil pins.
- *Quickroot:* roots seize feet and joints. *Shelter Belt:* a hedge springs up, blocks shots and mends those behind it. *Harvest Day:* the field ripens at once: thorns for foes, strength for friends.
- Passive **Good Ground:** standing five seconds in one area makes your plants there 15% stronger.
- Roads: first, Thorn or Shade; second, *Mangrove Stand* (a living maze) or *Seed Bank* (give each ally one instant use of a plant); third, a field that spreads or a field that walks with you.
- Works: farms, wetlands, restoration, food for a city.

#### Pathik: scouts

**15. Tirandaz, `class.tirandaz`.** A tall composite bow.
- *Marked Arrow:* aimed, exact, made for weak points. *Whistling Shaft:* a howling arrow that breaks concentration. *Rain of Reeds:* the sky fills.
- Passive **Held Breath:** full draw for half a second adds 15% to weak-point damage.
- Roads: first, Heavy Bow or Quick Bow; second, *Rope Arrow* (a line to cross) or *Two Feathers* (two targets at once); third, one arrow through everything or a longer rain.
- Works: sport, wildlife survey, line-throwing at floods.

**16. Nakshabid, `class.nakshabid`, map-maker of folded space.** Survey staff and brass pins.
- *Plumb Line:* a line of pure weight falls on a point. *Folded Map:* crease the space between two pins and step across, or bring a foe to you. *True North:* the whole field is laid open: every weak point shown, every foe turned the wrong way.
- Passive **Known Ground:** doors, traps and hidden rooms within 15 metres appear on your map.
- Roads: first, Many Pins or Heavy Pins; second, *Second Exit* (an escape for the whole party) or *Cut the Map* (split a group of foes apart); third, fold for four or fold a boss's attack back at it.
- Works: land records, metro tunnels, rescue mapping, new lands beyond Gates.

**17. Roofrunner, `class.roofrunner`.** Hook line and two short batons.
- *Line Kick:* fly in on the line. *Blind Side:* over the shoulder and strike from behind. *Parapet Dance:* bounce from wall to foe to wall, untouchable between blows.
- Passive **Spring Heel:** the first dodge after a hit costs half.
- Roads: first, Long Line or Fast Hands; second, *Drop In* (carry an ally with you) or *Steal the Moment* (interrupt and take its charge); third, a dance that never lands or one plunge from the ceiling.
- Works: couriers, facade repair, film stunts, urban rescue.

#### Vidya: scholar-mages

**18. Ganitbid, `class.ganitbid`.** A gauntlet of counting rods.
- *Tangent:* a bright line that glances from wall to foe to foe. *Zero Point:* set a foe's motion to nothing. *Infinite Series:* a blow, then half, then half again, closer and closer to a perfect finish.
- Passive **Proof:** an attack you have already avoided once shows its reach the next time.
- Roads: first, Geometry (more bounces) or Number (stronger first hit); second, *Mirror Case* (copy the last ally skill at 60%) or *Strike Out* (remove one buff from a foe); third, a series that adds up faster or one that spreads.
- Works: research, teaching, forecasting, navigation.

**19. Rasayanbid, `class.rasayanbid`.** A reagent launcher with four chambers.
- *Fulminate Flask:* a clean, loud burst. *Precipitate:* the air turns to crystal around a foe. *Chain Reaction:* each burst sets off the next.
- Passive **Residue:** two different reagents on one spot react for 20% more.
- Roads: first, Heat or Frost; second, *Catalyst* (allies' next skill hits harder) or *Neutralise* (clear any hazard from the floor); third, one enormous reaction or a long one.
- Works: laboratories, dyes, batteries, clean industry.

**20. Meghbid, `class.meghbid`.** Barometer staff.
- *Squall Line:* a wall of wind and rain. *Low Pressure:* a hollow in the air pulls foes together. *Kalbaisakhi:* the spring nor'wester arrives: dust, dark, hail and thunder.
- Passive **Change in the Weather:** after ten seconds in one kind of floor weather, you are immune to it.
- Roads: first, Wind or Rain; second, *Eye of the Storm* (a calm safe circle) or *Heat Haze* (foes strike at false images); third, a longer storm or a storm in one spot.
- Works: forecasts, flood warning, flying, farming advice.

**21. Alokbid, `class.alokbid`.** Lens rings and a folding mirror.
- *Scatter:* a beam that splits on the first thing it meets. *Blue Hour:* dusk falls in a ring; foes lose sight of the party. *Zenith:* noon, through one lens.
- Passive **Clear Glass:** weak points stay open 10 ticks longer for the whole party.
- Roads: first, Lens (one beam) or Prism (many); second, *Afterimage* (leave a double) or *Lighthouse* (show everything hidden); third, a beam you steer or a noon that covers the hall.
- Works: microscopes, eye care, cinema, telescopes.

#### Sabha: leaders

**22. Taalkar, `class.taalkar`.** Frame drum and mallets, an ordinary practice instrument.
- *First Beat:* mark the beat; an ally who strikes on it hits harder. *Off-Beat:* break a foe's rhythm in the middle of its move. *Sixteen:* a sixteen-beat cycle; the party grows stronger with every beat it keeps.
- Passive **In Time:** a parry or dodge within 6 ticks of your beat returns charge.
- Roads: first, Fast Cycle or Slow Cycle; second, *Call and Answer* (repeat the last ally skill at half strength) or *Silence* (nothing can be cast for two seconds); third, thirty-two beats or the cycle's last beat as one great blow.
- Works: music, rehabilitation, work crews, festivals.

**23. Sanchalak, `class.sanchalak`, the dispatcher.** Signal lamp and short baton.
- *Green Lamp:* an ally moves at once, unharmed on the way. *Red Lamp:* one foe stops. *Clear the Line:* a protected road opens across the whole field.
- Passive **Timetable:** the party sees the boss's next move one beat earlier.
- Roads: first, Two Green Lamps or One Long Red; second, *Relief Crew* (swap places with an ally) or *Priority Call* (reset one ally's skill); third, two roads or a road that carries foes off the field.
- Works: control rooms, ambulances, shipping, election logistics.

**24. Madhyastha, `class.madhyastha`, the mediator.** A plain council staff.
- *Hear Me:* every hostile thing turns to you. *Common Table:* the party shares one pool of harm and healing. *Cease:* for three seconds nothing on the field can begin an attack, the party included.
- Passive **Level Voice:** hazards and frightened crowds settle around you.
- These act on Tower beings and on force itself. **They never change a person's mind, consent or belief** (canon).
- Roads: first, Shield of Words or Weight of Words; second, *Terms* (a foe that breaks the pause is staggered) or *Witness* (nobody marked can be struck from behind); third, a longer pause or a pause only foes obey, one second.
- Works: courts, unions, school disputes, treaties between nations.

### 2.4 Skill numbers

Units are those of [REALISM_AND_COMBAT_PLAN.md](REALISM_AND_COMBAT_PLAN.md) section 4: one tick is 20 ms, a light strike is 14,000, Resolve and stamina start at 100,000. Each cell reads **charge / stamina (thousands), cooldown, startup / active / recovery ticks, reach, damage / protection / control (thousands)**. Protection is healing or harm prevented. Control counts 1,000 for one tick of stopping one foe, or the same worth in pulling and slowing. All values are at skill rank 1 and an even split of the six dimensions, against a foe of your own level.

| Class | Skill 1 | Skill 2 | Skill 3 |
|---|---|---|---|
| **Bastukar** | Raise Buttress: 15/0, 8 s, 12/6/14, 6 m, 0/50/10 | Load Line: 25/0, 15 s, 18/10/18, 10 m, 30/0/60 | Keystone Ward: 45/0, 50 s, 30/10/24, 4 m, 0/200/20 |
| **Ispatkar** | Quench Blow: 15/9, 8 s, 14/5/18, 2 m, 60/0/0 | Crucible Spill: 25/0, 15 s, 20/8/20, 5 m, 60/0/30 | Folded Steel: 45/0, 50 s, 28/6/22, 8 m, 120/90/0 |
| **Tanabana** | Shuttle Drone: 15/0, 8 s, 10/6/12, 14 m, 45/0/12 | Weft Net: 25/0, 15 s, 18/6/18, 12 m, 0/0/90 | Sky Loom: 45/0, 50 s, 30/10/24, 16 m, 140/0/65 |
| **Sluicewright** | Open Valve: 15/0, 8 s, 12/12/16, 9 m, 50/0/8 | Counterflow: 25/0, 15 s, 16/10/18, 8 m, 30/0/60 | Flood Gate: 45/0, 50 s, 32/14/26, 14 m, 150/0/60 |
| **Taritkar** | Earth Fault: 15/0, 8 s, 10/4/14, 10 m, 58/0/0 | Relay Step: 25/10, 15 s, 8/6/14, 12 m, 55/15/20 | Load Shed: 45/0, 50 s, 30/6/26, 14 m, 180/0/30 |
| **Splintwright** | Quick Brace: 15/0, 8 s, 10/4/12, 8 m, 0/58/0 | Pacer Pulse: 25/0, 15 s, 14/6/14, 10 m, 0/45/45 | Walking Frame: 45/0, 50 s, 26/6/20, 6 m, 90/120/0 |
| **Gatikar** | Ratchet Rush: 15/10, 8 s, 12/8/18, 7 m, 55/0/6 | Flywheel: 25/0, 15 s, 14/20/16, 2 m, 50/45/0 | Last Tram: 45/0, 50 s, 34/16/24, 14 m, 175/0/40 |
| **Lathi Hand** | Long Arc: 12/12, 8 s, 12/6/16, 3 m, 58/0/0 | Twirl Guard: 20/10, 15 s, 8/40/12, 2 m, 30/60/0 | Hundred Steps: 40/20, 50 s, 22/60/26, 4 m, 215/0/0 |
| **Dhalbahak** | Shield Step: 12/10, 8 s, 8/8/14, 3 m, 25/33/0 | Stand Behind Me: 20/0, 15 s, 8/50/12, 4 m, 0/95/0 | Rooted Wall: 40/0, 50 s, 24/10/20, 6 m, 0/180/40 |
| **Kushtigir** | Clinch: 12/10, 8 s, 8/5/16, 2 m, 20/0/38 | Throw Through: 20/15, 15 s, 14/8/20, 2 m, 70/0/25 | Ring of Dust: 40/20, 50 s, 24/12/28, 5 m, 150/0/70 |
| **Ribbonblade** | Uncoil: 12/10, 8 s, 10/6/18, 4 m, 60/0/0 | Silver Circle: 20/15, 15 s, 12/24/18, 3 m, 70/22/0 | Storm Ribbon: 40/20, 50 s, 26/50/30, 5 m, 220/0/0 |
| **Pulsekeeper** | Read the Pulse: 15/0, 8 s, 10/4/12, 10 m, 0/50/8 | Steady Hands: 25/0, 15 s, 20/6/14, 6 m, 0/92/0 | Second Breath: 50/0, 50 s, 40/6/24, 3 m, 0/215/0 |
| **Bheshajbid** | Bitter Draught: 15/0, 8 s, 12/4/14, 10 m, 35/22/0 | Leaf Smoke: 25/0, 15 s, 16/10/16, 6 m, 0/42/48 | Three Vessels: 45/0, 50 s, 28/6/22, 10 m, 100/105/0 |
| **Krishibid** | Quickroot: 15/0, 8 s, 14/6/14, 10 m, 10/0/48 | Shelter Belt: 25/0, 15 s, 18/8/16, 8 m, 0/80/10 | Harvest Day: 45/0, 50 s, 32/12/24, 10 m, 120/85/0 |
| **Tirandaz** | Marked Arrow: 12/8, 8 s, 16/2/12, 30 m, 55/0/0 | Whistling Shaft: 20/8, 15 s, 18/2/14, 30 m, 50/0/38 | Rain of Reeds: 40/10, 50 s, 34/40/22, 25 m, 210/0/0 |
| **Nakshabid** | Plumb Line: 15/0, 8 s, 12/4/14, 12 m, 40/0/18 | Folded Map: 25/0, 15 s, 14/4/14, 20 m, 25/20/45 | True North: 45/0, 50 s, 26/8/22, 20 m, 45/0/165 |
| **Roofrunner** | Line Kick: 12/12, 8 s, 10/6/16, 9 m, 56/0/0 | Blind Side: 20/12, 15 s, 10/5/16, 6 m, 80/10/0 | Parapet Dance: 40/20, 50 s, 20/50/24, 8 m, 180/30/0 |
| **Ganitbid** | Tangent: 15/0, 8 s, 12/4/14, 18 m, 56/0/0 | Zero Point: 25/0, 15 s, 18/6/18, 12 m, 0/0/90 | Infinite Series: 45/0, 50 s, 32/60/22, 18 m, 215/0/0 |
| **Rasayanbid** | Fulminate Flask: 15/0, 8 s, 14/4/16, 14 m, 60/0/0 | Precipitate: 25/0, 15 s, 18/8/18, 10 m, 15/0/72 | Chain Reaction: 45/0, 50 s, 30/30/24, 14 m, 210/0/0 |
| **Meghbid** | Squall Line: 15/0, 8 s, 14/10/16, 14 m, 40/0/18 | Low Pressure: 25/0, 15 s, 20/14/18, 12 m, 30/0/60 | Kalbaisakhi: 45/0, 50 s, 36/60/26, 20 m, 180/0/30 |
| **Alokbid** | Scatter: 15/0, 8 s, 10/3/14, 20 m, 48/0/8 | Blue Hour: 25/0, 15 s, 16/8/16, 8 m, 0/35/55 | Zenith: 45/0, 50 s, 36/20/26, 25 m, 215/0/0 |
| **Taalkar** | First Beat: 15/0, 8 s, 10/4/12, 8 m, 25/32/0 | Off-Beat: 25/0, 15 s, 14/4/16, 8 m, 0/0/90 | Sixteen: 45/0, 50 s, 20/100/20, 10 m, 110/105/0 |
| **Sanchalak** | Green Lamp: 15/0, 8 s, 10/4/12, 20 m, 0/45/12 | Red Lamp: 25/0, 15 s, 16/6/16, 18 m, 0/0/90 | Clear the Line: 45/0, 50 s, 26/10/20, 20 m, 0/170/45 |
| **Madhyastha** | Hear Me: 15/0, 8 s, 10/6/12, 12 m, 0/12/45 | Common Table: 25/0, 15 s, 16/8/14, 10 m, 0/92/0 | Cease: 45/0, 50 s, 34/10/24, 10 m, 0/40/175 |

- **Charge** is a second bar of 100,000. It returns 40 a tick, plus 3,000 for a light hit, 6,000 for a heavy hit or a skill that helps an ally, and 8,000 for a parry. Fighters pay more stamina and less charge.
- Added up, three skills are worth 16,900 to 18,300 a second for every class [C]. This is a **paper budget**. It counts damage and protection as equal and proves nothing about feel or real balance.
- A skill can be cancelled by a dodge only during recovery. Damage is spread over the active ticks when they are more than 20.
- Every skill obeys the combat rules already written: guard, parry, balance, weak points, one strike per opening.
- **The cooldowns are a budget, not a rhythm.** 8, 15 and 50 seconds say how often a skill may come round on average. Section 2.4b gives the first three classes their own ways to spend it, and no further class is written until those three feel different in play.
- Fourth skills use skill 2's budget (value 85,000 to 95,000, cooldown 15 s, charge 25,000).

### 2.4a Basic attacks

Every class has a basic attack of its own, with its own reach and rhythm. An archer looses arrows with the left mouse button; nobody swings a borrowed stick. It costs 9,000 stamina a stroke like the light chain in the combat plan, and one full chain returns 9,000 charge. Heavy strike, guard, dodge and parry exist for everybody.

The last column is a paper sum **[C]**: one climber at an even level against a three-phase boss, striking 35% of the time and using 70% of the cooldowns well.

| Class | Basic attack | Reach | Damage (thousands) / ticks for the full chain | Boss alone |
|---|---|---:|---:|---:|
| Bastukar | hammer ring, three swings | 2 m | 54 / 100 | 214 s |
| Ispatkar | two slow hot blows | 2 m | 56 / 104 | 181 s |
| Tanabana | needle shuttle out and back | 8 m | 48 / 94 | 202 s |
| Sluicewright | held jet in three pushes | 7 m | 48 / 94 | 193 s |
| Taritkar | throw a pin, throw a pin, spark | 10 m | 48 / 96 | 186 s |
| Splintwright | piston punch, left, right, press | 2 m | 53 / 98 | 217 s |
| Gatikar | lance thrusts that speed up | 3 m | 53 / 98 | 179 s |
| Lathi Hand | low sweep, high sweep, butt | 3 m | 51 / 95 | 182 s |
| Dhalbahak | baton, baton, shield edge | 2 m | 53 / 98 | 210 s |
| Kushtigir | palm, elbow, shoulder | 1 m | 50 / 90 | 186 s |
| Ribbonblade | unbroken figure of eight | 4 m | 49 / 94 | 176 s |
| Pulsekeeper | glove tap on the beat, third beat rings | 6 m | 50 / 95 | 225 s |
| Bheshajbid | sling pellets, third bursts | 9 m | 48 / 95 | 210 s |
| Krishibid | thorn throw, staff plant | 8 m | 48 / 95 | 219 s |
| Tirandaz | draw and loose; full draw hits harder | 30 m | 47 / 94 | 188 s |
| Nakshabid | brass pins that fall where you point | 12 m | 47 / 94 | 206 s |
| Roofrunner | fast batons, five touches | 1 m | 50 / 88 | 173 s |
| Ganitbid | counting rods, each half as late | 14 m | 47 / 94 | 196 s |
| Rasayanbid | small flasks in an arc | 11 m | 48 / 96 | 191 s |
| Meghbid | gust, gust, crack | 12 m | 47 / 94 | 197 s |
| Alokbid | lens beam that sharpens while held | 18 m | 47 / 95 | 199 s |
| Taalkar | drum strokes; on the beat they carry | 7 m | 49 / 96 | 211 s |
| Sanchalak | lamp flash, baton point | 10 m | 48 / 95 | 232 s |
| Madhyastha | staff knock that travels along the floor | 6 m | 49 / 96 | 230 s |

Four rules make this work, and `ENDLESS_TOWER.md` section 5.1 uses the same ones:

1. **Returned force.** A healer or protector alone must still win. A protection or control skill used on yourself or on a foe loads your next basic strikes with **60% of its worth** as damage. Used on an ally it loads nothing: the ally has the benefit. So Pulsekeeper alone hits with everything the glove has heard, and in a team keeps people standing.
2. **A boss cannot be frozen.** Stopping effects do not stop a boss. They fill its balance bar. When the bar is full, the boss staggers for 60 ticks and then cannot be stopped for 500 ticks. That is at most 10.7% of a fight, for any team [C]. Attacks that may be interrupted are marked in the boss's data.
3. **Boss bulk counts skills.** Bosses take 80 thousandths of raw damage once classes exist. The first test build has no classes and uses 150.
4. **The limits:** every class alone between 150 and 300 seconds, and the slowest at most 1.6 times the quickest. Today's paper: 173 to 232 seconds, 1.34 times [C]. The script fails if a change breaks this.
5. **Long reach is paid for in time, not in safety.** The table gives every class the same 35% of striking time. Really a class that stands far off strikes more often. With 30% at one or two metres and 45% from ten metres on, the times run from 167 s (Tirandaz) to 235 s (Splintwright), 1.40 times, still inside the limits [C]. The shares are guesses. So the tests of SP-6a, SP-13 and ET-5 measure two things more for each class: **how much of the fight it really strikes, and how much damage it takes.** A far class that takes less than two thirds of what a close one takes gets a boss move that reaches it, not less damage.

### 2.4b Three first classes that must not feel alike

| | Taritkar | Lathi Hand | Pulsekeeper |
|---|---|---|---|
| **What you think about** | Where | When and how far | Whom, and on which beat |
| **How it spends its budget** | **Pins.** Carries four. Throwing one is the basic attack. Earth Fault has no cooldown; it needs two standing pins and spends one. A pin returns every four seconds, or when you walk over it | **Measure.** Three stances, low, middle and high, follow from the last blow. Long Arc comes out faster from low, Twirl Guard from high. Holding the edge of your reach fills Hundred Steps, not a clock | **Beat.** The glove hears a steady pulse of 45 ticks. A tap on it is stronger, the third in a row rings. Healing is loaded in the glove and let go to an ally, or into a foe as returned force |
| **Danger** | Weak when its pins are broken or left behind | Weak when somebody gets inside the staff | Weak when hurried off the beat |
| **Same boss, Firemouth** | Rings the pillar with pins, lets it charge in, lights them all | Baits the charge from three metres, steps off, strikes the vent | Reads the furnace's own pulse, steps between beats, stops its breath |

**Gate for the other 21:** five people play all three against the same floor and describe, without being asked, three different ways of fighting. If they do not, the budget rhythm changes before anything else is written.

The beat of Pulsekeeper and Taalkar is shown, heard and felt through the pad, and a setting widens it.

### 2.5 Dimension points and signals

Each level gives **36 points fixed by the class and 12 placed by the player**. The fixed split is between 4 and 8 for each dimension. Signals are the thirteen readings that `Awakening.h` already computes; they decide what is offered (section 3).

| Class | Tattvas | Out | Pre | Ran | Dur | Per | Coo | Signals (sum 10) |
|---|---|---|---|---|---|---|---|---|
| Bastukar | Prithvi, Akasha | 6 | 6 | 4 | 8 | 5 | 7 | craft 4, study 2, order 1, steadfastness 3 |
| Ispatkar | Agni, Prithvi | 8 | 6 | 4 | 6 | 4 | 8 | craft 4, bodywork 3, resolve 1, resourcefulness 2 |
| Tanabana | Vayu, Akasha | 5 | 7 | 7 | 4 | 6 | 7 | making 5, craft 1, senses 1, resourcefulness 3 |
| Sluicewright | Jala, Prithvi | 7 | 5 | 7 | 6 | 4 | 7 | craft 3, order 4, bodywork 1, steadfastness 2 |
| Taritkar | Vayu, Agni | 8 | 6 | 6 | 4 | 6 | 6 | study 3, craft 2, senses 2, attentiveness 3 |
| Splintwright | Jala, Prithvi | 4 | 8 | 4 | 7 | 6 | 7 | craft 3, study 2, people 2, care 3 |
| Gatikar | Vayu, Prithvi | 7 | 5 | 6 | 6 | 4 | 8 | craft 3, bodywork 2, order 3, resourcefulness 2 |
| Lathi Hand | Vayu, Prithvi | 7 | 7 | 6 | 6 | 5 | 5 | bodywork 3, resolve 4, restraint 3 |
| Dhalbahak | Prithvi, Jala | 5 | 4 | 4 | 8 | 7 | 8 | bodywork 2, resolve 2, people 2, steadfastness 4 |
| Kushtigir | Prithvi, Vayu | 8 | 6 | 4 | 7 | 5 | 6 | bodywork 6, resolve 2, restraint 2 |
| Ribbonblade | Vayu, Agni | 8 | 7 | 7 | 4 | 5 | 5 | bodywork 4, making 2, senses 2, attentiveness 2 |
| Pulsekeeper | Jala, Akasha | 4 | 8 | 5 | 6 | 8 | 5 | study 3, people 2, senses 2, care 3 |
| Bheshajbid | Jala, Agni | 6 | 7 | 6 | 6 | 6 | 5 | study 5, order 2, craft 1, attentiveness 2 |
| Krishibid | Prithvi, Jala | 5 | 5 | 7 | 8 | 5 | 6 | order 3, resolve 3, senses 1, care 3 |
| Tirandaz | Vayu, Akasha | 7 | 8 | 8 | 4 | 5 | 4 | senses 5, bodywork 2, restraint 3 |
| Nakshabid | Akasha, Prithvi | 4 | 7 | 6 | 5 | 8 | 6 | senses 3, study 2, order 2, attentiveness 3 |
| Roofrunner | Vayu, Agni | 7 | 6 | 6 | 6 | 6 | 5 | bodywork 4, senses 2, making 1, resourcefulness 3 |
| Ganitbid | Akasha, Agni | 7 | 8 | 6 | 4 | 7 | 4 | study 6, resolve 1, senses 1, attentiveness 2 |
| Rasayanbid | Agni, Jala | 8 | 6 | 6 | 6 | 5 | 5 | study 4, craft 2, making 1, resourcefulness 3 |
| Meghbid | Vayu, Jala | 7 | 4 | 8 | 7 | 5 | 5 | study 3, senses 3, making 1, restraint 3 |
| Alokbid | Agni, Akasha | 6 | 8 | 7 | 4 | 7 | 4 | study 3, making 4, attentiveness 3 |
| Taalkar | Vayu, Akasha | 5 | 6 | 5 | 6 | 6 | 8 | making 4, people 3, attentiveness 3 |
| Sanchalak | Akasha, Vayu | 4 | 6 | 7 | 6 | 6 | 7 | order 5, people 2, steadfastness 3 |
| Madhyastha | Jala, Akasha | 4 | 6 | 6 | 7 | 7 | 6 | people 5, order 1, care 2, restraint 2 |

### 2.6 Names: meaning, sound and first check

| Name | Script | Say it | Meaning | Note |
|---|---|---|---|---|
| Bastukar | বাস্তুকার | BAHS-too-kar | builder, civil engineer | ordinary Bengali word as far as I know; no belief about house direction is used |
| Ispatkar | ইস্পাতকার | ISS-paat-kar | steel + maker | coined; "ispat" is a common noun also found in company names |
| Tanabana | তানাবানা | TAH-nah BAH-nah | warp and weft | common phrase; chosen to avoid the weavers' caste names |
| Sluicewright, Splintwright | - | as written | maker of sluices, of splints | English compounds |
| Taritkar | তড়িৎকার | TOH-rit-kar | electricity + maker | coined |
| Gatikar | গতিকার | GOH-ti-kar | motion + maker | coined |
| Lathi Hand | - | LAH-thee | one who works with the staff | "Lathiyal" was rejected, see below |
| Dhalbahak | ঢালবাহক | DHAAL-bah-hok | shield bearer | plain compound |
| Kushtigir | কুস্তিগীর | koosh-ti-GEER | wrestler | plain word, from Persian |
| Ribbonblade | - | as written | flexible blade | English |
| Pulsekeeper | - | as written | one who watches the pulse | English |
| Bheshajbid | ভেষজবিদ | BHAY-shoj-bid | one who knows medicinal plants | plain compound |
| Krishibid | কৃষিবিদ | KRI-shi-bid | agricultural scientist | plain word |
| Tirandaz | তিরন্দাজ | tee-ron-DAAZ | archer | plain word, chosen instead of a word that is also a community name |
| Nakshabid | নকশাবিদ | NOK-sha-bid | one who knows maps and plans | coined |
| Roofrunner | - | as written | - | English |
| Ganitbid, Rasayanbid | গণিতবিদ, রসায়নবিদ | GO-nit-bid, ro-SHAH-yon-bid | mathematician, chemist | plain words |
| Meghbid, Alokbid | মেঘবিদ, আলোকবিদ | MEGH-bid, AH-lok-bid | cloud knower, light knower | coined |
| Taalkar | তালকার | TAAL-kar | rhythm + maker | coined |
| Sanchalak | সঞ্চালক | shon-CHAH-lok | conductor, one who runs things | plain word, also used for a TV host |
| Madhyastha | মধ্যস্থ | MOD-dhos-tho | mediator | plain word |

**What was checked on 29 December 2026:** a few web searches and general knowledge, not a clearance.
- The searches found no game class called Ribbonblade, Sluicewright, Splintwright or Roofrunner, and no page at all for Dhalbahak, Taalkar, Taritkar, Ispatkar or Meghbid. The other names were not searched against games.
- **"Lathiyal" was rejected.** It was the word for landlords' hired stick fighters, and today it can mean a hired thug ([Banglapedia](https://en.banglapedia.org/index.php/Lathial), [COVE](https://editions.covecollective.org/content/lathiyals)).
- **Names ending in "-kar" need a human check.** Several craft community names in the region have that ending. None of ours was found as one, but the search was weak. For the same reason a map class first called "Nakshakar" became Nakshabid.
- Rejected as community or caste names: the usual words for weaver, smith, bronze worker, boatman, archer and acrobat.
- **Before any dialogue, art or voice uses a name,** one proper search covers classes, monsters, bosses, the transport operators and the story words together (order SP-0 in `STORY_POWERS_ORDERS.md`).
- Spelling, sound and tone of all names need a Bengali and a Hindi reader before release, together with the legal checks of [NAMING.md](NAMING.md).

### 2.7 Classes earned by a deed

**Later work: none of these is built before the 24 stand.** Earned by deeds, never bought, never drawn by chance. They have the same 36 + 12 points and the same skill budget. They are different, not stronger. A deed counts whenever it happens, and the offer never expires. In the game they are simply called by their names; there is no "rare" or "hidden" label.

**"At your height"** below means a first clear, or a floor made for no more than two levels below you. So nobody finishes a deed by going back to the first floors.

| Class | ID | Deed | What it does |
|---|---|---|---|
| **Setukar** (SHAY-too-kar, bridge-maker) | `class.deed.setukar` | Settle a quarrel between two groups **and** build something both use | Bridges of light between allies; what one is given, both have |
| **Stepwell Warden** | `class.deed.stepwell_warden` | Clear ten Tower floors in a row at your height with nobody in the party falling | Rings of steps sink or rise around the party; safety deepens with each ring |
| **Night Signal** | `class.deed.night_signal` | Ten night shifts in a control room, clinic or depot, without leaving early | Strong when few are left standing; lamps that remember where allies were |
| **Kilnwalker** | `class.deed.kilnwalker` | Clear a heat floor at your height without protection from heat, and finish a master forge order | Walks through fire and carries it to the enemy |
| **Monsoon Runner** | `class.deed.monsoon_runner` | Bring medicine or people through on three flood days | Speed on water, carrying others, lightning at the heels |
| **Open Hand** | `class.deed.open_hand` | Still ten Tower bosses at your height, breaking none of them | Turns the enemy's own force back; never needs a weapon |
| **Chhayamiti** (CHHAH-yah-mi-ti, shadow measure) | `class.deed.chhayamiti` | Measure one place's shadow at noon on four dates spread over a year | Fights with shadows cast by a sun only you control |
| **Second Morning** | `class.deed.second_morning` | Lose to the same boss at your height three times, pay the full price each time, then beat it | Rises once in each fight, stronger |
| **Hundred Trades** | `class.deed.hundred_trades` | Reach full mastery in five classes (section 3.5: twenty blocks of real work in each) | Two borrowed signature skills, changed at each landing |
| **Unwritten** | `class.deed.unwritten` | Reach level 40 without ever choosing a class | Builds its own three skills from parts |

The last four are not listed in the window; places and people hint at them. The others are rumours in the world: people name the deed in talk, news and old records. No deed needs a purchase, harm to a person, or ruining your own health.

## 3. How the class is decided

### 3.1 Four voices

| Voice | Where it comes from | Share |
|---|---|---|
| **The life lived** | the eight latent signals: study, craft, bodywork, people, order, making, resolve, senses | 80% together with the next row; each class has its own mix |
| **How you acted** | the five conduct signals: care, steadfastness, restraint, resourcefulness, attentiveness. **The school year and the tutorial dungeon each give an equal, bounded share [O, 9 December 2026].** If only one was seen, it speaks alone | see above |
| **The practice hall at school** | counts as learning in the same eight signals, under the same daily and weekly limits as any activity, so more hours never buy a better offer. It writes no conduct. The weapon or tool used most becomes the look of the first tool. In a **Borrowed Hour** (`STORY_AND_AWAKENING.md` section 3.10) students try a lent class, so the wish is an informed one | see above |
| **Tattva affinity** | the distribution `ResolveAwakening` already gives | 20% |
| **The person's own wish** | written down on the evening of 9 June 2044: one class, or "I do not know", which is a full answer | does not change the score. **It is always on the table** |

### 3.2 The rule

For each class, all in whole numbers from 0 to 1000:

```
seen    = the signals that were really observed        (all thirteen, or eight without conduct)
total   = sum(classSignal[s])            over seen
reading = sum(classSignal[s] * signal[s]) / total     over seen
mean    = sum(signal[s]) / count         over seen
shape   = clamp(500 + (reading - mean) * spread / 1000, 0, 1000)     (500 when total is 0)
tattva  = min(1000, (2 * affinity%[first] + affinity%[second]) * 10)
fit     = shape * 80 / 100 + tattva * 20 / 100
```

- **`shape` asks what stands out in this life, not how good the life was.** A tired student with a hard year is offered as much as a prize pupil. `spread` is a fixed table, `round(1200 * total / sqrt(sum of squared weights over seen))`, so that broad and narrow classes have an equal chance.
- **The offer:** the two best fits, the best fit from another family, and the wish. That is three cards, or four when the wish is not among them.
- Below the cards, "See all 24 classes" opens the complete list, and any may be taken.
- Ties use the existing keyed draw from the world seed. Reloading gives the same offer.
- Stream, household, money, religion, language, sex and appearance are not inputs (canon).
- **Missing evidence is never a weakness (canon).** A signal nobody observed is left out of the reading and of the mean. It is not a zero. A student absent on the day is offered classes from the life they lived.

**Checked [C]:** over 200 invented lives, the wish and at least two families were always offered. All 24 classes came first for somebody. Over 5,000 lives each class came first between 2.3% and 6.8% of the time; 4.2% would be exactly even. Four special groups of 5,000 lives each, with the limit that no class may come first for fewer than 1% or more than 12% [C]:

| Group | Rarest class | Most common class |
|---|---:|---:|
| Absent on the day, no conduct seen at all | 1.8% | 8.2% |
| Quiet lives, low readings | 2.4% | 7.2% |
| Busy lives, high readings everywhere | 2.3% | 7.1% |
| Conduct from the school year only | 1.7% | 6.6% |

The lives are invented by the script and are not measured players. **The same check must be repeated with the real `ResolveAwakening`** on rich, poor, care-home, absent and quiet lives before the offer goes into the game (order SP-5).

### 3.3 No useless result

| Fit band | Shown as | One-time head start |
|---|---|---|
| 600 and more | **Close to your life** | Signature skill 1 starts at rank 3 |
| 450 to 599 | **Within reach** | Signature skill 1 starts at rank 2 |
| below 450 | **New ground** | Rank 1, and 10% more experience until level 10 |

That is the whole effect of fit. In the ten days before the examination everybody can train all three signature skills to rank 3 (`STORY_AND_AWAKENING.md` 2.5). Ranks earned there cost no skill points and stay. So a close fit saves two evenings and buys no marks.

**The first act.** At the reveal every class does one small, harmless thing at once: Bastukar steadies a rocking bench, Ispatkar straightens a bent key, Tanabana makes a thread stand up, Sluicewright stops a dripping tap, Taritkar lights a dead lamp, Splintwright eases a stiff wrist, Gatikar spins a still wheel, Lathi Hand catches a falling pole, Dhalbahak holds a slammed door, Kushtigir lifts a full steel desk, Ribbonblade writes a name in the air with a paper strip, Pulsekeeper hears the heart of the person beside them, Bheshajbid names a leaf by its smell, Krishibid wakes a dry seed, Tirandaz throws a cap onto a far hook, Nakshabid points north with closed eyes, Roofrunner lands without a sound, Ganitbid knows where a rolling ball will stop, Rasayanbid turns tea clear and back, Meghbid moves the curtain, Alokbid bends a sunbeam round a corner, Taalkar brings forty tapping feet into one beat, Sanchalak clears a crowded door with one hand, Madhyastha makes a loud room easy to talk in.

Fit never touches a ceiling. Each card says in one sentence what in the player's life led to it, using the causes the awakening already records.

A person who **does not choose** stays "Class open". They keep their ability, their levels and basic strikes, and may choose on any later day. A student absent on the day chooses at the make-up session.

### 3.4 The ability stays

The one ability the awakening grants today (Steady Hold, Fine Heat and the other thirteen) remains, with its ID and words. It is shown as **First Gift**: a small personal knack beside the class, useful in daily life and now and then in the Tower. Old saves lose nothing.

### 3.5 Changing class

**Your level is yours.** A new class starts at your full level and strength. What has to be learned again is its handling, called **mastery**, in ten steps.

| | Rule |
|---|---|
| **Trial** | Change freely until level 5, or until seven days after your year's examination day (27 June 2044), whichever comes later. Climbing in the ten days therefore never uses up the trial |
| **Turning** | Later, at a Tower landing or a National Gate Authority office: two hours, no fee, at most once in 30 days |
| **New class** | Same level, same strength, new skills. Its sheet has all the points of your level at once |
| **Mastery** | One step for every two two-hour blocks, spent on Tower floors at your height (repeats count for mastery, never for experience) or in assessed work of that class. Skill ranks cannot pass the step reached, and the roads you have already opened come back at steps 2, 4, 6, 8 and 10 |
| **How long** | 20 blocks: about 2 weeks for somebody who climbs or works all week, 4 weeks at half that [C] |
| **First class** | Never waits for mastery. Only the level counts |
| **Old class** | Sleeps with its mastery, ranks and roads. Turning back costs nothing to relearn |
| **Grade and practice** | Belong to the person and never fall by turning |
| **Second calling** | Later work. From grade C, one sleeping class with full mastery lends its passive and one signature skill at 70% |
| **Roads and points** | Free to rearrange at any landing or at home, not during a floor |

So a wrong choice costs some evenings, never a life. *(The first draft started a new class at 60% of the level. First clears are paid only once, so that would have cost about 17 to 36 weeks of work. The check found it, and the rule above replaced it.)* **[?] 2**

## 4. Stats, levels and grades

### 4.1 Four layers

| Layer | Contents | Grows through | Limit |
|---|---|---|---|
| **Life** (canon) | six attributes 10 to 100: Body, Agility, Intelligence, Perception, Willpower, Charisma; ten skills | ordinary life | as today |
| **Practice** (canon) | six power dimensions, trained rating 0 to 1000 | training | daily and weekly ceilings as today |
| **Level** (new) | one level for each person, kept through every change of class and also with "Class open". **Lost in part by a defeat in the Tower [O]** | Tower, assessed works, commissions | none |
| **Class sheet** (new) | mastery, skill ranks, dimension points, roads | the level, and use of that class | mastery ends at ten steps |
| **Grade** (canon) | F to S, ten stages | rating **and** an assessment | S is the top grade; the level goes on |

**Rating of a dimension = practised rating + class points.** Practice and class points are stored apart, so the present code stays right for the first and old saves keep their numbers.

### 4.2 What decides a fight

**One rule of strength: your level against the floor's level.** The table and its limit for each place stand in `ENDLESS_TOWER.md` section 3.5 **and nowhere else**: up to eight times in the Tower, three times in Gates and the Deep Realm, equal power on the Open Floor and in sport. Five levels ahead, you hit twice as hard and take half. Floors far below fall in seconds, and nothing needs ever longer bars. Resolve and stamina stay near 100,000 at every height.

**The six dimensions decide how you fight, not how strong you are.** What counts is the share of each one in your own sheet:

`share(d) = clamp(6000 * rating(d) / sum of all six, 700, 1300)`, in thousandths; 1000 is an even share. Below, `s = share - 1000`, so between -300 and +300.

| Dimension | Effect |
|---|---|
| **Output** | damage x (1000 + s / 2) |
| **Precision** | weak-point damage x (1000 + s) |
| **Range** | skill reach and area x (1000 + s / 2) |
| **Duration** | Resolve x (1000 + s / 2); protection given and lasting effects x (1000 + s / 2) |
| **Perception** | weak points stay open s / 30 ticks longer or shorter; parry window s / 100 ticks |
| **Coordination** | cooldowns x (1000 - s / 3); bonuses given to allies x (1000 + s / 2) |

- So placing twelve points a level is a real choice of style with no wrong answer: what one dimension gains, the others give up. With free points placed evenly, the classes' own shares run from 0.72 to 1.28 [C].
- **The full ratings are not wasted.** They decide the grade, the letter on the licence and what the public sees.
- **Life counts.** Each skill names one attribute, which adds up to 10%: `(attribute - 10) * 100 / 90` thousandths.
- **Tattva affinity changes cost, never strength:** charge cost x (1000 - 4 x affinity%), at most 20% off. Canon says affinity changes the method and never the ceiling.
- Whole numbers only, 64-bit in between, rounded down once at the end.
- **In the entrance examination full class powers count [O],** with everybody at level 1. See 4.2a.
- **Training in the ten days between awakening and examination gives no experience to anybody.** People learn to use what they have. **The Tower is open from the awakening on [O, 2027-01-01]** and pays experience as always. The owner's fair chance is kept in another way: everything the Tower gives sleeps in the examination (4.2a).

### 4.2a The class in the entrance examination

**[O]** Full class powers count. The whole rule stands in `STORY_AND_AWAKENING.md` section 2.6a. What a class designer has to know:

- **What sits:** basic attack, passive, three signature skills at the rank trained in the hall, 1 to 3, First Gift, the plain first tool. No level, no points, no ranks bought with points, no own gear, no fit, no roads or techniques. *(Head's reading since 2027-01-01, because some candidates will have climbed.)* **For the code:** the sheet already keeps hall ranks marked as free, so the examination reads only those, and the rest of the sheet is never changed.
- **Force, shelter and hold count the same.** They are the three number columns of section 2.4: damage, protection, control. *Returned force* (2.4a) is only for fights against a boss; in the examination a healer's shelter counts as shelter.
- **Enough is enough.** A task needs 240,000 of useful work in 45 seconds. With four openings in ten used, the 24 classes do 451,000 (Tirandaz) to 490,000 (Gatikar) [C]. More gives no more marks. **This shows only that there is room for everybody.** It says nothing about whether two classes earn the same, because it counts every kind of work alike. Only the bots can show that.
- **The limit:** at equal play the best and the worst class lie within **1.5% of the score**, each class reaches the top score on at least two of three routes a floor, and without a blow. **Those two are named to the candidate before the floor starts;** on the third a class may lose up to 5%. Bots of five levels of play prove it, 1,000 whole examinations for each class and level, before anybody may sit with that class.
- **Every class needs an answer to all three kinds of task.** On paper: Tirandaz shelters by pinning a rope line and holding the danger away; Pulsekeeper uses force by breaking a rhythm; Dhalbahak holds by standing where nobody can pass. A class that can only do one kind well fails the bot test and is changed, not the test.
- **A change to a skill's numbers after release runs the examination test again** as well as the boss test.

### 4.3 Experience

In the story a level is **one more turn in the strand** that ties you to your world, laid by the weight the Tower puts on you. A fall pulls out the newest turns; they are laid again more quickly, because the fibre remembers. The numbers need no story:

| | Formula |
|---|---|
| Needed from level L to L + 1 | `150 + 46 L` |
| Level a Tower floor is made for, `par(n)` | floors 1 to 10: `n`. Floors 11 to 20: `2n - 10`. **Floor 21 and up: `2n`**, so 42 at the Wall and 200 at floor 100 |
| The yardstick of a floor's pay, `D(n)`: about what lies between this floor and the next | `150 + 46 par(n)`, once on floors 1 to 10, twice from floor 11. A round sum for setting pay, not the exact need |
| First clear of a floor's boss, each person | 50% of `D(n)`; 40% from floor 21. A tier boss (every tenth floor) pays twice, **the Wall three times** |
| First clear of a side way, each person | 20%, 17% or 14% of `D(n)` on floors 1 to 10, 11 to 20 and 21, where there are 3, 5 and 6 of them. **From floor 22: two, each 70%** |
| First try on a floor no human has beaten | one scouting visit, which pays nothing (`ENDLESS_TOWER.md` 3.6) |
| More than four people | They share what four would get (`ENDLESS_TOWER.md` 2.3) |
| Mastery mark | a tenth of the boss, once |
| Floor above your level | +5% for each level, at most +50% |
| Floor below your level | full pay for the first level below, then -10% for each level, at least 10% remains |
| Repeating a cleared floor or way | nothing |
| **Defeat in the Tower [O]** | nothing gained; levels lost by the table in `ENDLESS_TOWER.md` 2.4, and all progress inside the present level. The third fall in a row takes no level, if the two before it did |
| **While below your highest level** | one cleared floor or way, made for at most ten levels below you, or four assessed work blocks, give **one lost level back**. A way or floor new to you also pays its experience. Work pays experience again at your highest level |
| Bonus for a floor above your level | reckoned from your highest level, so falling never pays |
| Assessed work, two hours | `10 + 3 L / 2`, at most eight a week, **up to twenty levels, ten floors, behind the world's height** and always up to level 30. The world's height is the floor that five nations hold (`ENDLESS_TOWER.md` 3.8). Winning lost levels back is not held by it |

**Experience is paid for the floor, equally to everybody in the party who took part.** Nothing is paid for a kill. A healer who kept people standing, a mediator who ended a fight and an engineer who opened the way get the same as the one who struck last. Farming weak monsters pays nothing.

| Floor | Made for level | Boss pays | Each side way | All of it together | Yardstick `D(n)` | Exactly needed to the next floor's level |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 98 | 39 | 215 | 196 | 196 |
| 10 | 10 | 610 | 122 | 976 | 610 | **1,266** |
| 15 | 20 | 1,070 | 363 | 2,885 | 2,140 | 2,186 |
| 20 | 30 | 3,060 | 520 | 5,660 | 3,060 | **21,396**, the Wall |
| **21** | 42 | 4,995 | 582 | 8,487 | 4,164 | 4,210 |
| 25 | 50 | 1,960 | 3,430 | 8,820 | 4,900 | 4,946 |
| 30 | 60 | 4,656 | 4,074 | 12,804 | 5,820 | 5,866 |
| 50 | 100 | 7,600 | 6,650 | 20,900 | 9,500 | 9,546 |
| 100 | 200 | 14,960 | 13,090 | 41,140 | 18,700 | 18,746 |

| Level | Needed for the next | Rating from class points at even play |
|---:|---:|---:|
| 1 | 196 | 60 |
| 10 | 610 | 141 |
| 25 | 1,300 | 276 |
| 50 | 2,450 | 501 |
| 100 | 4,750 | 951 |
| 300 | 13,950 | 2,751 |

All [C]. The model climbs by the exact need, level by level. Up to floor 20 an ordinary floor walked in full pays 1.1 to 1.35 times the yardstick; floor 10 pays about three quarters of the step to 11, and nothing pays for the step to the Wall. From floor 22 on the boss and one side way pay 1.1 times, both ways 1.8 times. **So careful climbers stand level with each new boss and nobody runs far ahead for nothing.** The strength of a climber is felt behind them, not in front: five floors down, a boss that took four minutes falls in one. Only at the Wall is every climber too weak at first, by about ten levels. The class split alone moves the rating by 6% between classes at level 10 and 10% at level 100.

### 4.4 Grades and stages

The thresholds, the average of the four best dimensions, the minimum for every dimension and the ten stages stay **exactly** as in `AwakenedProgression.cpp`.

| Grade | Rating | Every dimension at least | Tower route: this boss floor, witnessed | Work route: assessed two-hour blocks first | Work route: then this, in your own field |
|---|---:|---:|---:|---:|---|
| E | 150 | 60 | 10 | 20 | a supervised work |
| D | 300 | 120 | 20 | 160 | a commission of your own |
| C | 450 | 180 | 25 | 440 | three kinds of work |
| B | 600 | 250 | 30 | 960 | leading an audited project |
| A | 750 | 330 | 40 | 1,760 | three hazard or work families |
| S | 900 | 420 | 50 | 2,800 | a great work, judged internationally |

**The licence to enter the Tower and the Gates comes with the awakening, for everybody [O].** This table is about the letter on it. Both routes also ask for the withdrawal and rescue test of the National Gate Authority, because a letter above F is about other people's safety. Both also need 20 hours of practice or Tower time before E. The boss floors are those of `ENDLESS_TOWER.md` section 3.6.

**The work route now asks for about twice as many blocks at the top.** Climbing became slower, and with the old numbers a workshop would have given the letter S before the Tower did. **Assessed Gate service counts as work.** That is how the members of the national crews hold A and S today although no human being has beaten floor 25.

**Either route gives the same letter, and the certificate says in which field:** "S, structures" or "S, field operations". This matters, because the same letter can stand for very different strength: in the model a climber reaches S at about level 103, and a person outside the Tower at about level 86, most of it only after the world's height has risen [C]. **Leading or fighting in a Gate asks for the field letter and for a level** (`ENDLESS_TOWER.md` section 9.6). Nobody is sent to die for a letter, and nobody's letter is worth less.

**A lost level never takes a letter away.** The certificate says what was once shown. But fighting or leading in a Gate also asks for a level, and that is read on the day. A climber who has just fallen may have to wait.

Grade S is competence, not fame (canon). Above it the public number is the **level**: "S, level 143".

### 4.5 The check over 200 lives

`python Tools/Classes/class_growth_check.py`. Weeks of game time from awakening to each grade; 10%, **50%**, 90% of 200 random lives [C]:

| Way of living | E | D | C | B | A | S | After 14 years |
|---|---|---|---|---|---|---|---|
| **All in:** eight two-hour blocks in the Tower, two of work | 6 **7** 8 | 25 **32** 43 | 49 **62** 88 | 56 **70** 96 | 70 **84** 115 | 83 **98** 131 | level 346, floor 173 |
| **Mixed:** four and four | 5 **7** 8 | 35 **37** 39 | 73 **89** 99 | 84 **102** 128 | 104 **122** 153 | 121 **144** 178 | level 286, floor 142 |
| **Never enters the Tower:** eight blocks of work | 9 **10** 11 | 25 **26** 27 | 55 **55** 56 | 120 **120** 121 | 220 **220** 221 | 350 **350** 351 | level 201 |
| **Old rules:** training only | 17 **19** 20 | 49 **51** 53 | 92 **94** 96 | 151 **153** 155 | 244 **247** 249 | 383 **387** 391 | level 1 |

- The two climbing rows are **average climbers** in a crew of four, with every ban, lost level and dropped piece counted. Careful and reckless ones, real hours, and the times to floors 5, 10, 21, 50 and 100 stand in `ENDLESS_TOWER.md` 2.4 and 3.7. Careful climbers need 90 and 136 weeks to S, reckless ones 304 and 218: all in, recklessness costs the most.
- **Two quicker and two slower versions were tried before this one.** The owner's record sets the Wall; his wish that the realms are part of the game sets the pace above it (`ENDLESS_TOWER.md` 11.1).
- **The Tower is still the way of massive gain, as the owner asked:** level 225 after five years all in, against 76 by work alone. Each tier from the Wall on makes a climber sixteen times as strong.
- **The third row leans on a guess:** that five nations have beaten the Wall in about September 2045 and that work may then follow ten floors behind them, whether the player climbs or not.
- **Falls count in full.** A lost visit costs its hours, then the ban, the levels and the gear. A floor more than ten levels above a climber cannot be won at all.
- **Repeats only after a fall:** the simulated climbers went back to old floors only to win lost levels back.
- **Weak players too:** a separate run of 200 lives gave a mixed climber who wins 45 of 100 even fights. They reach floor 14 in one year, 50 in about five and 100 in not quite ten, and wait at most 153 weeks for a new floor. The number that tells whether this is fun is not in the model.
- S is therefore **reachable for everybody who keeps at it for years, and rare on the first day**. Real players stop, and the model holds nobody back at the assessments beyond an 85% chance to pass. **[?] 3**
- **Equal worth is not equal level.** A person outside the Tower levels more slowly and reaches the same grades and class skills, and full standing in money, rankings, story and endings. The ten paths keep their equal tenth of the Country Level (canon).
- **These are paper estimates.** They are to be thrown away and measured again as soon as floor 1 has been played by people.
- What the model leaves out: school weeks, injuries, stories, the exact floors, player skill beyond one number, learning in the Echo Room, team mates, the bonus of good gear (only its loss is counted), and boredom. Times are for tuning, not promises.

### 4.6 Skill points, techniques and great steps

- One skill point for each level. Ranks 2 to 5 cost one point each, 6 to 10 two each. Rank 10 is the top.
- A rank adds 2% to the skill's effect, 18% at rank 10, so that levels stay the measure of strength. Ranks 3, 5, 7 and 10 also open something you can see: a wider arc, a second pier, a longer line.
- Five skills and a passive at rank 10 take 84 points, about level 85. Later points go to the skills of the road not taken. Every class sheet has the full points of your level.
- "Suggest for me" places both kinds of points sensibly.
- **What each floor boss gives is one table, `ENDLESS_TOWER.md` section 3.6.** In short: a technique on floors 1, 4 and 7, then on the fifth floor of every later tier, twelve by floor 100. The tier boss always gives a road or a great step, and so does the Wall. Every side way gives something small.
- **Techniques** are real moves or real changes to one: a pull, a dash, a counter, a second weapon mode, a small turret. Each offer is one of three. A skill holds two, exchanged freely at a landing.
- **How many must be written.** Twelve offers of three need 14 techniques that a class can use: 6 for everybody, 4 for its family and 4 of its own. That is **30 for the first three classes, 54 for six and 126 for all 24.** The first draft's shared pool of 60 would have run dry after about seven floors. After the pool is used up, the fifth floor offers a second step of a technique already held.
- **Guest techniques, above floor 100.** Each of the thirteen other realms can teach one technique, when its trust in the player is complete (`FOURTEEN_REALMS.md` 4.6). They stand outside the 14 above, take one of the two places a skill has, and never replace a class. A person who reaches that trust at a table, a stove or a workbench is taught as well. The other realms' own class styles are theirs: the player cannot choose them as a class.
- **Great steps** make one skill larger in scale: from one foe, to a ring, to a wall, to a whole wave. The size grows, not the damage in the table. People on the work route take the same roads by level (section 2.3) and the same great steps through great works.

### 4.7 Equipment

| Slot | Examples | Raises |
|---|---|---|
| Main tool | hammer, staff, bow, lens ring | gear level, look of the skills |
| Second tool | shield, drones, pins, pump | one skill's shape |
| Coat | work jacket, padded coat, rain shell | gear level, protection from floor weather |
| Boots | grip soles, spring soles | dodge cost, footing |
| Two fittings | valve, spindle, lens, spring, gear | one small rule change each |
| Field kit | three kinds of supplies | use in a floor |

**The first tool.** On Awakening Day everybody gets the plain first tool of their class, grade F. It can never drop, be sold or be taken, and the examination lends its twin. It is why a climber who lost everything can still fight.

- Gear has a grade F to S and a finish 0 to 10. **It counts as up to two extra levels** in the Tower, in Gates and in the Deep Realm, always inside the limit for that place, and nowhere else: not in the examination, on the Open Floor or in sport. One at finish 5, two at finish 10, averaged over main tool and coat and rounded down. One grade too low for you gives one level less, never under zero.
- Gear works fully only up to one tier above the best floor you have cleared.
- **Sources:** boss floors, makers' commissions, shops up to one grade below the best of the floor you have cleared, and gifts. The best finishes come only from **makers**, player or not. So makers matter to every climber.
- **[O] Only a making talent can make or repair gear with stats, or make potions** (2027-01-01). Nobody can before the awakening at 18, or without such a class in use afterwards. Makers of gear: the seven Karigar classes, each in its own field, Alokbid for lenses, Rasayanbid for coatings and throwing flasks. **Makers of potions: Bheshajbid**, with herbs grown by a Krishibid. A maker works up to the grade they are certified for. Anyone of 18 may own a workshop that employs makers. The table, prices, the potions of the field kit and **AMRITO**, the ultimate potion, are in `MONEY_AND_ESSENCE.md` section 7 and nowhere else.
- **Field kit:** three vials or supplies, never two of the same. None in the examination, on the Open Floor or in sport.
- **No real money buys gear, levels, points, classes, charge or chances.** There are no random boxes. In-game money buys ordinary goods only, up to the limit above.
- Everyday clothes keep their look; gear looks can be hidden behind them. No sacred objects as gear.

### 4.7a When gear drops, and when levels do

**[O]** Equipment drops and levels are lost when a climber is defeated in the Tower. The table, what never drops and every way back stand in **`ENDLESS_TOWER.md` section 2.4 and nowhere else**. For the character sheet it means:

- **Points sleep, they are not deleted.** A lost level puts its 12 free points, its 36 class points and its skill point to sleep, last placed first. They wake in the same places when the level returns. The window shows them in grey with a small knot.
- **What was opened stays open:** roads, fourth skill, great steps, techniques, mastery, First Gift.
- **Gear that hangs in the Tower** is shown on the Equipment page with its floor and the day the net crew brings it down.
- **Makers matter more.** After every fall somebody needs a spare and a repaired finish. A climber who is also a maker can do both during the ban, and that work wins levels back.
- **Nothing else in the game takes levels or gear:** not the practice hall, the examination, the Open Floor, sport, work, or a Gate.

### 4.8 Which old limits give way

| Old rule | Where | Now |
|---|---|---|
| "A profile, never a class"; "not a class system" | `AWAKENED_GRADES.md` 1 and 7, `AWAKENING_AND_EXAM.md`, `AwakenedProgression.h` | **Gives way [O].** The profile stays underneath, the class is added |
| Growth only from practice, with weekly ceilings of 12 to 2 points | `AWAKENED_GRADES.md` 3, `Practise()` | **Gives way in part.** Ceilings stay for training. Class points stand outside them |
| Rating stops at 1,000 | `MaxRatingCentipoints` | Stays for practice. The sum with class points has no limit. In a fight the level table is used, so nothing overflows |
| A dimension stops 100 points above the next grade | `DimensionCeilingCentipoints` | Stays for practice only |
| "No kill experience" | `REALISM_AND_COMBAT_PLAN.md` 2 | **Kept in spirit:** pay for the floor and the part you took, not for the kill |
| Retake after 30 days | `AWAKENED_GRADES.md` 4 | 7 days for all grades |
| 20 supervised hours before E | same | Tower time on supervised floors counts |
| Field assessments for grades | same | A witnessed boss floor **or** an assessed work, plus the withdrawal and rescue test |
| Fades after 90 days without practice | same, 6 | Stays for practice. Class levels never fade with time. They can be lost by a defeat in the Tower **[O]** |
| The examination knows no class (first draft of this document) | here, 4.2 | **Gives way [O].** Full class powers count, level and own gear do not |
| Conduct read in the tutorial dungeon only | first draft of this document | Year and dungeon, equal bounded shares, as the owner decided on 9 December 2026 |
| Exactly one ability for life | `Awakening.h` | The first gift stays single. Class skills are added |
| Awakening at 16, in Class XI | many | 18, by the story document **[O]** |
| **Not touched:** awakening cannot be refused; no fight is forced; one examination sitting; grade never multiplies ordinary skills; social powers never take away consent; the player never dies for good; nothing paid | | |

## 5. Growing without fighting

1. **Works.** Each class has assessed works: a braced wall, a mended pump, a mapped tunnel, a settled dispute, a treated ward. A work uses the four interaction structures the game already has (explain, model, investigate, coordinate).
2. **In a team, without striking.** Every floor of the Tower is a fight; it has monsters and a boss, as the owner asked. But every floor counts any useful part: shielding, opening, healing, mapping, calming, carrying. A climber who strikes nobody while companions do is paid the same. Nobody has to enter the Tower at all, so no fight is ever forced.
3. **Everyday use.** A Sluicewright clears the flooded lane, a Taalkar leads a rehabilitation class. These are scenes, not chores for points.
4. **No class at all** is a complete life, with "Class open" in the window for ever if the player likes.

## 6. Status windows

### 6.1 What the world says they are

In the game people call it the **Parichay** (পরিচয়, POH-ri-choy, "introduction, who one is") or simply "my window".

This is what people in the game believe and teach. It is complete without any secret. The realms do not change it: the sense reads the player's own strand and nothing else.

After awakening, the body has a new sense for the five Tattvas in itself and close by. Raw, it feels like a hum with no words. On Awakening Day every student looks at the same printed **calibration page** while the sense wakes, and the mind learns to draw what it feels in that form. This is why everybody's window has the same layout, in the language they read best, and why the nation does it together. The Astra Research Institute designed the page; National Gate Authority instruments can print the same reading on paper; on Awakening Day everybody is handed such a slip.

So the window is **a skill of reading oneself**. It has no voice, will, plan or owner. It never gives quests, orders, punishments or prizes, and it knows only what the person's own senses and records could know. It knows your name because it is your own sense.

A blind person's window comes as speech or touch. The game offers the same: every page can be read aloud.

### 6.2 What each page shows

| Page | Contents |
|---|---|
| **Status** | name, class, level and experience, grade and stage, Resolve, stamina, charge, six dimensions with practised and class parts, free points, best Tower floor, whether the Tower is open to you or until when it is shut, levels to win back, and the plumb |
| **Class** | the class's words, passive, branches taken and to come, works, other classes, turning |
| **Skills** | signature skills, First Gift, ranks, costs, times, slots |
| **Equipment** | slots, comparison in plain words, looks, and what still hangs in the Tower and where |
| **Party** | members' shared cards, roles, range, agreements |
| **Life** | the six attributes and ten ordinary skills, in the same size and place of honour as the powers |
| **Record** | how the awakening was decided and why, works, floors, deeds, licences. **The board:** your nation's highest floor and our world's line among the fourteen. From the opening of floor 100, by autumn 2047, also standing with each realm in words, treaties with their dates, and guests |

### 6.3 Look

- **Idea:** a cloth-bound workshop ledger with a running stitch along the edge, after ordinary Bengali quilting stitch. Geometric stitches only, no sacred or copied motif.
- **The stitched edge is the level bar.** Experience is a thread that runs round the page. At a new level the thread closes, a knot is tied, and it starts again.
- **Each family has a stitch:** Karigar cross, Rakshi straight, Arogya chain, Pathik zigzag, Vidya dots, Sabha loops. Grade is a letter with its number of small tabs, F one to S seven.
- **Colours are those of `PWStyle` today:** background `#101A1D`, panel `#18262A`, raised `#223439`, line `#415359`, text ivory `#F4EEDF`, second text `#BBC8C7`, amber `#E9B568` for selection and thread, `#91C6AC` good, `#F19A8E` warning. The pale `#9CDCDD` is used only for the keyboard focus ring, as everywhere in the game.
- **Gate teal `#2FD1C4` and violet `#8A4FE0` never appear** in a window, class mark, skill effect or gear. Skill effects use the colours of real things: hot steel, water, dust, chalk, sparks, leaf, lamplight. This narrows the older line that allowed teal for "awakened effects".
- No glowing blue glass, no floating rows of capital letters, no robotic voice. Sound: cloth, a thread pulled, a soft knot. A closing note rises by one step for each grade.

### 6.4 In the world, in first person

- **Glance:** a tap shows a narrow page, 420 units wide, at the lower left, while the game goes on. It is drawn flat on the screen and is always readable. The player's hand rises as if holding a small book; that part is only decoration.
- **Full window:** a hold opens the complete page and **pauses the game**, like the phone. In a fight, only the glance opens, unless the pause menu is used.
- The page unrolls in 200 ms. With reduced motion it simply appears. It never covers the centre 40% of the screen in the glance form and never moves the camera.
- In third person the page is the same. Bystanders see only a person looking at an empty palm. At school this is a small joke and a small rudeness, like looking at a phone during talk.
- **Over a Tower being** a small label shows name, level and state only while it is looked at. Over people nothing is ever shown, whichever world they come from.

### 6.5 Privacy

| Who | Can see |
|---|---|
| Anyone | nothing. A window is inside its owner |
| Someone you show your **printed slip** to | the calibration slip from the hall instrument on Awakening Day: name, class, one line. It is yours to show, fold up or tear up |
| Someone you hand your **card** to | name, class, grade, and works you pick. You choose the fields each time and can take it back |
| Your party | card, Resolve, stamina, charge, distance. Ends with the party |
| Employer, school, landlord, police | only a licence and its grade, when the job legally needs one. Asking for more is against the law in this world |
| Public register | licences and public rankings (canon) |
| Nobody, ever | awakening causes, conduct, Tattva affinity, fit, failed assessments, classes tried |

No skill, however strong, reads another person's window. A person in the game can lie about their class; that is part of life.

### 6.6 Keys

| Action | Keyboard | Gamepad |
|---|---|---|
| Glance | `K`, tap | View, hold 0.4 s, first step |
| Full window | `K`, hold 0.4 s | keep holding to 0.8 s |
| Next, previous page | `E` / `Q`, or click the tab | RB / LB |
| Move, choose, back | arrows or WASD, Enter, Esc | D-pad or left stick, A, B |
| Compare or explain, place a point | `C`, `+` / `-` | X, D-pad right / left |
| Read aloud | `R` | Y |
| Skills 1 to 4 in a fight | `1` `2` `3` `4` | hold LB, then X, Y, A, B |
| First Gift | `F` | hold LB, then RB |

`K`, `F`, `R` and `1` to `4` are not in the present key table. A tap of View stays "Recent notices". LB and RB change meaning only inside a fight or a window; outside they keep zoom and target change. `Q` is lock-on in a fight and page change only in the window. All actions can be rebound; holds can be changed to presses.

### 6.7 Sizes

Text roles come from `PWStyle` and are not shrunk: page heading 30, section 22, body and controls 18, small text 15, never below 15. Text settings 100, 125 and 150%.

| | 1920x1080 | 853x480 |
|---|---|---|
| What it is | the normal desktop | what 1280x720 at 150% text leaves (the project's existing test size) |
| Window | 1728x972 centred | full screen, 16 margin |
| Tabs | along the top, words | a row of seven icons, with the word for the current one |
| Columns | three | one, scrolls |
| Top and foot bar | 64 and 72 | 48 and 48 |
| Row height | 44 | 40 |
| Always visible | tabs, name, class, level, foot bar | tabs, class and level, foot bar |
| Glance | 420 wide | 300 wide, four lines |

Changing size keeps the page, the scroll position and the focus. Nothing depends on hovering, on colour or on sound alone. Bengali and Hindi lines are taller; rows grow to fit.

### 6.8 Wireframes

Sample person, invented: Class Bastukar, level 24. Rating 259 is grade E, stage 8.

**Status, 1920x1080**

```
+--x--x--x--x--x--x--x--x--x--x--x--x--x--x--x--x--x--x--x--x--x--x-- - - - - - -   +
| [Status]  Class   Skills   Equipment   Party   Life   Record                      |
+--------------------------+------------------------------+-------------------------+
| ANANYA DE                | SIX DIMENSIONS               | TODAY                   |
| Bastukar                 |              practice  class | Resolve    115,000      |
| Karigar - structures     | Output       38 + 138 =  176 | Stamina    100,000      |
|                          | Precision    41 + 138 =  179 | Charge     100,000      |
| Level 24                 | Range        35 + 107 =  142 |                         |
| 760 of 1,254 to level 25 | Duration     49 + 244 =  293 | Rested. No injury.      |
|                          | Perception   44 + 125 =  169 |                         |
| Grade E, stage 8         | Coordination 50 + 340 =  390 | [!] 12 points to place  |
| Rating 259 of 300 for D  |                              |                         |
|                          |  shape of the six, drawn as  | Tower: best floor 16    |
| First Gift: Shoring      |  a six-sided outline         | open to you today       |
|                          |                              | D: +41, boss 20 or work |
+--------------------------+------------------------------+-------------------------+
| Enter Place points    C Explain a number    R Read aloud    E Next    Esc Close   |
+-----------------------------------------------------------------------------------+
```

**Status, 853x480**

```
+--x--x--x--x--x--x--x--x--x--x--x--x- - - - - - - - - - - +
| (*)Status  ( ) ( ) ( ) ( ) ( ) ( )     Bastukar  Lv 24   |
+----------------------------------------------------------+
| Grade E, stage 8          Rating 259 of 300 for D        |
| Resolve 115,000   Stamina 100,000   Charge 100,000       |
| [!] 12 points to place                        [Place]    |
| Output 176   Precision 179   Range 142                   |
| Duration 293   Perception 169   Coordination 390         |
| First Gift: Shoring                              v more  |
+----------------------------------------------------------+
| A Choose   X Explain   Y Read aloud   LB/RB Page  B Close|
+----------------------------------------------------------+
```

**Glance, in the world**

```
+-x-x-x-x-x-x- - - -+
| Bastukar  Lv 24   |
| Resolve  ########.|
| Stamina  ######...|
| Charge   ####.....|
| Tower: open       |
| [!] points waiting|
+-------------------+
```

**After a defeat, the right-hand column of the Status page**

```
+-------------------------+
| TOWER                   |
| Shut until Thu, 06:00   |
| You fell on floor 17    |
|                         |
| Level 24, highest 26    |
| 2 levels to win back:   |
|  one floor each, or     |
|  four work blocks each  |
|  work done: 1 of 4      |
|                         |
| Hangs on floor 17:      |
|  Canvas Jacket          |
+-------------------------+
```

**Class**

```
+-----------------------------------------------------------------------------------+
|  Status  [Class]  Skills   Equipment   Party   Life   Record                      |
+--------------------------------------+--------------------------------------------+
| BASTUKAR   builder                   | YOUR ROADS, by boss floor                  |
| "What stands, stands because         | 10 *------ 20 o   30 o   40 o   60 o       |
|  somebody understood the load."      |  Wall Hand     ?                           |
|                                      |                                            |
| Passive: Sound Footing               | At floor 20, or level 30, one of:          |
|  Stand half a second: pushes move    |  [ Falling Arch ]  drop a vault on a spot  |
|  you half as far.                    |  [ Safe Room ]  a door nothing hostile uses|
|                                      |                                            |
| Works: 3 finished                    | OTHER CLASSES                              |
|  School stair, Canal wall, ...       |  Taalkar, mastery 4, sleeping [Turn]       |
|                                      |  Rumour: "She built the bridge both sides  |
| Why this class? [Open the record]    |   had refused."                            |
+--------------------------------------+--------------------------------------------+
| Enter Look closer    C Compare branches    R Read aloud    Esc Close              |
+-----------------------------------------------------------------------------------+
```

**Skills**

```
+-----------------------------------------------------------------------------------+
|  Status   Class  [Skills]  Equipment   Party   Life   Record       11 points left |
+-----------------------------+-----------------------------------------------------+
| 1  Raise Buttress    rank 5 | LOAD LINE                                rank 3 > 4 |
| 2 >Load Line         rank 3 | Snap a chalk line. Whatever crosses it is dragged   |
| 3  Keystone Ward     rank 4 | down by its own weight.                             |
| 4  opens at floor 20        |                                                     |
| F  Shoring     First Gift   | Damage   28,500 > 29,000    Holds 1.2 s > 1.3 s     |
|                             | Charge 25,000   Every 15 s   Reach 10 m             |
| P  Sound Footing     rank 4 | Starts in 0.36 s, can be dodged out of at the end   |
|                             | Grows with Intelligence (yours 34: +3%)             |
| [Suggest for me]            | [ - ]  rank 4  [ + ]   costs 1     [Watch it]       |
+-----------------------------+-----------------------------------------------------+
| + / - Rank    1-4 Move to slot    Enter Watch    Z Undo    Esc Keep and close     |
+-----------------------------------------------------------------------------------+
```

**Equipment**

```
+-----------------------------------------------------------------------------------+
|  Status   Class   Skills  [Equipment]  Party   Life   Record                      |
+-----------------------------+--------------------------+--------------------------+
| Main    Sounding Hammer E+3 | FOR: MAIN TOOL           |                          |
| Second  Marking Line   F+6  | >Yard Hammer     E+5     |   (person, turning,      |
| Coat    Canvas Jacket  E+5  |  Sounding Hammer E+3 now |    in everyday clothes   |
| Boots   Grip Soles     F+4  |  Old Mallet      F+2     |    or in the gear)       |
| Fitting Brass Spindle       |--------------------------|                          |
| Fitting empty               | Gear level 0 > 1         |   [Look: my own clothes] |
| Kit     3 bandage, 2 lamp   | Same reach, same weight  |                          |
|                             | Made by: Rehana, Ispatkar|                          |
+-----------------------------+--------------------------+--------------------------+
| Enter Use it    C Compare    X Send to a maker    R Read aloud    Esc Close       |
+-----------------------------------------------------------------------------------+
```

**Party**

```
+-----------------------------------------------------------------------------------+
|  Status   Class   Skills   Equipment  [Party]  Life   Record                      |
+--------------------------------------------------+--------------------------------+
| Name      Class        Grade  Resolve   Charge   | FLOOR 17, landing              |
| You       Bastukar     E      ########  ######   | Made for level 24              |
| Rehana    Ispatkar     E      #######.  ####..   |                                |
| Joseph    Pulsekeeper  D      ########  ###...   | Together you have              |
| Tenzin    Tirandaz     E      ######..  ######   |  protection   strong           |
|                                                  |  healing      yes              |
| Agreed: leave when anybody says so. [Change]     |  reach        yes              |
| Shares: equal, for everybody. This is fixed.     |  mapping      nobody           |
+--------------------------------------------------+--------------------------------+
| Enter Member's card    X My card: what I share    B Leave party (asks once)       |
+-----------------------------------------------------------------------------------+
```

**Level up**

During a fight only the thread closes and one soft knot sounds. The notice waits for a calm moment, lasts seven seconds, and never takes the controls away.

```
   +-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x-x- +
   |                     LEVEL 25                         |
   |        Bastukar        Five more make you twice      |
   |  as strong. Duration +8, Coordination +7, and more   |
   |  12 points to place          1 skill point           |
   |                                                      |
   |     [K  Place now]        [Later, nothing is lost]   |
   +------------------------------------------------------+
```

When a road opens, the notice adds "Your road divides", or for the last two "The other road opens", and at a passed assessment the page turns to the new grade with a short scene.

## 7. Data

### 7.1 IDs and types

IDs are permanent. Display names can change without touching a save.

| Type | ID pattern | Holds |
|---|---|---|
| `class_family` | `class_family.karigar` | name, script, stitch |
| `awakened_class` | `class.bastukar`, `class.deed.setukar` | everything in the example below |
| `class_skill` | `class_skill.bastukar.load_line` | in the class file, own ID |
| `class_branch` | `class_branch.bastukar.road1.wall_hand` | in the class file, own ID. The ID names the road, not the level, so the level can be tuned |
| `class_technique` | `class_technique.karigar.long_line`, `class_technique.all.pull` | who can use it, what it changes |
| `awakened_deed` | `deed.setukar` | conditions as facts the game records; `unlisted` flag for the last four |
| `awakened_gear` | `gear.tool.sounding_hammer` | slot, grade, looks, classes that can use it |
| `class_progress_table` | `class_progress.v1` | experience, thresholds, caps |

A validator checks: dimension points sum 36 and lie between 4 and 8; signals sum 10; three signature skills; value and charge inside the budget; a basic attack; solo boss time inside 150 to 300 seconds; three branch points with two choices each; every ID unique; every text key present; a colour outside the two Gate colours; no price field anywhere. The present validator refuses unknown types, so **no such file may be placed in `Data/Content` before its schema and loader exist.**

### 7.2 Saved state

```cpp
struct ClassSheet {                 // one per class ever taken; at most 40
    std::string ClassId;
    std::int32_t MasteryBlocks = 0; // 0..20, ten steps of two; the first class starts at 20
    std::vector<PointRun> FreePoints;                  // dimension and count, in the order placed; sum at most 12 * (HighestLevel - 1);
                                                       // those beyond 12 * (Level - 1) sleep; neighbours of one dimension fold together
    std::vector<RankStep> Ranks;    // in the order bought; points at most HighestLevel - 1, those beyond Level - 1 sleep;
                                    // trained ranks of the ten days are marked free and never sleep
    std::array<std::string, 5> Roads;                  // empty = not chosen or not open
    std::array<std::string, 5> Slots;
    std::vector<TechniqueSlot> Placed;                 // technique ID and skill ID; at most 12
};
struct ClassState {                 // the person
    std::int32_t Level = 1;         // also counts with no class chosen; a Tower defeat lowers it
    std::int32_t HighestLevel = 1;  // never below Level; bonus experience and winning back are reckoned from it
    std::int32_t WinBackBlocks = 0; // 0..3 work blocks towards the next lost level
    std::int64_t Xp = 0;            // inside the present level
    std::vector<std::string> Offered;   // in order, kept for the record; at most 4
    std::string WishId, ActiveId, SecondId;            // empty = open
    std::string FirstClassId;       // the one that never waits for mastery
    std::vector<ClassSheet> Sheets;     // ascending by class ID
    std::vector<std::string> Techniques, GreatSteps;   // earned; at most 200 each, then folded by tier
    std::vector<std::string> Deeds, CreditedWorks;     // works credited once; older than a year folded to a count
    std::vector<OwnedGear> Gear;    // ID, finish, maker, where worn; at most 60
    std::int32_t WorkBlocksThisWeek = 0, WeekIndex = -1, WorkBlocksTotal = 0;
    std::int64_t AwakenedDay = -1, TrialStartDay = -1, LastTurnDay = -1;
    std::uint32_t CardFields = 0;   // which fields the shared card shows
};
```

- **Standing with the realms, treaties and guest techniques offered belong to `RealmState`** (`ENDLESS_TOWER.md` 8.2). A guest technique once learnt is stored here like any other. Realm IDs are `realm.luvorra` and so on.
- **Floors and side ways cleared, marks, falls, bans and gear hanging in the Tower belong to `ClimbState`** in `ENDLESS_TOWER.md` section 8.2. They are not stored twice; a floor's experience is credited by the same command that records the clear.
- Every limit above is checked on load, and a file that breaks one is refused.
- `AwakenedProfile` is not changed. The rating used for grades is `profile.Rating[d] + 100 * classPoints[d]` of the active sheet, because the present unit is a hundredth of a point.
- Commands: `class.wish`, `class.choose`, `class.turn`, `class.place_point`, `class.rank_skill`, `class.branch`, `class.equip`, `class.card_share`. All pass through the one reducer. Tower and works send `class.credit{source, id, floor or block}` and the core computes the amount; no caller sends an amount. `climb.fall` lowers the level through the same core function, and a level is won back only by `class.credit`. Each source ID is credited once, and the list of credited sources is saved. **Every command has a test:** do it, save, load, compare the hash, do it again and see it refused.
- **Save version:** the present save schema is 14 and hash 10. Schema 15 and hash 11 belong to the timeline and Phase 6. **Classes take the next free number when their rules have passed their tests,** and not before. Freezing these fields early would mean a second change soon after.
- **Old saves load unchanged.** A life that is already awakened keeps its Tattvas, ratings, grade, ability and history, has "Class open", and is invited to a **late reading** at a National Gate Authority office. The offer is computed from the input that the save already keeps (`AwakeningGrant.Input`). No past experience is invented. The window and class work at once; the Tower still opens at 18 for them. Loaded fields that are missing mean: highest level equals level, nothing asleep, no ban, no gear lost. Which date a not yet awakened old life follows is in `STORY_AND_AWAKENING.md` section 6.4.

### 7.3 One complete class file

`Data/Content/awakened_class/class.bastukar.json`, once the type exists. Ticks are 20 ms, distances millimetres, power in the combat plan's units.

```json
{
  "type": "awakened_class",
  "id": "class.bastukar",
  "name": "Bastukar",
  "script": { "bn": "বাস্তুকার", "say": "BAHS-too-kar" },
  "meaning": "Builder, civil engineer",
  "family": "class_family.karigar",
  "rarity": "starting",
  "role": ["protect", "control", "build"],
  "tattvas": ["prithvi", "akasha"],
  "tools": { "main": "gear.tool.sounding_hammer", "second": "gear.tool.marking_line" },
  "dimensionPointsPerLevel": { "output": 6, "precision": 6, "range": 4, "duration": 8, "perception": 5, "coordination": 7 },
  "freePointsPerLevel": 12,
  "basic": { "id": "class_skill.bastukar.hammer_ring", "name": "Hammer Ring", "strokes": 3, "chainTicks": 100, "chainDamage": 54000, "chainCharge": 9000, "reachMm": 2000 },
  "signals": [
    { "signal": "craft", "weight": 4 },
    { "signal": "study", "weight": 2 },
    { "signal": "order", "weight": 1 },
    { "signal": "steadfastness", "weight": 3 }
  ],
  "passive": {
    "id": "class_skill.bastukar.sound_footing",
    "name": "Sound Footing",
    "effect": { "kind": "push_taken_permille", "value": 500, "afterStillTicks": 25 },
    "text": "Stand still for half a second and pushes move you half as far."
  },
  "skills": [
    {
      "id": "class_skill.bastukar.raise_buttress", "slot": 1, "name": "Raise Buttress",
      "tattva": "prithvi", "attribute": "attribute.body",
      "charge": 15000, "stamina": 0, "cooldownTicks": 400,
      "startupTicks": 12, "activeTicks": 6, "recoveryTicks": 14,
      "shape": { "kind": "wall", "reachMm": 6000, "widthMm": 2400, "heightMm": 2200, "lastsTicks": 300 },
      "damage": 0, "protection": 50000, "control": 10000,
      "text": "A brick pier slams up out of the ground and stops a charge."
    },
    {
      "id": "class_skill.bastukar.load_line", "slot": 2, "name": "Load Line",
      "tattva": "prithvi", "attribute": "attribute.intelligence",
      "charge": 25000, "stamina": 0, "cooldownTicks": 750,
      "startupTicks": 18, "activeTicks": 10, "recoveryTicks": 18,
      "shape": { "kind": "ground_line", "reachMm": 10000, "widthMm": 400, "heightMm": 0, "lastsTicks": 250 },
      "damage": 30000, "protection": 0, "control": 60000,
      "text": "Snap a chalk line. Whatever crosses it is dragged down by its own weight."
    },
    {
      "id": "class_skill.bastukar.keystone_ward", "slot": 3, "name": "Keystone Ward",
      "tattva": "akasha", "attribute": "attribute.willpower",
      "charge": 45000, "stamina": 0, "cooldownTicks": 2500,
      "startupTicks": 30, "activeTicks": 10, "recoveryTicks": 24,
      "shape": { "kind": "dome", "reachMm": 4000, "widthMm": 8000, "heightMm": 4000, "lastsTicks": 400 },
      "damage": 0, "protection": 200000, "control": 20000,
      "text": "A ribbed dome closes over the party and holds until it is spent."
    }
  ],
  "branches": [
    { "road": "road1", "bossFloor": 10, "orLevel": 10, "choices": [
      { "id": "class_branch.bastukar.road1.bridge_hand", "name": "Bridge Hand", "changes": "class_skill.bastukar.raise_buttress", "text": "The buttress leans over and becomes a ramp." },
      { "id": "class_branch.bastukar.road1.wall_hand", "name": "Wall Hand", "changes": "class_skill.bastukar.raise_buttress", "text": "Two smaller piers rise side by side." } ] },
    { "road": "road2", "bossFloor": 20, "orLevel": 30, "choices": [
      { "id": "class_branch.bastukar.road2.falling_arch", "name": "Falling Arch", "adds": "class_skill.bastukar.falling_arch", "text": "Drop a vault on a marked spot." },
      { "id": "class_branch.bastukar.road2.safe_room", "name": "Safe Room", "adds": "class_skill.bastukar.safe_room", "text": "A doorway that nothing hostile can cross for six seconds." } ] },
    { "road": "road3", "bossFloor": 30, "orLevel": 60, "choices": [
      { "id": "class_branch.bastukar.road3.walking_ward", "name": "Walking Ward", "changes": "class_skill.bastukar.keystone_ward", "text": "The dome moves with you." },
      { "id": "class_branch.bastukar.road3.bursting_ward", "name": "Bursting Ward", "changes": "class_skill.bastukar.keystone_ward", "text": "The dome throws back what it has taken." } ] }
  ],
  "roadsNotTaken": [ { "road": "road2", "bossFloor": 40, "orLevel": 80 }, { "road": "road3", "bossFloor": 60, "orLevel": 120 } ],
  "branchSkills": [
    {
      "id": "class_skill.bastukar.falling_arch", "slot": 4, "name": "Falling Arch",
      "tattva": "prithvi", "attribute": "attribute.body",
      "charge": 25000, "stamina": 0, "cooldownTicks": 750,
      "startupTicks": 24, "activeTicks": 6, "recoveryTicks": 20,
      "shape": { "kind": "circle", "reachMm": 12000, "widthMm": 5000, "heightMm": 4000, "lastsTicks": 0 },
      "damage": 60000, "protection": 0, "control": 30000,
      "text": "A stone vault forms overhead and comes down on the mark."
    },
    {
      "id": "class_skill.bastukar.safe_room", "slot": 4, "name": "Safe Room",
      "tattva": "akasha", "attribute": "attribute.willpower",
      "charge": 25000, "stamina": 0, "cooldownTicks": 750,
      "startupTicks": 16, "activeTicks": 6, "recoveryTicks": 16,
      "shape": { "kind": "doorway", "reachMm": 3000, "widthMm": 2000, "heightMm": 2400, "lastsTicks": 300 },
      "damage": 0, "protection": 75000, "control": 15000,
      "text": "A doorway stands in the open, and nothing hostile can cross it."
    }
  ],
  "works": ["work.inspect_structure", "work.brace_building", "work.gate_tower_survey"],
  "look": { "stitch": "cross", "effectMaterials": ["brick_dust", "chalk", "warm_lamp"] },
  "learnFrom": "The world's builders: brick vaults, stepwells, bamboo scaffolds and concrete frames.",
  "review": { "bengali": "pending", "hindi": "pending", "legal": "pending" }
}
```

## 8. Order of work

The joint order for all four documents is [STORY_POWERS_ORDERS.md](STORY_POWERS_ORDERS.md). The class part, in short:

| Order there | Contents | Done when |
|---|---|---|
| SP-5 | Rules for level, highest level, losing and winning back, sleeping points, sheet, mastery, points, offer | Tests pass; the numbers equal `class_growth_check.py`; offers checked with the real `ResolveAwakening` |
| SP-6 | **Three classes fully playable: Taritkar, Lathi Hand, Pulsekeeper**, with 30 techniques | The gate in section 2.4b |
| SP-7 | Offer and choice at awakening, save step, late reading, status window with Status, Class and Skills | Old saves of every version load; readable at both sizes, by keyboard and by gamepad |
| SP-19 | The examination with class powers, and its bots | The limits of `STORY_AND_AWAKENING` 2.6a for every class that exists |
| SP-13 | Tirandaz, Ganitbid, Taalkar: one class for each family | Same gate, and the examination limits against the first three |
| Later, only if the owner wants more | The other 18, equipment, party page, works | Each played on ten floors |
| Last | Deed classes, second calling | Every deed can be done |

## 9. Checks and limits

- Run and passed on 30 December 2026: `class_growth_check.py`, now with side ways, the Wall, the world's height, scouting, bans, lost levels and dropped gear for careful, average and reckless climbers (200 lives each, all in and mixed), for gifted, weak and lone climbers, for 2,000 national crews from 2032 to 2044, and with the paper room of every class in the examination.
- Run and passed on 29 December 2026: `class_growth_check.py` (24 classes, 72 skills, 24 basic attacks, paper budgets, solo boss times, the limit on stopping a boss, offers for five groups of lives, class change, growth over 200 seeds with falls). The example file was read as JSON and compared with the script's table.
- **The script tests its own assumptions, not a game.** The basic attacks, the 35% and 70% shares and the 60% returned force were chosen so that the limits hold.
- Not checked: nothing was built in C++ or Unreal; no person has played or read this; no name has legal clearance; balance is on paper only.
- The biggest risks: 24 classes are at least 72 animated skills, plus branches and 126 techniques. At an estimated 14 to 20 hours for each class that is 336 to 480 hours for all of them, so only three are planned now. Balance now matters twice, for bosses and for a once-in-a-life examination, so each further class also costs a round of bot tests. And a road of four to seven years to S, with bans in it, may feel too long in play; the levels, floors and roads on the way have to carry it.

## 10. How this fits the other documents

Settled on 29 December 2026 while the four documents were made to agree.

| Topic | Rule | Where it is written |
|---|---|---|
| Dates | Awakening Friday 10 June 2044 at 10:00, examination Monday 20 June. Tower and Gates are open to everybody from the awakening on **[O]** | `STORY_AND_AWAKENING` 2 |
| Before awakening | No class, level or window. The practice hall lends simulated power in Borrowed Hours; it gives nothing that lasts | `STORY_AND_AWAKENING` 3.10 |
| The wish | Written on the evening of 9 June | `STORY_AND_AWAKENING` 4.1 |
| The ten days | Training gives no experience; the Tower does, and it sleeps in the examination | here, 4.2 and 4.2a |
| Examination | **Full class powers [O]**; no level, no own gear, nothing from the Tower; classes within 1.5% | `STORY_AND_AWAKENING` 2.6a, short form here, 4.2a |
| Defeat in the Tower | **Ban, levels, gear [O]** | `ENDLESS_TOWER` 2.4, sheet side here, 4.7a |
| Strength, with the limit for each place | One table | `ENDLESS_TOWER` 3.5 |
| What each floor gives | One table | `ENDLESS_TOWER` 3.6 |
| Level, experience, mastery, grades | One set of rules | here, 3.5 and 4 |
| Floors, side ways, falls, bans, hanging gear | Saved by the climb | `ENDLESS_TOWER` 8.2 |
| Humanity's record, the Wall, the world's height | Record **[O]**, rules proposed | `ENDLESS_TOWER` 3.8 |
| The other realms, their class styles, guest techniques | One technique from each; standing saved apart from the class | `FOURTEEN_REALMS` 3 and 4.6 |
| Practice tools | Six weapons and six tools; at least one suits each class family | `STORY_AND_AWAKENING` 3.2 |
| Places for civic work | A depot bay, a control room and a workshop, as a later order | `SCHOOL_AND_TRANSPORT_3D` ST-14 |

## 11. Questions for the owner

The ones that block work are in `STORY_POWERS_ORDERS.md`. From this document these are: **changing class** (2), **the speed of S** (3) and **the first three classes**. The rest go ahead as recommended unless the owner says otherwise:

1. **Names:** mixed Bengali and English, always with the short meaning shown.
2. **[?] Changing class:** your level stays, the handling is relearned in two to four weeks. Recommended: yes.
3. **[?] How rare is S?** (This moves with question D12, the pace above the Wall.) An average all-in climber gets there in about 98 weeks, a mixed one in about 144, somebody outside the Tower in about 350. On the first day nobody has shown it in the Tower. That is quicker than before, and an S climber is by then no longer one of the best on Earth, only one of the first few thousand. Recommended: keep it so until people have played, and make the boss of floor 50 and the great work truly hard.
4. **Blades and arrows** against Tower beings, shown with light and dust and never blood. This belongs to the age rating question.
5. **Bengali and Hindi readers** for the 24 names: still to be found.
