# Measurement: KQK knight follow

Frozen first-stage selector. Every legal White-to-move king, queen, and black king placement with half-move clock 0, no castling rights, and no en-passant square is a start. The fullmove number is 1. Piece placement is the position; the clock and the move number do not create extra starts.

## Identity

- Started: 2026-11-18T12:22:28.485403+00:00
- Finished: 2026-11-18T12:27:53.921991+00:00
- Harness SHA-256 recorded before the run: `e472019de3021a495f672488b356a65c6e5dc6bb94673c3d46bb79a859cacd12`
- Harness SHA-256 recomputed at runtime: `e472019de3021a495f672488b356a65c6e5dc6bb94673c3d46bb79a859cacd12`
- instructions.md SHA-256: `6477cd7abe830a3485fe456ac93bbdfc8cccd51acfba321e988fe32c017d4d57`
- reading.md SHA-256: `54c24078e7b6f056863c9d4275c05117aedcfd8d7ef27747e6f34ca38de65567`
- kqk_knight_follow.py SHA-256: `0e41d7f99bab494e730ed56d7da27310821cca589006e1a26ef5d6c1551efcc0`
- python-chess 1.11.1

## How starts were counted

Geometry count (kings not adjacent, queen does not attack the black king, distinct squares): 144508.
`Board.is_valid()` count on the same triple loop: 144508.
The two counts match, and every geometry start passed `is_valid()` when the selector was called. Disagreements: 0.

## Controls

The harness controls passed before the domain run. They cover an authorized mate, a stalemate choice beside a mate, an unauthorized mate kept as chess success with a deep-red flag, a state cycle, a second board occurrence versus a third on White's turn across distinct method states, and the same pair on Black's turn. Fifty-move indexing was checked: White's 50th move is still short of a claim, and the 51st is not.

## Result

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) across all starts | 32 |
| Mean L(s), weighting each starting position once | 40921/2779 (14.725081) |
| Failure types and number of affected starts | none |
| DEEP RED instruction/continuation mismatches and affected starts | 0 starts; 0 White-move events |
| One-move claim violations, rules and affected starts | 0 positions; 0 starts |
| Instruction-gap results, rules and affected starts | 0 results; 0 starts |
| Exhaustive run and draw checks complete? | yes |

Successful cohort: 144508 starts, each mating on every permitted branch. Maximum L(s) in the cohort: 32. Mean L(s) in the cohort: 40921/2779 (14.725081). The cohort denominator is the number of starts whose every branch mates.

## Draw checks

Repetition uses the piece placement and the side to move, which is the python-chess transposition key when castling and en passant are empty. Method memory is not part of that key. A second occurrence does not end the line. A third occurrence, on White's turn or on Black's turn, is a claimable draw and fails that branch, including when the side to move could also play a mating move. The maximum number of times any one placement occurred on any permitted path is 2.

The half-move clock starts at 0 and increases on every move. No line captures before a queen loss, and a queen loss is its own failure. The clock before White's n-th move is 2*(n-1). A fifty-move claim is available when that clock is at least 100, so a branch that mates on or before White's 50th move is not a fifty-move draw, and a branch that has not mated by then is. Seventy-five-move and fivefold-repetition endings are implied by the fifty-move and threefold checks: both are stricter and neither can occur if those two do not. Every branch was included. The longest mating length in the successful cohort is 32 White moves.

## DEEP RED

A White move that ends the game fails this audit unless the rule that selected it authorizes termination. Rules 1.1 and 2.1 authorize termination only with the words "if this move produces mate, we are finished." Rule 4.2 says "This is mate." Every other rule says to continue after Black's reply.

No such White move occurred on any permitted branch. Checkmates that did occur were played by 1.1, 2.1, or 4.2, which authorize them. Stalemate, a non-mate under 4.2, and any other White-ended game were not observed.

Phase-exit sentences were compared with the position after Black's reply on every 1.1, 2.1, and phase-3 move that continues at 4.1. Checks: 1876264. Holds: 1741664. Doubtful or failed: 0.
No exit sentence failed and none was doubtful.

Hand note, written after the hashed run and not produced by it. The harness counts a check for every non-capturing Black reply after rules 1.1, 2.1, 3.1, 3.4, and 3.5. The frozen `_exit_note` returns a sentence for 1.1, for 2.1, and for 3.1, 3.4, or 3.5 when that move's continuation is rule 4.1. The 134600 checks with no sentence are 3.4 and 3.5 moves that continue at 3.1. Doubtful or failed stays 0. The counts were left as the hashed harness wrote them.

