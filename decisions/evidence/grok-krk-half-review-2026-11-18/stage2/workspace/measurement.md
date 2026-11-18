# Measurement of the frozen KRK half-board method

Date of the run: 2026-11-18. The selector in `krk_half.py` was not modified. No author implementation, author measurement, or other published account of this method was consulted. This file is the stage-two result. It is not a comparison with anyone else's figures.

The process exit status is 0. In this harness, exit 0 means the measurement finished, including the case where the method fails some starts. The outcome below is that every examined start mates on every permitted branch.

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175168 |
| Starts that mate under every choice and reply | 175168 |
| Maximum L(s) across all starts | 37 |
| Mean L(s), weighting each starting position once | 3178180/175168 = 18.143610705151627 |
| Failure types and number of affected starts | none. Instruction-gap 0, stalemate 0, rook-loss 0, fifty-move 0, threefold 0, illegal-move 0 |
| DEEP RED instruction/continuation mismatches and affected starts | none. 0 positions, 0 starts |
| One-move claim violations, rules and affected starts | none. 0 positions, 0 starts |
| Instruction-gap results, rules and affected starts | none. 0 positions, 0 starts |
| Exhaustive run and draw checks complete? | yes |

L(s) is the longest permitted mating line from s, in White moves, including the mating move. The mean is the average of those 175168 lengths. Their sum is 3178180. Because every start succeeded and the run finished, the all-start maximum and mean are defined. The universally successful cohort is the same set: denominator 175168 out of 175168 examined, maximum 37, mean 18.143610705151627. Failure categories may overlap; here each category is empty, so there is nothing to add.

Chess-outcome success and the instruction audit are separate. Both are clean on this run. No permitted branch ended in a missing move, an illegal move, stalemate, loss of the rook, a fifty-move claim, a threefold claim, or non-terminating play. No reached position produced a deep-red continuation mismatch, a starred rule with no move or with several moves, a false mate claim, or a false check claim. Nothing in those audits remains unresolved for the positions this frozen reading actually reached.

## Identity of the run

Pre-run record: `measurement_identity.txt`, written at 2026-11-18T20:53:56.089660+00:00, before the domain command. The log printed the same digests at start.

| File | SHA-256 |
| --- | --- |
| instructions.md | ad2435234a86941dcfcc58b4160db9dd2f47e8d3c9bdc2cf35f29d58f66385b3 |
| reading.md | 8a0acbe29446d5f2205d3b7afd44c3715d3d56087fe9f83ee6dad87e0da714eb |
| krk_half.py | 72fd5b6adf9cb41338223d5da71b90c89b47d40d3bcaad80e281684d15c450d4 |
| measure_krk.py | 4f1240014955c4aba56c7943870b6235412d975e6644c888c62b896e7d5b311b |

Command:

```text
PYTHONPATH=/Users/reviewer/gate-2026-11-18/grok/krk-half python3 -u /Users/reviewer/gate-2026-11-18/grok/krk-half/measure_krk.py full
```

- Start: 2026-11-18T20:54:07.230921+00:00
- End: 2026-11-18T20:55:00.880972+00:00
- Elapsed: 53.650 seconds
- Exit status: 0
- Python 3.12.8
- python-chess 1.11.1 at `/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages/chess/__init__.py`
- Original progress log: `measurement_run.log` (53 lines, written by the run, not reconstructed)
- Machine-readable summary: `measurement_summary.json`
- Findings stream: `measurement_findings.jsonl` (empty, 0 lines, because the run recorded no gap, deep-red, star, false-mate, false-check, or chess-failure witness)

An earlier draft of `measure_krk.py` crashed in the repetition control before any harness hash was recorded. It produced no domain result and was not given a versioned hash. The draft was corrected, controls and smoke were run on the corrected file, the hash above was recorded, and the domain command used that file. The log digest matches the pre-run digest. There is no earlier hashed harness result to preserve.

## Legal starts

A start is a placement of White's king, White's rook, and Black's king, White to move, half-move clock 0, no castling rights, and no en-passant square. The count was derived in the harness and agrees with the earlier independent count.

