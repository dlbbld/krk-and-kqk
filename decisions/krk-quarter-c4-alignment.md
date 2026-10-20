# KRK quarter-board: direct C4 preparation

2026-10-20. Adopted explicitly by Daniel after checking the proposal prompted
by Gemini's uncertainty about the second leg of the former rook route.
Instruction, controller, tests and continuation-checker commit:
`f8a84cc0dad57f7de86e322a4c1d301bb186fc2f`.
Runtime source identity: `cb118d80c3a47924`.

## Accepted instruction

> **C4 Prepare the connection.** Move the rook to our king's file or an
> adjacent file, or to our king's rank or an adjacent rank, to a square
> not attacked by the black king - Then after any Black move, continue with C1.

C2/C3 have already exhausted immediate connections. Do not repeat that
condition in C4, calculate a two-leg route or select and remember a guarded
destination. After Black's reply, use C1 and then the first available
connection rule in the resulting position. With Ke3/Rc6 against Kb5,
Rf6 Kc5 is followed by C2 Rf4, chosen from that new position.

The controller directly filters legal rook destinations by this rank/file
condition and lack of attack from Black's king. It retains all choices.
This intentionally adds checking preparations whose later connection line
is blocked by Black before the check. No second-leg obstruction test remains.
The C1 priority, local safety condition and continuation are unchanged.

The same source commit includes Daniel's preceding approved continuation
timing clarifications in KRK quarter-board B4/R1/R3 and KQK cage-knight K2/F3,
and the latter's rank/file wording and Reposition the queen title. The KQK
controller change is its displayed K2 label only. Its playing choices and
timing logic are unchanged. No R4 wording change is adopted here.

## Checks

All 16 quarter-board instruction tests and four library tests pass in the
Ubuntu/WSL release build. The added regression covers a checking preparation
that the former second-leg filter excluded, in all eight orientations, and
Daniel's Rf6 Kc5 example. A separate exhaustive test checks every legal
ordinary C4 position, every selected preparation and every Black reply:
the next White turn has C1's mating task or a guarded C2/C3 connection.

The [graph verification](evidence/krk-quarter-c4-alignment/verification.json)
independently replays the committed build's full graph with python-chess:
legal White moves, complete legal Black replies, successor positions,
terminal checkmates and universal longest-line values. All 175,168 legal
starts mate in that graph; the maximum remains 36 White moves.
The root longest-line sum is 4,371,656, mean 24.956932773 White moves.
The preceding source's sum was 4,371,608; adding choices can increase a
start's longest permitted line. The new result is not identical play.

The [continuation audit](evidence/krk-quarter-c4-alignment/continuations.json)
passes for all five methods, including its negative controls and the newly
explicit timing phrases. The semantic continuation tables are unchanged.
Three continuation-condition Python tests and six instruction-packet tests
also pass. The [receipt](evidence/krk-quarter-c4-alignment/receipt.json)
records source and checker identities, graph identity and reproduction.

The graph verifier does not perform a fresh path-history threefold check;
its result is a position-and-method-state mating verification. The longest
line is below fifty White moves with a starting half-move clock of zero.
These checks do not constitute a new independent instruction-only reading
or evidence about human usability. Original review inputs and measurements
remain unchanged. Rust execution was validated through Ubuntu/WSL; native
Windows execution remains limited by Smart App Control.

## Reproduction

At the adopted source commit, with Ubuntu/WSL:

```text
CARGO_TARGET_DIR=target/wsl-tests cargo test --release --test quarter_instructions --lib
CARGO_TARGET_DIR=target/wsl-tests cargo build --release --bin krk_daniel --bin kqk_daniel
target/wsl-tests/release/krk_daniel --quarter audit
target/wsl-tests/release/krk_daniel --quarter graph > target/c4-adopted-graph.tsv
```

Replay that exported graph with method `quarter`; the expected return is
`(175168, 175168, 36)`. From the repository root run:

```text
python -X utf8 -B -c "import sys; sys.path.insert(0, 'tools'); from method_graph import verify; print(verify(open('target/c4-adopted-graph.tsv', encoding='utf-8'), 'quarter'))"
python -X utf8 -B tools/checks/explicit_continuations_check.py --binary-dir target/wsl-tests/release --output target/c4-adopted-continuations.json
python -X utf8 -B -m unittest discover -s tests -p test_continuation_conditions.py
python -X utf8 -B -m unittest discover -s tests -p test_instruction_litmus.py
```

On Windows the continuation checker runs the Linux binaries through WSL.
The receipt distinguishes LF-normalized checker hashes from the runtime
source digest and the Git commit identity. The large graph is reproducible
from the retained source commit; its raw file is not stored as evidence.
