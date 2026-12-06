# Final preprint review of the 1.0.0 paper, 6 December 2026

Reviewed commit `a4b2230e7b8f0a32c8b692093f04fca8666ca868` on `codex/post-0.8.0`.
Chess runtime source identity `443117dacc17f82e`. The paper files are
unchanged since `9dc695da`. Reviewed PDF: `paper/paper.pdf`, 32 A4 pages,
SHA-256 `a825e9ca8c8eb9da0f085c9686ec4743280e64c360b3ccf7a858c03e0bad6a8f`.

Reviewer: Claude Code in the Claude desktop app 7.37095.0. Reviewers 1 to 4
ran on Claude Fable 5.2 (`claude-fable-5-2`) at effort max. The verifier ran
on Claude Opus 5.5 (`claude-opus-5-5`), because the Fable allowance ran out
before its first run; it re-derived every finding from the files.

**Status.** Claude Code co-developed the paper and the methods. This is a
diagnostic cross-check of the manuscript as an arXiv endorser would receive
it. It is not one of the independent AI reviews that the publication gate
requires.

## Verdict

**Ready after corrections.** No finding is a blocker. Every number, chess
statement, game and citation locator that was checked agrees with its
source. The differing state counts come from pairing two implementations at
the same runtime identity, not from a different program. The endorser's copy
needs small text edits in `paper.tex` and `references.bib` and a rebuild.

No possible method issue was reported or found. Nothing in this review
proposes a change to a playing rule.

| Where a correction lands | Findings |
| --- | --- |
| The endorser's PDF (edit, then rebuild) | C1 to C11, C15 to C21 |
| The PDF only through a link, after the final verification run | C12 |
| Repository records before the tag | C13 (author decision), C14 (final verification run), C24 |
| The arXiv source upload only | C22 (with the gate decision), C23 |
| Optional editorial suggestions | O1 to O12 |

## How the review was done

**Groundwork by the coordinator**, before the agents started:

- The commit was exported with `git archive` and the PDF rebuilt from it
  with Tectonic: the same text on all 32 pages and the same 127 link
  annotations as the committed PDF.
- Appendices A to C regenerate byte for byte from the three method
  documents. Reversing only the starting-phase sentence in each excerpt gives
  the reviewed digests `2be3ea6d…`, `55b00c59…` and `3ae6200c…`.
- The 20 tracked TeX inputs were copied into an empty folder and compiled
  with pdfLaTeX (TinyTeX, TeX Live 2026) and BibTeX: 32 pages, no errors, no
  undefined references, the same text. Pages 8 to 13 and 30 to 32 break
  differently from the Tectonic PDF. No ZIP was recorded.
- Page text, page images at 110 dpi, all 127 links (56 external, 71
  internal) with a mechanical status, the citation contexts of all 24
  references and a list of the paper's numbers were prepared for the agents.
- The three Appendix D games were replayed on the state graphs (byte for
  byte the exports of the 5 December verification): every White move is
  permitted, every rule name is as printed, and the side line 6...Ka3 mates
  on move 8. The marked Black replies were recomputed under the legend's own
  definition (White plays its fastest permitted move, Black defends longest):
  the markers are exactly right.

**Agents**, each with a narrow brief:

1. *Endorser reading.* The PDF only, read end to end as a researcher in
   logic and verification who knows chess but not the project. The TeX
   source was opened afterwards, for line numbers only.
2. *Bibliography and related work.* Every entry against its original: the
   author's local copies first, then the documents behind the printed links,
   then publisher records. Every citation traced to its sentence, and every
   statement of precedence examined.
3. *Internal consistency and numbers.* Cross-references, rule names against
   the appendices, every number against the project's records, and the chess
   statements of the text.
4. *Submission pass.* Layout in both builds, front and back matter, the
   links outside the reference list, and arXiv packaging against arXiv's
   current help pages.
5. *Verifier.* Re-checked all 63 items, merged duplicates, set the groups and
   dropped two.

**Main results of the reviewers.**

- The endorser reading would endorse the paper for cs.LO as an honest,
  bounded verification paper. It hesitated over the state counts (C4), the
  undefined terms that carry the verification claim (C5 to C7), the
  invisible evidence links and the evidence that waits for the tag (C11 and
  the open checks), and the brevity of the Lean section (O5, O6).
- The bibliography check compared all 24 entries and traced all 31 printed
  citations. Every locator (chapter, section, example, table, pages) is
  right, and every figure taken from the literature agrees with its source.
  The paper makes no explicit claim of priority. The table in the appendix
  gives the result per entry.
- The consistency check found every number in agreement with the records,
  every rule and phase name of the body in the appendices, and no chess
  error.
- The submission pass found ASCII-only sources, all 20 inputs present and
  used, no absolute paths, ordinary TeX Live packages, all fonts embedded, an
  abstract of 1,025 characters (limit 1,920), and an AI-assistance statement
  in line with arXiv's policy. arXiv runs BibTeX itself, so the planned upload
  of `paper.tex` with `references.bib` is valid, and `\pdfoutput=1` is not
  needed.

## Corrections

### C1 Figure captions number moves from games other than those of Appendix D

- **Where:** PDF page 5, 6, 7; `paper/paper.tex:358-364, 427-432, 461-467 (link lines at 333, 392, 442)`
- **Reviewers:** agent1 (endorser reading), agent3 (consistency and numbers). **Verification:** confirmed. **Waits for:** none.
- **Evidence:** Each subsection opens with the line 'Illustrated game (Appendix D.x)', but the captions cite other games. Fig. 1 has '6. Kd4 ... 6...Kd6' and its left panel shows Kc3/Ra4 against Kb6, while D.1 plays 6.Rg4+ Kb5 from Ke2/Rb1 against Kd4. Fig. 2 has '7. Ke4 ... 7...Ke2 ... 8. Rd3', while D.2 plays 7.Ke3 Kf5 8.Rd4. Fig. 3 has '7. Qc4 ... 7...Ka7', while D.3 plays 7.Qe1 Kg2 (paper.tex:995-997, 1059-1061).
- **Smallest fix:** Drop the move numbers. Line 360: 'White plays Kd4'. Line 363: 'Black's reply Kd6' and 'The same game ends' becomes 'The game ends'. Lines 429-431: 'Ke4 puts White's king ...' and 'After Black's reply Ke2, the prescribed Rd3 reduces ...'. Lines 464-465: 'The inversion Qc4 ...' and 'Black replies Ka7.'
- **Verifier's note:** Reproduced by comparing the three captions with the Appendix D move tables in paper.tex and with the page 5 image.

### C2 Eight places use another name than 'independent AI review(ers)', including 'blinded instruction-first'

- **Where:** PDF page 3, 8, 9, 11, 12; `paper/paper.tex:234, 573, 622, 660, 777-778, 816, 841, 844`
- **Reviewers:** agent1, agent2 (bibliography), agent3, agent4 (submission pass). **Verification:** confirmed. **Waits for:** none.
- **Evidence:** grep finds 'independent instruction-first reviews' (234), 'the independent reviews' (573, 622, 841), 'rounds of independent review' (660), 'not blinded instruction-first reviews' (777-778), 'independent reviewers' inputs' (816) and 'independent instruction-first reviewers' (844). Only lines 128 and 656 use the project's name. 'Blinded' and 'instruction-first' are never defined, and both suggest a formal protocol that Section 5.3 does not claim.
- **Smallest fix:** Line 234: 'with independent AI reviews'. Lines 573, 622, 841: 'independent AI reviews'. Line 660: 'independent AI review'. Lines 777-778: 'not independent AI reviews'. Line 816: 'the independent AI reviewers' inputs'. Line 844: 'were used as independent AI reviewers'.
- **Verifier's note:** All eight occurrences found by grep in the frozen paper.tex. Each of the four reviewers had listed only some of them.

### C3 Table 2 does not list the layers of Table 1, although line 627 says it does

