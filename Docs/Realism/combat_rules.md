# Combat, tower, awakening and ability rules: subsystem map

Read from the live working tree on branch `integrate/ui-phase1-lane-week`. Nothing was built or run. Paths are relative to the repository; `Core/P` = `Source/PerfectWorldCore/Public`, `Core/p` = `Source/PerfectWorldCore/Private`. Items marked **PROPOSED** do not exist; every number in a PROPOSED block is starting tuning, not canon.

## 0. In one page

- **There is no combat simulation.** No health bar, damage, stamina, poise, block, dodge, weapon, enemy type or encounter exists in rules or data. "Combat" is one enum value (`TowerMethod::Combat`) and a flag on four authored multiple-choice options.
- **One route of nine allows combat:** `tower.route.encounter`, floor 1. Its own method is Endurance. Combat earns the identical ceiling (6000 points for the whole climb).
- **Scores are derived by replaying choice IDs.** A save stores choice IDs plus numbers, and `ExamStateMatchesRunners` rebuilds the session from the IDs and demands equality. **A fight can therefore only be scored by naming an existing choice ID, unless save, hash and codec are changed.** This is the most important constraint.
- **The cheapest correct integration:** play the fight in Unreal on top of a new pure module, then submit the existing `tower.session.apply` / `Choose` with the combat choice (won) or the mistake choice (lost). Leaving the fight submits nothing, and the evasion choice stays available.
- **The tutorial dungeon has no fight, and canon says it must not.**
- **The docs already specify the shape** (`performance.resolve`, `PerformanceDef`, `EncounterDef`, `CombatRules`, "GAS stays a spike"). None of it is coded; only `CommandSource::Performance` exists, and it is unused.

## 1. What exists

| Thing | Where | What it does |
|---|---|---|
| `enum TowerMethod { Combat, Analysis, Endurance, Construction, Negotiation, Logistics }` | `Core/P/Tower.h:57-61` | Same order as `CountdownDimension` (`Core/P/CountdownContent.h:47-60`); `TowerTests::TestCountdownAlignment` pins it |
| `TowerRouteDefinition::AllowsCombat` | `Core/P/Tower.h:72-80` | True only for encounter |
| Route table | `Core/p/Tower.cpp:25-44` | Encounter: floor 1, Endurance, credentials Hunter and Athlete, "Read tells and reach shelter by evasion or engagement" |
| Hunter evidence without combat | `Core/p/Tower.cpp:30` | `tower.route.team_transit` also grants Hunter |
| Scoring constants | `Core/P/Tower.h:46-55` | 3 floors; 1000 depth per clear; quality 0..1000; 80:20 discipline/judgment; defeat -500; cohort 1000; outside cap 180 minutes; rate 250 permille |
| `ResolveTower` | `Core/p/Tower.cpp:197` on | Pure. Defeat is terminal and keeps earlier credentials. "No death/injury state exists" (`Tower.h:166`) |
| Hunter licence offer | `Core/p/Tower.cpp:63` | Decile 5 or better plus the Hunter credential; not gated by combat |
| `TowerRunnerChoice` | `Core/P/TowerSession.h:15-27` | MissionMinutes 1..60, Strain 0..4, Recovery 0..4, two metrics, `P405CombatOnly` |
| `TowerRunnerConditions` | `TowerSession.h:44-49`; computed at `Core/p/TowerSession.cpp:91-97` | Reserve = 4 + prep/250 + composure/500 (4..10); MinuteDiscount = prep/500 (0..2). **Reserve is the closest thing to health** |
| Ejection rule | `Core/p/TowerSession.cpp:156-168` | `Strain > Reserve` ejects the candidate |
| Combat preparation | `Core/p/CountdownProfile.cpp:23-35` | `skill.fitness` feeds Combat at divisor 200 (Endurance 60). "no combat skill exists yet, and the ten days cannot make a fighter" |
| `ConditionState` | `Core/P/Condition.h:103-111` | Energy, Hunger, Health, Stress, 0..100000. `HealthFloor` 20000 (`:41`); `HeavyExertion` comment mentions "a long dungeon fight" (`:72`) |
| `ComputeConditionEffects` | `Condition.h:119-135` | FocusPermille and PhysicalPermille, 500..1000, penalties only |
| Six attributes | `Core/P/LatentStats.h:54-62` | Body, Agility, Intelligence, Perception, Willpower, Charisma. Ten skills in `Data/Content/skill`, none for combat |
| `AwakenedProfile`, grades, `PowerDimension` | `Core/P/AwakenedProgression.h:27-102` | F..S; Output, Precision, Range, Duration, Perception, Coordination; 0..100000 centipoints. Awakening rating is at most 130 points (`Awakening.h:162-163`) |
| Ability grant | `Core/P/Awakening.h:250-263`; `Data/Content/ability_recipe/*.json` | Exactly one ability per life, Rank 1, origin `awakening`. Effect is prose only |
| Gate sites | `Core/P/GateSites.h`; `Core/P/Commands.h:62-91` | Rank and status only (contained, active, sealed). No occupants. Commands are System/Debug source only |
| Keyed randomness | `Core/P/RandomStreams.h:148-156`; IDs at `Core/p/RandomStreams.cpp:9-10` | Streams: opportunity, tower, ambience, crystallisation. No combat stream |
| `CommandSource::Performance` | `Core/P/Commands.h:24-32` | Declared, **never used** |
| Fairness check on scenario content | `Core/p/TowerScenarioContent.cpp:292-295` | Applies to every tower record |

