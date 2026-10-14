# Release 0.2.0 verification

Release title: **Three mating methods**. Checked on 2026-10-06.
Cargo package and lockfile version: **0.2.0**.
Complete runtime source identity: `846b6a64774e8692`.

## Result

All three methods mate from every legal White-to-move starting position
under **every permitted White choice and every legal Black reply**.
There are zero failing starts. Each measured length is the longest
continuation, counted in White moves.

| Method | Mating / legal starts | Reachable states | Mean longest line | Maximum White moves |
| --- | --- | --- | --- | --- |
| KRK half-board | 175,168 / 175,168 | 242,784 | 21.982188528 | 47 |
| KRK quarter-board | 175,168 / 175,168 | 178,044 | 23.828210632 | 33 |
| KQK cage method | 144,508 / 144,508 | 173,468 | 14.235170371 | 32 |

Move-clock draw rules are excluded from these theoretical method lengths.

## Checks

- `tests/evidence_harness.py` passes: **46 Rust tests**, **11 Python tests**,
  independent complete-graph verification of all three methods, and **400**
  complete longest-line game replays per method (**1,200** in total).
- The independent graph checker replays every White move and Black reply,
  checks reply completeness and failure flags, and recomputes every
  all-successor longest-line value.
- [The checker at tag 0.2.0](https://github.com/dlbbld/krk-and-kqk/blob/0.2.0/review/review07_check.py),
  originally `review/review07_check.py`, independently matches all **173,468** reachable
  KQK instruction states and **475,296** White choices, including every next
  phase. That tagged checker confirms the three-move cage-building bound, the two-move
  phase-two bound, all **1,480** tied L2 states, all **784** mates at the
  **376** Q1 starts, and strict shrink for all **9,224** H1 choices.
  The retained `tools/checks/review07_check.py` is a later F4 model;
  it does not reproduce this release measurement.
- The documented KQK sequences follow the instructions; the complete game
  mates in 13 White moves. Q1 examples replay to immediate mate.
- Formatting and Clippy with warnings denied pass on the Windows checkout.
- Current-document local links resolve; the README's current-release link
  matches the changelog heading's anchor. Cargo metadata reports **0.2.0**.

The full harness and graph checks ran from a source copy in the WSL Linux
filesystem. Release preparation changes the package metadata, changelog
and release documentation. The method source is unchanged from the
verified development branch.

The [execution log](evidence/release-0.2.0-verification.log) records the commands,
measurements, source identity and built-executable SHA-256 observations.
Historical reports retain their own recorded identities and results.
