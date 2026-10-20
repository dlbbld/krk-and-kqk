# Measurement

This file records the exhaustive measurement of the frozen selector in `kqk_half_board.py`. The selector was not edited. The reading in `reading.md` was not reopened. `access.md` was not edited. No author result, author code, or author measurement was opened.

The domain result below is harness v2 only. The probe and harness v1 are earlier identities. They did not produce this table.

## Result

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) across all starts | 47 |
| Mean L(s), weighting each starting position once | 2782956/144508 |
| Failure types and number of affected starts | none |
| Exhaustive run and draw checks complete? | yes |

`L(s)` is the longest permitted mating line from start `s`, counted in White moves and including the mating move. The mean is the average of those per-start lengths. The sum of `L(s)` is 2782956. The fraction 2782956/144508 reduces by 4 to 695739/36127. A later rendering of the same fraction printed 19.258144877792233.

Every start succeeded, and the draw checks finished, so the all-start maximum and mean are defined. The cohort of starts on which every permitted continuation mates is the same set. Its denominator is 144508, its maximum is 47, and its mean numerator is 2782956.

`failure_counts` in the machine-readable summary is `{}`. Failure categories were allowed to overlap and were not added into a total. There is no failing line to show.

Supporting counts from the same run:

| Item | Value |
| --- | --- |
| Placements enumerated | 249984 |
| Geometric legal | 144508 |
| `Board.is_valid()` legal | 144508 |
| Unique graph nodes | 249544 |
| Selector calls | 249544 |
| Illegal instructed steps | 0 |
| Cyclic nodes | 0 |
| White-to-move threefold nodes | 0 |
| Black-to-move threefold nodes | 0 |
| Nodes in a repeated placement group | 244928 |
| White placement groups | 43504 |
| Black placement keys | 30796 |
| White moves allowed before a fifty-move claim | 50 |

## How a start was counted

A placement is one square for the White king, one different square for the White queen, and one remaining square for the Black king: `64 × 63 × 62 = 249984`. White is to move. The half-move clock is 0. Castling rights are empty. There is no en-passant square.

The harness counted a placement as legal when the kings are at least two squares apart in Chebyshev distance and the queen does not attack the Black king. The White king may block the queen's ray. That geometric count was 144508. `chess.Board.is_valid()` on the same placements was 144508. The two tests disagreed on 0 placements. The measured set is those 144508 positions.

Each node is a placement plus the method memory `(next_rule, direction, corner)`. A fresh start uses null memory. The harness called `select_moves` from `kqk_half_board.py` and kept every returned candidate. For each candidate it applied every legal Black reply. It did not prefer a short, convenient, or random White move. One failing branch fails the start.

## Draw checks

Both checks were completed on the full graph. The fifty-move limit did not cut off a required line: the longest successful line has 47 White moves, and the cyclic-node count is 0.

Repetition uses the chess position, not the method memory. The identity is the White king square, the White queen square, the Black king square, and the side to move. The half-move clock is not part of that identity. Castling and en passant stay empty. Continuing lines contain no captures, so the history is not reset by a capture. The same board under two method states is one chess position.

A second occurrence of a position on a line is allowed. A third occurrence on one ordered line is a claimable threefold draw, including when the three visits have different method memories. The order required is a visit that can reach a later visit of the same position, and that later visit can reach a third. Two sibling branches that each visit a placement once are not a triple. Checkmate and stalemate end the line before a draw claim. A queen-capture reply still counts as a Black-to-move visit and has no continuing child. Mate and stalemate are not Black-to-move visits.

The fifty-move clock starts at 0. With no non-queen capture on a continuing line, the clock equals the ply count. Mate on White's 50th move is a success: the clock becomes 99. The position before White's 51st move has clock 100 and is a fifty-move claim. Cyclic nodes are also marked as fifty-move failures, because an unclaimed loop can be continued until the clock is reached. This graph had no cyclic node.

Claim order is checkmate and stalemate, then a claimable draw. The harness counts a threefold when the line reaches the third occurrence. It does not fail White because some unused legal move would repeat the position.

