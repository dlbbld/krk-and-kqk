# Measurement: KQK knight follow

Measured by the coordinator's checker on the frozen `selector.py`. This file does not change that selector. No corrected selector is added: the checker reports no failed start and no audit finding.

SHA-256:

| File | SHA-256 |
| --- | --- |
| `selector.py` | `be415946e32125a606132b8a464446b0f8509a8a58a3abdd3c6b7d08ddffc8c7` |
| `reading.md` | `b041656038d857fc4db4b95072df650fc016ff4a121c33efe26a0f76e7c1e49d` |
| `instructions.md` | `3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0` |

The selector digest equals `selector_sha256` in `blind-result/summary.json`. The checker digest recorded there is `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c`.

## Result

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) across all starts | 31 |
| Mean L(s), weighting each starting position once | 14.381792012 |
| Failure types and number of affected starts | instruction gap 0; no move 0; illegal move 0; stalemate 0; piece lost 0; mate stated but not mate 0; bad selector result 0; cycle of board and memory 0; third occurrence of a board 0; longer than fifty moves 0; exploration stopped at the state limit 0; selector exception 0 |
| DEEP RED instruction/continuation mismatches and affected starts | game ends where a reply is required: 0 |
| One-move claim violations, rules and affected starts | one-move rule with several moves: 0; inconsistent one-move declaration: 0 |
| Instruction-gap results, rules and affected starts | 0 |
| Most occurrences of one board on a line, White to move and Black to move | White 1; Black 1 |

Every start mates, so the maximum and the mean are defined. The mean is the checker's figure for `2078284 / 144508`. Exploration is complete: 285496 states of board plus memory, 0 states left at the limit, 0 records in `findings.jsonl`. `witnesses` is empty.

The options the checker followed use every rule: 0.1 (192), 1.1 (365752), 1.2 (936), 1.3 (752), 1.4 (48), 2.1 (126776), 2.2 (80512), 3.1 (832), 3.2 (3408), 3.3 (3408), 3.4 (70144), 3.5 (11776), 4.1 (56), 4.2 (744), 4.3 (64), 4.4 (2600).

## Findings

No failure kind and no audit kind has at least one affected start. There is no witness to classify. Nothing in the result is a coding mistake, a consequence of an alternate reading, or a literal outcome the checker was able to exhibit as a failure.

`findings.jsonl` is empty. Replaying the selector on a failure position was not possible, because the checker named none.

### DEEP RED

The checker records every game that ends on an entry whose `expect` is `reply`. Affected starts: 0. It also records stalemate, loss of the queen, and a stated mate that is not mate, each at 0.

The first-stage note about rule 3.1 is not one of these results. On `8/8/8/8/1Q6/8/8/k1K5`, memory `('rule', '3.1')` makes 3.1 play `b4d2`, which is stalemate, while the rule says "Then after any Black move, continue with 4.1." The checker, starting from phase zero on every legal position and following only memories the selector returns, never produced a stalemate and never ended a game where a reply was required. That forced memory is not on a measured line. The quotation is still a mismatch if that memory is handed to the selector from outside the method. The measured tree does not do that.

Rules 0.1 and 4.1 say "This is mate." Rule 1.2 says "If this move gives checkmate, the game is over." Those are the terminations the text authorizes. The checker found no other ending.

### One-move claims

Starred rules are 0.1, 3.1, 3.2, 3.3, 4.1, 4.2, 4.3 and 4.4. The checker saw no decision in which one of them returned several moves, and no decision that marked the same rule and step both ways.

If a starred rule's own condition holds and it supplies no legal move, the frozen selector does not drop the fact. It records a note and checks the next rule in the phase. If a later rule supplies moves, the result is `{'options', 'notes'}`. If none does, the result is a gap naming the last empty rule, with the note included. If the rule names a cage or a square that cannot be identified, the result is a gap immediately and later rules are not used. The checker records both notes and gaps. It saw neither. On every starred rule the tree actually checked, the wording supplied one legal move.

