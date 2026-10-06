# Response to review02 — remaining summaries and Q1 wording

Written 28 September 2026, acting on [review02](../review/review02.md) and Daniel's
subsequent instruction to make the corrections. The starting revision was
`afc40e0`; this response describes the working-tree changes after it.

## Re-derived before editing

Read the current method and the prose-versus-program document side by side.
The interpretation table still forbade switching when the other cage already
existed, although CR1/CF1 expressly permit making it strictly smaller. It also
still described P3's pre-Q1 stalemate problem as current. The opening and final
summary retained old measurements and an obsolete proposed repair.

Before editing, reran:

- `krk_multi prose-cmp`: zero differences in 275,472 states.
- `krk_multi prose-fail`: zero failing ordinary states and zero permitted
  stalemates.
- `krk_multi stale-entry`: the 48 exceptional positions are precisely Q1's
  shape; ordinary play enters that shape zero times.
- `python review-process/q1_edge_line_check.py`: all 48 intended sequences
  mate, with 96 forced Black replies before the final move.

This confirms that the stale table was wrong, rather than revealing a missing
rule in the current implementation. Reading `THE_METHOD` and the `audit` call
also confirmed that the banner's optional mate-in-one claim was obsolete.

## R2-1 — corrected

In `docs/krk-half-board-prose-vs-program.md`:

- Added an explicit current-status section and marked the original opening as
  historical, retaining the old findings and retractions.
- Corrected the switch row: an existing other-axis cage may be tightened;
  both strict depth comparisons still apply.
- Corrected the P3 row: Q1 handles the exceptional roots separately, and the
  no-entry proof keeps ordinary play outside that shape. No additional
  stalemate instruction is required.
- Removed the current conclusion's references to the withdrawn farthest-travel
  clause and the unadopted proposed stalemate clause.
- Distinguished historical measurements from current ones. The current excess
  of stateful states over stateless positions is 15,400, not the historical
  15,468; the difference is not itself a count of distinct boards with two
  histories.
- Clarified that the optional hints are restrictions of the method and thus
  retain its 47-move guarantee; their stronger bounds are measured separately.

The premature closure claim in review01's response is now explicitly annotated
with this follow-up. Historical review verdicts are preserved rather than
silently rewritten.

## Audit-label correction

Changed the stateless `audit` banner and its immediate source documentation to
describe the current policy and identify the run as a stateless cross-check,
not the authoritative axis-memory audit. The source diff changes only comments
and the printed label; no move-selection or solver logic changed.

## Daniel's requested Q1 rewrite

Q1 now gives two complete cases in the requested order:

1. The kings share a rank: the rook travels along its file for the first two
   moves, then along its rank onto the black king's file.
2. The kings share a file: the rook travels along its rank for the first two
   moves, then along its file onto the black king's rank.

Each case spells out both distances and Black's forced replies. There is no
alternating rank/file conditional inside either case. The FEN example and its
explanatory paragraph immediately after Q1 have been removed. The geometry and
the three moves are unchanged; the rewrite separates the human instructions.

This is a wording change explicitly requested by Daniel, not a new algorithmic
repair inferred by the reviewer. Its readability is a human judgement; its
move geometry is checked by the existing rank/file branches in
`q1_edge_line_check.py` and the independent coordinate-based reviewer check.

## Checked after editing

| Check | Result |
| --- | --- |
| Release build of `krk_multi` | Passed |
| `audit-stateful` | 190,520/190,520; mean 21.817; maximum 47 White moves |
| `audit` | 175,120/175,120; mean 21.409; maximum 47; corrected banner |
| `prose-cmp` | Zero differences over 275,472 states |
| `corner-series` | 48/48 mate in exactly three, with forced Black replies |
| `review-process/q1_edge_line_check.py` | 48 intended mates; 96 forced replies |
| `review/review_b22be3c.py` | Zero differences over 275,472 states; 48 Q1 mates; all assertions passed |
| `review/review02_hint_check.py` | Zero mismatches, added moves, or empty sets across 275,472 states per hint; narrow restricts 9,984 states, fast 27,744 |
| `git diff --check` | Passed |

**The remaining review02 finding and its minor diagnostic-label issue are
addressed. No unresolved finding remains from reviews 01 and 02.** This is
closure of the enumerated findings, not a claim that future review cannot find
another issue. The original limits on the review's scope remain unchanged.
