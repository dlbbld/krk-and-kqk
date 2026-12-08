# KRK half-board measured result

## Coordinator's measurement on the frozen selector

The coordinator's checker reports a complete exploration from all legal KRK starting positions in scope, with White to move, a zero halfmove clock, no castling rights, and no en-passant square. It followed every entry returned by the frozen selector and every legal Black reply. `L(s)` is the longest line from a start in White moves, including mate. The counts and lengths below come from [blind-result/summary.json](blind-result/summary.json).

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175,168 |
| Starts that mate under every choice and reply | 175,168 |
| Maximum L(s) across all starts | 37 White moves |
| Mean L(s), weighting each starting position once | 18.143610705 White moves |
| Failure types and number of affected starts | 0 affected starts for each reported type |
| DEEP RED instruction/continuation mismatches and affected starts | 0 findings, 0 affected starts |
| One-move claim violations, rules and affected starts | 0 findings, no rules flagged, 0 affected starts |
| Instruction-gap results, rules and affected starts | 0 results, no rules flagged, 0 affected starts |
| Most occurrences of one board on a line, White to move and Black to move | White 2, Black 1 |

The checker examined 313,312 White-to-move states with memory, covering 175,168 distinct White-to-move boards. It left 0 states unexamined at the state limit. The sum of the longest lines was 3,178,180 White moves.

### Frozen file identities

| File | SHA-256 |
| --- | --- |
| `selector.py` | `c451dba01a94090db05b19cda4b3c9eee8025190bfacd0ebb5789682af6f5f72` |
| `reading.md` | `6c96db82c6049e063b9aafe19f0e1dd328c51b67eb80a527a3bff1210c82c6ef` |
| `instructions.md` | `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` |

The selector hash matches the coordinator's record. The checker path in that record is `tools/review_checker.py` and its reported SHA-256 is `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c`.

## Failures and audits

Each reported failure category affected zero starts. The categories were instruction gap, no move, illegal move, stalemate, piece lost, mate stated but not mate, bad selector result, cycle of board and memory, third occurrence of a board, longer than fifty moves, exploration stopped at the state limit, and selector exception.

Each reported audit category also affected zero starts. The categories were game ends where a reply is required, one-move rule with several moves, inconsistent one-move declaration, and selector note. [blind-result/findings.jsonl](blind-result/findings.jsonl) is empty, and the summary has no failure or audit witnesses. There are no nonzero findings to classify as coding mistake, my reading, or the text. No corrected selector was needed.

**Chess outcome.** Every start mated on every branch supplied to the checker. The maximum of 37 is within the written 50-White-move bound for this implementation.

**Instruction continuation.** The checker found zero games that ended under an entry with `expect='reply'` and zero stated mates that failed to be mate. A checkmate under a reply-required instruction would still count as a **DEEP RED — INSTRUCTION/CONTINUATION MISMATCH**. This result has no such entry.

**One-move claims.** The frozen selector returns all candidates from a starred rule. A committed manoeuvre step with a determined empty candidate set returns empty `options` and a labelled note. In a phase-two ordered scan, an applicable starred rule with a determined empty candidate set adds a note and the scan continues under the written first-candidate rule. An undefined required lookup returns a labelled gap immediately. Rules whose condition is whether a move exists, such as 2.R1 tightening, supply no move when that condition is false. The checker can audit returned candidates, marks, gaps, and notes. It cannot independently identify a starred instruction whose true condition the implementation inadvertently failed to recognize.

## Board history

White-to-move boards occurred at most twice on a line. Black-to-move boards occurred at most once. There were zero starts with a third occurrence, including cases where the remembered state changes.

The White recurrence witness in the summary is `8/8/8/8/8/2R5/k7/2K5 w - - 0 1`. Its reported memories are `('phase', 0)` and `('step', '2.R5', 1)`. I reproduced the recurrence with the frozen selector. The repeated board has the same piece placement and side to move, with later move counters.

| FEN before White | Memory | Rule | White move | Black reply |
| --- | --- | --- | --- | --- |
| `8/8/8/8/8/2R5/k7/2K5 w - - 0 1` | `('phase', 0)` | 1.2 | Rc8 | Kb3 |
| `2R5/8/8/8/8/1k6/8/2K5 w - - 2 2` | `('rule', '1.1')` | 1.1 | Rc2 | Ka3 |
| `8/8/8/8/8/k7/2R5/2K5 w - - 4 3` | `('phase', 2)` | 2.R5 | Rc3+ | Ka2 |
| `8/8/8/8/8/2R5/k7/2K5 w - - 6 4` | `('step', '2.R5', 1)` | 2.R5 step 1 | Rh3 | Ka1 |
| `8/8/8/8/8/7R/8/k1K5 w - - 8 5` | `('step', '2.R5', 2)` | 2.R5 step 2 | Ra3# | — |

