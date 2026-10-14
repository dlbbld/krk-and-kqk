# KQK adjacency preparation: adoption verification

Development adoption, 2026-10-12, on `further-grinding`. Daniel requested
implementation and publication of the checked K1 → K2 → K3 order. This
revision is published as development work; the formal publication gate
remains pending.

## Adopted behaviour

- C1 retains every move creating a valid cage.
- K1 retains the current move to knight distance without crossing Black's
  rank or file, keeping a valid cage. It completes preparation before
  Black replies.
- K2 applies when K1 has no move and neither queen wall is adjacent to
  Black. It retains every move creating a valid cage with wall adjacency,
  without crossing Black's rank or file. Area minimisation and strict
  area decrease are absent.
- After a non-final K2, continue directly with K1 after Black replies.
  The new `ContinuePreparation` state preserves that instruction even
  when Black's reply leaves the queen at knight distance. It is separate
  from the phase-entry check after C1.
- K3 creates the final cage and advances directly to phase four after
  Black replies. Its move is unique whenever selected.
- Any final cage created by K1 or K2 is likewise recorded immediately
  after White moves, advancing to phase four/five after Black replies.
- F1–F4, T1–T3 and M1 retain their current behaviour. The phase-two bound
  is three White moves, with the king fixed.

The playing instructions, explanations, examples, implementation guide,
README and standing decisions reflect this adoption. The practical
corner-specific validity explanation remains a separate tracked task.

## Exact implementation alignment

Runtime source identity: **`4551d43e2955e6a7`**.

Instruction file: `docs/methods/kqk-cage-knight-method.md`.
Its SHA-256 at validation is:
`91537f62f7d769d4e08e2651f98f161f3110e127aff97bdfdcd6593251f3ab13`.

The [alignment checker](../tools/checks/kqk_current_rule_check.py) — renamed from
`kqk_knight_adjacent_finish_adoption_check.py` on 2026-10-14, when its model was
extracted into `tools/checks/kqk_model.py`; the measurements below are unchanged —
exports the current Rust graph, compares every White choice and every
complete Black reply set with the previously checked proposal model,
and checks each remembered successor phase. It independently recomputes
the all-successor mating bounds. All moves and continuations agree:

| Measurement | Adopted implementation |
| --- | ---: |
| Mating / legal starts | 144,508 / 144,508 |
| Position-and-memory states | 193,772 |
| White choices | 520,928 |
| Reply edges | 1,765,008 |
| Longest mating line, White moves | 32 |
| Mean longest line per start | 14.722672793 |
| Phase-two maximum White moves | 3 |
| Phase-three maximum White moves | 23 |

All graph states resolve to finite bounds. No instructed move is missing,
and no permitted choice allows capture, stalemate or a cycle. These values
exactly reproduce the [original proposal](kqk-knight-adjacent-finish.md).
K2 reaches knight distance in zero choices before Black replies; K3 has
one finishing move in each of its 2,848 selected states.

The [machine-readable result](evidence/kqk-knight-adjacent-finish-adoption-results.json)
also records the executable/checker hashes and a K2 reply that leaves the
queen at knight distance, where the selected next rule remains K1.
This is technical alignment by the developing assistant, not a blinded
review by another AI for the publication gate.

## Validation performed

- Native Windows release build of all binaries passed.
- All **58 Rust tests** passed in Ubuntu/WSL, using the separate
  `target/wsl-tests` directory. This includes all 32 KQK instruction
  tests, the new repeated-adjacency example, and the direct K1 restart
  after Black puts the queen at knight distance.
- Formatting and Clippy with warnings denied passed.
- All nine Python replay/graph rejection controls passed.
- The full alignment check above passed using the native Windows
  production executable and python-chess.
- **400 complete longest-line games** from the adopted native executable
  replayed legally to mate.
- The document's complete game replayed legally and followed the
  instructions in 13 White moves; its rule sequence is C1, K1, six F3
  moves, three T2 moves, T1, M1.

Windows security settings were preserved. Rust test execution was
validated under WSL, not native Windows; the native production binary
was successfully exercised by the alignment and game-replay checks.

Reproduction:

```text
cargo build --release --bins
cargo fmt --all --check
cargo clippy --all-targets -- -D warnings
python ../tools/checks/kqk_current_rule_check.py
python -m unittest discover -s tests -p test_method_tools.py
python tools/kqk_validate.py --n 400
```

Run `cargo test --all-targets --offline --target-dir target/wsl-tests`
inside Ubuntu/WSL when native Windows trust checks block local Rust tests.

## Publication status

The [publication gate](../publication-readiness.md), [release procedure](../RELEASING.md)
and [authorship plan](../docs/authorship-and-publication.md) were read.
This exact new instruction version has no completed gate review by two
other independent AIs, no recorded human trial of the full revised
instructions, and no completed manuscript/attribution package. Those
requirements remain pending. The tiny-cage presentation task is also open.

The request to publish does not explicitly revise that standing policy.
Development branch publication is permitted and is the publishing scope
of this adoption. No release version is prepared, and no release tag,
GitHub release, manuscript submission, archival deposit or announcement
that the method is ready to learn is made.
