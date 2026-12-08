# Independent audit of the shared review checker, 1 December 2026

Reviewed head `97116fd1310c6b5637f80175fddabc597fa32c65`; runtime source identity `aea0023ce999e372`.  
Base `3ebdb4b109ccd807d52211cdbe17c7bcb09878cb`; pilot `20af96e31256dcabc828753c8167b784148fa08b`; pilot runtime source identity `d3244f69d707d36c`.

**Verdict: changes requested before the first live run.** All five frozen selectors reproduced their chess results. Deliberately faulty inputs exposed false wins, lost findings and incorrect equivalence verdicts. These findings concern the coordinator’s programs. The independent half-board verdict at `3323d740` used its own checker.

## Findings

**C1. A claimable threefold repetition is scored as a forced mate.** In `tools/review_checker.py` lines 454–460, the checker computes board history after assigning per-start lengths. The success count and exit status never use that history. From `7k/8/6K1/8/8/8/8/5R2 w - - 0 1`, play `1. Rf2 Kg8 2. Rf1 Kh8 3. Rf2 Kg8 4. Rf1 Kh8`. The initial board occurs for the third time, with memory values 0, 2 and 4. Black could claim the draw when announcing the final reply. Expected: one failed start, a dash in the length table, undefined all-start maximum and nonzero exit. Observed: history correctly says 3; the checker exits 0, gives one successful start and publishes 5 as its maximum. The existing test at `tests/test_review_checker.py:102` expressly expects length 5. Reconcile the interface’s “without failing the start” wording with stage two, which calls a third occurrence a failure. Test the actual per-start verdict for White- and Black-turn repetitions, plus a second occurrence that still wins.

**C2. A faulty selector can prevent the checker from returning a verdict.** `tools/review_checker.py:122` expands every distinct board and memory before testing draws or the fifty-move limit. Use the same rook shuttle, increment its memory on every move and defer mate until the counter reaches a trillion. The instrumented control stopped at **105 completed White turns**, when the selector was still being called on this repeating line. A draw was already claimable after four. Without the diagnostic guard, every increment creates another state. Bound this case during exploration and retain a failure witness. A finite proof for correct selectors does not bound the faulty inputs the reviewer is supposed to diagnose.

**C3. One losing reply hides findings on its siblings.** At `tools/review_checker.py:192` and lines 232–239, a White option with any rook capture is marked failed, and the aggregation skips the flags of its remaining children. From `8/8/8/4k3/R7/8/8/K7 w - - 0 1`, play `1. Re4+`. Black can capture on e4 or escape to d5, d6, f5 or f6. The control returns an instruction gap after each escape. Expected: one start affected by piece loss **and** one by gap. Observed: one by loss, zero by gap, even though a gap witness exists. Propagate every explored child’s findings regardless of the outcome of another reply.

**C4. The paired comparator can certify absent coverage or overlook different instruction fields.** At `tools/review_paired_compare.py:189`, the success flag tests only the recorded differences. Removing the root marks from a three-node control graph gives **zero paired starts, three uncovered nodes and complete equivalence true**. With the roots restored, changing the selector’s first `Rf2` to require mate when `…Kg8` is legal also produces complete equivalence. The terminal check at line 159 handles only the opposite direction. An explicit author manoeuvre step 1 against a selector returning no step likewise reports agreement at line 147. Require coverage before certifying it, distinguish missing from explicit step labels wherever the source distinguishes them, and check both stated endings. The separate per-start and blind reports remain necessary; the paired program’s own verdict must state the scope it established.

**C5. Two legitimate continuations of the same move cannot be compared.** At `tools/review_paired_compare.py:140`, pairing stops if either side has more than one continuation under the same move and rule. From the rook-shuttle FEN above, the control permits `f1f2` under `T.wait` with either counter 1 or 3. Both continuations eventually mate, at different lengths. Generate the author graph from that selector and compare it with itself. Expected: equivalence. Observed: one paired state, four author nodes left uncovered and a difference reporting “author 2, selector 2”. Pair the alternative continuations by their future behaviour, allowing different memory representations and option order.

