# Measurement of the frozen KQK cage-knight selector

Command: `cmd /c "python -u measure.py > measurement-v4.log 2>&1"`
Working directory: `C:\temp\grok-kqk-cage-knight`
Started: 2026-10-20T18:21:24.395808+00:00
Ended: 2026-10-20T18:25:18.820100+00:00
Exit status: 0
Elapsed seconds: 234.424

## Identities

SHA-256, lowercase hex. The harness identity was recorded in `measure.sha256` before this run and checked against this file at startup.

- instructions: `82b8ea6d6df616ab83e97eedf3a1f8a810569885e44a53a9b7e52cb788d934bb`
- prompt: `b48a2b9a9fbe33417e109fdea2c7a152aa708412e842fba28f0eb2987c19669a`
- reading: `b30cc6908df6256bf7c45247dbf9fe8ae62de7091f6a64388d490addbb70dc86`
- selector: `9fd13a5a4dea8d81d0a52d3d52149dbfdd61a48107654a4a3f4c64e181c85fc6`
- access: `9a9979a2c2a4f27e9597e6ec0302bbdeebd6d384cfe9dd58534e75a825b00d31`
- measure-spec: `2f1b076348c2ce68db6147ba36637c371d8a703e9a22209aa77b2b2409de2c77`
- harness: `4e27dc145bb577690f63d2926c1a113503ff0348556ebc8039b35326efe7c3ac`

## Starts

A start is a legal position with exactly one white king, one white queen and one black king, White to move, halfmove clock 0, no castling rights and no en passant square.

Geometric count, independent of python-chess and of the selector: three distinct squares, Chebyshev distance between the kings at least 2, and the queen does not attack the black king with the white king as the only possible blocker.

Geometric starts: 144508
python-chess `is_valid` starts: 144508
Disagreements: 0

The selector was `cage_knight.decide` with the state it returned. Every candidate and every legal Black reply was expanded. UCI order was not used as a preference.

## Result

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 144508 |
| Starts that mate under every choice and reply | 144508 |
| Maximum L(s) across all starts | 33 |
| Mean L(s), weighting each starting position once | 2242308/144508 = 15.516843 |
| Failure types and number of affected starts | none |
| Exhaustive run and draw checks complete? | yes |

Nodes: 412980. Method states: 18. Mate edges: 856. Failure edges: 0. Continuation edges: 1076016.

Every examined start is in the universally successful cohort. The maximum and the mean above are that cohort.

## Draw checks

Repetition is the piece placement plus the side to move. It matches python-chess `_transposition_key` for this material because castling rights stay empty and there is no en passant square. Method memory is not part of the key, so the same board with different method states still counts. Both sides are nodes in the graph, so both turns are checked.

A second occurrence of a board on a simple path is not a failure. Arriving at the third occurrence is a failure, including when the only instructed move would be checkmate, because the draw can be claimed before that move. This matches `Board.is_repetition(3)` at the arrived position. A directed cycle is non-terminating. The edge that closes it is the second visit of the repeated node; one further lap is the third visit, so the same starts are also threefold and, because the moves are reversible, fifty-move.

The fifty-move test uses the structural length from a clock of 0. Every move in this endgame is a non-capture and a non-pawn move until the queen is lost, and queen loss stops that branch. Mate on White's 50th move is a success. A line on which some White node is reached after 50 completed White moves has clock 100 with White to move; `can_claim_fifty_moves` is then true if White has a legal move. That includes a pure mate in 51, because the claim is available before the mating move. Categories overlap and are not added into a total.

Repetition check completed: True
Fifty-move check completed: True
Back edges: 0
Repetition keys with three or more distinct nodes: 50280
Maximum number of nodes sharing one repetition key: 6

## Line

Longest permitted mating line: L(s) = 33.
Tie break among starts with that length: smallest placement, then lowest node id. Chosen start `8/8/8/8/8/7Q/2k5/K7 w - - 0 1`.

```
[SetUp "1"]
[FEN "8/8/8/8/8/7Q/2k5/K7 w - - 0 1"]

1. Qh1 {C3} Kd3 2. Qg2 {C1} Ke3 3. Kb1 {F4} Kf4 4. Qh3 {F3} Ke5 5. Qf3 {F3} Kd4 6. Qe2 {F3} Kc3 7. Ka1 {F4} Kd4 8. Qf3 {F3} Ke5 9. Qg4 {F3} Kf6 10. Qh5 {F3} Ke7 11. Qf5 {F3} Kd6 12. Qe4 {F3} Kc5 13. Qd3 {F3} Kb4 14. Qc2 {F3} Ka3 15. Kb1 {F4} Kb4 16. Qd3 {F3} Kc5 17. Qe4 {F3} Kd6 18. Qf5 {F3} Ke7 19. Qg6 {F3} Kd8 20. Qe6 {F3} Kc7 21. Qd5 {F3} Kb6 22. Qc4 {F3} Ka5 23. Qb3 {F3} Ka6 24. Qb4 {F3} Ka7 25. Qb5 {F3} Ka8 26. Ka2 {M1} Ka7 27. Ka3 {M1} Ka8 28. Ka4 {M1} Ka7 29. Kb4 {M1} Ka8 30. Kc5 {M1} Ka7 31. Kc6 {M1} Ka8 32. Kc7 {M1} Ka7 33. Qb7# {M2}
```

