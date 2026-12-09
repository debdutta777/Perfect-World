# Phase 6 contract: the compressed year (P6-01)

**Status: FROZEN PROPOSAL, revision 2 (2026-12-09), pending owner acceptance (P6-01 pass condition).** Revision 2 fixes seven defects from the GPT-6 astra critique and encodes four further owner answers (§10). Written 2026-12-09 by Claude Opus for order P6-01 of `Docs/PHASE6_PLAN_2026-12-09.md`. Orders P6-02 to P6-09 implement against this file. Nothing here is implemented; no build or test was run to write it. Where this file and `Docs/COMPRESSED_YEAR.md` disagree, this file wins.

**Authority encoded, not reopened** (`Docs/GAME_PLAN.md` §10, rows 2026-11-22 and both 2026-12-09): real season/year resolution, never chained week calls (Q7); five decisions plus one optional final one, anchored to calendar dates, with the disclosed default of attend school, keep the household rota, sleep, and uncovered consequential choices still stopping the year (Q1, Q2); a 35 to 45 minute lead (Q5); a disclosed year conduct mark (Q3) with equal, bounded shares over observed sources inside the fixed capability budget; a dedicated obligation ledger (Q4) where only an accepted or assigned, disclosed commitment can be sacrificed; care-home countdown parity (Q8); one examination sitting per life (already implemented: `WorldState.h:WorldState::ExaminationEarlier`, `WorldExamSittings.h`). **Still open, not decided here:** Q6 (replay-derived reference lives) and certification resources (§9 shows where Q6 plugs in).

Paths: `P/` = `Source/PerfectWorldCore/Public/`, `I/` = its `Private/`. Proposed names were searched for in `Source/` and `Tests/` on 2026-12-09; none exist. The only near name is the enum member `P/Threads.h:ThreadKind::Obligation`, so no type here is called bare `Obligation`.

## 0. Engineering rules (every order)

1. No `try`, `catch` or `throw` anywhere (packaging uses no-exception builds; C4530).
2. No editor-only or modular-only Unreal APIs in runtime code; they pass editor compile and break monolithic packaging.
3. Nothing destroyed at static teardown may touch engine services.
4. Each `.cpp` includes its own header first.
5. Stable IDs: once shipped, an ID, enum spelling or command `TypeId` never changes; enums that are saved are append-only.
6. Rules live in the portable core and are tested with CTest; the UI presents core results and never mirrors math.
7. Integer arithmetic only; no floats in rules, saves or hashes. Draws are keyed (`P/RandomStreams.h:KeyedRandomU64`); the four sequential streams are never reseeded.
8. Every refusal changes nothing (house rule: `P/WeekCompression.h` REFUSAL; `P/ConductLedger.h:RecordConduct`).

## 1. Shared determinism rules

- **Clock.** All instants are `GameInstant` minutes (`P/GameClock.h`). Year commands take the instant from the world clock, never from a payload.
- **Keyed per-day RNG.** Any draw the year makes for day `D` (absolute campaign day, `GameClock::DayNumber`) uses `KeyedRandomU64(world.WorldSeed, RandomStreamId::Opportunity, {D}, "school_year.day")`; a day's `WeekPlan::Seed` is that value. Keys never include a span index, batch size or command count, so batching cannot change a draw.
- **Order inside one instant:** `DayStarted`; scheduled clock events by (when, handle) as today (`P/WorldState.h:DayStarted`); school-work issuance at its boundary (`P/WorldReducer.h:WorldSchoolCatalogues::WorkBriefs`); the day's entries in start-minute order. A decision anchor stops every time path at its instant (§2, anchor interception), before any entry starting at or after it.
- **Obligation settlement is a commit step, never part of the charge.** Fulfilment and deadline transitions are not written inside `RunTimeTo`/`ChargeTime`. Each accepted command that moved the clock, or changed a fulfilment fact, ends with one settlement pass over its fully staged world, after every owner has installed its result. It records fulfilments first (facts as staged in this command), then deadlines (`DueBy <= Clock.Now()`, still Active) in ascending `Id`, each stamped at its own `DueBy` or fact instant. Settlement commits together with the command or not at all. Reason: `I/WorldCountdownCommands.cpp:ApplyCountdownCommand` calls `ChargeTime` before it installs `CountdownText`, so a deadline evaluated inside the charge would see a block not yet marked `Done`.
- **Atomicity.** One accepted command commits every slice it touches (year state, day loop, school slices, awakening credits, year conduct, obligations) or none, as `P/Commands.h:SchoolLessonClose` and `TutorialEnter` already do.
- **Events are presentation output**, never saved or hashed (precedent `P/WorldState.h:ExamTransition`). New `EventPayload` alternatives are appended at the end of the variant.

## 2. (a) Season and year resolver (P6-02)

**Scope.** Only M5-01's school-year subset (`Docs/ROADMAP_LATER.md` M5-01): calendar boundaries, ordered routines, existing school, condition and learning rules, scheduled consequences. No economy, careers, ageing, households or epilogue.

**Mechanism.**
- One resolver walks day by day from the cursor. It applies each day through the same primitives `I/SchoolWeek.cpp:CompressSchoolWeek` uses: day-loop commands through the reducer clock, `OpenSchoolLesson`/`CloseSchoolLesson`, scheduled work issuance, and `P/AwakeningInputs.h:ApplyActivityCredits` on the actual `DayLoopEvent`s.
- It never submits `school.week.resolve` and never calls `CompressSchoolWeek` or `CompressWeek` once per week.
- Each day's entries are built from the defaults, the year `Orders`, the school `SchoolStandingOrder`s and the bells, with `DecidedByOrder` and an order ID on every entry an order chose (`Docs/SYSTEMS.md` §2.5 rule 3).
- A *season* is a calendar span of `calendar.nabapara_2042_43`: S1 = 2 Jun to 17 Oct 2042 (term 1), S2 = 18 Oct to 23 Dec 2042 (Puja vacation and term 2), S3 = 24 Dec 2042 to the arrival instant (winter break and term 3). The year is S1, S2, S3 in order. Day-, week- (7-day), season- and year-limited calls all run the same loop with a different end limit.

