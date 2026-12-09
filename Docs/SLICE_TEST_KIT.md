# Slice test kit: blind playtests of the vertical slice

**Status: DRAFT for the owner (P5-10, first part, 2026-12-09). Nothing in this kit is a PASS until the owner records it.** Sections 4 and 5 are never shown to testers. Sections marked PLACEHOLDER describe things that do not exist yet (section 6).

Sources: `Docs/PHASE5_PLAN_2026-11-22.md` (P5-10, M4-13 to M4-21 rows), `Docs/ROADMAP.md` §8 M4-17 to M4-21, `Docs/GAME_PLAN.md` §8 and §10, `Docs/POST_EXAM_WEEK.md`, `Docs/COMPRESSED_YEAR.md`, `Docs/PLAYER_GUIDE.md` (controls), `Scripts/read_session_log.py`, `Source/PerfectWorld/Private/PerfectWorldSliceSessionLog.cpp`.

What the blind test is for (`ROADMAP.md` M4-20, `GAME_PLAN.md` §8 M4): eight testers; at least six explain their own awakening; at least six name an obligation they sacrificed; every tower route is found independently; non-combat routes are judged substantive; poor results still carry on. The owner, not this kit, decides whether those are met.

---

## 1. Tester briefing (read aloud or hand over as written)

Do not add to it, and do not answer questions about what to do or what is best. If asked, say: "Do whatever you would like to do."

> Thank you for helping. You are playing an early development build of a game called Perfect World: Awakening. Everything is made of plain blocks. That is intentional, and we are not asking about how it looks.
>
> You play a sixteen-year-old student. The game is about living a life, and you may spend your time however you like. There is no correct way to play, and nothing you do is wrong. We are testing the game, not you.
>
> **Controls** (`Docs/PLAYER_GUIDE.md`, keyboard defaults):
> - Move: W, A, S, D. Run: Left Shift. Jump: Space.
> - Look: mouse. Interact: E.
> - Switch between first-person and third-person camera: V.
> - Inventory: I. Pause menu: Escape (it also holds the week planner, settings and save).
> - A gamepad also works: left stick to move, Y to switch camera, Menu/Start to pause.
>
> You will play for about [FILL IN: minutes, owner to set after the first internal run]. You may stop at any time, for any reason, without saying why. We record what the game itself logs on this computer: the choices you make and the game time they take. We do not record your screen, your voice or your name, and nothing is sent over the internet. Afterwards we will ask you a few open questions. Please answer honestly, including "I don't know."

