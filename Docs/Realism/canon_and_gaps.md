# Product canon and unfinished functionality

Read from the live checkout `C:\Users\Administrator\Documents\GitHub\Perfect-World` (branch `integrate/ui-phase1-lane-week`, HEAD `9bab1d8`, plus uncommitted work) and the branch `docs/p601-contract` (`09ccb04`). Read only: nothing built, run or changed. Paths are under `Docs/` unless they start with a folder name.

**Labels.** "Absent" = searched for and not found. "Code present" = source exists; it is not a claim that it works. "Packaged PASS" = recorded in `STATUS.md`, not re-run here.

**Authority caveat.** The direction change of 2026-12-25 reached this report through a workflow brief. No repository document records it and this reader has not seen the owner's own words. The wording in sections 1 and 6 is a **draft for the owner to confirm**, especially "photoreal", MetaHuman, and what happens to Android and low-end hardware.

## 0. Headlines

1. **Decision-log authority is highest** (`GAME_PLAN.md:5`: owner decisions in §10, then `VISION.md`, then the plan). One new §10 row lawfully supersedes everything in section 1. Until it exists, an agent following `AGENTS.md` will correctly refuse this work.
2. **The roadmap's art pipeline was never built.** M1-08 to M1-11 (style kit, baker, resolver, skeleton) are absent from `Source/`. Asset IDs exist only as 45 JSON records and a portable validator. The visible world is hard-coded engine cubes. "Swap the art behind the ID" is therefore not available: **the resolver must be written first.**
3. **ROADMAP statuses are stale.** Much marked "not started" is playable in v0.9.7-alpha (lane, school, awakening, countdown, tower panel, results, post-exam week). Section 3 corrects them.
4. **Combat has no rules, no space and no recorded owner verdict** (M4-05 open, `PHASE5_PLAN_2026-11-22.md:24`). The tower is a panel of choices.
5. **Year relationships and threads are not saved.** `WorldState.h` (members at :121-189) has no `RelationshipBook`, `ThreadSet`, `SchoolLifeState` or `EventLog`; the modules exist but no Unreal code uses them.
6. **There is no audio at all**, no FOV, sensitivity, blur or text-scale setting, and no string table. Reduced motion is the only presentation setting (`Source/PerfectWorld/Public/PerfectWorldPresentationSettings.h:14-21`).

## 1. Canon that conflicts with the new direction

### 1.1 Must change (blocks the work)

