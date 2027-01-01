# Game plan

**Document status:** master plan, 2026-09-23, revised the same day after a GPT-6 (`gpt-6-astra`) review. This is the single entry point to the project. It defines the game, its full flow from boot to the end of a life, its presentation, its systems at overview level, its milestones, and how work gets done. Detail lives in the documents it points to.

**Authority, highest first:** the owner's recorded decisions (§10) → `VISION.md` (what must never be compromised) → this document → the specialist documents below. Where a specialist document conflicts with this one, this one wins and the specialist document is corrected. A referenced specification is either present and authoritative or explicitly marked unwritten, with an owner and a completion criterion.

**Nothing in this plan is implemented unless §11 says so.** The owner's instruction is to plan the full game and its workflow completely before building further.

| Document | Authority over |
|---|---|
| `VISION.md` | Why the game exists; what must never be compromised |
| **`GAME_PLAN.md`** | **This. What the game is, its full flow, time contract, milestones, decisions** |
| `SYSTEMS.md` + `SYSTEMS_CATALOGUE.md` | Architecture, command reducer, save, budgets, tests; and every system's data, commands, events and dependencies |
| `ASSET_PIPELINE.md` + `ASSET_INTEGRATION.md` | Block style, asset IDs, presentation contracts, resolver; and both import routes, AI-asset provenance, the M9 art validation |
| `DEVELOPMENT_WORKFLOW.md` | How the owner and AI agents build, verify and record work |
| `ROADMAP.md` + `ROADMAP_LATER.md` | Every milestone broken into bounded, verifiable steps (M0–M4, then M5–M10) |
| `ALTERNATE_WORLD.md` | Ordinary life, whole-life time, the world running without the player |
| `GLOBAL_WORLD.md` | Nations, Country Level, rankings, competitions, global tension |
| `WORLD_SCALE.md` | Real cities, fictional places and the Deep Realm: how they are generated, streamed and saved |
| `INDIA_STAGE_ONE.md` | India's first five cities, their Gates, the education ladder, social strata and resources |
| `AWAKENED_GRADES.md` | Grades F–S, stages, power dimensions, practice ceilings, assessments |
| `PATHS_AND_PROGRESSION.md` | The ten paths and their ladders |
| `AWAKENING_AND_EXAM.md` | Awakening, tutorial dungeon, tower examination |
| `SCHOOL_AND_PROGRESSION.md` | Classroom, assessment, latent growth |
| `CHARACTER_CREATION.md` | The creation contract |
| `INDIA_WORLD_BIBLE.md` | Kolkata and West Bengal, cultural authority |

---

## 1. The game

**Perfect World: Awakening** is a first-person life simulation and role-playing game, switchable to third person, set in a fully alternate near-future Earth. The player begins at sixteen in Kolkata and may live an entire life, in any direction they choose, inside a world where Gates — rifts to hostile spaces — are a normalised hazard that fifty nations have organised their societies around.

**The one rule: the Gates are the setting, not the job.** A player may never fight anything and still have a complete, deep, dramatic game as a teacher, a clerk, a nurse, a shopkeeper, a parent.

**The thesis:** the state awakens every student on the same day so that the examination is fair. The ten days are equal. The sixteen years before them were not. The game never says this. It lets the player live it.

### Pillars

1. **Any life, a whole life.** Twenty-plus careers and ways of living, each with its own summit, from sixteen to old age. No path is the lesser path.
2. **Time is the currency.** A day holds only a few meaningful commitments. Every choice displaces another, and the game shows you what it displaced.
3. **The world measures everyone.** Individuals, universities and nations are publicly ranked. You always know where you stand, and the game never tells you how to feel about it.
4. **The world runs without you.** People have careers, families, ambitions and deaths whether or not you are watching. Hazards arrive on their own schedule; what they cost depends on who prepared.
5. **Power grows from living.** Awakened ability comes from who you have been. It is optional to practise, it never replaces ordinary life, and it cannot buy you the rest of the world.
6. **Dignity.** Poverty, institutional care, failure and ordinary work are depicted with respect. Nobody is set dressing.

### The freedom acceptance rule

**A complete life must remain available without combat, supernatural practice, competitive ambition, management, marriage or children.** Every supported choice leads to playable opportunities, never an empty calendar. The flow specifies participation, refusal, absence and withdrawal for the examination, and participation, absence and withdrawal for the awakening, with their consequences and alternative qualification routes.

**Owner decision, 2026-09-25 (§12 question A): the awakening cannot be refused.** It is universal and involuntary: it is the world's rule, and it happens to the player as it does to everyone. Everything after it is optional. The player may never use their ability, never enter a Gate, never fight. They may sit the examination by non-combat routes only, defer it to a later year (allowed up to age twenty), or decline it and qualify through apprenticeships and adult bridges. `VISION.md`'s "opt out of the supernatural entirely" therefore means *opt out of supernatural practice*, not out of being awakened.

### What it is not

Not a power fantasy with a life-sim coat of paint. Not an open-world checklist. Not a management spreadsheet. Not multiplayer, not live-service, not pay-to-progress. There is no game-over; there is only a life that went differently.

---

## 2. Core concepts

Defined once here; detailed in the documents named.

