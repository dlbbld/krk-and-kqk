# KQK quarter-board measurement

Result of harness version 2, SHA-256 `D7EEE7B0D93AC5603CECDAC9FAEF88B860099CB12908D4D64A91696C484DF475`. The frozen selector `kqk.py` and `reading.md` were not changed. python-chess was used only as a legality and move-set reference.

Command:

```
py -3 C:\temp\grok-kqk-quarter\measure_harness.py
```

| | |
| --- | --- |
| Start | 2026-10-21T12:03:29.799307+02:00 |
| End | 2026-10-21T12:08:24.730069+02:00 |
| Elapsed | 294.93 s |
| Exit status | 0 |
| Python | 3.12.10 |
| python-chess | 1.11.2 |
| Log | `measure-run.log` |
| Summary | `measure-summary.json` |

## Result

Every legal start was examined under every permitted White candidate and every legal Black reply. Method memory (original corner and continuation) is part of the node. One reading was measured: the frozen selector.

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) across all starts | 37 |
| Mean L(s), weighting each starting position once | 561101/36127 = 15.53134774545354 |
| Failure types and number of affected starts | no candidate 0; illegal instructed move 0; stalemate 0; queen loss 0; fifty-move draw 0; threefold repetition 0; non-terminating cycle 0; selector exception 0 |
| Exhaustive run and draw checks complete? | Yes |

L(s) is the longest permitted mating line from s, in White moves, including the mating move. The mean is the average of those 144508 lengths (sum 2244404). The same figures describe the universally successful cohort; its denominator is the full domain, 144508.

L(s) runs from 1 to 37. Counts, from the summary histogram: 1:472, 2:240, 3:896, 4:1996, 5:3552, 6:6672, 7:8432, 8:9332, 9:10576, 10:9032, 11:7888, 12:7184, 13:4140, 14:4832, 15:6184, 16:3344, 17:4168, 18:5728, 19:3796, 20:3712, 21:7164, 22:3568, 23:3648, 24:4144, 25:3204, 26:3864, 27:3324, 28:2232, 29:2688, 30:2232, 31:1512, 32:2128, 33:856, 34:928, 35:400, 36:296, 37:144. Those counts sum to 144508 and the weighted sum is 2244404.

## Domain

Distinct placements of one White king, one White queen, and one Black king: 64×63×62 = 249984. Half-move clock 0, no castling, no en passant, White to move.

Two independent counts of the legal starts agree:

| Counter | Legal White-to-move starts |
| --- | --- |
| Frozen selector (`kings not adjacent`, Black not in check) | 144508 |
| python-chess `Board.is_valid` | 144508 |

Disagreements: 0. Method-only: 0. Library-only: 0.

## What was searched

From each of the 144508 starts, with empty method memory, every `select` candidate was applied and every legal Black reply was followed. The resulting graph has 294072 White-to-move nodes (placement plus method memory), 640656 White candidate edges, and 2119184 Black replies. It is a DAG: a topological order contains every node, there are no self-loops, and every strongly connected component has size 1. Queen-loss edges: 0. Mate edges: 1128. Direct failures (empty candidate list, illegal candidate, stalemate, selector exception): none.

Rule tallies on candidate edges: A1 131720, B1 360968, B2 1032, B3 744, L1 3664, L2 4128, L3 12224, M1 12848, M2 72, R1 10504, R2 54216, R3 44912, R4 2352, Z1 784, Z2 440, Z3 16, Z4 32.

## Repetition

Repetition is the piece placement plus the side to move, on one line. Method memory is ignored for the count and is kept for the selector. Two visits on that line would be allowed. A third visit on that line would be a draw, and the start would fail.

In this DAG each node occurs once on a path. The same White placement can still recur under a different memory, and the same Black-to-move placement can recur on two different White moves. Both were measured as longest chains:

| Side | Placements examined for a chain of 3 or more | Longest chain on one path | Chains of length 3 or more |
| --- | --- | --- | --- |
| White to move | 44640 placements that occur with 3 or more memories | 1 | 0 |
| Black to move | 65672 placements emitted by 3 or more White nodes | 1 | 0 |

