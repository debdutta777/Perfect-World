References below use **Contract** = [Docs/PHASE6_CONTRACT.md](D:/PWWork/worktrees/w-p601/Docs/PHASE6_CONTRACT.md).

1. **Contract §2 — Ordinary play can bypass mandatory anchors.** Resolution restarts at `max(ResolvedThrough, Clock.Now())`, but no rule handles anchors crossed while `AwaitingPlay`, or prevents time advancing while `AwaitingDecision`. The five required decisions can become unreachable or occur after their dates.  
   **Fix:** integrate anchor interception into every time path and define reconciliation of pending stops before advancing the cursor.

2. **Contract §§2, 5, 7 — Relationship and thread consequences lack persistence.** Decisions invoke existing owners, but `WorldState.h` contains no `SchoolLifeState`, `RelationshipBook`, `ThreadSet` or scene event log. `SchoolLife.h::ChooseSchoolScene` requires those mutable owners; adding only year/obligation sections cannot save or hash their consequences.  
   **Fix:** freeze authoritative ownership, atomic updates, codecs, hashes and migration defaults for every affected scene owner.

3. **Contract §4 — Generic sacrifice can contradict the actual commitment.** Player `obligation.apply Sacrifice` can terminate a countdown entry without declining its countdown block, or terminate the rota entry without changing its standing order. The receipt then reports a sacrifice while the original commitment still executes.  
   **Fix:** route sacrifice through the source owner atomically, requiring a valid disclosed cancellation or replacement.

4. **Contract §§1, 4, 7 — Countdown fulfilment/deadline ordering is not integrated.** `WorldCountdownCommands.cpp` charges time before installing the resolved countdown, whose `Done` flags establish fulfilment. A deadline handler inside that charge can mark a successfully completed block Missed before mirroring sees Done. The stated fulfilments-before-deadlines ordering does not specify how to bridge this existing sequence.  
   **Fix:** stage countdown fulfilment facts before deadline settlement and commit both representations together.

5. **Contract §4, worked example 1 — The opening obligation is invalid.** Begin/disclosure occurs at 20:00, but `DueFrom` is 18:00, violating `DisclosedAt <= DueFrom`. Its source also cannot satisfy the declared `SourceDecisionId` alternatives: creation is by begin, not a `year.*` decision or `countdown.open`.  
   **Fix:** disclose before the interval starts and explicitly represent begin-created provenance.

6. **Contract §§2, 4–5, 10 — The frozen order type cannot express the paper example.** `SchoolYearOrder` has weekday recurrence and an activity, but no effective date range, work ID or submission operation. It cannot encode “study 2–5 December, submit on 5 December”; `SchoolWorkCommand` also requires a paper lifecycle, not merely an activity completion.  
   **Fix:** specify dated orders and the exact authorised work-command sequence, including unanswered-paper behaviour.

7. **Contract §§6–7; plan P6-02/P6-08 — Replay provenance is not durable.** Checkpoint validation requires replay from creation, but no persistent command-log format, storage or continuation rule is assigned. `WorldReducer.h` explicitly says a loaded `WorldSim` starts with an empty log.  
   **Fix:** define durable log segments, snapshot anchors and restart continuation before relying on checkpoint replay validation.

**Contract §3 — Arithmetic checks out:** year `(500,400,100,200,300)`; dungeon `(500,500,166,0,333)`; combined `(500,450,133,100,316)`. Cap 40 equalises complete five-mark/three-test sources before rounding, with 50/50 coefficients. It does **not** equalise partial evidence: immediate withdrawal contributes 499 total milli versus the example year’s 1500.

**Sound:** duplicate conduct rejection, dungeon-only identity, empty-ledger migration and terminal-status deadline deduplication are specified correctly; no chained-week or examination-policy violation found.

**Verdict: READY AFTER FIXES — 1–7.**