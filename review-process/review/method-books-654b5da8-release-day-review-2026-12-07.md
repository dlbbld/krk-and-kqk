# Release-day check of the three method books, 7 December 2026

Reviewed commit `654b5da83b4ee4e94e7f916f02ec7c56f5dc49e1` on
`codex/post-0.8.0`, as the
[brief](method-books-654b5da8-release-day-review-brief-2026-12-07.md) names
it. The branch was fetched first and again before this report was committed;
local and remote tip were both `2bc1bd76`. The commits after `654b5da8` add
the brief with Claude Code's points and change the paper's figures; nothing
under `docs/methods/book/` changed, and the three book PDFs are
byte-identical at `654b5da8`, `8ade48ba` and `2bc1bd76`. The review inputs
came from one clean `git archive` export of `654b5da8`:

| Book and PDF filename | A4 pages | Bookmarks | SHA-256, as in the brief |
| --- | ---: | ---: | --- |
| `krk-half-board-method-book.pdf` | 75 | 124 | `66273b0f59a3ad53ba28bfc7ecf9101d7e4a0f92d1480454d8c115d61955ab2f` |
| `krk-quarter-board-method-book.pdf` | 70 | 115 | `a583638ddc1ee838b747d9e4676d0ad5167e5b751afa67105f20ce3d874ad71d` |
| `kqk-knight-follow-method-book.pdf` | 51 | 78 | `e92c7cf4801c0eee19c83c892f48e5fbebdb0016d49ab5e0a0313f0766e2ad10` |

Reviewer: Claude Code 2.1.335 in the Claude desktop app 18.35363.2. The
coordinator and all nine agents ran on Claude Opus 5.5 (`claude-opus-5-5`)
at effort max, as the transcripts record: every model response of the nine
agents (1,013 in all) and of the coordinator carries that model and effort.

**Status.** Claude Code co-developed the books and the methods. This is a
release-day check of the print editions, separate from the independent AI
reviews recorded for the publication gate, which still reads NOT READY FOR
FURTHER PUBLICATION until Daniel's readiness decision. No book, method or
other file was changed; every correction below waits for Daniel's decision.

## Verdicts

| Book | Verdict | Beginner | Club player | Advanced reader or trainer | Decision for Daniel |
| --- | --- | --- | --- | --- | --- |
| KRK half-board | **Ready for release** | good to go | good to go | good to go | HB-1 |
| KRK quarter-board | **Ready for release** | good to go | good to go | good to go | none |
| KQK Knight Follow | **Ready for release** | good to go | good to go | good to go | KF-1 |

No release blocker and no serious defect was found. In all three books every
bookmark opens with its heading in view, every internal link resolves to the
intended occurrence, every question links to its answer and back, and every
printed PGN copies whole with its starting-position header. Every phase, rule
and numbered step is quoted, explained and illustrated; no gross omission was
found. No reader would be taught a move the method does not permit.

**Two decisions for Daniel before the tag.** Neither stops a reader, and
neither touches formal text:

- **KF-1, Knight Follow pp. 41-45.** The phase-three practice does not follow
  requirement line 51 for practice in parts: all eight questions come first
  under one Questions heading, then all eight answers, and the answer parts
  are bookmarked under Questions with the same titles as the question parts.
  Either reorder the HTML and reprint the book on Windows, or record that
  Knight Follow keeps one answer block per phase.
- **HB-1, half-board pp. 55-57.** The file game keeps the stage division that
  Daniel's 4 December correction removed from the rank game: its first stage,
  "Win the f-file", wins the e-file and then the f-file, and it has no
  won-file boards. Either mirror the rank game (HTML and reprint), or keep the
  file game and correct "four goal-based stage headings" in the half-board
  notes.

Optional, for a later edition or any reprint: QB-1 (quarter-board,
alternative arrowheads hidden under the played arrow on six boards), KF-2
(Knight Follow, plum lock ring missing on three boards) and QB-2
(quarter-board, no lesson board plays a two-square shrink). Four reader
questions could only be settled with data, so they are left open; no
computation was done for them (half-board pp. 4-5 and p. 9, quarter-board
p. 43, Knight Follow p. 15).

## KRK half-board method book

**Verdict: Ready for release.** The checker and the verifier agree. Page
flow is clean, every entry point tried shows its heading or label, all six
PGNs copy whole, every formal item is covered and all 28 practice pairs agree
with themselves and with their boards. HB-1 is the one decision for Daniel.

**Readers.** No reader got stuck.

- *Beginner: good to go.*
  1. Every lesson prints the exact rule beside worked boards, and each
     caption applies it, for example the edge-and-corner detour (pp. 11-13),
     the check with mate trap and its trap mate (pp. 21-23) and the king
     approach (pp. 25-29). No lesson teaches a wrong move.
  2. The reader decided all 28 practice questions from the book alone,
     including the hint-free Q2.7 and Q2.20 and the trap-mate finishes Q2.6
     and Q2.19, and every decision matched the printed answer.
  3. The suggested first reading, the rank game (pp. 48-53), links every
     White move to its rule and ends by sending the reader back to the
     phases.
- *Club player: good to go.*
  1. The bookmarks and contents lead straight to the playing instructions
     (pp. 45-47) and to the one-page rank and file appendices (pp. 70-71);
     every defined term links to its definition on pp. 4-5.
  2. Every phase-two rule is starred, and applying the appendix rules in
     order gave exactly one move in every rank and file practice position.
     The trap mate is printed for both directions.
  3. Joining at phase zero or phase one is covered by short explicit rules
     with boards (pp. 6-13), including the corner start where the usual cage
     would stalemate Black.
- *Advanced reader or trainer: good to go.*
  1. Each rule reads the same in its phase block (pp. 14-15), its lesson,
     the playing instructions (pp. 45-47) and the appendices (pp. 70-71), and
     every caption, game and answer applies the rules in their printed order
     with the right numbers, names, conditions and continuations.
  2. Every White move of the 37-move longest defence (p. 72) carries a rule
     label, and each label is the first rule that applies. The file-play
     lessons, the moves of the file game and the p. 73 game reflect the
     rank-play material across a1-h8; the file game's stage division does
     not (HB-1).
  3. Where rule order matters the explanations are right: evading the rook
     comes before the opposition check (p. 19), and the tightening square
     needs a rank between the king and the rook (pp. 17-18). The statistics
     are presented as results of the computer check.

### HB-1 The file game does not mirror the rank game's stages

- **Where:** pp. 55-57 (file game), against pp. 49-52 (rank game). Page 54
  says: "This is the rank-play game reflected across the a1–h8 diagonal."
- **Found by:** the checker. **Verification:** confirmed by the verifier and
  narrowed to minor; reproduced by the coordinator from the bookmarks, the
  text layer and the page images.