A path visits each (board, side) at most once, so a third visit does not occur. Sibling branches are different paths in that computation; their visits are not added together. The same rules were exercised on small synthetic graphs (controls below): a second visit can still mate, a third visit is a repetition draw, and two sibling lines that each visit a board twice both succeed.

## Fifty-move limit

The clock starts at 0. The graph has no capture except a queen loss, and there is no queen-loss edge, so the clock is the ply count. Checkmate ends the line on White's move. White's 50th move, taking the clock from 98 to 99, would still be a mate. After Black's 50th reply, clock 100, a fifty-move draw is available before White's 51st move.

The longest path in the DAG is 37 White moves, so no line reaches clock 98. Fifty-move draws on the domain: 0.

python-chess on the same boundary, observed and not used to choose method moves:

- Mate with the clock going 98 to 99 (`6Qk/5K2/8/8/8/8/8/8 b - - 99 50`) is checkmate, and `is_fifty_moves` is false.
- A non-mate White-to-move position at clock 100 can claim a fifty-move draw (`outcome` with `claim_draw=True`). Without the claim, `outcome` is absent.
- After a non-mating White move from clock 98 to 99, `can_claim_fifty_moves` is true, because the side to move has a move that would make the clock 100.

The harness follows the stated boundary: mate at clock 99 stands, and the draw is taken when the clock is already 100. The library's extra claim at clock 99 does not change this domain, because no line reaches clock 98. Controls with distinct boards confirmed L=50 on a mate at White's 50th move, and a fifty-move failure when a mate is waiting on White's 51st move.

## Mechanics cross-check

python-chess 1.11.2 compared sets. It did not select method moves. Disagreements retained: none (count 0).

| Check | Coverage | Mismatches |
| --- | --- | --- |
| White-to-move validity, all 249984 placements | 249984 | 0 |
| White legal-move sets on every legal start | 144508 | 0 |
| Black-to-move legal placements (kings not adjacent), full move sets | 223944 | 0 |
| Black in check on those placements | 79436 agreed | 0 |
| Checkmate on those placements | 364 agreed | 0 |
| Stalemate on those placements | 872 agreed | 0 |
| Queen-capture replies on those placements | 22176 agreed | 0 |
| Black-to-move placements invalid when the kings are not adjacent | 0 | 0 |

The measured graph uses 79500 distinct Black-to-move placements, all inside that scan, and 58048 candidate edges on which Black is in check. Stalemate and queen-capture positions were compared in the full Black-to-move scan. The method graph itself contains no stalemate edge and no queen-loss edge.

## Longest line

Among the 144 starts with L(s)=37, the line below is the one whose starting FEN is lexicographically smallest. The harness replayed it through `select`: each White move is the recorded candidate under the recorded rule, each Black reply is legal, and the final position is checkmate in both the selector and python-chess.

FEN: `1Q5K/8/8/2k5/8/8/8/8 w - - 0 1`

```
[Event "KQK quarter-board longest permitted line"]
[Site "measure_harness.py"]
[Date "2026.10.21"]
[White "Frozen method, longest branch"]
[Black "Legal reply on that branch"]
[Result "1-0"]
[SetUp "1"]
[FEN "1Q5K/8/8/2k5/8/8/8/8 w - - 0 1"]

1. Qa7+ {B1} Kc6 2. Kg8 {R3} Kb5 3. Kf8 {R3} Kc6 4. Ke8 {R3} Kb5 5. Kd8 {R3} Kc6 6. Kc8 {R3} Kb5 7. Kb8 {R4} Kb4 8. Qa6 {R2} Kc5 9. Ka7 {R3} Kb4 10. Kb7 {R4} Kb3 11. Qa5 {R2} Kc4 12. Ka6 {R3} Kb3 13. Kb6 {R4} Kb2 14. Qa4 {R2} Kc3 15. Kb5 {R3} Kb2 16. Ka5 {R4} Kc3 17. Qb4+ {R2} Kc2 18. Ka4 {R3} Kd3 19. Ka3 {R4} Ke3 20. Qc4 {R2} Kd2 21. Kb2 {R3} Ke3 22. Kb3 {R4} Kf3 23. Qd4 {R2} Ke2 24. Kc2 {R3} Kf3 25. Kc3 {R4} Kg3 26. Qe4 {R2} Kf2 27. Kd3 {R3} Kg3 28. Kd2 {R4} Kh2 29. Qe3 {R2} Kg2 30. Kd1 {R4} Kh2 31. Qf3 {R2} Kg1 32. Qe2 {R1} Kh1 33. Kd2 {M1} Kg1 34. Ke3 {M1} Kh1 35. Kf3 {M1} Kg1 36. Kg3 {M1} Kh1 37. Qg2# {M2} 1-0
```

