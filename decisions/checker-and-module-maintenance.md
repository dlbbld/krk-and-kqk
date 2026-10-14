# Shared checkers and method namespaces

Development maintenance, 2026-10-14. This completes the handoff after
`60096f1` (checker extraction), `68585e7` (task notes) and `a0796dd`
(Rust module grouping). Runtime source identity: **`4034ef255d2957b4`**.

## Source organisation

Daniel confirmed grouping by piece set to prepare for future queen variants:

- `krk::half`, `krk::quarter` and `krk::half_one_strip`;
- `kqk::cage_knight`, with legality in `kqk::position`;
- future queen variants can occupy `kqk::half` and `kqk::quarter`.

The small `src/krk.rs` and `src/kqk.rs` files declare their child modules.
For example, `pub mod half;` in `src/krk.rs` loads `src/krk/half.rs`.
The full module paths distinguish repeated filenames. No placeholder queen
methods were added. The breaking change from the 0.2.0 Rust API is recorded
under Unreleased in [CHANGELOG.md](../CHANGELOG.md).

The runtime identity changed with the module refactoring. The Rust source list,
its `include_str!` inputs and the Python source list all contain the same
sixteen files in the same order. A regression test checks this agreement.
The playing implementations were not changed during handoff completion.

## Checking utilities and historical scope

The extraction supplies `kqk_model`, `graph_tools` and `runtime_tools` under
`tools/checks/`. The current checker is
[kqk_current_rule_check.py](../tools/checks/kqk_current_rule_check.py).
It imports the model normally, compares the complete reachable Rust graph
with that model, and recomputes all mating bounds. This establishes model
alignment, not a fresh independent reading of the written method or human
playability.

Completion repairs the missing `os` import in `runtime_tools`, which otherwise
raises `NameError` when its path/launch helpers are called. Tests exercise
native launch and the approved Windows-to-WSL launch, in addition to the
source-list agreement and wrong-build rejection before graph export.

Two further checkers describe historical quarter-board methods:

| checker | required runtime source |
| --- | --- |
| `krk_quarter_open_cage_task_check.py` | `79daf9b7af4e5813` |
| `krk_quarter_five_reduction_rules_check.py` | `ed05c9b06ff01c97` |

Both now reject other builds with an explicit historical-scope message. Their
original measurements remain valid for the recorded sources. Use matching
historical source/checker versions for reproduction; pinning is not proof that
their historical experiments were re-run in this completion.

Fresh current-rule results now default to an ignored `target/` destination,
with `--output` available for a deliberately chosen destination. Verification
does not silently overwrite an old evidence file with new identities.
All retained historical evidence remains unchanged.

## Task-note reconciliation

The old complaint about C1's safety wording no longer describes the instructions:
C1 says to build a valid cage, and the cage definition explicitly says
"either not attacked by the black king or guarded by our king". The old L2/H1
labels are retired. That completed wording task is removed.

The broader assertion that safety has no force in C1 is false under today's
rules. With White **Kh8/Qe4** and Black **Kc3**, `Qd4` is a legal queen move
that creates the geometric rectangle but allows `Kxd4`. Its interior size is
nine, so size alone cannot exclude it. The current safety condition does.
This witness was checked with python-chess. Any future redundancy audit must
use the current labels and keep the shared valid-cage test intact; that narrower
maintenance task remains in [TASKS.md](../TASKS.md).

The completed library-extraction task is removed. The separately paused
two-move corner experiment remains paused; this maintenance did not resume it.

## Verification

- Fresh audits: every start mates; half-board **47**, optional optimization
  **31**, quarter-board **36**, KQK **32**. Means remain respectively
  **21.982188528**, **16.770574534**, **24.956658750**, **14.722672793**.
- Current KQK alignment: **144,508 starts**, **193,772 states**, **520,928 White
  choices**, **1,765,008 reply edges**. All eleven non-identity fields in its
  fresh result exactly match the preserved adoption record. Phase-two/three
  bounds remain **3 / 23**.
- Six new library/guard/source-list tests pass on native Windows and in WSL.
  Both historical drivers were also executed against the current WSL build and
  refused it with their expected messages.
- Rust formatting and Clippy with warnings denied pass under Ubuntu/WSL.
- The complete evidence harness passes: **61 Rust tests**, **29 Python tests**,
  independent complete-graph checks for all four variants, and **1,600** sampled
  complete longest-line game replays to legal checkmate. Its final success line
  and zero exit status were checked. The new six-test group is registered in
  the harness; the separate current KQK rule comparison also passes.
- Local links in **59** governing documents resolve; no scanned permanent file
  depends on an exchange file. Historical evidence has no tracked changes.

Rust execution uses the approved Ubuntu/WSL fallback and a separate ignored
`target/wsl-tests` build directory. These checks do not claim native Windows
Rust execution validation. Windows security settings were preserved.