Queen loss would break "after any Black move, continue" because Black's reply ended the game. That pattern is a chess-outcome failure, not the White-move deep-red pattern. It was not observed.

## One-move claims

Claim tested: "An instruction marked (*) allows exactly one move when it applies." Rules marked (*): 3.1, 3.2, 3.3, 3.5, 4.1, 4.2. At every reached position where one of those rules supplied the move, the candidate count was recorded. Several candidates, or a gap from that rule, is a violation. Every candidate was still explored.

No reached position supplied zero moves or several moves under a starred rule.

## Instruction gaps

The selector returned no instruction-gap on any reached state. A direct call of rule 3.2 on `Q7/8/1k6/8/K7/8/8/8 w - - 0 1` still gaps, and a fresh scan of that start uses rule 1.1 instead. No permitted continuation from any start resumes at 3.2 in a position with no legal move. The sentence "a rule whose condition holds supplies at least one move" is therefore still false as a general claim, and it did not produce a missing move inside this tree.

## Longest line

Start `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`. L(s) = 32 White moves. Replay length 32. First start in enumeration order among those with this length.

```
1. Qh8 {rule 1.3; enter phase 1 (check its entry, then later phases)} Kd3 2. Qh2 {rule 1.1; continue at rule 1.1 (do not recheck the phase entry)} Ke3 3. Qg2 {rule 2.1; enter phase 2 (check its entry, then later phases)} Kf4 4. Qh3 {rule 3.5; enter phase 3 (check its entry, then later phases)} Ke5 5. Qf3 {rule 3.4; continue at rule 3.1 (do not recheck the phase entry)} Kd4 6. Qe2 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Kc3 7. Kb1 {rule 3.6; continue at rule 3.1 (do not recheck the phase entry)} Kd4 8. Qf3 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Ke5 9. Qg4 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Kf6 10. Qh5 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Ke7 11. Qf5 {rule 3.4; continue at rule 3.1 (do not recheck the phase entry)} Kd6 12. Qe4 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Kc5 13. Qd3 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Kb4 14. Qc2 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Ka3 15. Kc1 {rule 3.6; continue at rule 3.1 (do not recheck the phase entry)} Kb4 16. Qd3 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Kc5 17. Qe4 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Kd6 18. Qf5 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Ke7 19. Qg6 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Kd8 20. Qe6 {rule 3.4; continue at rule 3.1 (do not recheck the phase entry)} Kc7 21. Qd5 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Kc8 22. Qd6 {rule 3.4; continue at rule 3.1 (do not recheck the phase entry)} Kb7 23. Qc5 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Kb8 24. Qc6 {rule 3.4; continue at rule 3.1 (do not recheck the phase entry)} Ka7 25. Qb5 {rule 3.5; continue at rule 3.1 (do not recheck the phase entry)} Ka8 26. Kc2 {rule 4.1; continue at rule 4.1 (do not recheck the phase entry)} Ka7 27. Kc3 {rule 4.1; continue at rule 4.1 (do not recheck the phase entry)} Ka8 28. Kc4 {rule 4.1; continue at rule 4.1 (do not recheck the phase entry)} Ka7 29. Kc5 {rule 4.1; continue at rule 4.1 (do not recheck the phase entry)} Ka8 30. Kc6 {rule 4.1; continue at rule 4.1 (do not recheck the phase entry)} Ka7 31. Kc7 {rule 4.1; continue at rule 4.1 (do not recheck the phase entry)} Ka8 32. Qb7# {rule 4.2; continue at rule 4.1 (do not recheck the phase entry)} 1-0
```

Replay agreed with `select` at each White move and ended in checkmate. python-chess did not report a threefold or fifty-move claim on this line.

## What this does not confirm

The run confirms the chess outcomes of this frozen reading. It does not make the written guarantee true for a rule whose condition holds and whose move does not exist, and it does not repair the one-line lock-square wording on a 2×2 cage. Those remain instruction findings. They did not change a candidate inside the tree, because the 2×2 cage is illegal with White to move and the 3.2 gap is not a state the continuations reach.

No author result or author program was consulted.
