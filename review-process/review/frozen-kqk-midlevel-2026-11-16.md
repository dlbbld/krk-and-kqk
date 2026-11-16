# Frozen KQK methods: mid-level review

Reviewed base commit: `b277e1f5d5c835e809ceb3331be5fbdb22a821d8`.
Runtime source identity: `37070183f472de43` (unchanged by the repairs).
Final input commit: `8973564d9b340e621356abef7c32cf44129567c7`.
Reviewer: Codex; code-aware development review, authorized by Daniel.

Scope: KQK half-board, KQK quarter-board and KQK Knight Push. The methods
remain frozen; no instruction, production controller, example or PDF changed.

- **M1 — fixed:** all three document-model checkers accepted stale-runtime or
  wrong-method graph headers. They now require the current selected identity.
- **M2 — fixed:** the half-board comparison trusted successor boards and
  accepted malformed terminal edges. It now checks actual successor boards,
  reply multiplicity and terminal structure. A false self-loop for Ke1, Qc7
  against Ke8 after 2.R7 Kd2, Kf8 is rejected.

The independent full chess replay already checked these edges, so the previous
full-domain evidence remains valid. Both findings concern verification; no
playing correction was needed.

All 130 Python tests and 66 focused Rust tests pass. Added controls cover six
boundary scenarios in all eight orientations, half-board tightening preference,
and malformed graph rejection. Five deliberately broken controller variants
were each caught by a compiled, executed assertion test. All three full model
comparisons pass with no gaps or differences. Previous chess-replay and
board-history evidence carries forward for verified identical source, binary
and graph bytes; those checks were not rerun here. Rust ran under Ubuntu/WSL.

The [permanent record](../../decisions/frozen-kqk-midlevel-2026-11-16.md)
retains the findings, exact measurements, commands, mutation reconstruction
and limitations. No open method decision remains from this review. This is
not an independent instruction-first review or a publication-readiness claim.