### Selector exceptions and gaps

No callback raised. No gap was returned, so no start lost its mating length for a missing move.

## Board history

| Figure | Value |
| --- | --- |
| Most occurrences of one board on a line, White to move | 1 |
| Most occurrences of one board on a line, Black to move | 1 |
| Boards that can recur in the projection without memory | 0 |
| Components | 0 |
| States from which a board can occur a third time | 0 |

No board occurs twice on a line, with or without a change of memory. There is no example of two or more occurrences. Threefold repetition is not available inside the measured tree.

## Longest line

One longest start, L(s) = 31, is `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` (Ka1, Qh3, kc2). `per-start.tsv` gives length 31 and opening moves `h3h1` and `h3h8`. The checker's line begins with `h3h1`.

Replayed on the frozen selector, each White move below is permitted, carries the stated rule, and the Black reply is legal. Move 31 is `b5b7`, rule 4.1, `one_move` true, `expect` mate, and the position is checkmate. The halfmove clock on that mating position is 61.

```text
1. h3h1 {1.3} c2d3 2. h1g2 {1.1} d3e3 3. a1b1 {3.5} e3f4 4. g2h3 {3.4} f4e5 5. h3f3 {3.4} e5d4 6. f3e2 {3.4} d4c3 7. b1a1 {3.5} c3d4 8. e2f3 {3.4} d4e5 9. f3g4 {3.4} e5f6 10. g4h5 {3.4} f6e7 11. h5f5 {3.4} e7d6 12. f5e4 {3.4} d6c5 13. e4d3 {3.4} c5b4 14. d3c2 {3.4} b4a3 15. a1b1 {3.5} a3b4 16. c2d3 {3.4} b4c5 17. d3e4 {3.4} c5d6 18. e4f5 {3.4} d6e7 19. f5g6 {3.4} e7d8 20. g6e6 {3.4} d8c7 21. e6d5 {3.4} c7c8 22. d5d6 {3.4} c8b7 23. d6c5 {3.4} b7b8 24. c5c6 {3.4} b8a7 25. c6b5 {3.4} a7a8 26. b1c2 {4.4} a8a7 27. c2c3 {4.2} a7a8 28. c3c4 {4.2} a8a7 29. c4c5 {4.2} a7a8 30. c5c6 {4.2} a8a7 31. b5b7# {4.1}
```

## What this result does not show

Readings that were not implemented, and so were not measured:

- 2.2 as rook-like slides only. The frozen selector keeps diagonals onto the neighbouring rank or file.
- Stopping with a gap as soon as a condition holds and no legal square matches, instead of checking the next rule. The frozen selector gaps only when a named cage or square cannot be identified, or when no later rule supplies a move.
- Treating the phase-two exit sentence as a player action that jumps to phase four even when a 2.2 reply leaves the queen off knight distance. The frozen selector follows 2.2's knight-distance test.

Claims and cases neither the selector nor the checker tests:

- The notes "Rules 1.3 and 1.4 are played at most once in total" and "the queen can reach exactly one of the two queen cage lock squares, and this move creates the target cage." The checker has no counter for those sentences. Zero notes and zero gaps mean that, on positions the tree reached, no starred rule returned a count other than one and phase four was never asked for a move without a usable target. They do not audit the notes as text.
- Behaviour under a memory the method never stores. The 3.1 stalemate above is in that class. The measured starts do not reach it.
- Human usability, including "these guarantees add no check for the player."
- Starting positions with a nonzero halfmove clock, castling rights, an en-passant square, or any pieces other than White's king and queen and Black's king. The checker excluded them. The instructions assume the clock is zero and those three pieces.

The checker's fifty-White-move limit had no failures. Because every line mates in at most 31 White moves and the queen is never captured, no measured line reaches a halfmove clock of 100.

Nothing in the report failed to reproduce. The failure list is empty, and the longest line replays as the checker printed it.