**Absent:** `CombatRules`, `EncounterDef`, `PerformanceDef`, `PerformanceResult`, `performance.resolve`, `EncounterResolved`, damage, stamina, poise, block, dodge, hit reactions, weapons or tools, enemies, ability execution, cooldowns, ability numbers, `Injuries` in Condition (listed as future in `Condition.h:16-19`), combat skill, `gate.join`, licences as state, real-Gate missions. The M4-05 combat spike is "not started" (`Docs/ROADMAP.md:282`).

## 2. How a combat choice is represented and scored today

### 2.1 Pipeline

`Data/Content/tower_scenario/*.json` -> `LoadTowerScenario` (`Core/p/TowerScenarioContent.cpp:189`) -> `P405Adapt` (`Core/p/TowerRunnerContent.cpp:12-52`) -> `TowerRunnerCatalogue` -> `ApplyTowerSession` (`Core/p/TowerSession.cpp:99`) -> `P401ApplyExamChoice` -> `WorldSim::ApplyExamCommand` (`Core/p/WorldExam.cpp:280`) -> `ResolveTower`.

1. **Open.** `TowerSessionCommand{OpenRoute, RouteId="tower.route.encounter", Method=Combat}`. Accepted because `AllowsCombat` (`TowerSession.cpp:125`). The scenario variant is drawn by `P404BSelectRouteScenario` from (world seed, route, sitting).
2. **Choose.** `{Choose, Runner, Beat, ChoiceId}`. `P405CombatOnly` choices are refused and hidden when the route was opened with Endurance (`TowerSession.cpp:153`, `:215`). **A run opened as Combat still offers every evasion choice**, so a player can stop fighting mid-route.
3. **Finish.** Each metric is a sum divided by the beat count (`TowerSession.cpp:164-166`).

### 2.2 Content of the two encounter variants (same numbers in both)

| Beat | Metric | Evade | Fight | Mistake (non-combat method) | Recovery |
|---|---|---|---|---|---|
| 1 | discipline | `opt.slip_arc` / `opt.buttress_trough_glide` 500, 4 min | `opt.strike_latch` / `opt.unseat_pawl_ring` 500, 4 min | `opt.blind_dash` / `opt.rush_centre_apron` 150, 3 min | 400, +3 min |
| 2 | discipline | `opt.low_traverse` / `opt.sluice_step_cadence` 500, 5 min | `opt.parry_core` / `opt.deflect_coupled_arm` 500, 5 min | `opt.force_gap` / `opt.leap_twin_beam` 150, 4 min | 400, +3 min |
| 3 | common_judgment | hold the shutter 1000 or cautious 750 | **none; forbidden** | seal early 250, 2 min | 800, +2 min |

Files: `Data/Content/tower_scenario/p2.encounter.json`, `p2.encounter_p404.json`. Text: `Data/Text/en/phase2_a7.json`.

