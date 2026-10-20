# Measurement of the frozen KQK cage-knight selector

Command: `cmd /c "python -u measure.py > measurement-v2.log 2>&1"`
Working directory: `C:\temp\grok-kqk-cage-knight`
Started: 2026-10-20T18:08:07.233025+00:00
Ended: 2026-10-20T18:10:35.933919+00:00
Exit status: 2
Elapsed seconds: 148.701

## Identities

SHA-256, lowercase hex. The harness identity was recorded in `measure.sha256` before this run and checked against this file at startup.

- instructions: `82b8ea6d6df616ab83e97eedf3a1f8a810569885e44a53a9b7e52cb788d934bb`
- prompt: `b48a2b9a9fbe33417e109fdea2c7a152aa708412e842fba28f0eb2987c19669a`
- reading: `b30cc6908df6256bf7c45247dbf9fe8ae62de7091f6a64388d490addbb70dc86`
- selector: `9fd13a5a4dea8d81d0a52d3d52149dbfdd61a48107654a4a3f4c64e181c85fc6`
- access: `9a9979a2c2a4f27e9597e6ec0302bbdeebd6d384cfe9dd58534e75a825b00d31`
- measure-spec: `2f1b076348c2ce68db6147ba36637c371d8a703e9a22209aa77b2b2409de2c77`
- harness: `632a5699e00255194260bbdbef117c1b8e5b65c2135e683e0b9dd5213d169ad4`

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
| Starts that mate under every choice and reply | undefined |
| Maximum L(s) across all starts | undefined |
| Mean L(s), weighting each starting position once | undefined |
| Failure types and number of affected starts | undefined |
| Exhaustive run and draw checks complete? | no |

Nodes: 412980. Method states: 18. Mate edges: 856. Failure edges: 0. Continuation edges: 1076016.

Cohort maximum and mean are withheld because the run is incomplete.

## Draw checks

Repetition is the piece placement plus the side to move. It matches python-chess `_transposition_key` for this material because castling rights stay empty and there is no en passant square. Method memory is not part of the key, so the same board with different method states still counts. Both sides are nodes in the graph, so both turns are checked.

A second occurrence of a board on a simple path is not a failure. Arriving at the third occurrence is a failure, including when the only instructed move would be checkmate, because the draw can be claimed before that move. This matches `Board.is_repetition(3)` at the arrived position. A directed cycle is non-terminating. The edge that closes it is the second visit of the repeated node; one further lap is the third visit, so the same starts are also threefold and, because the moves are reversible, fifty-move.

The fifty-move test uses the structural length from a clock of 0. Every move in this endgame is a non-capture and a non-pawn move until the queen is lost, and queen loss stops that branch. Mate on White's 50th move is a success. A line on which some White node is reached after 50 completed White moves has clock 100 with White to move; `can_claim_fifty_moves` is then true if White has a legal move. That includes a pure mate in 51, because the claim is available before the mating move. Categories overlap and are not added into a total.

Repetition check completed: False
Fifty-move check completed: True
Back edges: 0
Repetition keys with three or more distinct nodes: 50280
Maximum number of nodes sharing one repetition key: 6

## Line

No starting position was examined.

## Not tested

Only the reading implemented by the frozen `cage_knight.py` was measured. Competing readings recorded in `reading.md` were not run as separate results.
The selector does not apply the fifty-move rule or repetition. Those checks belong to this harness, and the lines above say whether they finished.
No optional extension from outside the frozen selector was added.
The author's results and code were not consulted. No comparison with them is in this file.
Controls check the harness on synthetic graphs and on one mating position plus one first-ply placement check. They are not the domain result.
The game graph was not saved. Reproducing a line means running this harness again.

## Artifacts

- `measure.py`: harness whose SHA-256 is the identity above. `measure-v1.py` is the previous harness.
- `measure.sha256`: that digest, written before the run. `measure-v1.sha256` is the previous digest.
- `measurement-v2.log`: original stdout and stderr of this run.
- Harness v1, SHA-256 `e53db50285dc3fbc525a1b216959cecb3e00892761649248866d820093ac5758`, wrote `measurement-v1.log` and exited 1 before the search. Its recorded digest of `access.md` contained an extra `e`. The file on disk was unchanged. That run examined no positions.
- `measurement-summary.json`: aggregates from this run. The game graph was not serialized.
- Per-start rows were not written. The indicators were computed from the full root set in this process.
