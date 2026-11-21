# The KRK Half-Board Method Book: review of the 20-versus-10 comparison

Request: "Review the 20-versus-10 comparison" in the
[editorial notes](../../docs/methods/illustrated/krk-half-board-method-book-notes.md).
Reviewed book: the standalone HTML at
`6d10a0a7d5b4484980e1b23b910d92b5a63a8659` (blob `e676acd9`), 106 boards;
branch head at review time `30af5d5a`. It covers everything changed since my
last edit `befeaee1`: commits `bcc1fe32`, `f2f863de`, `41d3289c`, `384146f1`
and `6d10a0a7`. The PDF is frozen and was not reviewed.
Runtime source identity: `f22ca3c8c77ccf8d` (`krk_daniel --half build-id`, macOS).
Reviewer: Claude, 2026-11-21; code-aware high-level review. It is not an
independent instruction-first review and does not count towards the two
independent AI reviews of the publication gate.

## Result

1. **The comparison is correct and a reader can tell which line to play.**
   20 and 10 are the program's figures, both captions count White's first
   move, and the text says in plain words that 1.Rg4+ is the method's move
   and 1.Rb3 departs from it.
2. **The other changes keep every rule.** The three procedure names are used
   consistently, the new figures (37, 18.14, 175,168) agree with the program,
   and the guide walk still shows no difference from all 175,168 starts.
3. **Two small points remain** (D1 and D2), one about a colour word and one
   about the size of the comparison boards on a phone. Neither affects play. I changed nothing
   in the book.

## What I checked

| Check | Result |
| --- | --- |
| Boards with White arrows against the program's complete permitted set | 64 of 64 agree |
| Blue arrows and "only reply" claims (now 23, with the two new boards) | all agree |
| The comparison: 20, 10, the three replies, the single reply | agree; see below |
| Maximum 37 and mean 18.14 over all starts | 37 and 18.1436 |
| Guide walk, all 175,168 starts (313,336 positions with a guide state) | 0 differences |
| Guide wording against `befeaee1` | same conditions, same order; only the procedure names changed |
| Old procedure names left in the text | none |
| The three pinned GitHub links and their anchors | the file and both anchors exist at `41d3289c` and `384146f1` |
| Printing with all sections collapsed (macOS Chrome, headless) | all four scores and the exercise answer are in the output |
| Layout at 1040 px and 390 px: first page, comparison, multi-step build | reads in order; see D2 |
| The three book tests, `tools/doc_gates.py` | pass |

The board checker now also checks the mean and the comparison (180 lines,
0 differences).

## The three questions on the comparison

Position: White Kc2 and Rg3, Black Ka4, White to move.

**Why rank play?** The text says it: only the rook's rank separates the
kings. Correct; both kings are left of the g-file. The program permits one
move, 1.Rg4+, the check with mate trap.

**Why is Black to move on both boards?** The introduction says each board
shows the position after a different first move, and adds "In both, Black is
to move." The blue arrows confirm it. Clear.

**Which line does a reader of the book play?** 1.Rg4+. The first caption
calls it the method's check, the second opens with "This move departs from
the method." No doubt is left.

Rank play, counting 1.Rg4+:

| Black's reply | White moves still needed | In all |
| --- | --- | --- |
| ...Ka5 | 19 | 20 |
| ...Kb5 | 18 | 19 |
| ...Ka3 (into the trap) | 2 | 3 |

File play, counting 1.Rb3:

| Black's reply | White moves still needed | In all |
| --- | --- | --- |
| ...Ka5 (the only legal move) | 9 | 10 |

Both captions count the first move and use the longest continuation. The
closing paragraph states the trade-off plainly: ten moves saved here, against
not having to compare two fences on every turn, and the 37-move guarantee
stands. It does not suggest that the player should compare directions.

One fact behind the second caption: after 1.Rb3 Ka5 the board has a rank
fence as well (rank 3 lies between the kings). The 10 holds for file play, as
the caption says. In rank play from there the program needs up to 21 more
moves. The caption is right as written; I only note that "can follow the
file-play instructions" is doing real work in that sentence.

## The other changes

- **Names.** *Rare corner start*, *Direct cage build* and *Multi-step cage
  build* are the headings and the words used wherever the text points to
  them. No "corner pattern", "corner finish", "direct build" or "four-move
  construction" is left.
- **The goal first.** The first page now opens with the goal and explains
  fence and cage in three sentences before the diagrams. It reads well.
- **"How long does mate take?"** 175,168 starts, 37 at most, mean 18.14 with
  each start's longest game counted once. All three agree with the program.
- **"How do we know the method gives mate?"** The description of the check
  matches what the program does: every permitted White move, every legal
  reply, and the move still owed after a mate-trap check.
- **Game introduction (C2, C5).** "Both kings stand to the right of its
  d-file, so White begins with rank play" is better than my sentence.
- **Printing.** Closed sections open for printing and close again. On macOS
  the output contains all four scores and the exercise answer.

Codex's
[reply](../feedback/krk-half-board-book-chapter-revision-reply.md) on C1 to C6
matches what I see in the HTML. Nothing is open there.

## Findings

### D1. The fence is called yellow and is now amber

All boards; first page, "Reading the diagrams". In `6d10a0a7` the fill of the
fence and of the guarded squares changed from `#ffe066` to `#e68f00`. The
text still says "yellow" in six places ("a yellow line marks the fence",
"The rook controls the yellow fifth rank", "Yellow marks the rook's rank").
On a plain board the new colour is amber, close to the orange of the arrows
and of the cross; on the green cage it looks olive.

The reader's decision: the legend separates "orange" (White's moves, the
unsafe square) from "yellow" (the fence). With the new fill that distinction
is weaker than the words suggest.

Smallest change: one of two. Keep the colour and say "amber" in the legend
and captions, or go back to a lighter yellow. The Knight Follow book has the
same wording ("translucent yellow") and the same fill.

### D2. On a phone the comparison boards are smaller than the others

Section "Direct cage build", box "Why keep the same direction?", at 390 px.
The box keeps its wide left margin for the light bulb, and the two boards
stand side by side inside it. Each is about 134 px wide; the other boards on
the same screen are about 170 px. The three blue arrows from a4 are small,
and the captions run in columns of three or four words. Everything can still
be read.

Smallest change, if wanted: on narrow screens give this box the treatment of
the boxes under the rook boards (bulb at the top, no left margin), so the
boards get their normal width.

## For Daniel's decision

Nothing in the book was changed by this review. D1 is a choice between the
colour and the word. D2 is an optional layout change for phones. Neither changes the
method.

## Follow-up, 2026-11-21

D1: Daniel decided to say "amber". The colour is unchanged; the word is
changed in all six places of the half-board book and in the legend of the
Knight Follow book, in the commit that adds this section.

| Place | Now reads |
| --- | --- |
| "Reading the diagrams" | "Where an amber line marks the fence" |
| First opening diagram | "The rook controls the amber fifth rank." |
| "Mate on the edge" | "Amber marks the rook's rank and the squares our king guards." |
| Opposition lesson, Black's three replies | "Amber shows the rook's checking rank" |
| Two diagram descriptions for screen readers | "Translucent amber shows", "The amber rook fence runs" |

Not changed: `PROJECT_DNA.md` still describes the shading as "translucent
light yellow", and the editorial notes say "translucent yellow" twice. Both
are for Daniel or Codex to bring into line. D2 is not made.

After the change both board checkers (0 differences), the three book tests
and `tools/doc_gates.py` pass. The unrelated error in
`test_half_board_examples` is described in the
[Knight Follow review](kqk-knight-follow-method-book-review.md).
