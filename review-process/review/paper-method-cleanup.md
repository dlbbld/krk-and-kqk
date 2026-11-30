# Independent review of the three-method cleanup

Reviewed head `84d1381793f4de7ba2113041952e937ab0e14ac6`, runtime source identity `1d9629b48765fa64`.
Cleanup base `f25e54887fe161ac5e866aa32c9732210d9c12b0`, runtime source identity `893b5879864c4c90`.

**Verdict: changes requested.** All three paper methods retain their instructions and play. A retired selector can silently measure another method, and several shared tools still report or require the former inventory.

Claude pushed three commits directly to `codex/post-0.8.0`: the removal (`c45ca44e`), illustrated-game provenance (`0f8f2350`), and checker whitespace (`84d13817`). The intervening commit from Daniel’s supplied `a5b62ebe` to the actual base records his disposition of the preceding Grok review. I reviewed an isolated, clean checkout of the completed head before merge to `main`.

## Findings in order of importance

1. **C1 — A retired Knight Push audit silently returns Knight Follow results.** In `src/bin/support/cli.rs:25–46`, an unrecognised selector goes into the positional arguments. The audit, graph and labels commands dispatch on the first argument and ignore the rest. Run `target/release/kqk_daniel audit --knight-push`. Expected a nonzero exit and no measurement. Observed exit 0, a Knight Follow audit of 144,508 starts and a 31-move maximum. The same ordering at tag `0.8.0` selects Knight Push and reports 30. Putting `--knight-push` first correctly exits 2, as do the retired queen half- and quarter-board selectors in either tested order. Reject unknown selectors in both positions and cover both orders. The queen validator also still advertises `--half` and `--quarter` in `python tools/kqk_validate.py --help`, although using either exits 2 (`tools/method_validate.py:29–40`).
2. **C2 — The current technical verification driver cannot complete on a clean tree.** `tools/stage_three_checks.py:62` requires seven graphs. `tools/live_checks.py` exports four, including the retained optional rook variant. After the live export, run `PYTHONPATH=tools python -c "import stage_three_checks as s; s.graphs()"`. All four files pass the root and failure checks, then the seven-graph assertion fails. The driver writes its intermediate `passed` flag before this call (`tools/stage_three_checks.py:87–94`), so an interrupted final verification can leave a positive-looking summary. Validate the exact current method names and mark overall success only after graph aggregation. If this driver is exclusively historical, identify its pinned checkout at its entry point and remove its claim to run current verification.
3. **C3 — Table 3 gives a Knight Follow node count from a different commit than its caption.** This predates the cleanup. In `paper/main.tex:682–687` and the linked paper PDF, the count is 195,148 and the cited source is `b18c781`. In a clean checkout of that commit, run `cargo build --release --bin kqk_daniel` and `target/release/kqk_daniel --knight-follow audit`. It reports **195,172** states and mean 14.382788496. The cleanup head reports **195,148** and 14.381792012. Both round to the printed 14.38 and both give 31. The other two table rows reproduce at their cited commits. Align the queen row and caption with one measured version, and regenerate the reading PDF. The 288,744 model pairs separately attributed to the old source are a different statistic.
4. **C4 — The graph fingerprint receipt certifies six graphs after comparing four.** Run `python tools/checks/method_graph_fingerprint.py --output /tmp/fp-a.json`, then repeat with `--compare /tmp/fp-a.json --output /tmp/fp-b.json`, using fresh paths. I got four method entries and the machine-readable field `all_six_graph_payloads_identical: true`, followed by “All six complete play graph payloads are identical.” The fixed field and message are in `tools/checks/method_graph_fingerprint.py:88–93`. Report the actual set compared.
5. **C5 — The three-method review packet tells the coordinator to run six tests.** Run `python tools/make_instruction_litmus.py --output /tmp/three-method-review` with a new output directory. Its ZIP, manifest and three method folders are correct. Its console message says six packets, and the generated README says six independent tests (`tools/make_instruction_litmus.py:129–131,212`). The documented current inventory check passes because it expressly *requires* the six-method heading (`tools/checks/method_surface_check.py:233–236`). Make the packet text and the check agree with the manifest.

**Handoff follow-up, separate from the merge findings.** I reproduced Claude’s explanation of the earlier packet false positive. In the quarter-board companion’s existing `Production source commit` field, substituting the synthetic 40-character value `aaaaaaaaaaaaaaaaaa33bbbbbbbbbbbbbbbbbbbb` in memory makes the high-level packet builder reject “measured figure '33'”. The scanner at `tools/prepare_high_level_review.py:154–155` recognises PGN provenance fields but scans the same metadata as prose in Markdown. All three unmodified high-level packets build at the reviewed head. A field-specific check would allow future hashes without weakening the checks on actual teaching text.

## Retirement and recovery

