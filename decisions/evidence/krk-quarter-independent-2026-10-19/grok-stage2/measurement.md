# Measurement of the frozen KRK quarter-board selector

This is an exhaustive measurement of one frozen reading and its implementation. It is not a proof from inspection. The selector in `krk_quarter.py` was not modified. No fallback was added for a known gap. No optional extension was added. The author's results and code were not consulted.

The run is `python measure_krk.py --explore` from `C:\temp\grok-krk-quarter`, on Python 3.12 with python-chess 1.11.2. Legality, checkmate, stalemate, and Black's legal replies come from python-chess. Move choice comes only from `resolve`.

## Frozen hashes, recorded before the run

| File | SHA-256 |
| --- | --- |
| `C:\temp\krk-quarter-independent-2026-10-19\instructions.md` | `EC7DEBE53851C4613ED3592B943A5A124353EE20F78EC40A8247CC1782497C84` |
| `C:\temp\krk-quarter-independent-2026-10-19\prompt.md` | `A3570FB62EA6F8A2B273ACC24AAA398A9E43A3846E1894F324F9A836B339C54B` |
| `C:\temp\grok-krk-quarter\reading.md` | `ADF668265F507C13F58F9CE9706F1982986466FCB3402C2CE5D6B94390B997AA` |
| `C:\temp\grok-krk-quarter\krk_quarter.py` | `E04D0A779F502ADBED769D52695DD179FF7C9A785817E2DC0324822CF523FB4B` |

The harness hashed these four files at the start and stopped on a mismatch. `prompt.md` is the first-stage task wrapper. The instruction input is `instructions.md`.

Harness SHA-256 at the start of the run: `BCA5DCF8610D271DE07C9965C39A78E74B673918CBFA2F6070CB8BEAF1C60794`.

## How many starts

A start is White to move, exactly the white king, the white rook, and the black king, half-move clock 0, no castling rights, and no en-passant square.

Distinct placements: 64 × 63 × 62 = 249984.

Kings one square apart, diagonal included: a corner king has 3 neighbours, an edge king 5, a centre king 8. King pairs: 4×3 + 24×5 + 36×8 = 420. With the rook on any of the other 62 squares: 420 × 62 = 26040.

Placements where the kings are apart and the rook attacks the black king, the white king blocking the ray: 48776.

Legal starts: 249984 − 26040 − 48776 = 175168.

python-chess `Board.status()` on the same 249984 placements, with no geometric prefilter, returned status 0 for 175168 positions, `STATUS_OPPOSITE_CHECK` for 74816, and no other status. 26040 + 48776 = 74816. The two counts agree. Stalemate is a legal status and would have been included. None of the 175168 starts is immediate stalemate.

## What was searched

Every one of the 175168 starts was expanded. The remembered state is the selector's own state: mode, phase, rule, mate budget, whether the previous white move left a cage, and the frozen final targets. Every tied white candidate was played. Every legal black reply was played. A rook capture ends that branch as loss of the rook. A branch that mates is not allowed to hide a branch that does not.

The graph has 361056 nodes and 3762136 edges. Expansion took 847 seconds, of which the mating task was 6116 calls and 587 seconds. Analysis took 313 seconds. The result file is `measure_result.json`.

## Draw checks

Repetition was checked, on both turns. The identity is the three piece squares and the side to move. Castling, en passant, the half-move clock, and the method state are not part of that identity.

A cycle in the graph repeats a white-to-move placement together with the method state. Following it repeats the board. Separately, every simple path was checked for a third visit to the same white-to-move placement under different method states, and for a third visit to the same black-to-move placement after a white move. That second pass marked no further starts. The repetition failures below are exactly the starts that can reach a cycle.

The fifty-move limit was checked. The clock starts at 0. No measured branch both captures and continues: the only capture is loss of the rook, and no start has such a branch. The clock therefore equals the ply count. White's move k is played at clock 2(k−1). Move 51 would be played at clock 100, where a fifty-move draw can be claimed before the move. A cycle has no capture, so it can be followed until clock 100. Every universally mating line has at most 15 white moves, so its mating move is played at clock at most 28.

The mating task inside the selector does depend on the clock, but only from clock 96 upward: the same forced-mate set is returned at clocks 0 through 94, and it shrinks at 96 and 98. Non-mate rules do not read the clock. No mating-task node is reached at clock 96 or 98 except on a path that has already looped long enough to be a fifty-move draw before that node is required. A sample of 30 reachable mating-task nodes matched at clock 0 and clock 94. The clock-0 graph is the selector's move set on every line that has not already drawn.