| # | File:line, section | Quoted phrase | Proposed replacement |
|---|---|---|---|
| 1 | `GAME_PLAN.md:94-98`, §3 | "Voxel blocks for the whole of development" ... "Real art arrives at M9" | **Heading: Realistic 3D, built during development.** "Every visual is realistic: physically based materials, real proportions, natural light. Real art lands area by area behind asset IDs. A block or plain shape is a temporary fallback only, never the look." Keep the generated-terrain exception for *layout*; its visuals become kits |
| 2 | `GAME_PLAN.md:101`, §3 rule 4 | "Block characters are cuboid parts on the standard Unreal humanoid skeleton" | "Characters are skinned meshes on one frozen humanoid skeleton. Skeleton version and proportions are frozen before the first character ships" |
| 3 | `GAME_PLAN.md:102`, rule 5 | "tested in blocks" | "tested on the fallback shape and on real art" |
| 4 | `GAME_PLAN.md:103`, rule 6 | "exercised with synthetic block loads" | "measured with real assets on named hardware (R4)" |
| 5 | `GAME_PLAN.md:118,124`, §3 | "a block-face expression vocabulary", "block interior test suite" | Same vocabulary as facial poses; same suite in real art |
| 6 | `GAME_PLAN.md:282`, §8 M9 | "Art integration" as the first art milestone | "**M9 Art completion**: coverage, provenance and final acceptance." The three tests stay and run **per area** from now |
| 7 | `GAME_PLAN.md:285`, §8 | "block-era comfort and emotional findings are retested at M9" | "Findings made in blocks are retested when that area receives realistic art" |
| 8 | `GAME_PLAN.md:304`, §10 2026-09-20 | "stylised final art, **not** MetaHuman" | Leave the text; append "*(superseded 2026-12-25)*" |
| 9 | `GAME_PLAN.md:310`, §10 2026-09-23 | "**Voxel block visuals for the whole of development**" | Same annotation |
| 10 | `GAME_PLAN.md:317-318`, §10 2026-09-28 | "Full shift to 3D block gameplay"; "Real art is still added after the game is complete (M9)" | Annotate the art clause only. World scale and deletion of the flat front end stand |
| 11 | `AGENTS.md:22`, Product truth | "**Voxel block visuals for the whole of development.**" | "**Realistic 3D now** (owner, 2026-12-25). Gameplay never depends on meshes; everything visual is referenced by asset ID" |
| 12 | `ROADMAP.md:46`, §1.4 | "No Lumen, Nanite, World Partition or MetaHuman" | "Lumen and Nanite allowed within the budgets, each with a tested lower setting. MetaHuman per the §10 row. No World Partition: the project streamer stays" |
| 13 | `MASTER_PLAN.md:73,96,115` | "No MetaHuman, Lumen, Nanite..."; "Fully 3D stylized" | Dated note pointing to §10; World Partition ban stays |
| 14 | `MASTER_PLAN.md:36,70` | "fully 3D, stylized"; "stylized characters" | "realistic" |
| 15 | `MASTER_PLAN.md:49`, scope table | "this is not a character-action game" | "Combat is a full, optional activity with authored fight scenes. The game stays a life simulation." Also note :68 "not a second combat campaign" still limits real Gates |
| 16 | `SYSTEMS.md:350`, §7 | "No Lumen, Nanite, World Partition or MetaHuman" | As row 12 |
| 17 | `SYSTEMS.md:334-344`, §7 | "block visuals, 1080p60"; "≤ 2 M (a block is 12)" | Re-derive after measurement. `ASSET_PIPELINE.md:298-308` already has a final-art column (14 ms GPU, 2,500 draws, 4 M triangles, 2.0 GB textures): use it as the starting budget and drop the half-for-blocks rule (:310) |
| 18 | `ASSET_PIPELINE.md:9-98`, §1 | "No bevels, smoothing, normal maps or photo textures" | Replace §1 with a realism guide. **Keep** :29 reference dimensions, :73 reserved Gate colours, :88-92 camera, targeting, text and sign rules, :94-98 tone |
| 19 | `ASSET_PIPELINE.md:77`, §1.5 | "There is no Lumen, ray tracing or lightmap baking in the baseline" | "Dynamic global illumination by Lumen, with a tested non-Lumen setting. Lighting stays fully dynamic" (the sun moves 15° per real minute, so baking is still ruled out) |
| 20 | `ASSET_PIPELINE.md:83` | "Lumen may later become an optional Windows 'high' setting; nothing may depend on it" | Keep the last clause: gameplay readability must hold at the lowest setting |
| 21 | `ASSET_PIPELINE.md:104`, §2.1 | "`skeleton.humanoid@1` is the UE 5.7 mannequin skeleton" | Name the 5.8 skeleton actually shipped; hash and freeze it. Decide whether MetaHuman retargets to it |
| 22 | `ASSET_PIPELINE.md:174` | "Procedural until real animation exists" | Real locomotion, contact and combat animation; procedural only as fallback |
| 23 | `ASSET_PIPELINE.md:372-392`, §12 | milestone table; decisions 2, 4, 5, 7 | Move import route, provenance and invariance harness (M4/M5) to first. Decision 7 ("real art only after the game is complete") is closed; decision 6 (**art storage**) becomes urgent |
| 24 | `ASSET_INTEGRATION.md:137-160`, §9 | "Freeze. After the M8 gate, tag `art-baseline`" | "Record a baseline before each area's art wave; run tests (a), (b), (c) per wave" |
| 25 | `AWAKENING_AND_EXAM.md:131`, item 6 | "**fully 3D, stylized, not photoreal**; MetaHuman was considered and rejected" | "Realistic 3D (owner, 2026-12-25)." The rejection gave two reasons: style (now void) and **cost for a large cast and Android (still true)** |

### 1.2 Follow-on edits (same meaning, no new decision)

