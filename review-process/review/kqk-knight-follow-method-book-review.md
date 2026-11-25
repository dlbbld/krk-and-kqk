# The KQK Knight Follow Method Book: review

Request: the
[review notes](../../docs/methods/illustrated/kqk-knight-follow-method-book-notes.md).
Reviewed book: the standalone HTML at
`22b86bd748003ba59a6d2ee5954e5afc6ba230c6` (blob `2aa6933c`), 52 boards;
branch head at review time `30af5d5a`.
Runtime source identity: `f22ca3c8c77ccf8d`
(`kqk_daniel --knight-follow build-id`, macOS).
Reviewer: Claude, 2026-11-21; a book-first reading followed by a code-aware
comparison. It is not an independent instruction-first review and does not
count towards the two independent AI reviews of the publication gate.

What "book alone" means here: Claude coordinated the Knight Follow gate
reviews on 2026-11-18 in earlier sessions. None of that material was in this
session. The first reading below was written and pushed as `b5e42f30` before
the formal instructions, the program, its output or the record of the teaching
game were opened. I read the book's HTML source, so I saw the worked answers
and the diagram data together with the questions.

## Verdict

**Yes. A reader who knows the rules of chess can learn the whole method from
this edition.**

1. From the book alone I played Kc7 and Qb7 against Ke6 to mate on move 13,
   recovered after a different Black reply, and found the finish in the other
   orientation. The line is in the first reading below:
   1.Qb1 Kd5 2.Qb6 Ke4 3.Qd6 Kf5 4.Qe7 Kg4 5.Qf6 Kh3 6.Qf4 Kg2 7.Qe3 Kh1
   8.Qe2 Kg1 9.Kd6 Kh1 10.Ke5 Kg1 11.Kf4 Kh1 12.Kg3 Kg1 13.Qg2#.
2. I wrote my reading down as a procedure before the comparison and then
   walked it beside the program from all 144,508 starts. At every one of
   183,204 combinations of position and stage the reader and the program
   permit **exactly the same White moves**. Zero differences.
3. The six open cases I listed in the first reading never come up in play,
   and reading the cage corner from the board (the seventh point) gives the
   program's moves everywhere. The formal instructions say no more about
   them than the book does.
4. Every board, both scores and all figures agree with the program.
5. No answer needed another source. Four small reading points remain (K1 to
   K4). I changed nothing in the book.

## What I checked

| Check | Result |
| --- | --- |
| Book-only procedure beside the program, every start, every permitted move and every reply | 183,204 combinations, 0 differences |
| The open cases of the first reading, counted during that walk | never met |
| Boards with White arrows against the program's complete permitted set | 35 of 35 agree |
| Boards with blue arrows against Black's legal moves | 3 of 3 agree |
| Teaching game, move by move | all 13 moves permitted; the comments name the program's rules |
| Longest defence, move by move | 32 moves; every White choice and every Black reply keeps the longest continuation |
| 144,508 starts, 32 at most, mean 14.73 | 144,508, 32 and 14.7251 |
| Kb6 and Qd7 against Ka8 | Qb7# as the shrink from a fresh start and as the mate in the finish |
| Stalemate claims (Qb3 or Qc2 against Ka1; the six-square shape) | true |
| The four pinned GitHub links (first box and guide box) | the files and the anchor exist at `384146f1` |
| Printing with all sections collapsed (macOS Chrome, headless) | both scores, the worked answers and the explanations are in the output |
| Layout at 1040 px and 390 px; the finishing table also at 320 px | board beside its caption on a phone; nothing cut off |
| `tools/doc_gates.py` | passes |

Three scripts sit beside this review:
`kqk_knight_follow_book_procedure.py` (the reading, unchanged since
`b5e42f30`), `kqk_knight_follow_book_walk.py` (the walk) and
`kqk_knight_follow_book_html_check.py` (boards, scores and figures; 127
lines, 0 differences).

How the walk works: it starts at every legal start with the stage a reader
would be in, and carries the pair "program position, reader's stage" through
every move both sides permit and every Black reply. It uses no table that
maps the program's states to the reader's stages, so a wrong stage would show
up as a different set of moves.

## Comparison with the formal instructions

