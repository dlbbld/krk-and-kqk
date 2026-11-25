# Measurement: KRK quarter-board

The table is the result of harness v2. Harness v1 was killed by the operating system and produced no summary. Its log is kept and is not this table.

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) across all starts | 36 |
| Mean L(s), weighting each starting position once | 4363236/175168 = 1090809/43792 = 24.908864632809646 |
| Failure types and number of affected starts | instruction-gap 0; stalemate 0; loss of the rook 0; illegal instructed move 0; mate-claim failed 0; non-terminating cycle 0; fifty-move claim 0; threefold-repetition claim 0; other terminal 0 |
| DEEP RED instruction/continuation mismatches and affected starts | none; 0 starts |
| One-move claim violations, rules and affected starts | none; 0 starts |
| Instruction-gap results, rules and affected starts | none; 0 starts |
| Exhaustive run and draw checks complete? | Yes, on harness v2. Repetition was checked on both turns. The fifty-move claim was checked. |

Failure counts may overlap. Here each is 0, and they are not added.

Every examined start is in the successful cohort. The cohort denominator is 175168 out of 175168. Its maximum is 36 and its mean is the same ratio.

Phase-exit mismatches, counted separately from chess failures and from DEEP RED: 0 starts. A phase-exit mismatch is a continuation that leaves its phase when the position after Black's reply is not that phase's stated exit.

The searched graph has 408308 nodes, of which 293456 are White decisions. The selector returned 44 distinct memory values.

## What was measured

The frozen selector is `krk_quarter.py`. The harness calls `select_white` and keeps every candidate. It does not apply the games' first-UCI presentation choice, and it does not apply a Black policy. Every legal Black reply is an edge. Method memory is part of the node, together with the side to move and the three squares.

A start succeeds when every permitted White choice and every legal Black reply ends in checkmate. L(s) is the longest such mating line in White moves, including the mating move. The mean is the average of those 175168 lengths. The sum of the lengths is 4363236.

Legal starts are White king, White rook, and Black king, White to move, half-move clock 0, no castling rights, and no en-passant square. Two counters walked every placement of the three pieces on distinct squares (249984 placements):

- Geometry: the kings are not adjacent (Chebyshev distance at least 2), and the rook does not attack the Black king unless the White king stands on that ray.
- python-chess 1.11.1: `Board.is_valid()` and `status() == STATUS_VALID` on the same placement.

Both counters returned 175168. Each found 0 positions that the other rejected. The run examined those 175168 positions.

## Draw checks

Both checks finished in the v2 run.

Repetition key: side to move, White king, White rook, Black king. Method memory, the half-move clock, and the move number are not part of the key. White-to-move nodes and Black-to-move nodes are both visits. A second visit is not a draw. A third visit of one key on one path, before that side moves, is a claimable threefold draw. Checkmate positions are terminals and are not nodes. A state-graph cycle, the same squares and the same memory, is non-termination; the harness also tags it as threefold and fifty-move. The v2 log records 15688 keys with at least three copies in the acyclic graph. None of those copies lie on one path in the order first, then second, then third. No start is a state-graph cycle. Threefold claims: 0 starts.

Fifty-move: the clock starts at 0. Capturing the rook ends the line as loss of the rook, so a line that continues never resets the clock. Before White's k-th move the clock is 2*(k-1). That is at least 100 when k is at least 51, which is White-node index 50. Black would face a clock of at least 100 only after that White position. Reaching index 50 is a fifty-move failure even if the move from there is checkmate. The longest mating line is 36 White moves, so no surviving line reaches index 50. Fifty-move claims: 0 starts.

## Longest line

One start whose longest permitted mating line has length 36. The FEN is the start. The PGN is one longest branch: at each Black turn it follows a reply that stays on a longest line. Other replies from the same positions are in the search, and every one of them also mates.

FEN: `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1`

Memory at the start: `mode=start`

PGN:

