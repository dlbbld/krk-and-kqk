# Measurement: KRK quarter-board

Measured by the coordinator's checker on the frozen `selector.py`. This file does not change that selector. There is no `selector-corrected.py`. No second reading was submitted, and no `blind-result-<name>/` directory is present.

SHA-256:

| File | SHA-256 |
| --- | --- |
| `selector.py` | `9909c060fba0c04ff8d6a44703265b8a3e9c09821dbf90a1bd5e5292fd948433` |
| `reading.md` | `b78c3d0c173bd51dc0009940e14a7ef77258894beab2aef726b3c42f6225353e` |
| `instructions.md` | `55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d` |

The selector hash is the hash recorded in `blind-result/summary.json` (`selector_sha256`). The summary names the checker `tools/review_checker.py` and records checker SHA-256 `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c`. The checker source was not in this folder and was not read.

`per-start.tsv` has 175168 data rows, none with length `-`, longest-line sum 4363236, minimum 1, maximum 36. `findings.jsonl` is empty. `summary.json` has `"witnesses": {}` and `"exploration complete": true`.

## Result

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) across all starts | 36 |
| Mean L(s), weighting each starting position once | 24.908864633 |
| Failure types and number of affected starts | instruction gap 0; no move 0; illegal move 0; stalemate 0; piece lost 0; mate stated but not mate 0; bad selector result 0; cycle of board and memory 0; third occurrence of a board 0; longer than fifty moves 0; exploration stopped at the state limit 0; selector exception 0 |
| DEEP RED instruction/continuation mismatches and affected starts | game ends where a reply is required: 0 |
| One-move claim violations, rules and affected starts | one-move rule with several moves: 0; inconsistent one-move declaration: 0 |
| Instruction-gap results, rules and affected starts | 0 |
| Most occurrences of one board on a line, White to move and Black to move | White 2; Black 2 |

The mean is the checker's figure. It is 4363236/175168 rounded to nine decimal places (the next digit of the exact quotient 24.9088646328… is 8). Every start has a finite mating length, so the maximum and the mean are defined. The checker followed every returned option and every legal Black reply. A successful branch is not hiding a failed one: the failure counts above are zero.

The walk examined 288928 states (a board together with method memory, White to move) and 175168 distinct White-to-move boards. No state was left unexamined at a state limit. Every rule name the selector can emit occurred at least once in `options by rule`, from 12 occurrences each of 5.R1 and 5.F1 up to 357600 of 1.4.

## Findings

`summary.json` reports no failure kind and no audit kind for any start. There is no witness to reproduce and no finding to classify as a coding mistake, a reading, or the text. `selector.py` was left as frozen.

### DEEP RED

The checker reports every game that ends on an entry whose `expect` is `reply`. The count is 0. No such line was available to quote. The frozen selector still returns those moves if they occur: `_package` keeps the move, leaves `expect` as `reply`, and adds a note beginning `DEEP RED`. It does not drop the move because the game ended, and it does not treat a phase exit of "or checkmate" as cancelling a rule that still says to continue after Black's reply. The exit-state paragraph ("or immediately after that White move if it delivers the phase's prescribed checkmate") was not invoked by any played move in this run, because no reply-expecting move ended a game.

### One-move claims

A star is implemented as a claim. If the wording fits several legal moves, `decide` returns every one of them with `one_move` true and a note that names the rule, the step, and the moves. The checker would then record "one-move rule with several moves" and "selector note". Both counts are 0, over every decision in the tree.

If a starred or unstarred rule is the rule whose condition holds, and every square that rule names is illegal or absent, `decide` returns `{'gap': <rule>, 'reason': ...}` and does not fall through to a later rule. The same gap is returned when an unconditional rule (no "if") names no legal destination. The checker would record an instruction gap, and the start would lose its mating length. Instruction gaps are 0.

An inconsistent `one_move` mark for the same rule and step inside one decision was not reported (0). Each option of one decision is built with the same `one_move` value.

### Selector exceptions and gaps

Selector exceptions: 0. No callback raised. Instruction-gap results: 0. No missing move was replaced with a default.

## Board history

The checker counts piece-placement repeats on one line even when the method memory differs. A third occurrence of one board with the same side to move fails every start that can reach that line. That failure count is 0. States from which a board can occur a third time: 0.

Figures from `summary.json`: 304 boards can recur in the projection that ignores memory, in 56 components. The most occurrences on one line are 2 for White to move and 2 for Black to move. Both examples below were replayed with the frozen selector. Clocks in the summary are normalised; the selector's own clocks advance.

**White to move, twice.** Board `8/8/8/8/8/2R5/k7/2K5` (White king c1, rook c3, Black king a2).

1. FEN `8/8/8/8/8/2R5/k7/2K5 w - - 0 1`. Memory `('enter', 1, None, None, None, None)`. Move `c3c2`, rule 1.3. Black's only legal reply is `a2a1`.
2. FEN `8/8/8/8/8/8/2R5/k1K5 w - - 2 2`. Memory `('enter', 2, None, None, None, None)`. Move `c2c3`, rule 2.1, step 1. Black's only legal reply is `a1a2`.

