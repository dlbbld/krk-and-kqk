# Measurement of the frozen KQK cage-knight selector

Command: `cmd /c "python -u measure.py > measurement-v3.log 2>&1"`
Working directory: `C:\temp\grok-kqk-cage-knight`
Started: 2026-10-20T18:14:10.307415+00:00
Ended: 2026-10-20T18:16:51.288775+00:00
Exit status: 0
Elapsed seconds: 160.981

## Identities

SHA-256, lowercase hex. The harness identity was recorded in `measure.sha256` before this run and checked against this file at startup.

- instructions: `82b8ea6d6df616ab83e97eedf3a1f8a810569885e44a53a9b7e52cb788d934bb`
- prompt: `b48a2b9a9fbe33417e109fdea2c7a152aa708412e842fba28f0eb2987c19669a`
- reading: `b30cc6908df6256bf7c45247dbf9fe8ae62de7091f6a64388d490addbb70dc86`
- selector: `9fd13a5a4dea8d81d0a52d3d52149dbfdd61a48107654a4a3f4c64e181c85fc6`
- access: `9a9979a2c2a4f27e9597e6ec0302bbdeebd6d384cfe9dd58534e75a825b00d31`
- measure-spec: `2f1b076348c2ce68db6147ba36637c371d8a703e9a22209aa77b2b2409de2c77`
- harness: `4968aec13a4761aa3f8de6e577b056497bb147f271fde53019e1626c260db030`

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

Longest permitted mating line: L(s) = 20.
Tie break among starts with that length: smallest placement, then lowest node id. Chosen start `8/8/8/8/8/8/3k4/KQ6 w - - 0 1`.

```
[SetUp "1"]
[FEN "8/8/8/8/8/8/3k4/KQ6 w - - 0 1"]

1. Qb3 {F2} Kc1 2. Ka2 {F4} Kd2 3. Qc4 {F3} Ke3 4. Qd5 {F3} Kf4 5. Qe6 {F3} Kg5 6. Qf7 {F3} Kh4 7. Qf5 {F3} Kg3 8. Qe4 {F3} Kf2 9. Qd3 {F3} Ke1 10. Qc2 {F3} Kf1 11. Qd2 {F3} Kg1 12. Qe2 {F3} Kh1 13. Kb1 {M1} Kg1 14. Kc1 {M1} Kh1 15. Kd1 {M1} Kg1 16. Kd2 {M1} Kh1 17. Ke3 {M1} Kg1 18. Kf3 {M1} Kh1 19. Kg3 {M1} Kg1 20. Qg2# {M2}
```

White moves and the selecting rule:
1. `b1b3` rule F2, Black `d2c1`
2. `a1a2` rule F4, Black `c1d2`
3. `b3c4` rule F3, Black `d2e3`
4. `c4d5` rule F3, Black `e3f4`
5. `d5e6` rule F3, Black `f4g5`
6. `e6f7` rule F3, Black `g5h4`
7. `f7f5` rule F3, Black `h4g3`
8. `f5e4` rule F3, Black `g3f2`
9. `e4d3` rule F3, Black `f2e1`
10. `d3c2` rule F3, Black `e1f1`
11. `c2d2` rule F3, Black `f1g1`
12. `d2e2` rule F3, Black `g1h1`
13. `a2b1` rule M1, Black `h1g1`
14. `b1c1` rule M1, Black `g1h1`
15. `c1d1` rule M1, Black `h1g1`
16. `d1d2` rule M1, Black `g1h1`
17. `d2e3` rule M1, Black `h1g1`
18. `e3f3` rule M1, Black `g1h1`
19. `f3g3` rule M1, Black `h1g1`
20. `e2g2` rule M2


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
- `measurement-v3.log`: original stdout and stderr of this run.
- Harness v1, SHA-256 `e53db50285dc3fbc525a1b216959cecb3e00892761649248866d820093ac5758`, wrote `measurement-v1.log` and exited 1 before the search. Its recorded digest of `access.md` contained an extra `e`. The file on disk was unchanged. That run examined no positions. Preserved as `measure-v1.py` and `measure-v1.sha256`.
- Harness v2, SHA-256 `632a5699e00255194260bbdbef117c1b8e5b65c2135e683e0b9dd5213d169ad4`, wrote `measurement-v2.log`, `measurement-v2.md` and `measurement-summary-v2.json`. The graph and the fifty-move pass finished. The repetition pass stopped at its memory guard, so v2 left the all-start maximum and mean undefined and exited 2. Preserved as `measure-v2.py` and `measure-v2.sha256`.
- `measurement-summary.json`: aggregates from this run. The game graph was not serialized.
- Per-start rows were not written. The indicators were computed from the full root set in this process.
