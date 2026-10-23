# Gemini quarter-board: frozen measurement qualification and comparison handoff

Read this with the existing `03-compare.md` and `03-author-source.zip`.
Before opening the archive, preserve separate hashed snapshots of all initial,
revision-02 and stage-two artifacts. Do not change the selector or replace the
original measurement, harness, report, logs or per-start lengths.

## Receiver findings to carry forward

The measured revision source is unchanged:
`0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3`.
The frozen measurement harness is:
`28749d78fab9bb63f6ae8db9dbeaf0a94f03f0b63c986b553742b2304719e655`.

Your six supplied controls reproduce, but the general evaluator has a cached
history defect. Checking only that the current board has not occurred earlier
is insufficient: a board later in the cached suffix may already have occurred
twice in the prefix, and the cache hit skips that third-occurrence check.

Concrete generic evaluator control (a toy selector, not a method failure):

- Begin with `k7/3Q4/2K5/8/8/8/8/8 b - - 0 1`.
- Legal history: `a8b8 d7e6 b8a8 e6d7 a8b8 d7d6 b8a8`.
- Current query is `k7/8/2KQ4/8/8/8/8/8 w - - 7 5`, state `{'step': 0}`.
- A toy selector returns `d6d7` at step zero, then `d7b7`, incrementing step.
- Solve the query fresh first: `evaluate_start` returns `(True, None, 2)`.
- Initialize `active_boards` from all prefix positions before the query,
  counting both turns, and leave `active_states` empty for these distinct
  earlier method memories. Query `_dfs_white` with w_moves=3 and h_clock=7.
- Without the warmed memo it returns `(False, 'threefold_repetition', 4)`.
  With that memo it returns `(True, None, 2)`. The latter skips the third
  Black-turn occurrence after `Qd7`.

The original control 6 overrides `_dfs_white` entirely; it does not exercise
the production evaluator's move-limit handling. The repeated-visit control
does not test cached suffixes or independently assert a third visit on each
turn. Qualify the broad control/draw claims accordingly rather than silently
editing the frozen report. Earlier overwritten harness/benchmark versions
are not all separately retained: identify unavailable snapshots and preserve
all remaining task logs and traces.

## What the receiver separately established

A separate graph expansion used your unchanged revision-02 selector, ordinary
python-chess mechanics and every candidate/reply, without author code or
another reviewer's implementation/results. It found:

- 407,360 states, 804,728 White candidates, 2,569,296 Black replies, 1,352 mates.
- An acyclic graph and exact equality with every one of the 144,508 saved
  per-start lengths: maximum 37, sum 2,244,404, mean 561101/36127.
- No path with a third occurrence on either turn. All board groups large
  enough for three occurrences were tested using actual path reachability,
  with 250 small-DAG oracle controls. This is not an at-most-once claim.
- Maximum 37 excludes fifty-move claims from the specified zero-clock starts.
- The saved 37-move PGN replays legally with matching rules and ends in mate.

Thus the original totals are confirmed by a separate receiver audit despite
the general cache defect. This does not retroactively repair the original
harness or turn its original draw checks into a generally sound procedure.
No new full measurement is needed solely to acknowledge this note. Add a
separate dated clarification/access addendum preserving both identities and
the post-initial-question provenance; do not overwrite your earlier reports.

## Author comparison

Proceed under `03-compare.md`, using a separate extracted author workspace.
Compare all reached moves, rules, legal Black replies, concrete child FENs and
successor memory while retaining each controller's own state. Per-start array
order is `generate_all_legal_starts()` in the frozen measure.py; join by FEN,
not by assuming the author graph uses that same index order. Histogram equality
alone does not prove equality separately for every starting FEN.

Keep the frozen independent selector unchanged. Record any differences and
whether they occur in reached play; do not repair either controller silently.
Include this note and every new source/tool/input in the stage-three access
addendum. This is a code-aware comparison, not another blind reading or human
practice. No other reviewer's source or results are supplied here.
