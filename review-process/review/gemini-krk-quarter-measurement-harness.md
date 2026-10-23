# Gemini KRK quarter-board measurement harness review

Reviewed harness/checker commit: `fdc145190fc853cb24699d995b4ca677de7b49a8`.
Recorded negative-control evidence: `2e691712b570050b8bfba1fa9e92c3050aaca9c0`.
Harness raw SHA-256:
`7b6fc3dc828ce7e3ceac130b81101865b373175f401d83ba8b34088437d118b6`.
Candidate instruction/source commit: `ec8b3428e28eaa6d37f0b62584bcad356ff6cbd9`.
Candidate runtime source identity: `5aea58a16fad4193` (unchanged).
Reviewer: Codex. Date: 2026-10-19. Synthetic analyzer controls, not chess measurement.

- **MH1 — Threefold false negative.** The actual analyzer reports zero
  threefold repeats for acyclic board/memory path A–B–A–C–A. It detects twofold,
  but descendant-local pruning can discard the history needed at C. Counts on
  the running real graph are still unknown; a complete acyclic graph with zero
  possible twofold repeats independently excludes threefold despite this bug.
- **MH2 — Statistics after failure.** A root with a mate choice and a rook-loss
  choice receives a failure flag but numeric all-start maximum and mean. These
  must be undefined after any failing start or incomplete run. This defect does
  not by itself invalidate numeric values for a genuinely all-successful run.
- **MH3 — Failure report crashes on cycles.** A cyclic root is excluded from
  max_moves and then indexed unconditionally, raising KeyError. This prevents
  the complete report rather than producing a false success.
- **Checks and scope.** A trivial mating baseline passes; all three defective
  behaviors reproduce using the pinned committed checker on the retained
  harness. Exact identities were checked before recording. Selector, reading,
  original access file and running harness file are unchanged. No exhaustive
  run was started or interrupted, no production code was changed, and no method
  failure or new bound is claimed. Documentation and whitespace checks pass.

Permanent evidence and reproduction are in
`decisions/krk-quarter-independent-2026-10-19.md`; TASKS.md records the follow-up.
A self-contained feedback copy is prepared for Gemini outside its running
workspace. Preserve the current output before any corrected, separately
identified harness run; record that feedback as an additional reviewer input.