After normalisation (`TowerRunnerContent.cpp:40-45`): win = 1000, mistake = 800 discipline with Strain 4, judgment beats give a constant discipline of 1000.

| Encounter floor result (best judgment) | Discipline | Quality | Climb score, other floors perfect |
|---|---:|---:|---|
| Both fights won, or both evaded | 1000 | 1000 | 6000, rank 1 |
| One loss | 933 | 946 | 5946, rank 54, decile 1 |
| Two losses (needs Reserve 8 or more) | 866 | 892 | 5892, rank 108, decile 2 |
| Two losses at Reserve 4..7 | - | - | Ejected: -500, terminal, the one sitting is spent |

### 2.3 Hard content rules

`TowerScenarioContent.cpp`: a combat decision is illegal on a non-combat route or in a `common_judgment` beat (`:140-145`); recovery may not be combat (`:108`); every beat needs a non-combat good decision and a mistake (`:163`); 2..4 decisions per beat (`:115`); 3..6 beats (`:233`); both optimal paths must reach 1000/1000 (`:263-279`); **unknown JSON keys are refused** (`:124`, `:193`), so encounter data cannot be added to these files without a loader change.

### 2.4 Tutorial dungeon

| Station | Rule choices (`Core/p/TutorialDungeon.cpp:10-26`) | Withdrawal |
|---|---|---|
| `tutorial.station.crossing` | Assist, Observe, Hold | `tutorial.crossing.safe_withdrawal` |
| `tutorial.station.corridor` | Assist, Improvise, Evade | `tutorial.corridor.safe_withdrawal` |
| `tutorial.station.delivery` | Hold, Observe, Withdraw | `tutorial.delivery.safe_withdrawal` |

- Only `ConductAction` evidence is recorded (Observe, Assist, Evade, Improvise, Withdraw, Hold: `Core/P/ConductLedger.h:91`). There is **no fight action, no score and no failure state**. Every choice has equal stakes (2).
- Commands: `tutorial.enter`, `.act{StationId, ChoiceId}`, `.assist`, `.recover`, `.withdraw`, `.absent`, `.make_up`, `.finish` (`Commands.h:287-333`). "No precision, duration, camera ... is accepted as input" (`TutorialDungeon.h:100-101`).
- A "padded practice sentinel" behind a light screen is visible at the delivery station, and one authored option is "Decline confrontation" (`Data/Text/en/tutorial.awakening.json:52-62`). It is scenery.
- **Pre-existing mismatch:** the text content's action tags differ from the rules. Corridor content is Hold/Improvise/Evade and delivery content is Assist/Observe/Evade (`Core/p/TutorialContent.cpp:186-189`). `Source/PerfectWorld/Private/PerfectWorldAwakeningLive.cpp:102` bridges by index, so the recorded conduct can differ from the words shown. Do not build on the tags without settling this.

## 3. Feeding a real-time fight back

### 3.1 Binding constraints

| Constraint | Source | Effect on the design |
|---|---|---|
| Replay from choice IDs | `ExamStateMatchesRunners`, `Core/p/WorldExam.cpp:113-161`; checked before every Choose/Withdraw at `:270-274` | No score, damage or grade can enter the session unless a `ChoiceId` implies it |
| Shipped IDs, order, scoring and costs are immutable | `Core/P/TowerRunnerContent.h:15-18` | Do not edit the existing decisions |
| Variant draw depends on pool size | `Core/P/TowerScenarioSelection.h` | **Adding a third encounter scenario changes the draw and invalidates saves mid-exam or after it** |
| Counts pinned at 15 scenarios, 3 beats, 3 decisions, 405 sequences | `Tests/ExamContractTests.cpp:101-113`, `:234` (378); `Tests/TowerScenarioContentTests.cpp:141` | New decisions or scenarios break these tests |
| Clock stands still while Entered | `WorldExam.h:39-41`, `ExamOpenRefusal` | Real seconds must never become minutes; authored minutes apply |
| Outside allowance | `WorldExam.cpp:309-327` | A floor-finishing choice past the hall deadline is discarded and becomes Withdrawn |
| Autosave after each accepted command | `Core/P/ExamContract.h:64-80` | Mid-fight state is not saved; reload returns to the start of the beat |
| One sitting per life | `Docs/GAME_PLAN.md` section 10, 2026-11-22; `WorldExam.cpp:219-227` (`exam.sitting_used`) | The sitting is spent at `Enter`. A fight must never open, close or restore a sitting |
| Integer only, no floats in rules | `Docs/SYSTEMS.md` section 9 | `CombatRules` uses milli and ticks |
| Save schema 14, hash version 10 | `Core/P/WorldSave.h:144`, `Core/P/WorldHash.h:43`, `Tests/WorldHashTests.cpp:134` | Avoid any new `WorldState` member in the first release |

