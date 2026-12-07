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

## Additions by Claude Code at preparation, 7 December

5. **Pinned copy, checked at preparation.** `8857d0d5` and `79a81cb3` add
   only this brief, so their paper is the one at `c4f3c9a0`. The committed PDF has 33 pages and
   SHA-256 `e9dca42a…`, as stated above. Its `pdftotext` digest is
   `f9f677ffc4a5cae6a5634ff38e88a88a524822a227100f9ba0fb258beebefc4b` and
   its `pdftotext -layout` digest is
   `48cdf887424be82624ece0fc2b8479e44f68fdea4275e959d4403e5bd5b38abb`
   (Poppler 26.07.0 on the iMac). `krk_daniel build-id` prints
   `443117dacc17f82e`.
6. **Model and size.** Daniel starts the review in a new chat with Opus 5.5,
   effort max and UltraCode on. The closing review ran ten agents at max
   effort to completion. Keep to about ten agents: the four tracks, a
   verifier per track and the coordinator's reproduction of required
   findings. Hand the agents the frozen export and the measured figures
   below so they do not rebuild what is already measured.
7. **What changed since `398a2496`, for track 2.** All changes since the
   closing review are paper, records and documents; no runtime source,
   method document or checker changed. In order:
   `d0f9bcd6` P1–P4 and R1; `9d83fafd` R2 pair counts;
   `537168a1` Codex redrew the nine Section 4 panels from the Appendix D games;
   `20318e18` and `e4ebe5c4` caption terms; `3c0d7f32` S1 abstract;
   `290f6c00` one name per thing (paired states, controller, procedure,
   starting position, Lean formalisations, runtime source identity);
   `c30b22d5` S2; `5ba34b54` S4; `0b458ace` S5 in Daniel's wording;
   `05501470` S6; `d58994c5` S7 (the paper grows to 33 pages);
   `e88d1374` and `9fe0cda6` S9 in Daniel's wording; `0d6bdd35` S10;
   `b177c5a1` S11; `7bab0ae3` the shared comparison procedure in 5.3;
   `095de15c` and `8c1a7655` S12; `eb071226` S13; `0555d1ab` S14;
   `d8e6d88b` S15 with whole-label figure and table links; `95591c53`
   whole-label section and appendix links; `a81ff291` S16; `9d318ee3`
   "Appendices A, B and C" with three links; `ff201979` and `6d5d4b73` the
   FIDE title. Records: `90b49670` T1, `7e036885` T2, `b5d0a81c` T3,
   `1a5f6253` T4, `7859ea4a` T5, `81f2646c` and `c4f3c9a0` T6 with `cs.LO`.
8. **Daniel's decisions; do not raise again without a concrete error.**
   Precision comes before page count: 33 pages are accepted. The Section 4
   figures stay pinned beside their text (`[H]`), with the gap at the foot
   of page 5. The faint light blue knight trace in Figure 3's centre panel
   stays unexplained. Section 4 states what a rule achieves in the
   instructions' own terms, not its mechanics (S5). Section 5.3 keeps "in
   agreement" as the core of the starting-sentence paragraph (S9). S8 is
   superseded by the new figures. Typographic preferences alone are not
   findings.
9. **New claims to check against their evidence.**
   - 4.2: "After Black replies, the rook can always shrink the quarter cage
     while remaining connected with its king." Rule 3.2(2) is marked (*);
     check what the markers check and the rule's wording establish.
   - 5.3: the reviewed excerpts began "Start with the first phase."; the
     appendices say "Start with phase zero." (half-board, Knight Follow) and
     "Start with phase one." (quarter-board), and this is the only
     difference. Confirmed at preparation in all six reviewed packets under
     `decisions/evidence/`; recheck by reversing the sentence against the
     reviewed digests in the readiness record.
   - 5.3: the models (`gemini-4-carbon-high`, `grok-4.7`, both at high
     effort) against the six review records.
   - 5.3: "Claude Code wrote them and Codex audited them" against
     `decisions/shared-review-checker-2026-12-01.md`, its audit and repair
     records.
   - Table 3: the runtime source identity as "a digest of the controller's
     Rust sources, printed by its `build-id` command" against `src/lib.rs`.
10. **Build details for track 4.** The paper now loads `hypcap`, which needs
    `grfext`; TeX Live has both, and the iMac's TinyTeX has them installed.
    At preparation both engines gave 33 pages with identical page breaks in
    Appendices A–C, no phase heading, "Playing instructions" heading or
    manoeuvre lead-in at a page end, and figure and table links landing at
    the top of the float. Every internal reference links its whole label
    ("Table 3", "Section 5", "Appendix D.1"); in "Sections 3 and 4" and
    "Appendices A, B and C" each later number has its own link. Check this
    in the arXiv test build, the one arXiv will make.
11. **Known stale records, not new findings.** The readiness record still
    names candidate `a5eae1ef`, "32 pages" and that candidate's file
    hashes. The release candidate record replaces them after the dated book
    builds; mention them only if something else is wrong.
12. **Isolation and confidentiality.** Give the fresh reader of track 1 a
    copy of the PDF alone, outside the checkout, with no repository access
    and no earlier report. Daniel's purchased copies of Bramer 1982
    (*Advances in Computer Chess 3*) and Bratko 1978 lie in
    `/Users/claudecode/chess-sources/Papers/`, outside the repository. A
    reviewer may read them to check what the paper says about these two
    works; the check of 6 December used them. They carry Daniel's name and
    e-mail as a watermark: never quote the watermark, never copy the files
    into the repository or a commit, and never upload them to a website or
    outside service.
13. **Delivery.** Change no paper or record file during the review; the
    report is the only new file. Commit and push it, then give Daniel the
    verdict and the link. Corrections wait for his decision.