| File:line | Phrase | Change |
|---|---|---|
| `GAME_PLAN.md:142` | "Appearance (block character, orbit camera)"; :239 "block renderer"; :249 "block cities"; :273-274 "block test map", "Walkable block world" | realistic equivalents |
| `ROADMAP.md:112,149,162-178,227-296,312` | M1-08/09/11, "cost proxies", "block office", M4-18 "with blocks and with proxies" | see section 3; IDs never renumbered |
| `ROADMAP_LATER.md:85-100` | "replace every block placeholder with real art" | M9-01 to M9-04 move forward; M9-05/06 run per area; M9-07 to M9-10 stay |
| `SYSTEMS.md:232` | M9 "Resolver swap only" | "Art completion" |
| `SYSTEMS_CATALOGUE.md:317-320,326,330` | "one contextual action and one derived ability"; "block arms"; "block characters rigidly skinned" | widen combat per the combat design; skinned arms and meshes |
| `CHARACTER_CREATION.md:5,50,53,57` | "block character editor"; "final stylised"; sliders "deferred" | Realistic editor. Proportion and face sliders become possible but need an `AppearanceRecord` change, so stay deferred until ordered |
| `WORLD_SCALE.md:3,19,27,73` | "block cities"; "Real art (M9)"; "instanced block meshes" | building kits on the same generated plan |
| `DEVELOPMENT_WORKFLOW.md:11,15,189,191,258` | "once M9 begins"; "do not do it earlier than the milestone calls for" | Art is current work. :15 stands: agents do not give the final verdict on look or feel |
| `INDIA_WORLD_BIBLE.md:170` | "final art at milestone M9; ... block characters" | references apply now |
| `VISION.md:64`, `README.md:3,7,18,26` | "Voxel placeholder style", "3D block-world", "Real stylised art" | README:26 "Nothing is on screen yet" is also simply out of date |
| `ART_PROVENANCE.md:37-41` | "block placeholders replace the downloaded packs" | dated superseded note |
| `PLAYER_GUIDE.md:349-350`, `UI_FRONTEND_SPEC.md:3,107,133` | "Voxel Block Art Style"; "voxel vignette" | update when the build changes |
| `SLICE_TEST_KIT.md:15,94,153,161,170` | "Everything is made of plain blocks. That is intentional" | rewrite before any tester sees realistic art |

House rule: mark superseded text, do not delete it silently (`DEVELOPMENT_WORKFLOW.md:268`).

## 2. Canon that stands and shapes realistic art and combat