### 3.2 Mapping a fight to a choice

| Fight outcome | Submitted | Score |
|---|---|---|
| Won | the beat's combat choice | 1000, Strain 0 |
| Lost (health or resolve reaches zero) | the beat's mistake choice | 800 with recovery, Strain 4 |
| Player steps out, or never starts | **nothing**; the beat stays open and the evasion choices remain | no cost |
| Player leaves the tower | existing `Withdraw` | existing rule |

- **Naming problem to solve.** The mistake choice is authored as a sprint (`opt.blind_dash`), not as a lost fight. The stored ID and any replayed explanation would describe something that did not happen. Give the lost fight its own outcome text in the encounter record, and have the result screen use it. Without a stored marker, only the live screen can tell the two apart.
- **Performance grade.** Compute a 0..1000 grade and show it, but **do not score it** in the first release. A graded fight would be either richer or poorer than evasion and would break the parity that tests pin.

### 3.3 Two integration levels

**Level A (recommended first): no new command.** Unreal steps `CombatRules`, then submits the existing `TowerSessionCommand` with `CommandSource::Performance`. Payload: `Kind=Choose, Runner, Beat, ChoiceId`. No change to save, hash, codec, replay or counts.

Existing refusals that apply: `tower.session.stale_beat`, `.unknown_choice`, `.method_not_allowed`, `.invalid_state`, `.closed`; `exam.missing_content`, `exam.invalid_state`, `exam.clock_cap`, `exam.charge_interrupted`. Capture `Runner` and `Beat` when the fight **starts**; the live bridge reads them at submit time today (`PerfectWorldExaminationLive.cpp`, end of `Submit`), which would defeat the stale guard.

**Level B (PROPOSED): `performance.resolve`,** the documented command (`Docs/SYSTEMS.md:56`, section 2.6). It validates the result, derives the choice in the core and calls the same exam path.

```cpp
struct PerformanceResolve {                       // append LAST in CommandPayload (Commands.h:392-400)
    static constexpr std::string_view TypeId = "performance.resolve";
    std::string EncounterId;                      // "encounter.tower.ridge_sentinel"
    std::uint64_t Runner = 0; std::size_t Beat = 0;   // captured at fight start
    CombatOutcome Outcome;                        // Won, Lost (Disengaged is never submitted)
    CombatMetrics Metrics;                        // integers only
    std::uint32_t DurationTicks = 0; std::uint64_t InputDigest = 0;
};
```

PROPOSED refusals: `performance.source`, `.missing_content`, `.not_active`, `.unknown_encounter`, `.wrong_beat`, `.stale`, `.incomplete`, `.out_of_envelope`, `.outcome_mismatch`. Exam refusals pass through unchanged.

Plug-in points for level B: `Core/P/Commands.h:392`; `IsExamCommand` (`Core/p/WorldExam.cpp:163`) so the `exam.active` guard admits it (`Core/p/WorldReducer.cpp:74`, `:130-133`) and the rollback snapshot covers it (`:373-376`); dispatch at `WorldReducer.cpp:350`; `ValidateExamCommand` does `std::get<TowerSessionCommand>` at `WorldExam.cpp:208` and would throw on another type; an `Encounters` pointer in `P402WorldExamCatalogues` (`Core/P/WorldExam.h:43-51`), bound on Continue and replay as well. The save is unchanged because only the derived choice ID is stored; the command log carries the payload.

### 3.4 Determinism and retries

