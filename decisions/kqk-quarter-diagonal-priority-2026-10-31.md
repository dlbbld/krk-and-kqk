# KQK quarter-board: diagonal-first one-square shrink (3.2) — 2026-10-31

**Adopted.** On 2026-10-31 Daniel asked for rule 3.2 to allow diagonal queen
moves when shrinking by one square, with diagonal moves taking priority:

> If we can shrink by diagonal move, we do so. Otherwise we can shrink along
> the rank or file. […] Because moving diagonally, when possible, shrinks the
> most.

He explicitly declined wording this as "make the smallest valid quarter cage".
The change was first measured as an isolated experiment, then adopted into
the instructions, the production controller and the document model.

## The rule

> **3.2 Shrink by one square.** \* If you can move the queen one square towards
> Black, to a square guarded by our king or a square not attacked by Black,
> retaining the valid quarter cage with the same corner, do so: use a diagonal
> move if possible; otherwise move along its rank or file - Then after any
> Black move, continue with 3.1.

Previously 3.2 allowed only a one-square rank or file move. The safety,
valid-cage and same-corner conditions, the rule order and the continuation
are unchanged. Phase two (2.1) and 3.1 already allowed diagonal queen moves.

Rule 3.2 now always has exactly one move, so it carries the document's
one-move marker `*`. Before the change it had two permitted moves in
16,304 of its 37,912 reached states; afterwards it has one move in all
26,264 reached states.

## Results

| Check | Before (`5fbec7df062d2463`) | After (`4721a160ffab214f`) |
| --- | ---: | ---: |
| Legal starts / starts mating under every choice and reply | 144,508 / 144,508 | 144,508 / 144,508 |
| Maximum White moves | 37 | 37 |
| Mean per-start longest game | 15.555540177706424 | 15.555540177706424 |
| Reachable position-and-method states | 293,544 | 279,168 |
| States where 3.2 has two permitted moves | 16,304 | 0 |

Every start's longest game is unchanged: Black can avoid the diagonal. In the
longest line, after 16.Kh4, Black plays 16...Kf6 instead of 16...Kf8; Qg6 would
then stand on Black's rank and lose the quarter cage, so 3.2 falls back to
17.Qg5+. Individual continuations do use the diagonals. At Daniel's four
supplied positions, 3.2 now plays Qg6, Qf6, Qe6 and Qd6, in all eight board
orientations.

## Experiment

- Base commit: `1eabb753dea45d53d59009a45bb9ec02f8dee7b6`.
- Pinned checker and patch: `f978511afa9741a21975bb280ef0e429ceb5e6cb`,
  [driver](../tools/checks/kqk_quarter_diagonal_priority_check.py),
  [patch](evidence/kqk-quarter-diagonal-priority-2026-10-31/variant.patch),
  [Daniel's game](evidence/kqk-quarter-diagonal-priority-2026-10-31/request.pgn).
- [Results](evidence/kqk-quarter-diagonal-priority-2026-10-31/results.json) and
  [longest game](evidence/kqk-quarter-diagonal-priority-2026-10-31/results.pgn):
  reconstructed and measured runtime identity `4721a160ffab214f`; independent
  python-chess replay of every choice and reply; document model with no
  differences or gaps; no third board visit on either turn. The results
  record `"adopted": false` because they describe the isolated trial.

The driver is pinned to its base commit and refuses to run against the
adopted tree; reproduce it from `f978511`.

## Adoption

- Adopted source commit: `40e9ef62084d225b65c4ac147e81837d1f468d88`.
- Runtime source identity: `4721a160ffab214f`, identical to the experiment.
- The exported quarter-board graph is byte-identical to the experiment graph
  (LF SHA-256 `1da0e9c2a2f1c9e82e0de74947d650ffe3367dd1078a127d44417d85fb7312df`).

Verification of the adopted commit in Ubuntu/WSL, recorded in
[adoption.json](evidence/kqk-quarter-diagonal-priority-2026-10-31/adoption.json):

- `cargo test --all-targets` and `cargo clippy --all-targets -- -D warnings`
  pass, including the new test
  `diagonal_one_square_shrink_has_priority_in_every_orientation`.
- `tests/evidence_harness.py` and every method's `audit` pass. All other
  methods keep their previous maxima.
- `tools/live_checks.py`: all 33 checks pass, including the KQK quarter-board
  document model (all 279,168 states agree), continuations, one-move markers,
  exit states, skipped conditions and board history.
- `tools/checks/illustrated_guides_check.py` passes: 16 games, 139 White
  choices. The illustrated guides cover KRK and Knight Push. Knight Push
  uses only KQK quarter-board phase four, so 3.2 does not affect them. The
  check pins their original source and accepts exactly the hashed
  `reduction_moves` body change, with negative controls.
- `cargo fmt --check` reported only two pre-existing lines in
  `tests/kqk_instructions.rs`, introduced in `85d77c1`; they are reformatted
  in a separate commit.

These are computational checks of the written method, not evidence of human
usability or an independent instruction-only review.