- **Visible symptom:** The rank game has four stages, and each "Win" stage
  ends with a board after Black's reply with the won rank in amber: Win the
  fifth rank (5.Rh4 to 6…Kb6, "The fifth rank is won"), Win the sixth rank
  (7.Kc4 to 8…Kd7), Win the seventh rank (9.Kd5 to 12…Kd8) and Mate on the
  eighth rank. The file game has three stages and no won-file boards: Win the
  f-file (5.Rd8 to 8…Kg4), Win the g-file (9.Ke4 to 12…Kh4) and Mate on the
  h-file. Under "Win the f-file" the caption "Retreat or come forward" reads
  "Black retreats to f2, and the rook keeps the e-file", so that stage first
  wins the e-file and then the f-file. Moves, rule labels, captions, links
  and the PGN on p. 59 mirror the rank game; only the stage division and the
  three summary boards do not.
- **Context:** Before `ee925c1f` (4 December) both games had three stages,
  the rank game's first being "Win the sixth rank". Daniel's correction "the
  first rank stage wins the fifth rank, not the sixth" split it and added the
  won-rank boards. Requirement line 44 records the won-rank boards for the
  rank game only, while lines 20 and 28 ask corresponding rank and file
  material to be mirrored. The half-board notes (line 5) speak of "four
  goal-based stage headings" for both 19-move games. No recorded decision
  says the file game keeps three stages.
- **How to reproduce:** In the bookmarks, compare the stage entries under "A
  complete game with rank play" (Win the fifth, sixth and seventh rank, Mate
  on the eighth rank) with those under "A complete game with file play" (Win
  the f-file, Win the g-file, Mate on the h-file); or view pp. 49-51 beside
  pp. 55-57.
- **Smallest fix:** Daniel's choice.
  - Mirror the rank game: in the file-game HTML put a stage heading "Win the
    e-file" above 5.Rd8 and move "Win the f-file" above 7.Kd3. To mirror it
    fully, also end the stages with the boards "The e-file is won" (after
    6…Kf2), "The f-file is won" (after 8…Kg4) and "The g-file is won" (after
    12…Kh4), as on pp. 49-51. Then reprint on Windows and rerun the build
    checks; later pages may move.
  - Keep the file game as it is: no book change; correct notes line 5.

### Smaller points, left alone

- The heading and one-line introduction of "0.1(2) · When the edge blocks the
  waiting move" end p. 7; its board, captioned "0.1(2) Rook waiting move",
  opens p. 8. Cosmetic.
- Step anchors sit 34-40 pt above their own line, so a jump to a step opens
  with the previous step on top; for example "0.1(3) Rank mate" from p. 7
  opens on p. 6 with step 2 first. The target is always in the window.

### Questions the readers raised

None shows a defect. The verifier's outcome follows each question.

- **pp. 1-2.** The book never says what a rank or a file is. *No defect:*
  p. 1 assumes the rules of chess, every board is labelled a-h and 1-8, and
  p. 4 ties the terms to them. An optional line under "How to read the
  explanations" would cover it.
- **pp. 4-5, 25 (39).** The king approach square is "defined only when"
  Black's king is on the rank next to the rook's rank. Is it always defined
  when 2.R6 is reached, and should the lesson say so? *Open for Daniel:*
  whether it always exists is a guarantee of the method, which this check
  takes as correct. A sentence would belong in the 2.R6 and 2.F6 lessons,
  not in the formal Note on p. 5.
- **p. 6.** "adds no check for the player" in the (*) note may be read as a
  chess check. *Formal text:* any rewording is a method-document change and
  needs Daniel's agreement; none is proposed.
- **p. 9.** Corner starts that already have a half cage, such as Ka3 and Rb2
  against Ka1, must go to phase zero. Are they among the 56 rare corner
  starts or among the 87,800 that "go straight to phase 2"? *Open for
  Daniel:* the sentence names its groups by route, so on reading they belong
  to the 56; only the data can say how they were counted.
- **p. 5 against pp. 3 and 74.** "within 50 White moves" beside the 37-move
  maximum. *No defect:* p. 5 states the bound in the sentence requirement
  line 60 prescribes, and p. 74 keeps the two apart.
- **p. 28 (42).** "…Kb6 delays mate as long as any reply" is not marked as a
  computer result. *No defect:* the book credits its results to the computer
  check in general (pp. 1, 3, 5, 74).
- **pp. 45-47, 70-71.** A reader of the book alone cannot confirm that the
  quoted instructions are word for word the checked ones. *No defect:* the
  build's quotation check covers this.

### What was checked

- **Page flow.** All 75 pages in order, dense and suspect pages at full
  size. Text lies inside x 40-556 pt and above y 797 pt, except the cover
  footer; the text layer has no U+FFFD or private-use characters. The breaks
  inside the phase-two block (pp. 14-15), the playing instructions
  (pp. 46-47), the two 47-move PGNs (pp. 24-25, 38-39) and the answer boxes
  continue cleanly. The 150-dpi view of the crowded answers page 65
  (A2.5-A2.10) shows a clean outer edge and bottom.
- **Entry points.** Contents to phase two (p. 14) and to the rank game
  (p. 48), Q1.3 to A1.3 and back, Q2.5 to A2.5 and back: the heading or label
  is in the window each time. All 124 bookmarks open with their heading in
  view, and all 56 question and answer links resolve with the target label in
  view. All 104 rule-named caption and label links go to the intended copy:
  lesson captions to the lesson that teaches the move, game captions and
  answer labels to the playing instructions, appendix links to the appendix's
  own copy.
- **PGN.** The six PGNs (pp. 24-25, 38-39, 53, 59, 72, 73) copy whole from
  all four text extractions: tags with FEN and SetUp, every move to mate, the
  result, ASCII only, no page furniture. In the two 47-move games the page
  break adds only whitespace between "27. Kf4" and its comment.
- **Practice.** Q0.1-Q0.2, Q1.1-Q1.6, then phase two in two parts, Rank play
  (Q2.1-Q2.10) and File play (Q2.11-Q2.20), each part followed directly by
  its own answers, as line 51 asks. Every answer label names an existing rule
  or step exactly and links to the playing instructions; moves, solution
  line, arrows and board agree in every pair.