- The fight runs outside the reducer and its **result** is the recorded input (`Docs/SYSTEMS.md` section 2.4: replay "from their recorded result, not from frames"). World replay hashes stay stable.
- Step `CombatRules` at a fixed 20 ms tick from an accumulator, never from frame delta. Unreal reports contacts as events (`tick, attacker move, target, zone`) and the core decides all numbers.
- Enemy pattern order: `KeyedRandomBelow(worldSeed, RandomStreamId::Tower, n, {sitting, beat, step}, encounterId)`. A reload then meets the same fight, and nothing in the stored RNG bank moves.
- **Known retry hole:** quitting during a losing fight restarts the beat free of charge. `SYSTEMS.md` section 2.6 accepts this. Closing it needs a stored "fight started" mark, hence a new examination envelope and hash version. Owner decision; not needed first.

## 4. PROPOSED minimal module: `CombatRules`

`Core/P/CombatRules.h`, `Core/p/CombatRules.cpp`, `Tests/CombatRulesTests.cpp`; content type `encounter` in `Data/Content/encounter/`. Pure functions, no `WorldState`, no wall clock, no floats, nothing throws. Names use "resolve" and "standby" in the virtual tower, not death.

| Element | Contents (milli and ticks) | Starting tuning |
|---|---|---|
| `CombatantDef` | HealthMax, StaminaMax, PoiseMax, StaminaRegenPerTick, RegenDelayTicks, PoiseRegenPerTick, MoveIds | player 100000 / 100000 / 40000; regen 500 per tick after 40 ticks |
| `CombatantState` | Health, Stamina, Poise, MoveId, MoveTick, StunTicks, InvulnerableTicks, Guarding, AbilityUses | transient, never saved |
| `CombatMoveDef` | StartupTicks, ActiveTicks, RecoveryTicks, StaminaCost, Damage, PoiseDamage, GuardStaminaDamage, ReachMm, TellId, Blockable, Interruptible | light 8/4/14, 12000 stamina, 18000 damage; heavy 20/5/26, 25000, 38000 |
| Block | Damage taken x 200 permille; the rest is paid in stamina; empty stamina breaks the guard | break = 45 stun ticks |
| Parry (timed block) | Zero damage, poise damage to the attacker | 8 ticks, widened by the accessibility setting |
| Dodge | InvulnerableTicks from DodgeStartTick | 14 of 26 ticks, 20000 stamina |
| Stagger | Poise at 0 gives StunTicks, then poise resets | 50 ticks |
| Damage | `max(1, Damage * outPermille/1000 * inPermille/1000)`, 64-bit intermediate, fixed rounding | permilles clamped 700..1300 |
| `EncounterDef` | Id, RouteId, ScenarioId, BeatId, WinChoiceId, LossChoiceId, Combatants, StepOutAnchor, MaxTicks, LossTextKey, ToneTags | bound to an existing beat |
| `CombatMetrics` | DamageDealt, DamageTaken, HitsLanded, HitsTaken, Blocks, Parries, Dodges, AbilityUses, StaminaSpent | each bounded by def and duration |
| `GradeEncounter` | 0..1000 grade for the receipt only | 500 for winning + 300 health kept + 200 answered tells |

**Player envelope.** Inside the exam read only `TowerRunnerRun::Conditions.Reserve`, already frozen at Enter, plus the granted ability ID. For example StaminaMax = 90000 + 2500 x Reserve. Do not read live `ConditionEffects` or grades: preparation is frozen (`TowerSession.h:91`), and `Tower.h:20-21` says performance is not inferred from Tattva, capability or conduct. Zero preparation (Reserve 4) and no ability use must be able to win flawlessly.

**Accessibility.** `Docs/CHARACTER_CREATION.md:208`: aim assistance, prompt duration and combat damage settings never cost points or change achievement eligibility. Record the setting; never score it. Offer the current menu choice as a non-action way to resolve the same beat.

**Required tests.** Tick additivity; zero-prep win; every ability and no ability reach the same outcome; step-out leaves state byte-identical; metric envelope refusals; no combat in judgment beats; every `WinChoiceId` is `P405CombatOnly` and every `LossChoiceId` is that beat's mistake; replay hash equal with the fight and with the menu choice; unchanged 405, 27 and 15 counts.

## 5. Tattvas and the 15 abilities