- The three retired methods’ rules, illustrated companions, PDFs, examples, production modules and dedicated tests are absent from the active method and runtime trees. Both rook selectors and the Knight Follow selector remain. The retained rook experiments are outside Daniel’s retirement decision.
- I followed the README’s `0.8.0` tree link and verified the remote `FROZEN.md`. The tag resolves to `50e15d3b5c856102269f6ab6964eaf8acab80592`. All **1,305 deleted paths** exist with the same Git mode and blob at that tag and at the actual base. In a separate checkout I built the archived queen executable and audited all three retired modes. Half-board, quarter-board and Knight Push each mated from 144,508 starts, with maxima 26, 30 and 30.
- Historical release and decision records, old mixed-method checkers tied to earlier runs, and source snapshots inside retained review evidence legitimately name the experiments. For example, the October stage-two record instructs the reader to use its retained commit for `method_spot_check.py`. Those archival references differ from the current commands and new receipts in C1, C2, C4 and C5.

## Chess, instructions and paper

All three playing-instruction files are byte-identical to the actual base. The three HTML books are unchanged. The 50 illustrated PGNs differ only in their source headers. The edited glossary retains the definitions used by the paper methods. The geometry verification description now reflects its remaining checker, and the Knight Follow controller edit changes a comment. All 22 local README links resolved, including rules, companions, paper, implementation and proofs.

| Paper method | Legal starts, all mating | Reached White boards | Distinct board–move pairs | Maximum White moves | Mean longest length |
| --- | ---: | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 | 175,168 | 216,344 | 37 | 18.143610705 |
| KRK quarter-board | 175,168 | 175,168 | 508,056 | 36 | 24.908864633 |
| KQK Knight Follow | 144,508 | 144,508 | 461,648 | 31 | 14.381792012 |

For **each** method the project comparator found zero missing or extra starts or reached boards, zero differences in permitted starting moves, zero differences in longest length per start, zero differences in permitted moves on reached boards and zero boards with differing rule numbers. Every per-rule count agreed. I checked both `passed` and `rule_numbers_agree` in each JSON result, since process success alone does not cover rule labels.

To reproduce, build with `cargo build --release --bins`. Export `krk_daniel --half graph`, `krk_daniel --quarter graph` and `kqk_daniel --knight-follow graph`. For each of `krk-half`, `krk-quarter` and `kqk-knight-follow`, extract the two baseline tables with the following commands in Bash, setting `m` to the method and `graph` to its fresh export.

```sh
d=decisions/evidence/grok-high-level-2026-11-30
for table in per-start reached; do
  git show "a5b62ebe:$d/$m/workspace/$table.tsv.gz" | gzip -dc > "/tmp/$m-$table.tsv"
done
python tools/high_level_review_compare.py --graph "$graph" \
  --per-start "/tmp/$m-per-start.tsv" --reached "/tmp/$m-reached.tsv" \
  --output "/tmp/$m-comparison.json"
```

All six uncompressed inputs matched their frozen SHA-256 manifests. The comparator groups moves by board across remembered states. As a separate check on the complete state graph, substituting the old source header into each fresh export reproduced its full SHA-256 in the baseline `author-provenance.json`. The source list shrank from 22 to 17. The identity changed, and every graph body remained byte-identical.

## Checks run

- Rust formatting, `cargo check --all-targets`, Clippy with warnings denied, release binary builds and `cargo test --all-targets` passed. The Rust suite ran 73 tests. The Python suite ran 96 tests. The complete `tests/evidence_harness.py` passed, including independent full-graph replay and 400 legal longest-line game replays for each of its four modes.
- `python tools/doc_gates.py` passed across 1,639 governing documents. The current surface check passed its three appendix comparisons and also reproduced C5. All 20 checks in `python tools/live_checks.py` passed, including both-turn board histories. I reproduced C2 by invoking the stage-three graph aggregation directly after the live export.
- The illustrated-game controller replayed **50 games and 444 annotated White choices** through to legal mate. The example checker replayed 87 of 87 games. All three HTML book checkers returned zero differences, including a separate KRK half-board run with the earlier 47-move graph.
- A clean `lake build` with Lean 4.36.0 completed all 83 jobs. I also built `Dump`, `QuarterDump` and `KnightFollowDump` and ran `proof/compare_reachable.py` on each fresh Rust graph and its Lean table and edges. The comparisons reported zero differences across 313,984, 289,888 and 288,336 reachable pairs respectively. Each detected all four negative controls.
- I regenerated the three paper appendices and 13 diagrams. pdfLaTeX, BibTeX and two further pdfLaTeX passes produced a 28-page paper with no undefined references. I reproduced the optimal-play maxima of 16 and 10 with `paper/tools/optimal_maxima.py`. The older rook policy at `e17384b0` and the paper’s retained experimental per-start table reproduce the historical comparison of 136,848 shorter games and 38,320 equal games.

I checked the retained companion PDF links and extracted their text. PDF regeneration for those reading copies was outside this run. I did not repeat the historical independent AI sessions. This review concerns the cleanup and the reproducibility of the paper’s chess claims.

**Verdict: changes requested.**
