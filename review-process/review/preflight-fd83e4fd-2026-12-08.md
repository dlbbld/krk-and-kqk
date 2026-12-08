# Pre-flight check of the 1.0.0 candidate `fd83e4fd`, 8 December 2026

Reviewed commit `fd83e4fdaaf2c445a378573234a32071328dd218` on `codex/post-0.8.0`,
following the [brief](preflight-fd83e4fd-brief-2026-12-08.md). Claude Code (Opus 5.5,
effort max) ran it as an UltraCode workflow with ten agents:

- **Paper:** two checkers (the changes and consistency; links, both builds,
  front and back matter) and one fresh reader with the PDF only.
- **Method books:** one checker per book, one for the shared format and one
  fresh beginner reader with the three PDFs only.
- **Verifiers:** two verifiers, who reproduced every proposed item from the
  artifacts.

Claude Code wrote most of today's changes. This is a diagnostic cross-check,
not an independent AI review.

Nothing was recalculated. No agent ran the controller, a graph export,
python-chess, Lean, the live checks, the evidence harness or the book
checkers. Results were taken from the records.

## Reviewed artifacts

All hashes equal the brief and `git show fd83e4fd:<path>`.

| File | Pages | Bookmarks | SHA-256 |
| --- | ---: | ---: | --- |
| `paper/paper.pdf` | 33 | 26 | `6b51b7d923391449c40bdf5fd8d06b80306151bbd5e62c7e4100b8babce9cb8a` |
| `paper/figures/krk-quarter-board-game-mate.pdf` | 1 | | `c1e44b19a2ac127bd9a94e2a1e760082d37f1aa420ee8f21a2ed993ee1dd0df4` |
| `docs/methods/book/krk-half-board-method-book.pdf` | 86 | 129 | `0b7b80f960281b965f438f6787d734429664018679114fbabab78c59c8ad7c95` |
| `docs/methods/book/krk-quarter-board-method-book.pdf` | 72 | 121 | `416afb5c3449ae116c5366c7d29f73b14c38c7ef7f0ad1a97885ebcce82ab6b7` |
| `docs/methods/book/kqk-knight-follow-method-book.pdf` | 51 | 81 | `db72cfaa42cb0bfb7fa79246f20e4fe8369974c96aac7dbcce2a9f9bb40475ee` |

The paper's page text has the SHA-256
`c7660f120714e2782770cf9aac837a1c4f0b2d2749bf014cd9cf332597ab4bf5`
(`pdftotext -layout`, Poppler 26.07.0). The arXiv build was made in an empty
folder from the 20 tracked inputs with pdfLaTeX and BibTeX (TeX Live 2026,
pdfTeX 1.40.29):

- 33 pages and 26 bookmarks;
- no undefined reference, no overfull box and no LaTeX or package warning;
- one underfull line in reference [20], Ströhlein, as before.

The two builds carry the same text.

## Verdicts

| Artifact | Verdict |
| --- | --- |
| Paper | **Go.** No required correction; the optional points O1 to O8 are for Daniel's decision. |
| KRK half-board book | **Needs a fix:** R1. |
| KRK quarter-board book | **Needs a fix:** R2. |
| KQK Knight Follow book | **Ready for release.** Optional points only. |

No item reads as a possible method issue. The fresh paper reader asked about
four points in the instruction texts. Each one is a recorded decision:

- **The scope of the guarantee sentence in A.1 and A.2:** the paper fix of
  O4 on 7 December, with the method-text change planned after the release in
  TASKS.md.
- **The condition of 2.R6 and 2.F6:** Daniel declined that change on
  6 December.
- **The Knight Follow phase-two exit:** closed on 2 December, and the method
  is frozen.
- **The quarter cage during the 3.2 manoeuvre:** O1 of the release-day
  review.

The fresh paper reader would recommend the paper after a minor revision. The
fresh beginner had no point at which they could not go on.

## Required corrections

**R1. Half-board, pp. 47–48: a "How it works" box splits and leaves an
empty yellow area.**

- **Symptom:** The box "The king approach square on the last two files"
  (`krk-half-board-method-book.html:913`, `#file-approach-edge`) starts on
  p. 47 with its label, title and introduction. The yellow box then runs empty
  for about 75 mm to the foot of the page, and its three boards follow on
  p. 48.
- **Cause:** The 99f40851 build printed the box whole. The split comes from
  today's reflow, and the restyled box border makes the gap visible. The
  rank mirror, `#approach-edge`, prints whole on p. 33.
