# KQK half-board: remove FR3 and FF3

2026-10-14. After completing the [implemented baseline](kqk-half-implementation.md),
Daniel requested removing FR3 and FF3 and checking whether other rules never
fire. This supersedes retention of those two rules in that baseline. This is
development work; practical stalemate treatment and learner-readiness remain open.

## Change and scope

Remove FR3/FF3 from the queen half-board instructions, controller, rule enum,
rule list and command labels. Preserve the other rule numbers. Keep B1--B3,
S1--S3, the global stalemate prohibition and the omission of phase zero.
No other method controller or shared runtime source file changed.

At the start of a legal White turn, Black cannot be adjacent to the queen:
the queen would already be checking Black. Thus the removed rules' condition
cannot arise, including among initial positions. This does not claim that a
queen can never be geometrically attacked immediately after White moves;
a protected adjacent queen can give check then.

The complete graph payload is **byte-for-byte identical** to the measured
baseline, excluding its source-identity header. Audit output is identical too.
This preserves every White choice, rule label on an actual move, Black reply,
axis continuation, failure flag and per-start longest-line bound.

## Remaining rule use

The graph contains 194,492 reachable position-and-memory states from all 144,508
legal White-to-move starts. Counts below are distinct source states supplying
each playing rule, not counts of moves or Black replies. A state may supply
both rank and file rules while the axis choice remains open.

| Rule | Source states |
| --- | ---: |
| B1 | 73,612 |
| B2 | 176 |
| B3 | 272 |
| FR1 | 36,420 |
| FR2 | 1,224 |
| FR4 | 988 |
| FR5 | 25,036 |
| FR6 | 1,196 |
| FF1 | 36,420 |
| FF2 | 1,224 |
| FF4 | 988 |
| FF5 | 25,036 |
| FF6 | 1,196 |

S1--S3 select an axis without moving and therefore do not label graph edges.
Counting their selection among initial positions, including selections folded
into initialization, gives S1: **30,576**, S2: **30,576**, S3: **9,296**.
The remaining 74,060 initial positions require preparation before selection.
These are initial-position counts, not the total number of later selections.

**No remaining rule is unused.** Positive use establishes that a rule fires,
not that no alternative design could replace it. No further rule is removed.

## Verification and source identity

The exact runtime source and checker were committed before recording:

- Code/checker commit: `3a1694dc6e09a5a32b2606d3b25fb85b3b7bce8f`.
- Runtime source identity: `0fa00e1aa6006342`.
- Retained baseline code commit: `34b254e45a07a68cddec21171873a6de5b8f608d`.
- Baseline runtime source identity: `e1bb7682d06b71ca`.
- Unchanged graph payload SHA-256:
  `113c6a4fc49d6eec8c28380870f607d20348af0503025f8499fdab5f69f81070`.

Both commits remain reachable without rewriting history. The
[raw result](evidence/kqk-half-remove-evade-results.json) records the executed
binary hash, LF hashes of the checker and all imported local helpers, and the
baseline record's hash. Git commits, runtime identities and raw file hashes
identify different things.

The checker also compares every move, rule choice and axis continuation with
the earlier independent Python model. Independent python-chess replay checks
every White move and every legal Black reply, then recomputes all universal
longest-line values. All **144,508 starts mate**, with **zero gaps or failures**
and maximum **47 White moves** under every permitted choice and reply, assuming
a fresh move counter.

All **67 Rust tests** and **46 Python tests** pass. Formatting and Clippy with
warnings denied pass. The updated regression test checks the removed labels
and exhaustively confirms the adjacency condition is impossible at every legal
start. The rook example Python test uses the freshly built Linux executable
via the same temporary test binding as the implementation check. Document links
and the exchange dependency gate pass.

Rust builds and execution use Ubuntu through WSL and the separate
`target/wsl-tests` directory. Native Windows execution is not claimed; Windows
security settings and native build artifacts are preserved.

## Reproduction

Check out the retained code/checker commit, build release binaries using
`cargo build --release --bins --target-dir target/wsl-tests`, and run
`python tools/checks/kqk_half_remove_evade_check.py`. On Windows, build through
Ubuntu/WSL using a login shell; the checker invokes the Linux binary through WSL.
Use `--binary-dir` if the build directory differs and `--output` to specify the
result path. The default result and graph remain under ignored `target/`.

The checker verifies its source and dependencies against the current committed
snapshot, checks that all other runtime source files match the retained
baseline, compares the graph and audit with that baseline's permanent result,
counts rule use, compares the Python model, and independently replays the graph.
Historical checkers and their pinned evidence remain unchanged.