| Theme | Rule | Source | Consequence |
|---|---|---|---|
| **Fighting optional** | "A player may never fight anything and still have a complete, deep, dramatic game" | `GAME_PLAN.md:34,49-51`; `VISION.md:11,44` | Every fight needs a full non-fight route with the same ceiling. No required fight in the tutorial, tower or street |
| **No lesser path** | Combat floors are one of six types; common judgement never contains combat | `AWAKENING_AND_EXAM.md:81-94`; `PATHS_AND_PROGRESSION.md:34` | Winning a fight must not outscore evading. No kill experience (`SCHOOL_AND_PROGRESSION.md:148`) |
| **Tower is virtual** | "Failure costs rank, not life" | `AWAKENING_AND_EXAM.md:77` | Defeat = ejection or standby. **First fights belong here** |
| **Real Gates are lethal-feeling** | "must never be balanced like the tower"; harm up to hospitalisation, no permadeath | `AWAKENING_AND_EXAM.md:109-119` | Needs an injury system first; not a first fight |
| **Tutorial** | No powers inside; "tests character, not capability"; cannot fail or be refused | `AWAKENING_AND_EXAM.md:65-69` | No combat gate in Awakening |
| **Age** | Player exactly 16; hunters are "licensed adult Hunters" | `CHARACTER_CREATION.md`; `INDIA_WORLD_BIBLE.md:126` | Realism makes this a photoreal minor. Modest practical dress, no gore on minors, no sexualised framing, no paid Gate work |
| **Violence display** | No gore, no ragdoll comedy; injury by bandage, posture, limp and sound; violence "readable by wind-up and posture" | `ASSET_PIPELINE.md:97-98` | Carry over word for word. Tag scenes `tone.violence`, `tone.injury` and capture them for owner review |
| **Realism warning** | "detailed art can make cruel what blocks made tolerable" | `GAME_PLAN.md:128` | The **presentation bible is absent** (R9 has no author). Write it before fight and injury art |
| **Dignity** | Poorer homes and the children's home get equal care, "never a grime filter" | `GAME_PLAN.md:45`; `ASSET_PIPELINE.md:97` | Wear means used and maintained, not squalid |
| **Bystanders** | Crowds are never "disposable combat scenery"; no stealing parked vehicles | `INDIA_WORLD_BIBLE.md:152` | No civilian targeting |
| **Camera** | First person default, third at any time; one shared reach and targeting rule | `GAME_PLAN.md:107-112` | Fights must work in both. No forced cinematic the player cannot leave |
| **Comfort, access** | No cosmetic head motion, reduced shake; meaning never by colour or face alone; no shooter dexterity for everyday actions | `GAME_PLAN.md:112,119,122` | Motion blur, bloom, camera kick and grain need switches. Tells need shape, sound and timing |
| **Assists are free** | Aim help and combat damage settings never cost points or achievements | `CHARACTER_CREATION.md:208` | Offer a non-action way through every fight |
| **Kolkata accuracy** | Named human cultural review for Bengal-specific items; AI lettering removed; no single style of poverty | `ASSET_INTEGRATION.md:98-107`; `INDIA_WORLD_BIBLE.md:186-190` | Generic Western interior packs are not acceptable as final. Schedule review R8 now |
| **Religion** | Never in enemy, loot or Gate kits; not dungeon entrances | `INDIA_WORLD_BIBLE.md:144` | Applies to props, effects and ability names |
| **No real people or brands** | No likeness, logo, trade dress or named artist style | `ASSET_INTEGRATION.md:100-102`; `GAME_PLAN.md:316` | Applies to scans, MetaHumans, cars, phones, signs |
| **Provenance** | Every AI asset has tool, prompt, terms, edits and a human reviewer; "An AI agent may prepare a record, never approve one" | `ASSET_INTEGRATION.md:72-107` | Record engine-supplied assets too. Unclear licence = `ship_blocked` |
| **Asset IDs** | Permanent; gameplay stores IDs, never paths | `ASSET_PIPELINE.md:182-208` | IDs must not contain style words |
| **Collision is data** | "visual components have collision disabled" | `ASSET_PIPELINE.md:323`; `GAME_PLAN.md:100` | Art swaps leave reach, saves and packaged walks unchanged. Combat hits need their own data volumes |
| **Real metric scale** | Door 2.10 m, storey 3.0/3.6 m, school bay 4 m | `ASSET_PIPELINE.md:29` | Model to these numbers |
| **Rules in the core** | Integer, deterministic, no mirrored math in UI, no change from a frame tick | `SYSTEMS_CATALOGUE.md:317-320`; `GAME_PLAN.md:241` | Combat maths goes in a portable module; Unreal reports contacts |
| **Gate look** | Teal/violet reserved for Gates and awakened effects, backed by shape and sound | `ASSET_PIPELINE.md:70-73`; `INDIA_WORLD_BIBLE.md:172-174` | Keep as grading and effects rule |

## 3. Functionality gaps, M0 to M5

**What counts as the loop:** create a character, wake at home, live a school day, reach Awakening, spend ten days, sit the tower **with fights and non-fight routes**, see results, live the following week, save and continue.

### 3.1 Rows marked open whose code is present (do not rebuild)