The in-memory graph was not written to disk. The stdout log and `measure-summary.json` were saved. Rebuilding the graph requires running the v2 harness named below.

## Longest line

One start whose longest permitted line has `L(s) = 47` is:

`8/8/8/8/8/7Q/2k5/K7 w - - 0 1`

White king a1, White queen h3, Black king c2, White to move.

Each brace names the selecting rule, then the memory already in force when that move was chosen. `next`, `dir`, and `corner` are that incoming memory. The memory produced by the move is the brace on the next White move. Move 1 is a fresh start (`next=None`). On move 47 the incoming memory is `FF1` with direction `file`, and the move played is rule `FF5`.

The movetext below is the `featured_success.pgn` string from `measure-summary.json`, broken onto lines. The JSON holds the original single-line string.

```
[Event "KQK half-board measurement"]
[FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"]
[SetUp "1"]
[Result "1-0"]

1. Qh1 {B3 next=None dir=None corner=None} Kc3
2. Qb1 {B1 next=B1 dir=None corner=None} Kd2
3. Qb8 {S2->FF2 next=PHASE2 dir=None corner=None} Kc3
4. Ka2 {FF6 next=FF1 dir=file corner=None} Kc4
5. Ka3 {FF6 next=FF1 dir=file corner=None} Kc5
6. Ka4 {FF6 next=FF1 dir=file corner=None} Kc6
7. Ka5 {FF6 next=FF1 dir=file corner=None} Kd7
8. Qb1 {FF2 next=FF1 dir=file corner=None} Kc6
9. Qb2 {FF7 next=FF1 dir=file corner=None} Kc7
10. Ka6 {FF6 next=FF1 dir=file corner=None} Kc8
11. Ka7 {FF6 next=FF1 dir=file corner=None} Kc7
12. Qc2+ {FF5 next=FF1 dir=file corner=None} Kd6
13. Kb6 {FF6 next=FF6 dir=file corner=None} Kd5
14. Kb5 {FF6 next=FF1 dir=file corner=None} Kd4
15. Qc8 {FF7 next=FF1 dir=file corner=None} Kd3
16. Kb4 {FF6 next=FF1 dir=file corner=None} Kd2
17. Kb3 {FF6 next=FF1 dir=file corner=None} Kd1
18. Kb2 {FF6 next=FF1 dir=file corner=None} Kd2
19. Qd8+ {FF5 next=FF1 dir=file corner=None} Ke3
20. Kc3 {FF6 next=FF6 dir=file corner=None} Ke4
21. Kc4 {FF6 next=FF1 dir=file corner=None} Ke5
22. Qd1 {FF7 next=FF1 dir=file corner=None} Ke6
23. Kc5 {FF6 next=FF1 dir=file corner=None} Ke7
24. Kc6 {FF6 next=FF1 dir=file corner=None} Ke8
25. Kc7 {FF6 next=FF1 dir=file corner=None} Ke7
26. Qe1+ {FF5 next=FF1 dir=file corner=None} Kf6
27. Kd6 {FF6 next=FF6 dir=file corner=None} Kf5
28. Kd5 {FF6 next=FF1 dir=file corner=None} Kf4
29. Qe8 {FF7 next=FF1 dir=file corner=None} Kf3
30. Kd4 {FF6 next=FF1 dir=file corner=None} Kf2
31. Kd3 {FF6 next=FF1 dir=file corner=None} Kf1
32. Kd2 {FF6 next=FF1 dir=file corner=None} Kf2
33. Qf8+ {FF5 next=FF1 dir=file corner=None} Kg3
34. Ke3 {FF6 next=FF6 dir=file corner=None} Kg4
35. Ke4 {FF6 next=FF1 dir=file corner=None} Kg5
36. Qf1 {FF7 next=FF1 dir=file corner=None} Kg6
37. Ke5 {FF6 next=FF1 dir=file corner=None} Kg7
38. Ke6 {FF6 next=FF1 dir=file corner=None} Kg8
39. Ke7 {FF6 next=FF1 dir=file corner=None} Kg7
40. Qg1+ {FF5 next=FF1 dir=file corner=None} Kh6
41. Kf6 {FF6 next=FF6 dir=file corner=None} Kh5
42. Kf5 {FF6 next=FF1 dir=file corner=None} Kh4
43. Qg8 {FF7 next=FF1 dir=file corner=None} Kh3
44. Kf4 {FF6 next=FF1 dir=file corner=None} Kh2
45. Kf3 {FF6 next=FF1 dir=file corner=None} Kh1
46. Kf2 {FF6 next=FF1 dir=file corner=None} Kh2
47. Qh8# {FF5 next=FF1 dir=file corner=None} 1-0
```

