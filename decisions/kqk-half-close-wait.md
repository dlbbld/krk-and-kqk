# KQK half-board: close waiting moves

Development experiments requested by Daniel on 2026-10-25. No variant
is adopted. Production playing instructions and controller logic are unchanged.

Daniel closed this investigation on 2026-10-25 and retained the adopted
KQK half-board method exactly as it stands. These measurements are retained
as unadopted research history; no adoption decision or further work is pending.

## Scope and result

Daniel confirmed that rank play keeps the queen on its current rank; file
play is the mirror. For FR7, choose the nonchecking move nearest Black's
file without crossing it. On that unchanged rank and side, this minimises
the corresponding corner rectangle. FR2 instead crosses Black's file to
knight distance. Exclude six-square corner rectangles from these moves.
Keep all other rules, priorities, startup handling and continuations.

| Variant | Starts mating under every permitted choice and reply | Maximum White moves |
| --- | ---: | ---: |
| Literal FR2/FR7 substitution, no fallback | 125,856 / 144,508 | 39 among successful starts only; no overall bound |
| Separate proposal: new move if available, original rule move otherwise | 144,508 / 144,508 | 40 |

The [existing method](kqk-startup-phases.md) has a 47-move maximum. The
fallback experiment reduces that maximum by seven White moves. This is
a measurement of the isolated variant, not adoption or publication readiness.
Both experiments include all permitted White choices and all legal Black
replies from all legal White-to-move KQK starts. Assume a zero starting
half-move clock. No separate threefold-history check was run in this experiment.

## Crossing allowed: minimise the whole corner rectangle

Daniel then asked to allow crossing Black's line and confirmed that FR7
should minimise the rectangular cage's area, not distance to Black's file.
Keep the queen on its current rank/file, give no check and exclude
six-square boxes. Retain all tied smallest rectangles, including those
on the other side of Black. FR2 still tries its crossing knight-distance
move. No original-rule fallback is used in the primary crossing experiment.

This version mates from **144,508/144,508 starts in at most 45 White
moves**. Its mean longest line is 18.393417665 White moves. Independent
Python graph replay and the independent changed-rule move model agree.
This is slower in the worst case than the earlier 40-move fallback variant.

The written king approach square is defined only when Black is adjacent
to the queen's line. The experiment explicitly guards FR6/FF6 accordingly;
when its target is undefined, that rule supplies no candidate. This does
not extend the target definition. Where FR2 cannot cross to knight
distance, scanning can therefore reach FR7, which now supplies a move.
The former Kd1/Qa2 against Kc3 gap is handled by Qe2, crossing Black's file.

Its source is the same retained base plus
[crossing-area.patch](evidence/kqk-half-close-wait/crossing-area.patch),
runtime identity `822e2675d5e5fc92`. The
[independent replay result](evidence/kqk-half-close-wait/crossing-area-results.json)
and [move-set result](evidence/kqk-half-close-wait/crossing-area-move-alignment.json)
retain the identities. All 4,224 changed-rule/source-state pairs match;
no far-edge fallback is used. Reconstruct and verify as below, selecting
this patch and adding `--crossing-area` to the move-model command.

A separate comparison retained FR2's original far-end fallback but still
used no FR7 fallback. It also mates from all starts with maximum 45,
mean 18.396130318, runtime identity `1025c6ef1cfb21da`:
[patch](evidence/kqk-half-close-wait/crossing-area-fr2-fallback.patch),
[controller audit](evidence/kqk-half-close-wait/crossing-area-fr2-fallback-audit.json).
Its source identity was independently reconstructed, but that comparison
was not given a separate Python graph replay. The main no-fallback result
above was. Neither version is adopted.

The original same-side move model was extended with an explicit
`--crossing-area` option. Its exact earlier bytes are retained as
[same-side-model.py](evidence/kqk-half-close-wait/same-side-model.py),
preserving the checker hashes in the earlier literal/fallback results.
Like the literal-checker snapshot below, this is a retained identity snapshot.

## Why the literal proposal is incomplete

**FR7 can have no move.** White Kd1/Qa2 against Black Kc3, rank play:

```text
8/8/8/8/8/2k5/Q7/3K4 w - - 0 1
```

The king is already on its approach square. FR1, FR2, FR4, FR5 and FR6
supply no move. Qa2 is already at knight distance. The only other square
on rank 2 before Black's c-file is b2, which gives check. Every nonchecking
queen move on that rank crosses Black's file. The proposed FR7 therefore
supplies no move. This gap remains even if additional cages are excluded.
The original FR7 would play Qh2; the fallback proposal retains it here.

**FR2 is not limited to a queen on an edge.** From White Ka1/Qa2 against
Black Kb5 in rank play, the unchanged FR1 permits:

```text
1. Qa3 Kb6 2. Qa4 Kb7 3. Qa5 Kb8 4. Qb6+ Ka8
```

The queen is on b6. Moving Qb7 would tighten the rank cage but is attacked,
so FR2 is reached. Crossing Black's a-file to knight distance is impossible.
The original move Qh6 remains available. This is an ordinary-play state;
phase zero is not re-entered just because Black reaches a corner.

