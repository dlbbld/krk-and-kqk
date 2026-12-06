# KRK quarter-board method book: structure against the method-book requirements

Review by Claude Code, 4 December 2026.

Reviewed: [the KRK quarter-board method book](../../docs/methods/book/krk-quarter-board-method-book.html)
at commit `4ec9ad977d673aea13e286eb3004e23acba3dab0` on `codex/post-0.8.0`. The yardstick is
[the method-book requirements](../../decisions/development/method-books/method-book-requirements.md), the
[book maintenance brief](../../decisions/development/method-books/README.md) and the method-book decisions of
2 to 4 December in the [project decision log](../../decisions/development/project-decisions.md),
all at the same commit. Line numbers below refer to the book's HTML at that commit.

Daniel asked for the structure only: the method instructions given one to one, the rule links
under the diagrams and the order the requirements set out. Moves, arrows and counts were not
reviewed again. This is a development review by assistants that know the project. It is not one
of the two independent AI reviews of the publication gate.

## Answer

The proposed structure is in place.

- **The method instructions are given one to one.** All 86 quoted passages match the
  [formal instructions](../../docs/methods/krk-quarter-board-method.md) word for word. This covers
  the complete definitions, the (*) paragraph, both copies of *How this is organized* with its tip,
  the five phase openings, every rule quoted in the lessons, the rare corner start mate under 1.1
  and the whole of *The playing instructions*. The lists are kept: manoeuvre steps as numbered
  lists and the 4.R4 and 4.F4 choices as bullets.
- **Each phase opens with its complete formal text.** Each of the five phase headings is followed
  directly by its complete formal phase as one block, in source order and before any
  explanation or board. That block includes the entry and exit states, the phase 3 and
  phase 4 preliminary directions, both orientations, the manoeuvre steps, the continuations and
  the notes. The lessons then quote each rule again and illustrate it. Lessons 3.2 and 3.3 begin
  with the instruction to find the king shrink targets.
- **Every diagram of a White method move begins with its linked rule.** In the five phase
  chapters, 61 captions begin with the linked rule or step number and its exact name. Each links
  to the quotation in the lesson where the move is taught, as required since `4ec9ad97`. The
  second board of the 1.4 example links to the lesson for 1.3 Connect. All 42 diagrams in the
  three games link to the same rule or step in *The playing instructions*. The 17 boards that
  show Black's reply or the resulting position have descriptive captions. No link points to a
  missing target, and no id is used twice.

The deviations below are smaller. Three are medium: a missing marking explanation, mate examples
without the mate, and king moves whose captions do not say why the rook cannot shrink. One open
question concerns the one-to-one principle itself (D1).

## How it was checked

1. **Formal text.** [quarter_book_verbatim_check.py](quarter_book_verbatim_check.py) was written for
   this review from the requirements, not from `tools/sync_quarter_book.py`. It reads the source
   Markdown and compares its words with the visible text of every formal block in the book, group
   by group. It also lists every link and list inside those blocks. Result: all passages verbatim.
   The project's `tools/sync_quarter_book.py --check` agrees.
2. **Captions.** [quarter_book_caption_table.py](quarter_book_caption_table.py) lists all 167 boards
   with chapter, lesson heading, arrows, caption heading and link target. It also checks every
   internal link and id. The project checker `tools/checks/krk_quarter_book_html_check.py`, run
   against the current program graph (runtime source identity `443117dacc17f82e`), reports 0
   differences. Its 761 checks include every linked caption label and target.
3. **Requirement review.** Six reviewers (Claude Opus 5.5) each took one area, working from frozen
   copies of the book and the requirements:
   - opening and outline;
   - alignment with the formal method;
   - captions;
   - lessons for phases 1–2;
   - lessons for phases 3–5;
   - the playing instructions, games, practice and closing chapter.

   Each reviewer's findings went to a separate verifier that tried to refute them. The reviewers
   made 72 claims and the verifiers added 11. The verifiers refuted 8 and narrowed 31. I
   re-checked every remaining finding against the HTML before listing it here.

## Findings

### Medium

1. **The darker and lighter orange arrows are not explained before first use.** Reading the
   diagrams says only "Orange arrows show White’s moves." (183). From the 1.2 lesson onwards
   (353), 46 boards draw the move played darker and the other permitted moves lighter. The
   distinction is first explained in the complete game (1061). Requirement: "Explain shading and
   markers where the reader first encounters them." Fix: add one sentence to 183, for example
   "When White has several permitted moves, the move played is drawn darker and the others
   lighter."
