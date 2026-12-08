# Release-day review of the 1.0.0 paper, 7 December 2026

Reviewed commit `c4f3c9a0c058c9aa8224fe0772908aa1df7eff25` on
`codex/post-0.8.0`, as the
[brief](paper-c4f3c9a0-release-day-review-brief-2026-12-07.md) names it. The
branch tip at the start, `cf8d8d72`, adds only the brief, and the branch did
not move during the review. Reviewed PDF: `paper/paper.pdf`, 33 A4 pages,
SHA-256 `e9dca42ad7f308113ccb7311a410a0fd1b689eafdabe188effa173887aa96cc7`.
SHA-256 of the `pdftotext -layout` output (Poppler 26.07.0):
`48cdf887424be82624ece0fc2b8479e44f68fdea4275e959d4403e5bd5b38abb`; of plain
`pdftotext`: `f9f677ffc4a5cae6a5634ff38e88a88a524822a227100f9ba0fb258beebefc4b`.
Chess runtime source identity `443117dacc17f82e`, recomputed from the
exported sources.

Reviewer: Claude Code 2.1.331 in the Claude desktop app 7.37095.0. The
coordinator and all twelve agents ran on Claude Opus 5.5 (`claude-opus-5-5`)
at effort max, as each agent's transcript records.

**Status.** Claude Code co-developed the paper and the methods. This is a
manuscript cross-check, separate from the independent instruction reviews
recorded for the publication gate, which still reads NOT READY FOR FURTHER
PUBLICATION until Daniel's readiness decision. No paper, record or document
file was changed; every correction below waits for Daniel's decision.

## Verdict

**The pinned PDF needs two specified corrections before it goes to an
endorser. It has no blocker.** Both corrections are single sentences in
Section 5.3 that the review records contradict: the reviewed text did not
"begin" with its starting sentence (R1, p. 9), and Codex repaired the two
comparison programs that Claude Code wrote, with Claude Code auditing the
repairs (R2, p. 10). After these two edits and a rebuild, the PDF is ready
for endorsement. No chess statement, game, figure, number, link or citation
was found wrong, and no possible method problem was reported or found.

**The sources build as a standalone submission.** The 20-file test ZIP the
brief prescribes builds in an empty folder with pdfLaTeX, BibTeX and two
further pdfLaTeX runs, under TeX Live 2026 and TeX Live 2025, to 33 pages
with no unresolved citation or reference and no missing figure. arXiv's
current rules accept the package as `RELEASING.md` defines it: arXiv now runs
BibTeX itself when no `.bbl` file is uploaded.

**The fresh reader would endorse the paper as it stands.** With only the PDF,
it reimplemented the three procedures from Appendices A-C and reproduced the
paper's central results exactly: every start mates; the longest lines are 37,
36 and 31 White moves; the means are 18.1436, 24.9089 and 14.3818; and its
state spaces have exactly 313,984, 289,888 and 288,336 states, the Lean and
instruction-model pair counts of Sections 5.4 and 6. Its own points are
optional; with the agents' other optional points they are listed below.

| Where a correction lands | Items |
| --- | --- |
| The endorser's PDF (edit `paper.tex`, then rebuild) | R1, R2 |
| Optional, in the PDF | O1 to O9 |
| Optional, a later revision of the method documents | M1 |
| Optional, in repository records before the tag | T1 to T6 |
| Release process before the tag | P1 to P5 |
| After the tag, the archive record or in arXiv's form and preview | L1 to L4 |

Any adopted text correction changes the page-text digest above; the release
rebuild then has to be compared with the new digest (L4).

## Required corrections

### R1 Section 5.3 says the reviewed text "began" with its starting sentence

- **Where:** PDF p. 9; `paper/paper.tex:700`.
- **Found by:** tracks 2a and 3a independently, the track 3b verifier and
  the fresh reader (as a note, F14). **Verification:** confirmed by the
  verifiers of tracks 1, 2a and 3a; reproduced by the coordinator.