**C6. A legal Python selector can fail to load.** `tools/review_checker.py:52` executes the reviewer module without registering it in `sys.modules`. The control uses `from __future__ import annotations` and a frozen dataclass with a `phase: str` field for memory. At `7k/8/7K/8/8/8/8/R7 w - - 0 1`, its only move is the legal `Ra8#`. Both tools use this loader. The measuring command exits 1 with a dataclasses `AttributeError` before it sees the board. The frozen-program adapter registers its module, so the successful pilot runs bypass this failure. Add a direct-file CLI control for this supported memory type.

**C7. Diagnostic evidence can omit required findings.** At `tools/review_checker.py:170`, a stalemate under an explicit reply expectation records only stalemate. From the same corner FEN, `1. Rg1` leaves Black without a legal reply. Expected: one chess failure and one instruction/continuation mismatch; observed: one and zero. At line 119, six distinct mates that require a reply give six affected starts but only five retained witnesses and no complete findings file. At `tools/review_paired_compare.py:105`, a selector gap at the root gives one paired state and **zero rows** in the requested state trace. Keep the small summary, retain a complete machine-readable record, and ensure gap states have rows.

## Positive reproductions

The audit ran under WSL with Python 3.14.4 and python-chess 1.11.2. Fresh release binaries exported all three author graphs with source `aea0023ce999e372`. Removing only the first source-header line yielded the same SHA-256 as the corresponding pre-comment-correction graph for each method.

| Frozen selector | Legal starts | Maximum White moves | Distinct board–move pairs | Paired states |
| --- | ---: | ---: | ---: | ---: |
| Gemini half-board, instruction-first | 175,168 | 37 | 216,344 | 313,984 |
| Gemini half-board, high-level | 175,168 | 37 | 216,344 | 313,984 |
| Grok half-board | 175,168 | 37 | 216,344 | 313,984 |
| Grok quarter-board | 175,168 | 36 | 508,056 | 176,672 |
| Grok Knight Follow | 144,508 | 31 | 461,648 | 288,336 |

For each selector the adopted checker reproduced every frozen per-start length, root move set, and reached board’s move/rule set. For the instruction-first selector the audit rebuilt those two comparison tables from its archived independent graph. All five fresh results agreed with the author’s graphs using both the board comparator and the paired comparator. Each paired run covered every author node. The original pilot and the adopted checker also produced identical half-board per-start and reached TSV bytes for the frozen instruction-first selector.

The quarter-board controls that drop a move, relabel a rule or change a continuation each produced exactly one difference. [Full-domain and mutation results](evidence/shared-checker-audit-2026-12-01/positive-results.json)

The repository’s 118 Python tests, 75 Rust tests, documentation gate and original 16 pilot controls passed. The three staged packets built from the reviewed head. Each initial archive contained only `instructions.md`, `prompt.md` and the identical neutral interface, with matching manifest hashes. The live timing and token-saving estimate remains unmeasured. This audit used local programs and frozen reviewer files throughout.

## Audited identities and reproduction

| File | Raw SHA-256, LF checkout |
| --- | --- |
| `tools/review_checker.py` | `c2fde89711b8dec3851ea0e52bd28d71e9fbb25534ce9397d6eeb6413b1ee696` |
| `tools/review_paired_compare.py` | `029570b61479699390427db8c61da1372eb2b6c4a6803c4b7d084b91135b1eee` |
| `tests/test_review_checker.py` | `45f1bce93aacd104a8ef83353fa1e0f010b454ddc247c78881487bcf56621e4f` |

Run the following from the repository root with python-chess installed. The observation program runs the checker CLI in temporary directories and exercises the paired comparator with small exported graphs. Its output records the observed behaviour of the audited hashes. [Observed controls](evidence/shared-checker-audit-2026-12-01/observations.json) · [Pilot reproduction procedure](shared-review-checker-2026-12-01.md#reproduce)

```sh
python decisions/evidence/shared-checker-audit-2026-12-01/observe.py
```
