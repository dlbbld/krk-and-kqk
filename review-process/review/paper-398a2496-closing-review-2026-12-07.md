# Closing review of the 1.0.0 paper, 7 December 2026

Reviewed commit `398a24966fba0c3e6247d19b7103a45e19cf46cc` on `codex/post-0.8.0`.
Its paper files are identical to those of `4d11f568` (named in the
[brief](paper-4d11f568-closing-review-brief-2026-12-07.md)) and `a5eae1ef`
(named in the readiness record). Reviewed PDF: `paper/paper.pdf`, 32 A4 pages,
SHA-256 `a9de3a265036a0173a393b97cf81ac9da301754acb42ce6932be6daff139d4c0`.
Page-text digest (SHA-256 of `pdftotext -layout`, poppler 26.07.0):
`d01b9b138b1ca3055df4c4a92e7c783cfbf122eeefac627be8d0d650f1d9d2fd`.
Chess runtime source identity `443117dacc17f82e`.

Reviewer: Claude Code in the Claude desktop app 7.37095.0 (Claude Code
2.1.331). The coordinator and all ten agents ran on Claude Opus 5.5
(`claude-opus-5-5`) at effort max, as Daniel chose on 7 December. The first
pass ran its reviewers on Claude Fable 5.2 at effort max.

**Status.** Claude Code co-developed the paper and the methods. This is a
diagnostic cross-check of the manuscript as an arXiv endorser would receive
it, not one of the independent AI reviews that the publication gate requires.
Nothing in the manuscript or the records was edited; the findings are for
Daniel's decision.

## Verdict

**The manuscript needs specified corrections first.** None of them is a
blocker. No chess statement, game, number or citation was found wrong, and no
possible method issue was reported or found. The first pass's corrections
work together, with two exceptions: P2 comes from the wording of the C4 fix,
and P3 is C1 only partly achieved.

Four short text corrections in `paper.tex` and a rebuild make the PDF ready
for endorsement and submission. Two repository records need correcting before
the tag, so that the evidence the paper links says what the paper states.

| Where a correction lands | Items |
| --- | --- |
| The endorser's PDF (edit `paper.tex`, then rebuild) | P1 to P4 |
| Repository records, before Daniel's readiness decision and the tag | R1, R2 |
| Optional, in the PDF | S1 to S17 |
| Optional, in repository records before the tag | T1 to T6 |
| After the tag, the archive record or in arXiv's form and preview | L1 to L4 |

Any adopted text correction changes the page-text digest above. The release
rebuild then has to be compared with a new digest of the corrected text (L4).

## How the review was done

**Groundwork by the coordinator**, on a `git archive` export of the reviewed
commit:

- A Tectonic rebuild of the export gives the same page text as the committed
  PDF (identical digest) and renders identically.
- The 20 tracked inputs (`paper.tex`, `references.bib`, three files under
  `generated/`, 15 figure PDFs) were copied alone into an empty folder and
  built with TinyTeX pdfLaTeX and BibTeX: 32 pages, no errors, no undefined
  references, one underfull line (reference [20]). The text equals the
  committed PDF after normalising ligatures and line breaks, apart from the
  extracted text of the V(n) display. Page boundaries move only at pp. 9/10
  (the KRK quarter-board review bullet) and within the reference list
  (pp. 12-14); pp. 11, 15-17, 20, 25 and 26 differ only in line breaks.
  The groundwork notes first said these pages "start differently"; the
  submission verifier corrected this.
- Sources are ASCII-only and all 36 fonts are embedded. The method
  documents, `paper/generated/`, `paper/figures/` and `paper/tools/` are
  unchanged since `a4b2230e`, so the first pass's byte-for-byte regeneration
  of Appendices A to C stands.
- Page text and 110-dpi images of all pages, all 126 link annotations
  (53 external, 73 internal) with their targets, the 25 bookmarks, the HTTP
  status of the 38 distinct external URLs, the contexts of all 36
  citations, and the paper diff since `a4b2230e` were prepared for the agents.
  All ten links to `1.0.0` name files that exist at the reviewed commit, and
  the one heading anchor (`#verify-the-methods`) matches.