- **Smallest fix:** Add `#approach-edge, #file-approach-edge` to the print
  rule `#opposition, #file-opposition, #mate, #file-mate, #last
  {break-inside:avoid}` (html:100). p. 48 has room for it. Then reprint on
  Windows and check that the box is whole, the book keeps 86 pages and 129
  bookmarks, and record the new hash. Reproduced by the coordinator from the
  page images.

**R2. Quarter-board, p. 3: the diagram key describes a shape no board
draws any more.**

- **Symptom:** "Green shading shows the rook's rectangle, including the
  two-by-two shape drawn in the corner examples."
  (`krk-quarter-board-method-book.html:181`).
- **Cause:** Since f6a43c86 the four "Rook already connected" boards draw
  no green cage. None of the 82 cage boards is two by two, and the only
  two-by-two example on p. 17 uses the dashed candidate outline.
- **Smallest fix:** Delete ", including the two-by-two shape drawn in the
  corner examples". Then reprint on Windows and record the new hash.
  Reproduced by the coordinator from the HTML and the boards.

## Optional points: paper

- **O1, p. 9.** The lead-in to Table 2 still says "The checks on the
  complete graph apply to all three procedures (Table 2)". Since 86af8dba the
  column reads "Verification check" and includes the published examples. Fix
  (`paper.tex:659`): "The verification checks apply to all three procedures
  (Table 2)."
- **O2, p. 12.** "For the cited release, the instruction-model pairings
  found no difference …" can be read as a run on `dfb8de021c2f3b69`. The
  receipts name `443117dacc17f82e`. The claim holds, because the graphs and
  the pairing inputs are unchanged. Fix (`paper.tex:830`): delete "For the
  cited release,". The Section 6 bridge then names the build for every
  comparison.
- **O3, pp. 10–12.** The coverage wording is the same in substance in its
  three places. Section 6 alone says "from every legal start". Fix
  (`paper.tex:832`): "from every legal starting position".
- **O4, p. 6.** "… and how to continue if Black accepts it." Here "it" can
  be read as the trap instead of the retreat. Fix: "… and how to continue if
  Black retreats."
- **O5, p. 3.** In the comparison with the closest prior work, the list of
  move types (`paper.tex:221-224`) is followed by "Its five nonmating rule
  groups". A reader who counts the mate-preparing move as nonmating gets
  six. Fix: join the first two items: "a mate in one or a move after which
  mate follows next move, …".
- **O6, pp. 31–33.** The three final boards of Appendix B use amber, dark
  outlines and hatching without a key. The books explain them. Fix: one
  sentence before B.1: "In the final boards, amber marks the squares White
  controls, dark outlines the mated king's square and its escape squares,
  and hatching the mated king."
- **O7, p. 8.** For quarter-board the memory list is accurate, but unlike
  Knight Follow there is no sentence saying that the phase and the lock
  squares follow from the board. Fix: one sentence saying so.
- **O8, p. 19 (reading copy).** In rule 2.R3 a wrapped line starts with
  the separator hyphen ("- Then after any Black move …"), so it looks like a
  sub-item. In the arXiv build the hyphen ends a line instead. Fix: have
  `paper/tools/instructions_to_tex.py` tie the separator (`~- Then`),
  regenerate the three appendices and rebuild. Leaving it is also
  acceptable.

## Optional points: method books

Points that follow from today's changes:

- **O9, half-board, boxes on pp. 24, 27–29, 31–33, 38, 39, 41–43 and
  46–48.** The whole-section "How it works" boxes have a grey-green top
  edge (`#c9d6ce`), because the rule `.chapter section + section`
  (html:65) overrides their border. The other edges and the other books'
  boxes are `#dfc670`. Fix: `.chapter section.why-page
  {border-top-color:#dfc670}`.
- **O10, half-board, pp. 9 and 11.** The first edge-case board (Ka3, Rb8
  against Ka1; Kc1, Rh2 against Ka1) shows the same pieces as the stalemate
  board "A move to the edge" just above it. Neither caption says that White
  is to move. Fix: "(White to move · 1. Rc8)" and "(White to move · 1. Rh3)".
- **O11, all three books, at the end of the complete game.** "Continue with
  How this is organized and Phase zero …" now leads to the first-reading
  tip. Fix: link "How to follow the rules" instead (half-board html:1184,
  quarter-board html:1202, Knight Follow html:703).
- **O12, half-board, p. 20.** The board "The starting position" in "Why
  keep the same direction?" still prints "White to move · Kc2 and Rg3
  against Ka4". Under the standard set today, its position line would go:
  "White to move".
- **O13, quarter-board, p. 5.** The rule-label paragraph explains 1.2,
  3.2(1) and A/B but not R and F. Those mark the rank and file branches in
  phases four and five: 4.R1 to 5.F2. The formal text introduces them by
  context. Fix: one sentence, as in half-board.
