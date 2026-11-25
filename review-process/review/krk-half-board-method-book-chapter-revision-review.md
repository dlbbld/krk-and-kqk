# The KRK Half-Board Method Book: review of the chapter revision

Request: the "Current review of the chapter revision" in the
[review requests](../feedback/krk-half-board-book-review-request-2026-11-20.md)
and the five questions in the
[editorial notes](../../docs/methods/illustrated/krk-half-board-method-book-notes.md).
Reviewed book: the standalone HTML at `6b0e0ae0ae0bc1d6a66ade61689f8be3c13cf6f7`,
104 boards in nine chapters; branch head at review time `c1aa1c73`. The
previous edition is `2f1e2247`, and my last edits are `ad4884ae`. The PDF is
frozen and was not reviewed.
Runtime source identity: `f22ca3c8c77ccf8d` (`krk_daniel --half build-id`, macOS).
Earlier method for the 47-move comparison: commit `e17384b0`, identity
`584796f78a4b951f`.
Reviewer: Claude, 2026-11-21; code-aware high-level review. It is not an
independent instruction-first review and does not count towards the two
independent AI reviews of the publication gate.

## Result

1. **The chapter order works.** A reader meets the idea, rank play, the
   starting decisions, the playing guide and then one game, in that order.
   The game is recognizably one game across its three stages, at desktop and
   at phone width.
2. **Every move and every new claim agrees with the program.** 64 boards with
   White arrows, 21 Black-reply claims, the four scores, the counts and the
   new statements about Black's defence: zero differences.
3. **The reworded rules say the same as before.** I compared the playing guide,
   the corner start and the file-play actions sentence by sentence with the
   edition I had walked through all 175,168 starts. Nothing was added, dropped
   or reordered. The playing method is unchanged, and I propose no change to it.
4. **A lone reader can play through an unfamiliar defence.** Six small reading
   points remain (C1 to C6). None blocks play. C1 is a wording decision for
   Daniel.

## What I checked