After the official run, this saved PGN was replayed with python-chess. The replay reported 47 White moves, checkmate, no threefold repetition on the line, no fifty-move claim, and a final half-move clock of 93. That replay is a check of this one line. It is not a second domain measurement.

The summary does not say how many other starts also have `L(s) = 47`.

## Frozen inputs

SHA-256, recorded before the v2 run and rechecked after it. The four files were unchanged.

| File | SHA-256 |
| --- | --- |
| `C:\temp\kqk-half-review-2026-10-20\01-initial\instructions.md` | `CB19B37FDD5F0107DBE82A612ED31773E0A9101F476C49A752410C42CA60B93B` |
| `C:\temp\grok-kqk-half-board\reading.md` | `4202940B9831DE987C115E59434E9AE350B89D62370E91927ACEFFD7E6DAF025` |
| `C:\temp\grok-kqk-half-board\kqk_half_board.py` | `C77129A7E317573827ECEA71D06B94CE9DBB817FEACAF57030B06CFAF668BC1B` |
| `C:\temp\grok-kqk-half-board\access.md` | `CFC00F4952C2851BC32759D4853C0F21771832922AA79C9A2D0A9B734B64AE2D` |

`prompt.md` was hashed with the same pre-measurement command and was not an input the measurement task required: `B56C63474AE9B9F5B711CB11FE4D9EC9835A048A4C20BAAEA8F902A3DF911178`.

## Harness v2, the run that produced the table

Identity, written before `python` started, in `measure-harness-identity-v2.txt`:

`2026-10-20 23:53:35 v2 SHA-256 39BB6AF6BA61621F6E576DEFD72D4B851A98B5DBBEDCC4FA8D1758294902DAB3  C:\temp\grok-kqk-half-board\measure_kqk.py`

That file is still the current `measure_kqk.py`. Working directory: `C:\temp\grok-kqk-half-board`.

```powershell
$stamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$hash = (Get-FileHash -Algorithm SHA256 "C:\temp\grok-kqk-half-board\measure_kqk.py").Hash
"$stamp v2 SHA-256 $hash  C:\temp\grok-kqk-half-board\measure_kqk.py" | Set-Content -Encoding utf8 "C:\temp\grok-kqk-half-board\measure-harness-identity-v2.txt"
Get-Content "C:\temp\grok-kqk-half-board\measure-harness-identity-v2.txt"
python -u measure_kqk.py *> "C:\temp\grok-kqk-half-board\measure-log-v2.txt"
"exit $LASTEXITCODE"
```

| Item | Value |
| --- | --- |
| Program start | 2026-10-20 23:53:36 |
| Controls | 2026-10-20 23:53:36, all PASS |
| Build | 2026-10-20 23:53:39 to 23:55:09 |
| Analysis | 2026-10-20 23:55:09 to 23:55:34 |
| Program end | 2026-10-20 23:55:34 |
| Shell exit | 0 |
| Stdout log | `C:\temp\grok-kqk-half-board\measure-log-v2.txt` |
| Shell transcript | `C:\Users\danie\.grok\sessions\C%3A%5Ctemp%5Cgrok-kqk-half-board\01a15af0-a614-7303-93fa-c1b161740bb3\terminal\call-60049c98-3879-43e1-b0d7-2cf7dc5317b6-58.log` |
| Summary | `C:\temp\grok-kqk-half-board\measure-summary.json` |