- **Evidence:** "Both reviewers received the same text for each procedure.
  That text began “Start with the first phase.”" The reviewed half-board text
  kept in `decisions/evidence/gemini-krk-half-shared-2026-12-06/workspace/instructions.md`
  (SHA-256 `2be3ea6d…`, the reviewed digest in the readiness record and in
  both reviewers' packets) opens with "# KRK half-board" and "We play White's
  king and rook against Black's king …". "Start with the first phase." is its
  line 89 of 265, in "How to follow the instructions", after the scope
  paragraph, the Note convention and all definitions. Putting the sentence
  back into the current excerpts (`tools/make_instruction_litmus.py`)
  reproduces all three reviewed digests (`2be3ea6d…`, `55b00c59…`,
  `3ae6200c…`), with the sentence at line 89 of 265, 90 of 313 and 79 of 205,
  each text opening with its title. The paper's own Appendices A-C open with
  "We play …" (pp. 16, 21, 27) and carry the sentence on pp. 17, 22 and 28.
  The rest of the paragraph holds: this sentence is the only difference, and
  it explains the different digests. The wording entered with Daniel's
  rewording of S9 (`9fe0cda6`); the fix leaves its "in agreement" core
  untouched. Point 9 of the brief repeats "began" and should not be carried
  into later records.
- **Smallest fix:** at line 700 replace "That text began" with "That text
  said". The line gets shorter, so no reflow is expected.
- **Related, optional:** Section 3 (p. 4, line 312) says the shared structure
  is "stated at the start of each text"; it is stated in "How to follow the
  instructions", after the definitions. The closing review's S4 wording,
  "which each text states before its playing instructions", would fix it.

### R2 Section 5.3 credits the comparison programs to Claude Code alone

- **Where:** PDF p. 10; `paper/paper.tex:746-748`.
- **Found by:** tracks 2a and 3b independently. **Verification:** confirmed
  by both verifiers; reproduced by the coordinator.
- **Evidence:** "The AI assistants that helped develop the project … wrote
  the programs that measure a selector and compare it with the controller:
  Claude Code wrote them and Codex audited them." The two programs are
  `tools/review_checker.py` and `tools/review_paired_compare.py`.
  - `git log c4f3c9a0 -- tools/review_checker.py tools/review_paired_compare.py`:
    Claude Code wrote `97116fd1` and `0f87506e` (after the pilot `20af96e3`);
    Codex wrote `7a41055e`, `06fb64e6`, `f5a9062d` and `784165da`, all on
    1 December.
  - `git blame` at `c4f3c9a0`: Codex's four commits supply 164 of the 741
    lines of `review_checker.py` and 121 of the 442 lines of
    `review_paired_compare.py`.
  - The records say the same. The adoption record: "Claude Code and Codex
    audit each other. Whoever writes a review program, the other checks it."
    (`decisions/shared-review-checker-2026-12-01.md:27-28`). The repairs:
    "Codex carried out the implementation and verification."
    (`decisions/shared-checker-repairs-2026-12-01.md:3`); "Codex implemented
    the fixes" (`decisions/quarter-review-preflight-repairs-2026-12-01.md:3`).
    The audits of the repairs (`quarter-review-preflight-audit`,
    `selector-exception-repair-audit` and `selector-return-repair-audit`,
    lines 5-6 of each): "Audit by Claude Code under Daniel's reciprocal-review
    decision; Codex wrote the repair[s]."
  - All six reviews ran the repaired versions: the records give the program
    hashes `f379ab58…` and `e922cffd…`, those of `784165da` and of
    `c4f3c9a0`.

  The sentence therefore names only the first round and gives the versions
  actually used, and their last audit, to the wrong assistant. No guarantee
  depends on it, and the AI statement on p. 13 ("reviewed each other's work")
  already agrees with the records.
- **Smallest fix:** replace "Claude Code wrote them and Codex audited them."
  with "Claude Code wrote them, Codex audited and repaired them, and Claude
  Code audited the repairs." An equally true shorter alternative: "Claude Code
  and Codex wrote them and audited each other's changes." Page 10 is full, so
  after the rebuild check in both builds that the three review bullets stay
  whole and that Table 2 keeps its place at the top of p. 11.
- **Note:** the reviews also ran a supplementary board comparison
  (`tools/review_board_compare.py`, written by Claude Code; no Codex audit is
  on record). The paper does not describe it and reports only the paired
  comparison's results, so the sentence reads as being about the two shared
  programs. If Daniel wants that explicit: "… wrote the two programs that
  measure a selector and pair its states with the controller's: …".

## Optional points

Each point below was confirmed by a verifier. None is needed for
endorsement. They are ordered by how likely a reader is to be misled.

### In the PDF

- **O1 Figure 2's centre panel shades a quarter cage with White's king
  inside it** (track 2b; the fresh reader's F7). p. 7. The panel shows the
  position after 4…Kf4 (White Ke2 and Rd2, Black Kf4) and shades the block
  d2-h8, which contains White's king. Appendix B (p. 21) requires "our king
  is outside the whole block", so that position has no quarter cage until
  5.Rd3 forms d3-h8. A reader comparing figure and definition may conclude
  that the king can stand inside a cage. The rules are consistent, because
  3.2 is a manoeuvre, and the method book draws no cage in its 3.2(2)
  diagrams. Caption fix, no re-export: at lines 457-458 replace "so 5.Rd3
  shrinks the cage (centre)." with "so 5.Rd3 shrinks the cage that 3.Rd2
  formed (shaded, centre)." This also names the 3.Rd2 that the caption now
  skips between the left panel (rook on c2) and the shrink target e2.
  Alternative: "… (centre). The shading shows the cage before 4.Ke2; 5.Rd3
  makes the smaller cage d3-h8." Check afterwards that Figure 3 stays on p. 7.
- **O2 The front matter does not say that the whole-domain Lean results trust
  the compiler** (F1). The abstract (p. 1) and contribution 4 (p. 2) say the
  formalisations "establish" and "prove" the bounds; only Section 5.4 (p. 11)
  says that the certificates use `native_decide` and trust Lean's compiler
  and C toolchain. A cs.LO reader of the front matter may assume
  kernel-checked proofs. At line 141, after "every permitted game", add ",
  using compiled evaluation that trusts Lean's compiler and C toolchain
  (\secref{sec:lean})".
- **O3 Section 5.4 does not say what the kernel replays show** (F4). p. 11,
  line 784: the replays of one longest game per procedure show that each
  bound is attained; the bound itself rests on the compiled certificates.
  Add ", which shows that each bound is attained" after "37, 36 and 31 White
  moves". Optional further, as the first pass's O6 asked: "The games run from
  White Ka1 and Rc1 against Black Kb3 (37.\,Rh7\#), White Kb1 and Rh8 against
  Black Ke3 (36.\,Rf8\#) and White Kb1 and Qa1 against Black Kd2
  (31.\,Qb7\#)." These are the kernel games of `proof/README.md:84, 121, 179`.
  Keep "at most two heights are possible along a game" as it is: heights are
  keyed by board, side and one of five stages, so the fresh reader's
  rewording without "along a game" would be false for KRK half-board.
- **O4 The Appendix A and B guarantee sentence is not scoped to reached play**
  (F2). Appendices A and B (pp. 17, 22) say "The instructions guarantee that a
  rule whose condition holds supplies at least one move." Appendix C (p. 28)
  scopes its guarantees to rules the instructions actually lead the player to
  check, and Section 5.3 (p. 10) reports rules that would supply no move in
  states play never reaches. Unreached witness for B: White Ka1 and Rd4
  against Black Kf6 (`8/8/5k2/8/3R4/8/8/K7 w`) resumed at 3.1, where 3.1-3.4
  supply no move; from that board play actually starts in phase one. Read in
  context the sentence describes play that follows the instructions, and the
  rule-priority layer checks it in all reached play. Paper-only fix at
  lines 754-755: "None of the cited states is reached in play; the guarantees
  stated in Appendices A-C concern play that follows the instructions."
  Changing the appendices themselves is M1.
- **O5 The zero-clock domain leaves the usual practical start unaddressed**
  (F6). After a capture with Black to move, the first White-to-move position
  has clock 1, outside the stated domain, although the permitted moves do not
  depend on the clock. A fifty-move claim before mate is impossible for a
  starting clock of at most 101 - 2V half-moves: 27, 29 and 39. Only if
  Daniel wants it, after "… within the fifty-move
  limit~\cite{fide-laws}." (line 823): "The permitted moves do not depend on the
  clock; from a starting clock of at most 27, 29 and 39 half-moves
  respectively, as after a capture with Black to move, no fifty-move claim is
  possible before mate." Do not say the guarantee holds for any clock: with a
  large clock a draw claim or the 75-move rule can end the game before mate.
- **O6 The starting-sentence paragraph breaks the method order** (track 2a).
  p. 9, lines 701-703 name KRK half-board, KQK Knight Follow, then KRK
  quarter-board, the only departure from the standing order in the body. With
  R1: "… name that phase instead: ``Start with phase zero.'' for KRK
  half-board, ``Start with phase one.'' for KRK quarter-board and ``Start
  with phase zero.'' for KQK Knight Follow."
- **O7 The runtime identity covers 17 of the 23 Rust source files** (tracks 3a
  and 3b). Table 3's caption (p. 12) calls it "a digest of the controller's
  Rust sources". The six files outside it,
  `src/krk/quarter_{edge_opposition,final_rank,fixed_play,half_finish,opposition_mate,rank_chase}.rs`,
  are unadopted experiments, compiled in but reached only through their own
  flags; every code path behind Table 3 is inside the digest. For the exact
  scope: "a digest of the 17 runtime Rust source files listed in the
  controller's \texttt{src/lib.rs}", or one sentence in the release candidate
  record instead. Do not edit `src/lib.rs`, which would change the identity.
- **O8 In the arXiv build the lead-in "Concretely:" ends p. 8** (track 4). In
  the pdfLaTeX build only, p. 8 ends "… without a value. Concretely:" and the
  four-step list starts p. 9. Tested fix: at line 577 replace
  `\smallskip\noindent\begin{minipage}{\linewidth}` with
  `\nopagebreak\smallskip\noindent\begin{minipage}{\linewidth}`. pdfLaTeX
  then ends p. 8 at "… when one of the first three assumptions" and keeps the
  sentence with its list; pp. 10-33 keep their page ends; the Tectonic reading
  copy keeps both text digests.
- **O9 "The reviewers wrote no measuring or comparing code"** (track 3b).
  p. 10. True of selector measurement and controller comparison, but the
  reviewers did write sample-game players, and Grok tested its own selector on
  8,000 random positions. Stricter, if wanted: "so the reviewers wrote no code
  to measure their selectors over the domain or to compare them with the
  controller".

### In the method documents, a later revision

- **M1 Wording points the fresh reader found in Appendices A-C.** Appendices
  A and B state the move guarantee without Appendix C's scope paragraph (O4);
  Appendix A's definition of the king approach square uses "rank play"
  (p. 16) before phase two defines it (p. 19); Appendix C's introduction
  speaks of "mating manoeuvres" although Knight Follow has no manoeuvre in
  Section 3's sense, and Appendix B counts one-step branches of the rare
  corner start mate as manoeuvre moves. No reader can play a wrong move from
  any of them. Each fix edits a reviewed method document: it changes the
  excerpt digests, makes Section 5.3's "This is the only difference" untrue,
  needs Daniel's explicit agreement, and KQK Knight Follow is frozen. A
  wording proposal on the guarantee sentence is already recorded
  (`decisions/claude-krk-half-shared-2026-12-05.md:122`), and Daniel declined
  a related clarification of the approach-square definition on 6 December
  (line 121). For the paper, Section 3's "a manoeuvre of two or three
  numbered moves" (line 332) could read "up to three".

### In repository records before the tag

- **T1 The Lean sources and comparison scripts still say "experiment, not
  project evidence"** (track 3a). The headers of 14 Lean files and of both
  comparison scripts in `proof/` carry the label, for example
  `Theorem.lean:3-4`, `KnightFollowTheorem.lean:3-4`, `QuarterWitness.lean:3`
  and `compare_reachable.py:3`, the script behind the cited pair counts. The
  paper presents these
  as the release's Lean results and links the proof guide. Leave the sources
  unchanged (an edit would change `proof/` after `c637bd14`). After
  `proof/README.md:14` add: "Some source headers still say “experiment, not
  project evidence”. The theorems, the kernel-replayed games and the
  comparison of 6 December described above are the results of release 1.0.0
  that the paper cites."
- **T2 The proof guide attributes the 33-move bound to the CADE 2015 paper**
  (track 3a). `proof/README.md:573-578`. The CADE 2015 paper contains neither
  33 nor 175,168; the 2019 article (arXiv 1801.07528, Section 4.1.1) gives
  both, for a deterministic version of the strategy, as the paper correctly
  says. Replace lines 573-578 with: "- Marić, Janičić and Maliković proved a
  variant of Bratko's KRK strategy correct in Isabelle/HOL with the Z3 solver
  (CADE 2015). Their later paper reports, for a deterministic version of the
  strategy, a bound of 33 White moves over the same 175,168 positions, and
  compares a plain program, a constraint solver and a proof assistant:
  <https://arxiv.org/abs/1801.07528>. Their proof follows route 2. Details of
  its size and effort were not verified here."
- **T3 `paper/README.md` lists post-gate items under "Open items before the
  gate"** (track 2a). Lines 114-119: recording the tag and DOI and selecting
  cs.LO come after the gate. Heading: "## Open release items".
- **T4 The readiness record's other stale lines** (track 3a). Besides
  candidate `a5eae1ef`, "32 pages" and its hashes (known, brief point 11),
  row 185 still says the quarter-board print edition "must be rebuilt"; that
  was done in `c5601fd6`, and the pinned PDF (`1da415a5…`) contains the
  "Keep the rook guarded" tip of `bb00c549`. Row 182 names only the review of
  `a4b2230e`. For the release candidate record: "The quarter-board print
  edition was rebuilt with the tip in `c5601fd6`; all three print editions
  are rebuilt with the release date before tagging", and name the closing
  review of `398a2496` and this review in the "Claim scope and manuscript"
  row.
- **T5 No project check covers the Appendix D shading marks** (track 2b).
  `tools/checks/example_games_check.py:115` strips `\shortreply` before it
  compares. This review recomputed the marks three times independently
  (track 2b, its verifier and track 3a) from the graph exports, with White's
  fastest permitted play against Black's longest defence: all 56 Black replies
  agree, 8 marked and 48 unmarked. Recompute them whenever Appendix D or a
  controller changes.
- **T6 The marker layer alone does not enforce the second step of 3.2, 5.R2
  and 5.F2** (track 3b, narrowed by its verifier).
  `tools/checks/move_choice_counts.py:59-66` drops `R2.2`, `MR2.2` and
  `MF2.2` from the expected set instead of checking them. The suite still
  rejects a second step with several moves: the live check "continuations"
  (`tools/checks/explicit_continuations_check.py`) reports "R2.2 restoration
  is not unique" and pins 5.R2(2) and 5.F2(2) to one square, as the verifier
  showed by injecting extra moves. In reached play each of these steps allows
  exactly one move. After the release, at Daniel's discretion: add the
  assertion to `verify_markers`, or a comment naming the continuation check.

### Release process before the tag

- **P1 Release-day dates** (track 3a). The three books print "6 December
  2026" with `datetime="2026-12-06"`; `CHANGELOG.md:3` and the anchor in
  `README.md:11` say 2026-12-06. `TASKS.md:10` covers this: all of them take
  the actual release date. For a 7 December tag: "… — 2026-12-07", the
  anchor `#100--checkmating-a-lone-king--2026-12-07`, and the three books
  rebuilt. The paper is unaffected (reference [1] gives the year only).
- **P2 `paper/README.md` keeps its pre-gate status unless the readiness
  commit updates it** (track 2a). Lines 3-6 say "proposed 1.0.0 manuscript"
  and "NOT READY …". The gate's list of files to update
  (`publication-readiness.md:240-242`, which `RELEASING.md:57-58` also uses)
  names only the root `README.md`. Update it with the others; whether to add
  it to the list is Daniel's decision.
- **P3 Copy the arXiv metadata from the source, not the PDF** (track 4). The
  reading copy's text layer carries ligatures (U+FB00 to U+FB03) and curly
  apostrophes; arXiv's metadata fields accept ASCII only and reject such text
  with "Bad character(s) in field". `RELEASING.md:192-193` says "Copy the
  title, author and abstract from the tagged manuscript". Suggested: "Copy the
  title, author and abstract as plain ASCII text from the tagged
  `paper/paper.tex`, not from the PDF (title on one line without `\\`, author
  without `\thanks`, and 175,168 and 144,508 for `175{,}168` and
  `144{,}508`),". This carries the closing review's L3 forward.
- **P4 Nothing ties the endorsement or the submission to the DOI of reference
  [1]** (track 4 verifier). Reference [1] prints
  `https://doi.org/10.5281/zenodo.24607246`, which returns 404 until the
  Zenodo record is published. `RELEASING.md` makes the deposit a separately
  authorized step, and its arXiv steps 3 and 4 do not require the DOI. Before
  sending the endorsement request or choosing Submit Article, confirm that the
  DOI resolves to the published 1.0.0 record, or have Daniel decide
  explicitly to go ahead while it is reserved.
- **P5 After the corrections.** Rebuild `paper/paper.pdf`, read pp. 7-11
  again in both builds (R1, R2 and O6 touch pp. 9-10, O1 p. 7, O8 pp. 8-9 of
  the pdfLaTeX build), and record the new PDF hash and page-text digest.
  Confirm with `git diff --stat c637bd14 <release commit>` that no runtime
  source, method document, checker or package configuration changed, as the
  verification record requires. The example games check and the document
  gates read the paper, which changed after the 6 December run; the
  release-branch verification (`RELEASING.md` step 5) repeats them.

### Considered and not raised

- **F3** (what the state counts count): the paper defines a state and a
  paired state (p. 10), the remembered state (Section 5.1) and graph nodes
  (Table 3); the exact reconciliation needs the implementations, which the
  records hold. Refuted by the verifier.
- **F5** ("We verify both … whether it follows the instructions"): the abstract
  says at once how ("checking rule priorities, permitted choices,
  continuations and endings"), and Section 5.1 states what no layer proves.
  "We check both" would do if Daniel wants it; the first pass's O1 raised the
  same and Daniel kept "verify" when he applied S1.
- **F8** (the title asserts human readability; add an untested-readability
  sentence): settled by Daniel's 2026-11-18 framing, which rules out such
  disclaimers, and by the decision to keep the title.
- **F10** (Figure 3 colours): the blue knight trace stays unexplained by
  Daniel's decision; the amber f1 in the right panel is a figure-only
  inconsistency, and the caption names g1 and h1 as Black's squares.
- **F11** (links and digests not printed): settled by the first pass's C11;
  the links work on screen, and the paths of the evidence folders are printed.
- **F12** (Capablanca's example): the paper does not claim the method plays
  9.Ra4+. From that position the controller permits only 9.Rb8 (2.F7).
- **Track 2b's note on three panel labels** ("check in opposition", "shrink
  with the rook", "invert from the edge") that shorten rule headings: none can
  be taken for another rule.
- **Track 3b's note on the kinds of unreached case** listed in Section 5.3:
  the list is not exhaustive (Grok's half-board record also cites a stated
  mate that is not mate and a move with no continuation), but the sentence is
  true and points to the records.

## How the review was done

**Groundwork by the coordinator**, on one `git archive` export of
`c4f3c9a0` (3,929 files) in the session scratchpad, before the agents
started:

- The committed PDF, its two text digests and the Poppler version, as above.
  The runtime source identity was recomputed in Python from the 17 files
  that `src/lib.rs` hashes: `443117dacc17f82e`, which the checkout's
  `krk_daniel`, `kqk_daniel` and `krk_multi` also print.
- Baseline: `git diff --stat c637bd14 c4f3c9a0 -- src proof tools tests Cargo.toml Cargo.lock docs/methods`
  lists only the quarter-board print edition (`c5601fd6`) and
  `proof/README.md` (documentation). No runtime source, Lean source, checker,
  test, package file or method document changed since the verified baseline,
  so the program, graph and Lean results of the 6 December verification record
  carry forward. The three graph exports give 242,840, 176,672 and 195,148
  nodes and are byte for byte the recorded graphs.
- A Tectonic 0.17.0 rebuild of the export has the same two text digests, and
  all 33 pages are pixel-identical to the committed PDF at 110 dpi.
- The arXiv test ZIP as the brief prescribes (SHA-256 `3b605e6d…`):
  `paper.tex`, `references.bib`, the three `generated/*.tex` files and the 15
  figure PDFs, 20 files, each byte-identical to the export. Extracted into an
  empty folder and built with TinyTeX (TeX Live 2026, pdfTeX 1.40.29, BibTeX
  0.99e): `pdflatex`, `bibtex`, `pdflatex`, `pdflatex`, all exit 0; 33 pages;
  no LaTeX warning, no undefined citation or reference, no missing figure, all
  36 fonts embedded; one underfull line in reference [20]. Track 4 repeated
  the build with TeX Live 2025 (final state; arXiv's default is a 2025
  snapshot): the same page breaks, 25 bookmarks and 149 link annotations.
- Page text, 110-dpi page images, the 25 bookmarks and every link annotation
  (148 in the reading copy, 149 in the pdfLaTeX build) with their targets, the
  HTTP status of the 39 distinct URLs, and the paper diff since `398a2496`
  were prepared for the agents.

**Agents**: six reviewers in parallel, each followed by an adversarial
verifier who reproduced every finding from the files and tried to refute it.
Tracks 2 and 3 of the brief were each split in two.

1. *Fresh reading* (track 1, brief point 12): a copy of the PDF, its page
   images and its text layer in a folder outside the checkout, nothing else.
   It ran as an agent type without the project instructions, with no
   repository, record, web access or earlier report; its tool log shows no
   access outside that folder. Its verifier then checked each point against
   the sources and records.
2. *Text changes since the closing review* (track 2a): all 35 hunks against
   the rendered pages, the closing report's items, the bibliography, and the
   changed attributions against de la Villa's chapter one, Bramer 1979,
   Bramer 1982 (purchased copy, read in place) and the FIDE page.
3. *Figures and Appendix D* (track 2b): the nine Section 4 panels, their
   labels and captions against replays of the Appendix D games, the panel SVG
   sources and the Appendix A-C definitions.
4. *Evidence for the headline results* (track 3a): counts, means, pairings
   and Lean claims against the records and the Lean sources, recomputed from
   the graph exports.
5. *New claims of brief point 9* (track 3b): the 4.2 sentence on rule
   3.2(2), the starting-sentence reversal, the models, the authorship of the
   comparison programs, Table 3's runtime identity, Section 5.1's remembered
   state and Section 4.3's mating rules.
6. *What the reader receives* (track 4): both builds, pagination,
   navigation, metadata, front and back matter, arXiv's current rules, the
   `1.0.0` links and the external links.

The twelve agents used about 3.6 million tokens and 1,004 tool calls in
76 minutes; all finished. The verifiers refuted one point (F3), corrected
several fixes and raised F14 to R1. The coordinator reproduced R1 and R2
from the files and the git history before writing the verdict.

### What the tracks confirmed

- **Counts and results.** The roots are exactly the legal White-to-move
  placements (175,168 and 144,508, recounted with python-chess). The longest
  lines 37, 36 and 31 and the means 18.14, 24.91 and 14.38 recompute from the
  graph edges alone, with no cycle, no failing node and every terminal edge a
  legal checkmate. The six reviewer counts (313,984, 288,928 and 288,280,
  both reviewers each), the instruction-model counts and the Lean pair counts
  (313,984, 289,888 and 288,336) equal their receipts, with zero differences.
  Every number repeated in the paper agrees with its other occurrences.
- **Lean.** Section 5.4 is accurate and not overstated. In the 6 December
  build log each of the six whole-domain theorems depends on one
  `native_decide` axiom, and the three longest-game witnesses only on the
  standard axioms; the toolchain is v4.36.0. The repetition statement, the
  position identity and the "at most two heights" argument match the sources.
  The three witness games replay legally to mate.
- **The Section 4.2 sentence holds in all reached play.** Three independent
  implementations of the Appendix B definitions (track 2a, track 3b and its
  verifier) checked every 3.2(2) move (6,632 edges from 1,392 nodes): exactly
  one move, equal to the literal rule, the rook guarded by its king, and a
  valid quarter cage with the same corner, 3 to 8 squares smaller. The (*)
  marker check itself establishes only the uniqueness (T6).
- **Section 5.3's other claims.** Both reviewers received the same bytes; the
  retained reviewed texts differ from the current excerpts in the starting
  sentence only. The models `gemini-4-carbon-high` and `grok-4.7`, both at
  high effort, are those of the six records. "None of the cited states is
  reached in play" holds. The two programs contain only the rules of chess.
- **Sections 4.3 and 5.1.** Knight Follow mates only under 0.1 (192 edges),
  4.1 (40) and 1.2 (8), and all 2,472 exits from phase three are target cages.
  The remembered state described in Section 5.1 matches the controller's
  memory types and the graph exports.
- **Figures and Appendix D.** All nine panels show exactly the replayed
  positions their labels name: the four "N.move" panels the position before
  the move with an arrow on it, the five "After …" panels the position after
  it. Every caption statement holds on its position and against Appendices
  A-C, apart from O1. The games replay legally from the printed FENs (51, 37
  and 31 printed half-moves with every check and mate sign; the D.1 side line
  mates); the move tables equal the PGN main lines and the rule headings; the
  notes under the tables are true; all 56 shading marks are right.
- **Bibliography and attributions.** BibTeX plain, 24 entries, all cited, 36
  citations resolved, no warning; Wikibooks KQK is [22] and KRK [23]. The
  changed sentences agree with de la Villa's Ending 6 (positions 6.2 and 6.3),
  Bramer 1979 and 1982, the FIDE page title and
  `paper/tools/optimal_maxima.py` (16 and 10, rerun). Section 4.1.1 of
  Janičić, Marić and Maliković 2019 gives the 33 moves, 175,168 positions and
  about five seconds the paper cites. The closing review's 24-entry check
  carries forward for the unchanged entries.
- **Closing-review items.** P1, P2 and P4 are closed; P3 is resolved by the
  redrawn figures; S1 to S17 do what each item asked, apart from R1; R2 is in
  the verification record. The method order holds everywhere except O6.
- **Reading copy and arXiv build.** Every internal link lands on its target
  in both builds: figure and table links about 12 pt above the float
  (`hypcap`); whole-label links cover "Table 3", "Section 5" and
  "Appendix D.1"; in "Sections 3 and 4", "Sections 5.4 and 6" and
  "Appendices A, B and C" each later number has its own link; every citation
  link reaches its [n]. The 148/149 difference is line wrapping (one DOI in the
  reading copy, two "trap mate" links in pdfLaTeX). The 25 bookmarks agree in
  both builds and land at or above their headings. No heading, phase heading,
  "Playing instructions" heading or manoeuvre lead-in ends a page, no move
  table or reference entry is split, and the 5.3 bullets stay together on
  p. 10 in both builds; the only exception is O8. Title and author metadata,
  the front matter, the CC BY 4.0 notice, the AI statement, the artwork notice
  with the BSD text, the 24 references and Appendices A-D are present in both.
- **arXiv's current rules** (help pages fetched today): arXiv runs BibTeX
  itself when no `.bbl` is uploaded (an uploaded one must be named
  `paper.bbl`); TeX Live 2025 is the default and contains every package the
  paper loads; `paper.tex` is the only top-level file. The package of
  `RELEASING.md:169-173` therefore meets them.
- **Links.** The nine `blob/1.0.0` targets exist at `c4f3c9a0`, the README
  heading gives the anchor `#verify-the-methods`, and each review link sits
  beside the record its bullet names. No `1.0.0` tag exists yet. The four 403
  responses (two SAGE DOIs, the Open University DOI and PDF) and the Springer
  PDF's "Client Challenge" page are bot protection, not wrong URLs: Crossref,
  DataCite and archived captures confirm the targets.
- **Records.** The quarter-board print edition at `c4f3c9a0` is the
  `c5601fd6` file and contains the tip added in `bb00c549`; its first page
  still gives 6 December (P1). The readiness record's candidate `a5eae1ef`,
  "32 pages" and that candidate's hashes are stale, as known; its other
  checked claims hold.

### Limits

- No Lean build, evidence harness or live check was rerun; their 6 December
  results carry forward on the unchanged baseline (P5).
- The figure export (`make_figures.py`, which needs Segoe UI) was not rerun;
  all 15 figure PDFs were compared with their SVG sources and the replays.
- Ströhlein 1970 and de la Villa's printed pages were not consulted. The
  bot-protected pages were judged from their responses, Crossref, DataCite and
  archived captures, not opened in a browser.
- The tag, the archive record and arXiv's own processing could not be
  checked, and no TeX Live 2023 build was made.
- The purchased Bramer 1982 copy was read in place only; nothing from it was
  copied or saved.

## Checks that wait for the tag, the archive or arXiv

- **L1 After the tag.** Signed out, open `tree/1.0.0` and the nine
  `blob/1.0.0` links: the six review records under their procedures (Gemini
  and Grok for half-board, quarter-board and Knight Follow), the proof guide,
  the verification record, and `README.md#verify-the-methods`, which must
  scroll to "Verify the methods". Build the tag and confirm that
  `krk_daniel build-id` prints `443117dacc17f82e` and that the audits
  reproduce Table 3. Send the PDF to an endorser only after the tag exists
  and P4 is settled.
- **L2 After the archive record.** `https://doi.org/10.5281/zenodo.24607246`
  resolves to version 1.0.0; title, year and creator agree with reference
  [1]; the archived `paper/paper.pdf` is byte-identical to the tagged file;
  the record carries the full commit SHA, the licence statement of `LICENSE`
  (software GPL-3.0-only, written material CC BY 4.0, artwork under its own
  licences) and the release day as publication date.
- **L3 arXiv form and preview.**
  - Paste title, author and abstract as plain ASCII from `paper.tex` (P3):
    the title on one line, the author with umlaut, the abstract with
    `175,168`, `144,508` and straight apostrophes. The abstract then has
    1,078 characters (limit 1,920). Choose CC BY 4.0, which arXiv says is
    irrevocable, and category cs.LO. Leave journal-ref empty, and the DOI
    field too unless Daniel decides otherwise: it is meant for another version
    of the article, while the Zenodo DOI is the artifact archive [1].
  - Upload the ZIP built from the tag, select `paper.tex` and pdfLaTeX, and
    keep arXiv's default TeX Live 2025. Compare the preview with the
    empty-folder pdfLaTeX build, not only with the reading copy, because
    pp. 7-15 break differently by design. Expect 33 pages; 24 references
    resolved by arXiv's own BibTeX run (if not, upload `paper.bbl` from the
    empty-folder build); 25 bookmarks; 149 link annotations; p. 8 ending
    "Concretely:" unless O8 is adopted; the figures beside their text on
    pp. 6-7; the V(n) display; the shaded cells and their legend on
    pp. 31-33; the margin stamp clear of the text. In a normal browser, click
    one `1.0.0` link, one DOI, and the Springer and Open University PDF links.
- **L4 The release rebuild.** `git diff c4f3c9a0 <tag> -- paper/` should show
  only the adopted corrections. If none is adopted, the page-text digest stays
  `48cdf887…`; otherwise compare with the digest recorded at P5, extracted
  with the same Poppler version, and compare the page renderings, the link
  annotations and named destinations, the 25 bookmarks and the metadata with
  this review's lists.