- **O14, contents placement.** The contents print on p. 1 in Knight Follow
  and alone on p. 2 in both rook books. In 99f40851 both rook books still
  printed them on p. 1. Today's 12 pt print text (half-board) and the new
  entry "How to follow the rules" (both rook books) pushed them over:
  quarter-board's contents are now half a line too long, and half-board
  also has three nested entries. To restore p. 1, drop half-board's nested
  entries and tighten the printed contents a little in all three books.
  Otherwise, accept p. 2.

Points that were already there:

- **O15, Knight Follow, p. 35.** "Follow moves are the most frequent moves
  of the method" is not backed by any record. Fix: "Most moves of the chase
  are Follow moves", as in the phase-three lesson.
- **O16, Knight Follow, pp. 21–22.** A "How it works" box splits with its
  heading alone at the foot of p. 21. Fix: keep the box together in print.
- **O17, the shared format.** Half-board differs from the shared format in
  six places:
  - Caption move notation is in parentheses: "(1. Rc6)".
  - 62 boards are printed below the shared board size, by section-specific
    widths outside the known fitting.
  - Headings inside quoted formal blocks have their own style.
  - Two box titles set the rule name in italics.
  - The longest-defence caption sits beside its board rather than under it.
  - The twelve whole-section boxes space their title differently.

  Quarter-board alone does not link the maximum in "Why the method works".
  Each of these is small. Aligning them is a release-day reflow.

## Notes

- **Artwork notice bookmark.** In all three books it nests under "Why the
  method works", because the HTML heading is an h3. It is now a separate
  section.
- **Breaks at a page foot.** "Answers" boxes and "Copyable PGN" summaries
  begin at a page foot in Knight Follow (pp. 35–36) and quarter-board
  (pp. 49–50, 55–56). Two long half-board boxes leave yellow bands at a page
  foot (pp. 27–28, 41–42). These were noted as asked, not judged.
- **Text layer.** The half-board cover header reads "WRIT TEN" in the text
  layer, an artefact of its letter spacing. Sixteen 1-pt link slivers lie on
  the bottom margin line (pp. 70–78).
- **Knight Follow.** A rule label appears in a caption on p. 3, one page
  before the labels are explained.
- **Paper.** The paper's PDF metadata has no Subject or Keywords. Table 2
  lists ten of Table 1's twelve layers without saying why.
- **Records, not the paper.** `decisions/whole-method-verification-2026-12-06.md`
  still mentions Appendix D and the Section 6 counts. The readiness record
  says the reading copy has 87 internal links; it now has 85, after the
  `\secrefs` removed in 86af8dba. The arXiv build has 87. Update both with
  the final candidate record.
- **Beginner questions.** The beginner's other questions all have their
  answer on the same or the next page: shading words in the first examples,
  "continuation", "check" in "requires no extra check", "steps", and the
  shape of a full rare-corner label.

## Checked and in order

- **Paper changes.**
  - Contributions item 1 reads "including explicit mating moves".
  - Table 2's first column reads "Verification check".
  - No paired-state count or phrase remains in either build or in the
    sources.
  - The coverage wording agrees with the six reviewer records, each
    "comparison complete" with every graph node paired at
    `443117dacc17f82e`.
  - The Lean paragraph agrees with the proof guide.
  - The Section 6 bridge is accurate for every comparison it covers. For
    Lean it understates, because the comparisons were repeated at
    `dfb8de021c2f3b69` and the bridge does not say so.
  - All three Appendix B final boards shade the whole mating line, the
    mating piece's square included: a8 in B.1, h6 in B.2 and g2 in B.3.
    Figures 1 and 2 shade the rook's own square on its lines.
- **Paper consistency.**
  - The bounds 37, 36 and 31, the means, the graph nodes and the starting
    positions read the same everywhere.
  - The method order is half-board, quarter-board, Knight Follow throughout.
  - No Appendix C or D is mentioned.
- **Paper navigation.**
  - All 26 bookmarks land on their headings in both builds.
  - Internal links: 85 in the reading copy and 87 in the arXiv build, every
    one resolving. 86af8dba removed one `\tabref` and one `\secrefs`.
  - External links: the arXiv build has one fewer because a DOI wraps in the
    reading copy.
  - All nine `blob/1.0.0` paths and the `#verify-the-methods` heading exist
    at `fd83e4fd`.
- **Paper pages.** All 66 pages of the two builds were looked at:
  - no page ends with a heading;
  - no list is separated from its lead-in;
  - nothing overflows;
  - the figures match their captions.
  The front matter, licence paragraph, AI statement, artwork notice and
  reference [1] are in order.