Canon limits: affinity "changes the method, never the ceiling" (`Docs/PATHS_AND_PROGRESSION.md:11`). Tattvas act on defined processes; transformation needs feedstock; movement needs mapped destinations; perception gathers signals but interpretation is learned; **social abilities cannot manufacture consent or belief** (same file, "The power problem" B). "Agni cannot mean combat career, Jala cannot mean compulsory healer" (`Docs/SCHOOL_AND_PROGRESSION.md:148`). Recipes deliberately hold no power number (`Core/p/ContentAbilitySchemas.cpp:7-12`), so fight tuning belongs in a separate table keyed by recipe ID, not in the recipe files.

F = the Tattva's fallback. The last column is PROPOSED and follows each recipe's own effect text.

| Tattva | `ability_recipe.*` | Needs (signal min) | Canon effect | Plausible use in a fight |
|---|---|---|---|---|
| Prithvi | `prithvi_steady_hold` F | none | Keeps a touched surface or object in shape under load | Braced block: less guard stamina loss for a short time |
| Prithvi | `prithvi_shoring` | steadfastness 300, craft 200 | Braces a failing support or doorway for minutes | Raise or hold a piece of cover; protect an ally's lane |
| Prithvi | `prithvi_tally_stone` | order 300, resolve 200 | Always know a fixed thing's weight, position, drift | Marks one enemy; its position and heavy wind-ups stay readable out of sight |
| Jala | `jala_ease` F | none | Takes friction out of a hinge, lock or seal; things only | Loosens a construct's latch: extra poise damage on a struck joint |
| Jala | `jala_make_do` | resourcefulness 300, craft 150 | A tool or part serves another purpose for minutes | Turns a nearby prop into a shield or prod for the encounter |
| Jala | `jala_common_ground` | people 300, senses 150 | Speakers' meaning is clearer; never creates agreement | Ally call-outs land clearly: longer shared tells. **No effect on an opponent's will** |
| Agni | `agni_warmth` F | none | Warms a small object a few degrees | Shakes off a chill: slightly faster stamina recovery. Never a burn |
| Agni | `agni_fine_heat` | making 300, resourcefulness 200 | Heat on a pin-sized point for joining or shaping | Close-range: softens one construct joint, exposing its latch. Objects only |
| Agni | `agni_assay_flame` | study 300, craft 150 | Heats a sample so its parts separate and can be read; uses feedstock | Reveals a construct's weak seam; one use, needs a sample |
| Vayu | `vayu_light_step` F | none | Less effort in carrying or moving | Cheaper dodge and sprint for a few seconds |
| Vayu | `vayu_swiftline` | order 250, bodywork 250 | Faster along a route already planned | Mark a line beforehand, then one quick reposition along it |
| Vayu | `vayu_relay` | people 250, resourcefulness 250 | Sends a message or small object to a mapped place or person | Passes a tool to an ally, or trips a mapped switch at range |
| Akasha | `akasha_open_sense` F | none | Notices small details; reading them stays learned | Earlier cue for off-screen attacks |
| Akasha | `akasha_quiet_focus` | attentiveness 300, resolve 200 | Narrows attention to one signal | One enemy's tell is clearer and the parry window slightly wider, others less clear |
| Akasha | `akasha_survey_sense` | study 250, senses 250 | Perceives the layout and clearances of a space | Shows reach arcs, safe gaps and exits |

Balance rule: every ability is one limited, defensive or informational tool of similar worth, usable equally on the evasion path. None is direct damage to a person. Five recipes (shoring, make_do, fine_heat, relay, quiet_focus) depend on tutorial conduct and ten do not.

## 6. Canon limits

