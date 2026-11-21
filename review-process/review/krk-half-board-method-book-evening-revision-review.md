# The KRK Half-Board Method Book: review of the evening revision

Request: [review request of 2026-11-20](../feedback/krk-half-board-book-review-request-2026-11-20.md).
Reviewed book: the standalone HTML at `d6ff4d13cdbef5d990ef6847cd631e539e59254e`,
28 pages, 103 boards; branch head at review time `42b03846`. The PDF is frozen
and was not reviewed.
Runtime source identity: `f22ca3c8c77ccf8d` (`krk_daniel --half build-id`, macOS).
Earlier method for the 47-move comparison: commit `e17384b0`, built in a
throw-away folder, identity `584796f78a4b951f`, as recorded in the
[controlled comparison](../../decisions/krk-half-edge-push-2026-11-01.md).
Reviewer: Claude, 2026-11-20; code-aware high-level review. It is not an
independent instruction-first review and does not count towards the two
independent AI reviews of the publication gate.

## Result

1. **Daniel's sixteen requests are all worked in.** Four leave a point I
   would still fix (3, 4, 7 and 9 below). Three leave a detail (2, 5 and 6).
   The other nine need nothing more.
2. **Island: nothing essential is missing.** I wrote the book's playing guide
   down as a procedure, from the book's words alone, and played it from all
   175,168 starting positions. It gives exactly the program's moves in every
   one of the 242,840 situations the method can reach (a position together
   with what the player has to remember), and it always continues with the
   same step. Zero differences.
3. **Self-contained: yes, for playing.** A reader can take the next move from
   the book in every position. What remains are reading problems. The most
   important one is on page 9, where the first row of boards shows a line the
   method does not play and does not say so.

No change to the playing method is proposed in this review.

## What I checked

| Check | Result |
| --- | --- |
| The playing guide (pages 17, 19 and 23) played from every start, moves and next step compared with the program | 0 differences in 242,840 situations |
| 62 boards with White arrows: the arrows against the complete set of permitted moves | all equal, including every "both arrows are permitted" board |
| 24 checks of Black's replies ("only reply", "all legal replies", each reply arrow) | all true |
| The four game scores: every White move permitted, every main-line Black reply a longest defence | all four pass: 13, 13, 37 and 47 White moves |
| 20 printed answers of the practice (page 21) and the final test (page 28) | all equal to the program |
| The counts on pages 3, 13, 17 and 23 | all correct |
| Page references and links | all point to the right page |
| Layout at desktop width and at phone width (390 px) | no page scrolls sideways; the four scores open and wrap |

The 47-move score and the five boards that show the earlier method were
compared with the earlier method's own program, not the current one.

The two checkers are beside this review:
[`krk_half_method_book_guide_walk.py`](krk_half_method_book_guide_walk.py) and
[`krk_half_method_book_html_check.py`](krk_half_method_book_html_check.py).
The repository test `tests/test_krk_half_method_book.py` and
`tools/doc_gates.py` also pass.

## First pass: Daniel's requests by number