The book and the
[formal instructions](../../docs/methods/kqk-knight-follow-method.md#playing-instructions)
say the same thing rule by rule.

| My guess in the first reading | Formal instructions | In play |
| --- | --- | --- |
| 1. Must the turned cage be valid after an inversion? What if the straight move is not available? | 3.2 and 3.3 name no further condition either | The move is always available and the turned cage is always valid |
| 2. Inversion with the queen in a corner | not mentioned | never arises: a queen in a corner has no valid cage |
| 3. Corner entry: is exactly one lock reachable? | the same promise, as a note | exactly one, in all 1,400 cases, and it leaves a valid cage |
| 4. King wait with no square outside the cage | not mentioned | never arises |
| 5. No unattacked square on a king-free edge line | not mentioned | never arises |
| 6. Two straight steps around the wall; an illegal step | "take a straight step ... staying outside" | exactly one straight step stays outside, and it is always legal |
| 7. Is the cage corner remembered or read from the board? | "the same quarter cage corner" | reading it from the board gives the program's moves everywhere |

So the book leaves nothing out that the formal text supplies. The questions
are ones a careful reader may ask; none needs an answer to play.

The figures have the stated scope: White to move, a fresh fifty-move count,
each start's longest permitted game counted once. The
[record](../../decisions/approved-method-refinements-2026-11-16.md) gives
14.725080964.

## The second reading

**Building the cage.** The rectangle, the walls in its size and the
six-square shape are each taught with a board, and I used all three at moves
1 to 3 of my line. Direct build, edge line and corner are told apart by the
three boards of one start. *A Black reply that itself completes the cage:*
the lesson covers it ("A valid cage may already have appeared. If it has, go
to the shrink."). Example: Kb1 and Qd7 against Kc3. No direct build; 1.Qc8
is one of seven edge moves; after 1...Kd2 the cage from c8 to h1 stands and
2.Qc4 is the shrink. My reading and the program agree here and in all 256
such cases.

**The one shrink.** A tie is shown twice (lesson and test A). "No shrink" is
stated in the lesson and in the guide, without a board; I met it in task 3
and had no doubt. Kb6 and Qd7 against Ka8: the lesson board says the one
shrink comes first even though the cage is locked, and Qb7 makes the smallest
cage; in the game the same move is the mate from the support square. Both
explanations are on the page.

**Following.** The two knight distances are separated at the end of "Which
squares make the cage?" and again in "Do you know why?". Corner first, edge
turn second: stated at the top of the lesson, in the bookmark box and in the
guide. Both kinds of edge have a board. Restore, follow, a growing cage and
the king wait each have a board. After a wait the text sends me back to the
corner check. See K2 for the cage corner.

**Finishing.** A lock reached while following is move 8 of the game, and the
lesson tells me to look for it after every restoring or following move. The
table worked on the other edge (task 3). The detour has a board. Test F asks
for the mate against either square.

**Whose turn, which move, which game.** See K1. The darker arrow marks the
chosen move clearly, also on a phone. The teaching game and the longest
defence cannot be confused.

## Findings

### K1. No board says whose move it is

All chapters. Orange arrows mean White is to move and blue arrows mean Black
is. Boards without arrows leave it to the caption: the first and third
opening diagrams, "Count the walls too", "Recognize the six-square trap". On
the six-square board it matters: with White to move there is no stalemate
yet, and the caption has to be read closely to see that.

Smallest change: one sentence in "Reading the diagrams", for example "White
is to move unless blue arrows show Black's replies or the position is mate."
That is true of all 52 boards.

### K2. "Keep the same cage corner" sounds like something to remember

Section "Find the next queen square", and step 3 of the playing guide. After
an inversion the corner changes, and the reader is told to keep "the same"
corner from then on. The decision at the board: do I have to remember which
corner it is? No. Black can never stand on the queen's rank or file, so the
corner is always the one towards Black's king from the queen. The book never
says so.

Smallest change: one sentence in that section, for example "You can always
read the cage corner from the board: it is the corner towards Black's king
from the queen."

### K3. The playing guide states one condition twice

Chapter "From any legal starting position", step 1: "Otherwise, from an
interior square or an edge occupied by a king, go to an unattacked square on
a king-free edge line if the queen is neither in a corner nor already on such
a line." The opening words and the closing words describe the same
situation, and the reader has to work out that they agree. In the same
chapter, step 3 ends "After any other reply, repeat this step"; "other"
refers to the cases, not to the reply.

Smallest change: "Otherwise, if the queen is neither in a corner nor on a
king-free edge line, go to an unattacked square on such a line." And: "In
every other case, repeat this step from its first instruction after Black's
reply."

### K4. "Translucent yellow" is amber on screen

First page, "Reading the diagrams". The walls are filled with `#e68f00`,
which reads as amber, close to the orange of the arrows. This is the same
point as D1 in the
[half-board review](krk-half-board-method-book-direction-comparison-review.md);
one decision covers both books.

## For Daniel's decision

Nothing in the book was changed by this review. K1 to K3 are one sentence
each. K4 goes with D1 of the half-board book. None changes the method.

## First reading: what the book taught me

This section is unchanged from `b5e42f30`, where it was committed before the
comparison.

### The decision order I learned

A game has four stages, and I only ever go forward through them.

1. **Build.** The cage is the rectangle from the queen's square to the board
   corner that lies towards Black's king in both directions. Both walls and
   both corners count for its size. It is valid when Black is inside and off
   the queen's rank and file, my king is outside (walls included) and the
   rectangle is not three by two. If there is no valid cage: play any safe
   queen move that makes one. If there is none: with the queen neither in a
   corner nor on a king-free edge line, go to an unattacked square on a
   king-free edge line; with the queen already on such a line or in a corner,
   go to a free unattacked corner. After Black's reply look again: a valid
   cage on the board, then a direct build, then the next preparation.
2. **Shrink, once.** With a valid cage and the same corner, play the safe
   queen move that leaves the smallest valid cage; ties are a free choice; a
   check is allowed. With no such move, play at once what stage 3 or 4 gives.
3. **Follow.** In this order: (a) Black in a corner: queen to the reachable
   lock, then stage 4. (b) Queen on an edge and at knight distance: move her
   straight away from that edge to knight distance. (c) Otherwise a queen
   move to knight distance (restoring it, or to another such square) that
   keeps a valid cage towards the same corner; if she lands on a lock of that
   corner, stage 4 follows. (d) Otherwise a king move to any square outside
   the cage.
4. **Finish.** Read support square and mating square from the row of the
   queen's lock. King step: straight when aligned with the support square,
   otherwise diagonal, otherwise (the diagonal would enter the cage) the
   straight step that stays outside. On the support square: queen to the
   mating square.

### What I have to remember after a Black reply

- **The stage**, and with it whether the one shrink is behind me. This is the
  only thing the board does not show. In stage 3 a smaller cage is often on
  offer, and the book is clear that I must not take it.
- **Not** the cage corner. "Keep the same cage corner" sounds like something
  to remember, but Black cannot step onto the queen's rank or file, so the
  corner can always be read from the board. The book does not say so.
- Nothing else. After every reply in stage 3 I start again at (a).

### The friendly test

All six answers came out as in the worked answers, from the lessons:
A Qb3 or Qc2 (42 squares each; Qb2 leaves 49, Qc1 48); B Qd3, new corner h1;
C no queen move (Qb2, Qc5 and Qf4 lose the a8 cage, Qe1 puts my king inside
it), so Kc1 or Ke1; D Qb5 (the lock) or Qc6 (Qc8 is also a knight's move from
a7 but turns the cage away from a8); E Ke7; F Qb2#, against a1 as well.

Both "Do you know why?" questions are answered by the lessons on the six-square
shape and on the lock.

### An unfamiliar start: Kc7 and Qb7 against Ke6

The stage is given in brackets.

| Move | White | Why, from the book | Black (my choice) |
| --- | --- | --- | --- |
| 1 | Qb1 | [build] My king on c7 is inside every rectangle the queen can make, and Qd5+ is unsafe. All four edge lines are king-free; I took rank 1. Qa6, Qa7, Qa8, Qb8, Qc8+ and Qh1 were equally allowed. | Kd5 |
| 2 | Qb6 | [build] Rectangle b6 to h1, 42 squares, my king above the wall. Qg6 (towards a1) also builds. | Ke4 |
| 3 | Qd6 | [shrink] Qd6 and Qc5 both leave 30 squares; Qc6+ leaves 36, Qb5 35. | Kf5 |
| 4 | Qe7 | [follow] Already at knight distance. Qe7 is the only other such square that keeps the h1 cage (Qd4 and Qg3 lose it, Qh6 turns it). | Kg4 |
| 5 | Qf6 | [follow] Restore. Qe5 was also allowed. | Kh3 |
| 6 | Qf4 | [follow] Restore. Qg5 was also allowed. | Kg2 (forced) |
| 7 | Qe3 | [follow] Follow. Qh4 would turn the cage. | Kh1 |
| 8 | Qe2 | [follow] Black in the corner: the locks for h1 are e2 and g4, only e2 can be reached. | Kg1 (forced) |
| 9-12 | Kd6, Ke5, Kf4, Kg3 | [finish] Row h1/e2: support g3. Four diagonal steps, none enters the cage. | Kh1, Kg1, Kh1, Kg1 |
| 13 | Qg2# | [finish] | |

**A different reply at move 7:** 7...Kf1 instead of 7...Kh1. Then 8.Qd2
(follow; the only square) Kg1 (forced) 9.Qe2 (restore; she lands on the lock,
so the finish follows) Kh1 10.Kd6 and mate on move 14 in the same way. The
playing guide alone was enough to recover.

### The finish in another orientation: Ke1 and Qd2 against Ka1

Lock d2, support b3, mating square b2 (row a1/d2). The diagonal step from e1
towards b3 is d2, the queen's own square and part of the cage. Of the two
straight steps, Kd1 is on the wall and Ke2 is outside. So
**1.Ke2 Kb1 2.Kd3 Ka1 3.Kc3 Kb1 4.Kb3 Ka1 5.Qb2#**. The diagram "Go around a
wall" is this position upside down, and the table row gave the squares.

### Where I had to guess

None of these stopped me in the lines above. They are the places where the
book gave me no sentence to go by.

1. **Inversion, conditions.** The lesson names no condition except "on an
   edge and already at knight distance". Must the turned cage be valid, that
   is, may my king end up inside it? What do I do if the straight move is not
   available? I assumed: just play it, and if it cannot be played go on to (c).
2. **Inversion, queen in a corner.** She is then on an edge file and an edge
   rank at once. Along the rank or along the file? I assumed either.
3. **Corner entry.** "Exactly one is reachable" is a promise I cannot test at
   the board. I assumed the lock needs no further condition.
4. **King wait.** "Any legal square outside the entire cage": if there were
   none, I would have no move. I assumed that cannot happen.
5. **Build.** With the queen off the king-free edge lines and no unattacked
   square on one in reach, the book has no instruction. I assumed that cannot
   happen either.
6. **Finish, two straight steps.** When the diagonal is blocked and both
   straight steps stay outside the cage, which one? I assumed either. I also
   assumed the prescribed step is always legal.
7. **Is the corner remembered or read?** See above; I read it from the board.

### Instructions found only in a box

None in the light-bulb boxes. The bookmark box "Make the cut once" carries
the rule that the shrink is never repeated; the playing guide says it as well
("Shrink once").

### Reading the diagrams

Desktop (1040 px) and phone (390 px). The reading order is never in doubt: on
a phone each board stands left of its own caption. The chosen move is
recognizable: its arrow is clearly darker than the alternatives. Points for
the findings:

- No board says whose move it is. Orange arrows mean White and blue arrows
  mean Black, but boards without arrows (the first and third opening
  diagrams, "Count the walls too", "Recognize the six-square trap") leave it
  to the caption, and not every caption says.
- The legend calls the walls "translucent yellow". On screen they are amber,
  close to the orange of the arrows.
- The teaching game and the longest defence are told apart by their titles
  and first paragraphs; no doubt there.

The reading was also written down as a procedure,
`kqk_knight_follow_book_procedure.py`, before the comparison. It reproduces
the White arrows of the book's lesson, game and test boards, and the lines
above.

## Follow-up, 2026-11-21

Daniel agreed to K1 to K3. They are made in the HTML in the commit that adds
this section; the playing method is unchanged. K4 (the colour word) waits for
his decision together with D1 of the half-board book.

| Finding | Change in the book |
| --- | --- |
| K1 | "Reading the diagrams" ends with: "White is to move unless blue arrows show Black's replies or the position is mate." |
| K2 | "Find the next queen square", after "keep the same cage corner and a valid cage": "You can always read the cage corner from the board: it is the corner towards Black's king from the queen." |
| K3 | Playing guide, step 1: "Otherwise, if the queen is neither in a corner nor on a king-free edge line, go to an unattacked square on such a line." Step 3 ends: "In every other case, repeat this step from its first instruction after Black's reply." |

After the changes the board checker (0 differences) and `tools/doc_gates.py`
pass. The repository tests show one error that is not from this change:
`test_half_board_examples` reports the two game files of the half-board book
(`krk-half-method-book-game.pgn`, `krk-half-method-book-file-game.pgn`) as
extra files in `docs/methods/examples`. They were added on 2026-11-19 in
`52d364c9`, and the test fails the same way without this commit.

K4, same day: Daniel decided to say "amber". The legend now reads
"Translucent amber marks its queen walls." The colour itself is unchanged.
