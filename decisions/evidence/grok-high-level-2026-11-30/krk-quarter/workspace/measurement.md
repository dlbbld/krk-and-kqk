# Measurement: KRK quarter-board method

White moves are counted in L(s), including the mating move.
The half-move clock is zero at every start and is not part of the remembered state.
A state is a White-to-move board together with the program counter and, in phase four, the two remembered cage lock squares.
Mean L(s) is over successful starts only, each successful start weighted once, because L(s) is defined only for those starts.

There are 64×63×62 = 249984 ways to place the white king, the white rook and the black king on distinct squares. 26040 of those have the kings on adjacent squares: the kings attack each other, so the side not to move is in check. A further 48776 have the kings apart while the rook attacks the black king, so again the side not to move is in check. The remaining 175168 positions are the legal starts. White is to move, there are no castling rights and no en passant square, and the half-move clock is zero.

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) | 36 |
| Mean L(s), each start weighted once, to nine decimals | 24.908864633 |
| States reached (board together with remembered state) | 176672 |
| Failure types and number of affected starts | none |
| Instruction-gap results, rules and affected starts | none |
| Rules marked as one-move rules that gave no move or several | none |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | none |
| Threefold repetition possible? | no |
| Exhaustive run complete? | yes |

## Threefold

No. The remembered-state graph has no cycle. Exact dynamic programming checked every White placement that has three or more memories (8) and every Black placement that the ancestor-interval test could not dismiss (98856 of 98904 placements that occur on three or more moves). No permitted path repeats a piece placement with the same side to move three times.

Repetition was checked for the piece placement plus the side to move, on White's turns and on Black's turns, along permitted games. A repeated full state (placement, side and remembered memory) was also treated as a cycle.

## Failure detail

No failing starts.

## Longest line

Maximum L(s) = 36. One realising line, with the rule of each White move:

1. d3a3 {1.4} e1d2 2. a3a1 {1.3} d2c3 3. a1a2 {2.2} c3b3 4. b1a1 {3.4} b3b4 5. a1b2 {3.2} b4b5 6. a2a3 {3.2} b5b4 7. b2a2 {3.4} b4b5 8. a2b3 {3.2} b5b6 9. a3a4 {3.2} b6b5 10. b3a3 {3.4} b5b6 11. a3b4 {3.2} b6b7 12. a4a5 {3.2} b7b6 13. b4a4 {3.4} b6b7 14. a4b5 {3.2} b7b8 15. a5a6 {3.2} b8b7 16. b5a5 {3.4} b7c7 17. a6b6 {3.1} c7c8 18. a5a6 {3.3} c8c7 19. a6a7 {3.4} c7d7 20. a7b7 {3.2} d7d8 21. b6c6 {3.2} d8d7 22. b7b6 {3.4} d7e7 23. b6c7 {3.2} e7e8 24. c6d6 {3.2} e8e7 25. c7c6 {3.4} e7f7 26. c6d7 {3.2} f7f8 27. d6e6 {3.2} f8f7 28. d7d6 {3.4} f7g7 29. d6e7 {3.2} g7g8 30. e6f6 {3.2} g8g7 31. e7e6 {3.4} g7h8 32. f6f7 {3.1} h8g8 33. e6f6 {4.R4} g8h8 34. f6g6 {4.R2} h8g8 35. f7f6 {5.R2} g8h8 36. f6f8# {5.R2}

Starting FEN: `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1`
Starting remembered state: phase 1 at 1.1

The companion states that the longest defence takes 36 White moves and names the position with the white king on b1, the rook on h8 and the black king on e3 (`7R/8/8/8/8/4k3/8/1K6 w - - 0 1`). This measurement gives that start L(s) = 36. The implementation was not adjusted to produce 36.

## Commands

```text
python3 krk_quarter.py measure
```

Runtime: 79.9 seconds. Legal starts were derived by enumeration: distinct squares, kings not adjacent, Black not in check from the rook, White to move.
Result files: `per-start.tsv` (175168 lines), `reached.tsv` (175168 lines).