| Concept | Meaning |
|---|---|
| **Gate** | A rift to a hostile space. Ranked F (least) to S (frontier). Society contains, insures, studies and exploits them |
| **Hazard onset / consequence** | A scheduled hazard's *onset* cannot be prevented. Its *consequences* — damage, casualties, response quality, fallout — depend on preparation and expertise, including the player's. Every major outcome records its causes, the parties affected, and the player's contribution |
| **Unified Awakening** | Every nation awakens its sixteen-year-old cohort on the same day, ten days before the national examination |
| **Tutorial dungeon** | The supervised F-rank instance at every school through which awakening happens. Cannot be failed; reads conduct, not claims. Outcomes are differentiated, never morally ranked |
| **Tower Examination** | The national examination: a climb of a government-run *virtual* tower. Defeat costs rank, not life. Floors test combat, analysis, endurance, construction, negotiation and logistics |
| **Latent stats** | Attributes (Body, Agility, Intelligence, Perception, Willpower, Charisma) and skills, built by ordinary life throughout |
| **Tattvas** | Prithvi (structure), Jala (adaptation), Agni (transformation), Vayu (motion), Akasha (space and perception). Affinity changes method, never ceiling. An employer may restrict a method, but every summit stays reachable by every affinity |
| **Awakened profile** | A Tattva distribution, a capability profile, one derived ability. Not a class |
| **Aptitude Projection** | The school terminal reporting evidence per path, including what it has not observed |
| **Path** | A way of life with a ladder. Ten world-summit paths plus the ordinary careers |
| **Four records** | Mastered methods, professional permissions, demonstrated achievements, relationships. A career is how they are currently organised, not a slot |
| **Interaction layers** | Direct control · contextual interaction · four-structure problems · routine resolution (§5) |
| **Interaction structures** | Construct an explanation, model a system, investigate a fault, coordinate a group. The verbs of all knowledge work |
| **Problem family** | An authored set of related problems in one structure and one domain |
| **Condition** | Energy, hunger, health, stress. Bounded effects; ordinary neglect never kills |
| **Opportunity receipt** | What a commitment displaced — only alternatives the player knew about |
| **Thread** | A persistent unresolved tension that escalates on a clock. The story engine |
| **Country Level** | A nation's public 1–100 composite. Each of the ten paths contributes exactly 10%. Inputs update continuously, it is **published quarterly**, and reviewed annually |
| **World Convergence** | The annual world championships: ten disciplines, eighty entries each (one per nation plus thirty on merit) |
| **Persistent identity** | Every person gets a stable identity at their **first consequential reference** — named in dialogue, news, rankings, correspondence, family history, or any record the player can see. Identity and history never change afterward |
| **Simulation fidelity** | How closely a person is currently simulated: active local cast, significant, cohort, population. Fidelity rises and falls; identity does not |
| **Crystallisation** | A cohort member with no identity yet is generated consistent with their cohort and the world's event log at first consequential reference, then persists |
| **Resume point** | Where the player was when a slot was written |
| **Asset ID** | The stable name of every visual and sound. Gameplay references IDs, never files |

---

## 3. Presentation

### Realistic 3D, built during development

Every visual is realistic: physically based materials, real proportions, natural light (owner, 2026-12-25, §10). Real art lands area by area behind asset IDs. A block or plain shape is a temporary fallback, never the look. Read "block" in the numbered rules below as "fallback shape"; the rules about IDs, collision and measurement stand for real art too. Order of work: `REALISM_AND_COMBAT_PLAN.md`.

**Earlier text, superseded 2026-12-25:**

Every visual is built from blocks — cuboids with low-resolution pixel textures — until the game is complete. Real art arrives at M9. The block look is the game's working identity for years, so it is designed, not improvised.

1. **Voxel is a look, not an engine.** Ordinary Unreal static and instanced meshes with nearest-filtered pixel textures. No voxel destruction or plugin, so real FBX and GLB art drops into the standard pipeline. **Exception (2026-09-28):** the Deep Realm and the generated districts of world cities are too large to author by hand, so their terrain and massing are built at runtime from a deterministic seeded generator as instanced block chunks (`WORLD_SCALE.md`). Authored places stay authored layouts.
2. **Real metric scale.** A door is 2.1 m tall whatever it is made of. Gameplay never depends on the block grid.
3. **Gameplay data lives in data, not meshes.** Collision, interaction anchors, seats, sockets and navigation belong to the asset ID.
4. **Characters use the final skeleton from day one.** Block characters are cuboid parts on the standard Unreal humanoid skeleton. Skeleton version and proportions policy are frozen early.
5. **Presentation contracts, tested in blocks.** Every asset family has a versioned contract: dimensions, the permitted visual envelope, collision, interaction anchors, camera clearance in both modes, seated clearance and reach, pose requirements, semantic cues (what makes it recognisable at reading distance) and a performance allocation. Contracts are exercised with alternate block constructions throughout development. **Stable IDs preserve references; contracts preserve perception.**
6. **Performance budgets from M1.** Target hardware, frame, memory, streaming and draw-call budgets, with explicit headroom for final art, exercised with synthetic block loads.

`ASSET_PIPELINE.md` has the style guide, the generator, the contracts and both import routes.

### Camera: first person, switchable to third

- **First person by default** for walking, interacting, working, studying and fighting. **Third person available at any time** — it is how the player sees themselves, so it is fully supported, with reliable orbit and collision.
- **Authored framing is optional or immediately releasable.** The appearance editor uses an orbit camera; nothing forces a camera the player cannot leave.
- **Both modes share one set of reach, targeting and interaction rules.** Every activity works in both; neither becomes a separate balance system.
- **Comfort from M1:** field-of-view and sensitivity sliders, no cosmetic head motion on the first-person camera, stable horizon, reduced shake, motion-blur and roll controls, adjustable third-person distance, subtitles.

### First person in a life simulation

The camera puts the player close enough to notice everything blocks omit. The plan commits to:

- **Faces and identity:** a block-face expression vocabulary (gaze, blink, brow, mouth, head angle, posture). Recurring people have distinct silhouettes, clothing and movement, and are recognisable without nameplates.
- **Multi-channel meaning:** consequential information never depends only on a small facial change, colour, precise aiming or forced camera movement.
- **Conversations:** authored positions, speaker identification, optional conversational framing, readable off-screen speech.
- **Hands and contact:** grips, reach envelopes, seated poses, held-item sockets. Tested on writing, eating, carrying, repairing and helping, not just walking.
- **Targeting:** forgiving selection with predictable priority among overlapping interactables. Everyday actions never require shooter dexterity.
- **Seeing yourself:** third person, milestone photographs, portraits and wardrobe previews. Mirrors supplement; they are never required.
- **Spaces:** distinct massing, landmarks, lighting and sound per space; route previews and room labels; an accessible navigation option. A block interior test suite — home, classroom, shop, ward, office — at realistic furniture density.

### Interface

