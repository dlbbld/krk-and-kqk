# Measurement

The program is `krk_half.py`. It enumerates every legal White-to-move position with a white king, a white rook and a black king, half-move clock zero, no castling and no en passant, then plays every permitted White move and every legal Black reply, keeping the method's remembered state.

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) | 37 |
| Mean L(s), each start weighted once, to nine decimals | 18.143610705 |
| States reached (board together with remembered state) | 313984 |
| Failure types and number of affected starts | none: stalemate 0, loss of the rook 0, missing or illegal instructed move 0, instruction-gap 0, play that does not end 0 |
| Instruction-gap results, rules and affected starts | none |
| Rules marked as one-move rules that gave no move or several | none |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | 0 |
| Threefold repetition possible? | no |
| Exhaustive run complete? | yes |

The sum of L(s) over the 175168 starts is 3178180. The mean is 3178180 / 175168 = 18.143610705151..., which to nine decimals is 18.143610705. Sixty starts have L(s) = 37.

Every failure count is zero, so there is no failure, gap, one-move or continuation witness.

A state here is a white-to-move placement together with the remembered phase, direction and manoeuvre step. `reached.tsv` has 175168 boards, the same number as the starts: every white-to-move position that arises is itself a legal start, and every start is included.

Threefold was checked on the actual history of every permitted path, for both sides. There is no cycle in the white-to-move state graph (0 cycle nodes). Placements that occur with three or more remembered states (52272 white-to-move placements, 36408 black-to-move placements) were counted along every path. No path repeats a placement with the same side to move three times.

## Longest line

One start with L(s) = 37 is `8/8/8/8/8/R7/2k5/K7 w - - 0 1` (white king a1, rook a6, black king c2). Remembered state at the start: start, no phase entered. Phase zero does not apply, and there is no half cage, so phase one applies. The line below was replayed with the program: each White move is permitted under the remembered state reached so far, and `g7g8` is checkmate. Sixty starts share this length; this is the one the measurement recorded.

```text
1. a3a8:1.3 c2b3
2. a8a2:1.1 b3b4
3. a2h2:2.R2 b4c3
4. a1b1:2.R6 c3d3
5. b1c1:2.R6 d3e3
6. c1d1:2.R6 e3f3
7. d1e1:2.R6 f3g3
8. h2a2:2.R3 g3f3
9. a2b2:2.R7 f3e3
10. b2b3:2.R4 e3d4
11. e1e2:2.R6 d4c4
12. b3h3:2.R3 c4b4
13. e2d2:2.R6 b4c4
14. h3g3:2.R7 c4b4
15. d2c2:2.R6 b4c4
16. g3g4:2.R4 c4d5
17. c2d3:2.R6 d5e5
18. g4a4:2.R7 e5f5
19. d3e3:2.R6 f5e5
20. a4a5:2.R4 e5d6
21. e3e4:2.R6 d6c6
22. e4d4:2.R6 c6b6
23. a5h5:2.R3 b6c6
24. h5g5:2.R7 c6b6
25. d4c4:2.R6 b6c6
26. g5g6:2.R4 c6d7
27. c4d5:2.R6 d7e7
28. g6a6:2.R7 e7f7
29. d5e5:2.R6 f7e7
30. a6a7:2.R4 e7d8
31. e5e6:2.R6 d8c8
32. e6d6:2.R6 c8b8
33. a7h7:2.R3 b8a8
34. d6c6:2.R6 a8b8
35. h7g7:2.R7 b8a8
36. c6b6:2.R6 a8b8
37. g7g8:2.R4
```

## How the starts were counted

White's king, White's rook and Black's king stand on three different squares. The kings are not adjacent, including diagonally. The rook does not attack the black king; the white king is the only piece that can block that line. Side to move is White. That enumeration, and a separate count with python-chess treating a position as illegal when the black king is attacked, both give 175168.

## Commands

From this folder:

```text
python3 krk_half.py test
python3 krk_half.py measure
```

`test` checks the worked examples in `method.md` and replays every game in `companion/games/`. `measure` rewrites `per-start.tsv` and `reached.tsv` and writes `measurement-data.json` (the same figures as this report). The run that produced the files finished in 1048 seconds with exit code 0. The log line was `SUCCESS 175168 MAX 37 MEAN 18.143610705 THREE False`.
