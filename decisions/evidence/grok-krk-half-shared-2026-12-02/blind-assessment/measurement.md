# Measurement

These figures were measured by the coordinator's checker on the frozen `selector.py`. This stage did not change that file and did not write a measuring program. `findings.jsonl` is empty. `witnesses` in `summary.json` is empty.

The SHA-256 of the file the checker names matches the file in this folder:

| File | SHA-256 |
| --- | --- |
| `selector.py` | `41b0e93ba3eaa8f07fa8d855f53f5ad32acb5edf4e8bd58da16543fab28ee226` |
| `reading.md` | `1fa34d4d214789665b4b302f9ed2b785b0fdad592658bf2197cd6971057e0fc3` |
| `instructions.md` | `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` |

The checker records its own hash as `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c`. Exploration was complete. No state was left at a state limit.

A pass over `per-start.tsv` agrees with the summary: 175168 data rows, no failing length, sum of longest lines 3178180, maximum 37.

## Result

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) across all starts | 37 |
| Mean L(s), weighting each starting position once | 18.143610705 |
| Failure types and number of affected starts | Every recorded type has 0 starts |
| DEEP RED instruction/continuation mismatches and affected starts | 0. Kind recorded: "game ends where a reply is required" |
| One-move claim violations, rules and affected starts | 0. No rule. Kinds recorded: "one-move rule with several moves" 0; "inconsistent one-move declaration" 0 |
| Instruction-gap results, rules and affected starts | 0. No rule. Kind recorded: "instruction gap" |
| Most occurrences of one board on a line, White to move and Black to move | White 2; Black 1 |

Failure types, each with 0 starts: instruction gap, no move, illegal move, stalemate, piece lost, mate stated but not mate, bad selector result, cycle of board and memory, third occurrence of a board, longer than fifty moves, exploration stopped at the state limit, selector exception.

Audit kinds, each with 0 starts: game ends where a reply is required, one-move rule with several moves, inconsistent one-move declaration, selector note.

No start fails, so the maximum and the mean are defined. The mean is the summary's figure for 3178180 / 175168.

`options by rule` counts a use of every printed rule: 0.1, 0.2, 1.1–1.4, 2.R1–2.R7, and 2.F1–2.F7.

## Findings

No kind in `summary.json` has at least one affected start. There is no witness to reproduce and nothing to classify as a coding mistake, a reading, or the text. No callback raised. No gap was returned on a followed line. No corrected selector was saved. `selector.py` stays as measured.

A starred rule that supplies no legal move is handled in the frozen selector by returning `{options: [], notes: [...]}`. That is an empty determined set, not a fall-through and not a gap. The checker would record a reached case as "no move", and a note beside returned moves as "selector note". Both counts are 0, so that empty case did not occur on a followed line. A gap is reserved for a set the text does not determine. None of those was reached either.

This run records no game that ends where `expect` is `reply`. There is no measured DEEP RED witness. That does not close the first-stage examples in `reading.md`. Those examples use a remembered direction, or a resume at 1.1, on boards this walk did not reach with that memory. They stay text findings. This report does not call the instructions fully confirmed.

## Longest line

Copied from `summary.json`. L(s) is 37. The start is `8/8/8/8/8/1k6/8/K1R5 w - - 0 1` (White king a1, rook c1, Black king b3).

Replayed with the frozen selector, the White moves and rule numbers match. The final position is checkmate. At White's second move the selector also returns `h1h2`, rule 1.1. The recorded line plays the other candidate, `h1b1`, rule 1.1. Both are permitted. The checker follows both.

