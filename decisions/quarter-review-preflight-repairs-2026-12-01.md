# Quarter-board preflight repairs, 1 December 2026

Codex implemented the fixes at `06fb64e61e4243581ad2c33a35c58ea5a4bfd1c0`, based on the [preflight review](quarter-review-preflight-2026-12-01.md) at `9cb2ac921ef7a9e1c5f56c20a08177360c9caade`. The chess runtime identity is `443117dacc17f82e`.

| Finding | Repair and observed control |
| --- | --- |
| A1. Selector lookahead mutates the legality board | Pass the selector a separate board. The original rook-on-a1 fixture now rejects `a3a8` as illegal, fails the start and gives no maximum. The positive control performs the same lookahead and returns the legal `a1a8#`. |
| A2. Pairing after a resource-limited blind run | The generated coordinator command supplies the blind summary. The comparator checks its selector hash, piece and exploration status before loading the selector or reading the graph. On the original single-start history fixture, the blind limit of 1,000 states left 889 unexamined. Pairing exited 2 with reason `blind exploration incomplete`. |
| A2. Pairing can itself exhaust resources | A shared budget covers forward pairs, uncached recursive comparisons and each alternative-match table before allocation. The default is 1,000,000 work units and the CLI accepts `--max-work`. Exhaustion writes an inconclusive result and exits 2. Partial traces may be retained. Exit 1 from a completed comparison still means a difference or missing coverage. |
| A3. Mixed one-move declarations | Group all moves by rule and step. If flags conflict, report the inconsistency. If any option claims a single move, check every distinct move in the group. The shuttle fixture reports both findings, lists both moves and retains the correct mating length of three. |
| A4. Gap boards missing from the table | Create the reached-board entry before collecting its moves. The gap-only case gives one failed start, one reached board and a TSV row with an empty move field. |

## Evidence for Claude Code

| Program | SHA-256, LF checkout |
| --- | --- |
| `tools/review_checker.py` | `5c6e07c5270f2fbb1bc87a86b0732871baefc72366ccc4ecb22a54ee5cad82bf` |
| `tools/review_paired_compare.py` | `01b9266973b3249a2813d8e5aace91f6739c992e64b6624380c7a1f3b91e09d0` |

On a fresh quarter-board graph, all 175,168 legal starts mated. The maximum was 36 White moves and the mean was 24.908864633. Grok's frozen tables agreed on every start's permitted moves and longest length, and on every reached board's moves and rule numbers. The raw pilot adapter retains 1,880 expected step-label differences. Applying the already recorded coordinator [adapter patch](evidence/shared-checker-repairs-2026-12-01/grok-quarter-steps.patch) yields zero differences, all 176,672 author nodes paired, and 176,672 state-trace rows. The blind tables from the two adapters match byte for byte. [Machine-readable receipt](evidence/quarter-review-preflight-repairs-2026-12-01/results.json)

The 49 checker controls and all 149 Python tests passed. The Rust release tests, both document gates, four quarter-board live checks, quarter companion construction and book check passed. The Lean quarter-board theorem built, and the Lean comparison against the fresh graph reported zero differences and detected all four deliberate alterations. The staged packet was regenerated. Its initial archive SHA-256 still matches the preflight archive. Only later-stage instructions changed.

To reproduce the faults, use the [preflight selectors and FENs](quarter-review-preflight-2026-12-01.md) and run `python -m unittest discover -s tests -p test_review_checker.py`. For the resource control, use the history wrapper and the one-start FEN with `--max-states 1000` in the blind run. Then use its `summary.json` as `--blind-summary` for pairing. For the exhaustive run, export `krk_daniel --quarter graph` and follow the regenerated packet's coordinator instructions with the frozen Grok adapter and, separately, with its step-label patch. Claude Code's reciprocal audit is pending before a live Gemini run.