```text
1. Ra3 {1.4} Kd2 2. Ra1 {1.3} Kc3 3. Ra2 {2.2} Kb3 4. Ka1 {3.3} Kc4 5. Rb2 {3.1} Kd4 6. Ka2 {3.4} Kc3 7. Ka3 {3.3} Kd3 8. Kb3 {3.2/1} Ke4 9. Rc2 {3.2/2} Kd3 10. Kb2 {3.3} Ke4 11. Rc3 {3.1} Ke5 12. Kb3 {3.4} Kd4 13. Kb4 {3.3} Ke4 14. Kc4 {3.2/1} Kf5 15. Rd3 {3.2/2} Ke4 16. Kc3 {3.3} Kf5 17. Rd4 {3.1} Kf6 18. Kc4 {3.4} Ke5 19. Kc5 {3.3} Kf5 20. Kd5 {3.2/1} Kg6 21. Re4 {3.2/2} Kf5 22. Kd4 {3.3} Kg6 23. Re5 {3.1} Kg7 24. Kd5 {3.4} Kf6 25. Kd6 {3.3} Kg6 26. Ke6 {3.2/1} Kh7 27. Rf5 {3.2/2} Kg6 28. Ke5 {3.3} Kh7 29. Rf6 {3.1} Kh8 30. Ke6 {3.4} Kg7 31. Ke7 {3.3} Kh8 32. Rf7 {3.1} Kg8 33. Kf6 {4.R4} Kh8 34. Kg6 {4.R2} Kg8 35. Rf6 {5.R2/1} Kh8 36. Rf8# {5.R2/2}
```

| White move | Rule | UCI | Black reply |
| --- | --- | --- | --- |
| 1 | 1.4 | d3a3 | e1d2 |
| 2 | 1.3 | a3a1 | d2c3 |
| 3 | 2.2 | a1a2 | c3b3 |
| 4 | 3.3 | b1a1 | b3c4 |
| 5 | 3.1 | a2b2 | c4d4 |
| 6 | 3.4 | a1a2 | d4c3 |
| 7 | 3.3 | a2a3 | c3d3 |
| 8 | 3.2/1 | a3b3 | d3e4 |
| 9 | 3.2/2 | b2c2 | e4d3 |
| 10 | 3.3 | b3b2 | d3e4 |
| 11 | 3.1 | c2c3 | e4e5 |
| 12 | 3.4 | b2b3 | e5d4 |
| 13 | 3.3 | b3b4 | d4e4 |
| 14 | 3.2/1 | b4c4 | e4f5 |
| 15 | 3.2/2 | c3d3 | f5e4 |
| 16 | 3.3 | c4c3 | e4f5 |
| 17 | 3.1 | d3d4 | f5f6 |
| 18 | 3.4 | c3c4 | f6e5 |
| 19 | 3.3 | c4c5 | e5f5 |
| 20 | 3.2/1 | c5d5 | f5g6 |
| 21 | 3.2/2 | d4e4 | g6f5 |
| 22 | 3.3 | d5d4 | f5g6 |
| 23 | 3.1 | e4e5 | g6g7 |
| 24 | 3.4 | d4d5 | g7f6 |
| 25 | 3.3 | d5d6 | f6g6 |
| 26 | 3.2/1 | d6e6 | g6h7 |
| 27 | 3.2/2 | e5f5 | h7g6 |
| 28 | 3.3 | e6e5 | g6h7 |
| 29 | 3.1 | f5f6 | h7h8 |
| 30 | 3.4 | e5e6 | h8g7 |
| 31 | 3.3 | e6e7 | g7h8 |
| 32 | 3.1 | f6f7 | h8g8 |
| 33 | 4.R4 | e7f6 | g8h8 |
| 34 | 4.R2 | f6g6 | h8g8 |
| 35 | 5.R2/1 | f7f6 | g8h8 |
| 36 | 5.R2/2 | f6f8 | mate |

The quotations for those rules are on the `line` array in `measure-logs/v2/measurement-summary.json`. After the run, this line was replayed with `select_white`: each stored UCI was one of the selector's candidates, the stored rule matched, and the final position was checkmate.

The mating move is rule 5.R2/2, whose sentence says that the move is mate. That authorization is why the mate is not a DEEP RED continuation mismatch.

## Findings