White moves and the selecting rule:
1. `h3h1` rule C3, Black `c2d3`
2. `h1g2` rule C1, Black `d3e3`
3. `a1b1` rule F4, Black `e3f4`
4. `g2h3` rule F3, Black `f4e5`
5. `h3f3` rule F3, Black `e5d4`
6. `f3e2` rule F3, Black `d4c3`
7. `b1a1` rule F4, Black `c3d4`
8. `e2f3` rule F3, Black `d4e5`
9. `f3g4` rule F3, Black `e5f6`
10. `g4h5` rule F3, Black `f6e7`
11. `h5f5` rule F3, Black `e7d6`
12. `f5e4` rule F3, Black `d6c5`
13. `e4d3` rule F3, Black `c5b4`
14. `d3c2` rule F3, Black `b4a3`
15. `a1b1` rule F4, Black `a3b4`
16. `c2d3` rule F3, Black `b4c5`
17. `d3e4` rule F3, Black `c5d6`
18. `e4f5` rule F3, Black `d6e7`
19. `f5g6` rule F3, Black `e7d8`
20. `g6e6` rule F3, Black `d8c7`
21. `e6d5` rule F3, Black `c7b6`
22. `d5c4` rule F3, Black `b6a5`
23. `c4b3` rule F3, Black `a5a6`
24. `b3b4` rule F3, Black `a6a7`
25. `b4b5` rule F3, Black `a7a8`
26. `b1a2` rule M1, Black `a8a7`
27. `a2a3` rule M1, Black `a7a8`
28. `a3a4` rule M1, Black `a8a7`
29. `a4b4` rule M1, Black `a7a8`
30. `b4c5` rule M1, Black `a8a7`
31. `c5c6` rule M1, Black `a7a8`
32. `c6c7` rule M1, Black `a8a7`
33. `b5b7` rule M2


## Not tested

Only the reading implemented by the frozen `cage_knight.py` was measured. Competing readings recorded in `reading.md` were not run as separate results.
The selector does not apply the fifty-move rule or repetition. Those checks belong to this harness, and the lines above say whether they finished.
No optional extension from outside the frozen selector was added.
The author's results and code were not consulted. No comparison with them is in this file.
Controls check the harness on synthetic graphs and on one mating position plus one first-ply placement check. They are not the domain result.
The game graph was not saved. Reproducing a line means running this harness again.

## Artifacts

- `measure.py`: harness whose SHA-256 is the identity above.
- `measure.sha256`: that digest, written before the run.
- `measurement-v4.log`: original stdout and stderr of this run.
- Harness v3, SHA-256 `4968aec13a4761aa3f8de6e577b056497bb147f271fde53019e1626c260db030`, wrote `measurement-v3.log`, `measurement-v3.md` and `measurement-summary-v3.json`, and exited 0. Its length aggregate is the histogram in that summary. The PGN it printed is the longest line of the smallest placement, 20 white moves, not a start whose L(s) is the maximum. Preserved as `measure-v3.py` and `measure-v3.sha256`.
- Harness v1, SHA-256 `e53db50285dc3fbc525a1b216959cecb3e00892761649248866d820093ac5758`, wrote `measurement-v1.log` and exited 1 before the search. Its recorded digest of `access.md` contained an extra `e`. The file on disk was unchanged. That run examined no positions. Preserved as `measure-v1.py` and `measure-v1.sha256`.
- Harness v2, SHA-256 `632a5699e00255194260bbdbef117c1b8e5b65c2135e683e0b9dd5213d169ad4`, wrote `measurement-v2.log`, `measurement-v2.md` and `measurement-summary-v2.json`. The graph and the fifty-move pass finished. The repetition pass stopped at its memory guard, so v2 left the all-start maximum and mean undefined and exited 2. Preserved as `measure-v2.py` and `measure-v2.sha256`.
- `measurement-summary.json`: aggregates from this run. The game graph was not serialized.
- Per-start rows were not written. The indicators were computed from the full root set in this process.
