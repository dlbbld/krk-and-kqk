# Sample games

Five games. They exercise a phase-one cage, an edge queen, a corner invert, a cramped king, ties, a corner already occupied by the mating net, and a long king walk. They are illustrations. They are not a claim about every start or every Black reply.

White's recorded move is the first UCI in the list `decide` returned. The selector returns the whole list. Candidates below are that full list, in the order returned.

Black's reply, on every game, is the legal move that maximises, in order: distance from the edge `min(file, 7-file, rank, 7-rank)`, Chebyshev distance to the White king, Chebyshev distance to the queen, then the UCI string. This prefers the centre, then the square farther from the White king, then the square farther from the queen.

Memory is the state before the move. "Next" is the memory after Black's reply. No recorded move returned a gap or a note. No recorded move with `expect` `reply` ended the game. The one `either` move (game 2, ply 1) left Black a reply.

## Game 1: open centre, phase one then two, three and four

Start `4k3/8/8/8/8/8/8/3QK3 w - - 0 1`. Ke1, Qd1, ke8. No cage. Ten White moves. Mate `e7g7`.

The second move ties three 2.2 squares, including the diagonal `a4c6`. The recorded `a4a6` is not knight distance after `f7g7`, so play returns to rule 2.1 instead of entering phase three.

| Ply | FEN before | Memory | Move | Rule | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `4k3/8/8/8/8/8/8/3QK3 w - - 0 1` | `('phase', 0)` | `d1a4` | 1.1 | `e8f7` |
| 2 | `8/5k2/8/8/Q7/8/8/4K3 w - - 2 2` | `('phase', 2)` | `a4a6` | 2.2 | `f7g7` |
| 3 | `8/6k1/Q7/8/8/8/8/4K3 w - - 4 3` | `('rule', '2.1')` | `a6e6` | 2.1 | `g7h8` |
| 4 | `7k/8/4Q3/8/8/8/8/4K3 w - - 6 4` | `('phase', 3)` | `e6e7` | 3.1 | `h8g8` |
| 5 | `6k1/4Q3/8/8/8/8/8/4K3 w - - 8 5` | `('rule', '4.1')` | `e1f2` | 4.4 | `g8h8` |
| 6 | `7k/4Q3/8/8/8/8/5K2/8 w - - 10 6` | `('rule', '4.1')` | `f2f3` | 4.2 | `h8g8` |
| 7 | `6k1/4Q3/8/8/8/5K2/8/8 w - - 12 7` | `('rule', '4.1')` | `f3f4` | 4.2 | `g8h8` |
| 8 | `7k/4Q3/8/8/5K2/8/8/8 w - - 14 8` | `('rule', '4.1')` | `f4f5` | 4.2 | `h8g8` |
| 9 | `6k1/4Q3/8/5K2/8/8/8/8 w - - 16 9` | `('rule', '4.1')` | `f5f6` | 4.2 | `g8h8` |
| 10 | `7k/4Q3/5K2/8/8/8/8/8 w - - 18 10` | `('rule', '4.1')` | `e7g7` | 4.1 | checkmate |

Next memories: ply 1 phase 2; ply 2 rule 2.1; ply 3 phase 3; ply 4 rule 4.1; plies 5–9 rule 4.1; ply 10 mate.

Ties:

- Ply 1, all 1.1: `d1a4`, `d1b3`, `d1c2`, `d1d2`, `d1d3`, `d1d4`, `d1d5`, `d1d6`, `d1f3`, `d1g4`, `d1h5`.
- Ply 2, all 2.2: `a4a6`, `a4c6`, `a4e4`.

Every other ply returned one move.

## Game 2: queen off the edge, then a long defence

Start `5K2/8/4k3/8/8/8/3Q4/8 w - - 0 1`. Kf8, Qd2, ke6. The queen is off the edge, so phase one reaches 1.2. Twelve White moves. Mate `e2g2`.

Ply 1 does not build a cage. After `e6e5` the next memory is rule 1.1, not phase two. `expect` on every ply-1 candidate is `either`. This particular move is not mate.