**Agents**, five reviewers with narrow briefs, each followed by an
adversarial verifier who re-derived every finding from the files and tried
to refute it:

1. *Fresh reading* (brief step 1 and point 9): the PDF end to end, without
   opening the earlier review reports or the readiness record.
2. *Closure of the first pass* (step 2): every item of the
   [first report](paper-a4b2230e-final-preprint-2026-12-06.md) in the
   rendered paper and the linked records.
3. *Every change since `a4b2230e`* (point 7): all 45 changed hunks of
   `paper.tex`, `references.bib` and `paper/README.md`, and an independent
   replay of the three Appendix D games with python-chess 1.11.1.
4. *Citations and links* (step 3 and point 8): the carried-forward
   24-entry check, the changed attributions against the originals, Crossref
   and DataCite metadata, the ten repository links against their files.
5. *Submission copy* (step 4 and point 11): front matter, licences, AI
   disclosure and artwork credit against arXiv's current pages, layout in
   both builds, bookmarks, internal links, metadata, the arXiv source build
   and the page-text digest.

The ten agents used about 3.0 million tokens and 929 tool calls in
46 minutes. All finished. No finding was refuted; several fixes were
corrected by the verifiers and are given here in corrected form. The
coordinator re-checked P1 to P4, R1 and R2 against the source, the page
images and the records.

**Main results.**

- Every count, bound and mean in the paper agrees with its record: the
  starts (175,168 and 144,508, recounted), Table 3 against the 6 December
  verification record, the six reviewer counts and their digests, the Lean
  pairs, the Lean toolchain and the quarter-board witness game.
- The three Appendix D games replay legally from the printed FENs. All 51,
  37 and 31 printed half-moves (the first count includes the D.1 side line),
  with every check and mate marker, equal python-chess's SAN. The D.1 side line mates as printed, and the move
  tables equal the PGN main lines.
- The figures agree with the appendix rules: the approach square of
  Figure 1, the cage sizes 20/12 and 15/8 of Figure 2, and the inversion and
  lock square of Figure 3.
- Method order is half-board, quarter-board, Knight Follow wherever the
  three appear together, including Related work, Tables 2 and 3, the review
  bullets, Sections 6 and 7, the figures, the appendices and the bookmarks.
  The bibliography is BibTeX plain, with no warnings.
- All 24 references are cited and all 36 citations resolve. The Bramer 1982
  and Bratko 1978 sentences are the wording the
  [purchased-copy check](paper-526e8588-bramer-bratko-2026-12-06.md)
  recommended. Hurd's Table 1 supports both Hurd sentences.
- The four 403 responses (the Open University DOI and PDF, the two ICGA
  Journal DOIs) are Cloudflare bot challenges, not broken links. The Springer PDF
  link serves the article to a plain client. The new link of reference [11]
  serves a PDF byte-identical to Daniel's copy.
- The author block, CC BY 4.0 notice, AI-assistance statement and artwork
  credit agree with `LICENSE`, the figure sources, the method books and
  arXiv's current policy. The abstract has 1,035 characters (limit 1,920).
- The paper describes the independent AI reviews as a cross-check, keeps
  the title "Human-Readable", and its claims are supported where they stand.
  The only history wording is "now" in Section 5.3 (S9).

## Required corrections

### P1 The introduction's headline count is a pair count and exceeds every graph in Table 3

- **Where:** PDF p. 1 (compare pp. 9, 11); `paper/paper.tex:97-99`.
- **Found by:** fresh reading. **Verification:** confirmed; re-checked by
  the coordinator.
- **Evidence:** "Even with only three pieces, our comparisons cover more
  than 280,000 White decision states per method." Neither "comparisons" nor
  "White decision states" is introduced at that point. Section 5.3 later
  explains that each comparison "counts pairs of states" and that "these
  counts exceed the graph nodes of Table 3". Table 3 gives 242,840, 176,672
  and 195,148 graph nodes, all below 280,000; Section 5.1 defines a node as
  a position with White to move together with the method's remembered
  state. Read naturally, page 1 gives a pairing count as the size of each
  method's state space, and Table 3 contradicts it (quarter-board: 288,928
  pairs against 176,672 nodes).