| No. | Request | Result |
| --- | --- | --- |
| 1 | Begin with the fence | Done. The yellow fence is on the first board, at the start of both games, on both direction boards and on the new file cage (page 16). The board colours show through. The knight's-move L and its ring stay easy to see. |
| 2 | Mate with Kg6, Rb8 against Kg8 | Done on pages 1, 3 and 13. The five closed squares are outlined and the caption names the piece for each. The king stays fully legible. The hatching is too faint: see G8. |
| 3 | One job per visual cue | Done, with two points. Orange is White, blue is Black, the ring is only the approach square, d1 on page 16 has no ring. The crossed arrow cannot be read (G2). The two direction boards show a second arrow that the caption does not explain (G5). |
| 4 | Chess language | Done, with one point. "King-and-rook-against-king start" is gone. Every cross-reference names its idea. The mate trap is introduced as a check *before* opposition. The notation key earns its space, but it comes after the notation is first used and it leaves out "x" (G4). |
| 5 | The two rook-safety decisions | Done. Seven ranks and four are stated. Each explanation sits under its own board. One sentence would complete the second box (G6). |
| 6 | How to play apart from why | Done. Boxes and tinted pages are separate. The quiet move is explained once, on page 8. Depth two is explained in the box on page 7. Pages 9 and 10 have no "skip" line like page 6. |
| 7 | The early check as a pattern over two ranks | Done, with one point. No move numbers, separate boards after each retreat, b5 and c5 are one step away, and the two-square claim is limited to the a6 board. The first row needs a label (G1). |
| 8 | The two-move saving on its own page | Done. Page 10 repeats Kc3, Rh4 against Kb5 and both lines can be compared without another page. The 47-move score comes after the pattern. |
| 9 | Name the two-move corner finish | Done, with one point. "Force opposition in the corner" is the heading and the caption. The reason for "deeper than two" is on page 7 but not on page 13, where the reader sees the pattern (G3). No change to the method is recommended. |
| 10 | The complete game is unmistakable | Done. The game is announced, captions lead with the idea, Black's main-line replies are bold, variations are introduced. The waiting move followed by …Kc7 is clear. No formal identifier such as `2.R6` remains anywhere, also not in the scores. |
| 11 | Why retreat can be a strong defence | Done and verified. See the table below. |
| 12 | The two decisions on g8 | Done and verified. See the table below. |
| 13 | Construction in proportion | Done. 87,800 + 82,404 + 4,908 + 56 = 175,168, all four counts correct. Every build board shows exactly the permitted moves. After 3.Rh1 each of Black's three legal replies permits a direct build. |
| 14 | Each special case beside its example | Done. The rarity is at the first reference (page 3) and in the lesson (page 17). The b8 and h2 examples follow their cases. The captions run prepare, wait, mate. |
| 15 | File play can be learned on its own | Done. 37,628 file-only starts is correct and equals the rank-only count. Both teaching scores parse with their start position and all variations, and are the exact rank/file counterparts. One optional addition: G10. |
| 16 | 37 against 47, fair and replayable | Done and verified. Both scores start from Ka1, Rc1 against Kb3 with 1.Rc8 Kb4 2.Rc2 Kb3, both stay in rank play, both are longest defences of their method and both reach their method's maximum. |

### Requests 11 and 12 in numbers

Rank play, the game on pages 11 to 13. "Moves left" is the number of White
moves to mate against the longest defence, after the Black reply shown.

| After White's move | Black's reply | Moves left | In the book |
| --- | --- | ---: | --- |
| 2.Ke5 | …Ke8 | 11 | main line |
| 2.Ke5 | …Ke7 | 11 | not shown (it is final test B) |
| 2.Ke5 | …Kg7 | 10 | |
| 5.Kd5 | …Kd8 | 8 | main line |
| 5.Kd5 | …Kd7 | 8 | variation, rejoins at 7.Kd6 |
| 5.Kd5 | …Kb7 | 8 | not shown |
| 5.Kd5 | …Kc8 | 6 | |
| 9.Ra7 | …Kf8 | 4 | main line |
| 9.Ra7 | …Kh8 | 4 | variation |
| 11.Kf6 | …Kh8 | 2 | main line |
| 11.Kf6 | …Kf8 | 1 | variation |

So 2…Ke8 and 5…Kd8 are longest defences, not cooperative moves, and the
sentence on page 11 is correct. The two g8 decisions are exactly as the aside
on page 13 says.

## Second pass: findings in order of importance

### G1. Page 9: the first row is not the method, and the page does not say so

What the reader sees: the page starts with White Kc4, Rh5 against Ka6. The
first board is headed "Take the approach square (Kb4)", with the ring and an
orange arrow, exactly like a lesson board. In this position the method plays
Rh6+. Kb4 is what the earlier method played. A reader who learns from the
pictures can take Kb4 for the move to play.

Smallest change: label the two rows, for example "Without the early check
(not our method): follow the king to the edge" and "Our method: check while
Black is still on a6".

The page can also show its point in numbers. Rank play, White king c4, rook
h5, Black king a6, White to move:

| White's first move | White moves to mate, longest defence |
| --- | ---: |
| Rh6+ (the method) | 10 |
| Kb4 first, then the method | 14 |
| The earlier method throughout | 16 |

The last paragraph says "in both lines". It means the two retreats …Ka7 and
…Kb7, but it can be read as the two rows. "After either retreat" is clear.

