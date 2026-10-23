# Common phase-entry convention

Reviewed repository commit: `9eaa18d2f46450d6cd3283557bdcfca90633f29f`.
Runtime source identity: `85c2b8f9c8206ca2`; source unchanged.
Reviewer: Codex. Date: 2026-10-18. Documentation-only follow-up.

- **C1 — Exact requested carry-over.** Copy the accepted KRK half-board
  phase-entry paragraph word for word into "How to perform the instructions"
  in KRK quarter-board, KQK cage-knight, KQK half-board and KQK quarter-board.
  Phase references check entry; named-rule references resume without that
  entry check. Individual rule conditions and continuations remain intact.
- **C2 — Scope verified.** All five documents contain the exact same
  paragraph once. Removing that insertion from each of the four changed
  method documents reproduces its prior committed text exactly after
  line-ending normalization. Existing explanatory treatment of direct rule
  continuations is consistent with the paragraph. No controller changed.
- **C3 — Checks passed.** The documentation link/dependency gate, all six
  instruction-litmus tests and `git diff --check` pass. No new runtime
  measurement or independent instruction-only review is claimed. Frozen
  review packets remain unchanged.

The cross-method adoption is recorded in `PROJECT_DNA.md`; the playing
guidance is retained in each document under `docs/methods/`.
