# Measurement of the R3-to-R2 restoration selector

This is an exhaustive measurement of one separately named selector. It is not a proof from inspection. It does not replace the frozen measurement in `measurement.md` and `measure_result.json`. The author's code and aggregate results were not consulted. No further playing condition or fallback was added to obtain a success.

The selector is `krk_quarter_r3r2.py`. The harness is `measure_krk_r3r2.py`. The run is `python measure_krk_r3r2.py --explore` from `C:\temp\grok-krk-quarter`, on Python 3.12.10 with python-chess 1.11.2. Legality, checkmate, stalemate, and Black's legal replies come from python-chess. Move choice comes only from this selector's `resolve`.

## What changed, and why

The missed restoration came from the reading of "the cage was lost," and the frozen code follows that reading. It is not a slip against the reading.

The temporal reference originally assumed is the position after White's previous move and before Black replies. `had_cage` stores whether a cage existed then. R2 applies only when that flag is set and the current position has no cage, which is the case of Black breaking a cage White left standing.

R3 says to continue with R2. Its king step stands on a shrink square inside the rectangle, so the cage that existed before the step is gone after the step. The frozen `stamp_after` records the post-move cage, stores `had_cage` false, and R2 then returns nothing. The next turn falls through and can play R3 again. On the published witness, after 1. Kc4 Kb1 2. Kb3 Ka1, the position is `8/8/8/8/8/1KR5/8/k7` with memory continue R2 and `had_cage` false, and the frozen selector plays R3 Kc2.

Wording that would have made the intended restoration clear: the cage was lost relative to the position before the king stepped onto the shrink target, and "continue with R2" applies when White's own move removed that cage.

The separate selector changes only that memory. If a cage existed before the R3 move, the stored continuation still says continue with R2, and `had_cage` is true so R2 can restore the cage after Black replies. If no cage existed before the step, the flag stays as the post-move position left it. R2 still returns nothing when a cage is present on the next turn. No other rule, tie, or reading was changed. The flag is not set on every position.

The frozen selector's self-check position with no cage still stores `had_cage` false. On the witness, the new selector's only candidate is R2 Rc2, and that move rebuilds a cage. One black continuation from the published start, taking Kb1 and then Ka1, is 1. Kc4 {R5} Kb1 2. Kb3 {R3} Ka1 3. Rc2 {R2} Kb1 4. Rc3 {MR2} Ka1 5. Rc1#. Move 1 also ties with Kd3. That line is one branch. The counts below are the exhaustive result.

## Hashes recorded before the run

These digests were taken after the selector and harness were finished and before `--explore`. The harness checked them at the start and stopped on a mismatch. `r3r2_hashes_before.md` is the same list.

| File | SHA-256 |
| --- | --- |
| `instructions.md` | `EC7DEBE53851C4613ED3592B943A5A124353EE20F78EC40A8247CC1782497C84` |
| `prompt.md` | `A3570FB62EA6F8A2B273ACC24AAA398A9E43A3846E1894F324F9A836B339C54B` |
| `reading.md` | `ADF668265F507C13F58F9CE9706F1982986466FCB3402C2CE5D6B94390B997AA` |
| `krk_quarter.py` | `E04D0A779F502ADBED769D52695DD179FF7C9A785817E2DC0324822CF523FB4B` |
| `krk_quarter_r3r2.py` | `4E11B3FB8ED194B7197F16D4DDE73DA7E3D5294EF8E1BB337E7B0BEE5C31CC7A` |
| `measure_krk.py` | `BCA5DCF8610D271DE07C9965C39A78E74B673918CBFA2F6070CB8BEAF1C60794` |
| `measurement.md` | `5ACDA5239CD4A558C9D15294DF4F410587FA0A6D0CA895CFAF899595D4999831` |
| `measure_result.json` | `017669E0E579383845A2974E84F91FF753B279F65682DF436F99F67144E0D970` |
| `access.md` | `5F85BB681DC97A593DA56A869575B659E0BF0A0FB82277A8DA00246A81783AC9` |
| `measure_progress.log` | `6001EFCEC83FCBFDE14F12F9604A06C665C8CCFCB589AA1E5EC9003B0BD30D5C` |
| `measure_stdout.log` | `797D0E540E1672A53A4A59FB8E1F1C4A32A00754B7BE25A51BF4A6FCD827D1AB` |
| `02-measure.md` | `A7376FE71BA490D4C806EA12F95E5E8AA978C803E92AB2536FE3D32A2E2E6D1C` |
| `grok-restoration-feedback.md` | `3E408F1C14BF3C1471419E60BC707A4CB3D0D0174A29D91A0550BB39431C41EA` |