On the first occurrence, 1.2 says “If the rook is off the edge, move it to any edge square that Black's king does not attack - Then after any Black move, continue with 1.1.” The selector allows `Rc8` or `Rh3`. The line uses `Rc8`, then makes a rank cage with `Rc2`. Rule 2.R5 says “Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise perform the [trap mate in rank play](instructions.md#trap-mate-in-rank-play-2r5).” Black's `3...Ka2` leaves no rank cage. On the second occurrence only the trap waiting move `Rh3` applies under “Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead.” Its reply sets the mate step, “After Black's reply, move the rook onto Black's king's file: mate.” This recurrence has different method memory at each occurrence and ends in the prescribed mate.

## Longest line reported by the checker

Start FEN `8/8/8/8/8/1k6/8/K1R5 w - - 0 1`, with initial memory `('phase', 0)`. This is the supplied UCI line with the selecting rule in braces. I replayed every recorded White move and rule and every Black reply. Each of the first 36 White moves required a reply and received it. The last move was the prescribed checkmate. The [per-start table](blind-result/per-start.tsv) records `L(s)=37` and `c1h1` as the permitted first move for this start.

```text
1. c1h1 {1.3} b3c3 2. h1b1 {1.1} c3d2 3. b1b8 {2.F2} d2c3 4. a1a2 {2.F6} c3c4
5. a2a3 {2.F6} c4c5 6. a3a4 {2.F6} c5c6 7. a4a5 {2.F6} c6d7 8. b8b1 {2.F2} d7c6
9. b1b2 {2.F7} c6c7 10. a5a6 {2.F6} c7d6 11. b2c2 {2.F1} d6d5 12. a6b5 {2.F6} d5d4
13. c2c8 {2.F7} d4d3 14. b5b4 {2.F6} d3e4 15. c8d8 {2.F1} e4e5 16. b4c4 {2.F6} e5e6
17. c4c5 {2.F6} e6f7 18. d8d1 {2.F2} f7e6 19. d1d2 {2.F7} e6e7 20. c5c6 {2.F6} e7f6
21. d2e2 {2.F1} f6f5 22. c6d5 {2.F6} f5f4 23. e2e8 {2.F7} f4f3 24. d5d4 {2.F6} f3g4
25. e8f8 {2.F1} g4g5 26. d4e4 {2.F6} g5g6 27. e4e5 {2.F6} g6h7 28. f8f1 {2.F2} h7g6
29. f1f2 {2.F7} g6g7 30. e5e6 {2.F6} g7h6 31. f2g2 {2.F1} h6h5 32. e6f5 {2.F6} h5h4
33. g2g8 {2.F7} h4h3 34. f5f4 {2.F6} h3h2 35. f4f3 {2.F6} h2h1 36. f3f2 {2.F6} h1h2
37. g8h8# {2.F4}
```

## What this result does not show

- The run evaluates the one reading implemented in `selector.py`. It does not evaluate minimizing over cage directions jointly in 1.1, using “mate” as a candidate filter, treating an undefined approach square as inapplicability, or treating a missing retained cage in phase two as ordinary inapplicability. The first-stage account distinguishes comparators that conflict with explicit wording from alternative interpretations of missing cases. [reading.md](reading.md)
- The checker follows the selector's returned entries. It does not independently translate the text to prove that the selector includes every permitted candidate, assigns every rule condition correctly, or records every phase transition faithfully. The guarantees about true rule conditions and completing a rule pass are tested to the extent that the selector exposes missing candidates, missing lookups, or an empty pass.
- The zero-gap result concerns reached board-and-memory pairs. The first-stage gap probes supplied intentionally different memory and fall outside those measured paths. The test scope also excludes starts with other endgame material, a nonzero halfmove clock, or Black to move.
- Neither the implementation nor the checker tests human ease of learning, recall, or execution. The usability account remains predictive. [usability.md](usability.md)
- I replayed the supplied longest line and reproduced the reported board recurrence. The aggregate counts, global maximum, and mean are the coordinator's measurements. I did not independently rerun the exhaustive analysis.
