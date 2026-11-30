# Follow-up review of the three-method cleanup

Reviewed head `0bea56f9caafc17b706c8218016dbf1435b13780`, runtime source identity `d3244f69d707d36c`.
Follow-up base `edb75cb47bce7624c523d56a7fefc9ee8ed11ff5`, runtime source identity `1d9629b48765fa64`.
Original cleanup base `f25e54887fe161ac5e866aa32c9732210d9c12b0`.

**Approve the cleanup.** All five findings from the [original review](paper-method-cleanup.md) are resolved. I checked the three pushed commits together in a clean checkout before merge to `main`.

| Finding | Independent reproduction at the new head |
| --- | --- |
| C1. Retired queen selectors | Ran `kqk_daniel audit --knight-push` and the reverse order, then both orders for `--half`, `--quarter`, `--half-check` and `--half-opposition`. All ten exited 2 and produced no measurement on stdout. All three paper selectors returned the same labels in either order. The queen validator’s help lists only its supported options. |
| C2. Stage-three graph aggregation | Ran `python tools/stage_three_checks.py` from start to finish. Its final receipt names exactly the three paper graphs and the optional KRK half-board graph. An extra file named for retired Knight Push was ignored. Removing a required graph in an isolated control caused aggregation to fail. A second control let a subprocess finish successfully and then failed aggregation. Its saved summary still had `passed: false`. |
| C3. Table 3 provenance | Built `kqk_daniel` at the newly cited `2db6041f4b1908c7cd7ac045b1ad6c0fdab53fe8`. Its audit reproduced 195,148 states, 144,508 mating starts, mean 14.381792012 and maximum 31. Both the source and the distributed PDF cite that commit. I rebuilt the paper with pdfLaTeX and BibTeX. It has 28 pages. Comparing the old and new distributed PDFs with `pdftotext -layout` found changes only in the table caption. |
| C4. Fingerprint receipt | Ran `tools/checks/method_graph_fingerprint.py --compare` against my original receipt from `84d13817`. All four graph bodies matched. The console and new JSON name `half`, `half-optimized`, `quarter` and `queen`. |
| C5. Review packet inventory | Ran `python tools/make_instruction_litmus.py --output <new-directory>`. The console, bundle name, README, manifest and method folders agree on the three paper methods. The current surface check passed. |

**Packet scanner.** I built all three high-level packets from the fresh graphs. The quarter-board packet preserves the actual identity `d3244f69d707d36c`. In a separate control, a 40-character commit containing `33` and a 16-character identity containing `36` passed in their provenance fields. The same identity in ordinary prose and a real “36 moves” after a valid provenance field both triggered rejection.

One nonblocking limitation remains in `tools/prepare_high_level_review.py` at `COMPANION_PROVENANCE`. The field recogniser accepts any nonempty sequence of hexadecimal digits. Appending the malformed field ``Runtime source identity: `36`.`` to the quarter-board companion is therefore accepted. All generated packets in this candidate carry the proper values. A regression test for malformed metadata could distinguish valid 40- and 16-character identifiers from a bare move count.

## Chess and verification

I exported the three graphs from the reviewed head and ran `tools/high_level_review_compare.py` against the six frozen Grok tables extracted from `a5b62ebe` and checksum-verified in the original review.

| Method | Mating starts / all starts | Board–move pairs | Different permitted moves, starts / reached boards | Different longest lengths at starts | Reached boards with different rule numbers | Maximum White moves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| KRK half-board | 175,168 / 175,168 | 216,344 | 0 / 0 | 0 | 0 | 37 |
| KRK quarter-board | 175,168 / 175,168 | 508,056 | 0 / 0 | 0 | 0 | 36 |
| KQK Knight Follow | 144,508 / 144,508 | 461,648 | 0 / 0 | 0 | 0 | 31 |

There were also zero missing or extra starts or reached boards. Every per-rule count agreed. Replacing just the identity header reproduced each full pre-cleanup graph SHA-256 in the frozen provenance record. The playing instructions and Lean sources retained their exact Git blobs.

The stage-three run passed 75 Rust tests, 97 Python tests, the evidence harness, all 20 live checks, the documentation gate and the illustrated-game replay. All 50 re-pinned PGNs changed only their provenance headers. All 444 annotated White choices replayed correctly, and all three HTML method-book checkers reported zero differences.

A clean `lake build` completed all 83 jobs. I also compared the fresh Rust graphs with the Lean tables and edges retained from the original review of the identical proof tree. The comparisons found zero differences across 313,984, 289,888 and 288,336 reachable pairs respectively, and detected all twelve negative controls. This follow-up reused the verified historical recovery check for tag `0.8.0`; the three follow-up commits did not change the README’s recovery link or any retired method files.

**Verdict: approve.**
