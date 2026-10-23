# KQK half-board: implemented development baseline

2026-10-14. Daniel requested implementing and pushing the checked draft with
the global stalemate prohibition. He explicitly instructed that FR3 and FF3
remain for now. This is development work; no release, archival deposit or
learner-readiness announcement is authorized by this adoption.

## Implemented scope

The [playing instructions](../docs/methods/kqk-half-board-method.md) and
`src/kqk/half.rs` implement B1--B3, S1--S3 and FR1--FR6/FF1--FF6. There is no
phase zero or optional switching extension. Stalemate moves are excluded before
depth minimization and before selecting the first rule that supplies a move.
The existing waiting rule may therefore be selected while the king is off its
target. Checkmate remains allowed, without a general early-mate override.

FR3 and FF3 remain in the instruction document, Rust enum, rule list, selection
logic and CLI labels. Their condition is never reached in legal White-to-move
KQK, but no removal or renumbering was adopted in this implementation.

The controller owns its axis state and rule selection. It does not call either
the rook half-board controller or the queen cage-knight controller. Common
axis, separating-line depth and rank/file frames were extracted into `board`.
The existing KRK API re-exports its axis and frames for compatibility. Corner
and empty-edge tests are shared with the cage-knight controller too. KQK
attacks and legal moves remain in `kqk::position`.

`kqk_daniel --half` selects the new method. The default remains cage-knight;
`--cage-knight` selects that method explicitly. `audit`, `graph`, `game`,
`moves`, `labels` and `build-id` are available. `kqk_validate.py --half` and
`kqk_pgn.py --half` select the same new controller in the Python tooling.

## Source and execution identity

The exact implemented source and verification checker were committed **before**
recording the production measurement:

- Code/checker commit: `34b254e45a07a68cddec21171873a6de5b8f608d`.
- Runtime source identity: `e1bb7682d06b71ca`.
- Executed Linux `kqk_daniel` binary SHA-256:
  `f286c876519e946568726d544c473469ba12867eff457b6cfd504fa9e335ca8a`.
- Previous baseline commit: `27377e33856961036c1d5bce7d932d20e0572f7a`.
- Previous runtime source identity: `4034ef255d2957b4`.

Both snapshots remain reachable. No rebase or squash was used. The previous
source was built into `target/wsl-baseline`; the adoption was built into
`target/wsl-tests`. These separate directories preserve native Windows artifacts.
Rust execution and validation used Ubuntu through WSL, as authorized by Daniel's
standing preference. Native Windows execution is not claimed; security settings
were not changed.

The runtime identity, Git commit and raw binary hash identify different things.
The binary hash identifies the artifact actually executed, not a claim that a
different compiler or host will reproduce identical binary bytes.

## Verification

All **67 Rust tests** pass in Ubuntu/WSL, including six new queen half-board
tests. They cover global filtering before minimization and priority, all eight
board symmetries, opposition mate, free and held axes, B2--B3 preparation,
invalid inputs, and retention of the evasion rules. Formatting and Clippy with
warnings denied pass.

All **46 Python tests** pass in Ubuntu. The illustrative rook-game test uses
the freshly built `target/wsl-tests/release/krk_multi` executable through a
temporary test-run binding of `krk_half_board_examples.BIN`. This avoids the
older native Windows executable, whose missing current command interface had
caused the first Windows test attempt to fail. No test assertion was skipped
or weakened. Document links and the exchange dependency gate pass.

The complete exported Rust queen half-board graph has:

| Check | Result |
| --- | ---: |
| Legal starting positions | 144,508 |
| Reachable position-and-memory states | 194,492 |
| Rule/move mismatches against the independent Python model | 0 |
| Axis-continuation mismatches | 0 |
| Starts mating under every permitted choice and reply | 144,508 |
| Failed starts | 0 |
| Longest continuation | 47 White moves |

The checker compares every Rust rule, every permitted White action and every
axis continuation with the previously checked global-exclusion Python model.
The implementation represents deferred S1--S3 selection explicitly as an unset
held axis; this explains the different runtime state count from the earlier
model's 153,804 states. The choice sets and continuations agree.

`tools/method_graph.py` independently replays every exported White move and
every legal Black reply with python-chess, checks failures and source identity,
then recomputes all universal longest-line values. It confirms 144,508/144,508
mating roots and maximum 47. Six complete longest-line games also replay to
mate, including a 47-White-move game.

The mean over per-start longest permitted lines is **19.301491959 White moves**.
This is not an ordinary-game or human-play average. The maximum assumes a
fresh move counter, as in the experimental model.

## Existing-method regression

For every existing method/variant below, the complete exported graph payload
is byte-for-byte identical before and after the extraction, excluding only
the first line that states the changed global source identity. Audit output
is identical too. This checks rule choices, state, replies and individual
bounds, rather than only comparing an overall maximum.

| Existing method/variant | Maximum White moves | Complete graph unchanged |
| --- | ---: | --- |
| KRK half-board | 47 | yes |
| KRK half-board optional optimization | 31 | yes |
| KRK quarter-board | 36 | yes |
| KQK cage-knight | 32 | yes |
| Historical one-strip experiment | 37 | yes |

## Reproduction

The retained result is
[kqk-half-implementation-results.json](evidence/kqk-half-implementation-results.json).
It records all dependency hashes, graph payload hashes, audits and retained
rule labels, including FR3/FF3.

Build the two retained revisions into separate directories with
`cargo build --release --bins --target-dir <directory>`. Build the prior
snapshot from its retained commit; do not replace or rewrite it with a patch
against the adoption. The previous binary must report `4034ef255d2957b4` and
the adoption binary must report `e1bb7682d06b71ca`.

Run `python tools/checks/kqk_half_implementation_check.py`, with
`--binary-dir` and `--baseline-dir` if the directories differ from its defaults.
On Windows it invokes the Linux binaries through Ubuntu/WSL and uses the host's
python-chess `1.11.2` for independent replay. Before recording, it verifies its
source, imported local helpers and runtime source files against the retained
HEAD snapshot. Its default output and exported graph are under ignored `target/`.

Checker SHA-256, UTF-8 bytes with LF line endings:
`35a2b5101f5f912b0f6d83039a2fa5e7ee8a89e0e33aca73eb267cd9f6e3d124`.
The JSON records the LF hashes of the other six local helper files. These are
file-content hashes, separate from the source digest and Git commit.

Further simplification, removal of FR3/FF3, human-facing stalemate treatment
and publication-readiness work remain open in `TASKS.md`.