Both required draw checks were completed. The run is exhaustive.

## Result

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 8840 |
| Maximum L(s) across all starts | undefined |
| Mean L(s), weighting each starting position once | undefined |
| Failure types and number of affected starts | repetition 166328; fifty-move draw 166328; non-terminating play 166328; missing move 0; illegal move 0; stalemate 0; rook lost 0 |
| Exhaustive run and draw checks complete? | yes |

8840 + 166328 = 175168. The three nonzero failure sets are the same starts. A permitted continuation reaches a cycle, so that continuation does not terminate, repeats the board, and reaches the fifty-move limit. The categories overlap. They are not added.

The all-start maximum and mean are undefined because some starts fail.

### Cohort that does mate on every branch

The cohort is the 8840 starts that mate under every permitted white choice and every legal black reply, out of 175168.

| | |
| --- | --- |
| Maximum L(s) | 15 |
| Sum of L(s) | 77648 |
| Mean L(s) | 9706/1105 = 8.7837104072… |
| Minimum L(s) | 2 |

L(s) counts white moves on the longest permitted mating line, including the mating move. Each of the 8840 positions is weighted once.

## A failing start

`8/8/8/8/3K4/2R5/8/k7 w - - 0 1`

White king d4, white rook c3, black king a1. Initial method state: mode `start`, no phase, no rule, no mate budget, no cage memory, no targets.

```
1. Kc4 {R5} Kb1
2. Kb3 {R3} Ka1
3. Kc2 {R3} Ka2
4. Kd2 {R5} Kb2
5. Kd3 {R4} Ka2
6. Kc2 {R3} Ka1
7. Kb3 {R3} Kb1
8. Kb4 {R5} Kb2
9. Kc4 {R4} Kb1
```

After 1…Kb1 the board is `8/8/8/8/2K5/2R5/8/1k6` (white king c4, rook c3, black king b1), half-move clock 2. The method state is mode `continue`, rule `R1`, `had_cage` true, targets not fixed.

After 9…Kb1 the board is the same three squares and the method state is the same object: mode `continue`, rule `R1`, `had_cage` true, targets not fixed. The half-move clock is 18. The same continuation can be played again. The line does not terminate. The position occurs a third time on the next loop. Continuing the loop also reaches clock 100.

This is the shortest such line found, in white moves, from a failing start. No start failed by a missing move, an illegal move, stalemate, or loss of the rook.

## Longest line in the successful cohort

This is one line of length 15 from the cohort of 8840. It is not an all-start maximum. Among lines of that length, the harness keeps the lexicographically smallest (rule, white move, black move) at each tie.

`8/8/8/8/k7/8/8/K1R5 w - - 0 1`

```
1. Rb1 {C3} Ka3
2. Rb2 {B2} Ka4
3. Kb1 {FF4} Ka3
4. Kc2 {FF4} Ka4
5. Rb3 {FF1} Ka5
6. Kc3 {FF4} Ka4
7. Kc4 {FF4} Ka5
8. Rb4 {FF1} Ka6
9. Rb5 {FF1} Ka7
10. Kc5 {FF4} Ka6
11. Kc6 {FF4} Ka7
12. Rb6 {FF1} Ka8
13. Kc7 {FF2} Ka7
14. Rc6 {MF2} Ka8
15. Ra6# {MF1}
```

The replay calls `resolve` at every white turn and checks that the stored move is one of that turn's candidates under the stored rule. The last move is checkmate.

## Untested interpretations

The program encodes one reading. The alternatives below were not implemented and were not measured.

- R4's destination read as the other shrink target, rather than every other king square that guards the rook and stands at distance one from the attacked shrink target.
- R4 without the requirement that the king already guards the rook.
- A 2×2 corner block treated as a file cage. The frozen program treats it as a rank cage and sets `ambiguous_both`. For corner a1 the file-cage targets would be rook b3, king c2, edges a1 and a2, instead of rook c2, king b3, edges a1 and b1.
- Crossing read so that landing on Black's rank or file is allowed, and only a destination strictly beyond the line counts as crossing.
- R2 restricted to restoring the lost corner, rather than any cage.

The open gap in the frozen reading was left in place. If the king already stands on the final king target while play continues at FR1 or FF1, the program does not move to phase five, and a later king rule can step off that square. That case was not patched, and it was not given a special measurement exemption.
