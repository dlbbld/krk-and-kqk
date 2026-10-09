# Review08 response: H1 as a one-square step

Development decision and verification, 2026-10-09. Runtime source identity:
`2a7f279ef2bdb9ce`. Publication readiness remains pending.

Daniel accepted the H1 finding from [review08, R8-3](review08.md#r8-3-the-final-cage-has-exactly-one-shape-so-h1-is-a-one-square-step).
The review and its original artifacts were received in commit `d623e12`,
reviewing the preceding runtime at `3862b13d949db253`.

## Adopted instruction

> **H1 Corner finish.** If Black is in a corner, move the queen one square
> straight towards the nearest board edge.

"Straight" means along the queen's rank or file. In every reachable phase-three
corner position, its offsets from Black's corner are two and three. The nearer
edge is therefore unique, and the step establishes the final cage. H1 supplies
the move directly rather than asking the player to find a final-cage placement.

The implementation now selects a legal one-square orthogonal queen move that
decreases its distance to the nearest edge and preserves the valid cage. It no
longer searches queen moves for a final-cage destination. The independent
instruction checker implements the step separately and checks that it has the
promised unique final-cage result.

The explanation explicitly scopes this guarantee to positions reached by
following the method, addressing R8-2. The step description alone would not
justify a guarantee about arbitrary corner positions. The targeted fixture
that manually put an unreachable position into phase three was replaced with
both reachable orientations, c4→b4 and d3→d2 against Ka1.

## Verification

The complete preceding and new graphs match **record for record except for
the source identity header**: 173,468 states, 473,952 White choices and
1,671,880 edges. Every position, rule, reply, successor phase, failure flag
and longest-line value is identical. The preceding independent graph replay
and maximum recomputation therefore apply to the unchanged graph.

The dedicated checker uses review08's independent geometric definitions.
It checks all 416 reachable H1 states: the move is legal, orthogonal, one
square long, towards the unique nearest edge, and establishes the final cage.
It also enumerates every legal final-cage position, confirming all 896 have
the normalised queen offset **one square inward, three along the edge**.

All **144,508 legal starts** still mate under every permitted continuation.
The maximum remains **32 White moves**, and the mean longest line remains
**14.201677416 White moves**, excluding move-clock draw rules.

All 26 targeted instruction tests pass, including both step orientations,
corner finishing and the two non-corner Follow choices. Formatting, Clippy
with warnings denied and the release build pass. The independent full
instruction alignment checks every move and next phase, including the new
H1 wording and the documented games.

Evidence:

- [Dedicated checker](review08_h1_check.py) and
  [complete graph comparison and geometric checks](review08-h1-comparison.log).
- [Independent instruction alignment](review08-h1-alignment.log), produced by
  [review07_check.py](review07_check.py).
- [All-start measurement](review08-h1-audit.log).
- [Preceding independent graph replay](kqk-corner-finish-graph.log).

Run `python review/review08_h1_check.py <preceding-graph.tsv> <new-graph.tsv>`
after building the release executable. The checker verifies both identities
and compares the complete graph before checking the geometric claims.

## Remaining findings

The other playing-rule candidates in review08 are not adopted. H4 still uses
Manhattan distance, and the valid-cage definition still requires two
unattacked squares. The phase-advance wording issue R8-1 and the remaining
presentation findings are tracked for follow-up in [TASKS.md](../TASKS.md).
The historical review and its variant runner are retained as evidence about
the implementation they reviewed; the runner's literal source replacements
target the sources at `d623e12`, before this H1 change.