### G2. Pages 4, 11 and 24: the crossed arrow cannot be read

What the reader sees: the unsafe advance is always one square (Ra5, Rd7, Rg4).
A one-square arrow is so short that the slash sits on the arrowhead. At normal
size it looks like a small bent arrow, not a crossed one. Page 2 promises "a
slash across an orange arrow".

Smallest change: draw the cross on the target square (a5, d7, g4) instead of
across the arrow.

### G3. Page 13: the corner finish looks like a mate trap, and the page does not say why it is not one

What the reader sees: rank play, White Kf6, Rb7 against Kh8. That is "our king
on f against Black on h, kings two ranks apart, rook between", the pattern
taught on page 7. The reader has to remember "deeper than two" from page 7.

Smallest change, one sentence on page 13: "This looks like a mate trap, but at
depth two the method does not use it: the check would need three moves, the
king step needs two."

| Line | 1 | 2 | 3 |
| --- | --- | --- | --- |
| The method | Kg6 Kg8 | Rb8# | |
| The check | Rb8+ Kh7 | Rc8 Kh6 | Rh8# |

The recorded comparison with the earlier method measured this restriction.
With it, no start gets longer. Without it, 37,368 starts get one move longer.
I recommend keeping the two-move finish. No change to the playing method is
proposed.

### G4. Pages 1 and 2: the notation key comes after the notation

What the reader sees: page 1 already uses Rh6+, …Kd6 and Rb8#. The key is the
small print at the bottom of page 2. "x" for a capture is used four times
(twice on page 4, then on pages 11 and 28) and is not in the key. "!" appears once (answer E on
page 21).

Smallest change: move the key to page 1 and add "x = takes".

### G5. Page 14: the two direction boards carry a second arrow without a word about it

What the reader sees: "Choose rank play (Kb1)" shows two orange arrows, Kb1
and Rc2. "Choose file play (Rc2)" shows the same two. In the rank-play board
the rook arrow runs along the fence and looks like a rook move of rank play.
Only the last sentence of the second caption hints at the reason.