The shell transcript contains the identity line and `exit 0`. The program's own stdout is `measure-log-v2.txt`, because the command redirected it. That log is the original run log.

A control-only import, `python -c "from measure_kqk import run_controls; run_controls()"`, was run at 23:53:30 on these same bytes, before the identity line was written. It passed. It is not the measurement.

The same v2 process ran these harness controls before building the domain graph. Each one passed. They exercise the harness on synthetic graphs. They are not method positions, and they do not stand in for the 144508-start result.

- Mate in 1 succeeds, length 1.
- A choice that loses the queen fails as `queen_loss`.
- A stalemate choice fails as `stalemate`.
- A cycle is flagged `cycle`, `threefold`, and `fifty_move`.
- A second White occurrence is allowed, length 2.
- A third White occurrence, under distinct method states, fails as `threefold`.
- Sibling branches that repeat a placement are allowed, length 2.
- A second Black occurrence is allowed, length 2.
- A third Black occurrence fails as `threefold`.
- Fifty quiet White moves and then mate has length 50 and succeeds.
- A mating 51st White move fails as `fifty_move`.
- A node with no instructed move fails as `no_move`.

Machine: Windows, PowerShell 7, Python 3.12.10, python-chess 1.11.2, AMD Ryzen 5 7535U, 6 cores / 12 threads, 16 GB RAM. Numpy 2.5.1 was installed and was not imported. The harness imports `select_moves` and `Memory`. It uses python-chess for board legality, legal replies, and the draw predicates described above.

## Other identities, preserved and not the table

### Probe

`measure_probe.py`, SHA-256 `4EED6F5A76B042A9D744FE7A6FBB6F9E1B2DFD8174FC08497B4AE891AEF2BE8A`, hashed before it ran. Log: `probe-log.txt`. Terminal: `call-95ad1eb3-5d38-4d25-b6f5-ce574d33a05c-26.log`. Start 2026-10-20 23:20:57, end 23:21:46. It confirmed the 144508 legal count and sampled fresh-start rules and truncated trees. It did not explore every continuation to mate.

### Harness v1

Identity, written before that `python` started, in `measure-harness-identity-v1.txt` and in `measure-harness-identity.txt`:

`2026-10-20 23:48:38 SHA-256 80C9AD29A2C02DE64B025B9E405DB7310455B0B90BDCFF3F45A8764CF7BD3508  C:\temp\grok-kqk-half-board\measure_kqk.py`

The source at that hash is preserved as `measure_kqk_v1.py`. The original stdout is `measure-log.txt`, copied to `measure-log-v1.txt`. Terminal: `call-08b74594-9bc4-4529-8452-e8b4aa9576e3-46.log`, which ends `exit 1`.

v1 passed the same control list, built 249544 nodes with 0 illegal steps, and then raised `RuntimeError: repetition bitset is too wide: 244928 nodes`. It wrote no summary JSON and no success count, failure count, maximum, or mean. Those domain figures do not exist for v1.

v2 replaced the single bitset with chunked 8192-bit floods over whole placement groups. That change is inside the hashed v2 file. The operator form that detects a reached bit is parenthesized, `((bits >> bit) & 1) == 0`, in the hashed v2 source.

## Untested claims and the single interpretation

- One reading was measured: the reading already written in `reading.md`, including its three wording resolutions. The king-approach square is used only when a knight move from Black hits the neighboring line. FR1 and FF1 keep every unattacked queen move of strictly minimum depth, and the queen may change file or rank. Scanned Z6 moves only from a cage lock; an explicit Z6 continuation still tries the mating square; a king already on the support is the zero-move redirect `Z5->Z6`. The other readings named in `reading.md` were not run.
- The harness does not contain a second implementation of the rules. SAN in the featured PGN comes from the selector's python-chess calls. The post-run replay checked that this one PGN is legal, mates, and makes no draw claim.
- The selector itself has no fifty-move filter and no stalemate filter. Those checks belong to this harness.
- This record does not certify that the implementation session was isolated from the author's work. No comparison with the author's results has been made.
- The official graph object was discarded when the v2 process exited.