Facts to check before use: the PLAYER_GUIDE key table lists Look as mouse and Interact as E in its test steps (the guide's table rows for those two were not re-read in full by the author of this kit; confirm both on the build under test). The guide states a "default" binding table that can be changed in Settings, so reset to defaults before each tester.

Do NOT mention: tower routes, combat versus non-combat floors, the examination, scoring, deferring or declining, the rank system, or that results vary.

## 2. Session setup (for the person running the test)

**Build.** Packaged Windows Development build, version: `[FILL IN: e.g. vX.Y.Z-alpha]`. Source commit: `[FILL IN]`. The package is produced by `Scripts/package_windows.py`. Use only a package that the owner has approved for blind testing; never an editor session (the log and performance behaviour differ).

**Before the tester arrives**
1. Record the package hash and source commit (section 5). Hash the executable and the package folder with the method the owner uses for releases; the log also records its own hashes (below).
2. Use a clean user profile or empty save folder so no earlier life is present. Do not let a tester continue another tester's save.
3. Close anything that shows the owner's own routes or notes. Keep section 4 of this document out of sight.
4. Confirm the screen and input device. Note them in the results record.

**Starting.** Currently the kit starts from a new life (character creation at exactly 16, Class XI, Kolkata; `GAME_PLAN.md` §1). The slice start, the compressed year, is PLACEHOLDER (section 6). The tester may use a preset or spend their 1,000 creation points freely. Do not advise on choices.

**During play.** Sit out of view or behind the tester. Do not speak except to the safe-stop line. Write timestamped observer notes: where they hesitate, what they read, what they try to do and cannot. Note any crash or freeze with the clock time. If the tester asks for help, write down the question and what they were looking at, and reply "Do whatever you would like to do." Stop on request, at once.

**Where the log appears.** The game writes one JSON Lines file per run, `session_<GUID>.jsonl`, in a `SessionLogs` folder under the project's Saved directory (`PerfectWorldSliceSessionLog.cpp`: `ProjectSavedDir()/SessionLogs`). For a packaged build this is normally inside the package's `Saved` folder; the exact path has not been verified on a packaged candidate, so search the package folder (and the user profile) for `session_*.jsonl` after the first run and write the real path into the results record. The file is written on a background thread and finished at engine shutdown, so quit the game normally (Pause menu, then quit) before reading it. A crash may leave an incomplete final line.

**What the log records** (header and rows of schema `pw.slice_session/1`): session id, UTC start, build version, engine version, SHA1 of the executable, game module, core module, content files and manifest; command IDs with accepted or refused status, item IDs, charged game minutes, receipts with set-aside alternatives; follow-up task outcomes; exam transition events (sitting, transition, participation); save/load/continue/restart boundaries with a world hash and seed.

**What it never records** (source comments in `PerfectWorldSliceSessionLog.cpp` and `read_session_log.py`): no network transport; no executable paths, machine names or user names; no creation, identity or placement data in the slot-tracking record; no screen, audio or typed text. Absence of a command never proves an opportunity was refused. If the reader prints `GAP: N observations dropped`, the reconstruction is partial; say so in the record.

**Reading the log** (standard-library Python, from the repository):

```
python Scripts/read_session_log.py <path-to>\Saved\SessionLogs
```

It accepts files or a directory and prints each session with build and hash header, then one line per recorded command, receipt, follow-up outcome, exam transition and completed activity, with game time (the game clock starts Monday 2 June 2042, 06:00) and real seconds elapsed. Save the output to a text file next to the raw log.

**Afterwards, save** in one folder named by tester number and date:
- the raw `session_*.jsonl` file(s), unedited;
- the reader output;
- the package hash and the source commit (copy from section 5);
- the observer notes and the completed interview rubric (section 3);
- any crash dump or log the game wrote (do not edit);
- the route-discovery sheet (section 4), ticked from the log and the notes.

Do not save names, faces, email addresses or recordings of the tester.

## 3. Interview (after play, before showing anything)

Ask in this order. Wording is deliberately open. Do not hint, reword to help, or confirm or correct an answer. Allowed follow-ups: "Anything else?" and "What makes you say that?" Do not offer the log as a reminder until all four questions are done.

| # | Ask | What it tests (plan) |
|---|---|---|
| Q1 | "Your character awakened. In your own words, what happened, and why do you think it happened to your character?" | Explain awakening evidence (M4-20: at least 6 of 8) |
| Q2 | "Looking back over your character's time, was there anything you gave up, or let slip, to do something else? Tell me about one." | Name one sacrificed obligation (M4-20: at least 6 of 8) |
| Q3 | "What was your examination result? How did the game come to that result, and what would you do next?" | Explain result and next action |
| Q4 | "Imagine your character's week after the result was an ordinary one, or a disappointing one. Would you want to keep playing it? Why, or why not?" | Why an ordinary or poor-result week is worth continuing |

Optional open closers (not scored): "What was confusing?" "Was there anything you wanted to do and could not?" "What would you tell a friend about it?"

**Observer rubric.** Mark one box per question. Judge against what the log shows the character actually did (`read_session_log.py` output), not against a model answer. An answer counts if it names evidence that really occurred in that tester's own session.

| # | Explained unprompted | Explained when asked (a neutral follow-up was needed) | Could not explain |
|---|---|---|---|
| Q1 awakening evidence | [ ] | [ ] | [ ] |
| Q2 one sacrifice | [ ] | [ ] | [ ] |
| Q3 result and next action | [ ] | [ ] | [ ] |
| Q4 worth continuing | [ ] | [ ] | [ ] |

Record the tester's words in a short note beside each box. Whether "explained when asked" counts toward the M4-20 threshold is an owner decision (`ROADMAP.md` M4-20 says only "explain"); record all three categories so the owner can apply either reading.

Q4 note: a tester saying they would stop is a finding, not a failure of the tester. Record the reason given (rules unclear, pacing, block readability, or the week itself), because findings must be labelled by what they establish (`PHASE5_PLAN_2026-11-22.md` M4-20 row).

## 4. Route-discovery sheet (WITHHELD from testers)

Tick only what the tester reached by their own choice without a hint. A scripted scenario or a fixture-selected route does not count (section 5).

**Post-examination outcomes** (`POST_EXAM_WEEK.md` §1, §2; classification by `SchoolFollowupOutcome`, `Source/PerfectWorldCore/Private/SchoolFollowupContent.cpp`: decile 1 `strong`, deciles 2 to 5 `middle`, deciles 6 to 10 `poor`, plus `withdrawn`, `deferred`, `declined`):

| Outcome | How it arises | Found on own | Notes |
|---|---|---|---|
| Strong | Completed the climb in the top decile, by any route | [ ] | |
| Middle | Completed in deciles 2 to 5 | [ ] | |
| Poor | Completed in deciles 6 to 10, or ejected from the tower | [ ] | |
| Withdrawn | Left the tower early (safe-area or in-climb withdrawal) | [ ] | |
| Deferred | Used the single deferral; sitting moves to the next 2 February (`GAME_PLAN.md` §10, 2026-11-22) | [ ] | |
| Declined | Declined the examination | [ ] | |

**Current scoring facts** (`GAME_PLAN.md` §10, row 2026-11-22, "Tower ranking: recalibrate the synthetic cohort"): perfect play is strong (rank 1); one recovered mistake per floor is middle (rank 453); all second-best choices is poor (rank 531); an ejection is poor. The cohort is a provisional 999-peer slice fixture in `Tower.cpp`, not a national distribution. The examination is one sitting per life: entering, declining or missing the entry window uses it (`GAME_PLAN.md` §10, 2026-11-22). Do not tell testers this; if a tester stops after poor results, ask nothing about it beyond Q4.

**Tower routes.** Three floors, three routes each, from `Data/Content/tower_scenario/p2.*.json` (the `_p404` files are variants). Which method a route favours is the data's `primaryMethod`; `allowsCombat` is the data's flag.

| Floor | Route ID | Method | Combat allowed | Found on own |
|---|---|---|---|---|
| 1 | `tower.route.encounter` | endurance | **yes (the combat route)** | [ ] |
| 1 | `tower.route.pace` | endurance | no | [ ] |
| 1 | `tower.route.team_transit` | endurance | no | [ ] |
| 2 | `tower.route.changed_rule` | analysis | no | [ ] |
| 2 | `tower.route.design` | construction | no | [ ] |
| 2 | `tower.route.stabilise` | construction | no | [ ] |
| 3 | `tower.route.alliance` | negotiation | no | [ ] |
| 3 | `tower.route.mediation` | negotiation | no | [ ] |
| 3 | `tower.route.supply` | logistics | no | [ ] |

The phrase "combat and non-combat routes" in the plan means: one route marks combat as allowed in its data, the other eight are non-combat. If the owner's intended definition of "combat route" differs, the owner should say so; this sheet follows the data. Route IDs were read from the scenario files' `route` field for `encounter`; the other eight follow the same `tower.route.<name>` pattern but were not each opened. Confirm against the files when this sheet is first used.

Non-combat routes are also judged for substance (M4-20): record in the notes whether the tester's non-combat play involved real decisions or was a click-through. This is an owner judgement.

## 5. Results record (one per tester; owner completes the owner-only rows)

Copy this block for each session. Use a tester number only. No names, ages, contact details or photographs.

```
Tester id (number only):            T-__
Date:
Observer initials:
Source commit (full SHA):
Package / version:                  [FILL IN]
Package hash (method + value):
Executable SHA1 (from log header):
Content SHA1 / manifest SHA1 (from log header):
Hardware and input (generic):
Session length (real minutes):
Stopped early? (tester choice / crash / time):
Log file path found:                [write actual path]
Log gaps reported by reader (GAP lines):
Defects found (id, what, when, severity):
Interview marks Q1 / Q2 / Q3 / Q4:  (see section 3)
Outcome reached (section 4):
Routes found on own (section 4):
Rules comprehension / pacing / block readability findings (label each):
```

**Owner-only rows.** Each defaults to awaiting owner. Only the owner changes a row, and only with evidence recorded in `Docs/STATUS.md` and, for M4-21, `Docs/GAME_PLAN.md` §10.

| Row | What it needs (`ROADMAP.md` §8; `PHASE5_PLAN_2026-11-22.md`) | Status |
|---|---|---|
| M4-13 | Top, middle and bottom results each lead to a playable first week; owner judges the bottom one is worth playing | **awaiting owner** |
| M4-18 | Cooked measurements within M1-12 budgets on the benchmark route, dungeon and tower, with blocks and with proxies; a two-hour run without a crash | **awaiting owner** |
| M4-19 | Owner completes three internal playthroughs (combat-led, non-combat only, deliberately poor); every blocking issue fixed | **awaiting owner** |
| M4-20 | Eight blind testers meeting the gate in the opening section above | **awaiting owner** |
| M4-21 | Owner records the decision: pass moves on to M5; failure sends projection and scoring back to design | **awaiting owner** |

**Rules that bind this record**
- Scripted scenario passes (the lane acceptance runner, fixture-selected routes, forced-route tests) prove that a route or outcome is reachable. They never prove independent discovery by a person (`PHASE5_PLAN_2026-11-22.md` P5-10).
- Nothing in this kit is a PASS until the owner records it. If recruitment, hardware or judgement is unavailable, write "awaiting owner", not PASS.
- A failed gate produces a bounded repair order and a rerun, not automatic content expansion.
- Findings must be labelled by what they establish: rules comprehension, pacing or block readability. Final art acceptance is M9, not this test.

## 6. Not ready yet

| Item | State | Effect on this kit |
|---|---|---|
| Slice checkpoints (awakening morning, first countdown evening, exam morning, results) | Not built. P5-07 (core) and P5-08 (game) are open; M4-16 is "not started"; `ROADMAP.md` M4-16 | PLACEHOLDER: no checkpoint instructions. Testers cannot start at a checkpoint. |
| Compressed-year lead-in (the R6 slice start) | A proposal only (`Docs/COMPRESSED_YEAR.md`, pending owner acceptance); not implemented | PLACEHOLDER: the kit starts from a new life. The 34-week year and its five decision points do not exist in play. Time to reach Awakening Day with a new life is unmeasured, so the briefing length is a blank. |
| Post-exam week gameplay (P5-02 to P5-06) | Outlines only (`Docs/POST_EXAM_WEEK.md` is a proposal pending owner acceptance). Attending a school session records attendance only. | Q3 and Q4 can only be asked about what the build actually does. Mark what was playable in the results record. |
| Owner accepted R4 hardware and budgets, and a tester pool | Open (`GAME_PLAN.md` §12 M) | Recruitment and benchmark rows stay awaiting owner. |
| Packaged `SessionLogs` path | Not verified on a packaged candidate | Record the real path on the first run. |

## Verification status of this kit

Written, not run. No tester has used it and no log was read with it. The briefing, interview wording and rubric are drafts for the owner to edit after the first internal rehearsal (M4-19).
