# Exhaustive Measurement of the KRK Half-Board Method

## Summary Table

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) | 37 |
| Mean L(s), each start weighted once, to nine decimals | 18.143610705 |
| States reached (board together with remembered state) | 313336 White-to-move states (383952 including 70616 Black-to-move states; 175168 distinct White boards) |
| Failure types and number of affected starts | None (0 affected starts) |
| Instruction-gap results, rules and affected starts | None (0 instruction-gap results, 0 affected starts) |
| Rules marked as one-move rules that gave no move or several | None (0 rules marked with (*) gave 0 or >1 moves) |
| Moves that end the game under a rule whose text requires a Black reply and a continuation | None (0 checkmates, 0 stalemates) |
| Threefold repetition possible? | No (0 starts with threefold repetition; 240 start(s) with twofold repetition) |
| Exhaustive run complete? | Yes |

### Cohort Breakdown: Chess Mating Success vs. Strict Continuation-Text Compliance
- **All-starts cohort (`n = 175168`):** `175168` starts mate within 50 White moves under every choice and reply (`max L(s) = 37`, `mean L(s) = 18.143610705`).
- **Successful-mating cohort (`n = 175168`):** `max L(s) = 37`, `mean L(s) = 18.143610705`.
- **Strict continuation-text compliance cohort (`n = 175168`, excluding starts that can reach a move ending the game under a rule whose text requires a Black reply and a continuation):** `max L(s) = 37`, `mean L(s) = 18.143610705`.

## Derivation of Starting Position Count (Derived Dynamically from Enumeration)

- Total ordered triples of distinct squares `(wk, wr, bk)` on a `64`-square board: `249984`.
- Subtract positions with adjacent kings (`chebyshev_distance(wk, bk) == 1`):
  - `4` corner squares for `bk` yield `12` adjacent `(bk, wk)` pairs.
  - `24` non-corner edge squares for `bk` yield `120` adjacent `(bk, wk)` pairs.
  - `36` interior squares for `bk` yield `288` adjacent `(bk, wk)` pairs.
  - Total adjacent king pairs = `12 + 120 + 288 = 420`, removing `26040` triples and leaving `223944` non-adjacent triples.
- Subtract positions with non-adjacent kings where Black's king is already in check from White's rook: `48776` triples.
- **Total legal KRK starting positions with White to move and half-move clock zero:** `223944 - 48776 = 175168` (examined in this run: `175168`).

## Witnesses

### 1. Failures, Instruction Gaps, One-Move Rule Violations, and Repetitions
#### Twofold Repetition Witness (240 affected start(s))
- **Starting FEN (move 1, `pointer=START`):** `1R6/8/8/8/8/3K4/8/2k5 w - - 0 1`
- **Reachable prefix to witness state:** `(none — witness occurs at starting position, move 1)`
- **Witness state FEN (move 1):** `1R6/8/8/8/8/3K4/8/2k5 w - - 0 1`
- **Remembered state at witness:** `pointer=START`
- **Rule:** `1.3`
- **Quoted instruction:** > **1.3 Go to a corner.** If the rook is not in a corner, move it to a corner where Black's king does not attack it - Then after any Black move, continue with 1.1.
- **Replayable line from start:** `1. b8h8:1.3 c1b2 2. h8c8:1.1 b2b1 3. c8b8:2.F5 b1c1`
- **Notes:** White-to-move board repeats a second time from state (pointer=START) to (pointer=2.F5_POST_CHECK, direction=file).

### 2. Moves Ending the Game Under a Rule Requiring a Black Reply and Continuation
- None (0 occurrences).

### 3. Longest Permitted Mating Line Witness
#### Longest Permitted Mating Line (`L(s) = 37` White moves)
- **Starting FEN (move 1, `pointer=START`):** `2R5/8/8/8/8/1k6/8/K7 w - - 0 1`
- **Reachable prefix to witness state:** `(none — witness occurs at starting position, move 1)`
- **Witness state FEN (move 1):** `2R5/8/8/8/8/1k6/8/K7 w - - 0 1`
- **Remembered state at witness:** `pointer=START`
- **Rule:** `1.3`
- **Quoted instruction:** > **1.3 Go to a corner.** If the rook is not in a corner, move it to a corner where Black's king does not attack it - Then after any Black move, continue with 1.1.
- **Replayable line from start:** `1. c8a8:1.3 b3b4 2. a8a2:1.1 b4b3 3. a2h2:2.R3 b3c3 4. a1b1:2.R6 c3d3 5. b1c1:2.R6 d3e3 6. c1d1:2.R6 e3f3 7. d1e1:2.R6 f3g4 8. h2a2:2.R2 g4f3 9. a2b2:2.R7 f3e4 10. b2b3:2.R1 e4d4 11. e1e2:2.R6 d4c5 12. b3h3:2.R2 c5d4 13. h3g3:2.R7 d4c4 14. e2d2:2.R6 c4d5 15. g3g4:2.R1 d5e5 16. d2d3:2.R6 e5f6 17. g4a4:2.R2 f6g5 18. d3e3:2.R6 g5f5 19. a4b4:2.R7 f5e6 20. b4b5:2.R1 e6d6 21. e3e4:2.R6 d6c7 22. b5h5:2.R2 c7d6 23. h5g5:2.R7 d6c6 24. e4d4:2.R6 c6d7 25. g5g6:2.R1 d7e7 26. d4d5:2.R6 e7f8 27. g6a6:2.R2 f8g7 28. d5e5:2.R6 g7f7 29. a6b6:2.R7 f7e8 30. b6b7:2.R1 e8d8 31. e5e6:2.R6 d8c8 32. b7h7:2.R3 c8d8 33. h7g7:2.R7 d8c8 34. e6d6:2.R6 c8b8 35. d6c6:2.R6 b8a8 36. c6b6:2.R6 a8b8 37. g7g8:2.R4`
- **Notes:** Longest permitted mating line (37 White moves).

## Reproduction Commands

```bash
python3 /work/run_enumeration_v2.py --full
python3 /work/test_verification_controls.py
python3 /work/verify_examples_and_companion.py
```