The phone is the primary interface and exists in the world: calendar, planner, receipts, news, rankings, messages, career folio, maps. **It opens as a flat, screen-aligned, scalable view** fully navigable by keyboard and controller — no perspective-distorted text, no repeated opening animation, no aiming at messages. Full-screen menus serve the front end, creator, settings and pause. A **presentation bible** governs how injury, poverty, institutional care, grief, intimacy and violence are shown, because detailed art can make cruel what blocks made tolerable.

---

## 4. The full game flow

**Phase completeness rule:** every phase specifies entry conditions, a representative week, sources of satisfaction, major commitments, voluntary exits, failure recovery and transition scenes. Age bands describe common pacing, not permission gates. Stable and noncompetitive lives get equal narrative attention.

### Phase 0 — Front end

Title: **Continue**, **New Game**, **Load Game**, **Settings**, **Credits**, **Exit**. Slots show character, age, date, location, current commitments and last action. Life slots are distinct from recovery checkpoints. Returning after a long absence offers an optional **"since you last played"** recap. *Built:* the portable save rules (three slots, resume point, migrating saves). *Removed 2026-09-28:* the flat Slate title, load and settings screens; the front end returns as part of the 3D block game (§10). *Not built:* everything on screen.

### Phase 1 — New Life (creation)