| Check | Result |
| --- | --- |
| Boards with White arrows against the program's complete permitted set (62 current method, 2 earlier method) | 64 of 64 agree |
| Blue arrows and "only reply" claims against the legal moves | 21 of 21 agree |
| Rank game, file game, 37-move and 47-move scores, move by move | all permitted; main-line replies are longest defences |
| Corner pattern as now worded, over all starts and all later positions | exactly the 56 corner starts; in all 56 Black has no move; the pattern never arises later |
| Guide walk (the book's guide as a procedure, all 175,168 starts) | 0 differences; see the note below |
| Wording of the guide, corner start, construction and file actions against `ad4884ae` | same conditions, same order |
| Practice and test answers (20), exercise results (25 and 18 moves) | agree |
| Internal links (all anchors), the link to the formal instructions | all resolve |
| Layout at 1040 px and 390 px: game, appendix, lesson pairs, exercise | reads board, then caption; nothing cut off |
| Repository test, `tools/doc_gates.py` | pass |

Note on the guide walk: the walk is a procedure I derived from the book's
words at `d6ff4d13`. It was not derived again. The rewording since then is
covered by the sentence comparison and by the enumeration of the corner
pattern.

The board checker had a table of sections that no longer fitted the book. It
is brought up to the chapter structure in this commit and now also checks the
claims listed under "New statements".

## The five questions

### 1. One game across three stages

Yes. The chapter heading stands once, with a rule under it. "Moves 1-5",
"Moves 6-11" and "Moves 12-13" are visibly subordinate, and each carries the
playing idea. A thin rule separates the stages, and each stage opens with a
sentence that continues the game ("Black can still run along the back
rank"; "After 11.Kf6"). The file game uses the same pattern one level
lower, under "A complete game on the files".

At 390 px the boards stand two abreast, each caption under its own board. The
board for move 5 and its light-bulb box stack: board, caption, box. The
reading order is never in doubt.

### 2. Entering play from a new position

The overview is correct: 50.1% start with a fence, 47.0% build with the first
move, 2.8% need preparation, 56 positions are corner starts.

The game's first paragraph says that Black is away from the corner and that
the rook's rank already separates the kings. That answers "why cage play at
once". It does not say why *rank* play. See C2.

### 3. The three replies to the approach

The four diagrams are right, and they show all five legal replies. After
...Kb6 the program plays only Kc4. The sentence "...Kb6 delays mate as long
as any reply" is true:

| Black's reply to Kd4 (from c6) | White moves still needed |
| --- | --- |
| ...Kb6 | 13 |
| ...Kd6 | 13 |
| ...Kd7 | 13 |
| ...Kc7 | 11 |
| ...Kb7 | 10 |

The separate example with the king on e4 works: the caption walks the L from
b6 to b4 to c4 and plays Kd4, which is the program's only move. See C3 for
where the three replies are first mentioned.

### 4. The mate trap in playing order

Yes. Check, Black's four replies, the retreat into the smaller cage, then
under its own heading the refusal, the waiting move and the mate. The
comparison lesson shows both rows correctly. Every caption claim holds: after
Rh6+ Ka5 White mates in two (Rg6 Ka4 Ra6#); after Kb5 and after Kc5 every
reply is answered by Rh7, as an opposition check, a mate-trap check or a plain
tightening, exactly as the captions say.

The lesson no longer gives the count of 10 against 14 moves for this
position. The saving is shown on the boards, and the 37 against 47 for whole
games remains. I do not miss the numbers.

### 5. The defence beside move five, and depth two

All of it holds.

| Black's reply to 5.Kd5 | White moves still needed | White's answer |
| --- | --- | --- |
| 5...Kd8 (game) | 8 | 6.Rh7 |
| 5...Kd7 | 8 | 6.Rh7+ |
| 5...Kb7 | 8 | 6.Kc5 |
| 5...Kc8 | 6 | |
| 5...Kb8 | 5 | |

5...Kd8 6.Rh7 Ke8 and 5...Kd7 6.Rh7+ Ke8 reach the same board with White
to move.

At depth two the reader gets 12.Kg6 Kg8 13.Rb8# from two ordinary rules: the
approach square (h8, across to h6, one file inward to g6) and the opposition
check. The new lesson "The approach square on the last two ranks" prepares
this with Ka8. The box beside the finish gives the comparison line
12.Rb8+ Kh7 13.Ra8 Kh6 14.Rh8#; every Black move in it is forced and it is
one move longer.

## New statements checked

- "Staying on rank 6 ... delays mate as long as any reply" (table above).
- "Black must turn back": after Kb6 against Ka8, ...Kb8 is the only move,
  and Rh8 is mate.
- The corner start: "In this pattern every escape is already covered." True
  in all 56 positions. The earlier wording made "no legal move" a condition;
  it is now a consequence, and the pattern still selects the same 56 starts.
- "This test applies only at the start" was dropped. Harmless: the pattern
  cannot arise in a later position of the method.
- Game, move 1 variation: 1...Kh5 2.Ra6 Kh4 3.Rh6#.
- File game, move 5 variation: 5...Kg4 6.Rg8+ Kh5 7.Kf4 reaches the main
  line.
- Both long scores begin 1.Rc8 Kb4 2.Rc2 Kb3; in the 47-move score Black
  crosses from c7 to h7 after 32.Kb4.
- File exercise: only 4...Ke2 leaves 18 more moves, and 5.Rd8 is the only
  permitted answer.

## Findings

### C1. "Traditional" (for Daniel)

The method of the 47-move game was "the earlier method" until this edition.
It is now "the traditional way" or "the traditional method" five times, and
the chapter is "The traditional and improved games". The 47-move score still
carries the Event header "earlier method", and the other score is labelled
"Current method", not "improved".

"Traditional" tells the reader that this is how the mate is usually taught,
and that the usual teaching needs up to 47 moves. What the project has
measured is its own earlier method. The notes still record that the question
of which earlier authors taught these ideas is open.

Smallest change, either way: keep "traditional" and change the score's Event
header to match, or return to "earlier" in the five places. If "traditional"
stays, one sentence saying what it stands for here would cover the claim.

### C2. The game does not say why it is rank play

Section "Moves 1-5". The reader has just learned to choose a direction from
the cages on the board. The paragraph says the rook's rank separates the
kings and stops there.

Smallest change: add "No file separates them, so this is rank play."

### C3. "Remember the three replies" comes before the replies

Section "A knight's move across the fence", box "To remember". It opens
"With the rook safe, remember the three replies." The three replies are
shown in the next lesson, which is a light-bulb lesson and so optional. A
reader who skips the light bulbs meets "the three replies" as something
already known.

Smallest change: "With the rook safe, Black has three kinds of reply. The
next lesson shows them."

### C4. The light bulb is explained after the first light-bulb lesson

Chapter "The idea behind the method". The sentence that the light bulb marks
an optional explanation stands at the end of the first such lesson. The whole
first chapter consists of two light-bulb lessons, so a reader learns that it
could be skipped after reading half of it.

Smallest change: move the sentence to "Reading the diagrams" on the first
page.

### C5. "The most common start"

Section "Moves 1-5": "This is the most common start". It is the most common
*kind* of start (a fence already in place, 50.1%).

Smallest change: "the most common kind of start".

### C6. "Black returns to the fence"

Section "Moves 1-5", board for 3.Ra6: "Black returns to the fence with
...Kd7." Black returns to the rank next to the fence; the book says
elsewhere that Black cannot step onto it.

Smallest change: "Black returns to rank 7, next to the fence."

## The earlier findings after this revision

G1 to G10 are still answered, some in a new form. G3: the box uses the
far-edge wait 13.Ra8, which matches the taught waiting rule better than my
13.Rc8. G7: the mate-trap entry of the guide is written out once for rank
play and once for file play. G9: the two explanation boxes on the rook
lesson now stand beside their boards and stack on a phone. G10: the file
exercise has its own board and a collapsed answer.

## For release preparation

The book no longer has fixed pages; chapters start on a new page in print and
flow from there. The earlier page-length notes no longer apply. Collapsed
scores and the collapsed exercise answer still would not print.

## For Daniel's decision

Nothing in the book was changed by this review. C1 is a wording decision.
C2 to C6 are small wording changes. None changes the method.

## Follow-up, 2026-11-21

Daniel agreed to the small fixes. C2 to C6 are made in the HTML (`cecc2ed6`);
the playing method is unchanged. For C1 he then decided to go back to
"earlier"; that is made in the following commit.

| Finding | Change in the book |
| --- | --- |
| C2, C5 | Game, "Moves 1-5": "No file separates them, so this is rank play. This is the most common kind of start". |
| C3 | "To remember" box of the approach lesson: "With the rook safe, Black has three kinds of reply. The next lesson shows them." |
| C4 | The sentence about the light bulb moved from the end of the first light-bulb lesson to "Reading the diagrams" on the first page. |
| C6 | Board for 3.Ra6: "Black returns to rank 7, next to the fence, with ...Kd7." |
| C1 | "Traditional" is "earlier" again in all six places: the comparison lesson (introduction, row heading, last paragraph), the chapter title "The earlier and improved games", its first paragraph and the label of the 47-move score. The score's Event header already said "earlier method". |

After the changes the repository test, the board checker and
`tools/doc_gates.py` pass. The style rule `#opposition .key` is now unused
and was left in place.
