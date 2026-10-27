# Four KQK methods: comparable average and maximum lengths

Daniel requested this recheck on 2026-10-27 after the implemented Knight Push
updates reached the development branch. The checkout was fast-forwarded to
upstream method commit `c853f78`, then a fresh executable was built in Ubuntu/WSL.

## Meaning of the average

Each method is measured on all 144,508 legal White-to-move starting placements.
For each start, take the longest game permitted by all its White choices and
all legal Black replies, including the mating White move. Give every start
equal weight and average those lengths. This is an average of per-start
worst-case lengths, not an estimate for random or typical human play.

| Method | Mean longest game, White moves | Maximum White moves | Mating / legal starts |
| --- | ---: | ---: | ---: |
| KQK half-board | 19.298059623 | 47 | 144,508 / 144,508 |
| KQK quarter-board | 15.555208016 | 37 | 144,508 / 144,508 |
| KQK Knight Approach | 15.154455117 | 33 | 144,508 / 144,508 |
| KQK Knight Push | 12.937498270 | 30 | 144,508 / 144,508 |

Knight Push here is the implemented four-phase rank/file method, including
the waiting-move target and FR1–FR5/FF1–FF5 rules. Its result does not describe
the earlier copied controller baseline. This measurement uses the existing
complete-graph engine; it does not add a new independent AI review or human
usability evidence, or change any playing rule.

## Reproducibility

- Exact committed source and checker snapshot:
  `5d915ad6be06fd8d73d52a4b3831d4f3c7aa69fb`.
- Runtime source identity: `e20cabe8110ac1d4`.
- [Reusable measurement checker](../tools/checks/kqk_length_summary.py).
- [Receipt, all source hashes and raw audit output](evidence/kqk-four-method-lengths-2026-10-27.json).

The checker requires all runtime sources, its own source and its source-identity
helper to match their committed blobs before measurement and at recording time.
It requires the executable's reported runtime identity to match the normalized
source digest. The receipt retains source SHA-256 hashes with CRLF normalized
to LF and the executable's raw-byte SHA-256. The measured snapshot exists as
a real Git commit before the result is recorded; preserve that commit.

```text
cargo build --release --bin kqk_daniel --target-dir target/wsl-tests
python3 tools/checks/kqk_length_summary.py --binary-dir target/wsl-tests/release --output target/kqk-four-method-lengths-reproduced.json
```

Rust execution used Ubuntu through WSL and the separate `target/wsl-tests`
build directory. Native Windows execution is not claimed. Security settings
and native Windows build artifacts were preserved.