2. **Single-move mates show the arrow but not the mate.** The two 1.1 "Mate in one" boards (307
   Rd1#, 341 Ra4#), 5.R1 Mate (743 Rc1#), 5.F1 Mate (773 Ra3#) and the extra 5.F1 position in
   the reflected game (1178 Ra6#) show only White's arrow. None shows the mated king with its
   closed squares. The manoeuvre finishes do (284, 292, 302, 318, 326, 336, 757, 787), and so do
   the games (1104, 1177). Requirement: "In check and mate examples, show which squares are closed
   and which replies remain. Show the resulting mate on the board." Fix: add the mated position
   with its closed squares after each of these boards.
3. **King moves that prepare a shrink do not say why the rook cannot shrink.** The 3.2 captions
   do this, for example 499: "Rd4 would put Black on the rook’s file." The 3.3 board (526) and the
   four 3.4 boards (538, 539, 549, 550) explain the king's move and the attacked target, but not
   why 3.1 gives no move. At 526 (White Kc4, Rd3; Black Kf1) neither Re3 nor Rd2 is guarded by
   the king. At 538 (White Kc5, Rc4; Black Kd3) Rd4 would leave Black on the rook's file and Rc3
   is unguarded. Requirement: "When teaching how to start a shrink, check first whether the rook
   can do it directly. … If the king must prepare a shrink, explain what prevents the rook move in
   that position." Fix: add one clause to each of the five captions.

### Low

4. **A phase 3 rule is shown before phase 3.** In the 2.3 lesson, the board at 439 is captioned
   "3.1 Shrink" (Rb2), before the phase 3 heading (449) and its formal block. Decision of 4
   December: "The complete phase block, including its notes, precedes the first example." Fix: show
   the position after …Kc3 with a descriptive caption ending "go to Phase 3 · Reduce the quarter
   cage to one line". This is the only example of a later-phase rule that no decision provides
   for; the 2.1 boards under 1.1 are covered by the requirements.
5. **Two quoted passages lack the green margin line.** The key says "A green line in the margin
   marks a passage from the method instructions." (191). The definitions (155–176) and both copies
   of *How this is organized* with its tip (212–215, 797–800) are quoted verbatim but have no line.
6. **The rare corner start mate has more than one name.** In the playing instructions it is headed
   "Rare corner start mate for phases 1 and 2" (1011). The rule texts, the links and the source
   call it "rare corner start mate". The lessons also use "corner mate" (headings 295, 329;
   captions 300, 334; links 411) and "corner start mate" (1237). They also say "two-move shrink"
   for 3.2 Shrink with king and rook (515, 545, 1263). Requirements: "Use one name for a procedure
   in its heading, links and guide." and "Use the exact rule name wherever the book identifies a
   rule". In the lessons, the four links from 1.1 and 2.1 (224, 236, 398, 408) land on a prose
   paragraph (240) just above the manoeuvre, which has no heading of its own there.
7. **Diagrams do not always say what comes after Black's reply.** 363 (1.3 Connect) says "look for
   a guarded cage build" instead of naming Phase 2, which the rule's continuation names. 425 plays
   the *Rook waiting move* without saying that this is 5.R2 in Phase 5 · Mate. The phase 4
   captions stop at the move (616, 624, 632, 649–651, 668–701). The 4.R3 continuation appears
   only in the optional box at 633. Requirement: show "which rule or manoeuvre applies after Black
   replies".
8. **Rank and file examples in phase 4 are only partly mirrored.** 4.R2/4.F2 mirror across the
   a8–h1 diagonal. The second and third 4.R4/4.F4 boards mirror across a1–h8. 4.R1/4.F1, 4.R3/4.F3
   and the first 4.R4/4.F4 pair use different positions. The wording of mirrored pairs differs:
   651 explains why the king backward step does not apply, but its mirror 701 does not. The
   phase 5 captions also differ (743/773, 755/785). The file lesson opens "Read the same four
   rules with ranks and files exchanged" (661). Requirement: "Where rank and file examples
   correspond, mirror the board and the wording."
9. **Some boards break the book's own marker conventions.** The 1.3 board (363) draws three equal
   arrows. Its caption chooses Rd6 and the next board continues from it, whereas 353, 374, 375
   and 379 draw the chosen move darker. The reply boards 501 and 543 have no dark outlines,
   although the key (183) promises them on diagrams of Black's replies (756 and 786 have them).
   Board 482 shows Black's king moved from e3 to e2 with no notation and no mention of the reply.
   Requirement: "use each marker consistently within the book".
10. **Wording differs from the requirements in three places.** 469 says "Shrink the rectangle"
    (requirement: "call the action shrink the cage"). 375 says "go to Phase 2", and the end of the
    game (1129) says "the first phase, *Connect king and rook*" without a link; everywhere else
    the book writes "Phase 1 · Connect king and rook" (decision on phase names). The second stage
    of both games is titled "When the rook can shrink the cage and when the king must help"
    (1070, 1143), a topic rather than "what the player is trying to achieve".
11. **The chess-rules sentence comes after the definitions.** "This book assumes you know the rules
    of chess. You play White and move first." stands at 179, after the 27 definitions, without a
    heading. In print it opens the page of Reading the diagrams. The requirement lists it under
    Opening the book.
12. **"smaller" is not linked.** In 3.1, 4.R1 and 4.F1, "smaller valid quarter cage" uses the
    comparison defined in Quarter cage size, but no formal passage links it (requirement: "Link
    terms to their definitions at the point of use"). Only the lesson prose at 479 links the term.
13. **Why the method works ends without the required distinction.** After the chess overview, the
    section "Mate within fifty moves" (1347–1348) reports the computer check. No sentence says
    that the overview explains progress while the fifty-move bound rests on the exhaustive check.
14. **The sync check has a gap.** `tools/sync_quarter_book.py --check` verifies text, lists, source
    order, each phase block directly under its heading and the link targets inside quotations. It
    does not check that a lesson's examples follow its own quotation, so finding 4 passes it.

## Decisions for Daniel

- **D1. The reading rules of the formal method are paraphrased, not quoted.** The source section
  *How to follow the instructions* (method lines 92–135) and the Note convention (line 15) are not
  in the book, apart from the (*) paragraph. The playing instructions replace them with the book's
  own text (794–795), which the sync does not check. Two conventions are never explained:
  "Exit state:" appears ten times without the source's explanation that it adds no check for the
  player, and "Note:" passages are never said to lie outside the instructions. The requirements
  quote the definitions and the playing instructions; they do not say whether this section
  belongs to "the exact formal procedure". Should it be quoted one to one, for example at the
  start of *The playing instructions*?
- **D2. Longest defence heading.** The book's heading "A longest defense" (147, 1300) follows the
  source heading (method line 448). The requirements call it **The longest defence**. The book
  writes "defence" everywhere else (1061, 1306, 1344).
- **D3. Phase headings.** The book writes "Phase 1 · Connect king and rook". The source title is
  "Phase one: connect king and rook", and the quoted rules say "proceed to phase three". The book
  is consistent with itself; the phase-name decision does not say whether this form counts as
  the same wording.
- **D4. Lesson headings.** Phases 1–2 head each rule lesson with number and name ("1.2 Connect
  with a valid quarter cage"). Phase 3 uses the name alone ("Shrink"). Phases 4–5 group the rules
  by orientation ("When Black has one rank left"). The three 4.R4 and 4.F4 cases and the 3.4 cases
  have no headings of their own. Since the other two books are being adapted from this one, one
  scheme would help.
- **D5. Rule numbers in practice answers and PGN comments.** Both use the exact names without
  numbers ("Shrink", "{ Rank mate. }"). Some names are shared by several steps or rules: "Rook
  waiting move", "Rank mate" and "Mate". The requirements ask only for the exact name.
- **D6. Practice topic numbers.** Topic 1 is the rare corner start mate, so topics 2–6 carry the
  titles of phases 1–5 under different numbers ("4. Reduce the quarter cage to one line" is
  phase 3). The book may keep its own exercise numbering; the phase names next to other numbers
  can mislead.
- **D7. The rule-order sentence.** "Check the rules in order. Play the first rule that gives a move,
  then follow its continuation." appears once in the lessons (231). It stands after the link that
  sends a reader with connected pieces straight to Phase 2 (230). It could move into *How this is
  organized*.

## Suggestions beyond the requirements

- The *Tip · If you miss a step* box and the verification box close the playing instructions, as
  required. They have no heading, so in the outline they sit inside "Rare corner start mate for
  phases 1 and 2" (1011–1056).
- Under 1.1 the formal headings "A: kings sharing a file" and "B: kings sharing a rank" (246, 259)
  stand next to the example headings "A · Kings sharing a file" and "B · Kings sharing a rank"
  (276, 310). In an outline or PDF bookmarks they look like duplicates.
- *How this is organized* shares the Phase 1 chapter container (208), so in print Phase 1 does not
  start on a new page like the other phases.
- The rule headings in the phase 1–2 openings link to the lesson headings (#example-…). Those in
  phases 3–5 link to the quoted rules (#lesson-…). Both arrive at the right lesson.
- The first-reading skip link (239) stands before the manoeuvre text, so it skips the steps and the
  note as well as the examples.
- The reflected game adds a separate 5.F1 position (1178) that the rank game has no counterpart for.
- Question links lead into closed answer boxes; whether the browser opens them depends on the
  browser.
- The verification box does not say that the program represents the board (requirement in "The
  verification box for all three methods"), though the suggested Knight Follow text does not
  either.
- The phase 3 Note "When 3.1 applies, the rook moves at most two squares" (476) is quoted but never
  illustrated, and 497 does not show how the targets follow from the rook's square.

## Checked and not taken in

- The playing instructions link to the definitions at the front. The decision of 4 December puts
  the definitions there, so the chapter still counts as usable on its own.
- Phases 1, 2 and 4 have no separate goal sentence under the heading. The formal block's exit state
  gives the goal, and the requirement asks for no more.
- "Going to a phase means checking its entry condition" is explained at 794 in the playing
  instructions. The requirement does not ask for it in the lessons as well.
- The phase blocks do not conflict with "Give each rule, then explain or illustrate it before
  introducing the next rule": that sentence applies to the lessons that follow the block.
- The games identify their starting positions by the first board and the PGN.
- The order of the reflected game, practice and longest defence meets the requirement.
- The key's sentence "Tip gives practical advice." is present (186). A plain-text search misses it
  because "Tip" is bold.

## Not covered

The moves, arrows, rings and counts, apart from the project checker's run in step 2. The layout on
a notebook screen and in print preview, apart from the print CSS cited above. The half-board and
Knight Follow books, which are being adapted in the working tree and were not part of this review.

## Fixes, 4 December 2026

Daniel asked for all 14 findings to be fixed. Codex had already applied his decisions D1–D7
(`755c9ab0`), which also fixed the phase-name parts of finding 10. The remaining fixes were made
on top of that version:

1. Reading the diagrams explains the darker and lighter orange arrows.
2. The two 1.1 mates in one, 5.R1 and 5.F1 are each followed by a board of the resulting mate
   with its closed squares. The extra 5.F1 position in the reflected game points to the final
   position just before it, which is the same mate.
3. The 3.3 caption and the four 3.4 captions say why the rook cannot shrink.
4. The board after 2.3 Ra2+ …Kc3 now shows the position Black's reply leaves and sends the
   player to phase three.
5. The definitions and both copies of *How this is organized* have the green margin line.
6. The rare corner start mate has one name throughout. The guide heading is "Rare corner start
   mate", and 3.2 is called *3.2 Shrink with king and rook*. Under 1.1 the manoeuvre has its own
   heading, which the links from 1.1 and 2.1 now reach.
7. The 1.3 and 2.2 captions and the phase 4 examples name what follows Black's reply.
8. The 4.F1, 4.F2 and 4.F3 boards and the file lock board are a1–h8 reflections of the rank
   boards, with mirrored captions and the 4.R3 box mirrored for 4.F3. The phase 5 file captions
   mirror the rank captions.
9. The 1.3 board marks its chosen move. The phase 3 reply boards show their closed squares, and
   the board after Rd4 shows the position before Black's reply.
10. "Shrink the cage" replaces "shrink the rectangle", and the second stage of both games is
    titled "Shrink the cage with king and rook, then with the rook alone".
11. The chess-rules sentence stands in the opening, after the paragraph on the method
    instructions.
12. "smaller" in 3.1, 4.R1 and 4.F1 links to Quarter cage size, in all three views.
13. Why the method works ends by separating the chess overview from the exhaustive check.
14. `tools/sync_quarter_book.py` checks that each lesson or game example comes after the
    quotation its caption links to. Run against the book at `4ec9ad97`, it rejects the old 3.1
    example.

Checks after the fixes: `tools/sync_quarter_book.py --check` passes. The verbatim checker beside
this file finds all passages identical. The project checker reports 0 differences on 171 boards
(806 checks, graph `443117dacc17f82e`). All internal links resolve and no id is repeated. The
changed sections were inspected at 1366 × 768.

At Daniel's request, findings 11 and 13 were then fixed in the half-board and Knight Follow
books in the same way. Their chess-rules sentence now stands in the opening, and Why the method
works ends with the separating sentence. In Knight Follow it refers to "the argument", as that
chapter does. `tools/sync_method_book.py --check` and both book tests pass. The half-board and
Knight Follow checkers report 0 differences against fresh graph exports.