- **Where:** PDF page 8, 9, 10; `paper/paper.tex:610-611, 627-628, 645, 648 (also 321)`
- **Reviewers:** agent1, agent3. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** Line 627 reads 'Every layer applies to all three procedures (Table 2)'. Table 1 has 11 layers and Table 2 has 9 rows. Table 2 lacks source and domain identity, rejection controls and the endings half of 'Endings and markers' (its row is 'Markers (*)'). It adds 'Claims in the Notes', which is not a layer in Table 1, although Section 3 (line 321) points to Table 2 for it. An endings check for all three methods exists (decisions/checks-for-all-three-methods-2026-12-05.md:21, mating_rules_check.py).
- **Smallest fix:** Add a Table 1 row: 'Claims in the Notes & Each fact a Note states holds in all reached play or on every placement it speaks of.' Rename the Table 2 row at line 645 to 'Endings and markers (*)'. Line 627: 'The checks on the complete graph apply to all three procedures (Table 2).'
- **Verifier's note:** Compared the two tables row by row in paper.tex and found the endings check in the frozen decisions record.

### C4 The paper does not explain why the paired-state counts exceed the graph nodes and differ between comparisons

- **Where:** PDF page 1, 9, 10, 11; `paper/paper.tex:675-678, 685-695, 736, 754-756, 774-776`
- **Reviewers:** agent1, agent3. **Verification:** confirmed-with-correction. **Waits for:** none.
- **Evidence:** Table 3 gives 242,840 / 176,672 / 195,148 graph nodes. The reviewer comparisons give 313,984 / 288,928 / 288,280 states and the Lean and model pairings 313,984 / 289,888 / 288,336, a difference of 960 and 56. All six review records state runtime identity 443117dacc17f82e, the one in Table 3, so the cause is not a different program. Each comparison pairs states of two implementations, each with its own memory: krk-quarter-lean-full-2026-11-25.md:15 says some Rust nodes match several Lean continuations.
- **Smallest fix:** After line 678 add: 'Each comparison counts pairs of states reached by the same moves, one from each implementation. Because each implementation keeps its own memory, one graph node can pair with several states, so the counts exceed the graph nodes of Table 3 and differ between comparisons.' At line 775 write 'across 313,984 paired states'.
- **Verifier's note:** Agent1's blocker case, a different program version, does not apply: all six records carry identity 443117dacc17f82e. What remains is a missing explanation.

### C5 'Controller' is never defined, and the program has six names

- **Where:** PDF page 1, 8, 9, 11, 12; `paper/paper.tex:57, 569, 593, 672-673, 812-814, 840`
- **Reviewers:** agent1. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The term first appears at line 569, 'The graph is exported by the controller', and grep finds no definition. The same object is 'the program' in the abstract (57, with no antecedent), 'executable' (593), 'the author's program' (672-673), 'Rust reference implementation' and 'the implementation' (812-814), and 'the controllers' (840).
- **Smallest fix:** Line 569: 'The graph is exported by the controller, the project's Rust reference implementation of the procedures (Section 8).' Lines 672-673: 'the author's program' becomes 'the controller'. Line 57: 'what our reference program plays'. Line 812: 'The controller, the accompanying Rust reference implementation, accepts ...'.
- **Verifier's note:** Every use found by grep. The review records call the Rust program the controller, so the proposed definition is accurate.

### C6 The instruction model has three names, and the paper never says what it is written from

- **Where:** PDF page 3, 8, 9, 11; `paper/paper.tex:233, 600-602, 629, 774, 777`
- **Reviewers:** agent1. **Verification:** confirmed-with-correction. **Waits for:** none.
- **Evidence:** The paper writes 'instruction models' (233), 'Instruction model pairing' (Tables 1 and 2), 'document model in the testing framework' (629) and 'development-model comparisons' (777). Table 1 gives a one-line description, but the paper never says that the model is written from the instruction document (decisions/krk-half-instruction-model-pairing-2026-12-05.md says so) or what it shares with the controller. Contribution 3 rests on this model.
- **Smallest fix:** Line 629: 'Each procedure has a complete pairing with its instruction model, a second implementation written from the instruction document separately from the controller.' Line 777: 'development-model comparisons' becomes 'instruction-model comparisons'. If the model shares code with the controller, for example move generation, say which in the same sentence.
- **Verifier's note:** The names are confirmed by grep. Correction to agent1: Table 1 does describe the model in one line. What is missing is where the model comes from and how it is kept apart from the controller.

### C7 'The certificates' of Section 5.4 are not defined

- **Where:** PDF page 10; `paper/paper.tex:720, 726`
- **Reviewers:** agent1. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The term first appears with a definite article: 'The certificates assign decreasing heights' (720), then 'The exhaustive certificates use compiled evaluation' (726). grep finds no earlier use. proof/README.md:56-59 describes a certificate that covers every legal start, is closed under every continuation, and carries a height that every half-move strictly lowers.
- **Smallest fix:** Before line 720 insert: 'Each proof is checked with certificates: finite tables, evaluated in Lean, that cover every legal start and are closed under every permitted move and legal reply.' Continue with 'The repetition certificate assigns decreasing heights ...'.
- **Verifier's note:** The first use was confirmed by grep. The wording of the fix follows the proof guide.

### C8 Section 5.3 says the states were 'checked by each reviewer', but the project's assistants ran the comparisons

- **Where:** PDF page 9; `paper/paper.tex:675-676, 698`
- **Reviewers:** agent1, agent3. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** Lines 675-676 give 'the number of White decision states checked by each reviewer'. Line 698 says 'The comparisons were run by the project's development assistants'. The review records agree with line 698: the coordinator ran the shared checker. 'Development assistants' is explained only in Use of AI assistance on page 12.
- **Smallest fix:** Line 676: 'covered by the comparison of each reviewer's selector'. Line 698: 'by the AI assistants that developed the project (see Use of AI assistance)'.
- **Verifier's note:** Both sentences confirmed in paper.tex. The review records confirm that the coordinator ran the comparisons.

### C9 Related work names KQK Knight Follow before the two KRK procedures, against the project's method order

- **Where:** PDF page 2; `paper/paper.tex:148-172`
- **Reviewers:** agent1, agent3. **Verification:** confirmed-with-correction. **Waits for:** none.
- **Evidence:** 'Teaching descriptions' first treats the queen mate and ends with 'KQK Knight Follow uses the same knight-distance idea' (157). The rook mate follows, with KRK half-board and KRK quarter-board (168-170). The project rule requires half-board, quarter-board, Knight Follow in every place, and every other passage of the paper follows it.
- **Smallest fix:** Swap the paragraphs at lines 149-159 and 161-172. The new first paragraph begins 'In his 2026 manual, de la Villa recommends using the king and rook together to reduce the defender's space ...'. The queen paragraph begins 'For the queen mate, de la Villa teaches White to keep the queen a knight's move ...'.
- **Verifier's note:** Both reviewers rated it optional. I raised it to a correction because it breaks a stated project rule.

### C10 Citation [13] supports the Hurd sentences but is attached to the sentence about this paper

- **Where:** PDF page 3; `paper/paper.tex:241-245`
- **Reviewers:** agent1, agent2. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The citation \cite{hurd2005} stands only after 'Here we fix a written policy and ask how long even its slowest permitted choice can take' (244-245). The two preceding sentences, on Hurd's HOL4 databases and his fastest-win distance, carry no citation.
- **Smallest fix:** Move \cite{hurd2005} to the end of line 243 ('... when White chooses a fastest win~\cite{hurd2005}.') and delete it at line 245.
- **Verifier's note:** Confirmed in paper.tex. Agent2 matched the Hurd sentences against his abstract and Table 1.

### C11 Evidence links are invisible, and three evidence tools have neither link nor path

- **Where:** PDF page 5, 6, 9, 11, 15, 20, 26; `paper/paper.tex:19, 703, 818-823, 827`
- **Reviewers:** agent1, agent4. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** Line 19 loads hyperref with 'hidelinks'. 'Gemini's comparison', 'proof guide', 'verification record', 'commands for reproducing the checks' and the 'Illustrated game' lines therefore look like plain text, and in print the six review records have no address. 'review records' (703) and 'evidence harness and live-check runner' (827) carry no path. README.md:25-26 names tests/evidence_harness.py and tools/live_checks.py.
- **Smallest fix:** Line 19: \usepackage[colorlinks,linkcolor=black,citecolor=black,urlcolor=blue]{hyperref} (agent4 test-built it: still 32 pages). Line 827: 'The evidence harness (tests/evidence_harness.py) and live-check runner (tools/live_checks.py)'. Line 703: 'The review records in the repository folder decisions/'.
- **Verifier's note:** The hidelinks option is confirmed at line 19 and the tool paths in the frozen README.