**Persisted state** (new header `P/SchoolYearState.h`, plain data, so `WorldState.h` can hold it without including the resolver, as `P/SchoolWeekState.h` does for the week):

| Field of `SchoolYearState` | C++ type | Bound / rule |
|---|---|---|
| `Phase` | `enum class SchoolYearPhase : std::uint8_t { Inactive, Running, AwaitingDecision, AwaitingPlay, Arrived }` | Saved by name: `inactive`, `running`, `awaiting_decision`, `awaiting_play`, `arrived` |
| `ContentId` | `std::string` | `school_year.xi_slice`; empty only when Inactive |
| `ContentHash` | `std::uint64_t` | `HashSchoolYearContent` of the record bound at begin; a sim bound to different content refuses year commands (`school.year.content_changed`) |
| `Revision` | `std::uint64_t` | Freshness token; +1 on begin, each decision and each pending set or clear; never on a span that resolves without stopping |
| `BegunAt`, `ResolvedThrough` | `GameInstant` | `BegunAt <= ResolvedThrough <= Clock.Now()` |
| `DefaultsDisclosure` | `std::uint64_t` | Hash of the disclosed default orders the player accepted at begin |
| `Pending` | `std::optional<SchoolYearPending>`: `Kind` (`SchoolYearStopKind`), `Id` (`std::string`), `At` (`GameInstant`), `Day` (`std::int64_t`) | Present exactly in AwaitingDecision or AwaitingPlay |
| `InterruptWeek`, `InterruptsUsed` | `std::int32_t` | Campaign week index (days since 2 Jun 2042 / 7) of the last counted interrupt; `InterruptsUsed` 0..`WeekMaxInterrupts` (1) |
| `Orders` | `std::vector<SchoolYearOrder>`: `Id`, `Weekdays` (`std::uint8_t` bits), `FromDay`, `ToDay` (`std::int64_t` absolute campaign days, inclusive), `ActivityId`, `PlaceKind`, `StartMinute`, `Minutes` (`std::int32_t`), `SetBy` (`school.year.begin` or a decision choice ID), `PaperWorkId` (`std::string`; non-empty only for a paper block, which stops `PaperNeedsPlay`) | At most 12, sorted by `Id`, no two overlapping on any day. `FromDay <= ToDay <= arrival day`. Dated orders express short runs ("study 2 to 5 December"). Begin installs the disclosed defaults as orders `order.year.default_rota` and `order.year.default_sleep`, plus `order.year.default_attend` as a `SchoolStandingOrder`, so every default entry is `decided_by_order` with a real order ID. Attendance and lesson mode stay in `P/SchoolWeekState.h:SchoolStandingOrder` |
| `Decisions` | `std::vector<SchoolYearDecisionRecord>`: `DecisionId`, `ChoiceId`, `At`, `Revision`, `DisclosureHash` | At most 6, chronological, each decision once |
| `ConsumedEvents` | `std::vector<std::string>` | Sorted, unique, at most 256: authored anchors and interrupts already handled, so each fires once across stop, save and resume |

