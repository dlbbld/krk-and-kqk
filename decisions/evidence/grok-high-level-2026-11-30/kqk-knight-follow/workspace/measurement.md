# Measurement of KQK Knight Follow

The definitions and playing instructions in `method.md` decide the moves. Explanations and the companion were not used to add or remove a move.

A starting position is legal when White has king and queen, Black has king, the three pieces stand on different squares, the kings are not adjacent, and Black is not in check. White is to move and the half-move clock is zero. Castling and en passant rights are absent.

A state is a piece placement, the side to move, and the method's remembered continuation. Terminal checkmate and stalemate positions are not given a continuation, so they are not counted as states. The position after the queen is captured is not counted either.

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) | 31 |
| Mean L(s), each start weighted once, to nine decimals | 14.381792012 |
| States reached (board together with remembered state) | 399564 |

White-to-move states: 288336. Black-to-move states: 111228.

## Failure types and number of affected starts

No start fails. Every permitted continuation ends in checkmate.

Starts that fail for any reason: 0.

## Instruction-gap results, rules and affected starts

No instruction-gap result occurs.

## Rules marked as one-move rules that gave no move or several

Every starred rule that applied supplied exactly one legal move.

## Moves that end the game under a rule whose text requires a Black reply and a continuation

No such move occurs.

Rule 1.2 says that checkmate ends the game, so a mating move under 1.2 is not listed. Rules 0.1 and 4.1 say the move is mate. A checkmate under any other rule is listed, and so is a stalemate under 1.2 or under any rule that asks for a Black reply.

## Threefold

No. The permitted graph has no cycle.

Same placement and the same side to move three times on one path: no.
Same placement ignoring side to move, counted on both sides' turns, three times on one path: no.

Clocks, castling and en passant are not part of the board. A cycle of remembered states repeats a board without end, so it counts as threefold.

## Exhaustive run

Yes. Every legal start was examined, and every permitted White move and every legal Black reply was followed, including tied choices.

## Witnesses

No failure, gap, one-move anomaly or reply-less ending occurred.
## Longest line

L(s) = 31. 56 successful starts have this length. One of them begins at `1K6/8/2k5/8/8/8/3Q4/8 w - - 0 1`.

1. d2h2 {1.2} c6d5 2. h2h7 {1.1} d5e6 3. h7g7 {2.1} e6f5 4. g7h6 {3.4} f5e4 5. h6f6 {3.4} e4d5 6. f6e7 {3.4} d5c6 7. b8a8 {3.5} c6d5 8. e7f6 {3.4} d5e4 9. f6g5 {3.4} e4f3 10. g5h4 {3.4} f3e2 11. h4f4 {3.4} e2d3 12. f4e5 {3.4} d3c4 13. e5d6 {3.4} c4b5 14. d6c7 {3.4} b5a6 15. a8b8 {3.5} a6b5 16. c7d6 {3.4} b5c4 17. d6e5 {3.4} c4d3 18. e5f4 {3.4} d3e2 19. f4g3 {3.4} e2d1 20. g3e3 {3.4} d1c2 21. e3d4 {3.4} c2b3 22. d4c5 {3.4} b3a4 23. c5b6 {3.4} a4a3 24. b6b5 {3.4} a3a2 25. b5b4 {3.4} a2a1 26. b8c7 {4.4} a1a2 27. c7c6 {4.2} a2a1 28. c6c5 {4.2} a1a2 29. c5c4 {4.2} a2a1 30. c4c3 {4.2} a1a2 31. b4b2 {4.1}

Each White move is followed by the rule that selects it. Black moves are the replies on this longest line.

## How to reproduce

```
python3 kqk_knight_follow.py
```

The command rewrites `per-start.tsv`, `reached.tsv` and `measurement.md` in this folder. `python-chess` is not required for the measurement. It is used only by `--test`.

Sum of L(s) over the 144508 successful starts: 2078284.