Under **eight minutes with a preset**, twenty to thirty from scratch; drafts preserved. Appearance (block character, orbit camera), identity, household and resources (rank 0 is a children's home), school stream, 1,000 trait points, review. The review previews a representative day and concrete trade-offs, explaining choices through likely circumstances rather than future builds. *Built:* the portable rules for appearance, household, traits and confirm. *Removed 2026-09-28:* the flat Slate appearance and creator panels; creation is rebuilt in 3D around the block character. *Not built:* identity, stream, review, presets beyond one, and every creation screen.

### Phase 2 — Latent life: the Class XI year (~age 16, 12–20 hours)

**Monday 2 June 2042, 06:00** to **Friday 23 January 2043** — about thirty-four weeks. The player wakes in their origin home in first person and lives the year: school (at most two foreground classes a day), household, growth under the rolling practice window, the projection, relationships and threads. The calendar is real — monsoon, Independence Day, Durga Puja, Kali Puja and Diwali, winter, Saraswati Puja — with dates from the actual 2042–43 almanac, verified by a cultural reviewer.

**This year is a complete game, not a waiting room.** It delivers finished ordinary-life arcs before the awakening: a friendship that changes, a practical project that matters, a household obligation redesigned. Goals and relationships shift across the year, not just the projection.

### Phase 3 — Awakening Day (1–2 hours)

**Friday 23 January 2043.** The tutorial dungeon with the player's own classmates, carrying existing relationships through. Three conduct tests whose consequences are differentiated, not ranked. The awakening explains what conduct contributed without passing a verdict on the player's personality. **It cannot be refused (§1).** Hanging back or withdrawing to the supervised safe area inside the dungeon is conduct like any other and still ends in awakening. A student absent on the day is awakened at a supervised make-up session before the examination; M4-06 specifies what that costs.

### Phase 4 — The ten days (2–4 hours)

From the evening of Awakening Day to 06:00 on examination morning. Opportunities shaped by earlier relationships, uncertain but disclosed outcomes, negotiable obligations, one world event arriving as news and a route consequence. **Several preparation strategies must be defensible**, so it never reads as a single optimal worksheet.

### Phase 5 — The Tower Examination (1–2 hours)

**Monday 2 February 2043.** A route matrix guarantees every discipline and every non-combat path substantive coverage. Accessible timing; interruption-safe saves mid-climb. Results show actionable offers and alternatives, including **a usable future after a poor result**.

### Phase 6 — The rest of school (16–18, 6–10 hours)

The biggest pacing risk: returning to school after the climax. So it is **a new stage** — changed status, permissions, peer standing, mentor access, practical responsibility. Board examinations are distinct from the tower. Applications, funding, qualification gaps and household negotiation resolve before adulthood.

### Phase 7 — Young adulthood (18–22, 10–20 hours)

Every route — university, apprenticeship, a job, a hunter licence, a combination — has a **first week, a first consequential task, a representative routine and a recovery route**. Leaving care, staying home, deposits, transport, income gaps and changing commitments are all defined.

### Phase 8 — Career (22–35, 15–25 hours)

Repetition is fought by **changing the player's relationship to problems**, not just the problems: the same repair means learning at sixteen, protecting a colleague at thirty, revisiting your own bad design at forty, and teaching an apprentice at sixty. Long projects with visible outcomes, career switches, setbacks, local goals independent of championships. A deliberately stable career is valid.

### Phase 9 — Established life (35–55, 10–15 hours)

Rich non-managerial lives: expert practice, neighbourhood work, friendship, craft, care, second careers. Mentoring colleagues and outsiders, not only children. Recurring places and people persist while new generations arrive.

### Phase 10 — Later life (55+, 5–10 hours)

New projects, learning and relationships remain available; later life is not preparation for disappearance. Closure has its own playable interval. **The life ends** by the player's choice or by death in old age, whose timing is signalled enough that final intentions are not lost arbitrarily. **The epilogue is plural:** people, places, work, ordinary memories, unresolved matters — and, optionally, ranking history.

**Total: 60–120 hours for a representative complete life** — a target envelope to be reconciled against measured runs (§7), neither a minimum to grind through nor a cap on players who prefer daily play.

---

## 5. Time contract and core loops

**One clock, several modes.** Every interaction declares its clock mode, game-time cost, interruption policy and resolution boundary.

| Mode | Clock behaviour |
|---|---|
| **Free roam** | One game minute per real second |
| **Conversation** | Paused, or charged a declared cost per exchange — a three-minute talk never silently costs three hours |
| **Scene / activity** | Declared game-time cost, charged at resolution |
| **Phone, menus, reading** | Paused |
| **Accessibility pause** | Paused; reading and accessibility adjustments never consume opportunity time |
| **Mission** | The tower and Gates run a separate mission clock; the outside world advances at a capped rate |

**Equivalence rule:** the same plan resolved as scenes, weeks, seasons or years produces the same persistent outcome unless the player decides differently. Compression discloses any consequential choice made on the player's behalf.

### Interaction layers

| Layer | Examples | Owned by |
|---|---|---|
| **Direct control** | Movement, sport execution, combat, hands-on manipulation | Player controller and activity systems |
| **Contextual interaction** | Sit, pick up, use, open, talk | Interaction system |
| **Four-structure problems** | A class, a shift task, a diagnosis, a negotiation | Activities and problem families |
| **Routine resolution** | Mastered work resolved at full value | Calendar and time granularity |

An athlete trains and competes through direct control. No path is an allocation screen with its fiction painted on.

### Loops

| Loop | Duration | What happens |
|---|---|---|
| **Moment** | seconds | First-person free roam: walk, look, interact, talk, open the phone |
| **Scene** | 3–15 min | One interaction applied to one problem |
| **Day** | 5–40 min | Morning plan → commitments → free blocks → evening → sleep → receipt |
| **Week** | 2–5 min as routine | Plan, resolve, at most one interrupt, weekly receipt; up to three nominated scene days |
| **Season** | 1–2 min | Rankings and Country Level publish, events fire, relationships drift, ageing applies |
| **Year** | minutes | The Convergence, examinations, promotions, birthdays, Country Level annual review |

**Repetition is measured on three axes:** has the player already solved this decision structure, occupied this social role, seen this consequence? Compression removes repeated execution while preserving chosen involvement. A pleasant ordinary day must be playable without a crisis to justify it.

---

## 6. Systems overview

Specified in `SYSTEMS.md`.

| Group | Systems |
|---|---|
| **Foundation** | Game clock *(built)* · time-mode controller · command reducer · deterministic RNG streams · persistent identity registry · world state and versioned save *(creation save built)* · content registry and validator · asset registry and resolver |
| **Character** | Creation *(built)* · attributes, skills, latent growth · condition · awakening profile and abilities · appearance *(record built)* |
| **Life** | Activities, interaction structures, problem families · school · work and careers · **economy and ownership** (inventory, tools, contracts, debt, insurance, household budgets, enterprises, employees) · household and housing · **relationships and households** (friendship, shared finances, care, cohabitation, estrangement, bereavement) · **life events and recovery** (unemployment, dismissal, insolvency, retraining, retirement) · threads · receipts · projection · calendar |
| **World** | Locations and interiors · NPC fidelity tiers and crystallisation · schedules · hazards, onset and consequence · news · **a changing world** (new generations, evolving institutions, business turnover, technology adoption) |
| **Global** | Nations and Country Level · rankings · competitions and the Convergence · geopolitical tensions |
| **Supernatural** | Gates · tutorial dungeon · tower · combat |
| **Presentation** | First/third-person camera · player controller · interaction and targeting · phone view · block renderer and asset resolver · audio · accessibility and comfort · front end *(flat version removed 2026-09-28; rebuilt in 3D, M1-23)* |

**Binding architecture rules:** one clock; portable commands transform validated state and Unreal actors only present it; versioned snapshots keyed by stable IDs; content as validated data; declarative NPC schedules resolved at event boundaries; separated, persisted RNG streams; no persistent mutation from a frame tick.

---

## 7. Content and duration accounting

| Content | Target |
|---|---|
| Playable city | Nabapara and surrounding Kolkata districts first; then many real world cities as block cities, each an authored hero district inside generated districts (`WORLD_SCALE.md` §2) |
| Fictional places | Invented towns, academies, Gate sites and hidden districts placed inside or between real cities (`WORLD_SCALE.md` §3) |
| The Deep Realm | One generated dungeon realm of at least ten times Earth's surface area (≈ 5.1 billion km²), reached through Gates; seeded, streamed in chunks, only visited or changed chunks saved (`WORLD_SCALE.md` §4) |
| Home presentation | 3 family shells × 5 templates × **4** family resource tiers, plus the children's-home dormitory |
| People | ~50 active local cast · ~500 significant · up to ~400 persistent global notables (3–8 per nation) · cohorts · aggregates |
| Nations simulated | 50 real countries (`GLOBAL_WORLD.md` §8) |
| Paths | 10 world-summit paths + ~13 ordinary careers |
| Problem families | ~40 at the vertical slice, ~300 for the full game |
| Authored world events | ~60 across a full life |
| Thread templates | ~120 |

Two living artefacts are maintained from M2 onward:

- **The content matrix** links each path and phase to its decisions, social roles, relationship arcs, problem families, recovery routes and endings. Counts of families and scenes are not evidence of variety; the matrix is.
- **The playtime budget** separates scenes, routine resolution, travel, reading and administration. The 60–120 hour target is reconciled against **measured** complete-life runs. School through board results is currently budgeted at 22–38 hours, a large share of a life; that is acceptable only if early relationships and events keep their significance for decades.

---

## 8. Milestones

Every milestone is playable and ends with a gate. `ROADMAP.md` breaks each into steps. **Early lifecycle proof:** adulthood is probed before the school year expands, and a skeletal complete life exists before breadth is built. **Repetition gate:** content expansion requires evidence that each interaction structure survives forty exposures with routine resolution available.

| # | Milestone | Gate |
|---|---|---|
| **M0** | Foundation | Both build rungs green on Unreal 5.8; the flat front end removed (2026-09-28); the packaged game boots into a block test map and quits cleanly. First cooked Windows build |
| **M1** | Walkable block world: controller in both cameras, one home, a street, the school gate; asset registry, placeholder generator, presentation contracts, performance budgets, comfort options | In **both** camera modes: sit, read, select a small item, use a tool, speak to someone, pass through a furnished room, switch camera |
| **M2** | One school day: condition, activities, all four structures prototyped, two classmates, a teacher, schedules, receipts, persistent identity | A full day saved and resumed mid-day. **The forty-exposure classroom test** passes with abbreviation available |
| **M3** | The Class XI year: time modes, week compression, calendar, projection, threads, all six origins, a lightweight fifty-nation data model feeding news and rankings | A short period played manually and compressed yields equivalent state and understanding, **then** thirty-four weeks. **Adult-task probe:** one established adult work week built on the shared structures |
| **M4** | Awakening and examination | Vertical slice. ≥6 of 8 blind testers explain their own awakening and a sacrificed obligation; each tower route is independently discovered; non-combat routes are substantive; a poor result leads somewhere worth playing |
| **M5** | Adult life, plus a **skeletal later life and epilogue** | A non-hunter lives 16 → 30 and holds up; an established worker's week holds up; a whole life runs end to end |
| **M6** | The living nation | Demotion, re-encounter, cohort replacement and causal attribution hold across decades |
| **M7** | The world | The player's standing moves India's rating understandably — and a player with negligible influence still feels the world |
| **M8** | Breadth | Complete lives with fresh testers across the scenario matrix: stable ordinary life, homemaking and care, late career switch, hybrid career, summit pursuit, recovery after serious failure |
| **M9** | Art completion (the three tests also run per area from 2026-12-25) | Three separate tests: asset coverage and provenance; no unintended change to rules, saves, collision contracts or outcomes; final-presentation acceptance for readability, contact, comfort, performance, accessibility and tone. Includes a scheduled presentation-adjustment period |
| **M10** | Ship | Final certification. Performance, accessibility, localisation support and cooked builds began at their earlier milestones |

**Playtest findings are labelled** by what they establish — rules comprehension, pacing, block readability, or final presentation — so block-era comfort and emotional findings are retested when that area receives realistic art rather than assumed.

---

## 9. How work gets done

`DEVELOPMENT_WORKFLOW.md` is authoritative. In brief: the owner decides, plays and tests; agents implement, test and document. One bounded change, one objective check, one status update. Verification ladder: CTest → editor build → Play In Editor → cooked build; never claim a rung that was not run. Claude implements in the repository; GPT-6 (`gpt-6-astra`) critiques design; GPT-5.6 Sol handles routine implementation through Codex. On a quota limit, preserve partial work and report it. No `Co-Authored-By` trailers.

**Durable production contract:** every delivery records implemented behaviour, verification evidence, unresolved limits and resumable next work. Content requires schema validation, reachable-state preview, continuity review and representative human playtesting. **AI generates content faster than one owner can verify meaning**, so the acceptance workflow — not generation — is the planned bottleneck, and content volume is paced to it. Migration fixtures, deterministic repro cases, asset provenance and handoff records are preserved throughout.

---

## 10. Decision log

| Date | Decision |
|---|---|
| 2026-09-19 | Kolkata, fictional Nabapara and Nabapara Vidyalaya; age exactly 16, Class XI; 1,000 creation points across twenty traits; Unreal 5.7, C++ |
| 2026-09-20 | Five household templates; three JSON save slots, `USaveGame` wrapper deferred |
| 2026-09-20 | Household Resources rank 0 means growing up in institutional care |
| 2026-09-20 | Fully 3D; stylised final art, **not** MetaHuman; Windows first, Android eventually *(superseded 2026-12-25)* |
| 2026-09-20 | Free-roam world; one real minute is one game hour |
| 2026-09-20 | Unified Awakening ten days before a virtual-tower national examination, through a school tutorial dungeon |
| 2026-09-20 | World-level scope: thirty nations, national and world competitions, rankings, Country Level *(raised to fifty on 2026-09-25)* |
| 2026-09-20 | Full life freedom; the supernatural is optional; plan at full scope and build in layers while tooling improves |
| 2026-09-20 | Appearance: colour sliders plus discrete part pickers, stored as engine-neutral data |
| 2026-09-23 | **Voxel block visuals for the whole of development**; real art integrated only after the game is complete *(superseded 2026-12-25)* |
| 2026-09-23 | **First-person camera by default, switchable to third person** |
| 2026-09-23 | **Real art from Blender/FBX/GLB and AI-generated sources**, through both a drop folder and editor import |
| 2026-09-23 | No `Co-Authored-By` trailers on commits |
| 2026-09-25 | **Upgrade from Unreal Engine 5.7 to 5.8** to use Epic's official, in-editor Unreal MCP server (experimental, localhost only). Migrate now, before any world content exists, while it is cheapest. `ROADMAP.md` M0-12a to M0-12c |
| 2026-09-25 | **§12 A: the awakening cannot be refused.** It is universal and involuntary; everything after it, including the examination and all supernatural practice, stays optional (§1) |
| 2026-09-25 | **§12 B: fifty real countries**, up from thirty. Countries, cities and places are real; people are invented, or inspired by real roles and archetypes without being identifiable as any real person. The roster and rules are in `GLOBAL_WORLD.md` §8 |
| 2026-09-28 | **Full shift to 3D block gameplay.** The flat Slate front end (title, load, settings, appearance and creator panels), the 2D concept art and the superseded documents are deleted. The portable rules (creation, appearance record, saves, clock) stay. Menus return later as part of the 3D game |
| 2026-09-28 | **World scale:** many real world cities built as block cities, plus fictional places, plus a dungeon realm ten times bigger than Earth's total surface. Real art is still added after the game is complete (M9) *(this clause superseded 2026-12-25)*. Detail and the proposed build approach in `WORLD_SCALE.md` |
| 2026-09-28 | **India first, defined properly:** five cities (Kolkata, Delhi, Mumbai, Bengaluru, Chennai) with Gates and dungeon anchors, schools of every level and universities, social strata and resources (`INDIA_STAGE_ONE.md`); awakened grades F–S with ten stages each, promotion only by assessment (`AWAKENED_GRADES.md`). The owner delegated the world-scale answers W1–W4 (`WORLD_SCALE.md` §7) |
| 2026-09-23 | GPT-6 review adopted: time contract, persistent identity at first reference, hazard onset versus consequence, presentation contracts, M9 as a three-part validation, early lifecycle proof, repetition gate, phase completeness rule, freedom acceptance rule |
| 2026-11-22 | **Examination: one sitting per life** (owner, answering proposed questions I, J, K and M). Supersedes the annual retakes up to twenty in §1 and `AWAKENING_AND_EXAM.md`, because a second sitting would give an unfair advantage. (1) The 60-minute late-entry window stands: entry until 07:00, with the hall finish unchanged and a reduced allowance. (2) Each awakened candidate has exactly one sitting. Entering the tower uses it, whatever the result (strong, middle, poor, withdrawn, ejected or time called). Declining uses it. Missing the entry window uses it. (3) Defer is allowed once: the single sitting moves to a later annual sitting (2 February, 06:00), still within age twenty. A deferred candidate cannot defer again. (4) A later sitting is otherwise open only to a student who was not awakened by the first sitting (for example absent on Awakening Day), after they awaken. (5) R6 slice start: a compressed year (a fast-forward of Class XI with a few key choices) leads into Awakening Day, not a prepared late-year save. |
| 2026-11-22 | **Tower ranking: recalibrate the synthetic cohort** (owner, choosing the GPT-6 Astra recommendation). v0.9.5 tests showed every completed non-combat climb ranked in the top decile, because runner scores are normalised to each beat's best option. Only the provisional 999-peer cohort in `Tower.cpp` changes: peers 0-99 score `-500 + 56*i`, and peers 100-998 score `5100 + (i-100)`. Rank and decile rules, choice scoring, recovery and credentials are unchanged. Perfect play stays strong (rank 1), all second-best choices rank poor (531), and one recovered mistake per floor ranks middle (453). The recovery reward inversion (a recovered mistake outscores the cautious option) is known and left for M6 calibration. Still a slice fixture, not a national distribution. |
| 2026-12-09 | **Compressed year: four owner answers** (`COMPRESSED_YEAR.md` §7, Q3, Q4, Q5, Q7). (Q3) The year's decisions **also leave a disclosed conduct mark** that feeds the Awakening; the tutorial dungeon is no longer the only writer of conduct. New rules, tests and a save change are accepted. (Q4) Sacrifices are recorded in a **dedicated obligation ledger** (new rules, schema and save change), not a read-only view over receipts. (Q5) A 35 to 45 minute pre-Awakening lead is acceptable for a blind-test session. (Q7) The slice does **not** chain weeks: the compressed year **waits for the real season/year compression** planned for M5, so that system is pulled ahead of the slice lead-in, and P5-07/08 checkpoints and blind testing (M4-20) wait on it. Q1, Q2, Q6 and Q8 remain open. |
| 2026-12-09 | **Phase 6 decisions** (owner, answering `PHASE6_PLAN_2026-12-09.md` "Questions for the owner"). (Q1, Q2) The compressed year has **five decisions plus one optional final one, anchored to calendar dates**; days without orders use the disclosed default of attending school, keeping the household rota and sleeping, and any uncovered consequential choice still stops the year. (Q8) A **care-home version of the ten-day countdown obligations is built before blind testing**, so rank 0 has parity. **Conduct weighting:** year and dungeon conduct take **equal, bounded shares** when both are observed, normalised over observed sources only, within the existing fixed capability budget. **Sacrifice definition:** only an accepted or assigned, disclosed commitment can be sacrificed; a foregone optional activity is not an obligation. Q6 (replay-derived reference lives) and the certification resources (hardware, eight testers, session allowance) remain open. |
| 2026-12-09 | **Phase 6 contract answers** (owner, on `PHASE6_CONTRACT.md` "Needs owner"). (1) The compressed year's decision dates are accepted: Mon 2 Jun 2042 20:00, Sat 19 Jul 18:00, Fri 14 Nov 16:00, Mon 1 Dec 19:00, Mon 5 Jan 2043 19:00, and the optional Sat 17 Jan 2043 09:00. (2) A missed deadline is recorded as **missed**, separately; a **sacrifice** is only a chosen release of a commitment. (3) **Every origin has three ten-day countdown obligations**: family households without an adult sibling gain a third (to a parent or guardian), alongside the new care-home obligation. (4) An older save already past the first decision date cannot start the compressed year and continues in ordinary play. |
| 2026-12-25 | **Realistic 3D now, and real fight scenes** (owner: "make this games fully with proper realistic 3d instead of blocks also plan properly with functionlity fight scenes"). Supersedes voxel blocks for the whole of development (2026-09-23), stylised final art (2026-09-20) and the real-art-after-completion clauses of 2026-09-28. Every visual is built as realistic 3D during development, area by area; a block remains only as a temporary fallback for an ID with no art yet. M9 becomes art completion and final acceptance, and its three tests run on each area as it lands. Unchanged: asset IDs, collision and gameplay data independent of meshes, first person by default with third person at any time, real metric scale, dignity, provenance, no real people or brands, and freedom never to fight. **Defaults chosen by the project head, open to the owner's correction:** Lumen and Nanite within measured budgets and with a tested lower setting; World Partition stays out; MetaHuman permitted for principal characters but not required; the first fight is a supervised padded bout at the neighbourhood club, then the tower's ridge sentinels, each with a non-combat route. Still open: content rating, target hardware, art storage and Android. Plan: `REALISM_AND_COMBAT_PLAN.md` |
| 2026-12-29 | **Real Kolkata at full size, with Gate towers** (owner). Built from real map data, 854 km², replacing the "no OpenStreetMap yet" working decision. The processed street map is shared under ODbL with a credit; story, code, art, Nabapara and Gates stay outside it. A **Gate tower** is a real National Gate Authority containment structure around a rift, at up to 14 sites, 36 m to 179 m, highest rank B; the examination tower stays virtual. One stands on the Maidan, with no soldiers, no fighting there and nothing of the fort shown. Playable dungeons are designed on paper now and built after the city. Fourteen graphics effects are required (`Kolkata/GRAPHICS_TARGETS.md`). Unreal 5.9 replaces 5.8. *Working decision, not yet confirmed by the owner: Nabapara sits beside the Chitpur canal in the north.* Details: `KOLKATA_CITY_PLAN.md` |
| 2026-12-29 | **Story and powers** (owner: "awakening happen as at the age of 18 all nation together so that they can go for university enterence exam for everyone fair chance before that they can practice virtual duneon in school … towwwer is the way for massive gain ---infinite tier each floors having monster and bossess … scietific+magic +indian classes , like mageengineers various types"). (1) **The Unified Awakening happens at 18, for the whole nation together,** before the university entrance examination. This supersedes the Class XI awakening at 16 to 17. (2) **Before it, students practise in a virtual dungeon at school.** (3) **The Tower is endless,** its floors hold monsters and bosses, and it is the main way to grow strongly. This supersedes the strict growth limits of `AWAKENED_GRADES.md` where they conflict. (4) **Awakened people have classes** that join science, magic and Indian traditions, with many kinds of mage-engineer. This supersedes "a profile, never a class". (5) **Status windows** show class, stats and awakening. (6) Proper classrooms, and metro, trams and buses in realistic 3D, with the graphics targets already set. Unchanged unless the owner says so: the awakening cannot be refused, fighting is never forced, one examination sitting per life. Dates, saves, tower rules and the class list are being designed; no code follows this yet. |
| 2026-12-29 | **Answers on story and powers** (owner). (1) **Longer school life:** start at 16 on 2 June 2042, but fewer time skips and more daily life before the awakening at 18. (2) **Full class powers count in the entrance examination.** The designers' advice for equal tools was declined; all classes must therefore be balanced for the examination. (3) **Tower defeat** (owner's words: "pulled out and entry bans deepending on floors higher floor entry bans time increase level drops as well and equipment also drops"): the climber is pulled out alive; an entry ban that grows with the floor; levels are lost; equipment drops. (4) **The proposed secret of copied people was not accepted;** the owner asked for other ideas. Nothing in the story may depend on it. |
| 2026-12-30 | **The central idea of the story is the owner's own** (owner's words: "the tower is connected to all other dimensions also like many relams(get relams means 14 lokas they also get to the tower and their are competition with them after 100 floors humanity highest floor is 21 by usa folled by india china france russia 20 floor )"). (1) The Tower is joined to other dimensions: **fourteen realms (lokas)**, whose peoples also climb it. (2) **Above floor 100 humanity competes with them.** (3) **Humanity's record at the start is floor 21, by the USA; India, China, France and Russia follow at floor 20.** The three proposed secrets and the copied-people secret are all dropped. Supervisor's reading, open to correction: our world is one of the fourteen; the realms are original peoples and places, and no deity, scripture or sacred place is used as an enemy, a class or loot. |
| 2026-12-30 | **Kolkata is a renewed city.** Owner: "kolkata should be super asthetic cleans alongs with renovated historical buildings", with "dungeon and monster new energy". Clean streets, restored historical buildings, beautiful by day and night, with Gate energy visible in city life. This replaces the grimy, faded look as the default; age shows in form and craft, not dirt. The full graphics list of 2026-12-29 stays required in the city itself, not only in test scenes |
| 2026-12-30 | **North and Central Kolkata first.** Owner: "instead of whole kolkata first focus on north+central kolkata--- like dhartola, mohakoron, moidan. and some north kolkata how with 20years development it changes into modern city while conserving their history". Finished-quality work starts in Dharmatala, Mahakaran with Lal Dighi, and the Maidan, then selected North Kolkata streets. Look: twenty years of modern development with the history conserved. The rest of the map stays plain until these are done |
| 2026-12-31 | **Schools are 2042 high magitech, not old colonial buildings.** Owner: "SCHOOL ARE NOT UPDATED IT IS 2040 WITH HIGH MAGETECH WHY LIKE 1900S SCHOOLS". The look is `SCHOOLS_2042_LOOK.md`; teal energy may be bold on school campuses. Entry rules and facilities are unchanged. |
| 2026-12-31 | **Many schools, chosen by circumstances, on massive campuses.** Owner: "GIVE SOME FOCUS ON 10+ SCHOOLS WHICH WILL BE APPLICABLES FOR VARIOUS LEVEL FINANCIAL DATA AND HIS SCORES PHYSICAL STATS ETC GOVT ALSO HAVE GOOD SCHOL BUT MOST ELITE SCHOOL MAINLY FOR ACCEPT RICH KIDS , ALSO SCHOOL PREMISE WILL MASSIVE EVEN IF THERE ARE GOVT SCHOOL AND PRIVATE ONE SUPER MASSIVE INCLUDING ALL FACILTIES". So: at least ten schools; entry depends on household money, marks, physical ability and talents; excellent government schools exist; the most elite schools mainly admit rich families; every campus is massive with all facilities, private ones larger still. |
| 2026-12-30 | **The owner's pictures set the standard.** Owner, about six daytime pictures of a restored Kolkata: "i want this level of things". Targets and corrections are in `Docs/Kolkata/OWNER_PICTURES.md`. Victoria Memorial, a restored riverfront with electric ferries, and the College Street bookstalls join the first places |
| 2027-01-01 | **The living city comes before the people-and-graphics pass.** Owner: "before steps into the graphics also make modern neighhood malls markets metros buses full pledge citie npc logics and mix of ultra modern and traditional well mentained kolkata the part we are making first". So: modern neighbourhoods, malls, markets, metro, buses and full NPC logic, in the North and Central Kolkata part already chosen first, mixing ultra-modern buildings with well-kept traditional ones. Order of work set by the head: the running schools job up to its first two campuses, then this, then MetaHuman people and the graphics pass; the other ten campuses follow later. Plan: `Docs/Kolkata/LIVING_CITY.md`. |
| 2027-01-01 | **Living city answers** (owner). (1) **A tall glass mall**, not the sunken garden mall the head recommended; it needs its own site. (2) **Clock:** one game minute lasts 10 real seconds while walking outdoors, everywhere. (3) **Comfortable families may start in Jhilmil Para** once it is built, as a later addition; Nabapara stays the normal start. (4) **Pay:** the flat 35 rupees an hour was declined: "no depend on jobs also currency need revamp as dungeons are there make some ideas". Pay depends on the job, and currency is to be redesigned around dungeons; ideas go to the owner before anything is built. |
| 2027-01-01 | **Energy stones and the rupee** (owner's own design, replacing the head's three ideas): "as tower energy energy stones(use for electricity) only obtained from tower and dungeon of gate so cureency is interconnected inr still active world tower level till did not reach relam competitions". So: energy stones come only from the Tower and Gate dungeons; they make the electricity of the city; their value and the rupee are connected; the rupee stays in use up to the level of the realm competitions. Head's reading, to confirm: from the realm competitions (after floor 100) stones are what the realms trade in. |
| 2027-01-01 | **Dungeon work pays much more; students may not enter** (owner, choosing "climbers earn much more"): "b is true but students do not have permissions also many dungeon related works like material handling equipments sorting etc parttime can be done. but without talent awakening at 18 u still cannot create or repairs weapons with stats or create potions(amriitoo ultimate potions)". So: climbing is the highest paid work because of the danger; students have no permission to climb or enter dungeons; safe part-time work around dungeons (handling materials, sorting equipment and similar) is open to them; making or repairing weapons with stats and making potions needs a talent awakened at 18; the ultimate potion is Amrito. |
| 2027-01-01 | **The tall glass mall stands on Chittaranjan Avenue and may be taller** (owner, choosing it over two Chowringhee versions of 54 m and 41 m). |
| 2027-01-01 | **The awakening gives everyone the licence.** Owner, asked whether university students may climb: "after awakening everyone got licence to enter also the colleage entrence exams". So: before the awakening nobody may enter a dungeon or climb; from the awakening on (10 June 2044) every awakened person holds a licence to enter the Tower and Gates, and may sit the college entrance examination; university students may climb in their free time. This replaces the head's rule that the door opens only after the examination. |
| 2027-01-01 | **Rupees stay the money at home after floor 100; stones are for realm trade.** Owner: "options A but that is so far future no need to do anything for now just make sure we can switch easily". Build nothing for it now; only keep the kind of money a changeable setting in the data and saves, never fixed in code. |

