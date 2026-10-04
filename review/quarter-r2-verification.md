# Quarter-board verification

Verified on 2026-10-05 for runtime source identity `0b5038975c5b6243`.
[Structured results](quarter-r2-verification.json) identify the checked binary
and record the exhaustive measurement.

R2 completes its king-and-rook manoeuvre within phase three. The game state
retains the cage size before the king reaches the shrink target and supplies
the instructed rook shrink after Black replies. Phase selection resumes only
after that second White move.

## Results

| Check | Result |
| --- | --- |
| Legal starting positions | 175,168 |
| Starts mating under every permitted choice and reply | 175,168 |
| Failing starts | 0 |
| Reachable position-and-method states | 178,044 |
| Mean longest line | 23.828210632 White moves |
| Maximum longest line | 33 White moves |
| Ordinary reply edges checked for phase order | 2,392,744 |
| Returns to an earlier phase | 0 |
| Independently replayed sampled longest games | 400 |

The independent chess-library check replays every exported move, verifies all
legal Black replies, rejects captures and stalemates, and recomputes values
using the maximum over every successor. A separate pass verifies that ordinary
phase numbers never decrease. Complete Quick tasks terminate in mate rather
than resuming an ordinary phase.

## Instruction and source checks

- All 36 Rust tests and all 11 Python tests pass.
- The three R2 king cases retain exactly the same ordinary rule and complete
  move set at all 175,168 legal placements. Equally near shrink targets remain
  available.
- For each chosen shrink target, the king step is unique. Across 1,080 R2
  target-arrival cases and all 3,960 Black replies, the rook follow-up exists
  and is unique. It restores a cage strictly smaller than before the king move.
- Rotated and reflected fixtures exercise both ways of reaching the target
  and confirm that the follow-up is labelled R2, before phase selection resumes.
- Formatting, current-document links and native Windows Clippy with warnings
  denied pass.

The Rust suite ran in WSL. The release build and complete graph checks ran from
an exact source copy in WSL's Linux filesystem. Source identity was checked
before accepting the release binary. Native Windows Clippy ran against the
published Windows checkout.

## Reproduction

With Rust and python-chess available, run:

```text
cargo test --release --all-targets
cargo build --release --bins
python -m unittest discover -s tests -p test_method_tools.py
python -m unittest discover -s tests -p test_half_board_examples.py
python tools/krk_validate.py --quarter --graph --n 400
cargo fmt --all -- --check
cargo clippy --all-targets -- -D warnings
```

The phase-order pass compares each ordinary edge's source and destination rule
families: C, B, R, FR/FF, MR/MF. Quick mating tasks are checked through mate
separately. The counter must remain zero for returns to an earlier family.