- **Coverage.** See the table under [Coverage tables](#coverage-tables). Only
  Select rank or file has no question, and it gives no move.

## KRK quarter-board method book

**Verdict: Ready for release.** The checker and the verifier agree. Page
flow is clean, every entry point tried shows its heading or label, all three
PGNs copy whole, every formal item is covered and all 20 practice pairs are
consistent. Nothing needs Daniel's decision before the tag; QB-1 and QB-2
are optional.

**Readers.**

- *Beginner: good to go.*
  1. The first-reading route works: p. 4 sends the reader to the complete
     game (pp. 43-47) and back to the phases, and each rule box is followed
     by boards whose captions apply exactly that rule, such as 3.2 with all
     three Black replies (pp. 20-21).
  2. Every term is defined before the lessons use it, and the legend on p. 2
     matches the boards, apart from the hidden arrowheads of QB-1, whose
     moves the captions name.
  3. The reader decided all 20 practice questions before opening the
     answers, and every decision matched. Two places made the reader pause
     without blocking: Q3.1 needs a two-square shrink that no lesson board or
     game plays (QB-2), and Q4.1 needs the lock squares of an a1 cage, which
     the phase-four lessons do not show; the phase-five boards ring them
     (pp. 35-36).
- *Club player: good to go.*
  1. The playing instructions (pp. 38-42) repeat every rule word for word
     with entry conditions, exit states, continuations and the (*) markers,
     so a game can be run from that chapter alone.
  2. The bookmarks reach every phase, every rule from 1.1 to 5.F2, each case
     of 4.R4 and 4.F4, both orientations of the rare corner start and every
     practice block; the game captions land on the matching rule in the
     playing instructions.
  3. Joining mid-game works with each phase's "Enter if" line and the "go
     straight to" sentences. Phase five's entry line, "Enter this phase
     whenever you reach it", needed p. 4 and pp. 26-27 to place a position
     that already has a target cage; both are there.
- *Advanced reader or trainer: good to go.*
  1. Read move by move against the printed rules, the three games (pp. 43-48,
     49-54 and 67-68) annotate at every White move the first rule that
     applies, each starred move is the only one its rule allows, and the
     "Also permitted" lists are that rule's other options.
  2. The reflected game mirrors the first across the a1-h8 diagonal in
     moves, replies, shrink targets, lock squares and cage sizes, and its
     FEN, PGN and boards agree.
  3. The lesson captions and all 20 answers apply the rules with the book's
     own numbers, names and conditions, and the figures repeated on pp. 3, 6,
     17, 67 and 69 agree. Practice mostly tests recall: 14 of the 20 positions
     repeat a lesson board.

### QB-1 Alternative arrowheads hidden under the played arrow

- **Where:** eight heads on six boards: p. 12, lesson board "Rd6" (Re6+);
  p. 13, board "1.Ra8 Kd2" (Rb8 and Rc8) and board "2.Ra1" (Ra2+); p. 43,
  board "1.Rd6 1…Kd2" (Re6+); p. 49, board "1.Rf4 1…Kb4" (Rf5+); p. 67, board
  "White to move · 1.Ra8" (Rb8 and Rc8).
- **Found by:** the checker. **Verification:** confirmed by the verifier from
  the drawing order of every White arrow; the coordinator's scan of every
  arrowhead in the three PDFs finds exactly these eight, and the coordinator
  reproduced pp. 43 and 67 at 300 dpi.
- **Visible symptom:** Where a permitted alternative runs along the line of
  the move played but stops nearer the rook, the darker played arrow is drawn
  after it and covers its head; only the head's back corners, about 1 pt
  either side of the shaft, show. The board seems to offer fewer lighter
  arrows than the caption names. The captions on pp. 12, 13, 43 and 49 name
  the hidden moves. On p. 67 the caption says "The lighter arrows show the
  other four preparations", and two lighter arrows are visible; p. 13 and
  A1.4 name all four for the same position.
- **How to reproduce:** Zoom the first board on p. 43. Along rank 6 the
  darker arrow runs from f6 to d6 and the lighter Rc6 arrow continues to c6,
  but no head shows at e6, although the caption says "Also permitted: Rc6,
  Re6+." On p. 67 only the two h-file arrows show beside Ra8.
- **Smallest fix:** none needed for release. When the boards are next drawn,
  draw arrows on one line longest first, as the practice answers already do,
  so every head stays on top (requirement line 47); optionally name Rb8, Rc8,
  Rh1 and Rh2 in the p. 67 caption. Drawing and caption only. The other two
  books have no hidden head: the scan finds none in the half-board book, and
  in Knight Follow only same-shade overlaps in A2.3 (p. 41), whose four heads
  stay visible.

### QB-2 No lesson board plays a two-square shrink

- **Where:** 3.1 and its Note, pp. 18-19; first needed in Q3.1 (p. 60),
  answered in A3.1 (p. 62).
- **Found by:** the beginner reader, as a pause. **Verification:** confirmed
  by the verifier from the boards and the printed scores.
- **Visible symptom:** Every 3.1, 4.R1 and 4.F1 rook move on the lesson
  boards (pp. 19, 23, 28, 31) and in the three games moves one square. The
  two-square case appears only in the formal Note, "the rook moves at most
  two squares", and in A3.1: "Re4 would leave four files, while Rf4 leaves
  three". A beginner may stop at the first one-square shrink in Q3.1; the
  printed rule, "the smallest such valid quarter cage", settles it, and the
  reader answered correctly.
- **How to reproduce:** Read the boards on pp. 19 and 23 and the 3.1 moves
  in the games, then Q3.1 on p. 60.
- **Smallest fix:** none for release. Optionally, later, one 3.1 lesson board
  where the smallest cage needs a two-square rook move (board and caption
  only).

### Smaller points, left alone

- The contents link to phase one lands inside the (*) box on p. 6: the window
  opens on the box's last line, then the Phase one heading.
- The lines "▼ Copyable PGN · Rank finish" and "… File finish" sit alone at
  the foot of pp. 47 and 53; each score, with its tags, is on the next page,
  so copying is unaffected.
- The capitalised box heading on p. 14 prints "WHY CONNECT WHEN RA3 IS
  MATE?". It is the only capitalised heading with a move in the three books.
- The tips on pp. 2, 4 and 18 come later in the text layer than on the page;
  this affects copying and screen-reader order only.

### Questions the readers raised

None shows a defect. The verifier's outcome follows each question.

- **p. 43.** Is "Black chooses a longest defence against each White move
  shown" backed by the computer check? *Open for Daniel:* reading cannot
  settle it. Requirement line 50 asks for verified game data, and the
  quarter-board checker compares the scores with the program's graph; the
  claim is taken as correct.
- **pp. 27-30, 64.** The phase-four lessons show lock squares only for an h1
  rank cage and an a8 file cage. *No defect:* the a1 lock squares Q4.1 needs
  are ringed on pp. 35-36, and the book notes use Q4.3's position as the
  intended "finish on another edge" test.
- **pp. 55-66.** 14 of the 20 practice positions repeat lesson boards. *No
  defect:* recall or transfer is Daniel's design choice, and no requirement
  asks for new positions.
- **p. 6.** "adds no check for the player" in the (*) note. *Formal text:*
  any rewording needs Daniel's agreement; none is proposed.
- **p. 5 against pp. 3, 67 and 69.** "within 50 White moves" beside the
  36-move maximum. *No defect:* the two statements are consistent, and p. 5
  is the sentence requirement line 60 prescribes.

### What was checked

- **Page flow.** All 70 pages in order, 31 of them at full size. Dark ink
  stays within x 34-560 pt and above y 808 pt, except the cover footer;
  the text layer has no U+FFFD or control characters. The 150-dpi view of
  the crowded page 9 (four columns and the kings-on-one-rank examples)
  shows a clean outer edge and bottom.
- **Entry points.** Contents to phase four (p. 26) and to the reflected game
  (p. 49), Q3.5 to A3.5 and back, Q3.3 to A3.3 and back, Q4.3 and Q5.1 to
  their answers: the heading or label is in view each time. All 115 bookmarks
  open with their heading in view, all 40 question and answer links resolve,
  and all 220 numbered rule-label links go to the right occurrence: 139 from
  the lessons to lesson or example anchors, 81 from the playing instructions,
  the games, the practice and p. 67 to the matching step in the playing
  instructions.
- **PGN.** The three PGNs (p. 48, p. 54, pp. 67-68) copy whole from all four
  extractions, with their nine tags and every comment an exact rule or step
  name; the page break on pp. 67-68 splits no token.
- **Practice.** Q1.1-Q1.5, Q2.1-Q2.3, Q3.1-Q3.7, Q4.1-Q4.3 and Q5.1-Q5.2;
  phase one in two parts, each followed directly by its own answers, as line
  51 asks. Every permitted move is in the answer text and on the board (A1.4
  five arrows, A1.5 four), and the rings match the texts.
- **Coverage.** See the table under [Coverage tables](#coverage-tables). The
  quarter-board placements are as the requirements ask: the Tip before the
  phase-three block, the shrink-target instruction just before 3.2 and 3.3,
  the two cases of 3.4 in order, the orders of 4.R4 and 4.F4, the one-rank
  and one-file cages at the end of phase three, and "A longest defence"
  before "Why the method works".

## KQK Knight Follow method book

**Verdict: Ready for release**, with one requirement deviation for Daniel to
decide before the tag (KF-1). The checker and the verifier agree. Page flow
is clean, every entry point tried shows its heading or label, the PGN copies
whole, every formal item is covered and all 18 practice pairs agree on board,
arrows, solution line and text.

**Readers.** No reader got stuck.

- *Beginner: good to go.*
  1. The first-reading route on p. 5 works: the 12-move game (pp. 31-35)
     plays the printed rule at every move, names the other moves the rules
     allow and sends the reader back to the phases.
  2. The places where a beginner would go wrong are flagged on the boards:
     the stalemating queen moves (pp. 8, 10, 18, 45), the king's wait when
     the diagonal follow is blocked (p. 22, game move 6), the inversion and
     the loop without it (pp. 18-20) and the walk around the queen (p. 27).
  3. All 18 practice questions can be answered from the printed rules and
     the board; Q3.7, the one position whose answer depends on the stage,
     says that play is in phase three.
- *Club player: good to go.*
  1. The playing instructions (pp. 28-30) repeat the lesson rules word for
     word, every defined term links to p. 5, and the table on p. 6 gives the
     finishing squares for each lock square.
  2. The entry conditions, the guidance on p. 14 and the tip on p. 36 let a
     player join at any phase; each rule gives one move or a clearly limited
     set, and every continuation names the next rule.
  3. The bookmarks and contents reach every phase, rule and practice block,
     and in the game and the answers the rule captions link to the playing
     instructions. The doubled phase-three practice bookmarks are KF-1.
- *Advanced reader or trainer: good to go.*
  1. Rule numbers, names, conditions and continuations read the same in the
     lessons, the playing instructions, the PGN comments and the answer
     labels.
  2. Read move by move, the lesson captions, the game, the loop without
     inversion (pp. 19-20), the repeating line (p. 21), the lines in "Why
     the method works" (pp. 48-50) and all 18 answers apply exactly the
     printed rules, with the full sets of permitted moves.
  3. The diagram markings follow the legend on p. 3: the blue outline at
     knight distance, the darker arrow for the move played and the hatching
     on the mated king. Only the plum lock ring is missing on three boards
     (KF-2).

### KF-1 The phase-three practice parts are not laid out as line 51 asks

- **Where:** pp. 41-45; bookmarks Practice > Phase three.
- **Found by:** the checker, and the reader as a question about the
  bookmarks. **Verification:** confirmed by the verifier; reproduced by the
  coordinator from the bookmarks and the rendered windows.
- **Requirement:** line 51: "Where a phase’s practice has parts, … head each
  part in place of **Questions**, follow its questions directly with its own
  answers, repeat the part’s heading with those answers and continue the
  count."
- **Visible symptom:** Phase three keeps a "Questions" heading (p. 41) above
  its three parts and prints all eight questions first: Follow at knight
  distance (Q3.1-Q3.3), Invert from an edge (Q3.4-Q3.6) and Reach the queen
  cage lock square (Q3.7-Q3.8), pp. 41-43. One answer block, "Answers ·
  Phase three: follow at knight distance until the target cage is reached",
  follows with the three part headings repeated and A3.1-A3.8 (pp. 43-45).
  A reader working part by part passes the later parts' questions before
  reaching the first part's answers. In the bookmarks, all six part entries,
  three for the questions and three for the answers with the same titles,
  sit under Practice > Phase three > Questions; the second "Follow at knight
  distance" opens on A3.1 and A3.2 (p. 43). The count, the links in both
  directions and the answers themselves are correct.
- **How to reproduce:** Open the bookmarks Practice > Phase three >
  Questions: "Follow at knight distance" appears twice. Choose the second; the
  window shows the answers. Or page through pp. 41-45.
- **Context:** The rule entered the requirements with `43521b5d` on
  4 December, which gave quarter-board phase one per-part answers "as in
  half-board phase two". The Knight Follow phase-three parts already existed
  then and kept their single answer block, and the rule's examples name only
  the two KRK books. No recorded decision makes an exception for Knight
  Follow.
- **Smallest fix:** in the HTML practice for phase three, let the three part
  headings take the place of "Questions" and move each part's answers, with
  its heading repeated, directly after its questions: Q3.1-Q3.3 then
  A3.1-A3.3, Q3.4-Q3.6 then A3.4-A3.6, Q3.7-Q3.8 then A3.7-A3.8. Reprint on
  Windows, rerun the build checks for bookmark titles and links, and record
  the new SHA-256. The blocks move without any wording change, so neither
  formal text nor the frozen method text is touched. The alternative is to
  record that Knight Follow keeps one answer block per phase and leave the
  book as it is.

### KF-2 The plum lock ring is drawn on some boards, not others

- **Where:** not ringed: p. 16 (3.Qg5, lock g5), the first 3.4 board on
  p. 21 (Qb5, lock b5) and A2.3 on p. 41 (Qg5). Ringed: p. 18 (b4), p. 33
  (d2), A3.7 and A3.8 on p. 45.
- **Found by:** the reader, as a question. **Verification:** confirmed by the
  verifier; reproduced by the coordinator on p. 21 against p. 18.
- **Visible symptom:** p. 22 sends the reader to both examples: "In the 3.4
  Follow example, Qb5 locks the cage around a8. In the 3.1 Corner finish
  example, Qb4 locks the cage around a1." On p. 18 the Qb4 lock is ringed in
  plum; on p. 21 the Qb5 lock is not. The legend on p. 3 says that a plum
  ring marks a queen cage lock square, and requirement line 47 asks for each
  marker to be used consistently. No square is ringed wrongly, and the
  captions name the locks.
- **How to reproduce:** compare the first board on p. 21 with the board on
  p. 18.
- **Smallest fix:** none for release. Later, add the plum ring on g5 (p. 16),
  b5 (p. 21) and g5 in A2.3 (p. 41). Diagram markers only.

### Smaller points, left alone

- The links "table of finishing squares" on pp. 17 and 24 land on its
  definition at the foot of p. 5; the table follows at the top of p. 6 and
  has no anchor of its own. In a continuously scrolling viewer the table
  shows in the same window. Optionally give the table its own anchor.
- The box heading "How it works · Why does the queen always reach a lock
  square?" ends p. 22; its paragraph is on p. 23.
- The contents link to phase zero opens with the last line of the (*)
  paragraph above the heading.
- Outside the PDF: the Knight Follow book notes still describe an earlier
  15-move teaching game; the book prints a 12-move game from the same start.

### Questions the readers raised

None shows a defect. The verifier's outcome follows each question.

- **p. 15.** Is "This preparation takes at most three queen moves" a result
  of the computer check? *Open for Daniel:* confirming it needs data; the
  claim is taken as correct.
- **pp. 12 and 15.** "White plays 1.Qc8+" and "play 1.Qb3" each name one of
  several moves the rules allow; should they say "for example"? *No defect:*
  the rules quoted just above give the choice, and the p. 15 captions name
  alternatives. Optional wording. The reader's lists of other permitted moves
  come from reading the boards and were not checked.
- **pp. 36-47.** Seven of the 18 practice positions repeat lesson boards
  whose captions give the answer. *No defect:* a design choice; no
  requirement forbids it.
- **pp. 37-45.** The answers are open in print under ▼ markers. *No defect:*
  lines 51 and 56 ask for exactly this.
- **pp. 28-30.** Should the playing instructions repeat the general
  procedure? *No defect:* line 33 and the README have the chapter open with
  the first phase; the procedure is on p. 5, where line 35 puts it.
- **p. 5.** After a restart from the tip "If you miss a step", the fifty-move
  count is no longer fresh. *No defect:* the fifty-move result is stated for
  a fresh count (pp. 6, 50), and p. 50 says every legal start ends in
  checkmate.
- **pp. 1 and 6 against pp. 4 and 50.** "every starting position the method
  covers" and "all 144,508 legal starting positions" name the same set
  (p. 50). *No defect.*

### What was checked

- **Page flow.** All 51 pages in order, 31 of them at full size. Boards stay
  with their captions; where a rule quote ends a page, its boards open the
  next page under a heading or caption with the same rule name (pp. 10-11,
  12-13, 17-18, 20-21, 26-27). Background boxes on 14 pages run past the page
  edge, but no content is cut. The 150-dpi view of the crowded page 25 (the
  4.1 quote with three boards in a row) shows a clean outer edge and bottom.
- **Entry points.** Contents to phase four (p. 24) and to the complete game
  (p. 31), Q4.3 to A4.3 and back, Q3.1 to A3.1 and back: the heading or label
  is in view each time. All 78 bookmarks open with their heading in view and
  all 36 question and answer links resolve. The 89 rule links in the lessons
  go to lesson or example anchors; the 12 game captions and 18 answer labels
  go to the playing instructions; no link reaches a wrong rule.
- **PGN.** The 12-move game on p. 35 copies whole from all four extractions:
  tags with FEN and SetUp, the score from "1. Qh1" to "12. Qb2#" with all 12
  rule comments, the result, ASCII only.
- **Practice.** Q0.1, Q1.1-Q1.3, Q2.1-Q2.3, Q3.1-Q3.8 in three parts and
  Q4.1-Q4.3. Labels, solution lines, arrows and boards agree; Q0.1 and Q3.7
  state the stage where it decides the move. The layout of the phase-three
  parts is KF-1.
- **Coverage.** See the table under [Coverage tables](#coverage-tables).
  1.3 Go to a corner and 4.2 Approach along a rank or file have no question
  but appear on lesson boards and in the game. The hatching on the mated king
  is present on every final-mate board (pp. 4, 7, 8, 25, 34); the coordinator
  saw it on p. 34 at 300 dpi.

## All three books

- The cover footer with the copyright and licence line ends 3.8 mm
  (quarter-board and Knight Follow) and 4.9 mm (half-board) above the bottom
  edge. A printer with a wider unprintable margin could cut it; each book
  repeats the licence near its end (pp. 74, 69 and 50).
- All fonts are embedded (7, 6 and 6 fonts). `qpdf --check` reports only
  that the cross-reference stream lacks its own entry, which it calls a
  common error that most applications handle correctly.

## Coverage tables

Each checker built its book's table from the bookmarks and the text layer,
and its verifier checked every empty cell against the book requirements.
Page numbers are PDF pages; game moves are White move numbers. An
empty cell is a finding only where a requirement expects the element; none
does. Line 51 organises practice by phase, not by rule, and no requirement
asks a complete game to use every rule.

### KRK half-board

| # | Formal item (number and exact name, as in The playing instructions) | Quoted in full: phase block / lesson / playing instructions / appendix | Explained (pp.) | Illustrated with a board (pp., lessons) | Used in a complete game | Practised |
|---|---|---|---|---|---|---|
| P0 | Phase zero: rare corner start | p6 / – / p45 / – | 6–9 | 7–9 | – (complete games do not start in a corner; not required) | Q0.1, Q0.2 |
| 1 | 0.1 Kings sharing a file | p6 / p6 / p45 / – | 6–8 | 7, 8 | – | Q0.1 |
| 2 | 0.1(1) Prepare rook waiting move | p6 / p6 / p45 / – | 7 | 7 | – | Q0.1 (A0.1 label) |
| 3 | 0.1(2) Rook waiting move | p6 / p6 / p45 / – | 7; edge case 7–8 | 7, 8 | – | Q0.1 (solution line) |
| 4 | 0.1(3) Rank mate | p6 / p6 / p45 / – | 7 | 7 | – | Q0.1 (solution line) |
| 5 | 0.2 Kings sharing a rank | p6 / p8 / p45 / – | 8–9 | 8, 9 | – | Q0.2 |
| 6 | 0.2(1) Prepare rook waiting move | p6 / p8 / p45 / – | 8 | 8 | – | Q0.2 (A0.2 label) |
| 7 | 0.2(2) Rook waiting move | p6 / p8 / p45 / – | 8; edge case 9 | 8, 9 | – | Q0.2 (solution line) |
| 8 | 0.2(3) File mate | p6 / p8 / p45 / – | 8 | 8 | – | Q0.2 (solution line) |
| P1 | Phase one: build a half cage | p10 / – / p45 / – | 10–13 | 11–13 | rank and file games moves 1–4; longest defences 1–2 | Q1.1–Q1.6 |
| 9 | 1.1 Half cage now | p10 / p10 / p45 / – | 10–11, 13 | 11, 12, 13 | rank 4.Ra4; file 4.Rd1; longest 2.Rc2 / 2.Rb3 | Q1.1, Q1.2, Q1.6 |
| 10 | 1.2 Reach the edge | p10 / p11 / p45 / – | 11 | 11 | rank 1.Rc1; file 1.Ra3; longest 1.Rc8 / 1.Rh3 | Q1.3 |
| 11 | 1.3 Go to a corner | p10 / p12 / p45 / – | 12 | 12 | rank 2.Ra1; file 2.Ra1 | Q1.4 |
| 12 | 1.4 Go to another corner | p10 / p12 / p45 / – | 12–13 | 13 | rank 3.Ra8; file 3.Rh1 | Q1.5 |
| P2 | Phase two: shrink the half cage and mate | p14–15 / – / p46–47 / rules on p70, p71 | 15–44 | 15–44 | rank and file games 5–19; longest defences 3–37 | Q2.1–Q2.20 |
| 13 | Select rank or file | p14 / p15 / p46 / – | 15–16 (box "Why keep the same direction?" p16) | 15, 16 | stated after 4…Kb6 (p48) and 4…Kf2 (p54) | – (gives no move; no exercise required) |
| 14 | 2.R1 Tighten the rank cage | p14 / p17 / p46 / p70 | 17 | 17, 28 | rank 12.Ra7; longest 10, 15, 20, 25, 30 | Q2.1 |
| 15 | 2.R2 Tightening square attacked | p14 / p17 / p46 / p70 | 17–18 | 18 | rank 5.Rh4; longest 8, 12, 17, 22, 27 | Q2.3 |
| 16 | 2.R3 Evade rook | p14 / p18 / p46 / p70 | 18–19, 30 | 18, 19 | rank 15.Rh7; longest 3, 32 | Q2.8 |
| 17 | 2.R4 Check in king opposition | p14 / p19 / p46 / p70 | 19–21, 27, 29 | 3, 19, 20, 21, 27, 29 | rank 8.Rh6+, 19.Rg8#; longest 37.Rg8# | Q2.2, Q2.10 |
| 18 | 2.R5 Check with mate trap | p14 / p21 / p46 / p70 | 21–25 | 3, 21, 23, 24 | rank 6.Rh5+ | Q2.5, Q2.7 |
| 19 | Trap mate in rank play (2.R5) | linked from 2.R5 on p14 / p22 / p47 / p70 | 22–23 | 22, 23 | rank variation 6…Ka4 (caption p49, PGN p53) | Q2.6 |
| 20 | 2.R5(1) Rook waiting move | – / p22 / p47 / p70 | 22–23 | 22, 23 | rank variation 7.Rg5 | Q2.6 (A2.6 label) |
| 21 | 2.R5(2) File mate | – / p22 / p47 / p70 | 22 | 22 | rank variation 8.Ra5# | Q2.6 (solution line) |
| 22 | 2.R6 King approach | p14 / p25 / p46 / p70 | 25–29 | 16, 22, 24, 26–29 | rank 7, 9, 11, 13, 14, 16, 18; longest 4–7, 11, 14, 16, 18, 21, 24, 26, 28, 31, 34–36 | Q2.4 |
| 23 | 2.R7 Rook waiting move (both forms) | p14 / p29 / p46 / p70 | 29–30 | 30 ("To the far edge", "One square inward") | rank 10.Ra6, 17.Rg7; longest 9, 13, 19, 23, 29, 33 | Q2.9 |
| 24 | 2.F1 Tighten the file cage | p14 / p31 / p46 / p71 | 31 | 16, 31, 42 | file 12.Rg1; longest 10, 15, 20, 25, 30 | Q2.11 |
| 25 | 2.F2 Tightening square attacked | p14 / p31 / p47 / p71 | 31–32 | 32 | file 5.Rd8; longest 8, 12, 17, 22, 27 | Q2.15 |
| 26 | 2.F3 Evade rook | p15 / p32 / p47 / p71 | 32–33, 44 | 32, 33 | file 15.Rg8; longest 3, 32 | Q2.13 |
| 27 | 2.F4 Check in king opposition | p15 / p33 / p47 / p71 | 33–35, 41, 43 | 33, 34, 35, 41, 43 | file 8.Rf8+, 19.Rh7#; longest 37.Rh7# | Q2.14, Q2.16 |
| 28 | 2.F5 Check with mate trap | p15 / p35 / p47 / p71 | 35–39 | 35, 37, 38 | file 6.Re8+ | Q2.18, Q2.20 |
| 29 | Trap mate in file play (2.F5) | linked from 2.F5 on p15 / p36 / p47 / p71 | 36–37 | 36, 37 | file variation 6…Kd1 (caption p55, PGN p59) | Q2.19 |
| 30 | 2.F5(1) Rook waiting move | – / p36 / p47 / p71 | 36–37 | 36, 37 | file variation 7.Re7 | Q2.19 (A2.19 label) |
| 31 | 2.F5(2) Rank mate | – / p36 / p47 / p71 | 36 | 36 | file variation 8.Re1# | Q2.19 (solution line) |
| 32 | 2.F6 King approach | p15 / p39 / p47 / p71 | 39–43 | 36, 38, 40–43 | file 7, 9, 11, 13, 14, 16, 18; longest 4–7, 11, 14, 16, 18, 21, 24, 26, 28, 31, 34–36 | Q2.12 |
| 33 | 2.F7 Rook waiting move (both forms) | p15 / p43 / p47 / p71 | 43–44 | 44 ("To the far edge", "One square inward") | file 10.Rf1, 17.Rg7; longest 9, 13, 19, 23, 29, 33 | Q2.17 |

### KRK quarter-board

PI = The playing instructions; "main" = the complete game (rank finish,
pp. 43-48); "reflected" = the reflected game (file finish, pp. 49-54); "LD" =
the longest defence (pp. 67-68).

| Rule or step | Phase block | Lesson quote | PI | Explained | Boards | Game moves | Practice |
|---|---|---|---|---|---|---|---|
| **Phase one** (title and full block) | p6 | lessons p6–14 | p38 | — | — | — | Q/A p55–58 |
| 1.1 Rare corner start | p6 | p6 | p38 | p6–11, p13 | p8–11, p13 | — | Q1.1, Q1.2 |
| Rare corner start mate (A: kings share a file; B: kings share a rank) | — | p7 | p41–42 | p6–7 (both orientations, forced-reply note), before the first example on p8 | see steps | — | see steps |
| A(1) Prepare rook waiting move | — | p7 y73.5 | p42 y63 | p8–9 captions | p8 ×2, p9 (2.1.A) | — | Q1.2 |
| A(2) Rook waiting move | — | p7 y107.3 | p42 | p8–9 captions | p8 ×2, p9 | — | A1.2 line |
| A(3) Rank mate | — | p7 y156.8 | p42 | p8–9 captions | p8 ×2, p9 | — | A1.2 line |
| A Otherwise: 1. Rank mate | — | p7 y201 | p42 y204 | p9 caption | p9 | — | Q1.1 |
| B(1) Prepare rook waiting move | — | p7 y271.5 | p42 | p9–11, p13 captions | p9, p10, p11 (2.1.B), p13 | — | — |
| B(2) Rook waiting move | — | p7 y305.3 | p42 | p9–11 captions | p9, p10, p11, p13 line | — | — |
| B(3) File mate | — | p7 y354.8 | p42 | p9–11 captions | p9, p10, p11, p13 line | — | — |
| B Otherwise: 1. File mate | — | p7 y399 | p42 | p11 caption | p11 | — | — |
| 1.2 Connect with a valid quarter cage | p6 | p11 | p38 | p11–12, p14 box | p12 ×2, p14 | — | Q1.3 |
| 1.3 Connect | p6 | p12 | p38 | p12–13 | p12 ×2, p13 | main 1, reflected 1, LD 2 | — |
| 1.4 Prepare the connection | p6 | p12 | p38 | p13 | p13 ×2, p67 | LD 1 | Q1.4, Q1.5 |
| **Phase two** | p15 | lessons p15–17 | p38 | — | — | — | Q/A p58–60 |
| 2.1 Rare corner start | p15 | p15 | p38 | p15 (box; paragraph links to p9, p11) | p9, p11 | — | — |
| 2.2 Build a valid quarter cage | p15 | p15 | p38 | p15–16 | p16 ×3 | main 3, reflected 3, LD 3 | Q2.1 |
| 2.3 Step the rook off the shared line (and its Note) | p15 | p16 (Note p17) | p38 | p17 | p17 ×3 | main 2, reflected 2 | Q2.2, Q2.3 |
| **Phase three** | p18 (after the Tip) | lessons p19–25 | p39 | — | — | — | Q/A p60–63 |
| Shrink-target instruction | p18 | p19 (just before 3.2), p21 (just before 3.3) | p39 | p19, p21 | — | — | — |
| 3.1 Shrink (and its Note) | p18 | p19 | p39 | p19, p23 | p19 ×2, p23 | main 8 (and side line at 5), reflected 8 (and side line at 5), LD 5, 11, 17, 23, 29, 32 | Q3.1 |
| 3.2 Shrink with king and rook | p18 | p19 | p39 | p20–21 (and To remember) | see steps | see steps | see steps |
| 3.2(1) King to shrink target | — | p19 y648.8 | p39 y279 | p20 | p20, p21, p24 | main 5, 11; reflected 5, 11; LD 8, 14, 20, 26 | Q3.2 |
| 3.2(2) Shrink with rook | — | p19 y669 | p39 y299.3 | p20–21 | p20 (3 result boards), p21 | main 6, 12; reflected 6, 12; LD 9, 15, 21, 27 | Q3.3 |
| 3.3 Approach | p18 | p21 | p39 | p21–22 | p22 | main 9, reflected 9, LD 6, 12, 18, 24, 30 | Q3.4 |
| 3.4 King waiting move | p18 | p22 | p39 | p22–24 (breaking opposition p23 before moving into opposition p24) | p23 ×3, p24 ×2 | main 4, 7, 10; reflected 4, 7, 10; LD 4, 7, 10, 13, 16, 19, 22, 25, 28, 31 | Q3.5, Q3.6, Q3.7 |
| **Phase four** | p26 | lessons p27–33 | p39–41 | — | — | — | Q/A p64–65 |
| 4.R1 Approach or reach the rook cage lock square | p26 | p28 | p40 | p28 | p28 | main 14, 16 | — |
| 4.R2 Build the target cage | p26 | p28 | p40 | p28 | p28 | main 18; LD 34 | — |
| 4.R3 King backward step to force shrinking | p26 | p29 | p40 | p29 | p29 | main 13 | Q4.1 |
| 4.R4 Approach the king cage lock square | p26 | p29 | p40 | p29–30 (along the rank, diagonally, then onto the rook's rank) | p30 ×3 | main 15, 17; LD 33 | Q4.2 |
| 4.F1 Approach or reach the rook cage lock square | p26 | p31 | p40 | p31 | p31 | reflected 14, 16 | — |
| 4.F2 Build the target cage | p26 | p31 | p40 | p31 | p31 | reflected 18 | — |
| 4.F3 King backward step to force shrinking | p26 | p32 | p40 | p32 | p32 | reflected 13 | Q4.3 |
| 4.F4 Approach the king cage lock square | p26 | p32 | p41 | p32–33 (mirrors 4.R4) | p33 ×3 | reflected 15, 17 | — |
| **Phase five** | p34 | lessons p34–37 | p41 | — | — | — | Q/A p66 |
| 5.R1 Mate | p34 | p35 | p41 | p35 | p35 ×2 | — | — |
| 5.R2 Wait and mate: (1) Rook waiting move, (2) Rank mate | p34 | p35 (steps y370.5, y408.8) | p41 (y381.8, y420) | p35–36 | (1) p35; (2) p36 | main 19, 20; LD 35, 36 | Q5.1 (step 1) |
| 5.F1 Mate | p34 | p36 | p41 | p36 | p36 ×2 | — | Q5.2 |
| 5.F2 Wait and mate: (1) Rook waiting move, (2) File mate | p34 | p37 (steps y50.3, y87.8) | p41 (y567.8, y606) | p37 | (1) p37; (2) p37 | reflected 19, 20 | — |

### KQK Knight Follow

The book has no appendix; "n/a" stands for it.

| Phase / rule (number and exact name as in The playing instructions) | Quoted in full: phase block · lesson · playing instructions · appendix | Explained (pages) | Illustrated with a board (pages) | Used in the complete game | Practised |
|---|---|---|---|---|---|
| Phase zero: corner mate (entry, exit) | 7 · - · 28 · n/a | 7 | 7, 8 (overview 4) | not reached | Q0.1 |
| 0.1 Corner mate | 7 · 7 · 28 · n/a | 7 (text, How it works), 10 (How it works) | 7 (Qb7#), 8 (Qb2#), 4 | - | Q0.1 |
| Phase one: build a valid quarter cage | 9 · - · 28 · n/a | 9 | via rules | moves 1-2 | Q1.1-Q1.3 |
| 1.1 Build a valid quarter cage | 9 · 9 · 28 · n/a | 9-10 (Which squares make the cage?, six-square trap), 10-11 | 10 (2 boards), 11 (Qd7), 12 (2.Qc2+), 13 (3.Qa7) | 2.Qh2 | Q1.1 |
| 1.2 Reach the edge | 9 · 11 · 28 · n/a | 11, 12 (Did Black's reply complete the cage?) | 11 (1.Qe1), 12 (replies after 1.Qc8+) | - | Q1.2 |
| 1.3 Go to a corner | 9 · 12 · 28 · n/a | 12 | 13 (2.Qa1) | 1.Qh1 | - (no question) |
| 1.4 Go to another corner | 9 · 13 · 28 · n/a | 13 | 13 (1.Qh1 or 1.Qa8) | - | Q1.3 |
| Note: 1.3 and 1.4 at most once | 9 · 13 · 28 · n/a | 12-13 | 13 | moves 1-2 | A1.3 text |
| Phase two: establish knight distance | 14 · - · 28-29 · n/a | 14 | via rules | move 3 | Q2.1-Q2.3 |
| 2.1 Move to knight distance | 14 · 14 · 29 · n/a | 14, 16 (To remember) | 12 (2.Qc4), 15 (Qb3 or Qc2), 16 (3.Qg5) | 3.Qf2 | Q2.1 |
| 2.2 Move to an adjacent rank or file | 14 · 15 · 29 · n/a | 15, 16 (To remember) | 15 (2 boards) | - | Q2.2, Q2.3 |
| Phase 2 exit straight to phase four | 14 · - · 28 · n/a | 14 | 16 (3.Qg5 locks h8, "go straight to phase 4") | - | - |
| Phase three: follow at knight distance until the target cage is reached | 17 · - · 29 · n/a | 17, 22 (Reach the target cage) | via rules | moves 4-8 | Q3.1-Q3.8 |
| 3.1 Corner finish | 17 · 17 · 29 · n/a | 17 | 18 (Qb4, See the square left open) | - | Q3.7 |
| Note between 3.1 and 3.2 | 17 · 17 · 29 · n/a | 17-18 | 18 | - | A3.7 |
| 3.2 Invert from edge rank | 17 · 18 · 29 · n/a | 18, 20 (To remember) | 18 (Qd3, Qb5) | 5.Qe3 | Q3.4 |
| 3.3 Invert from edge file | 17 · 19 · 29 · n/a | 19, 19-20 (How it works) | 19 (Qc4, plus 4 How it works boards 19-20) | - | Q3.5, Q3.6 |
| 3.4 Follow | 17 · 20 · 29 · n/a | 20, 21 (How it works), 22 (To remember) | 4, 21 (3 boards), 22 (Qa4) | 4.Qe1, 7.Qd4, 8.Qd2 | Q3.1, Q3.2, Q3.8 |
| Target-cage check right after the Follow move (in 3.4) | 17 · 20 · 29 · n/a | 20, 22 | 21 (Qb5 locks), 33 | 8.Qd2 (caption and PGN comment) | Q3.8 |
| 3.5 Keep the queen in place | 17 · 22 · 29 · n/a | 22 | 22 (Kd2), 49 | 6.Kf2 | Q3.3 |
| Phase four: mate | 24 · - · 30 · n/a | 24 (Find the three finishing squares), 25 | 25 (2 boards) | moves 9-12 | Q4.1-Q4.3 |
| 4.1 Mate | 24 · 25 · 30 · n/a | 24-25 | 25 (3 boards) | 12.Qb2# | Q4.3 |
| 4.2 Approach along a rank or file | 24 · 26 · 30 · n/a | 25, 26 | 26 (Kc5, Kd6) | 10.Kd3, 11.Kc3 | - (no question) |
| 4.3 Walk around the queen | 24 · 26 · 30 · n/a | 25, 27 | 27 (Ke7; 1.Kb4 … 4.Qb7#) | - | Q4.1 |
| 4.4 Approach diagonally | 24 · 27 · 30 · n/a | 25, 27 | 27 (Kd3, Kc4) | 9.Ke3 | Q4.2 |
| Shared continuation after the phase 4 king moves | 24 · 27 · 30 · n/a | 24 | 27 | moves 9-12 | A4.1, A4.2 |
| Finishing-square table (8 rows) | definitions 5-6, as a real table | 14, 17, 24 | plum rings 18, 25-27, 33 | 9.Ke3 (ring on c3) | A3.7, A4.1-A4.3 |
| 31-move PGN linked at the maximum | n/a | 4, 50 | linked at both places (p4, p50) | - | - |

## How the check was done

**Groundwork by the coordinator**, on the export, before the agents
started, with PDF inspection tools only and no chess computation:

- SHA-256, page size, page count and bookmark count of each PDF, as in the
  table above; `qpdf --check` and the font list.
- A 100-dpi image of every page and contact sheets of all pages.
- The text layer of every page from four extractors: `pdftotext -layout`,
  `pdftotext -raw`, MuPDF and macOS PDFKit, which is the text Preview copies.
- Tables of every bookmark, internal link, web link and question or answer
  label, each with the first lines a viewer shows at the destination (a
  window 400 pt high at page width) and any line cut at the window's top; and
  every printed PGN cut from each extraction with page breaks and any
  non-ASCII character marked.

**Agents.** Nine agents in one workflow, three per book, in method order:

1. a *checker* for Codex's three reader tasks and Claude Code's points 3 and
   4, with the PDF, the groundwork, the book requirements and the book notes;
2. a *reader* for point 5, with a folder holding only the book PDF and what
   was derived from it (page images, text layer, bookmarks, links), no
   repository, requirements, notes, project instructions or web;
3. a *verifier* who reproduced each finding, question and reader judgment
   from the PDF and tried to refute it.

All nine used the agent type without project instructions and finished
without error, together about 2.28 million tokens and 586 tool calls in
44 minutes. The readers' tool logs show nothing opened outside their
folders; twice the harness itself saved a long command output to its own
results file, which the reader did not open. The checkers and verifiers
opened no book HTML or other repository file, treated their sessions as
read-only and wrote no files, so they judged page flow and viewer windows
from the 100-dpi images, the text layer and line positions. The Knight
Follow reader made six 200-dpi board crops in its own folder.

**Coordinator renders and reproduction.** The coordinator then made the
images the agents had not: the 150-dpi crowded pages (half-board p. 65,
quarter-board p. 9, Knight Follow p. 25); twelve viewer windows, in each book
contents to a phase, contents to a complete game, and a question to its
answer and back; the windows of the two "Follow at knight distance"
bookmarks; and 300-dpi views for QB-1, KF-2, the hatching on Knight Follow
p. 34 and the A2.3 board. All agree with the agents' results. Before the
verdicts the coordinator reproduced HB-1, QB-1, KF-1 and KF-2 from the PDFs,
looked up the history of HB-1 and KF-1 in git, and ran the drawing-order
scan for hidden arrowheads over all three PDFs, since QB-1 had been checked
in one book only.

**No computation.** No controller, graph, python-chess, engine, new
implementation or enumeration was used; no game was replayed in software and
no PGN was loaded into a chess program. The readers followed the printed
games and answered the practice questions by reading the boards against the
printed rules, as a reader does. A reader and a verifier each noted an
unplanned mental sum of the half-board p. 9 group counts; neither used it.

### Limits

- The readers' practice attempts were not all blind: each read part of the
  text layer, answers included, before the questions (half-board Q0.1-Q2.1,
  quarter-board Q1.1-Q1.2, Knight Follow all 18). Their matches show that
  answers, boards and rules agree, not that a first-time learner finds every
  answer.
- The three readers are model readers taking a stated point of view, not
  players.
- Viewer windows were rendered at page width and 400 pt high, like a viewer
  at fit width; other viewers and zoom levels show more or less above a
  destination. All tools ran on macOS; no Windows viewer was opened.
- Copying was checked on the text layer from four extractors; the PGNs were
  not pasted into a chess program, which the no-computation rule excludes.
- The Windows build checks (dates, page sizes, bookmark titles, link
  destinations, formal quotations, page text against the previous editions)
  carry forward and were not rerun. No web link was opened.

## Unresolved release checks

1. **Daniel decided KF-1 and HB-1 on 7 December: both corrected.** KF-1:
   `5525788c` follows each Knight Follow phase-three part's questions with
   its own answers. With it, Daniel set new practice headings for all three
   books: **Questions** and **Answers** in a phase without parts,
   **Questions · part** and **Answers · part** in a phase with parts, both
   bookmarked; the Knight Follow chase tip is shortened. HB-1: the file game
   now mirrors the rank game's stages (Win the e-file, the f-file and the
   g-file, each ending on its "file is won" board). All three books changed,
   so all three need the Windows reprint, the build checks and new SHA-256
   values. The optional points remain Daniel's to decide.
2. **After the tag, open each book's nine web links.** Seven point at
   `blob/1.0.0`: the method's playing instructions, the paper, and the
   longest-games record (half-board and quarter-board) or the book PGN and
   the annotated 31-move PGN (Knight Follow); the other two are the licence
   and a mail address. Every `blob/1.0.0` target exists at `2bc1bd76`, and
   each method document has its "Playing instructions" heading for the
   `#playing-instructions` anchor.