| Row | Live state | What is still missing |
|---|---|---|
| M1-13 controller | Playable, both cameras, packaged walks | 20-toggle check, owner's feel verdict |
| M1-15, 16 entry and clock | Playable; Continue covered by packaged scenarios | `MAP_Nabapara` absent: world is spawned by code, no maps in `Content/` |
| M1-17, 20 interaction, talk | Playable | overlap-room parity test; choices saved |
| M1-19 phone | Pause-menu panels, map and quests exist | **Phone itself absent** |
| M1-21, 22 home, lane | Playable (cubes) | Audit 0, budgets, owner acceptance |
| M1-23 creation, title | Playable | **No appearance page; player's saved appearance is never drawn** |
| M2-13, 15 school, structures | Playable; lesson scenario passes | teacher and classmate faces, distinctness check |
| M2-10 relationships | Module done (row says "not started" and done together) | not in `WorldState`, not saved |
| M3-15 week planner | Panel exists; `SchoolWeekResolve` command exists | full drop-in-any-day flow and recap unproven |
| M4-06 to M4-09 | Awakening, countdown, exam and withdrawal have packaged PASS | row-level evidence listed in `PHASE5_PLAN_2026-11-22.md:25-28` |
| M4-10 to M4-12 | 3 floors, 9 routes, 15 scenarios **as panel choices** | **no playable space**; both-camera completion |
| M4-13, 14 | Six post-exam weeks merged; v0.9.5 21/22, v0.9.7 22/23 scenarios PASS | owner judges the bottom result worth playing |
| M4-17 | Session log and draft kit exist | session-log scenario needs a screenshot step (`STATUS.md`, 2026-12-09 checkpoint, :2468-2472) |

### 3.2 Ranked gaps needed for "a complete loop with fight scenes"

| Rank | Row(s) | Gap | Depends on | Needed? |
|---|---|---|---|---|
| 1 | none (environment) | Unreal is not installed; no Rung 2+ possible | engine restore, disk space | **Yes, blocks all visual proof** |
| 2 | M1-10 (with M1-09, M4-15) | Asset resolver, import route, provenance check. Absent | realism decision row | **Yes** |
| 3 | M1-11 | Frozen skeleton, skinned player and people, first-person arms, animation. Absent | 2, AP 2, MetaHuman ruling | **Yes** |
| 4 | M4-05 | Combat core plus feel test plus written GAS decision. Absent | portable part: nothing. Feel: 1, 3 | **Yes** |
| 5 | M4-09 to M4-12 | Tower as real spaces; fight playable on `tower.route.encounter`, evasion route equal | 3, 4 | **Yes** (one floor first) |
| 6 | M1-08 (rewritten) | Realistic materials, lighting, sky, exposure. Absent (`Config/DefaultEngine.ini:9-12` turns off GI, reflections, ray tracing) | 1, 2 | **Yes** |
| 7 | M1-14 | FOV, sensitivity, blur, shake, subtitles, text scale, hold/toggle, combat assists. Only key remap and reduced motion exist | none | **Yes** (fights without these break canon) |
| 8 | ASSET_PIPELINE §10; SYSTEMS_CATALOGUE audio | Any sound. Absent | 2 | **Yes** (tells must not rely on sight alone) |
| 9 | R9 | Presentation bible for violence, injury, poverty, minors. Absent | §12 E helps | **Yes**, a document |
| 10 | M1-12, M4-18 | Budgets on named hardware; two-hour run | R4, 1, 6 | **Yes** before any performance claim |
| 11 | M2-14, M3-12 | Teacher, classmates and cast recognisable without nameplates; expressions | 3 | **Yes** |
| 12 | M1-23 (appearance) | Appearance page and preview that match the in-world body | 3; AP 3 record gaps | **Yes** |
| 13 | P6-08/09 (M4-16) | Four slice checkpoints and selector | P6-06 | Yes for testing |
| 14 | P6-02 to P6-07 (part of M5-01) | Compressed Class XI year into Awakening | contract acceptance | Yes for the agreed slice start; the loop runs without it |
| 15 | M2-10, M3-06, M3-17 | Persist and play relationships, threads, year arcs | owner answer on contract §10 item 3 | Yes for story weight, not for the loop |
| 16 | M1-18, M2-16 | Hands, held items, contact; home activities | 3 | Partly: fights need grips |
| 17 | M1-24, M2-24, M4-19, M4-20, M4-21 | Gate runs, owner playthroughs, eight blind testers | all above | Certification |

### 3.3 Open rows that can wait