- Distinct piece placements: 64×63×62 = 249984.
- Ordered adjacent king pairs, rook still free on one of the other 62 squares: corners 4×3, non-corner edges 24×5, center 36×8, so 12+120+288 = 420 pairs, and 420×62 = 26040 placements. These are illegal because the kings touch.
- Placements in which the kings do not touch and Black is in check from the rook: 48776. python-chess `is_valid` rejects all of them. The harness predicate and the library disagreed on none of these, and the library rejected no non-adjacent placement in which Black was not in check (`library_rejected_nonadjacent` = 0).
- Legal White-to-move starts: 249984 − 26040 − 48776 = 175168.

All 175168 were examined. No start was sampled, skipped, or replaced by a shorter line.

## What was searched

From every start the harness called the frozen `select` and explored every returned candidate, including tied moves and both half-cage directions. It then explored every legal Black reply. Method memory (mode, phase, direction) is part of the state. The board-repetition key is not: the same piece placement and side to move count once, even when the memory label differs.

A hard instruction-gap from `select` stops that branch. It is not replaced by a default move. An optional gap, which the selector can return for one cage direction while the other direction still has moves, is also an instruction-gap failure of the start. The other direction is still explored. That is stricter than the stage-one player, which reported the optional gap and continued with the direction that had a move. No optional gap occurred in this run, so the stricter classification was not exercised on a real method position.

Starred rules are not reduced to one move. Several moves from one starred rule are all explored. Phase-one rules 1.1–1.4 are not marked starred in the frozen program, so a tie among them is not a one-move violation. The longest line's first position is such a tie: `1.2` allows both `a3a8` and `a3h3`. Both were searched. The reported line is one line of length 37, and L(s) for that start is 37, so no permitted line from it is longer.

Draw checks:

- Repetition uses the piece placement and the side to move, on both White-to-move nodes and Black-to-move nodes. A second occurrence is not a draw; the search continues. A third occurrence is a possible draw and fails that branch. The check does not treat a cycle of distinct boards, or a cycle of method memory alone, as a repetition. During the domain run there were 307 second occurrences and 0 third occurrences.
- The fifty-move check starts from clock 0. No capture occurs on a mating line except a rook capture, which is a rook-loss failure and ends the branch. A White node entered with 50 White moves already played is a fifty-move failure before the move. Mate on White's 50th move, entered with 49 White moves already played, would still be a mate. No searched node reached 50 White moves. The longest mating line is 37 White moves. On that line the mating position has half-move clock 73 (37 White moves and 36 Black replies, no capture), which is short of a fifty-move claim.
- Non-terminating play did not occur. Every branch ended in mate by White move 37, and the repetition and fifty-move checks were active on every node. No watchdog fired. The run is complete.

Runtime of that search: 313336 selector calls, 3338766 White nodes visited, 2534814 memo hits, 802601 memo entries. Memo reuse is limited to a first visit on a path that has not already repeated a board, so a stored success is not a success that depended on ignoring a repeated board.

## DEEP RED

The audit was applied to every permitted White move on every branch. If the rule requires a Black reply and a continuation, and the White move ends the game, the position is a deep-red finding even when the move is checkmate, unless that rule's own text authorizes termination. A mate claim in the phase-exit wording does not authorize a rule whose move text still demands a reply. Checkmate on an authorized rule is chess success and is not deep red. An unauthorized checkmate would be chess success and a deep-red finding. A stalemate that still demands a reply would be both a chess failure and a deep-red finding.

No such position occurred. Affected starts: 0. Distinct positions: 0.

False mate claims and false check claims were counted separately from strict deep red. Both are 0 starts and 0 positions. They do not sit unresolved beside the mating figures.

## One-move claims

The audited sentence, from `instructions.md`, is: "An instruction marked (*) allows exactly one move when it applies. This applies to positions reached by following the method and adds no check for the player."

At every reached position, each starred rule that supplied the move was counted. Supplying no legal move, or supplying several, would be a violation, and every supplied move would still be explored. A pair of different rules, such as one `2.R1` move and one `2.F1` move in the two cage directions, is not a violation. No starred rule supplied zero moves or several moves. Affected starts: 0. Distinct positions: 0.

## Instruction gaps

Every labelled gap returned by the frozen selector, including a starred gap and an optional direction gap, would be a missing-move failure with its rule and a witness line. None were returned. Affected starts: 0.

## Longest line

