# Half-board: core instructions and optional optimization

**Status, 2026-11-12:** Daniel dropped the optional optimization from the
written instructions. The controller keeps it as an experiment
(`--half-optimized`). See the
[decision record](krk-half-wording-and-switch-removal-2026-11-12.md). The
text below records the earlier adoption.

Development adoption, 2026-10-13, source `773e180236ce1ae3`.
The written instructions define a core
method with six rank and six file rules. CR0/CF0 live in a separate
**Optional Optimization** section at the same level as **Instructions**.
Switch explanations and examples are also separated from the core phases.

Choosing to include the extension means checking rule zero first on every
phase-three turn. Every qualifying switch is then played. This differs from
the earlier policy of permitting a switch to be declined on each turn;
that policy still has a 47-move maximum. The extension is optional to learn.

| Variant | Legal / mating starts | Longest White moves | Mean longest line |
| --- | --- | --- | --- |
| Core, without switches | 175,168 / 175,168 | 47 | 21.982188528 |
| CR0/CF0 checked first | 175,168 / 175,168 | 31 | 16.770574534 |

Both include every allowed White choice and every legal Black reply.
Initial rank/file selection stays free when both cages exist: switch priority
is applied separately within each selected direction. The figures describe
longest permitted lines, not average practical games. The core's bounds are
unchanged from the earlier method allowing switches to be freely declined.

The implementation defaults to the core method. `--half-optimized` selects
the extension; `half::Play::optimized` exposes the same choice to callers.
The historical mandatory-one-strip experiment retains its earlier freely
declined ordinary switches; it has not been adopted as a core rule.

The reproducible checker exports both complete graphs, verifies source
identity, and uses `python-chess` to replay every move, check all Black
replies, and independently recompute every longest-line value. It also
compares all starting bounds and replays a complete maximum line for each
variant. See the [results](evidence/krk-half-optional-optimization-results.json),
[47-move game](evidence/krk-half-longest.pgn), and
[31-move game](evidence/krk-half-optimized-longest.pgn).

Since 2026-11-15 the checker writes fresh results to ignored
`target/half-optional-optimization/` by default and refuses to overwrite an
existing evidence file; `--output` names the destination of a new record.

```bash
python ../tools/checks/krk_half_optional_optimization_check.py
# With the approved WSL build directory:
python3 ../tools/checks/krk_half_optional_optimization_check.py --bin target/wsl-tests/release/krk_daniel
```

Validation uses Linux executables through Ubuntu/WSL. All 60 Rust tests,
the nine Python replay rejection controls, and both instruction-example
tests pass. All 40 illustrative games and their documented initial move
lists were regenerated and checked. Windows `cargo fmt` and `cargo clippy
--all-targets -- -D warnings` pass; native Windows test execution is not
claimed. Windows Smart App Control remains enabled.

Future queen versions of the half-board and quarter-board methods are listed
in [TASKS.md](../TASKS.md). They have not been evaluated in this adoption.
These results are development evidence, not human-practice evidence or
publication-readiness approval.

## Phase naming alignment, 2026-10-14

Source `242cf4d4fa554793` renames phase one to **build a cage**, with
B1–B3 replacing P1–P3, and phase two to **select rank or file**.
Instructions, explanations, examples and runtime labels use the new names.
Comparing both complete exports against the verified graphs above gives
identical records after replacing P1–P3 labels with B1–B3 and updating the
source header: 1,339,658 core records and 1,319,402 optimized records.
No move, reply, method state or bound changed. The three half-board Rust
tests, both Python example tests and all 40 published examples pass in WSL.

Later that day, source `3e945755b421909b` renames phase three to **build the
final cage and mate**, with FR1–FR6/FF1–FF6 and optional FR0/FF0. The definition
of final cage is a one-rank or one-file cage, of depth one. Both complete graphs
again compare identically apart from the labels and source header, retaining
the 47/31 bounds. Library and half-board tests, both Python example tests and
all 40 published examples pass in WSL.