| Area | Rows | Note |
|---|---|---|
| Kolkata streets | M1-30 in progress, M1-31 | Portable tests pass; Unreal side **never compiled** (`STATUS.md:3-8`) |
| Realm | M1-28 | Real Gates only |
| Repetition gate | M2-20 to M2-23, M3-03, M3-04 | Still blocks M3-08 and any new use of a structure (`ROADMAP.md:81`) |
| Year content | M3-08, M3-13, M3-14, M3-16, M3-18, M3-19, M3-21 | |
| Nations, news | M3-10, M3-11 | M3-10 waits on the owner's roster |
| Culture | M3-20 | Not loop-critical, but **long lead time: book early** |
| Matrix, budget | M2-19, M2-22 | Bookkeeping |
| Injury and treatment | absent; pharmacy items are `unsupported_supply` (`PLAYER_GUIDE.md`, Known Gaps 5) | Needed before real-Gate fights, not tower fights |
| Adult life | M5-01 (beyond Phase 6), M5-02 to M5-14 | Formally locked behind M4-20/21 |
| Small known gaps | no 2043-44 school calendar; not-awakened late sitting has no in-game route; workshop and clinic sessions hosted at school | `STATUS.md`, 2026-11-22 checkpoint |

### 3.4 Dropped rows (ignore)
M0-02, 07, 09, 13, 14, 16, 17, 19, 20, 21, 23, 24. M0-15 lacks only the owner's look-around check. `M1-08` and `M1-09` in their block form should be marked *superseded*, with new lettered rows (for example `M1-08a`) as `ROADMAP.md:17` requires.

## 4. Phase 6 state and how to work in parallel

**State.** `PHASE6_CONTRACT.md` exists only on `docs/p601-contract` (`09ccb04`, 279 lines): "FROZEN PROPOSAL, revision 2, pending owner acceptance". astra's critique listed seven defects ("READY AFTER FIXES 1-7"); revision 2 claims all seven fixed. **No astra re-review is recorded.** "No P6 implementation order may start before the contract is revised and re-reviewed" (`STATUS.md`, 2026-12-09 checkpoint, :2468-2472). No P6-02 to P6-10 code exists. `STATUS.md` names two owner answers; contract §10 lists more (section 5).

**File ownership.** `P/` = `Source/PerfectWorldCore/Public/`, `I/` = its `Private/`, `G/` = `Source/PerfectWorld/Private/PerfectWorld*`.

| Phase 6 owns | Realism and combat own | Shared: one integrator, in sequence |
|---|---|---|
| New `P,I/SeasonResolver`, `YearResolver`, `SchoolYearContent`, `SchoolYearState`, `YearConduct`, `ObligationLedger`, `SliceCheckpoints` | New `CombatRules` and encounter content files, tests | `CMakeLists.txt` (1,056 lines, every core order edits it) |
| `P/AwakeningInputs.h`, `P/Awakening.h`, `I/AwakeningInputs.cpp`, `I/AwakeningSignals.cpp` | `P/AssetRegistry.h`, `Data/Assets`, `Data/Contracts`, new provenance data | `P/Commands.h`, `I/WorldReducer.cpp`, `P/WorldReducer.h` |
| `I/CountdownContent.cpp`, `I/CountdownRun.cpp`, `I/WorldCountdownCommands.cpp` | `G` lane, street, school, interior and awakening **visual commit** code; player, NPC and crowd figures | `I/ContentSchemas.cpp`, `Data/Content/manifest.json` and pinned content counts |
| `P/WorldState.h`, `WorldSave*`, `WorldHash*` (schema 15 / hash 11) | `Config/DefaultEngine.ini`, `Content/`, new editor module, `Tools/Art` | `STATUS.md`, `ROADMAP.md`, `GAME_PLAN.md` §10 |
| `G` SchoolYear, SliceSessionLog, LaneLifeSubsystem, LaneLifePersistence, CountdownContacts; `G/UI/SPWSliceCheckpointPanel` | `G` ExaminationLive and `UI/SPWExaminationPanel` for the fight hand-off | Unreal builds: one at a time, always |

