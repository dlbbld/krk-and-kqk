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

Runtime source identity: `f22ca3c8c77ccf8d` for all three graphs
(`krk_daniel --half`, `krk_daniel --quarter`, `kqk_daniel --knight-follow`,
macOS).

This file was written in two steps. The section "First reading" at the end
was recorded and pushed (`c90ee383`) before I opened the quarter-board formal
instructions, the program or its graph. It is unchanged. Everything above it
was added afterwards.

## Verdict

1. **The quarter-board book teaches the whole method.** My book-only reading
   permits exactly the program's moves from all 175,168 legal starts
   (176,672 combinations of position and remembered step, 0 differences).
   None of the cases I was unsure about ever arises. A player has to
   remember three short things between moves, and the book names all three.
2. **The lock chapter of the Knight Follow book is correct.** Every general
   statement about distance holds in all 31,280 positions of the chase. One
   step the argument relies on is not stated on the page (L3), and two
   sentences made me stop (L1, L2).
3. **The half-board and Knight Follow books still agree with the program**
   after the revision: every board, every score, every figure.
4. **Eight small findings**, none about a playing rule: Q1 to Q4 in the
   quarter-board book, L1 to L3 in the lock chapter, X1 across the books. I
   changed nothing in the books.

## What I checked

| Check | Result |
| --- | --- |
| Quarter-board: book-only reading beside the program, all 175,168 starts | 0 differences; no open case met |
| Quarter-board: 117 boards; 79 with White arrows against the program's complete permitted set | all agree |
| Quarter-board: blue arrows (5 boards), mate boards, green and plum rings | all agree |
| Quarter-board: three scores, move by move, with the two variations | all permitted; both teaching games 20 moves; longest defence 36 with Black's longest reply every time |
| Quarter-board: 175,168 starts, 36 at most, mean 24.91; 155,112 / 8,472 / 11,152 / 432 by first job; "within five moves" twice | all agree (mean 24.9089) |
| Knight Follow: distance statements over the whole chase | hold everywhere; see below |
| Knight Follow: the six continuations, the waiting example, the repeating line | agree with the program |
| Knight Follow: 61 boards (39 with White arrows, 7 with replies), both scores, figures | 137 checks, 0 differences |
| Knight Follow: book-only reading of 2026-11-21 beside the program | 183,204 combinations, 0 differences |
| Half-board: 120 boards, scores, figures; guide walk from all 175,168 starts | 190 checks and 313,336 positions, 0 differences |
| Local links, pinned GitHub links and their anchors, one title per book | all resolve; all pinned commits are on the remote |
| Phone width (390 px): lock chapter, inversion box, two-move shrink, waits, answers | read in order; nothing clipped |
| `tools/doc_gates.py`, repository tests | pass, except the known unrelated error in `test_half_board_examples` |

Scripts, all written from the books and runnable as their headers say:
[krk_quarter_book_procedure.py](krk_quarter_book_procedure.py),
[krk_quarter_book_walk.py](krk_quarter_book_walk.py),
[krk_quarter_book_html_check.py](krk_quarter_book_html_check.py),
[kqk_knight_follow_lock_chapter_check.py](kqk_knight_follow_lock_chapter_check.py).
The two older board checkers needed small updates for the new answer boards
and for a board with a single plum ring.

## The quarter-board book

### Comparison with the program and the formal instructions

Each start falls under exactly the job the book names.

| Book's job | Program's rules | Starts |
| --- | --- | --- |
| Rare corner start | 1.1(1), 2.1(1) | 432 |
| Connect the rook | 1.2, 1.3, 1.4 | 155,112 |
| Build the cage | 2.2, 2.3 | 8,472 |
| Guarded, valid cage ready | 3.1 to 3.4, 4.R1 to 4.F4, 5.R1 to 5.F2 | 11,152 |

What the reader remembers and what the program stores are the same three
things.

| Reader remembers | Positions | Program's memory |
| --- | --- | --- |
| The rook step owed after the king entered a target | 1,392 | `r2_rook_pending` |
| The second and third move of the rare corner start | 56 and 48 | `quick_task`, `quick_remaining` |
| Mate due after the rook's waiting move | 8 | `finish_pending` |

The five hesitations of my first reading:

| First reading | After the comparison |
| --- | --- |
| 1. Guarded rook diagonal to its king, no build | My example was wrong. With Kd5, Rc6 against Kc2 Black is in check, so it is not a legal start. Wherever the guard is diagonal, some guarded build exists. Not a gap. |
| 2. Game move 10 names d2 | Stands; finding Q1. |
| 3. "until it lines up with the rook" | Always one step; finding Q2. |
| 4. Waiting, "onto Black's file" | Black's file is always the neighbouring one. Not a gap. |
| 5. Target-cage approach and the guard | Followed in order, the four steps never leave the rook unguarded. Not a gap. |

