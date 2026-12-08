# Pre-flight check of the 1.0.0 paper

For Codex, GPT-6.2 Sol at effort ultra. Prepared by Claude Code on 7 December 2026 at Daniel's request.

## What this is

This is the last look at the paper before Daniel's readiness decision: a pre-flight check, not another review. The paper has already been through Claude Code's deep review of `a4b2230e`, the closing review of `398a2496`, the release-day review of `c4f3c9a0` and its follow-ups, the release check of the three method books, and the independent AI reviews by Gemini and Grok. Their results stand. This check confirms that the finished paper is in order: that today's corrections landed cleanly, that nothing is inconsistent, broken or missing, and that the copy is fit to submit.

Report Codex's version, model and effort, the full reviewed commit and the SHA-256 of the reviewed `paper/paper.pdf`. Codex co-developed the paper, so record this check as a diagnostic cross-check, not as one of the independent AI reviews the publication gate requires.

## What not to do

Recalculate nothing. Do not reimplement or re-derive any method, write no selector, export no graph, do not rerun the measurements, the live checks, the evidence harness or the Lean build and comparisons, and do not recompute any count, bound, mean or shading mark. These results are recorded and were checked several times; take them from the records the paper cites. If a number in the paper disagrees with its record, report the disagreement, not a recomputation. Do not consult outside sources again; the bibliography check is complete.

Building the paper is allowed, because the PDF is what is being checked.

## The reviewed copy

Review the commit whose `paper/paper.pdf` is rebuilt from today's paper sources. At the commit preparing this brief the PDF in the repository (`0e776ab3…`, from `a5c98467`) does not yet contain today's changes: Table 3 still shows the old runtime source identity. If no rebuilt PDF has been committed, rebuild it first as Codex's open release step, commit it, and review that commit.

## The checks

1. **Today's changes.** Read `git diff c4f3c9a0 <reviewed commit> -- paper/` and check each changed sentence, number, label and link in the rendered PDF. Since `c4f3c9a0` the paper gained:
   - the two Section 5.3 corrections;
   - the restyled figure arrows, the ring letters and the mate shading of the appendix games;
   - the regrouped appendices (A Definitions and instructions, B Three complete games);
   - O3 ("each bound is attained");
   - O4 (the guarantees concern play that follows the instructions);
   - O6 (the starting phases in method order);
   - O8 ("Concretely:" kept with its list in the pdfLaTeX build);
   - O9 (what code the reviewers did not write);
   - M1 ("a manoeuvre of up to three numbered moves");
   - the new runtime source identity `dfb8de021c2f3b69` in Table 3, with the sentence in Section 6 saying that the comparisons of Section 5 used the earlier build `443117dacc17f82e`, which exports the same graphs.

   Check that the new sentence agrees with the commit message of `665c933d` and the controller cleanup in Codex's [follow-up review](codex-followup-5b0fa760-2026-12-07.md). Do not repeat that comparison.
2. **Consistency by reading.** The same figure must read the same everywhere: the bounds 37, 36 and 31, the means, the graph nodes and the paired-state counts in the text, the tables, the figure captions and the appendices. The method order is KRK half-board, KRK quarter-board, KQK Knight Follow wherever the methods appear together. Method and section names, appendix letters and the figure and table numbers must match their references. No reference may remain to an Appendix C or D that no longer exists.
3. **Links and navigation.** Every internal link and PDF bookmark must lead to its target. Every repository link under `blob/1.0.0/` or `tree/1.0.0/` must name a path and heading that exist at the reviewed commit; check with `git ls-tree` or by reading the file, not by fetching. List the links that resolve only once the tag and the Zenodo record exist.
4. **The rendered copy.** Look at every page of the PDF and of the standalone pdfLaTeX and BibTeX build of the tracked sources, the arXiv build. Look for headings stranded at a page foot, lists cut from their lead-in, overflowing lines, unreadable figures, wrong colours and figures that do not match their captions. Both builds should have 33 pages unless a change explains the difference.
5. **Front and back matter.** Check the author details, the copyright and licence notice, the use-of-AI statement, the chess-piece artwork notice and the software reference with its reserved DOI.
6. **Claims.** Each claim must be true where it stands and stated modestly. The independent AI reviews are described as a cross-check, and the title stays "Human-Readable". If anything reads as a possible method issue, report it with **Method correction proposed!** for Daniel's decision; this check changes no playing rule.

## Verdict and delivery

Give one verdict for the exact PDF:

- **go:** ready for the readiness decision;
- **go after the listed small corrections;**
- **no-go**, with the reason.

Number the findings. For each one give the PDF page, the source location, the evidence and the smallest fix. Keep genuinely optional suggestions apart from required corrections. Record the page-text digest of the reviewed PDF (SHA-256 of `pdftotext -layout`), so that the release PDF can be shown to carry the same text. Do not edit the manuscript. Write the report to `review-process/review/paper-<commit>-preflight-2026-12-07.md` (or the day it runs), and commit and push it to `codex/post-0.8.0`.
