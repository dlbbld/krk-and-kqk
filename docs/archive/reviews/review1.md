# Review 1: `the-hard-work-claude-krvk`

Date: 2026-08-16
Reviewed commit: `348b9be2dcb577be92a82f1254c558d474b270ec`

## Verdict

Request changes. The exhaustive conversion numbers reproduce, but the
human-method and auditability claims do not yet survive review.

## Findings

### P1 - `--daniel` depends on an agent-selected, load-bearing Manhattan rule

`daniel_cfg()` enables Manhattan distance at
[`src/bin/krk_daniel.rs:1175`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_daniel.rs#L1175),
while the audit explicitly says at
[`docs/krk-daniel-method-audit.md:547`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/docs/krk-daniel-method-audit.md#L547)
that this interpretation was chosen by measurement rather than specified by
Daniel.

Removing it yields only 174,607/175,168 conversions: 128 undefined positions
and 433 loops. The canonical objective therefore cannot be presented as purely
Daniel's method.

### P1 - The designated half-board document does not describe the current method

Its final section still reports
[`worst 69 and 20.1% over fifty`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/docs/krk-daniel-method-audit.md#L654).
Current `--daniel` is worst 41, mean 19.858, and zero over fifty. The document
omits the active herding, waiting, cage-now, and tightening rules, so there is
no current human-readable policy or provenance table.

### P1 - The canonical half-board policy is not minimal

Disabling `distant_opp` and the agent-selected `corner_first` at
[`src/bin/krk_daniel.rs:1177`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_daniel.rs#L1177)
preserves 175,168/175,168, worst 41, and zero over fifty, while improving the
mean from 19.858 to 19.614. These clauses contradict the stated "smallest
policy per unit complexity" objective.

### P1 - Quarter-method evidence from the deleted policy was carried into the survivor

The audit still calls the king-to-rook and rook-run setup fallbacks
load-bearing, but current
[`quarter_setup_improved()`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_daniel.rs#L1861)
never reaches either fallback across all 154,024 unprotected-rook starts.
Disabling `QKTOR` changes no move. The "last 24 positions" evidence belongs to
the deleted method.

### P1 - Both rule-attribution instruments are disconnected from the policies they label

- [`cagecheck_mode()`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_daniel.rs#L1826)
  reads `LAST_RULE`, but `set_rule()` has no callers after the quarter rename.
  It reports all 175,168 positions as rule `none`.
- [`controller_rule()`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_daniel.rs#L1155)
  labels the obsolete controller while `--daniel` executes `daniel2()`.
  Consequently, trace output assigns false rule names.

### P1 - The PGN helper runs the wrong half-board policy and fails open

Dropping `--quarter`, as documented, does not add `--daniel`;
[`krk_pgn.py`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/tools/krk_pgn.py#L17)
runs the obsolete 1.6784%-coverage default controller. It also ignores the
child return code and stderr, and illegal moves, non-mates, or length mismatches
merely become comments while the PGN is still printed successfully. This
contradicts the review brief's "refuses to print" claim.

### P1 - `validate()` samples only positions already marked successful

The
[`val[i] >= 0` filter](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_daniel.rs#L2880)
excludes every failed position. Even the 1.6784%-coverage default controller
emits 400 apparently successful validations while hiding 172,228 failures.

For the target methods, each 400-record sample contains only 399 distinct
starts; the quarter sample contains 204 maximum-length games. It is
deliberately stress-biased, not representative or an independent completeness
check.

### P1 - `allmoves` still selects methods according to argument order

[`allmoves` dispatches immediately](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_daniel.rs#L5591),
before later flags are parsed. Thus `allmoves --quarter` runs the default
controller, whereas `--quarter allmoves` runs quarter. This can recreate the
branch's previously acknowledged false zero-difference comparisons.

### P2 - Half-board entry ties use raw square numbers

[`max_by_key((distance, s as i32))`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_daniel.rs#L3446)
makes internal board indexing an unnamed tie-break. It creates 272
reflection/rotation inconsistencies and is not a human chess rule.

### P2 - The `QSETUP` experiment does not test "an existing cage"

Its
[`gate`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_daniel.rs#L1931)
checks numeric box area and rook safety but not `cage_exists`. It already admits
16 non-cages at threshold 4, so the published ablation table conflates
preserving a cage with skipping setup in non-cages.

### P2 - The UCI engine's advertised black-rook support is unimplemented

The
[`parser`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_uci.rs#L44)
rejects lowercase rooks, while both
[`mirror branches`](https://github.com/dlbbld/kbnk/blob/348b9be2dcb577be92a82f1254c558d474b270ec/src/bin/krk_uci.rs#L214)
are no-ops. A legal color-swapped position returns no move.

## Review-brief conclusions

- The quarter policy is not an eight-rule human method. It has at least 11
  operational decisions, three global king constraints, and several exhaustive
  multi-key candidate searches.
- The requested loose-versus-strict shrink counterexample does **not** exist in
  the default policy. Strict gating makes `box_area_k == cage_size` for every
  accepted shrink; an exhaustive check found 8,712 shrink firings and zero
  disagreements. The active concern is the unsanctioned area tie-break in four
  waiting positions, not a fake cage.
- The half-board method has the same unnamed-computation problem, most
  importantly the load-bearing Manhattan interpretation and raw-square
  tie-break.
- The 400-game replay sample favors positions already known to succeed; it
  cannot reveal failed roots.

## Checks that passed

- Fresh release build.
- Self-test: 175,168 legal positions and an optimal maximum of 16 White moves.
- Quarter: 175,168/175,168, mean 21.268, worst 32, zero over fifty.
- Half-board: 175,168/175,168, mean 19.858, worst 41, zero over fifty.
- The all-defence fixed-point recurrence correctly requires every legal Black
  reply to resolve.