| Topic | Rule | Source |
|---|---|---|
| Fighting is optional | "A player may never fight anything and still have a complete, deep, dramatic game" | `Docs/GAME_PLAN.md:34`, `:49-51` |
| Combat's weight | "this is not a character-action game"; real Gate disasters are "not a second combat campaign" | `Docs/MASTER_PLAN.md:49`, `:68` (older plan; the owner's new decision widens this and needs a log entry) |
| Tower | Virtual. Defeat costs rank, never life or injury | `Docs/AWAKENING_AND_EXAM.md:77`, `:108` |
| Real Gates | Lethal-feeling, no respawn or rank, "must never be balanced like the tower"; harm up to hospitalisation, **no permadeath** | `AWAKENING_AND_EXAM.md:109-111`, `:119` |
| Player's age | Exactly 16. Hazardous employment is unavailable to a minor | `Docs/CHARACTER_CREATION.md:19` |
| Hunters | Guilds contract "licensed adult Hunters". Before the awakening practice hall and outside work only, no entry; from the awakening at 18 everybody has the licence (owner, 2027-01-01). For a letter above F one demonstrates withdrawal, rescue and communication; independent field assessment is 18-23 | `Docs/INDIA_WORLD_BIBLE.md:126`; `PATHS_AND_PROGRESSION.md:40-41` |
| Tutorial | "You do not have to fight ... no failure or injury penalty"; students have no powers there | `tutorial.awakening.json` (announcement.safety); `AWAKENING_AND_EXAM.md:67` |
| Weapons | Traits never grant a weapon. No firearm, blade or weapon list exists anywhere; the only named implement is a sentinel's baton | `CHARACTER_CREATION.md:140`; `phase2_a7.json` |
| Bystanders | Crowds are never "disposable combat scenery" | `INDIA_WORLD_BIBLE.md:152` |
| Gore and tone | "never red-cube gore"; no ragdoll comedy; injury by bandage, posture and sound; violence readable by wind-up and posture; `tone.violence` and `tone.injury` tags | `Docs/ASSET_PIPELINE.md:97-98` |
| Realistic art | "detailed art can make cruel what blocks made tolerable" | `GAME_PLAN.md:128` |
| Growth | The life system must not be replaced "with kill XP" | `SCHOOL_AND_PROGRESSION.md:148` |
| Rating | Teen or mature is an **open owner question** (section 12 E) | `GAME_PLAN.md:347` |
| Controls | Everyday actions "never require shooter dexterity"; first and third person share one reach and targeting rule | `GAME_PLAN.md`, section 3 camera |

The presentation bible is named in `GAME_PLAN.md:128` but no separate document exists in `Docs/`.

The new realism decision conflicts with three recorded ones: blocks until M9 (`GAME_PLAN.md` section 10, 2026-09-23), stylised and not MetaHuman (2026-09-20), and "stylized, not photoreal" (`AWAKENING_AND_EXAM.md:131`).

## 7. Enemy canon

| Name | Where | What is known |
|---|---|---|
| Ridge sentinel (one, then a linked pair) | `p2.encounter`; `Data/Text/en/phase2_a7.json` | Calibrated construct. Two-chime cycle; 2.5 s blind arc on every second chime; shoulder latch uncouples after the sweep; baton; linked barrier; a "clean tap drops the sentinel into standby" |
| Resonator pylon (one, then a pair) | `p2.encounter_p404`; same text file | Static arm on a three-bell cycle; 3 s dead-air trough; counterweight pawl ring; coupling rod trips a shared governor |
| Padded practice sentinel | `Data/Text/en/tutorial.awakening.json` | School prop behind a light screen; not fought |
| `prop.tower.sentinel_construct` | `Docs/Phase2/Handoffs/A7.md:118` | Asset ID proposed in a handoff |

- **Gate creatures: absent.** "Monster incursions" and Gates to "hostile spaces" are the only descriptions (`AWAKENING_AND_EXAM.md:102`, `GAME_PLAN.md` section 1). No species, name, look, behaviour or rank is written, so any creature is new canon needing the owner.
- **Ranks** F..S classify Gates and Deep Realm chunks, not creatures (`Docs/AWAKENED_GRADES.md:56`; `Docs/WORLD_SCALE.md:53`). Kolkata's sites: Canal Works F contained (in Nabapara), River Warehouse D contained, Old Dockyard B sealed (`Data/Content/city/city.kolkata.json:100-126`).
- **Gate look:** fractured concrete, brick, pipe and signage that rotates and shears (`INDIA_WORLD_BIBLE.md:172-174`).

**First-fight recommendation.** Use the two authored constructs. They are canon, bloodless, need no human or animal target, and their tells are already written as seconds and beats. Baton-class or improvised school equipment suits the tone. The pylon is a timing puzzle, so its "fight" is a disarm.

## 8. Tests that pin this