Harness SHA-256 at the start of the run: `CA3C7B0C5CE30E7FD86F79C4FF1840B5311A911A07797358D88CA0396587FD91`. The result file records the same harness digest.

## How many starts

The start set is the same as the frozen measurement. White to move, exactly the white king, the white rook, and the black king, half-move clock 0, no castling rights, and no en-passant square.

Distinct placements: 64 × 63 × 62 = 249984.

Kings one square apart: 4×3 + 24×5 + 36×8 = 420 pairs, times 62 rook squares = 26040.

Rook checks the black king while the kings are apart: 48776.

Legal starts: 249984 − 26040 − 48776 = 175168.

python-chess `Board.status()` on the same 249984 placements returned status 0 for 175168, `STATUS_OPPOSITE_CHECK` for 74816, and no other status. 26040 + 48776 = 74816. The two counts agree.

## What was searched

Every one of the 175168 starts was expanded. The remembered state is mode, phase, rule, mate budget, whether a cage is treated as lost for R2, and the frozen final targets. Every tied white candidate was played. Every legal black reply was played. A branch that mates is not allowed to hide a branch that does not.

The graph has 298176 nodes and 3433680 edges. Expansion took 638.910 seconds, of which the mating task was 6116 calls and 456.016 seconds. Analysis took 1198.803 seconds. The result file is `measure_r3r2_result.json`. The logs are `measure_r3r2_progress.log` and `measure_r3r2_stdout.log`.

## Draw checks

Repetition was checked, on both turns. The identity is the three piece squares and the side to move. The method state is not part of that identity. The half-move clock is not part of it either.

No reachable cycle was found. The repetition pass over white-to-move and black-to-move placements marked no further starts. The fifty-move limit was checked. No measured branch both captures and continues. The longest line has 36 white moves, so its mating move is played at clock 70, before a fifty-move claim.

The mating task depends on the clock only from clock 96 upward. No mating-task node is first required at clock 96 or 98. A sample of 30 mating-task nodes matched at clock 0 and clock 94. The clock audit is consistent. `finite_max_arrival` is 35 and `nodes_downstream_of_a_cycle` is 0. With no reachable cycle, 35 is the longest path to a node, counted in white moves already played. L counts the mating move as well, so the maximum L of 36 agrees with that arrival. The children-first length is the length used below.

Both required draw checks were completed. The run is exhaustive. The process exited 0.

## Result

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) across all starts | 36 |
| Mean L(s), weighting each starting position once | 546451/21896 = 24.956658750456704… |
| Failure types and number of affected starts | missing move 0; illegal move 0; stalemate 0; rook lost 0; repetition 0; fifty-move draw 0; non-terminating play 0; selector error 0; white checkmated 0 |
| Exhaustive run and draw checks complete? | yes |

The sum of L(s) is 4371608. 4371608 / 175168 = 546451/21896. The minimum L(s) is 2.

Every start is in the successful set, so the all-start maximum and mean are defined. The cohort of universally successful starts is the same 175168 positions, with the same maximum, sum, mean, and minimum. There is no smaller cohort to report.

The frozen measurement remains 8840 successes and 166328 looping starts, with its all-start maximum and mean undefined. Those figures are not revised here.

## Longest line

This is a line of length 36, the maximum. Among lines of that length, the harness keeps the lexicographically smallest (rule, white move, black move) at each tie. The harness replayed it through `resolve` before writing the result. The last move is checkmate.

`8/8/8/8/8/3R4/8/1K2k3 w - - 0 1`

White king b1, white rook d3, black king e1.