| Ply | FEN before | Memory | Move | Rule | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `5K2/8/4k3/8/8/8/3Q4/8 w - - 0 1` | `('phase', 0)` | `d2a2` | 1.2 | `e6e5` |
| 2 | `5K2/8/8/4k3/8/8/Q7/8 w - - 2 2` | `('rule', '1.1')` | `a2a6` | 1.1 | `e5e4` |
| 3 | `5K2/8/Q7/8/4k3/8/8/8 w - - 4 3` | `('phase', 2)` | `a6d6` | 2.1 | `e4f3` |
| 4 | `5K2/8/3Q4/8/8/5k2/8/8 w - - 6 4` | `('phase', 3)` | `d6d4` | 3.4 | `f3g2` |
| 5 | `5K2/8/8/8/3Q4/8/6k1/8 w - - 8 5` | `('rule', '3.1')` | `d4e3` | 3.4 | `g2h1` |
| 6 | `5K2/8/8/8/8/4Q3/8/7k w - - 10 6` | `('rule', '3.1')` | `e3e2` | 3.1 | `h1g1` |
| 7 | `5K2/8/8/8/8/8/4Q3/6k1 w - - 12 7` | `('rule', '4.1')` | `f8f7` | 4.2 | `g1h1` |
| 8 | `8/5K2/8/8/8/8/4Q3/7k w - - 14 8` | `('rule', '4.1')` | `f7f6` | 4.2 | `h1g1` |
| 9 | `8/8/5K2/8/8/8/4Q3/6k1 w - - 16 9` | `('rule', '4.1')` | `f6f5` | 4.2 | `g1h1` |
| 10 | `8/8/8/5K2/8/8/4Q3/7k w - - 18 10` | `('rule', '4.1')` | `f5f4` | 4.2 | `h1g1` |
| 11 | `8/8/8/8/5K2/8/4Q3/6k1 w - - 20 11` | `('rule', '4.1')` | `f4f3` | 4.2 | `g1h1` |
| 12 | `8/8/8/8/8/5K2/4Q3/7k w - - 22 12` | `('rule', '4.1')` | `e2g2` | 4.1 | checkmate |

Next memories: ply 1 rule 1.1; ply 2 phase 2; ply 3 phase 3; plies 4 and 5 rule 3.1 (the 3.4 move has not yet made a target); ply 6 rule 4.1; plies 7–11 rule 4.1; ply 12 mate.

Ties:

- Ply 1, all 1.2, token `('after', '1.2')`: `d2a2`, `d2a5`, `d2c1`, `d2d1`, `d2d8`, `d2e1`, `d2h2`, `d2h6`.
- Ply 2, all 1.1: `a2a6`, `a2a7`, `a2f7`.
- Ply 4, both 3.4, both token rule 3.1: `d6d4`, `d6e5`.
- Ply 5, both 3.4, both token rule 3.1: `d4e3`, `d4f4`.

Black's oscillation on h1 and g1 is the long defence. The White king walks the f-file from f8 to f3, which is the support square of the h1 cage, and only then does 4.1 play.

## Game 3: invert from the edge rank, target on the next queen move

Start `8/2K5/8/8/8/7k/8/6Q1 w - - 0 1`. Kc7, Qg1, kh3. The queen is on rank 1 at knight distance, so the scan reaches 3.2 and plays `g1g5`. Seven White moves. Mate `g4g2`.

Ply 2 is 3.4. Immediately after `g5g4` the position is the h1 target cage, so the token is rule 4.1 before Black plays `h2h1`.

