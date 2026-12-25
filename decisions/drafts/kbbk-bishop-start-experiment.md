# KBBK Central Pair: a simple start with the bishops alone (experiment)

**EXPERIMENT, not adopted.** The [playing instructions](../../docs/methods/kbbk-central-pair-method.md),
the program in `kbbk/` and all definitions are unchanged. This page records what was tried on
25 December 2026 and what came out. Whether any of it becomes a rule is Daniel's decision.

## The question

Is there an easy start for KBBK Central Pair in which only the bishops move, until they stand on
the correct central pair, while our king stays where it started? The present phase one has 14 rules
and sometimes moves our king first. The yardstick is a person at the board: few rules, each one
visible on the board.

## The answer in short

Yes, as long as our king does not stand close to the centre. **Two rules** are enough when our king
stands on the edge or one square from it: go to the far corner, then occupy the centre. They work in
every one of these starts that bishops alone can solve, against every defence and whichever permitted
move we choose. The present phase one succeeds from every start, but only with the help of king moves.

| Our king | Starts | Bishops alone can do it | The two rules always do it |
| --- | ---: | ---: | ---: |
| on the two outer rings (48 squares) | 1,877,000 | 1,871,064 | **1,871,064** |
| on the third ring (the 12 squares around the centre) | 467,392 | 467,392 | 388,384 |
| in the centre (4 squares) | 159,120 | 90,216 | 14,232 |
| all | 2,503,512 | 2,428,672 | **2,273,680 (90.8 %)** |

