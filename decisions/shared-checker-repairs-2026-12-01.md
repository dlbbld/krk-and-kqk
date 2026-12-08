# Shared checker repairs and quarter-board step labels, 1 December 2026

The review programs are from `7a41055e6ce8bcb0ee736f4fac1c81cf8a4c120e`. The three chess labels changed at `970a2904ed1a5c958729d3f1aa303e47f374c2d4`, runtime identity `443117dacc17f82e`. The illustrated-game pins and remaining checks were updated at `90d7fb2effcea361f18a09729a56dcfe5e1c5e83`. The prior reviewed runtime was `aea0023ce999e372` at `9985510764eefad40732144ffc4c446e53760473`. Codex carried out the implementation and verification.

## Follow-up findings

| Finding | Verified result |
| --- | --- |
| F1. Stated mate at stalemate | With White Kh6 and Ra1 against Kh8, the paired comparator rejects `Rg1` declared mate, reports one wrong ending and accepts `Ra8#`. |
| F2. Findings reachable through a cycle | From each of the two rook-shuttle starts, the instruction gap is counted in either ordering of the roots. Masks propagate backwards until every predecessor has all findings reachable from it. |
| F3. Empty start file | The blind checker exits 1, reports zero starts and incomplete coverage, and leaves the maximum undefined. |
| F4. Black-only repetition | The regression returns a failed start solely by threefold repetition. Across all branches Black's maximum is three occurrences and White's is two. The earlier audit reply now gives the witness. |
| F5. Program provenance | The adoption record, implementation reply and evidence directory now identify Claude's program commit as `0f87506e59b299825a1af3e5f026bc8d242c8a4a`. The archived measurements retain their original bytes. |

[Executable regression tests](../tests/test_review_checker.py) · [Observed controls](evidence/shared-checker-repairs-2026-12-01/controls.json) · [Original follow-up findings and positions](shared-review-checker-followup-2026-12-01.md)

| File | Raw SHA-256 on LF checkout |
| --- | --- |
| `tools/review_checker.py` | `c33f55ae4bca31382ab87973e87d5951b0d86193768594a02e05f0a62113a21d` |
| `tools/review_paired_compare.py` | `fd2351ff17ede3871736727aa45fe6dd8533c8f744e76c12804c7a8fae852a10` |
| `tests/test_review_checker.py` | `5a63b841b041cd554561bd80fedf128e2547d6a9a2fd3bc6633c123148b7c807` |

## Chess and review results

The only runtime source edits were the labels `3.2(1)`, `5.R2(1)` and `5.F2(1)` in the quarter-board controller. Comparing both versions' complete graph exports row for row found 5,280 edge rows for the first label and four each for the other two. Every difference outside the three source headers was the addition of `(1)` in that edge's label field. [Graph hashes and counts](evidence/shared-checker-repairs-2026-12-01/graphs.json)

| Frozen reviewer program | Legal starts | Maximum White moves | Paired states | Distinct author nodes covered |
| --- | ---: | ---: | ---: | ---: |
| Gemini instruction-first KRK half | 175,168 | 37 | 313,984 | 242,840 |
| Gemini high-level KRK half | 175,168 | 37 | 313,984 | 242,840 |
| Grok KRK half | 175,168 | 37 | 313,984 | 242,840 |
| Grok KRK quarter | 175,168 | 36 | 176,672 | 176,672 |
| Grok KQK Knight Follow | 144,508 | 31 | 288,336 | 195,148 |

All ten blind-checker tables matched the previous independently reproduced tables byte for byte. The project comparator also checked the fresh author graphs directly against Grok's frozen tables for all three methods. Every permitted move, every starting length and every rule number agreed.

Pairing the quarter-board graph with the **original** pilot adapter found 1,880 omitted first-step labels and zero other differences. The previous graph had 432 such differences under rules 1.1 and 2.1. A temporary adapter copy supplied step 1 for the five numbered manoeuvres after computing the frozen program's one-move flag. With that copy, every paired state agreed, and the two blind tables and findings file were byte-identical to the original adapter's results. The archived selector and adapter retain their original bytes. [Adapter patch](evidence/shared-checker-repairs-2026-12-01/grok-quarter-steps.patch) · [Run results](evidence/shared-checker-repairs-2026-12-01/comparisons.json)

## Reproduction

Use the committed source and Python with python-chess. Run the local controls and build the three graphs. With the documented [pilot procedure](shared-review-checker-2026-12-01.md#reproduce), run the blind checker and paired comparator on each frozen selector. For the additional numbered quarter-board comparison, apply the saved patch to the adapter in a disposable checkout. For the direct Grok comparisons, decompress both TSVs from each method's frozen workspace and pass them to `tools/high_level_review_compare.py`.

```sh
python -m unittest discover -s tests
cargo test --release
cargo build --release
target/release/krk_daniel --half graph > krk-half.tsv
target/release/krk_daniel --quarter graph > krk-quarter.tsv
target/release/kqk_daniel --knight-follow graph > kqk-knight-follow.tsv
python tools/live_checks.py
```

The five illustrated-game checks passed, including 444 White choices and their exact rule labels in 50 games. The longest PGNs round-tripped from Markdown and PDF for all three methods. The rebuilt quarter-board companion retained its 15 pages. The extracted text agreed with the earlier PDF after accounting for the added step numbers. The quarter-board method book's graph checker found zero differences. The method-surface check passed, including rendered rule names, PGN annotations and all three generated manuscript appendices.

All 143 Python tests, including 43 checker controls, and all 75 Rust tests passed. Both document gates passed, all three isolated input packets built, and the default Lean build completed all 83 jobs. The old seven-case observation script produced the same output as the prior audited run.

All 20 live method checks passed. I exported fresh Lean tables and compared each of the three Lean methods by play with its new Rust graph. All three comparisons had zero differences, and each detected all four deliberate alterations. A clean TeX Live build of the paper produced 28 pages with resolved citations and references.

Claude Code's independent audit of the new Python hashes is pending under Daniel's reciprocal-review decision. No live AI run was launched.