**Rules for a clean split**
1. **Combat changes no save.** Fight state is transient; submit the outcome through the existing tower session command. Phase 6 then keeps the only schema bump. If combat ever needs saved data (injury, skills), join the 15/11 bump or take 16/12 afterwards, never both at once.
2. Art changes no layout data, capsule or collision, so P6-07's packaged scenarios stay valid.
3. Realism must not edit `LaneLifeSubsystem.cpp` (527 lines, already above the 500 limit) while P6-07 is open; add new files.
4. Appearance fields (height, lower garment, casual colour) are a **creation-schema** change: serialise with P6-06.
5. Start P6-02 to P6-04 as portable work once accepted; they need no Unreal, which suits the current engine outage.
6. Branches in flight: `realism/main` (`ca567d1`, snapshot of the owner's Kolkata work), `art/pipeline` (`3d2a560`: `Tools/Art/*`, `Scripts/pipeline/*`), checked out at `D:\PWWork\worktrees\w-real`.

## 5. Owner decisions still open

| Decision | Source | Blocks | Urgency |
|---|---|---|---|
| Confirm the direction row in section 6 | this report | all realism work | **now** |
| MetaHuman: hero cast, everyone, or none. Needs the owner's Epic sign-in and licence reading | `GAME_PLAN.md:304`; `engine_assets.md` §0 | skeleton freeze | **now** |
| §12 E content rating, teen or mature | `GAME_PLAN.md:347` | fight and injury art, news | **now** |
| R4 target hardware and budgets | `ROADMAP.md:95` | Lumen, Nanite, crowd size | **now** |
| R7 and M10-04 Android: keep as a goal? | `ROADMAP.md:98`; `ROADMAP_LATER.md:113` | realism ceiling | soon |
| Art storage; "Real art will not fit" the LFS quota (estimated 2-5 GB) | `ASSET_PIPELINE.md:361-364,391` | committing any art | **now** |
| R9 presentation bible author | `ROADMAP.md:100` | tone review | soon |
| R8 Bengali cultural reviewer | `ROADMAP.md:99` | final Kolkata art | soon |
| Enemy canon: no Gate creature is described anywhere | `combat_rules.md` §7 | any fight beyond tower constructs | before real Gates |
| Contract §10: (1) optional sixth decision leaves no conduct mark; (2) care-home and parent obligation text; (3) year choices change no relationships or threads, or order persistence; (4) equal weighting lets a thin dungeon halve the year's readings | `PHASE6_CONTRACT.md` §10 on its branch | P6-02 onward | soon |
| Q6 replay-derived reference lives; eight testers; session time | same; `GAME_PLAN.md:324` | P6-09, P6-10 | later |
| L post-exam consequences acceptance | `GAME_PLAN.md:363` | M4-13 | later |
| R5 repetition thresholds; R1, R3; fifty-nation roster | `ROADMAP.md:92-102` | M2-23, M1-21, M3-10 | later |
| §12 C, D, F, G, H, N | `GAME_PLAN.md:343-367` | M5 and later | later |

## 6. Proposed decision-log row (draft, owner to confirm)

For `GAME_PLAN.md` §10, appended after line 325:

> | 2026-12-25 | **Realistic 3D now, and real combat.** Supersedes the voxel-block decision (2026-09-23), "stylised final art, **not** MetaHuman" (2026-09-20) and the "real art after the game is complete" clauses of 2026-09-28. (1) Every visual is built as **realistic 3D during development**, area by area; blocks remain only as a temporary fallback for an ID with no art yet. M9 becomes art completion and final acceptance, and its three tests run on each area as it lands. (2) **Lumen and Nanite are allowed** within measured budgets, with a tested lower setting; World Partition stays out. **MetaHuman is permitted** where cost and licence allow, never for a real person's likeness. (3) **Combat is a full, playable activity with authored fight scenes**, starting in the virtual tower. It stays optional: every fight has a non-combat route with the same ceiling, defeat in the tower costs rank and not life, and combat gives no kill experience. (4) Unchanged: asset IDs, collision and gameplay data independent of meshes, first person by default with third person at any time, real metric scale, dignity, cultural review, provenance for generated art, and no real people or brands. (5) Still open: content rating (§12 E), target hardware (R4), art storage and Android (R7). |

**Edit order when confirmed:** §10 row and three annotations; `AGENTS.md:22`; `GAME_PLAN.md` §3 and §8 M9; `ROADMAP.md:46` plus new lettered rows; `ASSET_PIPELINE.md` §1, §2, §12; `ASSET_INTEGRATION.md` §9; then table 1.2. Correct `GAME_PLAN.md:329-333` ("Nothing is on screen") in the same pass.
