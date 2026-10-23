# Grok KRK quarter-board measurement and restoration diagnosis

Candidate instruction/source commit: `ec8b3428e28eaa6d37f0b62584bcad356ff6cbd9`.
Candidate runtime source identity: `5aea58a16fad4193` (unchanged).
Received measurement commit: `5e17c2974a0b855d7e3cfbdd4a752d9dc188929b`.
Receiver replay checker: `afe507a57b420a69d20836f90e50f6324eb9e8fa`.
Recorded diagnosis: `625f23e6dd59d06a94a90a9188aa2d97d2c1344f`.
Independent selector raw SHA-256:
`e04d0a779f502adbed769d52695dd179ff7c9a785817e2dc0324822cf523fb4b`.
Reviewer: Codex. Date: 2026-10-20. Limited witness replay, not a second exhaustive run.

- **GM1 — Frozen failed result retained.** Grok reports 8,840 universally
  mating starts and 166,328 looping starts out of 175,168. The all-start maximum
  and mean are undefined; the reported 15-move maximum applies only to its
  successful cohort. Aggregate coverage/counts are not independently rerun here.
- **GM2 — Loop independently reproduced.** Every White and Black move of the
  supplied loop replays legally against the exact selector. Board and method
  state repeat after White moves one and nine; extending once confirms threefold
  after move 17. The 15-move successful-cohort example also replays to mate.
- **GM3 — Restoration memory causes the witness.** From Kd4/Rc3 against Ka1,
  Kc4 Kb1 Kb3 Ka1 leaves continue-R2 memory with had_cage=false. R3 itself opened
  the cage; stamp_after records its absence after White's move. R2 rejects that
  flag, so selection falls through to R3 Kc2 rather than restoring. A one-turn
  copied-state probe with had_cage=true selects only legal R2 Rc2 and rebuilds
  the cage. No selector file, adopted rule or production controller is changed.
  This diagnoses the witness, not every failed start or a corrected full-domain
  bound. The frozen reading's temporal interpretation must remain in the record.
- **GM4 — Follow-up.** Reconcile restoration with the written R3-to-R2
  continuation, preserve the original run, and measure any revised selector
  separately before reassessing other findings. The reported failure is of the
  frozen implementation and does not alone establish failure of the intended
  method. Any proposed playing-instruction change still needs Daniel's agreement.
- **Preservation and checks.** Run-input hashes, selector/reading identity and
  reported harness identity match. All eight received files retain exact bytes,
  including original CRLF logs. The access file still describes stage one;
  stage-two access details and a complete tool trace are pending. Exact replay
  identities, documentation links/dependencies and whitespace checks pass.

Permanent evidence and reproduction are in
`decisions/krk-quarter-independent-2026-10-19.md`; TASKS.md records pending work.
Self-contained feedback for Grok is retained with the stage-two evidence and
copied outside its original workspace. No full author-code comparison is claimed.