---

## 11. What exists today

**As of 2026-09-28**, built, compiling on Unreal 5.8 and covered by the portable test suite (225,395 creation checks, 16,857 clock checks): character-creation rules (ledger, households, rank-0 care, opening-home plan); an engine-neutral appearance record; save rules for three JSON slots at schema version 4 with migration from 1–3 and resume points; the game clock; and the `UPWCharacterCreatorSubsystem` bridge that reads and writes the slot files.

**Out of date since the first playable releases; see `STATUS.md` for what exists.** Nothing was on screen at that date. The flat Slate front end was deleted on 2026-09-28 (§10) before it was ever verified in a launched window. No world, room, character model, NPC, activity or gameplay exists yet. The CC0 furniture packs in `Content/Fab/Downloads/` are superseded by the block approach.

---

## 12. Open questions for the owner

~~**A. Supernatural participation.**~~ **Answered, 2026-09-25:** the awakening is universal and involuntary and cannot be refused; everything after it is optional (§1, §4 Phase 3).

~~**B. The thirty nations.**~~ **Answered, 2026-09-25:** fifty real countries as alternate-world versions of themselves, with real cities and places. People are invented or inspired, never real. Institutions, organisations, companies, power blocs and incidents stay fictional, and no real-world conflict is depicted directly. See `GLOBAL_WORLD.md` §8. **The owner still confirms the proposed roster of fifty** before M3-10 authors it as data.