Smallest change: say it in both captions ("the other arrow is the file-play
move"), or show on each board only that direction's move. The caption names d1
as the approach square; the ring on d1 would fit, since the ring is reserved
for exactly that.

### G6. Page 4, second box: the place to show that the rook comes before the check

What the reader sees: the box imagines our king on g6 guarding the rook on h7,
with Black on g8. By page 4 the reader has learned that kings facing each
other on the last rank means mate. Here Rh8+ loses the rook to …Kxh8. The
book shows that the order of the actions matters only in the final test (B).

Smallest change, half a sentence in the box: "and the check Rh8+ would simply
lose the rook".

### G7. Page 19, action 5: the densest sentence in the guide

"c against a/b", "check on Black's line", "the rook's new line" and "the other
axis" are all correct, and my procedure read them the way pages 7 and 8 show
them. A reader who has lost their place reads this line without those pages.

Smallest change: write the rank-play case in full ("our king on c, Black on a
or b; or our king on f, Black on g or h … wait along the rook's rank … then
check on Black's file for mate"). Page 23 already has the file-play wording.

### G8. Small points

- **Mate hatching (pages 1, 3, 8, 13, 17, 18, 26).** The king is legible. At
  normal size the hatching reads as a slightly darker square; I could confirm
  it only at three times the size. Thicker, darker lines would make it a cue.
- **Page 1, second board.** "After …Kd6" comes after a board with our king on
  c3. "After Kd4 Kd6" says what happened.
- **Page 1, fourth board.** The caption calls the eighth rank "the rook's
  fence" while Black's king stands on it, and the yellow squares around our
  king are not mentioned. Page 2 has the right words: the rook's checking rank
  and the squares our king guards.
- **Page 6, "To remember".** "That is why the rook actions stand at the top"
  follows no reason. The reason is that the rook's safety comes first.
- **Pages 9 and 10.** No line tells a reader who only wants to play to go on
  to page 11.
- **Page 17, pattern.** "Needs one square to come out": Black in fact has no
  legal move in all 56 positions. In the second caption "If that step goes off
  the board" refers to the rook but follows the sentence about Black's move.
- **Page 18.** "If you reach the escape rule" uses a name the book does not
  define. "When the rook itself is attacked" is the book's own wording.
- **Page 21, answer F.** "Rg2 would take away g1": the rook on g6 already
  covers g1. Rg2 leaves Black without a move and without a check.
- **Stalemate** is named on pages 17 and 21 and never said to be a draw.
- **Page 26, first board** has no cage shading; its rank twin on page 13 has.

### G9. Phone width

At 390 px nothing scrolls sideways, boards stand two abreast and the scores
wrap. The two boxes under the rook boards on page 4 keep their icon column;
the text beside it is about 100 px wide, three or four words per line.
Dropping the icon column for boxes inside a caption at narrow width would fix
it.

### G10. Optional: a file-play game to play out

The final test is rank play only, and the play-it-out exercise (I) lets the
reader choose the direction. The book already has a board to start a file-play
exercise from: page 16, after 4.Rd1, White Kc3, Rd1 against Kf2, Black to
move. From there mate comes within 18 more White moves.

## The earlier findings

| Earlier finding | Status |
| --- | --- |
| H1 why the knight's-move square | closed (page 6) |
| H2 restart, practising alone, a number to check against | closed ("Lost your place?", test I) |
| H3 the order of the actions is never shown to matter | closed in the test (B); see G6 for the lesson |
| H4 the ordinary opposition check inside a game | closed (5…Kd7 6.Rh7+) |
| H5 rule tags, PGN on paper, the title, stalemate | closed, except that stalemate is not called a draw |
| H6 one word per thing | closed for fence and cage; "escape rule" remains once |
| H7 how to use the book | mostly closed by the first paragraph of page 1 |

## For release preparation

The PDF is frozen, so these are notes for later, measured here with the Arial
fallback, which wraps a little worse than Segoe UI. Page 17 runs about 27 mm
past one A4 page and page 4 about 7 mm. Pages 1, 2, 16 and 19 end at the
footer or up to 2 mm past it. The four scores are collapsed on screen and
would not print while collapsed.

## For Daniel's decision

Nothing in the book was changed by this review. G1 to G7 are wording and
drawing changes; none changes the method.

## Follow-up, 2026-11-21

Daniel agreed to the fixes. G1 to G8 are made in the HTML (`90f532d9`); the
playing method is unchanged. He then asked for G9 and G10 as well; both are
made in the following commit.

| Finding | Change in the book |
| --- | --- |
| G1 | Page 9: the rows are headed "Not the method" and "The method", the introduction says which is which, and the last paragraph gives 10 against 14 moves. |
| G2 | The unsafe rook advance is marked by an orange cross on its target square (pages 4, 11 and 24). |
| G3 | Page 13: a light-bulb box says why the mate-trap check is not used at depth two, with both lines. |
| G4 | The notation key is on page 1 and includes "x = takes". The arrow colours stay on page 2. The "!" in answer E is removed. |
| G5 | Page 14: both captions name the other arrow, and the rank-play board rings d1. |
| G6 | Page 4, second box: Rh8+ would lose the rook to …Kxh8. |
| G7 | Page 19, action 5 says which king stands where and which line the rook uses, for rank and file play. |
| G8 | All ten small points, including a stronger mate hatching and "stalemate, a draw". |
| G9 | At narrow width a box inside a caption drops its icon column: the light bulb is small and stands beside the heading. At 390 px the text column on page 4 is 152 px, up from about 100 px. Wider screens and print are unchanged. |
| G10 | Page 26 ends with "Play a file game yourself": the last board of page 16, Kc3 and Rd1 against Kf2 with Black to move, played out with the file-play actions on page 23. Mate within 18 more White moves; Black's most stubborn first move is ...Ke2. |

After the changes the repository test, both checkers and `tools/doc_gates.py`
pass again. Action 5 was reworded, not changed: it describes the same moves.
For release preparation: with the key line, page 1 is about 5 mm longer in
print than before (Arial fallback). The other changed pages keep their length
or have room.

The exercise is on page 26 and not in the final test because pages 27 and 28
are full in print: a tenth test item ran both about 18 mm past the footer.
Page 26 still has about 85 mm free. The HTML checker now also checks the
exercise against the program: at most 18 more moves, 18 only after ...Ke2,
Rd8 the only permitted answer to it, and file play in all 585 positions that
can follow.