| Test | Pins |
|---|---|
| `Tests/TowerTests.cpp` | Route matrix, ranking, defeat, clock, method order equal to the countdown's |
| `Tests/TowerScenarioContentTests.cpp:139-232`, `:234-315` | 15 scenarios, 5 per floor; combat and evasion both 6000, decile 1, identical credentials |
| `Tests/TowerRunnerContentTests.cpp:39-54`, `:117`, `:165-184` | Projection numbers, Strain 4 on mistakes, variant draw |
| `Tests/TowerSessionTests.cpp` | Session rules, nonce and beat guard, selection |
| `Tests/ExamContractTests.cpp:92-130`, `:187-214`, `:272-277` | 405/27 sequences, exactly 3 decisions, combat cannot feed judgment |
| `Tests/ExamResultTests.cpp:276-283` | Combat has no greater ceiling or judgment bonus |
| `Tests/WorldExamTests.cpp:202`, `:247`, `:265`, `:419` | Ejection, replay, tampering, combat boundary |
| `Tests/WorldExamSittingsTests.cpp`, `P406BExaminationTests.cpp` | One sitting, deferral, age limit, allowance |
| `Tests/WorldSaveExamTests.cpp`, `WorldHashTests.cpp:134` | Canonical examination text, legacy saves, hash version 10 |
| `Tests/TutorialDungeonTests.cpp`, `TutorialContentTests.cpp`, `WorldAwakeningTests.cpp` | Every route awakens; stable IDs; one-hour charge |
| `Tests/AwakeningTests.cpp`, `AwakeningPersonaTests.cpp`, `AwakeningProfileTests.cpp`, `ConductLedgerTests.cpp` | Two or more non-combat personas per Tattva; one ability; equal conduct totals |
| `Tests/ConditionTests.cpp`, `GateSitesTests.cpp`, `AwakenedProgressionTests.cpp` | Health floor, gate transitions, grade ceilings |

Unreal scenarios that drive the exam by its rows: `Source/PerfectWorld/Private/PerfectWorldAcceptanceExamination.cpp:187-191` (sit, open route, one choice, withdraw), `PerfectWorldAcceptanceExamSittings.cpp:217-226` and `PerfectWorldAcceptancePostExamWeek.cpp:129-167` (both require non-combat routes). Keep the menu rows working while a 3D fight exists.

Acceptance to preserve: M4-10 (three legitimate floor 1 routes in both camera modes), M4-19 (combat-led, non-combat only and deliberately poor playthroughs), M4-20 (blind test judges non-combat routes substantive).

## 9. Risks

1. **Evasion dominates.** Today evasion is one safe click for 1000. A fight with a real chance of losing makes combat the worse choice at an equal ceiling, which also breaks "no path is lesser". Give evasion its own embodied play using the same tells, or allow a free reset before a loss is committed.
2. **Ejection by reflex.** At Reserve 4..7 two lost fights end the only sitting this life has. Warn before each fight and keep step-out free until the end.
3. **Retry by quitting** (section 3.4).
4. **Realism raises the tone stakes** for a 16-year-old protagonist while the rating question is open.
5. **Content immutability** makes "just add a decision or a scenario" expensive.
6. **A new content type** needs a schema in `ContentSchemas`, an updated `Data/Content/manifest.json`, and staging in the package.

## 10. Build order

1. `CombatRules` plus tests, portable, no wiring.
2. `encounter` content for the ridge sentinel beats 1 and 2, with a cross-check validator.
3. Unreal fight on a test map (the M4-05 spike, owner judges the feel); decide custom component or GAS in writing. The docs favour a small custom component.
4. Level A wiring in the exam, plus matching embodied evasion.
5. Second variant (pylon), then level B if validated results or fight receipts are wanted.
6. Real-Gate combat much later, with adult characters, licences, injuries in Condition and a new save version.

## 11. Owner questions

- Content rating (section 12 E), now blocking for realistic violence.
- Is any fight wanted beyond floor 1 before the character is 18?
- May a lost fight be retried free, once, or never?
- Who writes Gate creature canon, and what may a player hold in their hands?
- Log the realism and combat decisions in `GAME_PLAN.md` section 10, since they replace recorded ones.
