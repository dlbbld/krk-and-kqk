# The KQK Knight Follow Method Book: review

Request: the
[review notes](../../docs/methods/illustrated/kqk-knight-follow-method-book-notes.md).
Reviewed book: the standalone HTML at
`22b86bd748003ba59a6d2ee5954e5afc6ba230c6`; branch head at review time
`30af5d5a`.
Reviewer: Claude, 2026-11-21; a book-first reading followed by a code-aware
comparison. It is not an independent instruction-first review and does not
count towards the two independent AI reviews of the publication gate.

**This first commit holds the first reading only.** It was written before the
formal instructions, the program, its output, the record of the teaching game
or earlier reviews were opened in this session. The verdict, the comparison
and the findings follow in a later commit, above this section.

What "book alone" means here: Claude coordinated the Knight Follow gate
reviews on 2026-11-18 in earlier sessions. None of that material was in this
session. I read the book's HTML source, so I saw the worked answers and the
diagram data together with the questions; the test answers below were still
worked out from the lessons.

## First reading: what the book taught me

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
