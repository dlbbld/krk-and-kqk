# The three island books: review of the 2026-11-22 revision

Requests: the
[review request for the three island books](../feedback/island-books-2026-11-22-review-request.md)
and the
[quarter-board book notes](../../docs/methods/illustrated/krk-quarter-board-method-book-notes.md).
Reviewed HTML: commit `d430510802644c80da35a5f1e6ed6bdbe57fda56` on
`codex/post-0.7.0` (branch head at review time `9abb940a`). The PDFs are
frozen and were not reviewed.
Reviewer: Claude, 2026-11-22. This is a player-facing editorial review. It is
not an independent instruction-first review and does not count towards the
two independent AI reviews of the publication gate.

This file is written in two steps. The section "First reading" below was
recorded and pushed before I opened the quarter-board formal instructions,
the program or its graph. The comparison and the findings follow in a later
commit.

## First reading, from the books alone

### The KRK Quarter-Board Method Book

I read the chapters in order, without the light-bulb boxes at first, then
with them. One slip: the answer under "Try a file finish" was on my screen
before I had played that position. I played it afterwards all the same and
note it here.

**The method as I understood it.** Written out as a procedure in
[krk_quarter_book_procedure.py](krk_quarter_book_procedure.py). In words:

1. *Rook unguarded.* Rare corner start first. Otherwise a rook move beside
   our king that makes a valid cage; if none, any rook move beside our king;
   if none, a preparation on an unattacked square on our king's rank, file or
   a neighbouring one.
2. *Rook guarded, no valid cage.* Rare corner start first. Otherwise any
   guarded rook move that builds a valid cage; if none, one rook step off the
   line shared with our king, either way.
3. *Valid guarded cage with more than one line.* Smallest guarded rook
   shrink; else king onto a free target, and the rook step is owed; else the
   king wait from the four pictures; else either straight approach.
4. *One line left.* Rook to the smallest guarded cage until it is on its
   lock; king onto its lock if it can; step back in opposition; otherwise the
   king approach by its distance from the edge.
5. *Both on their locks.* Black in the corner: mate on the edge. Black beside
   it: one guarded rook step away from the edge, then the same mate.

**What I have to remember between moves.** Three things, all short: the rook
step owed after the king entered a target; where I am in the three-move rare
corner start; and that mate is due after the rook's waiting move. Everything
else I could read from the board.

**The final test.** My answers before opening the worked answers:

| Board | My move and reason | Agrees with the book's answer |
| --- | --- | --- |
| A | Rc2. Kings are offset, so no rare corner start; build on a guarded square. Then ...Kb1 Rc3 Ka1 Rc1#. | yes |
| B | Rd1#. The rook is more than one file from the kings' file. | yes |
| C | Kc3 or Kd4. | yes |
| D | Rc3. The rook step is owed; king and rook share a rank, so the rook goes down its file. | yes |
| E | Kd3. Kb3 leaves d2 unguarded; Black on c1 stops Rc2; the kings face each other. | yes |
| F | Kb3, the diagonal step outside the cage. | yes |
| G | Rc3, then ...Ka1 Ra3#. | yes |
| H | The rare corner start: Re3 Ka2 Rf3 Ka1 Ra3#. | yes |
| I | c3, c4 and c5 are closed by our king (c3 also by the rook). Black has ...Ka4, ...Ka5, ...Kb5; Rc3 is guarded and Black is off the c-file and rank 3. | yes |
| J | Rc1+ would lose the rook. Rc3 leaves only ...Ka1, then Rc1#. With Black on a1, Rc1# at once. | yes |
| K | Rd4 at once, guarded from c5; Black loses the four squares of the c-file. | yes |

No answer needed a diagram or caption from the solutions.

**An unfamiliar start: White Kd4, Rf3, Black Ke6.** I chose Black's replies.

| Move | White | Job | Black |
| --- | --- | --- | --- |
| 1 | Rd3 | Connect; no guarded square makes a cage (Rc3 and Re3+ also allowed) | Kf5 |
| 2 | Re3 | Build the cage towards h8, 4 files by 6 ranks | Kf4 |
| 3 | Kd3 | Wait: e4 is attacked; fourth picture, back to the rook's rank | Kg4 |
| 4 | Ke4 | King onto the target; rook step owed | Kg5 |
| 5 | Rf3 | Complete the cut, 18 squares | Kg4 |
| 6 | Ke3 | Wait, fourth picture | Kg5 |
| 7 | Rf4 | Direct shrink, 15 | Kg6 |
| 8 | Ke4 | Approach (Kf3 also allowed) | Kg5 |
| 9 | Ke5 | Wait, third picture: onto Black's rank | Kg6 |
| 10 | Rf5 | Direct shrink, 12 | Kg7 |
| 11 | Rf6 | Direct shrink, 9 | Kh7 |
| 12 | Ke6 | Approach (Kf5 also allowed) | Kg7 |
| 13 | Ke7 | Wait, third picture | Kg8 |
| 14 | Rf7 | Direct shrink to one line; the rook is on its lock | Kh8 |
| 15 | Kf6 | Approach the king's lock g6: diagonal step from the rook's rank | Kg8 |
| 16 | Kg6 | Complete the target cage | Kh8 |
| 17 | Rf8# | Black is in the corner | |

