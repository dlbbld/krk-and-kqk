# Follow-up review of Claude Code's changes, 7 December 2026

Reviewed `44095c915a638a6e4045b4a63a2fd3072370ec9f..5b0fa7602229c255706fe9fba7bba012ef198b21` on `codex/post-0.8.0`. Independently compiled both exact source trees in release mode on Windows. The old binary reports `443117dacc17f82e` and the new one reports `dfb8de021c2f3b69`.

## Findings

**Before tagging, update the paper PDF and candidate record.** At `5b0fa760`, the checked-in PDF still gives the old runtime identity in Table 3. Current `paper/paper.tex` gives the new identity and the new wording. The readiness record still identifies `a5c98467` and the older manuscript hashes. The task that Claude Code added to `TASKS.md` already calls for both updates. A temporary Windows Tectonic build from `5b0fa760` produces 33 A4 pages with the new identity. The list after “Concretely:” stays with its lead-in in that build. The release candidate still needs the separate pdfLaTeX build. The book HTML, PDFs and formal method documents have the same Git blobs as the last checked version.

**The new shading regression tests are skipped by ordinary Windows discovery.** At `tests/test_example_games_paper.py:32`, the existing class guard checks for `target/release/krk_daniel`; Cargo builds `krk_daniel.exe` on Windows. In a clean release build, standard unittest discovery passed the two parser tests and skipped all seven controller-backed tests, including the three new shading tests. With the guard bypassed only in the test invocation, all nine passed against the Windows binary. Check the platform-specific executable path in that guard.

## Independently verified

- The complete graph exports for Half-board, Quarter-board, Knight Follow and optional Half-board optimization matched byte for byte after the first identity line. This checks the observable effect of removing the seven experiments on the four remaining controller modes. The nine deleted source and tool files were compared byte for byte with tag `0.8.0`.
- All 111 example games passed the revised checker. Appendix B has eight marked replies out of 56, and the new tests rejected both a missing mark and an extra mark.
- The move-choice checker passed. It rejected a deliberate non-unique second step for each of `R2.2`, `MR2.2` and `MF2.2` in the counts produced by this run.
- The 59 re-pinned PGNs differ only in their two provenance tags. The executable contents of the 13 changed Lean files and two comparison scripts matched after removing the comment or docstring edits. All three method book quotation checks passed.