In the literal controller substitution, an empty FR2 can also expose FR6
where its king approach square is undefined in the written method: Black
is two ranks from the queen. The retained controller's computed king step
can then stalemate. Thus the literal figures describe that controller
substitution, not a complete derivation of playing instructions for the
newly exposed cases. Its missing-move example already disproves completeness.
The exported literal graph has 96 states without a move and 352 locally
failing states in total. [Failure examples](evidence/kqk-half-close-wait/failures.json)
include a complete, legally replayed stalemate line.

## Proposed correction, not adopted

**Method correction proposed!!!!!!** Retain each original rule's move as
a fallback only when the proposed move is unavailable:

- **FR2:** first try the nonchecking queen move on its current rank across
  Black's file to knight distance, excluding forbidden cages. If none is
  available, use FR2's existing far-end move.
- **FR7:** among nonchecking moves on the queen's current rank that do not
  cross Black's file and exclude forbidden cages, choose the destination
  nearest Black's file. If none is available, use the existing waiting
  move: go to the specified far edge, or one square inward if already there.
- **FF2/FF7:** exchange rank and file. All four rules still restart at
  FR1/FF1 after Black's reply.

This is the separately measured 40-move variant. In its graph, all king
approach steps have a defined approach square. The changed rules match
the independent Python move model in all 4,224 rule/source-state pairs:
3,872 use a proposed move and 352 use a fallback. All checked primary
and fallback moves give no check and do not form a six-square box.

This experiment does not change the other rules' cage exclusions. In
particular, an earlier checking move can still lead into a six-square
box after Black's reply; the original FR2 fallback handles the example
above. A global exclusion affecting those earlier moves would be a
different experiment, not part of these figures.

Daniel's supplied initial position has a longest line of 39 White moves
in the fallback variant; a worst-case start takes 40. The legal lines are
retained as [PGN](evidence/kqk-half-close-wait/fallback-longest-games.pgn),
with [their lengths](evidence/kqk-half-close-wait/fallback-longest-games.json).
His illustrative 23-move game includes other choices: for example,
5.Qd2+ with Kd1 against Ke3 is outside unchanged FR4/FR5's opposition
condition. It is not a measured worst-case line for this two-rule experiment.

## Reproducible source and independent checks

Both variants use retained base commit
`111d58c152d99e340395f57b1ce57f264dde217f`, plus a permanent patch:

| Variant | Patch | Runtime source identity | Independent replay |
| --- | --- | --- | --- |
| Literal | [variant.patch](evidence/kqk-half-close-wait/variant.patch) | `19b6eb9a3537390b` | [results](evidence/kqk-half-close-wait/results.json) |
| Fallback proposal | [fallback.patch](evidence/kqk-half-close-wait/fallback.patch) | `ea6e84f217f29b6e` | [results](evidence/kqk-half-close-wait/fallback-results.json) |

Each source was reconstructed again from the base plus patch; its runtime
identity equals the measured binary's identity. Native Windows executables
were used. These are experimental builds, not measurements of the current
uncommitted production tree. Base-era displayed check names remain in the
experimental source; the later label-only edits do not affect the experiment.

The base commit's `tools/method_graph.py` and `tools/method_tools.py`
independently replay every move, verify every Black reply and game ending,
and recompute the all-successor maximum fixpoint. They agree with both
Rust measurements. Results distinguish runtime identity, binary hash,
graph hash and LF-normalised checker/patch hashes.

Reconstruct into a new directory with
[`kqk_half_close_wait_experiment.py`](../tools/checks/kqk_half_close_wait_experiment.py):

```text
python tools/checks/kqk_half_close_wait_experiment.py --patch decisions/evidence/kqk-half-close-wait/fallback.patch --reconstruct target/close-wait-rerun
cargo build --release --manifest-path target/close-wait-rerun/Cargo.toml --target-dir target/close-wait-rerun-build --bin kqk_daniel
```

Export that binary's `--half graph` output as a UTF-8 TSV file, then run:

```text
python tools/checks/kqk_half_close_wait_experiment.py --patch decisions/evidence/kqk-half-close-wait/fallback.patch --source-dir target/close-wait-rerun --binary target/close-wait-rerun-build/release/kqk_daniel.exe --graph target/close-wait-rerun.tsv --output target/close-wait-rerun.json
python tools/checks/kqk_half_close_wait_model.py target/close-wait-rerun.tsv --fallback --output target/close-wait-rerun-moves.json
```

For the literal variant use `variant.patch` and omit the model's `--fallback`.
The independent move-set checker is
[`kqk_half_close_wait_model.py`](../tools/checks/kqk_half_close_wait_model.py);
its [literal result](evidence/kqk-half-close-wait/literal-move-alignment.json)
and [fallback result](evidence/kqk-half-close-wait/fallback-move-alignment.json)
record its identity. The original literal measurement checker snapshot is
retained as [literal-checker.py](evidence/kqk-half-close-wait/literal-checker.py)
to preserve the checker hash in its results; it predates the shared
checker's optional patch argument. The snapshot retains its original
path assumptions and is an identity record, not a relocated runnable tool.