**C. Legacy play.** When the character's life ends, may the player continue as a child or successor?

**D. Adult relationships.** Romance, marriage and children for adult characters — in scope, and at what depth? Adult/minor romance and explicit content remain excluded. The rest of the family, care and household foundation is specified regardless (§6).

**E. Content rating.** Teen or mature? This decides how the criminal path, violence and Gate casualties are shown.

**F. Starting cities.** Kolkata only, or eventually a choice of Indian cities or other nations?

**G. Language.** English interface with Bengali and Hindi in the world, or full localisation — and when?

**H. Business model.** A one-time premium purchase is assumed; no paid progression under any model.

*Proposed 2026-11-22 (`PHASE5_PLAN_2026-11-22.md` §4; P5-01). Open, not answered; the recommendations are the proposer's, pending the owner.*

**I. Late examination entry.** Ratify or replace the implemented 60-minute window (opens 06:00, inclusive through 07:00, common finish cap preserved, reduced outside allowance). Canon specifies simultaneous entry and an equal countdown but is silent on lateness; confirm it cannot buy extra preparation. Blocks P4-08 late-boundary acceptance and release wording. *Answered 2026-11-22 (§10): keep the 60-minute window.*

**J. Annual sitting date and eligibility.** Ratify or replace the implemented 2 February, 06:00 every year (only 2 February 2043 is fixed in canon) and age 20 or under at sitting opening, no entry at 21, missed sittings preserve a later opportunity. Resolve calendar and holiday presentation without silently changing dates. *Answered 2026-11-22 (§10): one sitting per life; later sittings on 2 February, 06:00, only after a single deferral or for a student not yet awakened.*

