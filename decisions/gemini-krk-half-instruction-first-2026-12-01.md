# Gemini instruction-first review of KRK half-board, 1 December 2026

Reviewed commit `3323d740f0835c6ad8e8fd0fa4632f35b09937cf` on `codex/post-0.8.0`  
Runtime source identity `d3244f69d707d36c`  
Reviewer Gemini 4 Carbon High (`gemini-4-carbon-high`, high effort). Coordinator Codex.  
**Verdict: approve KRK half-board.** The exhaustive comparison found agreement on every reachable move, selecting rule, Black reply, successor behaviour and per-start longest length. There is one non-blocking finding in two Rust comments.

## H1. Two phase-zero comments reverse the rule numbers

The comments at lines 234 and 253 of `src/krk/half.rs` assign 0.1 to kings sharing a rank and 0.2 to kings sharing a file. The playing instructions assign 0.1 to a shared file and 0.2 to a shared rank. At `k1K5/3R4/8/8/8/8/8/8 w - - 0 1`, the kings share rank 8. The expected move is `d7d6` under 0.2(1). Both selectors return it. Codex reproduced the production output with the following command. [Rust comments at the reviewed revision](https://github.com/dlbbld/krk-and-kqk/blob/3323d740f0835c6ad8e8fd0fa4632f35b09937cf/src/krk/half.rs#L230-L254)

```sh
cargo run --quiet --release --bin krk_daniel -- --half moves 'k1K5/3R4/8/8/8/8/8/8 w - - 0 1'
```

**H1 closed.** Commit `ed5d54f3` corrected the two Rust comments. Claude Code compared the graphs of all three methods before and after the correction. Every byte following the source-identity header matched. [Correction and graph comparison](krk-half-comment-correction-2026-12-01.md)

## Independent reading and measurement

Gemini received the selected playing instructions and the neutral review prompt in a fresh Antigravity CLI 1.5.18 profile. It used Python 3.14.4 and python-chess 1.11.2 for ordinary chess mechanics. The filesystem probe confirmed read-only inputs and no access to the checkout or previous review workspaces. A separate tool-terminal probe confirmed that commands ran in a network namespace distinct from the provider connection. The coordinator resumed the same conversation after an initial turn went 20 minutes without saving an artifact. All eight half-board dispatches used Carbon High. Public evidence includes the prompts, sanitized tool-access records and execution receipts. [Preflight](evidence/gemini-strict-three-2026-12-01/preflight) · [Model receipts](evidence/gemini-strict-three-2026-12-01/krk-half/access/model-receipts.json)

Gemini interpreted rule 1.1 as minimizing rank or file cage depth among eligible safe rook moves. It preserved both choices when two directions were available and remembered the direction selected. It highlighted the nonempty cage required on entry to phase two and the adjacency needed to define the king-approach square. The exhaustive run found no reachable violation of either premise. Its player-burden assessment identifies the calculations required to choose a cage and the need to remember direction and manoeuvre step. [Frozen reading](evidence/gemini-strict-three-2026-12-01/krk-half/initial/reading.md) · [Player-burden assessment](evidence/gemini-strict-three-2026-12-01/krk-half/initial/usability.md)

| Blind result | Count |
| --- | ---: |
| Legal White-to-move starts with halfmove clock zero and no castling rights | 175,168 |
| Starts mating against every legal Black reply and under every allowed White choice | 175,168 |
| Sum of per-start longest lengths, in White moves | 3,178,180 |
| Mean per-start longest length | 18.143611 |
| Maximum per-start longest length | 37 |
| Starts with a draw, instruction gap, one-move-claim violation or continuation mismatch | 0 |

The coordinator ran the frozen checker offline. Its six positive and negative controls covered a successful run, a failed branch alongside a winning one, cycles, second versus third board occurrences on both turns across different method memories, the fifty-move boundary, and propagation of instruction findings through shared subtrees. All passed. The coordinator also replayed all five sample games (54 White moves), recounted the original per-start data and verified every rule label in the 73-ply longest witness beginning at `8/8/8/8/8/1k6/8/K1R5 w - - 0 1`. [Controls](evidence/gemini-strict-three-2026-12-01/krk-half/control-execution/run.log) · [Blind assessment](evidence/gemini-strict-three-2026-12-01/krk-half/blind-assessment/measurement.md) · [Longest witness](evidence/gemini-strict-three-2026-12-01/krk-half/blind-data/longest-witness.pgn)

## Comparison after the blind freeze

| Compared item | Count | Disagreements |
| --- | ---: | ---: |
| Per-start longest lengths | 175,168 | 0 |
| Paired states | 384,936 | 0 |
| White candidate sets and canonical rule/step labels | 313,984 | 0 |
| Black reply sets | 70,952 | 0 |
| Successor transitions, checked by future behaviour | 643,944 | 0 |

The 26 rule and manoeuvre-step labels map one to one. For example, Gemini's `0.2.1` denotes the author's `0.2(1) Prepare rook waiting move`. The project comparator separately matched all 216,344 distinct board–move pairs, their parent rule numbers and all per-start lengths. That additional check groups memories by board. The paired-state run supplies the evidence for agreement across different memory representations. [Gemini comparison](evidence/gemini-strict-three-2026-12-01/krk-half/comparison-assessment/comparison.md) · [Paired counts](evidence/gemini-strict-three-2026-12-01/krk-half/comparison-data/comparison-summary.json) · [Project comparator](evidence/gemini-strict-three-2026-12-01/krk-half/coordinator-checks/comparator.json)

## Frozen evidence and reproduction

| Artifact | Git commit |
| --- | --- |
| Initial rule account | `9a88b9a5` |
| Independent selector | `0430e0f7` |
| Completed initial stage, games and access record | `072b69d9` |
| Measurement harness before exhaustive execution | `85a0a501` |
| Original blind results | `59e68ce4` |
| Blind assessment before author access | `e89ac16d` |
| Comparison harness before full execution | `c6cd0af7` |
| Full paired output | `ded96a1b` |
| Gemini's final assessment | `6caf6cb9` |

From the repository root, run the following to verify each frozen snapshot and reconstruct the hashes of the original output files. Large files, including the full 384,936-row paired-state trace, are kept as lossless gzip parts. Each index gives the reconstruction command and SHA-256.

```sh
python3 decisions/evidence/gemini-strict-three-2026-12-01/preflight/verify-retained.py krk-half
```

The original commands, UTC timing and exit codes accompany the [blind execution](evidence/gemini-strict-three-2026-12-01/krk-half/measurement-execution/receipt.json) and [paired execution](evidence/gemini-strict-three-2026-12-01/krk-half/comparison-execution/receipt.json). For the latter, the coordinator built the packet's production source and generated the author graph with `krk_daniel --half graph`. Its raw SHA-256 is `a34dcc8c84ff5c33989a0ec2fa839196ea64a7eb04ae15ec4f8480d519b023a5`.

Daniel closed this round after KRK half-board. The quarter-board session produced an access record before its quota interruption. Its retry was cancelled before further work. KQK Knight Follow was never started. This verdict covers the standard half-board method on the stated starting domain.