- **Smallest fix:** Replace lines 97-98 with "Even with only three pieces,
  each procedure's graph of permitted play has more than 175{,}000 states
  with White to move (Table~\ref{tab:results})." Keep "At each we check
  every permitted White move and every legal Black reply." If Daniel wants
  the comparisons named here, add: "The comparisons of
  Section~\ref{sec:verification} pair these states with those of separately
  written implementations."
- **Waits for:** none.

### P2 "Differ between comparisons" contradicts the equal reviewer counts printed below it

- **Where:** PDF p. 9 (bullets pp. 9-10); `paper/paper.tex:690-693`
  (counts at 701, 707, 713).
- **Found by:** fresh reading, closure check and change check, each
  independently. **Verification:** confirmed by all three verifiers.
- **Evidence:** "one graph node can pair with several states, so these
  counts exceed the graph nodes of Table 3 and differ between comparisons."
  Directly below, both reviewers of each method have the same count:
  313,984, 288,928 and 288,280, as in the six records. The counts differ
  only from the Lean pairs of Section 5.4 and the instruction-model pairs of
  Section 6 (289,888 and 288,336). For half-board every comparison gives
  313,984. The clause came from the first pass's C4 fix, which meant the
  reviewer counts against the Lean and model counts.
- **Smallest fix:** Replace "so these counts exceed the graph nodes of
  Table~\ref{tab:results} and differ between comparisons." with "so these
  counts exceed the graph nodes of Table~\ref{tab:results}. For the same
  reason, the Lean and instruction-model pairings of
  Sections~\ref{sec:lean} and~\ref{sec:results} give slightly different
  counts for KRK quarter-board and KQK Knight Follow." After the rebuild,
  check that the review bullets stay whole across the p. 9/10 break.
- **Waits for:** none.

### P3 The overview figures still cannot be told apart from the Appendix D games

- **Where:** PDF pp. 5-7 (compare pp. 30-31); `paper/paper.tex:333-337`,
  `369` (game pointers at 337, 399, 449).
- **Found by:** closure check (first-pass C1). **Verification:**
  confirmed with correction; re-checked by the coordinator on the page
  images. The change-check agent judged the caption acceptable; the
  coordinator follows the closure verifier, because the brief asked
  specifically that the two can be told apart.
- **Evidence:** Each subsection opens with the line "Illustrated game
  (Appendix D.x)", set in black like plain text, followed by the figure.
  Figure 1's caption narrates one game: "After a later rook check and
  retreat, White plays Kd4 ... Black's reply Kd6 brings the kings into
  opposition. The game ends with a rook check on the edge (right)". A replay
  shows that none of the nine overview positions occurs in any Appendix D
  game, yet Figure 1 nearly repeats D.1's moves 8-9 (Kc3, Rg5+ Kd6, Kd4
  under 2.R6) with other squares, and Figure 2 uses D.2's moves Ke2 and Rd3.
  A reader who looks for the figure positions in D.1 and D.2 will not find
  them, and nothing says they are separate examples. The move numbers that
  C1 removed were the more visible symptom; "The game ends" is C1's own
  replacement wording.
- **Smallest fix:** After line 333 (`\label{sec:methods}`), insert a
  paragraph: "The figures in this section show example positions, not
  positions from the games of Appendix~\ref{app:games}." At line 369,
  replace "The game ends" with "The example ends". After the rebuild, check
  that Figure 2 still stands beside its paragraph on p. 6.
- **Waits for:** none.

### P4 "A separate retrograde analysis included with the paper" names no location, and the arXiv copy will not contain it

- **Where:** PDF p. 11; `paper/paper.tex:812-813`.
- **Found by:** citations check; fresh reading (as optional).
  **Verification:** confirmed.