The board is the start again. Memory is `('man', 2, '2.1', 2, 'rareB', None)`. The next White move is `c3d3`, rule 2.1, step 2, which leaves that board. These are the two memories named in the summary.

**Black to move, twice.** Board `8/8/8/8/8/2R5/k1K5/8` (White king c2, rook c3, Black king a2). Line to the first occurrence: `8/8/8/8/2R5/8/k1K5/8 w - - 0 1` (White king c2, rook c4, Black king a2).

1. Memory `('enter', 1, None, None, None, None)`. Move `c4c3`, rule 1.3. Black is to move on the board above. Black's only legal reply is `a2a1`.
2. Memory `('enter', 2, None, None, None, None)`. Move `c3b3`, rule 2.2. Black's only legal reply is `a1a2`.
3. Memory `('enter', 3, None, None, None, None)`. Move `b3c3`, rule 5.F2, step 1. Black is to move on the same board again.

The two White memories the summary stores for that Black board are `('enter', 1, None, None, None, None)` and `('enter', 3, None, None, None, None)`. Phase four's entry fails on the third White turn because the target cage is already present, so the move that recreates the Black board is a phase-five waiting move.

## Longest line

From `summary.json`, L(s) = 36, start `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1`. At that start the selector permits `d3a3`, `d3b3`, and `d3c3`, all rule 1.4. The recorded line begins with `d3a3`.

`1. d3a3 {1.4} e1d2 2. a3a1 {1.3} d2c3 3. a1a2 {2.2} c3b3 4. b1a1 {3.4} b3c4 5. a2b2 {3.1} c4d4 6. a1a2 {3.3} d4c3 7. a2a3 {3.4} c3d3 8. a3b3 {3.2(1)} d3e4 9. b2c2 {3.2(2)} e4d3 10. b3b2 {3.4} d3e4 11. c2c3 {3.1} e4e5 12. b2b3 {3.3} e5d4 13. b3b4 {3.4} d4e4 14. b4c4 {3.2(1)} e4f5 15. c3d3 {3.2(2)} f5e4 16. c4c3 {3.4} e4f5 17. d3d4 {3.1} f5f6 18. c3c4 {3.3} f6e5 19. c4c5 {3.4} e5f5 20. c5d5 {3.2(1)} f5g6 21. d4e4 {3.2(2)} g6f5 22. d5d4 {3.4} f5g6 23. e4e5 {3.1} g6g7 24. d4d5 {3.3} g7f6 25. d5d6 {3.4} f6g6 26. d6e6 {3.2(1)} g6h7 27. e5f5 {3.2(2)} h7g6 28. e6e5 {3.4} g6h7 29. f5f6 {3.1} h7h8 30. e5e6 {3.3} h8g7 31. e6e7 {3.4} g7h8 32. f6f7 {3.1} h8g8 33. e7f6 {4.R4} g8h8 34. f6g6 {4.R2} h8g8 35. f7f6 {5.R2(1)} g8h8 36. f6f8# {5.R2(2)}`

Replayed with `decide` and `after_reply`: each of the 36 White moves was present with the rule in braces, no note and no gap, and `f6f8` was checkmate (`5R1k/8/6K1/8/8/8/8/8 b - - 71 36`, rule 5.R2, step 2, `expect` `mate`).

## What this result does not show

- Any other reading of the text. The readings not implemented include: taking 4.R4/4.F4's "the square" as one canonical square, or as a step toward that square from farther away; reading the third bullet's "onto" as one step toward the rook's line from any distance; treating several 3.4 moves as a gap; reading 2.2 "builds" as something other than "the position after the move has a valid quarter cage"; treating a missing quarter cage at 5.R1 as an undefined lookup. This run does not say what the checker would report for those readings. On the reading that was run, the starred decisions that occurred returned one move, and no gap was reached.
- The notes that stand outside the playing instructions, except where the selector itself emits a note. "When 3.1 applies, the rook moves at most two squares" is one of those: a longer 3.1 move would have been returned with a selector note, and selector notes are 0, so no such move occurred in this tree. "2.3 is played at most once" is not enforced by the selector and is not an audit kind. Rule 2.3 occurred 4784 times as an option somewhere in the tree; that count is not a count of repeats on one line. "Black has exactly one legal reply after the first move and exactly one after the second" of the rare-corner manoeuvre is not an audit kind. The two repetition examples above each had one legal Black reply at the turns that were inspected; the checker does not report a census of that note.
- Nonzero halfmove clocks, castling rights, or en-passant squares. The checker set the clock to zero and cleared those rights, which is the starting assumption stated in the instructions.
- Human play. The lengths are the checker's exhaustive follow of this selector.
- Comparison with any author implementation. None was consulted.

Nothing in the summary was left unreproduced. There was no failing witness.