I then read the formal playing instructions (unchanged since `384146f1`).
Their rules 1.1 to 5.F2 state the same decisions in the same order as the
book; I found none that the book lacks. No optional explanation carries an
instruction that the main text lacks.

The method's longest line from the teaching game's start has 21 moves; the
game takes 20, because at one of its choices White plays a permitted move
that is not the longest. The book says Black "chooses a longest defence
against each White move shown", which is exact.

### Findings

**Q1. Game move 10 names the wrong target.** Chapter "A complete game",
board "Wait beside the rook": White Kd4, Rd3, Black Ke2, White to move. The
same move in the reflected game: White Kd4, Rc4, Black Kb5. The caption says
"Black on e2 attacks d2." Our king is one step from e3, not from d2, and the
waiting rule asks about the target one step away. The solid ring on the
board is on e3. Black attacks both squares, so the sentence is true, but it
points at the wrong one.

| Game | Now | Smallest change |
| --- | --- | --- |
| Rank game, 10.Ke4 | "Black on e2 attacks d2." | "Black on e2 attacks e3." |
| Reflected game, 10.Kd5 | "Black on b5 attacks b4." | "Black on b5 attacks c5." |

**Q2. "until it lines up with the rook" reads like several steps.** "Build
the target cage", step 3. The step back is always exactly one king step.
Smallest change: "step our king one square sideways, parallel to the edge,
onto the rook's line, where it still guards the rook".

**Q3. One move, four words.** The book says shrink (36 times), cut (21),
shorten (6) and reduce (5). Three of them name steps: "Shrink directly" in
the guide, "Shorten the cage" in the target-cage list, "Reduce a valid cage"
as a guide heading. "Shorten the cage" is the same rook move as "Shrink
directly". The shared requirements ask for one name per procedure. Smallest
change: call step 1 of the target-cage list "Shrink the cage".

**Q4. "Roughly 90%" is 88.5%.** "What does the starting position need?" The
shares are 88.5%, 4.8% and 6.4%. As printed (90, 5 and 6) they add up to
101. Smallest change: "roughly 89%". Optional.

One observation, no change asked: four boards shade a two-by-two rectangle,
while the legend says green shows the cage and the text says two by two is
not a valid cage. On "Two by two is too small" that is the point. On the
three rare-corner boards with the rook on b2 the shading is not needed.

## Knight Follow: "Why does the queen always reach a lock?"

### The statements, tested over the whole chase

The program reaches 31,280 positions of the following phase from the legal
starts. I took every White move it permits there and every legal Black
reply.

| Statement in the chapter | Result |
| --- | --- |
| After the queen has restored or kept knight distance, no reply takes Black farther from the corner | true after all 32,184 such moves |
| At most one reply holds the distance | true; one in 24,640 cases, none in 7,544 |
| An inversion brings Black nearer the new corner | true in all 2,176 inversions |
| After an inversion, again no reply goes farther | true |
| The king waits only when it is in the strip the queen's follow would add | true in all 3,416 waits: in 2,416 our king would be inside the new cage, in 1,000 it stands on the queen's square |
| After a wait, no reply goes farther | true in all 3,416 |
| No second king wait on the return run | true: no run of distance-holding replies contains more than one wait or more than one change of direction |
| With Black in the corner, the queen can go straight to a lock | true in all 1,400 such positions; in 448 more she already stands on one |
| The six continuations from Kd2, Qc4 against Kb6 | exactly these six; there is no seventh |

So the distance to the active corner never grows during the chase, and
Black can come closer only a limited number of times. The longest run in
which Black holds the distance has 10 Black moves. One of them, with its
single wait: White Kb1, Qg5, Black Kf8, cage corner a8, distance 5
throughout.