One start of length 37 is `8/8/8/8/8/R7/2k5/K7 w - - 0 1` (White king a1, rook a3, Black king c2). After the run, the line was replayed with `python-chess` and with `krk_half.select`. Each recorded White move is a candidate of the recorded rule in the recorded memory, each Black move is legal, and the final position is checkmate: `1k4R1/8/1K6/8/8/8/8/8 b - - 73 37`. The mating move is `2.R4`, whose text authorizes mate on the 8th rank; the selector marks that move as ending the game. The brace after each White move is the selecting rule.

```text
[Event "KRK half-board measurement"]
[Site "local"]
[FEN "8/8/8/8/8/R7/2k5/K7 w - - 0 1"]
[SetUp "1"]

1. Ra8 {1.2} Kb3 2. Ra2 {1.1} Kb4 3. Rh2 {2.R2} Kc3 4. Kb1 {2.R6} Kd3 5. Kc1 {2.R6} Ke3 6. Kd1 {2.R6} Kf3 7. Ke1 {2.R6} Kg3 8. Ra2 {2.R3} Kf3 9. Rb2 {2.R7} Ke3 10. Rb3+ {2.R4} Kd4 11. Ke2 {2.R6} Kc4 12. Rh3 {2.R3} Kb4 13. Kd2 {2.R6} Kc4 14. Rg3 {2.R7} Kb4 15. Kc2 {2.R6} Kc4 16. Rg4+ {2.R4} Kd5 17. Kd3 {2.R6} Ke5 18. Ra4 {2.R7} Kf5 19. Ke3 {2.R6} Ke5 20. Ra5+ {2.R4} Kd6 21. Ke4 {2.R6} Kc6 22. Kd4 {2.R6} Kb6 23. Rh5 {2.R3} Kc6 24. Rg5 {2.R7} Kb6 25. Kc4 {2.R6} Kc6 26. Rg6+ {2.R4} Kd7 27. Kd5 {2.R6} Ke7 28. Ra6 {2.R7} Kf7 29. Ke5 {2.R6} Ke7 30. Ra7+ {2.R4} Kd8 31. Ke6 {2.R6} Kc8 32. Kd6 {2.R6} Kb8 33. Rh7 {2.R3} Ka8 34. Kc6 {2.R6} Kb8 35. Rg7 {2.R7} Ka8 36. Kb6 {2.R6} Kb8 37. Rg8# {2.R4}
```

There is no chess-failure line to put ahead of this one.

## Harness controls

These checks were run on the hashed file before the domain command. They drive a scripted move generator through the same search. They do not measure the chess method, and they are not a substitute for the 175168 starts.

- One mating candidate: success, L = 1.
- One mating candidate and one stalemating candidate: the start fails. The mate does not hide the stalemate.
- The same Black-to-move board, reached under changing later memories: the second occurrence continues, the third is a draw. The witness FEN is Black to move.
- The same White-to-move board, reached under three method memories: the third arrival is a draw before the later memory can move. The witness FEN is White to move.
- The same White-to-move board a second time, then mate under a different memory: success, L = 2. A second occurrence is not threefold.
- Two distinct boards that share a memory label, then mate: success, L = 2. Method memory is not the repetition key.
- Mate entered with 49 White moves already played: success. The same node entered with 50 White moves already played: fifty-move failure.
- Checkmate whose rule still requires a Black reply, and whose text does not authorize termination: chess success, and a deep-red record.
- One starred rule with two mating moves: both are explored, the start still mates, and the one-move claim is recorded as violated.

Smoke, also before the hash was used for the domain run: the Black-move generator matched `python-chess` on 950 sampled positions, and the stage-one near-stalemate game `k7/1R6/K7/8/8/8/8/8 w - - 0 1` mates in 3 by `b7c7`, `c7c6`, `c6c8`.

After the domain run, and without changing the harness or the selector, the Black-move generator was compared with `python-chess` on every legal Black-to-move KRK placement with the kings not touching: 223944 positions, of which 48776 have Black in check. Mismatches: 0. That check is not part of the timed run.

## What this run does not settle

- No second reading of the instructions was implemented or measured. Competing readings stay in `reading.md`. This result is the frozen program only.
- The optional-gap failure rule was not triggered by any reached position.
- The method never offered a third occurrence of a board and never reached White's 51st move, so those failure branches were not taken inside the method. The checks themselves ran on every node, and the harness controls did take the failure branches.
- Phase-one ties are explored in full. They are not `(*)` violations under the frozen marking of those rules.
- Author results and author code were not opened. Hashes of these artifacts should be taken before any later comparison. `access.md` was not edited.
