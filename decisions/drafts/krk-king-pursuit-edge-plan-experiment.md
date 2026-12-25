# King-Pursuit edge plan: an experiment

**Edge play of the [daniel](#daniel) design adopted on 2026-12-25** as part of [King-Pursuit with
rook cuts](../krk-king-pursuit-rook-cuts-2026-12-25.md). The other designs were not adopted. This page
records four experimental rule sets built on 2026-12-17 from Daniel's edge plan, and what they
achieve. "Adopted" below means the rules of 15 December ([record](krk-king-pursuit-all-starts.md),
[playing instructions](https://github.com/dlbbld/krk-and-kqk/blob/7925983f260cb198996e0d5a4248144e971393a1/docs/methods/krk-king-pursuit-method.md)).

## The question

In the adopted method the push corner is "the corner on Black's side of the rook", and nothing
looks at the edge Black's king is near. In the longest adopted game (39 White moves, from White
Ka1, Rd1, Black Kc2) the push starts with Black's king on b4, one file from the a-file, yet drives
him six files to h8.

Daniel's lines ([PGN](../evidence/krk-king-pursuit-edge-plan-experiment/games/daniel-lines.pgn))
show a faster plan. After 1.Rf1 Kb3 2.Kb1 Kc3 3.Rf8 Kb3, 4.Rc8 and 5.Rb8 shut Black's king onto
the a-file; our king walks up the a-file and mates on a8 by move 14. After 1.Rh1 Kd3, the rook
steps down (Rh4, Rh3, Rh2) and our king walks along rank 1; mate on h1 by move 13. He expected
the improved method's longest game to be about 25 moves.

The reading Daniel confirmed before the experiment was built:

1. **Rook cut towards the near edge.** The rook takes the line next to Black's king, on the side
   away from the edge he is nearest to, and steps closer line by line (Rc8 then Rb8; Rh4, Rh3,
   Rh2). This leaves Black's king on that edge.
2. **King walk along the edge.** Our king may then walk along the edge towards Black's king
   (Kb1-Kc1-Kd1, Ka2-Ka3-Ka4), an exception to rule 1.3a "King off the edge", until the kings
   stand in opposition with the rook behind. Then phase two runs as adopted, with the push corner
   on that edge.

Both of Daniel's deviations, 1.Rh1 and 4.Rc8, are already permitted by the adopted rule 1.3c; the
39-move game takes the slowest permitted choice at each move. His lines leave the adopted method
right after the cut: 1.3a then demands that our king step off the edge, while Daniel keeps him on it,
with rook steps and the walk along the edge. A KRK tablebase gives the start mate in
13 (only 1.Rd8 keeps that) and the position before move 4 mate in 11, where 4.Rc8 is the only
best move.

## Results

Each design keeps every adopted rule and adds a cut rule to phase one and an edge phase that hands
over to the adopted phase two. The check follows every permitted White move and every legal Black
reply from all 175,168 legal starts; a repetition counts as a failure. "Longest" and "mean" use the
longest permitted game from each start, as in the adopted record.

| Rule set | Starts that always mate | Longest | Mean | Daniel's White moves permitted |
| --- | ---: | ---: | ---: | ---: |
| Adopted method | 175,168 | 39 | 24.9919 | 59 of 83 |
| minimal | 175,168 | 33 | 21.4496 | 74 of 83 |
| daniel | 175,168 | 33 | 22.5408 | 77 of 83 |
| strip | 175,168 | 33 | 21.8595 | 76 of 83 |
| corner | 175,168 | **32** | 22.0188 | 68 of 83 |

None of the four reaches Daniel's expected 25. Against the adopted method, minimal shortens
103,340 starts, leaves 65,248 unchanged and lengthens 6,580 (by at most 7 moves).

Daniel's 83 White moves include the 36 moves of the adopted 39-move continuation from 4.Ra8, which
the edge plan replaces. In minimal, daniel and strip most of the moves not permitted are there; in
corner 7 of 15. In the daniel and strip designs
every move of his two improved lines is permitted except 10.Ka5 in one daniel line, where the
opposition with the rook behind (10.Kb5) is already available.

## Why the longest game stays above 30

In every design the longest games use no edge-plan rule at all. In minimal, daniel and strip our
king starts in a corner with Black's king close by, for example White Ka1, Rd2, Black Kc3; in corner
Black's king starts on d4, e4, d5 or e5. While the adopted set-up runs, Black's
king runs to the centre (Kd4, Ke5). On d4, e4, d5 and e5 he is at least three lines from every edge, so the
edge plan has no strip to shut. The adopted push then drives him the long way.

Letting the cut start with Black's king three lines from an edge failed in every design: a strip four
files wide cannot be closed by our king, Black's king slips past along the far file, and tens of
thousands of positions repeat. Getting near 25 needs a separate treatment of the centre, or a
different choice of push corner in phase one. Both lie outside Daniel's two-step reading.

## Intermediate results

Daniel's two steps alone do not mate from every start. Every design needed further rules to get
there: entry conditions for the cut, keeping our king where Black's king cannot slip past him in the
strip, moving the rook out of reach, and waiting moves. These additions are part of each rule text
below. The steps that failed on the way:

- **First attempts** (`development/first-attempts/`). Edge picture fixed at White's first move by
  Black's nearest edge: only 27,808 starts mate. Edge phase entered from phase one when Black's king
  is within one line of an edge and our king is lower: 30,752 starts mate. In both, Black's king
  leaves the strip before the rook shuts it, and our king, not allowed to move back, cannot follow.
- **Edge rules mixed into phase one without a phase of their own** repeat positions: the adopted
  rules undo the cut whenever Black's king steps away from the edge or between two near edges
  (32,000 to 153,000 starts mate). A separate edge phase, entered by the cut move, removes this.
- **Strips four files wide** (cut with Black's king three lines from the edge): 68,000 to 75,000
  positions repeat, or only 88,468 starts mate. Our king cannot close such a strip.
- **The cut after rule 1.2 instead of before it**: longest 37, because 1.2 starts the long push first.
- **Our king slipping:** without the condition that keeps him on or next to every strip file, a few
  hundred starts repeat; letting him stand on the cut file of a wider strip broke 2,000 starts.
- **Corner preferences in 1.2, 1.5 and 1.6 alone**, without a cut: longest still 39.
- **Turning the push** (the rook jumps to the other side of Black's king) without the opposition:
  107,040 starts mate.
- Variants that mate everywhere ended between 32 and 37; the four designs above are the best of each
  approach.

The development files, with the code of every version and the run logs, are in
[development](../evidence/krk-king-pursuit-edge-plan-experiment/development/), and the four designers'
and four rebuilders' full answers are in
[agent-results.json](../evidence/krk-king-pursuit-edge-plan-experiment/development/agent-results.json).
These files keep the paths they ran with; `designs/` and `checks/` are the runnable copies.

## Independent rebuilds

For each design a separate agent wrote its own program from the rule text alone, without the
designer's code, and solved all starts.

| Rule set | Rebuild, literal reading | Rebuild, designer's reading | Cause of the difference |
| --- | --- | --- | --- |
| minimal | 175,168 / 33 / 21.4496 | same | none |
| daniel | 175,168 / 33 / 22.6857 | 175,168 / 33 / 22.5408 | 1.2E "move the rook to the cut file": may a rook already on it slide along it? |
| strip | 175,168 / 33 / 21.8378 | 175,168 / 33 / 21.8595 | 1.E b "Otherwise": after a, or only if the rook is not on the cut file? |
| corner | 150,268 / 31 / 21.5598 | 175,168 / 32 / 22.0188 | C2 "between", C5 "lowest square", 1.C with no cut-phase move |

With the designer's reading each rebuild gives the same number of moves for every start as the
design. The rule texts below state the designers' readings, so they and the programs agree. For
corner, the literal wording leaves 24,900 starts without a sure mate: 16 positions have no move (for
example White Kf8, Rg7, Black Kh8), and even with 1.C passing on to 1.2 there, 24,884 starts can
reach a repetition.

## A longest game

The 33-move game of minimal, from White Ka1, Rd2, Black Kc3. Black runs to the centre and the edge
plan never applies.

```pgn
[FEN "8/8/8/8/8/2k5/3R4/K7 w - - 0 1"]

1. Rf2 {1.3c} Kb3 2. Kb1 {1.3b} Kc3 3. Rf8 {1.3d} Kd4 4. Kc2 {1.3a} Ke5 5. Rb8 {1.6} Kd5 6. Rb1 {1.5} Kd4 7. Kd2 {1.2} Kc4 8. Rb2 {2.5} Kc5 9. Kc3 {2.3} Kd5 10. Kd3 {2.3} Kc5 11. Rb1 {2.5} Kc6 12. Kc4 {2.3} Kd6 13. Kd4 {2.3} Kc6 14. Rb2 {2.5} Kc7 15. Kc5 {2.3} Kd7 16. Kd5 {2.3} Kc7 17. Rb1 {2.5} Kd7 18. Rc1 {2.4} Ke7 19. Ke5 {2.3} Kd7 20. Rc2 {2.5} Ke7 21. Rd2 {2.4} Kf7 22. Kf5 {2.3} Ke7 23. Rd1 {2.5} Kf7 24. Re1 {2.4} Kg7 25. Kg5 {2.3} Kf7 26. Re2 {2.5} Kg7 27. Rf2 {2.4} Kh7 28. Kh5 {2.3} Kg7 29. Rf1 {2.5} Kh7 30. Rg1 {2.4} Kh8 31. Kg6 {2.2} Kg8 32. Rf1 {2.4} Kh8 33. Rf8# {2.1} 1-0
```

Longest games of all four designs are in [games](../evidence/krk-king-pursuit-edge-plan-experiment/games/).

## The rule texts

All four keep the adopted definitions and rules 1.1 to 1.6 and 2.1 to 2.5 word for word, except that
corner adds preferences to 1.2, 1.5 and 1.6. "Use the
first rule that supplies a move", "if it supplies several, any may be chosen" and "phases go forward
only" still hold. The order is phase one, then the edge phase (optional), then phase two. Pictures
follow the adopted board picture of a file push with push corner h8: the edge chosen is file h.

### minimal

**Edge picture.** Turn or mirror the board so that the chosen edge is file h and our king stands on
a lower rank than Black's king. "Not moving back" means, as in a file push: up, diagonally up, or one
square to the right.

Phase one: 1.1, then the new 1.E, then 1.2 to 1.6.

- **1.E Cut towards the edge.** Use this rule if there is an edge picture in which Black's king is on
  file f, g or h, our king is lower than Black's king, and our king stands to the right of the file
  directly left of Black's king. Exception: if Black's king is on file f and our king on file h, our
  king must be at least four ranks lower. Then:
  - if the rook already stands on the file directly left of Black's king, the edge phase begins in
    this picture: choose this move there;
  - otherwise, if the rook can move along its rank to that file, play that move. The edge phase
    begins and keeps this picture until phase two.

  If several edge pictures qualify, a move from any of them may be chosen. If neither bullet supplies
  a move, go on to 1.2.

Edge phase (the picture stays fixed):

- **E1 Mate.** If a move mates, play it.
- **E2 Start the push.** If the kings stand in opposition, our king below, with the rook behind our
  king, the push has begun: go to phase two now and choose this move there. Otherwise, if our king
  can move into that opposition without moving back so that the rook is behind him after the move,
  play that move; phase two begins. Phase two is a file push with push corner h8 of the picture, on
  the edge that 1.E chose.
- **E3 Rook beside Black.** If the rook is not on the file directly left of Black's king, move it
  along its rank to that file. Do this only if our king stands to the right of that file, or if
  Black's king is on file h and our king stands on that file below the rook.
- **E4 Walk along the edge.** Move our king, without moving back, to a square to the right of the
  rook's file. This is the exception to 1.3a. If the rook is on file e, our king may move only onto
  file g: up, diagonally up, or one square sideways from f or h.
- **E5 Rook away.** Move the rook along its file to a square as far from Black's king as possible,
  counting files plus ranks.

### daniel

**Edge picture** as in minimal; if two edges are equally near, either picture may be used. The move
that enters phase E fixes the picture until phase two. **Cut file:** the file directly left of
Black's king. **Strip:** the files right of the rook's file, up to file h.

Phase one: 1.1, then the new 1.2E, then 1.2 to 1.6.

- **1.2E Cut towards the edge.** This rule applies only if Black's king is on file f, g or h of the
  edge picture and our king is on a lower rank. Two more conditions must hold:
  - (i) our king stands on Black's king's file or to its right; if Black's king is on file h, our
    king may also stand on g1;
  - (ii) our king is on file g or h, not left of Black's king's file and at most one file to its
    right; or our king is on rank 1 and Black's king on rank 4 or higher; or our king is on Black's
    king's file, at least two ranks lower.

  Then move the rook to a square of the cut file; a rook already on the cut file may move along it.
  The rook must land at least three ranks from Black's king, or next to our king. If our king stands
  on the cut file (g1), the rook must land above him. This move begins phase E.

Phase E:

- **E.1 Mate.**
- **E.2 Start the push.** If rule 1.2 applies (either bullet, and as there, not while Black's king is
  in a corner), play as 1.2 says. Phase two continues with the push that rule begins.
- **E.3 Corner.** If Black's king is on h8, move our king to g6 if he can.
- **E.4 Rook out of reach.** If Black's king is next to the rook and our king is not, move the rook
  down its file as far as it can go. If that move is not permitted or not possible, move it up its
  file as far as it can go.
- **E.5 Rook closer.** If the rook is not on the file directly left of Black's king, move it to any
  square of that file. That file must be file e or further right, and our king must stand to the
  right of it; if that file is g, our king may also stand on g1 with the rook above him.
- **E.6 King walk.** Only if Black's king is on rank 3 or higher. The target is two ranks below
  Black's king, two files right of the rook (file h if that is off the board). Move our king to the
  square nearest the target, counting files plus ranks, if it is nearer than his own. He may not move
  down, must stay below Black's king's rank, and must stay in the strip: on rank 1, or on a file from
  which he is on or next to every file of the strip. This is the exception to 1.3a.
- **E.7 Wait.** If the rook is below our king's rank, move it one square along its file, staying
  below our king's rank. If it has no such square and stands directly below him, move it one square
  up, level with our king. Otherwise move the rook along its file as in E.4. If none of these moves is
  permitted, move it one square down its file, or else one square up.

### strip

**Edge picture** as in daniel. **Cut file** as in daniel. **Strip:** the files right of the cut file,
up to file h, 1 to 3 files wide. Our king **guards the strip** when every strip file is his own file
or next to it: file h for a 1-file strip, g or h for a 2-file strip, g for a 3-file strip; with the
rook on file g above him, our king on g also guards a 1-file strip. **Walking file:** h for a strip of
1 or 2 files, g for 3 files.

Phase one: 1.1, then the new 1.E, then 1.2 to 1.6.

- **1.E Cut towards the near edge.** Black's king is at most two lines from his nearest edge (not on
  d4, e4, d5 or e5), and in an edge picture (i) our king is in the strip, at least two ranks below
  Black's king, and (ii) if our king does not guard the strip, Black's king is more than two ranks
  above our king or on our king's file.
  - a. If the rook already stands on the cut file, the edge plan has begun: go to phase E in this
    picture now and choose the move there. When our king does not guard the strip, the rook must
    also be at least three ranks from Black's king or next to our king.
  - b. If the rook is not yet on the cut file, move it to any square of the cut file. When our king
    does not guard the strip, the square must be at least three ranks from Black's king. Phase E
    begins with this move.

Phase E:

- **E1 Mate.**
- **E2 Start the push**, only when the rook is on file g. a. If Black's king is on h8, move our king
  to g6 if he can; the push begins. b. If the kings stand in opposition, our king below, with the rook
  below our king's rank, the push has begun: go to phase two now and choose the move there. c. If our
  king can move into the opposition below Black's king without moving back, with the rook below his
  new rank, do so; after Black's reply continue in phase two. The push is a file push with push
  corner h8 of the picture.
- **E3 Rook closer.** If Black's king is not on the file next to the rook on the strip side, and our
  king is to the right of that file, move the rook one file along its rank onto that file. The same
  applies when that file is g, Black's king is on h and our king is on g below the rook.
- **E4 Guard the strip.** If our king does not guard the strip, move him to file g, on his own rank
  or one rank up, and at least two ranks below Black's king.
- **E5 Rook away.** If Black's king is next to the rook and our king is not, move the rook along its
  file to a square on or below our king's rank. If no such move is permitted, move it along its file
  to the square farthest from Black's king in ranks.
- **E6 King to the walking file.** If our king is not on the walking file, move him onto it, on his
  own rank or one rank up, and at least two ranks below Black's king.
- **E7 Walk.** If our king is on the walking file and Black's king is at least three ranks above him,
  move our king one rank up along that file. This is the exception to 1.3a.
- **E8 Rook down.** If the rook is above our king's rank, move it along its file to a square on or
  below our king's rank.
- **E9 Wait.** Move the rook one square along its file, staying on or below our king's rank. If no
  such move is permitted, move it along its file to the square farthest from Black's king in ranks.

### corner

**Distance to an edge:** the number of lines between Black's king and that edge. **Nearest edge:** an
edge at the smallest distance; there may be two. **Cut:** the rook stands on the line parallel to an
edge, directly next to Black's king, on the side away from that edge (the cut edge). **Cut picture:**
the cut edge is file h; the files between the rook's file and file h form the strip; our king's side
of Black's king is "below". **Opposition square:** a square on Black's king's file, two ranks above or
below him, not on rank 1 or 8 of the picture.

Phase one: 1.1, then the new 1.C, then 1.2 to 1.6 with preferences.

- **1.C Cut towards the near edge.** Only if Black's king is at most two lines from his nearest edge.
  Consider each nearest edge that our king is at least as near to as Black's king. If the rook already
  stands on the line next to Black's king, on the side away from such an edge, the cut has begun: go
  to the cut phase now and choose this move there. Otherwise move the rook along its file or rank onto
  that line, if that move is permitted; after Black's reply continue in the cut phase. If the cut
  phase supplies no move, go on to 1.2.
- **1.2** as adopted. If it supplies several moves, play one whose push corner lies on an edge nearest
  to Black's king, if there is one.
- **1.5** as adopted. Prefer a rook square where the corner on Black's side of the rook lies on an edge
  nearest to Black's king.
- **1.6** as adopted. Prefer a square that is not on Black's king's file or rank and whose corner on
  Black's side lies on an edge nearest to Black's king.

Cut phase:

- **C0 Mate.**
- **C1 Start the push.** If our king can move onto the opposition square on his side of Black's king
  without moving away from Black's rank, with the rook on a rank beyond that square, play that move. It
  begins a file push whose push corner is the corner of the cut edge beyond Black's king; continue in
  phase two after Black's reply. If our king already stands on such a square with the rook behind him,
  the push has begun: go to phase two now and choose this move there.
- **C2 Rook closer.** If Black's king is not on the file directly right of the rook, move the rook
  along its rank to that file, if our king then stands right of that file, or on that file with the
  rook on Black's side of him. If that square is occupied by our king, move the rook along its file to
  the square farthest from Black's king (files plus ranks).
- **C3 Into the strip.** If our king stands on the rook's file, move him to any square right of it.
- **C4 Walk along the edge.** Only if our king is right of the rook's file and not on Black's king's
  rank. Move our king, staying right of the rook's file, to the square that improves most: (a) in a
  strip three files wide, nearer to its middle file; (b) nearer to the nearest opposition square,
  counting files plus ranks. This is the exception to 1.3a.
- **C5 Rook behind.** If our king is right of the rook's file and below Black's king, and the rook is
  not below our king's rank, move the rook along its file to the lowest available square below our
  king's rank.
- **C6 Wait.** If our king is below Black's king and the rook is below our king, move the rook along
  its file to another square below our king's rank, the one farthest from Black's king.
- **C7 Rook away.** Move the rook along its file to the square farthest from Black's king (files plus
  ranks), keeping the cut. If our king stands on the rook's file, the rook stays on Black's side of
  him.

## Reproduce

The [evidence folder](../evidence/krk-king-pursuit-edge-plan-experiment/) holds the four designs
(`designs/`), the four independent rebuilds (`checks/`), the solver (`harness.py`, built on the
adopted [checker](../../tools/checks/krk_king_pursuit_all_starts.py)) and the games. From that folder,
with Python and `python-chess` installed, each run takes about a minute:

```sh
python run.py designs/minimal.py
python run.py checks/daniel.py entry_from_cut=1
python run.py checks/strip.py B_AFTER_A=0
python run.py checks/corner.py c2_blacks_side=1 c5_below_king=1 oneC_fallthrough=1
```

Without the options, the rebuilds use their literal readings and give the left-hand column of the
rebuild table.
