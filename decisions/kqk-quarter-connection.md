# KQK quarter-board: connection with C2--C4

Development investigation, 2026-10-14. Daniel requested checking phase one of
the rook quarter-board method with a queen, omitting C1, assuming no phase zero,
and excluding stalemate-producing moves globally. This checks connection only;
it does not adopt or verify the complete queen quarter-board method.

## Result

**C2--C4 always connect the king and queen, or mate, within three White moves,
provided C4 remains available when every direct connection would stalemate.**
Every permitted White choice and every legal Black reply is retained.

| Check | Result |
| --- | ---: |
| Legal White-to-move KQK starts | 144,508 |
| Already connected; skip phase one | 16,772 |
| Unconnected starts checked | 127,736 |
| Universally successful unconnected starts | 127,736 |
| Gaps, captures, stalemates or nonterminating starts | 0 |
| Starts finishing within one White move | 109,616 |
| Starts whose longest permitted continuation takes two White moves | 18,024 |
| Starts whose longest permitted continuation takes three White moves | 96 |

These are bounds over all allowed choices and replies, not optimal-play or
human-game averages. Unlike the rook's ordinary two-move connection bound,
the queen's filtered procedure can need C4 twice.

## Exact interpretation

Use the [rook quarter-board definitions](../docs/methods/krk-quarter-board-method.md):
connected means adjacent, including diagonally. A cage uses the queen's rank
and file as the rectangle's walls, includes those boundary lines, requires the
queen guarded and our king outside that inclusive rectangle, and excludes Black
on either queen line. Do not substitute the cage-knight method's cage definition
or its size threshold.

Only the queen moves during this phase. There is no C1 or general early-mate
search. A selected move giving checkmate succeeds. Try the rules in order,
removing stalemating candidates before choosing the first rule with a move:

- **C2:** any legal queen move creating a cage. Diagonal queen moves are allowed.
- **C3:** any legal queen move to a guarded square. Diagonal moves are allowed.
- **C4:** if no legal **nonstalemating** direct connection exists, choose the
  first leg of a two-move route to a guarded target: file then rank, or rank
  then file. Its first destination must be unattacked by Black and the first
  move must not stalemate. Play only the first leg; after any Black reply,
  reconsider C2, then C3, then C4.

C4 retains the written orthogonal route, even though C2/C3 use full queen
movement. A route is a preparation witness before Black replies, not a promise
to play its second leg regardless of Black's move. The future leg's stalemate
test is made when an actual connecting move is considered on the next turn.
Every C2 cage also survives every legal Black reply, checked explicitly.

## Why C4's entry wording matters

The literal rook wording, "If no guarded square is one rook move away", cannot
simply become "one queen move away" while ignoring the stalemate prohibition.
In **208 positions**, a guarded square is reachable but every such direct
connection would stalemate. That reading prohibits C4 too, leaving no move.
Counting starts that can reach one of these gaps, it loses the universal
connection guarantee from **280** unconnected starts.

For example, White king **c1**, queen **c4**, Black king **a1**: the only direct
connection, **Qc2**, stalemates. The filtered reading permits C4 preparation
instead. Thus the necessary proposed wording is "if no nonstalemating direct
connection is available". This is an explicit adaptation to discuss, not a
silent claim that the literal unchanged wording works.

## A three-move example

White king **c1**, queen **h4**, Black king **a2**:

**1. Qc4+ Ka1 2. Qd4 Ka2 3. Qd2+ Kb3**

The first move is C4. After Black enters a1, Qc2 would stalemate, so C4 supplies
the second preparation Qd4. After Ka2, C3 connects with Qd2+. Our king and queen
remain connected after Black's reply. Both C4 moves follow the existing
orthogonal two-leg route and use unattacked first destinations.

## Rule use

All three rules are selected. Counts are source positions; a move with several
Black replies counts as one White choice.

| Rule | Positions | Permitted White choices | Legal Black reply edges |
| --- | ---: | ---: | ---: |
| C2 | 77,920 | 120,984 | 499,672 |
| C3 | 31,696 | 50,024 | 212,648 |
| C4 | 18,120 | 80,256 | 360,720 |

The selected moves include 152 immediate mates under C2 and 328 under C3.
C4 gives none. Its replies lead to C2 on 293,688 edges, C3 on 66,936 edges,
and another C4 on 96 edges. Universal termination includes these repeated
preparations rather than assuming that the next move must connect.

## Reproducibility

The [checker](../tools/checks/kqk_quarter_connection_check.py) and exact inputs
were committed before recording the
[result](evidence/kqk-quarter-connection-results.json):

- Code/checker commit: `0820f5d959f753fbcc51bc0c87f9c2de1468b74c`.
- Checker SHA-256, UTF-8 bytes normalized to LF:
  `e874540461bc2515fbed819b45d52c245d7aadcf68977b8d105d754c54dae3c9`.
- Chess legality and replies: python-chess `1.11.2`.

This is a standalone Python model, not a Rust build or runtime measurement.
The checker records LF hashes of itself, the source instruction document and
the relevant rook-controller and queen-legality source files. At recording time
it verifies each against the retained Git commit. No playing controller or
shared runtime source was changed; previous measured commits remain reachable.

Run `python tools/checks/kqk_quarter_connection_check.py` from this retained
snapshot. Its default output is under ignored `target/`; `--output` selects
another destination. It enumerates every legal start, constructs every selected
queen move and Black reply, and solves for universal termination. Failure edges
and cycles cannot be hidden by an available successful choice. It separately
solves the literal-entry-condition variant with its 208 immediate gaps.

Five focused tests retain the stalemate-only connection counterexample, the
three-move line, safe legal examples for all three rules, and negative controls
for a cycle or gap despite an available successful choice. The complete Python
test suite has 51 tests. Document gates also pass.

## What remains open

The proposed C4 wording and later phases still need discussion. No result here
establishes that the complete queen method can omit phase zero. Cage building,
reduction, final-cage construction and mating must be checked with the global
stalemate prohibition before claiming a complete method. Human usability and
the publication-readiness requirements remain separate.