1. `c1h1` {1.3} `b3c3`
2. `h1b1` {1.1} `c3d2`
3. `b1b8` {2.F2} `d2c3`
4. `a1a2` {2.F6} `c3c4`
5. `a2a3` {2.F6} `c4c5`
6. `a3a4` {2.F6} `c5c6`
7. `a4a5` {2.F6} `c6d7`
8. `b8b1` {2.F2} `d7c6`
9. `b1b2` {2.F7} `c6c7`
10. `a5a6` {2.F6} `c7d6`
11. `b2c2` {2.F1} `d6d5`
12. `a6b5` {2.F6} `d5d4`
13. `c2c8` {2.F7} `d4d3`
14. `b5b4` {2.F6} `d3e4`
15. `c8d8` {2.F1} `e4e5`
16. `b4c4` {2.F6} `e5e6`
17. `c4c5` {2.F6} `e6f7`
18. `d8d1` {2.F2} `f7e6`
19. `d1d2` {2.F7} `e6e7`
20. `c5c6` {2.F6} `e7f6`
21. `d2e2` {2.F1} `f6f5`
22. `c6d5` {2.F6} `f5f4`
23. `e2e8` {2.F7} `f4f3`
24. `d5d4` {2.F6} `f3g4`
25. `e8f8` {2.F1} `g4g5`
26. `d4e4` {2.F6} `g5g6`
27. `e4e5` {2.F6} `g6h7`
28. `f8f1` {2.F2} `h7g6`
29. `f1f2` {2.F7} `g6g7`
30. `e5e6` {2.F6} `g7h6`
31. `f2g2` {2.F1} `h6h5`
32. `e6f5` {2.F6} `h5h4`
33. `g2g8` {2.F7} `h4h3`
34. `f5f4` {2.F6} `h3h2`
35. `f4f3` {2.F6} `h2h1`
36. `f3f2` {2.F6} `h1h2`
37. `g8h8` {2.F4} mate

## Board history

Copied from `summary.json`. The count is across memories. Three or more occurrences of one board on a line would be a possible draw by repetition, and the checker would fail every start that can reach that line. It reports no such start.

| Figure | Value |
| --- | --- |
| Most occurrences of one board on one line, White to move | 2 |
| Most occurrences of one board on one line, Black to move | 1 |
| Boards that can recur in the projection without memory | 2872 |
| Components | 248 |
| States from which a board can occur a third time | 0 |

White example. The board is `8/8/8/8/8/2R5/k7/2K5 w - - 0 1` (White king c1, rook c3, Black king a2). The line to the first occurrence is that start. Memories at the two White occurrences: `None`, then `('man', '2.R5', 1)`.

Replayed:

1. Memory `None`. `c3c8`, rule 1.2. Also permitted: `c3h3`, rule 1.2. Black `a2b3`. Memory `('p1', '1.1')`.
2. `c8c2`, rule 1.1. Black `b3a3`. Memory `('p2',)`.
3. `c2c3`, rule 2.R5. Black `a3a2`.

The pieces are back on the starting squares, now with memory `('man', '2.R5', 1)`. The next White move is `c3h3`, rule 2.R5, step 1, the trap waiting move. The same board is not the same decision. The checker's separate count for a repeated board with the same memory is 0, and no line reaches a third occurrence.

## What this result does not show

Readings that were not implemented, from `reading.md`:

- Skipping a rule whose condition holds when the named square is illegal, and playing a later rule.
- Treating a shuffle along an existing rook line as making that cage.
- Returning a gap when the phase-zero waiting distances are equal, instead of both squares.
- Returning a gap when the king-approach procedure steps off the board.
- Keeping only the smaller of a rank cage and a file cage when both exist.

Claims of the text that this run does not test:

- The first-stage continuation mismatches, false edge mates, and empty starred moves. They need a memory this walk did not carry onto those boards. Absence from `findings.jsonl` does not rewrite those sentences.
- A starred instruction that supplies no move. The selector would report an empty option list and a note. No followed line did so.
- Starts with a nonzero halfmove clock, castling rights, or an en-passant square. The checker excluded them.
- Any selector other than the frozen file. No second reading was measured.

Nothing in the failure or audit lists was left unreproduced: the lists are empty. The longest line and the White board that occurs twice were replayed as above.