`SchoolYearStopKind`: `None`, `Decision`, `FirstNeedsPlay`, `ChoiceNeeded`, `SceneDay`, `PaperNeedsPlay`, `SeasonEnd`, `Budget`, `Arrived`. Second-in-week consequential choices become a scene day: the day is appended to `SchoolWeekState::SceneDays` (existing; `I/SchoolWeek.cpp:BuildSchoolWeekPlan` then marks that day's first entry `FirstOfKind`) and the stop is `SceneDay`, never a second interrupt (`P/WeekCompression.h:WeekStop::InterruptBudgetSpent`).

**Commands** (`P/Commands.h`, appended to `CommandPayload`):

| TypeId | Struct and payload | Source |
|---|---|---|
| `school.year.begin` | `SchoolYearBegin { std::string ContentId; std::uint64_t DefaultsDisclosure; }` | Player |
| `school.year.resolve` | `SchoolYearResolve { SchoolYearSpan Span; }`, `enum class SchoolYearSpan : std::uint8_t { Day, Week, Season, Year }` | Player, System |
| `school.year.decide` | `SchoolYearDecide { std::string DecisionId; std::string ChoiceId; std::uint64_t ExpectedRevision; std::uint64_t DisclosureHash; }` | Player |

- **Begin** requires a seeded Awakening, an Inactive year, an idle settled world, and the clock at or before the first decision anchor. It records `DefaultsDisclosure` (the explicit acceptance of the disclosed default), installs the default orders, and creates the obligations the content marks `createdBy: begin` with `SourceDecisionId = school.year.begin`.
- **Resolve** runs from `max(ResolvedThrough, Clock.Now())` to the first of: the span limit, a stop, the arrival instant, or the event budget. At the budget, a span ends at the last whole resolved day with stop `Budget`, as a success. Every stop is a success: the world equals step-by-step play to that point (`P/WeekCompression.h` DISCLOSURE). While `AwaitingPlay`, resolve is refused until the clock reaches 00:00 of the day after `Pending.Day`; the stop day is lived in ordinary play.
- **Anchor interception (every time path).** While the year is Running, AwaitingPlay or AwaitingDecision, `WorldSim::RunTimeTo` stops at the next unconsumed decision anchor, exactly as it already stops for the tutorial and examination boundaries (`I/WorldReducer.cpp:RunTimeTo`, `StopForTutorialBoundary`, `StopForExamBoundary`). This covers `time.advance`, day commands, lessons, papers, conversations and `school.year.resolve` alike; ordinary play can never carry the clock past an anchor. On reaching the anchor the stop is reconciled: any AwaitingPlay pending is closed as lived in play (its ID goes into `ConsumedEvents`), and `Pending` becomes that decision with phase AwaitingDecision.
- **While AwaitingDecision** every command that would move the clock is refused `school.year.decision_pending`. Reading, planning, the phone and accessibility pauses stay free (`Docs/SYSTEMS.md` §2.5 rule 1). A command that would cross the anchor is cut at the anchor, as the countdown boundary is (`Partial`, then refused for the remainder).
- **Arrival by play.** If the clock reaches the arrival instant in ordinary play, the phase becomes Arrived in that time path.
- **Interrupt accounting.** An anchor always stops, whatever the week's budget, and sets `InterruptsUsed` to 1 for its week (anchors lie in distinct weeks). An uncovered choice in a week whose interrupt is spent becomes `SceneDay`.
- **Papers are never order-decided.** A `school.work.apply` paper needs the player's own Survey, Allocate and Answer steps (`P/SchoolWork.h:SchoolWorkActionKind`). An order cannot invent those answers. So a dated order may reserve a paper block, but the resolver stops there with `PaperNeedsPlay` (no interrupt is used). The player plays the authorised sequence Begin, Survey, Allocate or Answer as needed, then Submit, within the declared 90-minute block (`SchoolWorkResult::WorldMinutes`), or leaves it. A paper left unanswered stays unsubmitted; `SchoolWork` keeps its overdue and recovery rules unchanged; any `WorkSubmitted` obligation becomes Missed at its `DueBy`.
- **Decide** is accepted only for the pending decision, with a matching `ExpectedRevision` and the `DisclosureHash` the core recomputes for that choice in this origin (`P/Commands.h:CountdownPracticeConfirm` is the precedent for a stale disclosure). In one command, in this order, it writes: the decision record and consumed anchor, the year conduct mark (§3), order changes, obligation transitions (§4) and scene days. It then clears `Pending`.
- **Effects are limited to persisted owners (defect fix, revision 2).** `P/SchoolLife.h:ChooseSchoolScene` mutates `SchoolLifeState`, `EventLog`, `RelationshipBook` and `ThreadSet`, and `P/WorldState.h:WorldState` persists none of them. So a year choice may change only: `SchoolYearState`, `AwakeningState::YearConduct`, `SchoolWeekState` (standing orders, scene days), `ObligationLedger` and, through ordinary play, `SchoolWork`. It applies no relationship act, thread event or `school.life.choose`. The scene IDs in content are text references only. The person affected is recorded as the obligation's `PartyId`, which is how the receipt names them. Persisting relationships and threads is later work (needs owner, §10).

**Refusal codes** (house spelling `school.week.charge_interrupted`): `school.year.not_seeded`, `school.year.already_active`, `school.year.too_late`, `school.year.missing_content`, `school.year.content_changed`, `school.year.bad_disclosure`, `school.year.inactive`, `school.year.decision_pending`, `school.year.play_pending`, `school.year.arrived`, `school.year.no_pending_decision`, `school.year.unknown_choice`, `school.year.origin_mismatch`, `school.year.stale`, `school.year.disclosure_changed`, `school.year.conduct_refused`, `school.year.sacrifice_not_cancelled`, plus the existing `world.unsettled`, `school.invalid_state`, `school.conversation_open`, `commerce.service_active`, `school.paper_open`.

**Events:** `SchoolYearProgressed { GameInstant From, To; SchoolYearStopKind Stop; std::string StopId; }`, `SchoolYearDecisionRecorded { std::string DecisionId, ChoiceId; std::uint64_t Revision; std::string MarkTestId; }`. Last-result accessor `WorldSim::LastSchoolYearResult()` for the receipt, as `LastSchoolWeekResult` (`P/WorldReducer.h`).

**Budgets and tests** (`Docs/SYSTEMS.md` §7–8): season ≤ 400 ms, year ≤ 1.5 s; three personas; day/week/season/year equivalence on every persistent section except `WeekEquivalenceIgnoredPaths` and receipt text; each authored event once; interrupt and resume equal an uninterrupted run; exact in-process replay hashes (§6); ordinary play cannot pass an anchor; a deadline inside a countdown charge never marks a done block Missed.

**Not included:** adult time, ageing, other schools or calendars, any year call that chains `school.week.resolve`, any rule that decides a consequential choice or answers a paper without the player, and relationship or thread mutation by year decisions.

## 3. (b) Year conduct and its combination with dungeon conduct (P6-03)

**State.** `P/AwakeningInputs.h:AwakeningState` gains `ConductLedger YearConduct;`, after `Conduct`. It reuses `P/ConductLedger.h` types, `RecordConduct` and the `pw_conduct 1` text unchanged. Rules (`P/YearConduct.h`, `IsYearConductLedgerValid`):
- Empty while the Awakening is unseeded; immutable once `Granted`; every mark's `At` is before `Granted->At`.
- At most `YearConductMaxMarks = 5` marks, one per consequential decision. Every choice of a consequential decision, the refusal included, carries exactly one mark. The optional final decision carries none. So every complete year has the same evidence mass, as every dungeon action has the same total (`ConductActionTotal`).
- `TestId` = the decision ID, which must start with `year.`; dungeon test IDs never may. `ChoiceId` = the choice ID. Both must pass `IsConductTokenFair`, so IDs may not contain `household` or `family`. For example, the scene ID `p2.household_responsibility` cannot be a test ID.
- `Stakes` must equal `P/TutorialDungeon.h:TutorialConductStakes` (2), so a year mark and a dungeon test weigh the same.
- Written only inside the accepted `school.year.decide`, once. Replay, receipt regeneration and dungeon presentation never write it, and a second write of the same decision is refused (`ConductStatus::Replay`).

**Summaries** (all in `P/YearConduct.h`):

```
YearConductDimensionCap = ConductDimensionCap * YearConductMaxMarks / TutorialSituationCount   // 24*5/3 = 40, static_assert exact
SummariseYearConduct(L): T[d] = min(sum of entry points in d, 40); Milli[d] = T[d]*1000/40;
                         Band[d] = ConductBandFor((Milli[d]*24 + 999)/1000); evidence as SummariseConduct.
CombineConductSummaries(D, Y):            // D = SummariseConduct(dungeon), Y = SummariseYearConduct(year)
  nD = D.TestsRecorded, nY = Y.TestsRecorded
  nY == 0           -> return D unchanged (bit-identical: today's result)
  nD == 0           -> return Y
  both:  Milli[d] = (D.Milli[d] + Y.Milli[d]) / 2          // floor; each source at most half
         Band[d]  = ConductBandFor((Milli[d]*24 + 999)/1000)
         Evidence[d] = top 3 of both lists by Points*1000/cap(source), ties dungeon first, then resolution order
         TestsRecorded = nD + nY
```

Why 40: a full dungeon (3 tests × 12 points) and a full year (5 marks × 12 points) then carry the same total milli (36×1000/24 = 60×1000/40 = 1500). So five year choices cannot outweigh three dungeon tests. `BuildAwakeningInput(state)` sets `Input.Conduct = CombineConductSummaries(SummariseConduct(state.Conduct), SummariseYearConduct(state.YearConduct))`. `I/AwakeningSignals.cpp` and `I/AwakeningResolve.cpp` are unchanged: they read `Conduct.Dimensions[d].Milli` and `TestsRecorded > 0`. The capability conduct budget (`AwakeningConductBudgetPoints` 60) and the 60:40 Tattva mix are untouched. The budget stays fixed; only where it goes changes. `AwakeningCause.TestId/ChoiceId` now names either a `year.*` decision or an unchanged dungeon situation, frozen at grant (`AwakeningGrant::Input`). The grant check `I/WorldSaveAwakeningRules.cpp:R94RGrant` and the decoder `I/WorldSaveAwakeningDecode.cpp` (line 334, `grant.Input.Conduct = SummariseConduct(...)`) switch to the combined summary. With an empty year ledger that equals the old value, so every historical grant stays valid.

**Worked examples** (dimension order care, steadfastness, restraint, resourcefulness, attentiveness; stakes 2: primary 8, secondary 4, from `I/ConductLedger.cpp:ConductRows`).
1. **Year only.** Today's tutorial cannot reach this: even an immediate withdrawal records a `withdraw` test (`I/TutorialDungeon.cpp:WithdrawTutorialDungeon`). It is the defined, tested fallback for any future path that grants without a dungeon test. The marks: d1 assist, d2 hold, d3 assist, d4 improvise, d5 observe. T = (8+4+8, 4+8+4, 4, 8, 4+8) = (20, 16, 4, 8, 12). Milli = T×1000/40 = (500, 400, 100, 200, 300). Input = Y; `TestsRecorded` 5; conduct observed.
2. **Dungeon only** (every save before v15, and any life without year marks): crossing assist, corridor hold, delivery observe. T = (8+4, 4+8, 4, 0, 8) = (12, 12, 4, 0, 8). Milli = T×1000/24 = (500, 500, 166, 0, 333). `nY == 0`, so Input = D exactly, the same object today's `BuildAwakeningInput` produces. Same `AwakeningResult`, byte for byte.
3. **Both**: Milli = ((500+500)/2, (400+500)/2, (100+166)/2, (200+0)/2, (300+333)/2) = (500, 450, 133, 100, 316); `TestsRecorded` 8. Care's evidence keys: dungeon crossing 8×1000/24 = 333; year d1 and d3 8×1000/40 = 200 each. Order: crossing, d1, d3.

4. **Partial evidence: immediate dungeon withdrawal plus a full year.** Withdrawing at the first situation records one `withdraw` test (`I/TutorialDungeon.cpp:WithdrawTutorialDungeon`): restraint 8, attentiveness 4. D Milli = (0, 0, 333, 0, 166), 499 in total, against the year's 1500. Combined = ((0+500)/2, (0+400)/2, (333+100)/2, (0+200)/2, (166+300)/2) = (250, 200, 216, 100, 233).
**Intended behaviour, frozen.** "Equal shares" means equal weight per observed source, not equal evidence. Each observed source owns half of every dimension's reading. A thin source reads low in its half, and a dimension it did not observe counts as 0 there. Thin sources are not rescaled upward, because that would amplify one or two actions into a full profile. The year can never supply more than half, and neither can the dungeon. Nothing is penalised: the conduct capability budget is redistributed and always totals 60 (`AwakeningConductBudgetPoints`), so a thin dungeon changes where the budget goes, never how much there is. This matches today's dungeon-only behaviour, where an immediate withdrawal also yields low readings.

**Disclosure.** Each choice shows its action and dimensions before commit and in the year receipt. Marks never become XP, stats or projection evidence.

**Commands, events, refusals.** No new command: `school.year.decide` writes the mark. A content-valid choice whose mark is refused yields `school.year.conduct_refused` and nothing changes. Event: `SchoolYearDecisionRecorded::MarkTestId`.

**Not included:** marks from the optional final decision, from free play, or from any non-decision source; any change to `ConductMaxTests`, the dungeon ledger, signal weights or budgets.

## 4. (c) Obligation ledger (P6-04)

**Definition (owner, 2026-12-09).** An obligation is an accepted or assigned, disclosed commitment to a person. Only an `Active` obligation can be sacrificed. An offered commitment that is declined, and any foregone optional activity (football, coaching, unused study time), is not an obligation and appears only in opportunity receipts.

**State** (`P/ObligationLedger.h`, plain data, including only `GameClock.h`; `WorldState::Obligations`):

| Type and field | C++ type | Rule |
|---|---|---|
| `ObligationLedger::Revision` | `std::uint64_t` | +1 per accepted transition |
| `ObligationLedger::CountdownMirrored` | `bool` | True when the countdown opened in a v15+ world. False for migrated countdowns, which are then not mirrored |
| `ObligationLedger::Entries` | `std::vector<ObligationEntry>` | At most `ObligationMaxEntries = 32`, sorted by `Id` |
| `ObligationEntry::Id` | `std::string` | Fair stable token: year `oblig.year.<key>`, countdown the existing `oblig.<key>` |
| `Source` | `enum class ObligationSource : std::uint8_t { SchoolYear, Countdown }` | |
| `Origin` | `enum class ObligationOrigin : std::uint8_t { Accepted, Assigned }` | |
| `PartyId`, `PartyRole` | `std::string` | Identity ID of the person owed (`IsValidIdentityId`); fair role token (`care_worker`, `teacher`, `neighbour`, …) |
| `SourceDecisionId` | `std::string` | Exactly one of: a `year.*` decision ID (created by that decision's choice), `school.year.begin` (created by the disclosed default at begin), or `countdown.open` (created at the 18:00 opening) |
| `ExecutedBy` | `std::string` | What carries the commitment out: a `SchoolYearOrder` ID (year), or the countdown obligation ID (countdown); empty only for `WorkSubmitted` |
| `DisclosedAt`, `DueFrom`, `DueBy` | `GameInstant` | `DisclosedAt <= DueFrom < DueBy`; `DueBy` exclusive |
| `Alternatives` | `std::vector<std::string>` | At most 4 disclosed alternatives |
| `FulfilRule` | `enum class ObligationFulfilRule : std::uint8_t { KeptThroughDue, WorkSubmitted, BlockDone }` | `WorkSubmitted` needs `LinkedWorkId` (a `school_work_brief` ID) |
| `Status` | `enum class ObligationStatus : std::uint8_t { Offered, Active, Fulfilled, Sacrificed, Missed, Released, Declined }` | Saved by name; append-only |
| `Revision` | `std::uint64_t` | Starts at 1; +1 per transition; the command freshness token |
| `History` | `std::vector<ObligationTransition>`: `At`, `Kind` (`enum class ObligationTransitionKind : std::uint8_t { Created, Accepted, Declined, Renegotiated, NegotiationRefused, Fulfilled, Sacrificed, Missed, Released }`, saved by name), `Revision`, `CauseId`, `DisplacedBy` | At most 8, chronological |

**Commands.**

`obligation.apply`: `ObligationApply { ObligationApplyKind Kind; std::string ObligationId; std::uint64_t ExpectedRevision; }`, with `enum class ObligationApplyKind : std::uint8_t { Accept, Decline }`, Player only, Offered entries only. This is a single command type, as `P/WorldExamFollowup.h:P407UFollowupCommand` is.

**Sacrifice goes only through the source owner, atomically (defect fix, revision 2).** A generic Sacrifice would let the receipt say "sacrificed" while the rota order or countdown block still runs. There is therefore no Sacrifice, Renegotiate, Fulfil or Release command; those transitions are written only inside the owner's command that changes the execution:
- **Year:** `school.year.decide`, when the chosen choice declares `sacrifice <id>` together with a cancellation or replacement of the entry's `ExecutedBy` order in the same choice. The core verifies, in the command, that after the order changes no order executes the sacrificed commitment, and refuses `school.year.sacrifice_not_cancelled` otherwise. `DisplacedBy` is the choice ID and, for a replacement, the new order's ID. Renegotiate likewise rewrites the executing order's dates or days.
- **Countdown** (only while `CountdownMirrored`): `countdown.obligation.negotiate` Decline is the only sacrifice. The countdown removes the block itself (`CountdownDisposition::Declined`, `Minutes` 0) and the ledger records Sacrificed in the same command (`DisplacedBy = countdown.proposal.decline`). An accepted Share or Defer is Renegotiated; a refused one is NegotiationRefused and stays Active. The 18:00 opening creates Assigned, Active entries.
- **Fulfilment facts:** `KeptThroughDue` holds when the entry is still Active at `DueBy` and its executing order has run; `WorkSubmitted` holds when the linked brief was submitted before `DueBy` (`P/SchoolWork.h`); `BlockDone` holds when the staged countdown marks `CountdownObligationRecord::Done`.
- **Settlement (§1):** at the end of each accepted command, over the staged world, fulfilment facts are recorded first, then every Active entry with `DueBy <= Clock.Now()` whose fact does not hold becomes Missed, once, in ascending `Id`. **Missed is never a sacrifice (owner, 2026-12-09):** a Sacrifice is only a chosen release of a commitment; receipts list Missed separately.

**Refusals** of `obligation.apply`: `obligation.unknown`, `obligation.stale`, `obligation.not_offered` (Accept or Decline on any entry that is not Offered), `obligation.ledger_full`, `obligation.history_full`, `world.unsettled`. Inside owner commands: `school.year.sacrifice_not_cancelled` (a sacrifice whose executing order survives) and the existing `countdown.*` codes. A choice that targets a non-Active entry is refused by the content validator, and at runtime `school.year.stale`. **Event:** `ObligationTransitioned { std::string ObligationId; ObligationTransitionKind Kind; ObligationStatus From, To; std::uint64_t Revision; std::string DisplacedBy; GameInstant At; }`. Receipts and the "what I set aside" list query this ledger only.

**Worked example 1, a sacrifice.** Family life; the counterpart is the household adult from `P/LaneOrigin.h:LaneOriginBinding::CounterpartPersonId`.
- `school.year.begin`, Mon 2 Jun 2042 20:00 (the end of the lead-in). Installs `order.year.default_rota` (weekdays, 18:00, 60 minutes, `FromDay` 1 = Tue 3 Jun, `ToDay` 234 = Thu 22 Jan 2043). Creates `oblig.year.evening_rota`: Assigned, Active, rev 1, `SourceDecisionId = school.year.begin`, `ExecutedBy = order.year.default_rota`, `KeptThroughDue`, `DisclosedAt` 2 Jun 20:00, `DueFrom` 3 Jun 18:00, `DueBy` 23 Jan 2043 00:00. So `DisclosedAt <= DueFrom` holds. Party role is `rota_adult`; `household_adult` would fail `IsConductTokenFair`.
- The resolver stops at `year.d1_evening_order` at the same instant. Suppose the player keeps the rota there.
- At `year.d2_rota_redesign` (Sat 19 Jul 2042 18:00) the player picks `.release`, which declares `sacrifice oblig.year.evening_rota` and replaces `order.year.default_rota` with `order.year.d2_study` (weekdays 18:00, 60 minutes, from 21 Jul). In one command: decision record, year mark, order replacement, check that no order executes the rota, then ledger rev 2 Sacrificed with `DisplacedBy = year.d2_rota_redesign.release;order.year.d2_study`. Event `ObligationTransitioned{Sacrificed, Active→Sacrificed, 2}`.
- A retried decide is `school.year.stale`. Content that declared the sacrifice but kept the rota order is refused by the validator, and at runtime `school.year.sacrifice_not_cancelled`.
- The care-home life runs the same decision with party `person.care_worker` (the existing ID in `I/ConversationCareContent.cpp`), the same minutes and the same transitions. Choosing `.swap` instead rewrites the order's days, which is Renegotiated (rev 2, still Active), not a sacrifice.

**Worked example 2, a missed deadline.** At `year.d4_assigned_paper` (1 Dec 2042 19:00) the teacher's paper is disclosed and assigned: `oblig.year.assigned_paper`, Active, `WorkSubmitted`, `DueBy` 8 Dec 2042 09:00 (the start of `unit_test_2`). The player picks `.do_properly`. The choice adds dated order `order.year.d4_study` (`activity.study_at_home`, home, 19:00, 120 minutes, `FromDay` 2 Dec = day 183, `ToDay` 4 Dec = day 185) and dated order `order.year.d4_paper` (a 90-minute paper block on Fri 5 Dec, 19:00). The resolver runs 2 to 4 Dec, and on 5 Dec at 19:00 stops `PaperNeedsPlay`. The player begins the paper, surveys it, then closes the game screen without answering or submitting. Resolve resumes from 6 Dec 00:00. The `school.year.resolve` that crosses Mon 8 Dec 09:00 ends with settlement: no submission fact, so Missed (rev 2, stamped 8 Dec 09:00, `DisplacedBy` empty), exactly once. Replay, and resume from a save taken on 7 Dec, record it once at the same instant. The receipt lists it as missed, never as sacrificed. `SchoolWork` keeps its own lateness and recovery unchanged (`P/SchoolWork.h`).

**Three ten-day obligations for every origin (Q8 and owner answer 3, parity).** An obligation exists only when the context has a contact in its role (`I/CountdownRun.cpp`, the open loop). The Unreal context binds exactly one origin counterpart role (`Source/PerfectWorld/Private/PerfectWorldCountdownContacts.h:P315BuildCountdownContext`): `care_worker` for care origins, `sibling` for `adult_sibling_household`, and `parent`, `grandparent`, `relative` or `guardian` for the other templates. `neighbour` (Farida) and `teacher` are bound for every origin. `I/CountdownContent.cpp:Obligations` therefore gains five role-gated rows, so every origin gets exactly three:

| Role (origin) | Row ID | Owed to |
|---|---|---|
| `sibling` (adult sibling household) | existing `oblig.sibling_pickup` | the sibling |
| `care_worker` (rank 0) | new `oblig.care_tuition_escort` | the care worker; escorting the home's younger children to Saturday tuition |
| `parent` (parent household) | new `oblig.parent_saturday_errand` | the parent or guardian counterpart |
| `grandparent` (grandparent household) | new `oblig.grandparent_saturday_errand` | the same |
| `relative` (extended family) | new `oblig.relative_saturday_errand` | the same |
| `guardian` (any other template) | new `oblig.guardian_saturday_errand` | the same |
| `neighbour`, `teacher` (all origins) | existing `oblig.neighbour_shop_shift`, `oblig.teacher_hall_setup` | Farida; the teacher |

Every new row copies `oblig.sibling_pickup`'s numbers exactly: Saturday (day 1) 16:00, 60 minutes, walk, +15 honour, −45 decline, Trust with the same skew step and cap, defer to Sunday 16:00 at the same odds and costs, and share with `friend` at the same minimum relationship, minutes, odds and costs. One numbers table therefore serves four origins. The rows total 3 + 5 = 8, which is exactly `CountdownMaxObligations` (`P/CountdownContent.h`). Row text is for P6-05 and Sonnet review (needs owner). Parity test: for each of the six counterpart roles, the same choices give equal minutes, odds and standing.

**Not included:** obligations derived from every homework brief (only briefs named by a decision enter the ledger), NPC-initiated new obligations, and rolls inside the ledger (the countdown keeps its own seeds).

## 5. (d) School-year content schema (P6-02 loader, P6-05 author)

File `Data/Content/school_year/school_year.xi_slice.json`, type `school_year`. Text in `Data/Text/en/school_year.xi_slice.json` by key. It needs a schema in `I/ContentSchemas.cpp`, as other types have (implementer check).

```
{ "type": "school_year", "id": "school_year.xi_slice", "calendar": "calendar.nabapara_2042_43",
  "arrival": "2043-01-23T06:00",                       // < AwakeningState::AppointmentAt (09:00)
  "defaults": { "attendSchool": true,
                "rota":  { "activity": "activity.household_chores", "place": "home", "startMinute": 1080, "minutes": 60, "weekdays": 31 },
                "sleep": { "startMinute": 1320, "minutes": 480 }, "disclosureKey": "..." },
  "obligations": [ { "id": "oblig.year.evening_rota", "origin": "assigned", "partyRole": "rota_adult",
                     "createdBy": "begin" | "<choice id>", "fulfil": "kept_through_due" | "work_submitted",
                     "linkedWork": "<school_work_brief id>"?, "dueFrom": "...", "dueBy": "...", "alternatives": [...] } ],
  "decisions": [ { "id": "year.d1_evening_order", "at": "2042-06-02T20:00", "optional": false, "scene": "p2.<id>"?,
                   "variants": { "family": [CHOICE...], "care_home": [CHOICE...] } } ],
  "interrupts": [ { "id": "year.int.<key>", "at": "...", "scene": "p2.<id>" } ] }
CHOICE = { "id": "<decision id>.<key>", "textKey": "...", "refusal": bool,
           "disclosure": { "displaced": ["..."], "weeklyMinutes": int },
           "conduct": { "action": "assist|observe|evade|improvise|withdraw|hold" } | null,
           "orders": [ { "op": "set|remove", "id": "...", ... } ],
           "obligations": [ { "op": "create|sacrifice|renegotiate|release", "id": "...", "executedBy": "<order id>", ... } ] }
           // dated order: { "op": "set", "id": "order.year.<key>", "weekdays": int, "fromDate": "YYYY-MM-DD", "toDate": "YYYY-MM-DD",
           //                "activity": "...", "place": "...", "startMinute": int, "minutes": int, "paperBlock": "<brief id>"? }
           // no relationship or thread effects (§2)
```

Validator rules: IDs unique and fair; exactly five non-optional decisions plus at most one optional; anchors strictly increasing, in distinct campaign weeks, inside the calendar and before arrival; every non-optional choice has exactly one conduct action and the optional decision has none; both origin variants exist with the same number of choices and the same weekly-minute spread (parity); every sacrifice targets an obligation that is Active at that anchor and cancels or replaces its `executedBy` order in the same choice; a paper block names a `school_work_brief` whose availability covers that day; every referenced activity, scene and brief exists. The origin is `Commerce.Funding.HouseholdResourcesRank == 0`, which is care home (`P/Commerce.h:CommerceFundingPolicy`), never a payload. Anchors (**accepted by the owner, 2026-12-09**): d1 Mon 2 Jun 2042 20:00, d2 Sat 19 Jul 18:00, d3 Fri 14 Nov 16:00, d4 Mon 1 Dec 19:00, d5 Mon 5 Jan 2043 19:00, optional d6 Sat 17 Jan 09:00.

**Lead-in rule.** The playable lead-in day must complete each of the stream's six period bindings once: at most two in the foreground (`SchoolForegroundLimit`), the rest Attend. Otherwise every binding's first lesson stops the year (`I/SchoolWeek.cpp`, `firstLesson` sets `FirstOfKind`). Lead-in 15 to 20 minutes plus stops 15 to 25 minutes gives the decided 35 to 45 minutes.

**Not included:** schemas for later years, other schools or adult time.

## 6. (e) Slice checkpoint envelope (P6-08; no world-schema bump)

File `slice_checkpoint_<n>.json`, n = 1..4, in the life folder. It cannot collide with `checkpoint_<n>.txt` (`P/Checkpoints.h`). Written with `WriteSaveFile` (temp file, read back, validate, rename; the previous good copy is the store's `.bak`). Keys, all required, unknown keys refused:

| Key | Type | Rule |
|---|---|---|
| `format` | text | `perfectworld.slice_checkpoint` |
| `envelopeVersion` | integer | 1 |
| `kind` | text | `awakening_morning`, `countdown_evening`, `exam_morning` or `results` (n = 1..4 in this order) |
| `life` | object | `worldSeed` hex16; `creationHash` hex16 (FNV-1a 64 of the canonical creation text); `lifeId` hex16 (FNV-1a 64 of seed and creation hash) |
| `contentHash` | hex16 | `SliceContentHash` of the bound content |
| `build` | text | The build string, as the session log records it |
| `worldSeq`, `stateHash` | hex16 | Must equal the embedded save's `seq` and `stateHash` |
| `provenance` | object | `kind` `recorded_life` or `replay_reference`; `policyId` text, empty for `recorded_life` (§9) |
| `save` | text | The complete schema 15 world save, exactly as `SerializeWorldSave` wrote it |

Validation: the embedded save loads with `HashVerified` true, and its seed, creation and hash match the envelope. Phase rules: `awakening_morning` has the clock at the content's `arrival`, the year Arrived and no grant; `countdown_evening` has the clock at `CountdownStartInstant()` with the countdown open; `exam_morning` has the clock at `ExaminationAt` with the sitting unused; `results` has the examination closed. A wrong `lifeId` for the slot is refused. RNG identity is the embedded save's `rng` section. A content-hash function is absent today; P6-08 defines `SliceContentHash`. **Replay is a test property, not a load-time check (defect fix, revision 2).** No durable command-log format exists, and a loaded sim starts with an empty log (`P/WorldReducer.h:WorldSim(WorldState ...)`: "the command log starts empty"). Checkpoint validation therefore uses only the checks above: an authenticated embedded save, life identity, content hash and phase rules. Replay equality is a CTest that runs in one process. A scripted policy plays from `BeginWorldFromCreation` to each phase in a single `WorldSim`, and `ReplayCommandLog`/`ReplayCommandLogFromSnapshot` over that in-memory `Log()` must reproduce checkpoint 1's `stateHash`; the cursor boundaries are the `SchoolYearProgressed` stops. A restart test asserts that save → load → continue equals the uninterrupted run (`Docs/SYSTEMS.md` §8). No log is saved, so no section is added. Lossy session telemetry (`P509SessionLog`) is never replay authority.

**Not included:** prepared or hand-built saves, cross-life checkpoints, rotation beyond four.

## 7. The single save change: schema 14 → 15, hash 10 → 11 (P6-06 only)

**New saved content, in order.**
1. Awakening envelope `pw.awakening/2` (v15 only): after the `conduct` block comes a `year_conduct` block (`<byte length>` then the `pw_conduct 1` text of `AwakeningState::YearConduct`, always present, possibly `count 0`). v12 to v14 accept only `/1`; v15 refuses `/1`.
2. World key `school_year` after `examination`: `pw.school_year/1` text. Lines: `phase=`, then (unless inactive) `content=<id>,<hex16>`, `revision=`, `begun=`, `defaults=<hex16>`, `resolved=`, `pending=none` or `pending=<kind>,<id>,<at>,<day>`, `interrupts=<week>,<used>`, `orders=<n>` and n `order=<id>,<weekdays>,<fromDay>,<toDay>,<activityId>,<placeKind>,<startMinute>,<minutes>,<setBy>,<paperWorkId>` lines, `decisions=<n>` and n `decision=` lines, `consumed=<n>` and n `event=` lines, then `end`. Inactive is exactly `pw.school_year/1`, `phase=inactive`, `end`.
3. World key `obligations` after `school_year`: `pw.obligations/1`. Lines: `revision=`, `countdown_mirrored=0|1`, `entries=<n>`, each `entry=<id>,<source>,<origin>,<partyId>,<partyRole>,<sourceDecision>,<executedBy>,<disclosedAt>,<dueFrom>,<dueBy>,<fulfil>,<linkedWork>,<status>,<revision>,<alternatives ;-joined>` then `history=<m>` and m `transition=<at>,<kind>,<revision>,<cause>,<displacedBy>` lines, then `end`.
The revision-2 fixes add no saved section: dated orders, paper blocks and `ExecutedBy` are fields of these two texts, and replay needs no stored log (§6). These follow the `pw.school/1` conventions (`P/WorldSave.h`): canonical decimal, enums by stable name, an absent value as an empty field, printable ASCII without spaces or commas, and only the canonical spelling accepted.

**Hash 11** (`P/WorldHash.h`): sections meta, clock, flags, gates, rng, dayloop, conversations, doors, journal, commerce, school, awakening (now the `/2` text), examination, **school_year**, **obligations**.

**Migration.** Every v6 to v14 world, after its existing steps and authentication: `YearConduct` empty, `SchoolYear` Inactive, `Obligations` empty with `CountdownMirrored = false`. Nothing is reconstructed from receipts, flags, threads or countdown records; grants, the countdown and originals are preserved. v13 and v14 with hash 10 are authenticated with the hash-10 encoding (the awakening section over the `/1` text, without the two new sections) and load unverified; their first v15 save is certified. A migrated life whose clock is past the first anchor cannot begin the compressed year (`school.year.too_late`) and continues in ordinary play. The P5-03 follow-up migration is unchanged.

**Files touched** (the P6-06 declared list): `P/WorldState.h` (two members, two includes), `P/WorldSave.h` (`WorldSaveSchemaVersion = 15`, `WorldSaveLastWithoutSchoolYearVersion = 14`, documentation; it also corrects the stale "written as v9" and "(v13)" comments), `P/WorldHash.h` (11), `I/WorldSave.cpp` (version gate, `(14, 10)` historical pair, writer and reader calls; year conduct decoded with awakening), `I/WorldSaveReader.cpp` (v15 key set), `I/WorldSaveInternal.h`, `I/WorldSaveAwakening.cpp`, `I/WorldSaveAwakeningDecode.cpp`, `I/WorldSaveAwakeningRules.cpp`, `I/WorldHash.cpp`, new `I/WorldSavePhase6.cpp`, `I/WorldPhase6.cpp` (reducer routing), `I/WorldReducer.cpp`, `P/Commands.h`, `P/WorldReducer.h`, `I/WorldCountdownCommands.cpp` (mirroring), `Tests/WorldSavePhase6Tests.cpp`. Fixtures for every supported version are kept forever (`Docs/SYSTEMS.md` §8).

## 8. Frozen items

Typed state of §2 to §4; command TypeIds, payloads and refusal codes; the equal-shares formula and `YearConductDimensionCap = 40`; the year stakes rule; dungeon-only identity; the sacrifice definition and statuses; Missed never a sacrifice; sacrifice only through the source owner; settlement after staging; anchor interception on every time path; dated orders and `PaperNeedsPlay`; year effects limited to persisted owners; partial-evidence behaviour; the six anchor dates; three ten-day obligations for every origin (rows by role); legacy lives past d1 keep ordinary play; the save order and text headers; hash 11 section order; migration defaults; the envelope keys.

## 9. Where Q6 plugs in (left open)

The envelope always stores `provenance`. If the owner accepts replay-derived reference lives, a tool or CTest runs each scripted policy (combat-led, non-combat, deliberately poor; `Docs/ROADMAP.md` M4-19) from creation in one process, and writes the checkpoints it reaches as `replay_reference` with a `policyId`. Reproducibility comes from rerunning the policy against the same build and content (`contentHash`), never from a stored log, so no durable log format is needed. If the owner refuses, only `recorded_life` is ever written and the selector lists earned checkpoints alone. Neither answer changes the world save, the hash or this envelope. Certification resources (hardware, eight testers, session allowance) remain open and do not affect P6-02 to P6-08.

## 10. Open points

**Answered by the owner 2026-12-09, now frozen:** the six anchor dates as written; Missed is recorded separately and never counts as a sacrifice; every origin has three ten-day obligations (rows by role, above); legacy lives past the first anchor keep ordinary play.

**Needs owner**
1. That the optional final decision leaves no conduct mark, keeping every complete year at five equal marks.
2. The text of the care-home row and the four parent/guardian rows, and the year rota's role token `rota_adult`.
3. **New, from the defect 2 fix:** year decisions change no relationship or thread state in this slice, because those owners are not persisted. The person affected is recorded only as the obligation's party, and the decision-2/3 "relationship act" records in `COMPRESSED_YEAR.md` §3 are deferred. Accept that, or order a separate persistence step (`SchoolLifeState`, `EventLog`, `RelationshipBook`, `ThreadSet`: codecs, hash coverage, migration), which would join the same 15/11 bump.
4. **New, from the partial-evidence rule:** confirm source-level equal shares, under which a thin dungeon halves the year's readings, rather than rescaling thin sources.
5. Still open: Q6 and certification resources.

**Needs implementer check**
1. `I/TutorialDungeon.cpp:69` records `TutorialConductStakes` (2), while `Data/Content/tutorial_content/tutorial.awakening.json` says `"stakes": 1`. The examples use the code value.
2. The plan names `I/Countdown.cpp` (P6-04); it is absent. The real files are `I/CountdownContent.cpp` and `I/CountdownRun.cpp`.
3. `P/SchoolYearState.h` is needed to avoid an include cycle but is not in P6-02's list.
4. That adding five countdown rows leaves opened v12 to v14 countdowns valid (`IsAwakeningStateValidInWorld` via `QueryWorldCountdown`), and that the roles `parent`, `grandparent`, `relative`, `guardian` pass `ValidateCountdownContext` and `IsConductTokenFair`. The `ConductLedger.h` comment mentions "close relatives", but the actual word list in `I/ConductLedger.cpp` has none.
5. Sharing the day primitives without editing `I/SchoolWeek.cpp` or `I/WeekCompression*.cpp` (outside P6-02's files). `WeekResult` holds a whole `WorldState` per segment; the season budget forbids per-day copies.
6. `activity.household_chores` at the care-home place; a `school_year` schema in `I/ContentSchemas.cpp`.
7. The order of the `year_conduct` block inside `pw.awakening/2`, and the hash-10 awakening encoding used for historical authentication.
8. `RunTimeTo` gains a year-anchor stop beside `StopForTutorialBoundary`, and the settlement pass runs at the end of `Submit` over the staged world. Both live in reducer files (`I/WorldReducer.cpp`, P6-06's list).
9. `P/WorldSave.h` comments still say "Saves are always written as v9" and "Always the current schema (v13)", while `WorldSaveSchemaVersion` is 14; correct them in P6-06.