- **Evidence:** The analysis is `paper/tools/optimal_maxima.py`
  (`paper/README.md:45`). `RELEASING.md:169-171` defines the arXiv upload as
  `paper.tex`, `references.bib`, `generated/` and `figures/`, so the arXiv
  copy that endorsers and readers receive has no analysis and no pointer to
  it. Elsewhere the paper says "the repository" and names tool paths with
  `\nolinkurl` (lines 721, 847-848, the first pass's C11). The impact is low
  (Hurd's Table 1 gives both maxima), but the statement is not true of the
  arXiv copy.
- **Smallest fix:** "A separate retrograde analysis in the repository
  (\nolinkurl{paper/tools/optimal_maxima.py}) reproduces both maxima."
- **Waits for:** none.

### R1 The readiness record still says the verification link and the Appendix D check run await the final run

- **Where:** `decisions/readiness-1.0.0-2026-12-06.md:26-28`, row 181,
  lines 144-145, lines 172-173, line 78 and row 184.
- **Found by:** closure check. **Verification:** confirmed with
  correction; re-checked by the coordinator.
- **Evidence:** Lines 25-28 say "The paper links the final whole-method
  verification" and then "The verification-record link waits for the final
  verification run, and the arXiv source ZIP is built after it." The second
  sentence dates from `11406880`, before the run. Row 181 ends "its run at
  the release commit and the verification-record link await the final run",
  while the linked record (lines 62-64) shows the example games check passed
  with 111 games, including Appendix D, and row 184 says "Passed". Lines
  144-145 say "The remaining reference checks stay open", against row 185
  ("All 24 references are compared ..."). Line 173 ("still needs its final
  release tag and verification record") is now ambiguous. Line 78 gives the
  quarter-board print edition hash `d1697582…`, and row 184 says it "must be
  rebuilt"; `c5601fd6` has since committed a rebuilt edition, and TASKS.md
  plans the release-day rebuild of all three books.
- **Smallest fix:**
  - Lines 26-28: replace the second sentence with "The arXiv source ZIP is
    built from the final candidate."
  - Row 181: replace "its run at the release commit and the
    verification-record link await the final run." with "the final
    whole-method run passed it with 111 games, and the paper links that
    record. The release-branch verification (RELEASING.md step 5) runs it
    again.", linking "final whole-method run" to
    `whole-method-verification-2026-12-06.md`.
  - Lines 144-145: delete "The remaining reference checks stay open."
  - Lines 172-173: "The deposit package must be reassembled from the final
    release tag, which includes the final verification record."
  - Line 78 and row 184: at the next candidate record, give the hashes of
    the release-day print editions and their check result.
- **Waits for:** none (before Daniel's readiness decision).

### R2 Section 6's instruction-model counts are not in the verification record the paper links

- **Where:** PDF p. 11 (compare p. 10, p. 12); `paper/paper.tex:794-797`;
  `decisions/whole-method-verification-2026-12-06.md:56-58` and `83-87`.
- **Found by:** closure check and citations check; fresh reading (as
  optional). **Verification:** confirmed with correction; re-checked by the
  coordinator.
- **Evidence:** Section 6 says the instruction-model pairings found no
  difference "over 313,984 paired states for KRK half-board, 289,888 for KRK
  quarter-board and 288,336 for KQK Knight Follow". The 6 December record
  lists these pairings only as passed live checks; it prints the same three
  numbers only as the Lean "Pairs compared", which is a different comparison.
  Its log has PASS lines only, and the run folder of 6 December is gone. The
  counts are supported: the untracked outputs of the 5 December live run in
  the checkout (`target/live/runs/20261205T121628Z-56905`, commit
  `eb81400e`, source `443117dacc17f82e`) give 313,984, 289,888 and 288,336
  paired states with 0 discrepancies and 0 mismatches, and the three
  checkers are unchanged since. Only the half-board count is in a
  `decisions/` record (`krk-half-instruction-model-pairing-2026-12-05.md`).
  The first pass's open check 3 asked for these counts in a record at that
  identity; the final run did not record them.
- **Smallest fix:** Either run
  `python3 tools/live_checks.py --only krk-half-pairing krk-quarter-pairing knight-document-model`
  (about three minutes in the 6 December run) at `c637bd14` or the release
  commit, or keep the three 5 December JSON outputs under `decisions/evidence/`.
  Then add to the live-checks bullet of the verification record, outside its
  hashed log archive: "The three instruction-model pairings report 313,984,
  289,888 and 288,336 paired states with no difference (run at `<commit>`)."
  The PDF needs no change.
- **Waits for:** none (before the tag).

## Optional suggestions in the PDF

Each was confirmed by its verifier. The fixes are text edits unless noted.
The first pass's O1, O2, O3, O10 and O12 were not taken and no decision is
recorded; S1, S2, S7, S10 and S13 raise them again for a decision.

- **S1 The abstract never states the mating result.** p. 1, lines 60-69.
  Insert after "every legal Black reply": "; every such game ends in
  checkmate". The abstract grows to about 1,070 characters. (First-pass O1.)
- **S2 The runtime source identity looks like a Git commit.** p. 11,
  Table 3 caption, lines 779-782: "(runtime source identity
  `443117dacc17f82e`: a digest of the reference program's Rust sources,
  printed by its `build-id` command; not a Git commit)". Table 2 caption,
  lines 662-663: "Checks on the complete graph of each procedure, run at the
  runtime source identity of Table 3. All listed checks pass there."
  (First-pass O3.)
- **S3 One thing, several names.**
  - The pair counts are "White decision states" (5.3), "pairs" (5.4) and
    "paired states" (6); use "paired states" at lines 687, 701, 707, 713.
  - Contribution 5 still says "the author's program" (lines 132-133):
    "without our reference program. Their implementations agree with it on
    every state".
  - The reviewers are "Gemini ... and Grok" at line 672 but "Grok ... and
    Gemini" at line 866.
  - Tables 1 and 2 name shared rows differently ("Examples" against
    "Published example games", "Board history" against "Board history, both
    turns") and put "Claims in the Notes" in a different order; align
    either table to the other.
  - Half-board phase zero is "a particular corner opening" (285-286) and
    "one exceptional corner configuration" (339) against "Phase zero: rare
    corner start" in Appendix A.
- **S4 Section 3 points only to Appendix A.** p. 4, lines 295-296: "All
  three procedures share one structure, which each text states before its
  playing instructions (Appendices~A--C)."
- **S5 "Towards Black's line" is undefined.** p. 6, lines 414-417: "the
  rook moves one square towards Black's king, perpendicular to the line it
  shares with its own king." This matches rule 3.2(2) and Figure 2.
- **S6 "That example" has no antecedent.** p. 2, lines 152-153. Found by
  three agents. "For the rook mate, de la Villa recommends using the king
  and rook together to reduce the defender's space and shows this in a
  worked example of his 2026 manual." The next sentence then reads correctly.
- **S7 Section 2 uses method terms before Sections 3 and 4 introduce
  them** (cages, validity, phase zero, rule 1.1). Insert after line 149: "Method
  terms used in this section, such as cages, phases and rule numbers, are
  introduced in Sections~3 and~4 and defined in Appendices~A--C."
  (First-pass O2.)
- **S8 Figure 3's caption leaves two marks and a jump unexplained.** p. 7,
  lines 470-474. After "from h8 to a8." add "The orange arrow shows this
  move, and the blue squares trace the knight's move from Black's king to
  c4." Replace "Black replies Ka7. At the lock square d7 (right), ..." with
  "Black replies Ka7. After the follow moves Qc6 Kb8 Qd7 Ka8, for example,
  the queen stands on the lock square d7 (right): she covers c8 and can wait
  for her king to reach c6." ("For example", because Qb5 is also
  permitted.)
- **S9 "Now" narrates a text change.** p. 9, lines 677-679: "The printed
  Appendices A–C differ from the text the reviewers received only in the
  sentence that names the starting phase; that phase is the one both
  reviewers' selectors start from."
- **S10 The reviewer models are not named,** although the records name
  them. Line 672: "Gemini (Google, model `gemini-4-carbon-high`) and Grok
  (xAI, model `grok-4.7`), both at high effort, ...". If adopted, give the
  Gemini quarter-board record a header line naming its model.
  (First-pass O10.)
- **S11 "The AI assistants that developed the project"** (line 716) says
  more than the Introduction and the AI statement: "that helped develop the
  project".
- **S12 "The check follows each permitted move" now reads as Bramer's
  check** after the Bramer correction (p. 3, line 197): "Our check follows
  each permitted move".
- **S13 The PDF has no title or author metadata.** Line 18:
  `\hypersetup{bookmarksnumbered=true,pdftitle={Human-Readable Mating Procedures for KRK and KQK with Instruction-Aware Exhaustive Verification},pdfauthor={Daniel B\"achli}}`.
  Tested in both engines; page content unchanged. (First-pass O12.)
- **S14 The three unnumbered bookmarks land below their headings** ("Use of
  AI assistance", "Chess-piece artwork notice", "References", p. 12), in
  both builds, so a viewer that honours the target scrolls the heading out
  of view. Drop the explicit `\phantomsection` at lines 22, 858 and 870;
  `\section*` already sets an anchor 6.7 pt above each heading. Tested in
  both engines; the digest and the rendering are unchanged.
- **S15 Figure and table links land at the caption, below the content.**
  Adding `\usepackage[all]{hypcap}` after line 17 moves the targets to the
  top of each float (tested with Tectonic only; hypcap is not installed in
  the local TinyTeX, so install it and test the pdfLaTeX build first).
- **S16 Appendix C's phase zero splits across pp. 27-28** in both builds:
  its entry condition ends p. 27 and its only rule starts p. 28. Since the
  appendices are the recommended printed copy, Daniel may want
  `\Needspace` before the phase headings (generated by
  `paper/tools/instructions_to_tex.py`, or patched after line 915). This
  changes the digest and must be checked in both builds.
- **S17 Reference [9] prints "FIDE laws of chess".** `references.bib:21`:
  `title = {{FIDE} {Laws of Chess} taking effect from 1 {January} 2023}`.

## Optional record items before the tag

- **T1 The Gemini half-board record's verdict paragraph is stale.**
  `decisions/gemini-krk-half-shared-2026-12-06.md:24-25` still say "The
  playing instructions are unchanged ... listed below for Daniel's
  decision", while lines 63-67 and 139-145 record his decisions and one
  adopted wording. Replace with "No permitted move, priority or continuation
  changed. Gemini's wording points and proposals are listed below with
  Daniel's decisions; he adopted one, so the instructions now say “Start
  with phase zero.”" Keep the heading that row 182 of the readiness record
  links.
- **T2 Five of the six linked review records keep older titles.** Their H1
  lines say "instruction-first review" (four) or "independent review" (one);
  only the Gemini half-board record says "independent AI review". No link
  points at these headings, so retitling keeps every link. The Gemini
  quarter-board record names no coordinator (its commits are Codex's), and
  its line 98 says a second reviewer "is still due", although Grok reviewed
  the same excerpt on 2 December and the paper links both. Leave "Grok's
  high-level review" in the Grok half-board record as it is: dated
  high-level records keep their names (decision of 2 December).
- **T3 The verification record's scope rule** (lines 158-161) says later
  commits that change only documents, the paper or records leave "these
  results" in force. The example games check reads Appendix D from
  `paper/paper.tex`, and the documentation and glossary gates read documents.
  Suggested: "... leave the program, graph and Lean results in force. The
  example games check and the document gates read the paper and documents;
  the release-branch verification (RELEASING.md step 5) repeats them."
- **T4 The first pass's Segoe UI question is answered** but not recorded:
  the Segoe UI subsets in all 15 figure PDFs carry OS/2 fsType 8 (editable
  embedding), so the figures need no re-export. One line in the readiness
  record would close it.
- **T5 The linked proof guide opens with "Development draft".**
  `proof/README.md:3-15` also calls the work an experiment, and its
  comparison sections cite older runtime identities only. The tag will freeze
  it. If Daniel agrees, start it with "Lean 4.36.0, release 1.0.0." and the
  current limitation (the Lean files changed on 30 November have not been
  read against the instructions again), and mark the older runs as earlier
  runs. Daniel's decision.
- **T6 `paper/README.md` lists finished items as open.** Under "Open items
  before the gate", the Bramer and Bratko note reports a finished check
  (and drops Bratko's "with White to move"), "Confirm the measurements ... on
  the final candidate" is done by the 6 December record, and the arXiv
  category is still "to assess", while `RELEASING.md:176-177` selects cs.LO;
  `docs/authorship-and-publication.md:74` says the same. Keep only the open
  release items there and state the category Daniel confirms.

## Closure of the first pass

| Item | Status | Note |
| --- | --- | --- |
| C1 | Partly closed | Move numbers dropped as proposed; the figures and games still cannot be told apart (P3). |
| C2 | Closed | Only "independent AI review(s)/reviewers" remains. |
| C3 | Closed | Table 1 has the Notes row; Table 2's row is "Endings and markers (*)"; line 637 corrected. Row order differs (S3). |
| C4 | Closed | Explanation at lines 689-693 agrees with the records; its last clause needs P2. |
| C5 | Closed | Controller defined at first use; one leftover "the author's program" (S3). |
| C6 | Closed | Instruction model defined before Table 1. |
| C7 | Closed | Certificates introduced before use. |
| C8 | Closed | Reviewers wrote the selectors; Claude Code coordinated four comparisons and Codex two (the Gemini quarter-board record names no coordinator; T2). |
| C9 | Closed | Rook paragraph first. |
| C10 | Closed | `\cite{hurd2005}` after "fastest win". |
| C11 | Closed | Blue URLs, tool paths and `decisions/` named. |
| C12 | Closed | The paper links the 6 December record, measured at `0bc5bba0`. |
| C13 | Closed | Daniel's decisions are in the Gemini half-board record (stale verdict paragraph: T1). |
| C14 | Closed | The example games check covers Appendix D and passed in the final run (record wording: R1). |
| C15 | Closed | Alternative fix: a live link to the author's page; the PDF is byte-identical to Daniel's copy. |
| C16 to C21 | Closed | As specified. |
| C22, C23 | Closed | No draft comment, `\todo` or review notes remain; 24 entries kept. |
| C24 | Closed | Digest restored (64 hex characters). |
| O1 to O10, O12 | Not taken, no decision recorded | O1, O2, O3, O10 and O12 are raised again as S1, S7, S2, S10 and S13. |
| O11 | Closed | Table 1 at the top of its page; review bullets kept whole. |
| Further 1, 2, 4, 5, 7, 8 | Not taken | Unchanged. |
| Further 3 | Partly | The Bramer half was done after the purchased-copy check. |
| Further 6 | No longer needed locally | Neither build splits a reference entry; arXiv's preview remains (L3). |
| Open check 1, 2 | Open | Wait for the tag and the archive record (L1, L2). |
| Open check 3 | Partly | Final run passed at the cited identity; the model counts are still unrecorded (R2). |
| Open checks 4 to 6 | Closed | Gemini decisions; Bramer 1982; Bratko 1978. |
| Open checks 7, 8 | Left to Daniel | Readiness row 185 accepts the publisher's record. |
| Open check 9 | Superseded | By C15's live link. |
| Open check 10 | Open | arXiv preview (L3). |
| Open check 11 | Answered, not recorded | fsType 8 (T4). |

## The reader's view

The fresh reader, who had not seen the earlier reports, could state from the
PDF alone:

- **What the paper contributes:** three complete written procedures,
  printed in Appendices A to C, and their verification. The procedures leave
  the player only local geometric tests, with no test for stalemate, loss
  of the piece or a faster mate. The verification is the exhaustive graph,
  the instruction-aware checks with a separately written instruction model,
  the cross-check by two independent AI reviewers, and Lean. The difference
  from the closest verified work, Janičić, Marić and Maliković, is stated
  fairly.
- **Which starts and choices the guarantees cover:** every legal
  White-to-move placement with no castling rights and a zero clock, every
  White move the first applicable rule permits, including all tied
  candidates and free choices, and every legal Black reply. It also knew
  what is not covered: Black-to-move starts, earlier history, optimal play,
  other boards, and whether a person applies the text correctly.
- **What each verification establishes and what it does not:** the graph
  shows that the controller's moves mate universally, not that they are
  exactly the moves the prose permits. The instruction model and the AI
  reviewers compare readings of the text. Lean proves the bounds for its
  own definitions. The paper states each limit.
- **Where the instructions and the evidence are:** Appendices A to D, the
  repository at the release tag, and the records linked in Sections 5.3
  and 8.

It stumbled over the items now listed as P1, P2, S2, S4, S5, S6, S7 and S8,
and over the several counts of "states" (S3).

## Later checks

- **L1 After the tag.** Signed out, open the ten `1.0.0` links (six review
  records, proof guide, verification record, `README.md#verify-the-methods`,
  `tree/1.0.0`). Build the tag and confirm that `krk_daniel build-id`
  prints `443117dacc17f82e` and that the audits reproduce Table 3. Run
  `git diff --stat c637bd14 <tag commit>` as the verification record
  requires. Send the PDF to an endorser only once the tag exists.
- **L2 After the archive record.** The DOI `10.5281/zenodo.24607246`
  resolves to version 1.0.0; title, year and creator agree with reference
  [1] (which BibTeX plain prints in sentence case); the archived
  `paper/paper.pdf` is byte-identical to the tagged file. The record's
  licence statement must cover the whole archive as `LICENSE` does:
  software GPL-3.0-only, written material CC BY 4.0, artwork under its own
  licences, not CC BY 4.0 alone.
- **L3 arXiv form and preview.**
  - Paste the abstract as plain text without TeX braces (`175,168`, not
    `175{,}168`) and without PDF ligatures; it has 1,035 characters.
  - Choose the licence CC BY 4.0; arXiv states the choice is irrevocable.
  - Use the plain title and the author with umlaut. Confirm the category
    with Daniel (cs.LO per `RELEASING.md`, still listed as open in
    `paper/README.md`; T6). Leave the journal-ref empty, and the DOI field
    too unless Daniel decides otherwise: arXiv's DOI field is for another
    version of the article, while the Zenodo DOI is the artifact archive [1].
  - In the preview: a clean pdfLaTeX compile with no error from the
    references bookmark patch (line 23); no "?" references; 32 pages; the
    25 bookmarks; the same text as the reading copy after normalisation;
    page boundaries differing only at pp. 9/10 and in the reference list;
    the figures beside their text; the V(n) display readable; the margin
    stamp clear of the text. Click one `1.0.0` link, one DOI and the
    Springer and Open University PDF links.
- **L4 The release rebuild.** The release commit recompiles
  `paper/paper.pdf`, so its SHA-256 changes even without a text change.
  Compare:
  - `git diff 398a2496 <tag> -- paper/`, which should show only the adopted
    corrections;
  - the page-text digest, extracted with the same poppler version or with
    both PDFs side by side: `d01b9b13…` if no text correction is adopted,
    otherwise a new digest recorded after the corrections, with the changed
    pages read again;
  - page renderings (pdftoppm), the link annotations and named destinations
    (against this review's link list), the 25 bookmarks and the metadata.

  If any of P1 to P4 or S-items is adopted, read again the pages it touches:
  pp. 1, 9-10 (the bullets across the break), 5-7 (figure placement) and 11,
  plus any page whose break moves.

## Limits

- No Rust, Lean or live checks were run. The program, graph and Lean results
  are carried forward from the 6 December verification record. The pair
  counts of R2 were read from retained outputs, not recomputed.
- The 24-entry bibliography check was carried forward and re-checked only
  where the text changed or the brief asked. De la Villa's printed pages and
  Thompson 1986 beyond its publisher record were not consulted.
- The Cloudflare-protected pages were judged from their response headers,
  not opened in a browser.
- The tag, the archive record and arXiv's form and preview could not be
  checked (L1 to L3).
- Purchased sources were read in place only.
