# Final Access and Environment Addendum: Stage Three Completion

**Document Version:** 1.0 (Final Review & Deliverables Completion)  
**Date:** 2026-11-18  
**Stage:** Stage Three, Code-Aware Author Comparison & Final Assessment  
**Candidate Commit:** `8cd7d8c8a512ec7efbe200151825634d2599ccd5`  
**Runtime Source Identity:** `f22ca3c8c77ccf8d`  
**Prior Access Records:**
- [/work/access.md](file:///work/access.md) (Stage 1 initial reading)
- [/work/access-implementation.md](file:///work/access-implementation.md) (Stage 1 implementation and games)
- [/work/access-v2.md](file:///work/access-v2.md) (Stage 1 selector review)
- [/work/access-measure.md](file:///work/access-measure.md) (Stage 2 harness preparation v1)
- [/work/access_measure_v2.md](file:///work/access_measure_v2.md) (Stage 2 harness preparation v2)
- [/work/access_measure_v3.md](file:///work/access_measure_v3.md) (Stage 2 harness preparation v3)
- [/work/access_measure_v4.md](file:///work/access_measure_v4.md) (Stage 2 harness preparation v4)
- [/work/access-assessment.md](file:///work/access-assessment.md) (Stage 2 measurement assessment)
- [/work/access-comparison.md](file:///work/access-comparison.md) (Stage 3 comparator preparation)

---

## 1. Execution of Frozen Comparator by Coordinator

The coordinator executed the frozen comparator [comparison_v2.py](file:///work/comparison_v2.py) across the full state space. The retained execution logs, outputs, and status records are stored under [/work/comparison-results/](file:///work/comparison-results/).

### Execution Profile:
- **Sandbox Technology:** `bwrap` (Bubblewrap) under Ubuntu WSL.
- **Isolation Parameters:** `--unshare-user`, `--unshare-pid`, `--unshare-net`, `--new-session`, read-only bind mounts of system and review inputs, tmpfs `/tmp`.
- **Command:** `python3 -u comparison_v2.py --author-graph /work/author-comparison/author-graph.tsv.gz --per-start-results /work/independent-results/full-corrected-v4/per-start.jsonl.gz --summary-output /work/comparison-summary.json --states-output /work/comparison-states.jsonl`
- **Execution Timing:** Started `2026-11-18T07:24:37Z`, Finished `2026-11-18T07:29:34Z` (Wall duration: ~296.80s; reported harness duration: `296.31s`).
- **Peak RSS:** `540.12` MiB (`ru_maxrss / 1024.0` in Linux).
- **Exit Code:** `0` (Successful completion).
- **Source Integrity:** Verified unchanged before and after execution (`source_unchanged: True`).

---

## 2. Clarification on Workspace Networking vs. Coordinator Execution

To ensure complete accuracy across all records:
- **Live Gemini Workspace:** Retains provider-level networking (filesystem and PID isolated; external URL and MCP requests are denied by sandbox constraints). Section 2 of [access-assessment.md](file:///work/access-assessment.md) erroneously stated that the live workspace was network-disabled.
- **Coordinator Program Executions:** ONLY the coordinator's program executions of frozen code (including the full measurement runs in [/work/independent-results/](file:///work/independent-results/) and the comparison run in [/work/comparison-results/](file:///work/comparison-results/)) are executed in an entirely network-disabled bubblewrap environment (`--unshare-net`).

---

## 3. Observable Model, Provider, and Environment

- **Model:** Gemini 3.8 Flash (High reasoning / thinking enabled)
- **Provider:** Google / Google DeepMind
- **Host Platform:** Linux x86_64 workspace (`/work`)
- **Python Version:** Python 3.14.4
- **Chess Engine / Library:** `python-chess` mounted at [/work/chess/](file:///work/chess/) (used strictly for move legality, FEN representation, and checkmate/stalemate detection).
- **External Tools / Models:** No external engines, tablebases, network retrieval, subagent delegation, or model switching were used.

---

## 4. Final Deliverables Produced in this Stage

1. [/work/comparison.md](file:///work/comparison.md): Exhaustive code-aware comparison report detailing complete-domain metrics, coverage assessment, technical selecting-rule discrepancy analysis, and earlier scope records.
2. [/work/final-review.md](file:///work/final-review.md): Final evaluation delivering three distinct verdicts (Understanding, Independent Play/Derivation, Readability/Player Obligations), reconciling initial findings, and providing exact instruction editorial suggestions.
3. [/work/longest-game.pgn](file:///work/longest-game.pgn): Formally verified, rule-annotated PGN representing the universal longest game (FEN: `8/8/8/8/8/R7/2k5/K7 w - - 0 1`, length 37 White moves, 73 plies).
4. [/work/check_longest_pgn.py](file:///work/check_longest_pgn.py): Conversion and validation script asserting that [longest-game.pgn](file:///work/longest-game.pgn) is 100% legal, matches start FEN, and terminates in checkmate.
5. [/work/access-final.md](file:///work/access-final.md): This access, environment, and cryptographic manifest record.

---

## 5. Complete Cryptographic Manifest

### 5.1 Final Review Deliverables
| File | SHA-256 Hash |
| :--- | :--- |
| [/work/comparison.md](file:///work/comparison.md) | `4897357a907df190c92181cc4770af4693bc87d4f27bda6807bed58518fe8bb6` |
| [/work/final-review.md](file:///work/final-review.md) | `632988bb61a6f915f7db17353ed58d8d416ece1ee84e4772ef7234004d2ae6f7` |
| [/work/longest-game.pgn](file:///work/longest-game.pgn) | `dcbae3b23479dc2bc311b121df6eeb8037d28f31d223f179c399a62d5192c6a3` |
| [/work/check_longest_pgn.py](file:///work/check_longest_pgn.py) | `04819e4a9308e4ae5961c118d1b5963922d99f8a15677b7462804ed8cf2ac0a6` |
| [/work/access-final.md](file:///work/access-final.md) | *Current file* |

### 5.2 Comparison Implementation & Controls (v2)
| File | SHA-256 Hash |
| :--- | :--- |
| [/work/comparison_v2.py](file:///work/comparison_v2.py) | `225f9050d24aec39075823f1040f57a358a568692d0765b50f2388e7254f9478` |
| [/work/comparison_controls_v2.py](file:///work/comparison_controls_v2.py) | `d98d84999604411f386524673220d31dc7615522eef4eddeceb38fde174cb7dc` |
| [/work/comparison_control_output_v2.json](file:///work/comparison_control_output_v2.json) | `918a031a983ed6efe8ac37bb848d798901653c6941230ca9963bbdb0b9b3f279` |
| [/work/comparison-plan.md](file:///work/comparison-plan.md) | `4badad1b151aaf5fdf0b1659da823d268ffbc2da6d4af80af6d0660a9c7460f4` |
| [/work/access-comparison.md](file:///work/access-comparison.md) | `04d2f80108f0bc6560046c006f3b7ac2b7c99d5a7f7af8da5f9a0f2fdd773ed4` |

### 5.3 Author Disclosed Inputs ([/work/author-comparison/](file:///work/author-comparison/))
| File | SHA-256 Hash |
| :--- | :--- |
| [/work/author-comparison/03-compare.md](file:///work/author-comparison/03-compare.md) | `9210929e9c7b66358c12e44e3b6153b91eca6a8fbb6341d0e27d39fb2606df1f` |
| [/work/author-comparison/build-identity.json](file:///work/author-comparison/build-identity.json) | `2e5e41840457b229e11684f107f75c9768add9ccd54af3373b8bf1d479042466` |
| [/work/author-comparison/build.log](file:///work/author-comparison/build.log) | `242e540f3b2b3d984dd32cf9c75036df7c740cb6e59eafa7b73882c05c30b4bb` |
| [/work/author-comparison/input-hashes.json](file:///work/author-comparison/input-hashes.json) | `b395c386cf5d8b7e9cdd3cce99a0c2f65d968954b4ee71f12bbae171e2aed588` |
| [/work/author-comparison/author-graph.tsv.gz](file:///work/author-comparison/author-graph.tsv.gz) | `8c5b74ce89426cf19c62320c6500faf57f413d165ce58aa9291ca9a691cb7aed` |
| [/work/author-comparison/source/src/krk/half.rs](file:///work/author-comparison/source/src/krk/half.rs) | `1ccdf4ce4243c91fa9393180aed00c9a1d8998319955844121f1ac097149a0ae` |

### 5.4 Coordinator Comparison Results ([/work/comparison-results/](file:///work/comparison-results/))
| File | SHA-256 Hash |
| :--- | :--- |
| [/work/comparison-results/manifest.json](file:///work/comparison-results/manifest.json) | `26b38c2da26e2e5055b8e90e7195b6a38241cfd78f5aeaf5c36ca6d55d781b17` |
| [/work/comparison-results/status.json](file:///work/comparison-results/status.json) | `013599914d64bc36b840368945d123c57e1a2f71183adbc6d20eba026272df2b` |
| [/work/comparison-results/stdout.log](file:///work/comparison-results/stdout.log) | `9bd52a589c8a86f65c8786850b5f9cf682cfe6c55bfe263a462f6cd7c6288ced` |
| [/work/comparison-results/work/comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json) | `b44d93a0d5824b77e936623830689c6f36e6759456fc03178242b4101f9c25ac` |
| [/work/comparison-results/work/comparison-states.jsonl.gz](file:///work/comparison-results/work/comparison-states.jsonl.gz) | `b682306c3ae0258ad8668bcbe680a5236e6fb6eff046148582d8d7f41a948e0b` |

### 5.5 Independent Selectors
| File | Scope | SHA-256 Hash |
| :--- | :--- | :--- |
| [/work/krk.py](file:///work/krk.py) | Original Scope | `3380ed95bcf678cc16c955a2873bdd7fa8b1e216313db06f08e85bbd219390d1` |
| [/work/krk_v2.py](file:///work/krk_v2.py) | Revised Scope | `857e8832d90fcbf0a3ee4da7c784681c000e54fd1fd0916d1b009b7e4bca120b` |
| [/work/krk_v3.py](file:///work/krk_v3.py) | Corrected Scope | `d6d353c43f00c718f26663598fb222b2ae606524fd86f9537af88c7add8785d0` |

---

## 6. Review Completion Status

All evaluation stages—independent reading, independent implementation, bounded controls, exhaustive full-domain measurement, code-aware comparison against reference source and production graph, and final synthesis—are complete. All artifacts are committed and frozen.
