1. **Design verdict: a tuning defect, not an explicit percentile-rule violation.** `Docs/AWAKENING_AND_EXAM.md`, “The Tower Examination → Floors are not all combat,” requires scoring both distance and performance; “Failure” requires meaningful poor results with a continuing life. `Docs/GAME_PLAN.md` §1 requires equal dignity and playable opportunities across paths; §4, Phase 5 requires substantive non-combat coverage and usable futures after poor results. These support attainable excellence, not automatic excellence for finishing. None prescribes a national score distribution or requires every completion band; nevertheless, collapsing all completed authored performances into “strong” undermines the intended differentiation.

`Docs/SYSTEMS.md` §2.6 assigns performance scoring to the portable core; `Docs/SYSTEMS_CATALOGUE.md` §3.6, “Tower,” specifies 80:20 discipline/common judgment and defeat costing rank. `GAME_PLAN.md` §10, decision 2026-11-22, establishes one sitting per life and supersedes older retake text. A poor result must remain playable without another examination.

2. **Recommend (c): recalibrate only the synthetic cohort.** In `Tower.cpp::NationalRank`, replace peer-score generation with this exact 999-peer distribution:

- Peers 0–99: `-500 + 56*i` (100 peers, ending at 5044).
- Peers 100–998: `5100 + (i-100)` (899 peers, ending at 5998).

Keep rank = 1 + peers scoring at least the player’s score, cohort size 1000, and decile = ceiling(rank/100). This is provisional slice tuning, not an empirically representative national population. Preserve scoring, recovery, credentials, and route parity. The lower tail matters: simply moving every peer above 5000 would erase the rank penalty for early defeat.

Using the production runner’s integer truncation:

| Completed choices | Total | Rank | Decile / outcome |
|---|---:|---:|---|
| All opt1 | 6000 | 1 | 1 / strong |
| All opt2 | 5469 | 531 | 6 / poor |
| Opt2, opt3, opt2 on each floor | 5547 | 453 | 5 / middle |
| Floor 1, beat 1 opt3; every subsequent choice opt1 | 5946 | 54 | 1 / strong |

The mixed example has exactly one mistake per floor: reserve resets at each route, and strain 4 against reserve 4 survives. Its better score than all-opt2 exposes the existing recovery reward inversion; this cohort-only fix does not correct that separate issue. It preserves recovery after one mistake and keeps perfect non-combat play nationally excellent. Rank-gated offers will change accordingly; unconditional qualification routes remain available.

3. **Existing tests requiring repinning or replacement fixtures** (all under `Tests/`):

- `TowerTests.cpp`, `TestRoutesAndRanking`: empty rank 923→991; zero-quality completion 461/decile5→937/decile10. Replace boundary qualities 800/780 with 967/966, yielding ranks 99/102 and deciles 1/2. Preserve strict defeat-worsens-rank assertions.
- `SchoolFollowupContentTests.cpp`: the 300/300 “middle” fixture becomes poor; 900/900 supplies a middle fixture.
- `ExamResultTests.cpp`: `P403Outcomes` and `P403ZeroPractice` need new middle fixtures.
- `ExamContractTests.cpp`, `P401RealContent`: the low-choice graph evaluator result becomes poor, not middle.
- `ExamFollowupTests.cpp`, `P407UOutcomes`, and `WorldExamTests.cpp`, `P405RealExits`: floor-3 ejection becomes poor; retain middle coverage through a completed mixed run.
- `WorldExamSittingsTests.cpp`, `P413OneLife`: qualities 500 and 0 become poor; add quality 900 for middle coverage while preserving one-sitting assertions.

Perfect-score/parity expectations remain valid. Read-only review with GPT-6 Astra second opinion; arithmetic checked independently, CTest not run.