- **Method books, today's changes.**
  - "How to follow the rules" has its contents entry and bookmark in all
    three books. The merged text reads as one, says "Check the rules in
    order" once, and no longer contains "Reading the rules".
  - "Rule labels" appears once per book; "rule number" appears nowhere.
  - The notices stand on a page of their own (pp. 86, 72 and 51) with the
    chapter paper colour.
  - The half-board edge cases show three boards each, with links
    0.1(1)–(3) and 0.2(1)–(3). The half-board appendices are one page each
    (pp. 80, 81), and practice prints two boards per row.
  - Quarter-board shades all 16 mates and the rare corner start rows as
    required, and valid cages keep green.
- **Method books, the 7 December changes.** These are present in all three
  books: practice headings, the file game in three stages, arrow tips on
  square centres, the ring letters, the two-square shrink and the edition
  date.
- **One format.** Measured on the PDFs, the three books are the same:
  - A4 with 12 mm margins;
  - body text 12 pt;
  - captions 10.5 pt, notation 9.75 pt, caption titles 12 pt bold teal;
  - the same heading sizes, line spacing, box geometry and palette;
  - the same practice layout and notices page;
  - the same contents geometry.
  The exceptions are listed in O9, O14 and O17.
- **Book navigation.**
  - All three books: the bookmark titles equal the HTML headings in order
    and depth; question-to-answer links work both ways; a complete PGN
    copies whole from the text layer.
  - Half-board: page flow is clean apart from R1, and all 224 boards are
    present.
  - Quarter-board: all 170 boards are present.
  - Knight Follow: its formal blocks are unchanged since 654b5da8, and pp.
    6–34 match the reviewed layout, shifted by one page.

## Waiting for the tag or the archive

- **Repository links.** These resolve once the `1.0.0` tag exists:
  - in the paper: the six review records (p. 10), the proof guide, the
    verification record and `README.md#verify-the-methods` (p. 12), and
    `tree/1.0.0` in reference [1] (p. 13);
  - in the books: the `blob/1.0.0` links to the method texts, PGNs, the
    paper and the counting record.

  At the live tag, confirm that the tagged commit still holds these paths.
- **DOI.** `https://doi.org/10.5281/zenodo.24607246` resolves once the
  Zenodo record is published.
- **arXiv.** arXiv compiles with its own TeX installation, so line breaks
  and link counts may differ. Compare its preview with the reading copy and
  this build.
- **Reprints.** If R1 or R2 is fixed, Codex reprints the affected book
  PDFs on Windows, and their new hashes go into the candidate record.

Corrections wait for Daniel's decision.

## Addendum: `e2389e95`, pushed during this check

`e2389e95` ("Print the Knight Follow longest defence and align the
half-board example", 12:09) arrived after the reviewed commit. The
coordinator checked it separately.

**What it changes.**

- **Knight Follow book:** a new chapter, "A longest defence", with its own
  contents entry. It shows the 31-move game from Ka1, Qh3 against Kc2: a
  start board and a copyable PGN.
- **Knight Follow PDF:** 53 pages and 82 bookmarks, SHA-256
  `93e723bf96ffdf9a604785e7d56083ed31ccced88113389a3817f082d378bd2c`.
- **Knight Follow checker:** it now requires the printed game to equal the
  annotated example and to be linked.
- **Half-board:** in its "Explanations" section, the method text's longest
  defence and the annotated example PGN now use the book's rank game, from
  Ka1, Rc6 against Kb3. The previous game started from Ka1, Rc1 against Kb3.

**What was checked.**

- **Instruction text:** the formal instruction text is unchanged. The book
  quotation checks pass, and regenerating the paper's three appendices
  changes no byte.
- **Checkers:** the Knight Follow book checker reports 0 differences. The
  printed game is a longest defence of 31 moves and equals the example in
  the explanations. The half-board book checker also reports 0 differences.
- **Example replay:** the 20 half-board example games, including the
  changed PGN, replay with matching rule labels at `dfb8de021c2f3b69`, and
  the false-label control is rejected.
- **Gates and tests:** the document gates and the book tests pass.
- **Consistency:** for all three methods, the method text, the annotated
  example PGN and the book's "A longest defence" show the same game.
  Half-board's book adds a file-play game.
- **Pages:** the coordinator looked at the new Knight Follow pages 47–50.
  Nothing is wrong with them.

**Still to settle.**

- **Requirement line 52:** it still limits "A longest defence" to the rook
  books and asks Knight Follow only to link the PGN. It should name all
  three books.
- **Knight Follow verdict:** it stands for the `fd83e4fd` PDF, and the new
  chapter pages are in order. The final candidate record needs the new
  hash.