```
1. Ra3 {C4} Kd2
2. Ra1 {C3} Kc3
3. Ra2 {B2} Kb3
4. Ka1 {R4} Kb4
5. Kb2 {R3} Kb5
6. Ra3 {R2} Kb4
7. Ka2 {R4} Kb5
8. Kb3 {R3} Kb6
9. Ra4 {R2} Kb5
10. Ka3 {R4} Kb6
11. Kb4 {R3} Kb7
12. Ra5 {R2} Kb6
13. Ka4 {R4} Kb7
14. Kb5 {R3} Kb8
15. Ra6 {R2} Kb7
16. Ka5 {R4} Kc7
17. Rb6 {R1} Kc8
18. Ka6 {R5} Kc7
19. Ka7 {R4} Kd7
20. Kb7 {R3} Kd8
21. Rc6 {R2} Kd7
22. Kb6 {R4} Ke7
23. Kc7 {R3} Ke8
24. Rd6 {R2} Ke7
25. Kc6 {R4} Kf7
26. Kd7 {R3} Kf8
27. Re6 {R2} Kf7
28. Kd6 {R4} Kg7
29. Ke7 {R3} Kg8
30. Rf6 {R2} Kg7
31. Ke6 {R4} Kh8
32. Rf7 {R1} Kg8
33. Kf6 {FR4} Kh8
34. Kg6 {FR2} Kg8
35. Rf6 {MR2} Kh8
36. Rf8# {MR1}
```

## Final-target arrival, kept separate

The earlier claim used White Kb3, Rd2, Black Ka1 with targets already fixed and play continued at FR1. That placement is not connected: the king and rook are two squares apart. Targets are fixed only when the king and rook are connected in a rank or file cage, so that position is not one in which this method fixes targets. It was not patched.

A complete line of the frozen selector `krk_quarter.py` does reach the same kind of gap. The search is `fr_arrival_search.py`. It skipped fresh starts in which Q1, Q2, or Q3 already starts the mating task, then explored permitted moves of the frozen selector until the witness below. The line was replayed through that selector's `resolve`.

Start: `8/8/8/8/8/5k2/2KR4/8 w - - 0 1` (White Kc2, Rd2, Black Kf3).

```
1. Kd3 {R3} Kg3
2. Ke2 {R3} Kh2
3. Ke1 {R5} Kg1
4. Kd1 {R3} Kf1
5. Kc1 {R5} Kg1
6. Kd1 {R3} Kh1
7. Ke2 {R3} Kh2
8. Ke1 {R5} Kh3
9. Rf2 {R1} Kh4
10. Kf1 {R5} Kg5
11. Kg2 {R3} Kg6
12. Kf3 {R3} Kf5
13. Kg3 {R5} Ke4
14. Rf3 {R1} Kd4
15. Kf4 {R3} Kc4
16. Ke3 {R3} Kc3
17. Ke2 {R5} Kc2
18. Kf2 {R3} Kd2
19. Kg2 {R5} Ke2
20. Kg3 {R4} Ke1
21. Rf2 {R1} Kd1
```

After 21…Kd1 the position is White Kg3, Rf2, Black Kd1. Targets are already fixed as the h1 rank cage: rook f2, king g3, edges g1 and h1. The king is already on g3 and the rook is already on f2. Black is on d1, so the final cage does not exist. The stored mode is proceed to phase 4. FR1, FR2, and FR3 have no move. FR2 requires a move onto g3, and the king already stands there. FR4 plays Kf3 and Kg2, both leaving g3.

The restoration selector does not play this line. At White's second move it selects R2 Re2, not R3 Ke2, because the first R3 step now remembers the lost cage. FR1 through FR4 were not changed. This measurement did not add a patch for the king already standing on the final king square. The exhaustive count above already includes every permitted continuation of the restoration selector, and none of those starts failed.

## Untested interpretations

The restoration comparison kept the frozen reading's other choices. These alternatives were not implemented and were not measured:

- R4's destination read as the other shrink target, rather than every other king square that guards the rook and stands at distance one from the attacked shrink target.
- R4 without the requirement that the king already guards the rook.
- A 2×2 corner block treated as a file cage. The program treats it as a rank cage and sets `ambiguous_both`.
- Crossing read so that landing on Black's rank or file is allowed, and only a destination strictly beyond the line counts as crossing.
- R2 restricted to restoring the lost corner, rather than any cage.