Second line, from the position after 3.Kd3 with 3...Kf5 instead:
4.Re4 Kg5 5.Kd4 (approach; Ke3 also allowed) Kf5 6.Kd5 (wait) Kf6 7.Re5 Kf7
8.Re6 Kg7 9.Kd6 (approach; Ke5 also allowed) Kf7 10.Kd7 (wait) Kg7 11.Ke7
(onto the target) Kh7 12.Rf6 Kg7 13.Ke6 (wait) Kh7 14.Kf7 (onto the target)
Kh8 15.Rg6 (one file left; both pieces are on their locks g6 and f7) Kh7
16.Rf6 (rook wait) Kh8 17.Rh6#. This line ends with the finish along a file.

**The finish on another edge: White Kf3, Rg4, Black Kh3.** One file left,
corner h1; the locks are g3 for the rook and f2 for the king. 1.Kf4 (step
back in opposition; Rg3 is impossible with Black on rank 3) Kh2 2.Rg3 Kh1
3.Kf3 Kh2 4.Kf2 Kh1 5.Rh3#. I found the first move in the list under "Build
the target cage" (step 3) and the timing of the check in "Give mate from the
target cage".

**Book-only verdict.** Yes: I could choose every move in these lines from the
book. Places where I hesitated or had to assume something:

1. *Guarded rook, diagonal to its king, no build.* "Before the first move"
   and the guide say to step the rook off the line it shares with our king.
   With White Kd5, Rc6 against Black Kc2 the pieces share no line and no
   guarded rook move builds a cage. The book gave me no move.
2. *Game move 10 (and its reflection).* The caption says Black "attacks d2".
   The target one step from our king is e3; that is the one that matters for
   the wait.
3. *"Step our king sideways ... until it lines up with the rook"* (target
   cage, step 3) reads like several steps. It is always one.
4. *Waiting, first picture: "onto Black's file".* I assumed Black's file is
   always the neighbouring one when this case applies.
5. *Target cage, step 4.* The list does not say that the approach must keep
   the rook guarded; the light-bulb box beside the opposition diagram does.
   I assumed the steps of the list never unguard the rook.

### Knight Follow: "Why does the queen always reach a lock?"

**The first diagram, said aloud.** The piece on b6 is Black's king. White's
queen is on c4. Black is left of the c-file wall and above the rank-4 wall,
so the cage corner is a8. Manhattan distance is files plus ranks from Black's
king to that corner: 1 + 2 = 3. For the three blue arrows: ...Ka7 gives 1,
...Kb7 gives 2, ...Ka5 gives 3. So two replies come closer and one holds the
distance; none increases it.

I could follow this without counting king moves and without assuming that
the cage shrinks.

**Replayed.** The sideways reply ...Ka5 Qb3 leaves only ...Ka6. The waiting
example: Ka8, Qb6 against Kc8; Qa7 would put our king inside the cage, so
Ka7; Black has only ...Kd7; then Qc5 and the run ...Ke6 Qd4 ...Kf5 Qe3
...Kg4 Qf2 ...Kh3 Qg1 ...Kh4. All six continuations from Kd2, Qc4 against
Kb6 with Black to move reach b5 or d7 as the text says, and I found no
seventh.

**Where I had to supply a step.**

1. Second diagram, last sentence: "Even this reply brings Black closer on
   the next turn." The reply ...Ka6 itself brings Black closer (3 to 2). "On
   the next turn" made me look for a further move.
2. "What if our king has to wait?" opens with the position before the wait.
   The run that the wait reverses is not shown: Black came from d7 to c8 and
   the queen from c5 to b6, heading for a7. I had to reconstruct that to see
   what "reverse" refers to.
3. The text shows that the hold-the-distance reply runs out of board, and
   that an inversion brings Black nearer the new corner. It does not say
   what happens when the queen cannot restore knight distance and our king
   waits while she is *not* at knight distance. Whether that occurs, and
   whether Black can then move away from the corner, I could not tell from
   the page.