The brace after each White move is the selecting rule. Final FEN after the mating move: `8/8/8/8/8/6K1/6Q1/7k b - - 73 37`.

## Controls

The controls call the harness draw engine on synthetic graphs. They are not the domain measurement. All passed on this run:

| Control | Result |
| --- | --- |
| Single mating move | success, L=1 |
| Mate beside queen loss | failure, queen loss |
| Mate beside stalemate | failure, stalemate |
| Empty candidate list | failure, no candidate |
| Illegal instructed move | failure, illegal move |
| Same White board, second visit, then mate | success, L=2 |
| Same White board, third visit, mate available on that node | failure, repetition |
| Same Black board twice, then mate | success, L=3 |
| Same Black board a third time | failure, repetition, recorded on Black's turn |
| Two sibling lines, each visiting one board twice | success, L=3 |
| Self-loop | failure, repetition, search returns |
| Cycle through three boards | failure, repetition |
| Mate on White move 50 | success, L=50 |
| Mate waiting on White move 51 | failure, fifty-move |
| Chain detector on a line of three and on siblings | lengths 3 and 2 |

## Harness versions

| Version | SHA-256 | What it produced |
| --- | --- | --- |
| 1 | `DDE95DDB2195A4982C5F46FEFF9C6CD72879266E193928286897C4C26D23F879` | `measure_harness-v1.py`, log `measure-run-v1.log`. Aborted in the queen-capture comparison (`Move.to_square`). No summary file. The table above is not taken from that log. |
| 2 | `D7EEE7B0D93AC5603CECDAC9FAEF88B860099CB12908D4D64A91696C484DF475` | This result. Log `measure-run.log`. Summary `measure-summary.json`. |

The version 2 hash was recorded before that process started and is repeated in the log.

## Frozen input hashes

| File | SHA-256 |
| --- | --- |
| `kqk.py` | `CE97AD5B379CF8304B9D819F7480D4A0FCAE35BE77F9CE3D0EF244B3C632CA50` |
| `reading.md` | `26EB4F725F5BFA7926D35A01D90A60FFB9212EAF8C18608E323C1B2499BF41DE` |
| `access.md` | `BD976F00638D367F4133E3C567F9710FEB0DF8472727B58C124D1DCE5F56C72A` |
| `instructions.md` | `9EB42A8F5CA5FC38DBDB97C0ACAA96969E827378086632F8D83CC7405797C52A` |
| `prompt.md` | `B816000008F675C9F5B50B014230DE885B3DB52EDFDE538C89DF2D4DA3B84D32` |
| `02-measure.md` | `CA4521A324C92F17269DA9CCC28DB05FBD4ABF045068B08B2B51EFADD9B11308` |
| `02-grok-mechanics.md` | `009F683A085F38F4AC25F755110226A9B4DF191277E340D9CD49A002B95F76B1` |
| `measure-summary.json` | `37CC5798D9022360E80A4D567243B4A963327565F2F99B37EB6EDA500B9D7F2A` |
| `measure-run.log` | `67CB55BFBB04FE1F86126D391877158246132095A51BD1B04622B9076439106B` |
| `measure-run-v1.log` | `09DB0F4AF64F370207A8BD07EF61531D4A768919DEF11F4FB7AE81F0DD0F9B92` |

## Untested interpretations

These were not given a separate selector or a separate measurement:

- Phase entry read so that a named phase is checked alone, and a failed entry stops instead of scanning later phases.
- Shrink-target distance counted only on squares the king could legally stand on.
- Final-cage confinement counted from squares Black can legally move to, including squares denied by the White king.

The `kqk.py` demo and self-check are not this measurement. This run was not compared with an author's implementation or with another reviewer's results.
