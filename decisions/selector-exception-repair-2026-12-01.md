# B1 repair and KRK quarter-board rerun, 1 December 2026

Implementation `f5a9062d1bc7cbecc04d568ef1eed03e0a8974c3` builds on Claude Code's [audit at `87ee870c`](quarter-review-preflight-audit-2026-12-01.md). The fresh KRK quarter-board graph identifies the chess runtime as `443117dacc17f82e`.

| Checker | SHA-256 of the committed LF source |
| --- | --- |
| Blind | `4765021441dc23e9c03aba0c0ae96261c3665adb259189f9942ee5106dd9727f` |
| Paired | `a3b09a3fc1f7b0ca5808a36bdcab42fc14a66116b16819bbb9437265fe990422` |

## Reproduce B1

From the implementation commit, run the commands below with python-chess installed. Use a fresh output directory.

```sh
audit=decisions/evidence/quarter-review-preflight-audit-2026-12-01
python tools/review_checker.py --piece R --selector "$audit/raising_selector.py" \
    --starts "$audit/raising_starts.txt" --output b1-out
python "$audit/audit.py" .
python -m unittest discover -s tests -p test_review_checker.py
```

Before the repair the first command aborted with a traceback and wrote no summary. At the fixed commit it writes both tables, the summary and the findings, then exits 1. The start `7k/8/7K/8/8/8/8/R7 w - - 0 1` retains `a1a8#` and length 1. From `7k/8/6K1/8/8/8/8/5R2 w - - 0 1`, the line `f1f2 h8g8 f2f1 g8h8` returns to the starting board with memory 2. The finding names `decide` and the missing-entry `KeyError`. That start has length `-`. The all-start maximum and mean are undefined.

The paired checker records a difference at the affected pair and visits the other starts and matched continuations. An exception during initialisation records that memory was unavailable. A failed reply records the resulting board and the input token. The command-line controls exercise all three callbacks with a second, winning start and check that an earlier paired output is replaced. The alternative-matching controls also require a distinct exception witness and full coverage along the successful continuation.

Claude Code's unchanged audit script reproduced the earlier A1–A4 and earlier-control observations. Its raising-selector comparison completed with three paired states, one selector exception and exit 1. A missing graph is still a program error. The coordinator guide now requires fresh output paths and a completed JSON result before continuing.

## Quarter-board checks

All 175,168 legal starts mated in both blind runs. The longest line was 36 White moves and the mean was 24.908864633. The fresh graph and blind tables matched their pre-repair versions byte for byte. The project comparator agreed with the frozen Grok tables on permitted moves, every start's longest length and every reached move's rule number (508,056 board/move pairs).

Both adapters paired all 176,672 author nodes. The archived adapter gave the same 1,880 manoeuvre-step differences as before. Applying the recorded adapter patch gave zero differences. Both state traces contained 176,672 rows.

All 151 Python tests, including 51 checker controls, passed. The 75 Rust release tests, both document gates, four quarter-board live checks, the quarter-board book check and both companion replays passed. The Lean quarter-board theorem built. Its graph comparison reported zero differences and caught all four deliberate alterations. The regenerated initial review archive matches the previous one byte for byte.

For the full-domain runs, export `target/release/krk_daniel --quarter graph` after `cargo build --release`. Follow the [previous quarter-board reproduction](quarter-review-preflight-repairs-2026-12-01.md) using the two B1 checker hashes above. Keep the frozen Grok adapter and the copy with the recorded step-label patch separate. [Machine-readable results](evidence/selector-exception-repair-2026-12-01/results.json)

Claude Code's reciprocal audit of these program hashes is pending before the separate Gemini review.