### C12 The linked verification record predates the printed instruction text and requires a repeat run

- **Where:** PDF page 11; `paper/paper.tex:820; decisions/whole-method-verification-2026-12-05.md:3-5, 28-30, 80-82, 86-94, 112-118, 140-147`
- **Reviewers:** agent3, agent4. **Verification:** confirmed-with-correction. **Waits for:** final-verification-run.
- **Evidence:** The record was measured at d1ed7c9a (package 0.8.0). Its excerpt digests (2be3ea6d..., 55b00c59..., 3ae6200c...) differ from the headers of paper/generated/*.tex (faa5a4db..., c16562f5..., 8759a97d...), which include the starting-phase sentence. Its last section asks for a repeat run if a method document changes, and they did. It says the paper names three earlier commits (it names none), keeps an 'open task' (82) and cites the superseded Gemini half-board review. None of this is visible in the PDF.
- **Smallest fix:** After the final verification run, point paper.tex:820 and the README's recorded-run link to the record of that run, then rebuild the PDF. Alternatively, append an addendum to this record with the new excerpt digests, the unchanged runtime identity and the repeat-run results, and remove the stale sentences at lines 28-30 and 80-82.
- **Verifier's note:** Agent4 rated it a blocker needing no wait. I downgraded it to a correction that waits for the planned run: the PDF statements still hold at identity 443117dacc17f82e, and the defect is in the linked record.

### C13 'The review records list them with the author's decisions' is not yet true of Gemini's KRK half-board record

- **Where:** PDF page 10 (link on 9); `paper/paper.tex:703-704; decisions/gemini-krk-half-shared-2026-12-06.md:59-73, 123-127`
- **Reviewers:** agent3, agent4. **Verification:** confirmed-with-correction. **Waits for:** author-decision.
- **Evidence:** The record's proposals section says none is adopted and that each needs Daniel's decision, although its first proposal, naming phase zero, is now in Appendix A (paper.tex:666). Of Gemini's unreachable cases, only finding 2 records a decision (declined on 30 November). The other five records have decision sections, as grep of their headings shows.
- **Smallest fix:** Before tagging, record in that review record that the starting-phase wording was adopted, and add the author's dispositions of the remaining cases. Wording that holds either way: paper.tex:703-704 'The review records list them.'
- **Verifier's note:** Agent4 rated it a blocker. I downgraded it to a correction: the sentence concerns a record that can be completed before the tag, and the four-word fix keeps the paper true either way.

### C14 The three Appendix D games are outside the check behind 'Published example games'

- **Where:** PDF page 9, 10, 30-32; `paper/paper.tex:614-615, 647, 968, 1033, 1094; tools/checks/example_games_check.py:1-12`
- **Reviewers:** agent3. **Verification:** confirmed-with-correction. **Waits for:** final-verification-run.
- **Evidence:** The check replays only docs/methods/examples/*.pgn. Outside paper.tex, the board parts of the D.1 and D.3 FEN tags occur in no .pgn, .md, .py or .json file, and D.2's occurs only in decisions/readiness-1.0.0-2026-12-06.md. The coordinator's replay of 6 December shows that the games are correct, but no retained check covers them, although Table 2 says 'yes'.
- **Smallest fix:** Before the final verification run, add the three Appendix D PGNs to docs/methods/examples, with file names beginning krk-half, krk-quarter and kqk-knight-follow, so that the run's example check covers them. Alternatively, record the coordinator's replay in the readiness record.
- **Verifier's note:** Reproduced by grep of the three FENs. I changed waits_for from none, because the planned final run has to include these games.

### C15 Reference [11]: the printed PDF link returns 404

- **Where:** PDF page 13; `paper/references.bib:262`
- **Reviewers:** agent2. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** My curl of https://ailab.si/matej/doc/Deriving_Concepts_and_Strategies_from_Chess_Tablebases.pdf returned 404, and link-status.tsv records 404 for both HEAD and GET. The DOI in the same entry resolves to the Springer record.
- **Smallest fix:** Delete the 'PDF: \url{...}' part of the note at line 262 and keep the DOI.
- **Verifier's note:** Reproduced with my own request today.

### C16 Reference [13]: the volume title is paraphrased and the editors are missing

- **Where:** PDF page 13; `paper/references.bib:230`
- **Reviewers:** agent2. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The cover of the local RR-05-02.pdf reads 'Theorem Proving in Higher Order Logics: Emerging Trends Proceedings', Joe Hurd, Edward Smith, Ashish Darbari (Eds.), PRG-RR-05-02. The entry prints 'Emerging Trends, 18th International Conference on Theorem Proving in Higher Order Logics', which is wording from the preface.
- **Smallest fix:** booktitle = {Theorem Proving in Higher Order Logics: Emerging Trends Proceedings}, editor = {Hurd, Joe and Smith, Edward and Darbari, Ashish}. Keep the publisher, report number and links.
- **Verifier's note:** Checked against the cover in the coordinator's extract of the local proceedings.

### C17 The KRK example credited to Wikibooks is Müller and Lamprecht's diagram 1.02

- **Where:** PDF page 2; `paper/paper.tex:165-168`
- **Reviewers:** agent2. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** Wikibooks revision 2469474 (raw text fetched) starts from Kb1, Ra1 against Ke4 and shows both methods from that position. Müller and Lamprecht's printed p. 16 (PDF p. 18, viewed as an image) shows the same position as diagram 1.02 and introduces the opposition method in nearly the same words. The paper cites the book only for distinguishing the two methods and credits the position to the lesson.
- **Smallest fix:** Lines 165-168: 'Müller and Lamprecht likewise distinguish rectangle and opposition methods and show both from one position, with White's king on b1 and rook on a1 against Black's king on e4~\cite[pp.~16--17]{mueller2001}; a Wikibooks lesson follows their example~\cite{wikibooksKRK}.'
- **Verifier's note:** Both sources were opened: the raw Wikibooks text and the book page rendered from the local copy.

### C18 Figure 1 caption says the green shading is the cage, but the cage also includes the amber rook rank

- **Where:** PDF page 5; `paper/paper.tex:358-359`
- **Reviewers:** agent1, agent3. **Verification:** confirmed-with-correction. **Waits for:** none.
- **Evidence:** Appendix A defines the rank cage as all ranks from the rook's rank to the edge, both included (generated/instructions-krk-half.tex:21). In the left panel of the page 5 image, rank 4 with the rook is amber and only ranks 5-8 are green. The blue squares in the centre panel and the outlined squares around the mated king on the right are not explained.
- **Smallest fix:** Line 359: 'The amber rank and the green ranks behind it form the cage (left).' Add half a sentence each saying what the blue squares (centre) and the outlined squares (right) show.
- **Verifier's note:** Both reviewers rated it optional. I raised it to a correction because the caption contradicts the printed definition.

### C19 'on one game' for 'in one game'

- **Where:** PDF page 10; `paper/paper.tex:717-718`
- **Reviewers:** agent1. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** Line 717-718 reads 'excludes three occurrences of the same position on one game.'
- **Smallest fix:** Write 'in one game'.
- **Verifier's note:** Confirmed in the source and on PDF page 10.

### C20 Artwork notice: the font size changes in the middle of a line

- **Where:** PDF page 14; `paper/paper.tex:851-855`
- **Reviewers:** agent4. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** There is no paragraph break before '{\small'. pdftotext -bbox of page 14 shows the second line holding 'under the BSD licence below. Copyright (c) Colin M.' in two sizes. The first two lines are set 12.0 pt apart instead of 13.6 pt, because the paragraph ends in \small.
- **Smallest fix:** Insert a blank line after 'under the BSD licence below.' and start the licence text with '{\small\noindent Copyright ...'. Agent4 test-built this in both engines.
- **Verifier's note:** Reproduced from the line geometry of the reviewed PDF.

### C21 The paragraph after the numbered list on page 8 sits too close to the list

- **Where:** PDF page 8; `paper/paper.tex:549-560`
- **Reviewers:** agent4. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** In pdftotext -bbox of page 8, item 4 starts at y 446.45 and 'The condition is universal' at 457.08. That is a baseline distance of 10.6 pt, against 13.6 pt for normal lines, because the list sits in a minipage with no vertical space after it.
- **Smallest fix:** Line 549: '\smallskip\noindent\begin{minipage}{\linewidth}'. Line 560: '\end{minipage}\par\smallskip'.
- **Verifier's note:** Measured on the reviewed PDF. Agent4 reports the same in the pdfLaTeX build.

### C22 paper.tex opens with a DRAFT comment and defines an unused \todo macro (arXiv source only)

- **Where:** PDF page none (TeX source); `paper/paper.tex:1-2, 34; paper/README.md:3-6`
- **Reviewers:** agent3, agent4. **Verification:** confirmed. **Waits for:** author-decision.
- **Evidence:** Lines 1-2 read '% DRAFT. Not a submission candidate ... NOT READY FOR FURTHER PUBLICATION'. The \todo macro defined at line 34 is used nowhere (grep). arXiv distributes the TeX source, and paper/README.md:3 carries the same draft status. None of this is visible in the endorser's PDF.
- **Smallest fix:** Delete the \todo definition (line 34) now. In the release commit, once the gate decision changes the status, delete lines 1-2 and update paper/README.md:3-6.
- **Verifier's note:** Confirmed in the frozen source. The comment is accurate today and must change only together with the gate decision.

### C23 references.bib starts with internal review notes that arXiv would publish (arXiv source only)

- **Where:** PDF page none (bibliography source); `paper/references.bib:1-5 (dated notes also stand above several entries)`
- **Reviewers:** agent4. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The file opens with 'Every entry must be checked against the original publication before submission' and says that only two entries were compared with the title page. This review has since compared all 24 entries, so the note is stale. arXiv redistributes uploaded source files.
- **Smallest fix:** In the tagged file, replace lines 1-5 with a neutral one-line header and drop the dated check notes above the entries. Alternatively, upload paper.bbl to arXiv instead of references.bib.
- **Verifier's note:** Header read in the frozen file.

### C24 Readiness record: the reviewed quarter-board digest is missing two characters (repository record)

- **Where:** PDF page none (record behind Section 5.3); `decisions/readiness-1.0.0-2026-12-06.md:22`
- **Reviewers:** agent3, agent4. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The digest in line 22 has 62 hex characters. The review records and the verification record give 55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d, so 'ce' is missing.
- **Smallest fix:** Restore the 64-character digest in line 22.
- **Verifier's note:** The coordinator confirmed it, and my own length count of line 22 gives 62.

## Optional suggestions

### O1 The abstract implies the main result without stating it, and 'verify' claims more than Section 5.1 does

- **Where:** PDF page 1; `paper/paper.tex:57-63`
- **Reviewers:** agent1. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The abstract says that every permitted White move and every legal Black reply is examined, and it gives the longest games. It never states that every permitted game ends in checkmate. 'We verify ... whether it follows the instructions' reads as proof of conformance, while Section 5.1 (573-576) says that no layer proves the meaning of the prose.
- **Smallest fix:** Insert 'Every permitted game ends in checkmate.' before 'The longest games take'. Write 'We check both what ... plays and whether it follows the instructions'.
- **Verifier's note:** Abstract read in the source.

### O2 'Concrete moves and prescribed endings' uses method terms before they are introduced

- **Where:** PDF page 4; `paper/paper.tex:260-287`
- **Reviewers:** agent1. **Verification:** confirmed-with-correction. **Waits for:** none.
- **Evidence:** The paragraph opens with 'For example,' with no statement for it to illustrate. It uses 'quarter cage', 'corner blocks', 'rule 1.1', 'rank cage', 'depth', 'phase zero' and 'rare corner start mate' before Sections 3-4 and the appendices define them. Line 793 refers back to the Kb6/Rc1 example, so moving the passage needs care.
- **Smallest fix:** Line 261: replace 'For example,' with a topic sentence such as 'Some cages are excluded by definition.' Add pointers: 'rule 1.1 (Appendix A)' and 'valid quarter cage (Appendix B)'.
- **Verifier's note:** Confirmed. Agent1 rated it a correction; I moved it to optional because it is an editorial point. The passage is on page 4, not page 2.

### O3 The runtime source identity is not explained

- **Where:** PDF page 11; `paper/paper.tex:759-760 (also 593, 821, 827)`
- **Reviewers:** agent1. **Verification:** confirmed-with-correction. **Waits for:** none.
- **Evidence:** The Table 3 caption gives 'runtime source identity 443117dacc17f82e' without saying what is hashed or how to obtain it. The repository says the identity covers 17 runtime source files (verification record, last section) and is printed by the controller's build-id command (README.md:30, 36).
- **Smallest fix:** Caption: '(runtime source identity 443117dacc17f82e, a digest of the controller's 17 runtime source files, printed by its build-id command)'.
- **Verifier's note:** Confirmed. I moved it from correction to optional, and the fix uses facts from the frozen README and verification record.

### O4 The definition of a mating node reads as circular

- **Where:** PDF page 8; `paper/paper.tex:526-528`
- **Reviewers:** agent1. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** 'A node is mating when every permitted White move either delivers checkmate or leads ... to a mating node.' Read literally, this holds vacuously for a node with no permitted move and for nodes on a cycle. The assumptions and steps 2-3 (542-558) repair it, so the results stand, but a cs.LO reader will notice.
- **Smallest fix:** 'A node is mating when it receives a value in step 3 below; informally, every permitted White move either mates or leads, under every legal Black reply, to a mating node.'
- **Verifier's note:** Read in the source together with the following assumptions and steps.

### O5 The Lean section names no theorem and gives no checking time

- **Where:** PDF page 10; `paper/paper.tex:706-738`
- **Reviewers:** agent1. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** Section 5.4 describes the theorems in prose only. The proof guide names them, for example knight_follow_mates and legal_start_count, in files such as QuarterFullTheorem.lean. The paper gives no time or machine for the graph analysis, pairings or Lean build, although Section 2 reports the five seconds of the earlier C check.
- **Smallest fix:** Add one sentence naming the main theorem or file of each method, as listed in proof/README.md. Optionally give the build time and machine from the final run's summary.
- **Verifier's note:** grep of paper.tex finds no theorem name or duration. The names are taken from proof/README.md.

### O6 Only the KRK quarter-board longest game is identified

- **Where:** PDF page 10; `paper/paper.tex:728-731`
- **Reviewers:** agent1. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The start position and last move are given for the quarter-board game only. The proof guide identifies the other two: half-board from Ka1/Rc1 against Kb3, ending with 37.Rh7# (proof/README.md:69-70), and Knight Follow from Kb1/Qa1 against Kd2, ending with 31.Qb7# (164-165).
- **Smallest fix:** Replace lines 730-731 with: 'The games run from White Ka1 and Rc1 against Black Kb3 (37.\,Rh7\#), White Kb1 and Rh8 against Black Ke3 (36.\,Rf8\#) and White Kb1 and Qa1 against Black Kd2 (31.\,Qb7\#).'
- **Verifier's note:** The two missing games were taken from the frozen proof guide.

### O7 The first of the 'four respects' also describes Janičić et al.'s prose strategy

- **Where:** PDF page 3; `paper/paper.tex:220-223`
- **Reviewers:** agent2. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** Their Section 2.2.1 (fetched copy, pp. 34:4-34:7) states all seven rules in prose, with defined notions such as room, critical square, rook exposed, rook divides and L-pattern. So 'the complete natural-language text, printed in full, with defined terms' is not itself a difference. The difference is that this paper checks the program against the text, while their proofs concern a formal encoding.
- **Smallest fix:** 'First, the object of verification is the natural-language text itself, with its phases and continuations: we check whether the program follows that text, whereas their proofs concern a formal encoding of their rules.'
- **Verifier's note:** Section 2.2.1 read in the fetched copy.

### O8 The UCI dataset sentence has no stated point

- **Where:** PDF page 11; `paper/paper.tex:789-791; paper/references.bib:172`
- **Reviewers:** agent1, agent3. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The sentence stands between Hurd's maxima and the retrograde reproduction. It states only that the UCI KRK dataset covers Black-to-move positions, including draws and mated positions, and says nothing of what follows from that. Reference [2] is cited only here.
- **Smallest fix:** Delete the sentence and the bain1994 entry, or state its point, for example '... so its depth counts are not comparable with the White-to-move placements here [2].'
- **Verifier's note:** Confirmed in the source. It is an editorial point, so I kept it optional.

### O9 The Appendix D legend is hard to parse

- **Where:** PDF page 30; `paper/paper.tex:907-908`
- **Reviewers:** agent1. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** The legend reads 'A different Black reply could delay mate against White's fastest play within the method.' The coordinator's recomputation shows that the markers are right under this definition. Still, the sentence needs two readings, and D.3 then speaks of 'best defence' and 'the shorter 7...Kg2'.
- **Smallest fix:** 'Marked replies are not Black's longest defence: if White always plays its fastest permitted move, another reply would delay mate longer.'
- **Verifier's note:** Only the wording is at issue. The marker placement was confirmed by the coordinator.

### O10 The reviewers' model versions are not named

- **Where:** PDF page 9, 12; `paper/paper.tex:660-662, 844`
- **Reviewers:** agent1. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** Section 5.3 names 'Gemini (Google) and Grok (xAI)' without versions. The review records name them, for example 'Gemini 4 Carbon High in Antigravity CLI 1.5.18' (gemini-knight-follow-shared-2026-12-02.md:3). For a cross-check, the versions identify what was actually run.
- **Smallest fix:** After line 662 add 'The review records name the model versions and tools used.', or give the versions in the text.
- **Verifier's note:** No version appears in paper.tex; the versions are in the review records.

### O11 Tables 1 and 2 interrupt the last sentence of Section 5.3

- **Where:** PDF page 9-10; `paper/paper.tex:586`
- **Reviewers:** agent4. **Verification:** confirmed. **Waits for:** none.
- **Evidence:** In the reviewed PDF, 'The comparisons were run by the project's development assistants with the project's own' ends page 9 above Table 1, and 'programs, which contain ...' continues on page 10 below Table 2 (paper-pages.txt).
- **Smallest fix:** Line 586: change \begin{table}[!hb] to \begin{table}[t]. Agent4 test-built this in both engines: Table 1 then opens page 9, still 32 pages.
- **Verifier's note:** The split sentence is seen in the page text.

### O12 The PDF metadata carry no title or author

- **Where:** PDF page all (document metadata); `paper/paper.tex:19`
- **Reviewers:** agent4. **Verification:** confirmed-with-correction. **Waits for:** none.
- **Evidence:** pdfinfo on the reviewed PDF lists no Title field and no Author field.
- **Smallest fix:** After line 19 add \hypersetup{pdftitle={Human-Readable Mating Procedures for KRK and KQK with Instruction-Aware Exhaustive Verification},pdfauthor={Daniel B\"achli}}.
- **Verifier's note:** Confirmed with pdfinfo. I moved it from correction to optional because it is invisible on the page.

## Further optional suggestions left out by the verifier

The verifier kept twelve optional suggestions and left out eight more:

- Define "legal placement".
- Notation: "half-move" against "halfmove"; "37, 36 and 31 moves" without "White"; the start of the D.2 commentary; "(*)" against "*".
- Say what Huberman and Bramer verified: Huberman argued informally that her program mates from every starting position (ch. 7); Bramer's exhaustive test exposed an algorithm believed correct and led to one that wins from every position within 30 White moves [4, p. 94].
- Reference-list consistency: the issue number of [18] (63(3)); one locator style ("sec." against "Section"); "Technical Report CS 106 (AI Memo 65)" for [12].
- Cite the FIDE Laws at the first mention of the fifty-move limit (page 1) and for threefold repetition.
- Guard the reference list against page breaks inside an entry: the pdfLaTeX build splits [11] across pages 12 and 13.
- Link the reader documentation (`docs/README.md`) for the method books.
- In `RELEASING.md`, say how to enter author and abstract in arXiv's ASCII-only metadata fields.

## Dropped

- Appendix C contains a sentence addressed to reviewers (agent1): The sentence is part of the reviewed instruction text. Moving it would change Appendix C and make false the Section 5.3 statement that the rest of the text matches what the reviewers received. Agent1 itself left the decision to the author. It is not a defect of the manuscript.
- Board coordinates in the diagrams are 5.3-5.4 pt (agent4): The reviewer concluded that no change is needed for submission, and the labels are legible at 100 %.

## Open checks

- Online resolution of the 11 project links to blob/1.0.0 and tree/1.0.0, including the README anchor #verify-the-methods, and whether the targets then hold what Sections 5.3 and 8 promise. Paths and anchor exist in the frozen export. **Blocked on:** tag 1.0.0
- DOI 10.5281/zenodo.24607246 and the metadata of reference [1] (title, version, year) against the published record. **Blocked on:** publication of the Zenodo record
- Table 2 'All listed checks pass at that source' and Table 3 'for the cited release' at the release commit. This includes build-id 443117dacc17f82e at the release, and the pairing counts 289,888 and 288,336 in a decisions record at that identity (today they appear only in review-process notes). **Blocked on:** the final verification run on the release commit
- Dispositions of the remaining cases and proposals in Gemini's KRK half-board record (C13). **Blocked on:** author decision
- Content of Bramer 1982 [3], which supports 'He reported winning algorithms for both rook and queen against a lone king' (paper.tex:190-191). **Blocked on:** publisher access: ScienceDirect refused scripts and the browser for agent2, and no open abstract exists
- Content of Bratko 1978 [6] (advice rules, pen-and-paper proof). It is supported only indirectly, by Janičić et al. **Blocked on:** publisher access (ScienceDirect 403)
- Wording of de la Villa's Endings 5 and 6 [8] on the printed pages 24-31. The local copy is a re-typeset excerpt. **Blocked on:** the printed or e-book pages
- Thompson 1986 [21] beyond its record page. **Blocked on:** restricted access at the publisher
- The archived copy as a replacement link for reference [11], if the author prefers it to deletion. **Blocked on:** web.archive.org rate limit hit by agent2; not retried here
- Page breaks in arXiv's own build (TeX Live 2025). The two local builds already differ on pages 8-13 and 30-32, and the pdfLaTeX build splits reference [11] across pages 12 and 13. **Blocked on:** arXiv submission preview
- Whether the licence of the Segoe UI subsets embedded in all 15 figure PDFs permits a CC BY 4.0 paper and arXiv's redistribution of the source. **Blocked on:** the font's licence terms, not read

## Sources not consulted in full

- Bramer 1982 [3] and Bratko 1978 [6]: not readable (ScienceDirect refused agent2). I relied on agent2's Crossref comparison.
- Thompson 1986 [21], Nalimov et al. 2000 [17] and Marić et al. 2015 [15]: only record pages, via agent2. I did not reopen them.
- Originals behind no finding in this list (Silman, Capablanca, Ströhlein, Huberman, Bramer 1977/1979, Zuidema, Guid, Sadikov, de la Villa): not reopened. Agent2's checks accepted.
- pdfLaTeX page images: only the text of the pdfLaTeX build was used, to confirm the split of reference [11].
- GitHub tag 1.0.0 and the Zenodo record: not published yet.
- arXiv help pages: agent4's reading accepted. No finding here depends on them.
- Grok review records beyond their decision headings.

## Asides outside the PDF

- `decisions/gemini-krk-quarter-shared-2026-12-02.md` and the Grok half-board record still title themselves "instruction-first review". The paper's own name is "independent AI review".
- The paper's evidence links point to `blob/1.0.0`. An endorser who receives the PDF before the tag exists cannot follow them; show the PDF after tagging, or say so when sending it.
- Two local originals are scans without a text layer (Huberman's report and Silman's book); they were read as page images.

## Appendix: the reviewers' tables

As the reviewers returned them. The verifier checked the findings drawn from these tables, not every row.

### Bibliography (agent 2)

#### Part A and B: every entry against its original, and the use of its citations

| No. | Key | Compared with | Result | Detail |
|---|---|---|---|---|
| 1 | projectSnapshot | Frozen repository; decisions/readiness-1.0.0-2026-12-06.md | could not verify (waits) | Printed title equals the recorded Zenodo draft title. Tag and DOI not live yet. No CITATION.cff or .zenodo.json in the repository. |
| 2 | bain1994 | UCI page archive.ics.uci.edu/dataset/23 and the dataset documentation krkopt.info | matches | DOI resolves; title, 1994. Landing page prints the creators as "Michael Bain, Arthur Hoff"; the documentation says "Arthur van Hoff", as the entry does. Documentation title: "Black-to-move Positions Drawn or Lost in N Moves"; 28,056 instances, classes draw, zero ... sixteen. Use on p. 11 supported. |
| 3 | bramer1982 | Crossref record of the DOI (ScienceDirect refused, 403) | bibliographic data match; content could not verify | M. A. Bramer, Advances in Computer Chess (3), pp. 93-112, 1982. Editor Clarke confirmed indirectly (Sadikov and Bratko cite the neighbouring chapter, pp. 73-92, with the same editor). The rook-and-queen sentence is unconfirmed. |
| 4 | bramer1979 | PDF behind the printed link, all 3 pages | matches | Title, Max A. Bramer, printed pages 92-94. Section 2 on pp. 92-93 is the backtracking test with the program's own White move and a counter of Black's legal moves. Use supported. |
| 5 | bramer1977 | Local original 479863.pdf (title page, contents, Appendix 1); ORO record 56945 in the browser | matches | March 1977, The Open University. Appendix 1 on pp. 251-255, Appendix 2 from p. 256; "descending order of preference" is on p. 252. DOI and PDF link both open in a browser (403 only to scripts; the PDF has the size of the local file). |
| 6 | bratko1978 | Crossref record (ScienceDirect refused, 403) | bibliographic data match; content could not verify directly | Information Processing Letters 7(5):223-230, August 1978. Description corroborated by LMCS pp. 34:4 and 34:33. |
| 7 | capablanca1921 | archive.org item cu31924014756724: metadata and OCR text | matches | New York, Harcourt, Brace and Company (also London, G. Bell); copyright 1921; preface dated 1 Sept 1934; Cornell University Library. Example 2 on pp. 5-6: after 8 K-B3 K-R7 the three-move mate 9 R-R4 ch, 10 rook waits on the file, 11 R-R1 = Kc3, Rb4 against Ka2 as the paper says. |
| 8 | delavilla2026 | Publisher's sample newinchess.com/media/wysiwyg/product_pdf/9242.pdf (title page, contents); local re-typeset excerpt of chapter 1 | matches | Title page: 100 Basic Endgames You Must Know / A Starter's Guide to Chess Endings / New In Chess 2026. Chapter 1 p. 17, Ending 5 p. 24, Ending 6 p. 27. All three uses supported by the excerpt (queen a knight's jump away, three stages, 8.Qc7?? stalemate line; king and rook shrink the cell together; Position 6.3 repeats the earlier position for the "traditional method"). |
| 9 | fide-laws | handbook.fide.com/chapter/E012023 | matches | "FIDE Laws of Chess taking effect from 1 January 2023", E.01; Article 9.3 is the fifty-move claim. |
| 10 | python-chess | GitHub release page and API | matches | v1.11.1, published 9 October 2024, Niklas Fiekas. |
| 11 | guid2010 | Local preprint; Springer record in the browser; Crossref | discrepancy (link) | ACG 2009, eds van den Herik and Spronck, LNCS vol 6048, pp. 195-207, 2010: all right. Printed ailab.si PDF link is dead (404). Uses supported: hierarchical goals from the KBNK tablebase; 6-ply search, 100 positions each needing at least 28 moves, perfect defender; the player "is expected to know how to avoid stalemate, piece blunders, and threefold repetitions". |
| 12 | huberman1968 | Local scan (title page); archive.org item DTIC_AD0673971 with OCR | matches | "Technical Report No. CS 106", also A.I. 65, 19 August 1968, Stanford. Chapter 4 "Rook and King Against King" pp. 38-53 (chapter 5 from p. 54), with sections on the formal definitions and on the additions. Use supported. |
| 13 | hurd2005 | Local proceedings RR-05-02.pdf; local author's PDF | discrepancy (venue title) | Pages 85-100 and PRG-RR-05-02 right. Volume title on the cover: "Theorem Proving in Higher Order Logics: Emerging Trends Proceedings", eds Hurd, Smith, Darbari. Table 1 on p. 97: KQ K max 10, 144,508 legal; KR K max 16, 175,168 legal (White to move). Both uses supported. |
| 14 | janicic2019 | LMCS record lmcs.episciences.org/5328; article PDF (arXiv 1801.07528, journal layout) | matches | Vol. 15, issue 1, pp. 34:1-34:37, 2019; authors Janicic, Maric, Malikovic in this order, diacritics as printed. Section 2.2.1 on pp. 34:4-34:7. Every statement of the paper about it supported (seven rule groups and their order; "it is not stalemate" and a rook condition in each of the five non-mating groups; 175,168 positions; "within 33 moves"; C check "around 5s", also Isabelle/HOL; invariants and measure with URSA and with Z3; edge condition reformulated; extra rook move for 4x4 and 5x5; linear arithmetic; n >= 4). |
| 15 | maric2015 | Springer record in the browser; Crossref | matches | CADE-25, eds Felty and Middeldorp, LNCS vol 9195, pp. 256-271, Springer 2015. Abstract supports the uses. |
| 16 | mueller2001 | Local scan (2002 reprint): imprint page, pp. 16-17 | matches | Gambit Publications 2001. P. 16: "two completely different winning techniques", the first by opposition; p. 17: the second confines the king "to rectangles". Use supported. |
| 17 | nalimov2000 | Sage record in the browser; Crossref | matches | ICGA Journal 23(3):148-162, 1 Sept 2000; E. V. Nalimov, G. McC. Haworth, E. A. Heinz. |
| 18 | sadikov2006 | Springer record in the browser; PDF behind the printed link | matches | Machine Learning 63, 329-340 (2006), issue 3 not printed in the entry. The PDF link serves a PDF to a browser. P. 333: three stages CLOSE, MEDIUM, FAR; FAR forces the king towards the edge; minimax "to depth 6 ply" with the stage's regression function. Use supported. |
| 19 | silman2007 | Local scan: copyright page, pp. 10, 11, 17 (PDF page = printed page + 14) | matches | Siles Press, Los Angeles, copyright 2007, first edition. P. 10: the Box is not always fastest, "merely the easiest to learn"; p. 17: speed sacrificed for the "easy-to-learn approach". Use supported. |
| 20 | stroehlein1970 | PDF behind the printed link (CentAUR, OCR text) | matches | Title page: Technische Hochschule Muenchen, Dissertation, submitted 22 January 1970, doctorate 23 February 1970. P. 60: rook ending "16-zuegiges Spiel"; p. 61: queen ending 10 moves; White to move. Use supported. |
| 21 | thompson1986 | Sage record in the browser; Crossref | matches | Vol. 9, issue 3, pp. 131-139, 1 Sept 1986 (the journal was then the ICCA Journal). |
| 22 | wikibooksKQK | Permalink, rendered and raw wikitext | matches | Revision of 26 February 2011. Ka1, Qb1 against Kd6; 1.Qb5 ... 6.Qe6 Kh7 7.Qg4, king walks up, 10.Qg6?? stalemate, 13.Qg7#. Use supported. |
| 23 | wikibooksKRK | Permalink, rendered and raw wikitext | matches | Revision of 28 December 2012. Both methods from Kb1, Ra1 against Ke4. The position, both move sequences and the comments are those of Mueller and Lamprecht's diagram 1.02 (see finding 2). |
| 24 | zuidema1976 | Local original 9479D.pdf; CWI record ir.cwi.nl/pub/9479 | matches | IW 21/76, third edition June 1976, Mathematisch Centrum. Section 5 begins on p. 26: minimise Black's legal moves; "minor criterion" for central queen positions. Use supported. |

#### Part C: statements that something is new or was not done before

| Place | Statement (shortened) | Verdict |
|---|---|---|
| p. 1, paper.tex:81-83 | Tablebase moves are not organised as instructions a person can follow | Supported: LMCS p. 34:4 calls lookup tables useless for human players; Guid et al. say the same in their introduction. |
| p. 1, paper.tex:83-90 | KRK strategies were specified as rules and proved correct, most completely for a variant of Bratko's strategy; such rules are stated briefly in prose while the proofs concern the formal encoding | Supported by LMCS Sections 2.2.1 and 3 to 5 and the CADE-25 abstract. "Most completely" is a judgement the sources allow (Bramer 1979: exhaustive test of a program; Huberman: informal proof). |
| pp. 1-2, paper.tex:108-133 | Five contributions | No priority claim made. Left open by the sources: I found no earlier Lean formalisation of a KRK or KQK procedure and no earlier verified, human-executable KQK procedure in the cited works, the local material or two targeted searches; the unread Bramer 1982 chapter is the one place where an earlier checked KQK algorithm may be reported, and the paper says so itself. |
| p. 3, paper.tex:218-220 | Exhaustive verification of a written KRK strategy and a machine-checked proof already exist | Supported (LMCS Section 4.1 and Section 5; also Bramer 1979). |
| p. 3, paper.tex:220-237 | Four respects in which the work differs from that formalisation | First: substance supported (their proofs concern formal definitions), wording slightly too broad because their Section 2.2.1 is also a complete prose text with defined terms (finding 6). Second: supported (ImmediateMate, ReadyToMate, and "it is not stalemate" in five rule groups). Third: consistent, their paper has no text-compliance layer. Fourth: supported (KRK only, but all n x n boards from 4, which the paper states). |
| p. 3, paper.tex:228-230 | Stalemate avoidance by the rules themselves is "not a claim that it is historically new" | Explicit non-claim. The local teaching texts leave stalemate and rook safety to the player (Silman p. 17, de la Villa Endings 5 and 6, Bramer's recipe ranks them as worst classes); none shows an earlier procedure with the same property, and none is claimed. |
| p. 3, paper.tex:242-245 | Hurd gives the fastest win; here the slowest permitted choice of a fixed policy is measured | Supported as a contrast with Hurd. Guid et al. also measured the slowest play among goal-achieving moves, for bishop and knight on a sample of 100. |
| p. 2 and p. 6, paper.tex:157-159, 168-170, 386-388 | Knight distance, line between the kings, shrinking rectangle and the trap are taken from the teaching literature | Supported: de la Villa 2026, Wikibooks 2011, Mueller and Lamprecht, Silman, Capablanca all show the ideas; the paper claims only the specification. |
| Title | "Instruction-Aware Exhaustive Verification" | The term is the paper's own. Left open: neither the cited works nor the local material check a program against the structure of a written text. |

Uncited local works that bear on the topic without contradicting anything: Waestlund 2024 (arXiv 2405.04421), a precisely described bishop-and-knight procedure with a proof against every defence on arbitrarily large boards; LMCS's own references to Malikovic and Janicic 2013 (ICGA Journal 36(2)), Seidel 1986 and Morales 1994/1996 for KRK strategies.

### Numbers and names (agent 3)

#### 1. Numbers

Record paths are in the frozen export. "Graph exports" are the graph exports of the 5 December verification (identity 443117dacc17f82e), read in place.

| Paper value | PDF page | Record value, file and line | Result |
| --- | --- | --- | --- |
| KRK starts 175,168 | 1, 3, 8, 11 | decisions/whole-method-verification-2026-12-05.md:23-24; proof/README.md:44; 175,168 start nodes in both rook graph exports; own python-chess count 175,168; Hurd Table 1 | match |
| KQK starts 144,508 | 1, 8, 11 | same record :25; proof/README.md:144; graph export; own count 144,508; Hurd Table 1 | match |
| Longest 37 / 36 / 31 White moves | 1, 9, 10, 11 | same record :23-25; gemini-krk-half-shared-2026-12-06.md:33; grok-krk-half-shared-2026-12-02.md:27; gemini-krk-quarter-shared-2026-12-02.md:33; grok-krk-quarter-shared-2026-12-02.md:25; gemini-knight-follow-shared-2026-12-02.md:26; grok-knight-follow-shared-2026-12-02.md:27; proof/README.md:24, 96-97, 150 | match |
| Graph nodes 242,840 / 176,672 / 195,148 | 11 | whole-method record :23-25 and :74-76; node counts of the graph exports | match |
| Means 18.14 / 24.91 / 14.38 | 11 (9 by reference) | whole-method record :23-25: 18.143610705, 24.908864633, 14.381792012; sums 3,178,180 / 4,363,236 / 2,078,284 recomputed from the graph exports | match (rounded) |
| Runtime source identity 443117dacc17f82e | 11 | whole-method record :4; readiness-1.0.0-2026-12-06.md:4; first line of each graph export; controller build-id | match |
| Reviewer comparisons 313,984 / 288,928 / 288,280 | 9 | gemini-krk-half :39, grok-krk-half :33; gemini-krk-quarter :38, grok-krk-quarter :30; gemini-knight-follow :30, grok-knight-follow :32 | match |
| "more than 280,000 White decision states per method" | 1 | smallest count 288,280 (grok-knight-follow-shared-2026-12-02.md:32) | match |
| Lean pairs 313,984 / 289,888 / 288,336 | 10 | whole-method record :74-76; proof/README.md:401, 133, 265 | match |
| Instruction-model pairings 313,984 / 289,888 / 288,336 | 11 | half: krk-half-instruction-model-pairing-2026-12-05.md:48 and codex-verification-checker-audit-2026-12-06.md:39; quarter: review-process/review/paper-d1ed7c9a-2026-12-05.md:240 (decisions/ has it only at an older identity, approved-method-refinements-2026-11-16.md:86); Knight Follow: review-process/review/paper-a1d5ab48-coverage-2026-12-05.md:14 and paper-d1ed7c9a :240 | match; quarter and Knight Follow not in a decisions/ record at the current identity |
| Lean 4.36.0, native_decide | 10 | whole-method record :62-67, :136; evidence summary.txt:41; proof/README.md:3, 46-50, 491 | match |
| Kernel replays 37 / 36 / 31; quarter game Kb1, Rh8 against Ke3, 36.Rf8# | 10 | proof/README.md:69-73, 106-110, 163-166; checks-for-all-three-methods-2026-12-05.md:20, 42-45; codex audit :55-58; controller "--quarter game" from that start: 36 White moves, last move f6f8 | match |
| Optimal maxima 16 (KRK) and 10 (KQK) | 3, 11 | paper/README.md:45; paper/tools/optimal_maxima.py:2-7; Hurd Table 1 in the local copy: KR K 16, KQ K 10, both "ALL" | match |
| Hurd "Table 1, p. 97" | 11 | Table 1 is on page 13 of the 16-page paper (pp. 85-100) | match |
| 33 White moves over 175,168 starts (Janičić et al.) | 3 | proof/README.md:559-561, a project note; original not consulted | consistent with the project note |
| Figure 2: 20 squares, 12 behind; then 15, eight behind | 6 | Appendix B definitions with paper/tools/make_figures.py:25-27 (rook d4, then d3, corner h1): 5x4, 4x3, 5x3, 4x2 | match |
| "depth two" after 1.Rc7 | 4 | Appendix A, "Rank cage" and "Depth"; controller permits only Rc7 under 1.1 | match |
| "within 50 White moves" | 15, 20, 26 | docs/methods/*-method.md, source of the generated appendices | consistent, weaker than 37 / 36 / 31 |
| Appendix D games of 24, 19 and 16 White moves | 30-32 | D.2: readiness-1.0.0-2026-12-06.md:112-117; D.1 and D.3: no record | match for D.2; record missing for D.1 and D.3 |
| Mate only under 0.1, 4.1 and, as the exception, 1.2 (Knight Follow) | 7 | checks-for-all-three-methods-2026-12-05.md:37-41; mating edges in the graph export: 0.1 (192), 1.2 (8), 4.1 (40) | match |
| "five contributions", "four respects", "all six comparisons" | 2, 3, 9 | counted in the PDF | match |

#### 2. Rule and phase names in the body that differ from the appendices

None. Every rule number and name in the body and in the three Appendix D tables exists with exactly that number and name in Appendices A-C, and equals the label in the graph exports. The body uses these paraphrases, none of which is wrong:

| Body wording | PDF page | Appendix name |
| --- | --- | --- |
| "king approach rule", "approach square" | 5 | 2.R6 / 2.F6 King approach; King approach square |
| "the trap mate", "two-move finish" | 6 | Trap mate in rank play (2.R5), Trap mate in file play (2.F5) |
| "shrink target" | 6 | King shrink targets |
| "lock squares", "cage lock square" | 6, 31 | Rook cage lock square, King cage lock square |
| "the inversion" | 7 | 3.2 Invert from edge rank, 3.3 Invert from edge file |
| "opening corner rule (0.1)", "finishing rule (4.1)" | 7 | 0.1 Corner mate, 4.1 Mate |
| "the king waits outside the cage" | 7 | 3.5 Keep the queen in place |

### Links and layout (agent 4)

#### Table 1. External links outside the reference list

All project targets were read in the frozen export; their online resolution waits for tag 1.0.0.

| Page | Link text | Destination | Verdict |
| --- | --- | --- | --- |
| 1 | daniel.baechli.chess@gmail.com (footnote) | mailto:daniel.baechli.chess@gmail.com | OK. Mail address of the author line; not test-sent. |
| 1 | CC BY 4.0 (footnote) | https://creativecommons.org/licenses/by/4.0/ | OK. HTTP 200, the CC BY 4.0 deed; agrees with LICENSE section 2. |
| 9 | Gemini's comparison (KRK half-board) | blob/1.0.0/decisions/gemini-krk-half-shared-2026-12-06.md | Right reviewer and method; 313,984 paired states; excerpt digest 2be3ea6d..., same as Grok's; identity 443117dacc17f82e. Defect: proposals still "for Daniel's decision", "None is adopted" (finding 2). |
| 9 | Grok's comparison (KRK half-board) | blob/1.0.0/decisions/grok-krk-half-shared-2026-12-02.md | OK. 313,984; same digest; decisions of 2 and 5 December recorded. Title says "instruction-first review". |
| 9 | Gemini's comparison (KRK quarter-board) | blob/1.0.0/decisions/gemini-krk-quarter-shared-2026-12-02.md | OK. 288,928; digest 55b00c59...; decision of 2 December under "Possible improvements". |
| 9 | Grok's comparison (KRK quarter-board) | blob/1.0.0/decisions/grok-krk-quarter-shared-2026-12-02.md | OK. 288,928; same digest; section "Proposals and Daniel's decision". |
| 9 | Gemini's comparison (KQK Knight Follow) | blob/1.0.0/decisions/gemini-knight-follow-shared-2026-12-02.md | OK. 288,280; digest 3ae6200c...; section "Daniel's decision on the four observations". |
| 9 | Grok's comparison (KQK Knight Follow) | blob/1.0.0/decisions/grok-knight-follow-shared-2026-12-02.md | OK. 288,280; same digest; section "Proposals and Daniel's decision". |
| 11 | https://github.com/dlbbld/krk-and-kqk | repository root | OK. HTTP 200 today. The frozen README leads to docs/README.md (instructions, HTML and PDF method books, annotated games), the paper, the proof guide, the licence notice and the check commands. |
| 11 | proof guide | blob/1.0.0/proof/README.md | OK. Links the Lean theorem files, describes the comparison with the exported graphs (313,984 / 289,888 / 288,336 pairs) and has "How to run it". |
| 11 | verification record | blob/1.0.0/decisions/whole-method-verification-2026-12-05.md | Holds results for all three methods (Table 3 figures, Lean comparison pairs, identity 443117dacc17f82e). Defect: measured before the starting-phase wording, old excerpt digests, own "before the release" condition unmet, stale open-task sentence (finding 1). |
| 11 | commands for reproducing the checks (two annotations, line break) | blob/1.0.0/README.md#verify-the-methods | OK. Heading "Verify the methods" exists; 14 commands; expected identity 443117dacc17f82e; refers to the proof guide for Lean. |
| 12 | https://creativecommons.org/licenses/by/4.0/ (two annotations, line break) | same | OK. HTTP 200. In the pdfLaTeX build the printed URL breaks as "by/4." / "0/". |

Evidence folders with each reviewer's selector exist for all six reviews under decisions/evidence/. The six records identify the reviewed text by SHA-256; the paper's Appendices differ from it only in "Start with phase zero/one" (git diff d1ed7c9a..a4b2230e of the three method documents), as Section 5.3 says.

#### Table 2. Layout by page

T = committed Tectonic PDF (the endorser's copy). P = pdfLaTeX build of the arXiv source set (TeX Live 2026). "same" = identical text per the coordinator's comparison; "viewed" = seen as an image.

| Page | T | P |
| --- | --- | --- |
| 1 | Title, author, affiliation, abstract; one footnote (e-mail, copyright, CC BY 4.0). Clean. | same |
| 2-4 | Clean; no stranded headings. | same |
| 5 | Figure 1 directly after its paragraph. Labels 5.4 pt. "Illustrated game (Appendix D.1)" stands as an unmarked link line under the heading. | viewed, identical |
| 6 | Figure 2 in place. Heading 4.3 at the foot with the link line and one sentence; Figure 3 follows on page 7. | viewed, identical |
| 7 | Figure 3 at top; heading 5 and 5.1 mid-page with ample text below. | viewed, identical |
| 8 | List items 1-4: item 4 only about 10 pt above the next paragraph. | Same, and "Concretely:" equally tight above item 1. |
| 9 | Table 1 at the foot; it cuts the last paragraph of 5.3 after its first line. | Table 1 at the foot, after two lines of that paragraph. |
| 10 | Table 2 at top, then the rest of the cut sentence. "6 Results" near the foot with five lines; page ends on the hyphenated "White-to-". | Table 2 at top; "6 Results" higher on the page; page ends in mid-sentence. |
| 11 | Table 3 at top, between "White-to-" and "move". Sections 7 and 8. | Table 3 at top; Section 8 nearly complete on this page. |
| 12 | End of Section 8, Use of AI assistance, references [1]-[10]; clean break. | Licence paragraph (URL broken "by/4." / "0/"), AI assistance, references [1] to the first two lines of [11]: entry split. |
| 13 | [11]-[24], page full; no entry split, long URLs break inside the margins. | Rest of [11] to [24]; about 8 % free at the foot. |
| 14 | Artwork notice alone; about two thirds blank before the appendices (\clearpage). First paragraph mixes 11 pt and 9 pt. | viewed, identical |
| 15-18 | Appendix A; headings keep their text; clean. | same |
| 19 | End of Appendix A; about half blank (natural end). | same |
| 20-23 | Appendix B; clean. | same |
| 24 | About 30 % blank at the foot: forced \clearpage (generated/instructions-krk-quarter.tex:175) keeps "Rare corner start mate" on one page. | same |
| 25 | "Rare corner start mate"; about 35 % blank (end of Appendix B). | same |
| 26 | Appendix C; about 15 % blank at the foot because the lock-square table did not fit. | same |
| 27-28 | Lock-square table at the top of 27, one line after its mention on 26; clean. | same |
| 29 | End of Appendix C; about 30 % blank. | viewed, identical |
| 30 | D and D.1: legend with shaded bullet, two boards left, move table right, commentary, PGN block inside the margins. Shaded cells Ka4 and Kb5 legible. | viewed, identical |
| 31 | D.2: two table rows wrap ("4.F1 Approach or reach the rook cage lock square"); PGN inside the margins; about 12 % blank. | viewed, identical |
| 32 | D.3; about 15 % blank at the foot. | viewed, identical |

Log of the pdfLaTeX build: 0 overfull boxes, 1 underfull hbox (badness 2469, source lines 115-119), no font substitution, no PDF-version warning; the 15 figure PDFs are version 1.4 (pypdf) with embedded Segoe UI subsets; every font in both builds is embedded and subset. Footnotes: one (page 1). No text, table, URL or PGN line runs into a margin in either build.

The reviewer test-compiled the proposed layout fixes (metadata, list spacing, artwork paragraph, coloured links, Table 1 at the top) in private copies with pdfLaTeX and Tectonic: 32 pages each.