**K. Retake improvement and history.** What a year's new study contributes, whether best or latest credentials govern offers, and whether declining this year stays reversible. Recommend keeping historical achievements and an optional later sitting. Working rules only so far. Blocks retake-progression claims, P5-03, P5-05 and M5-04. *Answered 2026-11-22 (§10): no retakes; entering, declining or missing the window uses the one sitting.*

**L. Social and institutional consequences and offer depth.** Approve the six week outlines in `POST_EXAM_WEEK.md`, in particular bottom and withdrawn dignity, changed peer and mentor access, and the line between an enquiry and admission or funding. Decide which support is actually awarded now. Blocks P5-01/04/05 and M4-13.

**M. Slice start and certification resources.** Carry R6 into this list: prepared late-year save or compressed latent span. Recommend a disclosed prepared late-year life plus a short playable lead-in. Confirm R4 hardware and budgets, eight blind testers and owner sessions. Blocks P5-07/10 and M4-16, M4-18 to M4-21. *R6 answered 2026-11-22 (§10): a compressed year. R4 hardware, budgets and blind testers remain open.*

**N. First adult routes.** Choose the three ordinary careers and one path for M5-06. Recommend deciding after observing the six-week slice; a choice now does not authorise breadth expansion before the repetition gate. Blocks later M5 career content.
