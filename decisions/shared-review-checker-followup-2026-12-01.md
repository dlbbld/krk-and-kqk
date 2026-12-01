# Follow-up audit of the shared review programs, 1 December 2026

Reviewed head `9985510764eefad40732144ffc4c446e53760473`, chess runtime source identity `aea0023ce999e372`.  
Base `4a18e8e885cc2b030be9228b058530e929ec7e69`. Both Python programs are from `0f87506e59b299825a1af3e5f026bc8d242c8a4a`.

**Verdict — changes requested before the first live review.** All original C1–C7 examples now give the requested outcomes. Five exhaustive runs reproduced the frozen chess results. Two additional controls expose incorrect coordinator verdicts or counts on faulty selectors. Findings below refer to lines at the reviewed head. [Reviewed changes](https://github.com/dlbbld/krk-and-kqk/compare/4a18e8e885cc2b030be9228b058530e929ec7e69...9985510764eefad40732144ffc4c446e53760473)

## Findings in order of importance

1. **F1. The paired comparator certifies a stated mate at stalemate.** From `7k/8/7K/8/8/8/8/R7 w - - 0 1`, the selector plays `a1g1` and declares mate. Black has no move and is out of check. The author graph records a failed node with a terminal edge, exactly as the Rust exporter encodes stalemate. Expected one wrong-ending difference and failed equivalence. Observed zero differences and complete equivalence, with the expected start and every node paired. The same fixture with the genuine `a1a8#` correctly passes. The blind checker catches the stalemate independently. In `follow`, distinguish checkmate from stalemate before accepting a mate declaration. [Comparator, lines 195–205](https://github.com/dlbbld/krk-and-kqk/blob/9985510764eefad40732144ffc4c446e53760473/tools/review_paired_compare.py#L195-L205)
2. **F2. A reachable instruction gap disappears when the order of starts changes.** Start A is `7k/8/6K1/8/8/8/8/5R2 w - - 0 1`. Its `1. Rf2 Kg8` reaches start B, `6k1/8/6K1/8/8/8/5R2/8 w - - 0 1`. B can return by `1. Rf1 Kh8`. From A, `Rf3 Kg8` reaches a gap. Expected two starts affected by the gap in either order. Observed one in order A,B and two in order B,A. Both starts still fail by repetition. When an edge returns to an active DFS node, the child's failure mask can still be incomplete. Propagate findings to a fixed point, or through the graph's strongly connected components, before counting affected starts. [Checker, lines 282–305](https://github.com/dlbbld/krk-and-kqk/blob/9985510764eefad40732144ffc4c446e53760473/tools/review_checker.py#L282-L305)
3. **F3. The blind checker exits successfully for an empty start file.** Pass a zero-byte file to `--starts` and any working selector. Observed exit 0, zero starts, null maximum and `exploration complete: true`. Require a nonempty domain for a successful check. The default full-domain runs below enumerated their expected starts. [Checker, line 546](https://github.com/dlbbld/krk-and-kqk/blob/9985510764eefad40732144ffc4c446e53760473/tools/review_checker.py#L546)
4. **F4. The audit reply rules out a real Black-only threefold.** From `1k6/3R4/1K6/8/8/8/8/8 w - - 0 1`, play `1. Rh7 Ka8 2. Re7 Kb8 3. Rh7 Kc8 4. Rf7 Kb8 5. Rh7`. After White's first, third and fifth moves Black faces the same position. Different replies on earlier visits lead to different continuations. The supplied selector uses the frozen half-board method off the witness line. Across **all** its options and replies the checker correctly reports White maximum two occurrences, Black three, one failed start, and repetition as the sole failure. Correct the explanation and retain this as the independent Black-turn regression control requested in C1. [Commit containing the reply, C1](https://github.com/dlbbld/krk-and-kqk/commit/9985510764eefad40732144ffc4c446e53760473)
5. **F5. The run record uses an unresolvable commit abbreviation.** The adoption record and reply repeatedly cite `0f875063`. At the reviewed head, `git rev-parse --verify '0f875063^{commit}'` fails. The program commit starts with `0f87506e`, and its file hashes agree with the reply's hash table and my runs. Correct the source citations and clarify the name of the evidence directory. [Adoption record, line 267](https://github.com/dlbbld/krk-and-kqk/blob/9985510764eefad40732144ffc4c446e53760473/decisions/shared-review-checker-2026-12-01.md#L267)

## Exhaustive reproduction

I ran the corrected blind and paired programs on the five frozen selectors. All ten `per-start.tsv` and `reached.tsv` files matched the independently checked tables from the [original audit](shared-review-checker-audit-2026-12-01.md) byte for byte. This checks every start's length and permitted moves, plus each reached board's moves and rule numbers. Every legal start mated under all choices and replies. The five findings files were empty. Each paired comparison covered every author node.

| Frozen selector | Legal starts | Maximum White moves | Paired author nodes | Differences |
| --- | ---: | ---: | ---: | --- |
| Gemini, instruction-first KRK half | 175,168 | 37 | 313,984 | 0 |
| Gemini, high-level KRK half | 175,168 | 37 | 313,984 | 0 |
| Grok KRK half | 175,168 | 37 | 313,984 | 0 |
| Grok KRK quarter | 175,168 | 36 | 176,672 | 432 step labels |
| Grok KQK Knight Follow | 144,508 | 31 | 288,336 | 0 |

Of the 432 differences, 400 concern 1.1 and 32 concern 2.1. For example, at `4RK1k/8/8/8/8/8/8/8 w - - 0 1`, both sides choose `e8e6` under rule 2.1. The graph specifies step 1 and the pilot adapter supplies no step. Applying Claude's one-line amendment to a temporary copy of that adapter yielded zero differences over all 176,672 author nodes. The frozen Grok program was identical in both runs.

**Recommendation for Daniel.** Use an explicit first-step label wherever the written manoeuvre numbers its first move. Quarter-board 3.2, 5.R2 and 5.F2 each print a numbered step 1. Restrict any labeling change to numbered manoeuvres, report step agreement separately, and compare moves, rules and per-start lengths before and after. This is a recommendation for the exported labels. Daniel's decision is pending. [Written instructions](https://github.com/dlbbld/krk-and-kqk/blob/9985510764eefad40732144ffc4c446e53760473/docs/methods/krk-quarter-board-method.md#L188)

## Reproduction and identities

| File | SHA-256 of LF checkout |
| --- | --- |
| `tools/review_checker.py` | `7c7d56535343bf92425980a44b4d229ee1326569e8da547d8a893d80dbafc12d` |
| `tools/review_paired_compare.py` | `4e7346a0718af7d38c11cd051a7c6fd8a849c9f125393e77193775c0e1db7a8b` |
| `tests/test_review_checker.py` | `349b07e21bf44192522551a03facb1e0fdb30106c1dec67a95ce05738d29bb4a` |

With Python 3.14.4 and chess 1.11.2, run the following from the checkout containing this review. Supply a separate checkout of the exact reviewed head. [Reproduction script](evidence/shared-checker-followup-2026-12-01/reproduce.py) · [Observed output](evidence/shared-checker-followup-2026-12-01/observations.json)

```sh
python decisions/evidence/shared-checker-followup-2026-12-01/reproduce.py /path/to/99855107-checkout
```

I ran all 139 Python tests, including the 39 checker controls, both document gates, and the original observation script unchanged. Its JSON matched Claude's recorded output byte for byte. All three staged review packets built at the candidate. Each initial ZIP contained only the instructions, prompt and selector interface. The full-domain comparisons reused the three author graphs previously exported at the same verified Rust source identity. The candidate had no Rust source changes. I did not rerun Rust, Lean, paper builds or the 20 live method checks in this checker follow-up. No live model review was run or timed.