| Ply | FEN before | Memory | Move | Rule | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/2K5/8/8/8/7k/8/6Q1 w - - 0 1` | `('phase', 0)` | `g1g5` | 3.2 | `h3h2` |
| 2 | `8/2K5/8/6Q1/8/8/7k/8 w - - 2 2` | `('rule', '3.1')` | `g5g4` | 3.4 | `h2h1` |
| 3 | `8/2K5/8/8/6Q1/8/8/7k w - - 4 3` | `('rule', '4.1')` | `c7d6` | 4.4 | `h1h2` |
| 4 | `8/8/3K4/8/6Q1/8/7k/8 w - - 6 4` | `('rule', '4.1')` | `d6e5` | 4.4 | `h2h1` |
| 5 | `8/8/8/4K3/6Q1/8/8/7k w - - 8 5` | `('rule', '4.1')` | `e5f4` | 4.4 | `h1h2` |
| 6 | `8/8/8/8/5KQ1/8/7k/8 w - - 10 6` | `('rule', '4.1')` | `f4f3` | 4.2 | `h2h1` |
| 7 | `8/8/8/8/6Q1/5K2/8/7k w - - 12 7` | `('rule', '4.1')` | `g4g2` | 4.1 | checkmate |

Next memories: ply 1 rule 3.1; ply 2 rule 4.1; plies 3–6 rule 4.1; ply 7 mate.

Every ply returned one move. `g1g5` is the one 3.2 square. `one_move` is true, and the claim holds on this position.

## Game 4: cramped king, tie of two king steps

Start `8/K1k5/8/1Q6/8/8/8/8 w - - 0 1`. Ka7, Qb5, kc7. The queen is a knight leap from the Black king and the cage is not a target, so phase two is skipped and phase three starts at 3.5. The king has two squares outside the cage. Twelve White moves. Mate `e7g7`.

The recorded `a7a6` does not end the game. Black replies `c7d6`. This is the stalemate-risk position in the set: the White king is beside the Black king and the queen is close, and the rule that applies moves the king rather than the queen.

| Ply | FEN before | Memory | Move | Rule | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `8/K1k5/8/1Q6/8/8/8/8 w - - 0 1` | `('phase', 0)` | `a7a6` | 3.5 | `c7d6` |
| 2 | `8/8/K2k4/1Q6/8/8/8/8 w - - 2 2` | `('rule', '3.1')` | `b5c4` | 3.4 | `d6e5` |
| 3 | `8/8/K7/4k3/2Q5/8/8/8 w - - 4 3` | `('rule', '3.1')` | `c4d3` | 3.4 | `e5f6` |
| 4 | `8/8/K4k2/8/8/3Q4/8/8 w - - 6 4` | `('rule', '3.1')` | `d3d5` | 3.4 | `f6g7` |
| 5 | `8/6k1/K7/3Q4/8/8/8/8 w - - 8 5` | `('rule', '3.1')` | `d5e6` | 3.4 | `g7h8` |
| 6 | `7k/8/K3Q3/8/8/8/8/8 w - - 10 6` | `('rule', '3.1')` | `e6e7` | 3.1 | `h8g8` |
| 7 | `6k1/4Q3/K7/8/8/8/8/8 w - - 12 7` | `('rule', '4.1')` | `a6b6` | 4.2 | `g8h8` |
| 8 | `7k/4Q3/1K6/8/8/8/8/8 w - - 14 8` | `('rule', '4.1')` | `b6c6` | 4.2 | `h8g8` |
| 9 | `6k1/4Q3/2K5/8/8/8/8/8 w - - 16 9` | `('rule', '4.1')` | `c6d6` | 4.2 | `g8h8` |
| 10 | `7k/4Q3/3K4/8/8/8/8/8 w - - 18 10` | `('rule', '4.1')` | `d6e6` | 4.2 | `h8g8` |
| 11 | `6k1/4Q3/4K3/8/8/8/8/8 w - - 20 11` | `('rule', '4.1')` | `e6f6` | 4.2 | `g8h8` |
| 12 | `7k/4Q3/5K2/8/8/8/8/8 w - - 22 12` | `('rule', '4.1')` | `e7g7` | 4.1 | checkmate |

Next memories: ply 1 rule 3.1; plies 2–5 rule 3.1; ply 6 rule 4.1; plies 7–11 rule 4.1; ply 12 mate.

Ties:

- Ply 1, both 3.5, both token rule 3.1: `a7a6`, `a7a8`.
- Ply 4, both 3.4, both token rule 3.1: `d3d5`, `d3e4`.
- Ply 5, both 3.4, both token rule 3.1: `d5e6`, `d5f5`.

`e6e7` is the one 3.1 lock (e7 for corner h8). The `*` claim holds on that ply.

## Game 5: phase four from the start, corner and a short mate

Start `1k2K3/3Q4/8/8/8/8/8/8 w - - 0 1`. Kb8, Ke8, Qd7. A target cage already exists (corner a8, lock d7), so phases zero through three do not apply and phase four plays 4.3. Four White moves. Mate `d7b7`.

The final board is `k7/3Q4/2K5/8/8/8/8/8`. Reached with memory rule 4.1, the move is 4.1. The same board at a fresh start is phase zero's 0.1, the same queen move, because phases are not reopened backwards and a new game starts at phase zero.

| Ply | FEN before | Memory | Move | Rule | Black |
| --- | --- | --- | --- | --- | --- |
| 1 | `1k2K3/3Q4/8/8/8/8/8/8 w - - 0 1` | `('phase', 0)` | `e8e7` | 4.3 | `b8a8` |
| 2 | `k7/3QK3/8/8/8/8/8/8 w - - 2 2` | `('rule', '4.1')` | `e7d6` | 4.4 | `a8b8` |
| 3 | `1k6/3Q4/3K4/8/8/8/8/8 w - - 4 3` | `('rule', '4.1')` | `d6c6` | 4.2 | `b8a8` |
| 4 | `k7/3Q4/2K5/8/8/8/8/8 w - - 6 4` | `('rule', '4.1')` | `d7b7` | 4.1 | checkmate |

Next memories: plies 1–3 rule 4.1; ply 4 mate. Every ply returned one move. The king on e8 is on the edge and diagonally next to the queen, so 4.3 has one step, `e8e7`, off the eighth rank. The two-edge reading of 4.3 does not arise: e8 is not a corner.

## Other positions checked, not played as games

`8/k7/2K5/8/8/8/8/5Q2 w - - 0 1` permits `f1b1` and `f1b5`, both 1.1. The recorded-game policy would play `f1b1`. The other permitted move `f1b5`, then Black `a7a8`, leaves a target cage and the next decision is `b5b7`, rule 4.1.

`8/4Q3/8/8/8/8/8/K6k w - - 0 1` permits `e7e2`, `e7g5` and `e7g7`, all 2.2. After `e7e2` and `h1g1` the next decision is `a1b2`, rule 4.4. The knight-distance test is what sends this line to phase three, and the existing target is what skips that phase.