On the third ring our king gets in the way of the bishops. [Five rules](#our-king-on-the-third-ring-five-rules)
that take our king into account solve all of those starts too. For our king in the centre no simple
start was found, and in 43 out of 100 of those starts bishops alone cannot do it at all.

## The start

Only the bishops move. Our king stays where it is.

**Words**

- **Long diagonal.** The dark-squared bishop's is a1-h8, the light-squared bishop's a8-h1. A bishop
  that does not stand on its own long diagonal is *off* it. Only the square counts, not whether our
  king stands in the way.
- **Far corner.** The end of a bishop's long diagonal that is farther from Black. If both ends are
  equally far, both count: of the squares the bishop can choose from, take the one nearest to either
  end.
- **Beside it.** The two diagonals of the same colour next to the long diagonal: a3-f8 and c1-h6
  beside a1-h8, a6-f1 and c8-h3 beside a8-h1. The bishop may also slide along the one it stands on.
- **Next to Black.** One king step from Black, also diagonally, even if our king guards the bishop.
- **Near and far** are judged by eye, in a straight line, not in king steps.

**Before every move**

- Look where Black stands now. If the bishops stand on the correct pair for that square, the start is
  over.
- Only safe moves count: after a safe move Black can take neither bishop and is not stalemated. A
  square that a bishop can reach only by an unsafe move counts as out of reach.

Then use the first rule that gives a safe move. If it gives several, any of them will do. After Black's
reply begin again.

1. **Go to the far corner.** Take a bishop that is off its long diagonal, or next to Black; if both
   are, either one. Move it as near to its far corner as possible: on its long diagonal if it can get
   there, otherwise on a diagonal beside it, otherwise anywhere.
2. **Occupy the centre.** Move a bishop to a central square: of all the central squares the two
   bishops can get to, the one farthest from Black.

To remember it: *far corner, then centre*. "Far corner" and "beside it" are working words of this
page, not terms of the method.

## Compared with the present phase one

| Rules used | Number | Always | Only with the right choice | Of "always": needs an early mate | Most bishop moves | Longest whole game |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Present phase one | 14 | 2,020,488 (80.7 %) | 11,344 | 22,240 | 9 | 32 with its king moves |
| Present phase one without its three king rules | 11 | 2,310,792 (92.3 %) | 10,704 | 37,304 | 11 | not measured |
| **The two rules** | **2** | **2,273,680 (90.8 %)** | 36,480 | 3,232 | 15 | 36 |
| The five rules below | 5 | 2,353,784 (94.0 %) | 1,200 | 2,640 | 11 | 32 |
| Any bishop moves at all | | 2,428,672 (97.0 %) | | | 14 | |

"Always" counts the starts in which every permitted choice works against every reply. A captured
bishop, stalemate, or a position Black can repeat is a failure, and here so is a king move before the
pair stands. A mate by a bishop on the way counts as success; the starts that need one are listed
separately. The drawn starts and phase zero are left out. Turned and reflected positions count separately.

**The table compares only what the bishops do alone.** The present phase one may also move our king,
and permits it at once in 408,368 starts. With its king moves it succeeds in all 2,503,512 starts, in
at most 12 White moves.

The two rules are easy, not fast. Averaged over the 2,273,680 starts they always solve, their longest line
takes 4.3 bishop moves. It takes at most seven in 93.7 % of these and 15 at worst. Whole games, with the
later phases of the draft unchanged, become about one move longer: from the same starts the longest games
average 25.2 moves instead of 24.2, and the longest of all takes 36 instead of 32.

Phase zero is not needed before the two rules or the five rules. They succeed in all its 96 starts.

## Why it works

The backward search works back from the finished pair and finds the best bishop play from every start,
whatever the rules. A bishop is *in place* here when it stands on its long diagonal and our king does not
shut it off from the centre. A mate by a bishop on the way counts as success here too.

- Both bishops can be in place after at most seven moves, and after three or fewer in 90.9 % of all
  starts. The only exception is a bishop shut in the corner behind our king.
- Take the starts that bishops alone can solve. If a bishop can step into place safely, doing so keeps
  the pair within reach in 99.0 % of them, and in 94.4 % one such step is a best move.
- If both bishops are in place in such a start, there is always a safe central square, and going to the
  one farthest from Black is a best move in 87.6 %.

So the start has two halves. With our king on the outer rings the two rules bring both bishops into place
in at most 12 moves, wherever bishops alone can do it. From there the pair stands after at most five more,
and no bishop leaves its long diagonal again.

## What each phrase is worth

Each line changes one thing in the two rules.

| Change | Always |
| --- | ---: |
| none | 90.8 % |
| rule 1 does not mention "next to Black" | 75.8 % |
| rule 1 without "on a diagonal beside it" | 86.0 % |
| rule 1 without "otherwise anywhere" | 89.0 % |
| rule 1 only says "as near to its far corner as possible" | 38.8 % |
| rule 1: any square of the diagonal, no far corner | 41.9 % |
| rule 1: as far from Black as possible instead of the far corner | 88.6 % |
| both corners equally far: choose one of them freely | 90.0 % |
| rule 1: a bishop that can reach its long diagonal goes first, then one that can get beside it | 91.2 % |
| rule 2: any central square | 7.3 % |
| rule 2: each bishop compares only its own central squares | 7.4 % |
| rule 2: farthest by files plus ranks | 21.8 % |
| rule 2: a square of the far pair first, then farthest by files plus ranks | 90.8 % |
| rule 2 before rule 1 | 21.7 % |
| both rules: near and far counted in king steps | 86.7 % |
| rule 1 by files plus ranks, rule 2 as in the line with the far pair | 90.8 % |

- **The far corner and the farthest central square carry the start.** Rule 2 must compare the central
  squares of both bishops.
- **Two equally far corners** happen when Black stands on the other long diagonal. A player who then
  picks a corner freely can fail in 12,200 starts with our king on the outer rings.
- **King steps are the wrong way to count.** They make too many central squares equally far in rule 2.
  Then 99,480 starts with our king on the outer rings can fail, for example with our king on d1.
- **Rule 2 can also be said in the words of the method:** a square of the far pair if possible, and of
  several squares the one at the greatest distance from Black. This permits exactly the same moves in
  every start. Nothing in rule 2 then depends on the eye. Rule 1 may use files plus ranks as well, with
  the same result.
- **The near pair can be left out.** A player who knows only the far pair, and plays on when the near pair
  stands, succeeds in the same starts with our king outside the centre, still in at most 15 moves.
- **An order for the bishops**, first one that can reach its long diagonal, then one that can get beside it,
  is a little more to remember. It brings the most bishop moves down from 15 to 12 and the longest whole
  game from 36 to 33.

## Our king on the third ring: five rules

Close to the centre our king can shut a bishop off on its long diagonal, or stand on a diagonal beside
it. These five rules take that into account. The words and "Before every move" stay the same, with one
more word:

- **Shut in.** A bishop on its long diagonal is shut in if it cannot get to any central square along
  that diagonal because our king stands in the way or on that square. A bishop in the centre is never
  shut in. Black's king does not matter here.

1. **Free a shut-in bishop.** Move a bishop that is shut in as near to the middle of the board as
   possible.
2. **Long diagonal.** Move a bishop that is off its long diagonal, or next to Black, to its long
   diagonal, but not to a square where it is shut in.
3. **Beside it.** Move such a bishop to a diagonal beside its long diagonal, if our king does not stand
   on that diagonal and the bishop could go on from there to its long diagonal with its next move
   without being shut in there. (The square it would go on to must be empty. It does not matter whether
   Black guards it.)
4. **Anywhere.** Move such a bishop to any square.
5. **Occupy the centre.** As in the two rules.

In rules 2, 3 and 4 the bishop goes as near to its far corner as possible. If a rule fits both bishops,
either may go first.

They always succeed in 2,353,784 starts (94.0 %). That is **every start with our king outside the four
central squares that bishops alone can solve**, and 15,328 with our king in the centre. The start takes
at most 11 bishop moves and the whole game at most 32, as many as with the present method. The price is
that the rules now talk about our king. One AI reader found the two rules easy to remember and these five
hard ([answer](../evidence/kbbk-bishop-start-experiment/independent/readers-verdict.txt)). No person has
tried either.

## Our king in the centre

Our king then stands on one of the four squares the bishops need, so two of the four pairs are out of
reach. From 68,904 of the 159,120 starts bishops alone cannot force a pair. In the other 90,216 starts
they can, but no simple rule was found. The two rules always succeed in 14,232 of them.

## Where it fails

The two rules fail, or can fail after an unlucky choice, in 229,832 starts.

**Impossible with bishops alone.** The backward search shows that Black can always avoid the pair. In all
of these starts our king stands on a long diagonal.

A bishop is shut in the corner behind our king on b2, b7, g2 or g7 (5,936 starts):

```
8/8/8/8/8/8/1K6/BB1k4 w - - 0 1
```

Our king stands in the centre (68,904 starts):

```
8/8/8/8/3K4/k7/8/BB6 w - - 0 1
```

**Possible with bishops alone, but the two rules can fail.** The five rules solve all of these starts with
our king on the third ring.

Our king on the third ring (79,008 starts). Here our king shuts in the b2 bishop, and the other bishop
goes back and forth between e4 and d5 ([line](../evidence/kbbk-bishop-start-experiment/games/fails-king-c3.pgn)):

```
8/8/8/8/4B3/2K5/1B6/3k4 w - - 0 1
```

Here our king blocks the diagonal a6-f1, and the light-squared bishop goes back and forth between c4 and b5
([line](../evidence/kbbk-bishop-start-experiment/games/fails-king-d3.pgn)):

```
8/8/3k4/8/2B5/3K4/8/B7 w - - 0 1
```

Here no rule gives a safe move. Our king shuts in the b2 bishop, and Black would take the other bishop on e4,
the only central square it can go to:

```
8/8/8/3B4/8/2K1k3/1B6/8 w - - 0 1
```

From 5,568 of these starts, all with our king on c3, c6, f3 or f6, a permitted line can even reach a drawn
position. Here our king shuts in the a1 bishop, so the other bishop goes to d5. Black steps to b1 and attacks
the a1 bishop, and the only move that saves it, Bb2, stalemates Black
([line](../evidence/kbbk-bishop-start-experiment/games/fails-king-c3-draw.pgn)):

```
8/8/8/8/4B3/2K5/8/B1k5 w - - 0 1
```

Our king in the centre (75,984 starts). No simple rule was found
([line](../evidence/kbbk-bishop-start-experiment/games/fails-king-d4.pgn)):

```
8/8/8/8/3K4/8/8/BBk5 w - - 0 1
```

## Few rules or a higher share

Other ideas were measured in the same way. "Missed" counts starts that bishops alone can solve.

| Rules | Idea | Always | Missed, king on the outer rings | Missed, king on the third ring | Most bishop moves |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | most points: three for a bishop in the centre, two for one in place, one for one that looks at the centre from elsewhere | 91.0 % | 52,136 | 35,568 | 10 |
| **2** | **far corner, then centre** | **90.8 %** | **0** | 79,008 | 15 |
| 2 | look at as many central squares as possible | 91.9 % | 34,528 | 26,248 | 9 |
| 3 | most points, with a rule for lining up | 93.0 % | 24,680 | 14,776 | 11 |
| 4 | far corner, then centre, in a fixed order | 91.2 % | 0 | 68,848 | 12 |
| 4 | long diagonal; line up at a square three king steps from Black; come closer; centre | 91.9 % | 0 | 52,304 | 13 |
| 4 | far corner, then centre, with three phrases about our king | 93.6 % | 0 | 9,736 | 11 |
| 4 | line up, with three phrases about our king | 94.0 % | 0 | 88 | 15 |
| **5** | **the five rules above** | **94.0 %** | **0** | **0** | 11 |
| 11 | present phase one without its king rules | 92.3 % | 1,400 | 49,432 | 11 |

The share alone does not separate the ideas: more rules bring about three more points in a hundred. What
counts for a player is the zero in the fourth column. With our king on the edge or one square from it, the
two rules can be trusted wherever bishops alone can do it. The texts of the nine new sets of rules are in
[rules.txt](../evidence/kbbk-bishop-start-experiment/results/rules.txt).

Ideas that led to nothing simpler: first a wall of two neighbouring bishops, waiting moves and checks, and
lists made for our king in the centre.

## Side experiment: another first target

A side experiment only; the goal stays the central pair. Suppose the start may end as soon as the two bishops
stand side by side on any rank or file, neither of them at its end, and shut Black in on one side of them.
With best play the bishops reach that from 2,497,576 starts (99.8 %), our king in the centre included: in at
most four moves if any room for Black will do, and in at most seven if Black may keep twelve squares at most.
Only the starts with the bishop shut in the corner stay impossible. The two rules gain little from this target
(2,287,632 starts), so it would need rules of its own. The later phases, which begin at the central pair, would
have to be written again.

## Example game

Rank play: the bishops cage Black towards rank 8. The start takes five bishop moves. Rule 1 goes to the long
diagonal, beside it and to the long diagonal, then rule 2 follows twice. From move 6 the draft's later phases
continue. No permitted line from this start lasts longer.

```
[Event "KBBK bishop-only start (experiment)"]
[Site "?"]
[Date "????.??.??"]
[Round "?"]
[White "King and two bishops"]
[Black "Lone king"]
[Result "1-0"]
[FEN "8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1"]
[SetUp "1"]

1. Bb2 { Start 1 Go to the far corner, to its long diagonal } 1... Kf3 2. Ba6
{ Start 1 Go to the far corner, to a diagonal beside it } 2... Ke4 3. Bb7+
{ Start 1 Go to the far corner, to its long diagonal } 3... Kf5 4. Bd4
{ Start 2 Occupy the centre } 4... Ke6 5. Be4 { Start 2 Occupy the centre } 5... Kd6 6.
Kf2 { 2.1 Approach c5 or f5 } 6... Ke6 7. Kf3 { 2.1 Approach c5 or f5 } 7... Kd6 8. Kf4
{ 2.1 Approach c5 or f5 } 8... Ke6 9. Kg5 { 2.1 Approach c5 or f5 } 9... Kd6 10. Kf5
{ 2.1 Approach c5 or f5 } 10... Ke7 11. Be5 { 2.5(1) Cross with the first bishop }
11... Kd7 12. Bd5 { 2.5(2) Complete the central pair on rank five } 12... Ke7 13. Kg5
{ 3.1 Wait beside the pair } 13... Kd8 14. Kf6 { 3.2 Take the lead } 14... Kd7 15. Kf7
{ 3.3 Step to the seventh rank } 15... Kd8 16. Bc6 { 3.4(1) Raise the first bishop }
16... Kc8 17. Bd6 { 3.4(2) Complete the pair on rank six } 17... Kd8 18. Ke6
{ 4.3 Walk behind the bishops } 18... Kc8 19. Kd5 { 4.3 Walk behind the bishops } 19...
Kd8 20. Kc5 { 4.3 Walk behind the bishops } 20... Kc8 21. Kb5
{ 4.4 Wait on the fifth rank } 21... Kd8 22. Kb6 { 4.5 Step alongside the pair } 22...
Kc8 23. Be7 { 4.7(1) Move to e7 } 23... Kb8 24. Bd7 { 4.7(2) Move to d7 } 24... Ka8 25.
Ka6 { 4.7(3) Move to a6 } 25... Kb8 26. Bd6+ { 4.7(4) Check on d6 } 26... Ka8 27. Bc6#
{ 4.7(5) Mate on c6 } 1-0
```

The [games folder](../evidence/kbbk-bishop-start-experiment/games) also holds the longest start (15 bishop
moves), a game with the five rules and the failing lines.

## Checks

- **The aim and the starts are the project's own.** The correct pair, the drawn starts and phase zero come
  unchanged from the program in `kbbk/` and from `tools/checks/kbbk_bishops_only.rs`.
- **Two searches agree.** The experiment works with ten squares of our king and counts their turned and
  reflected copies. The project's own search over all 64 squares gives the same totals for all nine new sets of rules
  ([check.txt](../evidence/kbbk-bishop-start-experiment/results/check.txt)).
- **A control for the present method.** The same program reproduces the sum of the longest games over all
  2,503,608 winning starts, 60,768,752, from the
  [audit of 22 December](../evidence/kbbk-six-square-entry-2026-12-22/audit.tsv).
- **Rebuilt from the text alone.** Two AI agents were given only the
  [text](../evidence/kbbk-bishop-start-experiment/independent/FINAL.md). One wrote a C program, the other a
  Python program, each with its own rules of chess and its own search. Both reproduce every total for the
  starts, for what bishops alone can do, for the two rules and for the five rules. Changed copies of both also
  gave the figure for king steps.
- **Played out with python-chess.** A third program, written from an earlier wording of the same two rules,
  played them for every square of our king: 2,273,680 starts always succeed, the longest in 15 moves
  ([result](../evidence/kbbk-bishop-start-experiment/independent/python-chess/result.tsv)).
- **By hand.** Two AI readers chose their moves in 34 positions, many of them traps, from slightly earlier
  wordings of the same rules: 24 with the two rules, 10 with the five. All 34 answers agree with the program
  ([answers](../evidence/kbbk-bishop-start-experiment/independent/readers.tsv)).
- **The failing lines** were replayed with python-chess. In each circle the same position comes back.

Not checked: no person has played this start yet. The whole-game figures rest on the draft's later phases
as the present program plays them.

## Open for Daniel

1. **Is this the start to go on with?** The next step would then be a draft of phase one built on it.
2. **Our king on the third ring:** take the five rules, or handle these starts in another way?
3. **Our king in the centre, and the bishop shut in the corner:** bishops alone cannot always do it. In all
   74,840 impossible starts our king stands on a long diagonal. The present rule 1.2 steps off it at once in
   67,064 of them. This experiment allowed no king move, so it cannot say what one would bring here.
4. **Rule 2** by eye, or in the method's words with the far pair and the distance? The moves are the same,
   and the method's words cannot be mistaken for king steps.
5. **Which bishop first:** free choice, or first one that can reach its long diagonal, then one that can get
   beside it? Below, neither can reach it. With free choice we may also play Bh4, and the start can take 15
   moves. With the order the b1 bishop goes first, to d3 or f5, and the start takes at most 10.

   ```
   8/8/8/8/8/5k2/3K4/1B2B3 w - - 0 1
   ```

6. **A mate in one** by a bishop: the two rules do not look for it. The present rule 1.1 does. Here the two
   rules play Ba1, although Bd5 is mate.

   ```
   6k1/6B1/6K1/8/8/5B2/8/8 w - - 0 1
   ```

7. **Names** for the far corner, the diagonals beside the long one and, with the five rules, a bishop that is
   shut in. The method already uses "beside" for the eight squares beside the centre.

## Reproduce

Base: commit `55531493`, source identity of the KBBK program `9536ac47f55cef86`. The
[evidence folder](../evidence/kbbk-bishop-start-experiment) was committed as `8b8e5fa584cc40b184853d362156cf7f9fba4fe9`. In it,

```
PYTHON=<a Python with python-chess> ./run.sh
```

builds the program and writes every file in `results/` and `games/` again in under a minute. It stops if the
project's own search disagrees. The independent programs are in `independent/`, each beside its output.
