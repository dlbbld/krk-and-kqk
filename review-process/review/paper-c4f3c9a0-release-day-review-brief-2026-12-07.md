# Release-day review of the 1.0.0 paper

Daniel is targeting 7 December 2026 for release 1.0.0. Run one final
manuscript review in **Claude Code UltraCode with Claude Opus 5.5 at
maximum effort**. Decide whether the current PDF is ready to give to an
arXiv endorser and whether its sources build as a standalone submission.
Give priority to findings that could affect the release today.

## Freeze the review copy

- At handoff, `origin/codex/post-0.8.0` points to
  `c4f3c9a0c058c9aa8224fe0772908aa1df7eff25`. Its `paper/paper.pdf` is 33
  A4 pages, SHA-256
  `e9dca42ad7f308113ccb7311a410a0fd1b689eafdabe188effa173887aa96cc7`.
  The chess runtime source identity is `443117dacc17f82e`.
- Fetch first. If later paper changes have arrived before you begin, pin
  the latest intended manuscript commit and give its full SHA and PDF
  hash. Use one clean export for the entire review. If the branch moves
  during the review, report the frozen verdict and identify any later
  changes that need a focused recheck.
- Record the Claude Code version, actual model and effort, reviewed commit,
  runtime identity, PDF hash, page count and SHA-256 of the output from
  `pdftotext -layout`. Name the Poppler version so the release rebuild can be
  compared with this reading copy.

## Review in parallel

1. **Fresh reading.** Give one reviewer the PDF alone and ask for an
   end-to-end read as a logic and verification researcher who knows chess.
   Ask them to state the contribution, the domain of the guarantee, and
   what the exhaustive graph, instruction-model comparisons, independent
   AI comparisons and Lean results each establish. Have them flag any
   passage where a reasonable reading exceeds the evidence or where a
   reader would need an unstated rule. Get this first reading before
   sharing any earlier findings with that reviewer.
2. **Check the changes since the closing review.** Compare
   `git diff 398a2496 <reviewed-commit> -- paper/` with the rendered PDF.
   Use the [closing report](paper-398a2496-closing-review-2026-12-07.md) for
   the earlier findings, then check the changes on their own merits. Check
   that the Section 4 panels, move labels and captions agree with the
   Appendix D scores and show the intended move or resulting position.
   Read the new abstract, the descriptions of the verification layers,
   the results, and the nearby references after each edit. Keep the order
   KRK half-board, KRK quarter-board, KQK Knight Follow. The bibliography
   uses BibTeX `plain`, with Wikibooks KQK [22] and KRK [23]. Check the
   changed attributions and citation targets and carry forward the
   completed 24-entry bibliography review.
3. **Follow the evidence.** Check the headline guarantees, graph counts,
   comparison counts and Lean claims against their specific records. Check
   how the manuscript explains the compiler-trusted whole-domain proofs
   and the kernel-replayed longest-game witnesses. Confirm that the
   runtime source, formal playing instructions, Lean source and checkers
   still match the verified baseline before carrying forward the iMac
   results. Call out the stale candidate identity in the readiness record
   and check the status of the quarter-board PDF tip against `c5601fd6`.
   Leave the final artifact identities for the release candidate record.
4. **Test what the reader will receive.** Rebuild the exported manuscript
   with Tectonic and compare its rendered text, pagination and navigation
   with the committed reading copy. Inspect any page that moved since the
   32-page review, especially headings, move tables and the reference
   list. Check PDF title and author metadata, bookmarks, links to figures,
   tables and appendices, and front and back matter. Make an arXiv test
   ZIP with `paper.tex`, `references.bib`, three `generated/*.tex` files
   and the 15 used `figures/*.pdf` files. Extract it into an empty folder
   and run pdfLaTeX, BibTeX, then pdfLaTeX twice. Record tool versions,
   archive inventory and build result. Check both builds for missing
   figures, unresolved citations or references, broken links and
   substantive differences. Before the tag exists, check the destination
   paths and anchors for `1.0.0` links against the pinned tree.

Use one reviewer for each track. Have the coordinator or a separate
verifier reproduce every proposed blocker and required correction before
the final verdict. Flag a suspected release blocker as soon as it has a
concrete witness. If a dependency stalls, deliver the other verdicts and
name the exact check still open. Close the review once these tracks have
verdicts. Include editorial suggestions only where a reader could make a
meaningful mistake.

## Report and handoff

- Put the verdict for the pinned PDF first. Say whether it is ready for
  endorsement, needs specified corrections first, or has a blocker. Give
  each required finding the PDF page, source location, evidence and
  smallest fix. Put checks that depend on the tag, archive or arXiv preview
  at the end. Quote the exact rule and give a concrete witness if raising
  a possible method problem. Follow `AGENTS.md` for any method correction.
- Keep the reviewed files frozen and write the findings to
  `review-process/review/paper-<commit>-release-day-review-2026-12-07.md`.
  Commit and push the report to `codex/post-0.8.0`. Give Daniel the report
  link and the review verdict. The manuscript cross-check is separate
  from the independent instruction reviews already recorded for the gate.
- The next release steps are the dated Windows book builds, final
  manuscript and source package checks, and Daniel's readiness decision
  on the exact candidate. The release procedure then requires both Codex
  and Claude Code to check the tagged draft and downloaded assets. The
  planned primary arXiv category is `cs.LO`. Follow `RELEASING.md` for the
  separate authorizations for release publication, archival deposit and
  manuscript submission.