| Move | White | Black |
| --- | --- | --- |
| 1 | Qg6 (restore) | Ke7 |
| 2 | Qf5 | Kd6 |
| 3 | Qe4 | Kc5 |
| 4 | Qd3 | Kb4 |
| 5 | Qc2 | Ka3 |
| 6 | Ka1 (wait; our king stood on b1, the queen's next square) | Kb4 |
| 7 | Qd3 | Kc5 |
| 8 | Qe4 | Kd6 |
| 9 | Qf5 | Ke7 |
| 10 | Qg6 | Kf8 |

On f8 the run is over: the next square in that direction is off the board.

### What the page shows and what the computer shows

| Step of the argument | Shown on the page by geometry | Rests on the exhaustive check |
| --- | --- | --- |
| With the L in place, two replies come closer and one holds | yes, for one L; the other cases follow by turning the board | confirmed in every position |
| Holding the distance means running in one direction, and the board ends | yes | confirmed |
| An inversion brings Black nearer the new corner | yes | confirmed |
| The queen can always restore knight distance when Black has left it | **not stated** | true: the king never waits unless the queen is already at knight distance |
| A wait happens only with our king in the new strip | stated, not derived | true |
| No second wait on the way back | argued in words | true |
| From the corner the queen reaches a lock | stated | true |
| Every start ends in mate | the page says this comes from the check | yes |

The page separates the two honestly in its last sentences. Only the fourth
row is missing.

### Findings

**L1. "Even this reply brings Black closer on the next turn."** Second
diagram, White Kd2, Qb3, Black Ka5, Black to move. The reply ...Ka6 itself
brings Black closer, from 3 to 2. "On the next turn" sent me looking for a
further move. Smallest change: "Even this reply brings Black closer, from 3
to 2."

**L2. The wait example starts after the run it reverses.** Section "What if
our king has to wait?", first diagram, White Ka8, Qb6, Black Kc8, White to
move. The text below speaks of a run that reverses, but the run before the
wait is not shown. Smallest change, one sentence before the diagram: "Black
has just come from d7 to c8, and the queen from c5 to b6. Her next follow
would be a7."

**L3. The argument needs "the queen can always restore", and the page does
not say it.** "When White restores knight distance, the L is in place again
before Black moves." A reader asks: and if she cannot restore? Then the king
would wait with the L broken, and Black could move away. In the method this
never happens. The king waits only when the queen is already at knight
distance (3,416 of 3,416 waits), so the L is in place before every Black
move of the chase. Smallest change: add to the closing paragraph that the
computer check also confirms this.

Answers to the request's questions: I could follow the argument without
counting king moves and without assuming that the cage shrinks. A reader can
explain why a wait reverses the direction (with L2), where the run ends (the
board edge), and how a lock is reached before the corner (five of the six
lines).

## The formal Knight Follow instructions

`d4305108` adds the example "Choosing a following square that keeps the
quarter cage corner". It adds no rule. Checked: with White Kd2, Qb3 against
Kc5 in the following phase the program permits only Qa4 (rule 3.5). In the
repeating line every queen move is legal and ends at knight distance, and
after 8...Kc5 the starting position is back with White to move.

The book's links to the formal instructions are pinned to `384146f1`, which
does not yet contain this example. That is harmless now. It is one more
reason to repoint the links at the release tag, as `PROJECT_DNA.md` already
plans.

## The half-board book

Changed since my last review: the worked answers now have boards, the last
test is called "A friendly test", and "The longest defence" is the final
chapter. The guide text is unchanged apart from that link label. All 14 new answer boards agree with
the program, and the question letters match the answers (A to F, A to I). No
finding.

## Across the three books

| Point | Half-board | Quarter-board | Knight Follow |
| --- | --- | --- | --- |
| Opening sentence, "assumes you know the rules" | yes | yes | yes |
| Guide titled "From any legal starting position" | yes | yes | yes |
| Question letters match answer letters | A–F, A–I | A–H, I–K | A–F, G–H |
| Last chapter "The longest defence" | yes | yes | yes |
| Blue `#003088`, amber `#e68f00` | yes | yes | yes |
| Green rings `#15781b` for moving targets | yes | yes | not used |
| Plum `#79577e` for fixed squares | not used | yes | yes |
| No "yellow" left for the amber shading | yes | yes | yes |
| Worked answers | open section | open section | folded away |
| Counts box | "How long does mate take?" | "How long does mate take?" | "How long can it take?" |

Vocabulary: "restore knight distance", "invert from an edge" and "support
mating square" are used consistently in the Knight Follow book (15, 17 and
10 times; no "regain" and no "support square"). "Shrink" is the word
in both the quarter-board and the Knight Follow book. The half-board book
says "tighten" for its rook move, which fits its different method. The
"two-square" cage is called the target cage in both books that have one.

On a phone the optional explanations stay recognizable: each has the light
bulb and "How it works ·" in its heading, and the lock chapter keeps its
pale background. The board inside "Why invert from an edge?" is small there
(about 130 px), but it can be read.

**X1. Two books show the answers, one folds them away.** In the half-board
and quarter-board books the worked answers stand open directly under the
questions; on a phone answer A begins one screen below question H. The
Knight Follow book puts them behind "Worked answers". The request asks me to
try the exercises "before opening the worked answers", which only works in
the third book. Smallest change, if one behaviour is wanted: fold the answer
sections of the other two books the same way. The print handler already
opens folded sections.

## Codex's reply on K1 to K4

The [reply](../feedback/kqk-knight-follow-island-book-reply.md) matches what
I see in the HTML. The new lesson "Did Black's reply complete the cage?"
shows exactly the decision I met after 1.Qc8+, and both of its boards agree
with the program. Nothing is open there.

## For Daniel's decision

Nothing in the books was changed by this review. Q1 is a wrong square in two
captions. Q2 to Q4, L1 to L3 and X1 are wording and presentation. None
changes a method.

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