DEEP RED is a White move that ends the game while the rule that selected it still requires a Black reply and a continuation, unless the instructions authorize termination on that rule. Authorized terminal rules in the frozen selector are A3, A-immediate, B3, B-immediate, 5.R1, 5.R2/2, 5.F1, and 5.F2/2. The search found no DEEP RED move.

A (*) rule that supplied the move was checked at every reached position. None of those positions produced zero moves or several moves.

The selector returned no instruction-gap on any reached position. No gap was replaced with a default move.

No reached branch lost the rook, stalemated, played an illegal selector move, failed a mate sentence, cycled, or drew by repetition or the fifty-move rule.

Under this implemented reading, the exhaustive search left no DEEP RED finding, no one-move violation, and no instruction-gap. The three alternate readings below were not run, so this result does not confirm those readings.

## Untested interpretations

`reading.md` leaves three readings open. The frozen selector implements one reading and returns an instruction-gap for the others. Those gaps did not arise on any position this search reached. The other readings were not coded and were not measured:

- King "onto" a line in 3.3, 3.4, and the last bullet of 4.R4 and 4.F4. Implemented reading: the named intersection, and only when it is a legal one-square king move; otherwise an instruction-gap. Untested reading: one step toward that line when the king does not arrive.
- Rule 2.3 when the rook shares neither rank nor file with the king. Implemented reading: instruction-gap at 2.3. Untested reading: the rule is inapplicable, so the failure has a different label.
- "The same quarter cage corner" and "the quarter cage's corner" when no cage exists. Implemented reading: instruction-gap, and the next rule is not tried. Untested reading: the condition is false, and a later rule applies.

## Identity

Input hashes, recorded before any harness was written and checked again before the v2 run:

```text
ed640189a0682ddbdabb0221e85f4185ef89e6502c014c2f76710376f297455a  instructions.md
bdab46cb9e8898f9359db18c8b01c8367c2fa9944589f0819e93d564e4fdee86  reading.md
f7fa2a5f53c6cfe8eb11c97b1bb0d6f2eaf1ece29d5461d80adb97ee0d616eac  krk_quarter.py
```

Harness v2 SHA-256, recorded before the v2 process started:

```text
b6243104c5df4be65e3fb2ebc2ece79ff9879ea0d78c7b8f4bdaee51b5067200  measure_krk.py
```

The same bytes are `measure-logs/v2/measure_krk_v2.py`. The current `measure_krk.py` is this v2 file.

Command, from this directory:

```text
python3 -u measure_krk.py --log measure-logs/v2/measurement-run.log --summary measure-logs/v2/measurement-summary.json
```

v2 start `2026-11-18T01:45:09Z`, end `2026-11-18T01:48:00Z`, exit status 0. The harness log lines use local time with no zone suffix; those stamps are one hour ahead of the UTC start and end. Controls and the adapter check ran inside this process before the domain count. They test the harness. The table above is the domain run.

Original v2 logs, left as the process wrote them:

- `measure-logs/v2/measurement-run.log`
- `measure-logs/v2/measurement-stdout.log`
- `measure-logs/v2/measurement-summary.json`
- `measure-logs/v2/run-started.txt`, `run-ended.txt`, `run-exit.txt`
- `measure-logs/v2/harness-v2.sha256`

Harness v1 SHA-256 `83fc2454a73ed02ff5d437574da336fb06af13e976b2f1c3229c7c007dc02ef2`, saved as `measure-logs/measure_krk_v1.py` and `measure-logs/harness-v1.sha256`. v1 started `2026-11-18T01:31:10Z` and was killed at `2026-11-18T01:36:21Z` with exit status 137. The graph had been built (293456 selector calls, 408308 nodes) and the chess-outcome walk had started the repetition pass. The process left no summary JSON. Exit 137 is a kill, so the process wrote no failure line of its own. The shell recorded the exit status after the kill. v1 logs:

- `measure-logs/measurement-run.log`
- `measure-logs/measurement-stdout.log`
- `measure-logs/run-started.txt`, `run-ended.txt`, `run-exit.txt`
- copies under `measure-logs/v1/`

v1's repetition pass stored a Python dictionary on every node and was the part that died. v2 uses the same selector search and the same chess-outcome walk, and it checks a third visit by ancestor search among the copies of one placement. The table is v2 only.
