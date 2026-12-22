# The KBBK Central Pair method

© 2026 Daniel Bächli. Instructions licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Development draft.** We play White's king and two bishops on opposite
colours against Black's lone king. White moves first. Start with a fresh
halfmove clock and no previous occurrences of the position.

**Open phase-one problem.** Our goal is to set up the central pair
using only bishop moves. The current draft still allows king moves in
rules 1.2, 1.8 and 1.9, and sometimes a king move gives mate under 1.1.
These are unresolved cases. With our king in a corner, every line
now reaches the pair or an earlier bishop mate before our king moves.
Phase zero is a separate finish.
See the [bishop-only check](../../decisions/kbbk-six-square-entry-2026-12-22.md).

The [development check](../../decisions/kbbk-six-square-entry-2026-12-22.md) found a
maximum of **32 White moves** over all winning starts, all permitted
White choices and every legal Black reply. That result includes the
draft's phase-one king moves. Among lines reaching the central pair
with bishops alone, the [longest games](examples/kbbk/bd6.pgn) take
**30 White moves**.

## Plan of play

First look for the [short corner finish](#phase-zero-a-short-corner-finish).
If it applies, mate takes five or six moves. Otherwise follow the plan below.

**Take the long diagonals, occupy the centre, then bring up the king.**
Each bishop has two central squares on its long diagonal. If Black
denies one, look for a route to the other. The central pair encloses
Black in one of four triangles. The king helps the bishops advance.
Remember **12 → 6 → 2**. If the bishops already hold six squares,
start at six.

- If Black runs past our king towards the other corner, follow and mate.
- If Black stays in the last cage, leave the bishops still while our king
  walks across. In the [corner game](examples/kbbk/corner.pgn) the last
  four moves are **Bd7, Bc5, Bd6+, Bc6#**.

The plan follows Jerry's [Checkmate with Two Bishops](https://youtu.be/uimbIq9h_7A)
for ChessNetwork. Start with his picture if you want to see the idea
before studying the rules for arbitrary starting positions.

| Our bishops | Black's cage in the corner game | Where our king is heading |
| --- | --- | --- |
| d4, e4 | d6–e6, c7–f7, b8–g8 | f5 |
| c5, d5 | c7–d7, b8–e8 | e6 |
| b6, c6 | b8, c8 | a6 |

A cage lists the squares inside the bishop diagonals. Our king can take
away more squares. Black still moves only one step at a time.

## Definitions

**Long diagonals.** The dark-squared bishop uses a1–h8, through d4 and
e5. The light-squared bishop uses a8–h1, through d5 and e4. The diagonals
divide the remaining squares into four triangles, one opening towards
each edge.

**Centre.** The four squares d4, e4, d5, e5. The eight squares beside
the centre are c4, c5, d3, d6, e3, e6, f4, f5. Each shares a side with it.

**Distance.** Count files plus ranks. From b1 to d4 the distance is
2 + 3 = 5. For a group, use the nearest square. When the rule says
**king steps**, count diagonal steps too. From b1 to d4 takes three king
steps. Ignore other pieces when measuring. **Next to** means one king
step away.

**Entry square.** A bishop outside its long diagonal can aim at one
square on it at a time. In rule 1.6 the entry square must be empty,
with no piece between it and the bishop after our move.

**Board picture.** Turn or reflect the board in your mind to see the
pieces in the places described. Up means towards rank 8, right means
towards file h. Read the squares in that picture.

### Drawn starts

Use each picture at any corner and along either edge. These are the two
exceptions among otherwise legal starts.

| Black king | Our king | Our bishops |
| --- | --- | --- |
| a1 | c1 or c2 | a2 and any legal square for the other bishop |
| b1 | c3, d1 or d2 | a1 and a square on the diagonal from b3 to g8, including both ends |

**Note.** In either row, Black threatens the bishop by the corner.
Every move that saves it stalemates Black. For instance, with Black on a1,
our king on c1 and our bishops on a2 and e1, moving the a2 bishop leaves
it covering a2 while our king covers b1 and b2.

## Playing instructions

Check phase zero once at the start. Use the first applicable rule.
Play only legal moves. Let Black reply after **each** White move,
including between numbered steps. Stop immediately on checkmate.
If moves remain tied, choose any of them.

### Phase zero. A short corner finish

Look for a black king one square from a corner along an edge. Turn or
reflect the board to put that corner on a1 and Black on a2.

| Piece | Required square |
| --- | --- |
| Black king | a2 |
| Our king | a4 or b4 |
| One bishop | b2 |
| Other bishop | c2, d3, e4, f5, g6 or h7 |

If the whole picture does not match, go to phase one. In particular,
a king on c3 belongs in phase one. If it matches, **keep this view**
and play the following moves in order.

- **0.1 Play Ba3.** Move the bishop from b2 to a3. Black must play Ka1.
- **0.2 Clear b3 with Be4.** Only if the other bishop is on c2, play
  Be4. Black must play Ka2. Otherwise skip this step.
- **0.3 Step towards a8.** Move the other bishop one square diagonally
  up and left, for example from e4 to d5.
- **0.4 Play Kb3.** Do this after either reply to the bishop move.
- **0.5 Give the first check.** Play the only legal check.
- **0.6 Give the second check.** Again play the only legal check. It is mate.

In the [five-move game](examples/kbbk/save.pgn) the bishops start on
b2 and e4. Play **1.Ba3 Ka1 2.Bd5 Kb1 3.Kb3 Ka1 4.Bb2+ Kb1 5.Be4#**.
Both bishops return to their starting squares.

From c2 the diagonal step would put the bishop on b3, where our king
needs to go. Insert **Be4** first. After **1.Ba3 Ka1 2.Be4 Ka2 3.Bd5+**
Black decides the order of the checks.

| Black's reply | Finish |
| --- | --- |
| [3...Kb1](examples/kbbk/c2-b1.pgn) | 4.Kb3 Ka1 5.Bb2+ Kb1 6.Be4# |
| [3...Ka1](examples/kbbk/c2-a1.pgn) | 4.Kb3 Kb1 5.Be4+ Ka1 6.Bb2# |

### Phase one. Control and occupy the centre

Look again after every Black reply. **If the bishops already hold
Black in six or twelve squares, leave them there and go to phase two.**
Our king may be inside the cage too.

To see the two possibilities, turn Black's triangle towards rank 8.
With the bishops on d4 and e4, Black has twelve squares. One rank
closer, on d5 and e5, the bishops leave Black just six. Use the near
pair only when Black is in those six squares.

| Black's triangle opens towards | Far pair for twelve | Near pair for six | The six squares |
| --- | --- | --- | --- |
| Rank 8 | d4 and e4 | d5 and e5 | d7, e7, c8–f8 |
| File h | d4 and d5 | e4 and e5 | g4, g5, h3–h6 |
| Rank 1 | d5 and e5 | d4 and e4 | d2, e2, c1–f1 |
| File a | e4 and e5 | d4 and d5 | b4, b5, a3–a6 |

If Black stands on a long diagonal, there are no targets this turn.

**Choosing a move in phase one**

- Exclude moves that stalemate Black or let Black take a bishop immediately.
- After rule 1.1, all king moves in this phase must land off both long
  diagonals. Prefer the destination closest to the eight squares beside
  the centre.
- Compare both bishops together. In 1.3 and 1.4 any qualifying move
  will do. In 1.5 and 1.6 apply the preference in the rule first,
  then choose the bishop destination farthest from Black by files
  plus ranks.

Play one move, then repeat this phase.

- **1.1 Mate at once.** Play any mate in one.
- **1.1a Complete the six-square cage.** If Black is in the six,
  complete the near pair with one bishop move. Every reply must
  stay in the six.
- **1.1b Prepare the six-square cage.** If Black is in the six,
  put one bishop on its near square if every Black reply stays
  in those same six squares and allows the other bishop to complete
  the pair under 1.1a. If both orders work, choose either.
- **1.1c Turn the central pair.** If both bishops are in the centre,
  complete the far pair with one safe bishop move if possible.
- **1.2 Clear a long diagonal.** If our king is on a long diagonal,
  step off it unless our king is in a corner.
- **1.3 Occupy the centre.** If both bishops are on their long diagonals,
  put one on its square of the far pair.
- **1.4 Take a long diagonal.** Bring a bishop onto its long diagonal
  from outside it.
- **1.5 Move the bishop next to Black.** Move a bishop that stands on
  its long diagonal next to Black's king, even if defended. Keep it
  on that diagonal if possible. Otherwise let it leave.
- **1.6 Line up a bishop.** Move a bishop that is off its long diagonal
  so that it aims at an empty square on that diagonal. Try these
  entry squares in order.
  1. **If neither bishop is in the centre**, look for an entry square
     at least three king steps from Black. Among these squares, prefer
     one in the centre.
  2. **Aim at the centre.** Choose a central entry square at least
     two king steps from Black. If our other bishop is already on its
     long diagonal and Black occupies a central square, we may also
     aim at the other central square on the missing diagonal, even
     though Black guards it.
  3. **Aim farther out.** Choose an entry square at least three king
     steps from Black.

  Count the king steps to the **entry square**. Stop at the first
  group that works. After applying any preference for a central entry,
  choose the **bishop's landing square** farthest from Black by files
  plus ranks.
- **1.7 Check from the centre.** With both bishops on their long
  diagonals, give a bishop check from a central square.
- **1.7a Play Bc5 or Bd6.** If our king is in any corner and Black
  is in the centre, turn the board to put Black on e4. Play the only
  available bishop move to c5 or d6. After Black replies, start
  phase one again from the new position.
- **1.8 Approach the centre.** Move our king closer to the eight squares.
- **1.9 Change squares beside the centre.** From one of the eight, move
  our king to the other square on the same side, for example c4 to c5.
- **1.10 Find another route.** Move a bishop that is off its long
  diagonal as close as possible to the central four. Compare both bishops.

### Phase two. Bring up the king and shrink the cage if needed

Turn the picture so Black is above the bishops. With **d4 and e4**
the twelve squares are **d6, e6, c7–f7 and b8–g8**. With **d5 and e5**
the six squares are **d7, e7 and c8–f8**.

- **2.1 Approach c5 or f5.** Before each move, look at the board with our
  king in the right half, reflecting left and right if necessary. Stop
  the walk on **f5**, or on **g5 with Black on the f- or g-file**. Otherwise
  make a king move that avoids stalemate and lets Black reply only within
  the current cage. Among these moves choose a destination closest to
  either c5 or f5, even if we cannot get closer. Repeat 2.1.

When the walk stops, **keep this picture for the rest of the game**.
With the bishops on **d5 and e5**, go straight to the right column of
phase three. With **d4 and e4**, check 2.2 and 2.3 once before moving
the bishops.

- **2.2 Step to f6.** With our king on f5 and Black on d6, play Kf6.
- **2.3 Step to g5.** With our king on f5 and Black on g8, play Kg5.

Read Black's file now. Choose the whole pair of moves once. After the
first bishop move, complete the pair regardless of Black's reply.

| Black's file | First move | Second move | Rule |
| --- | --- | --- | --- |
| b, c or d | Bc5 | Bd5 | 2.4 |
| e or g | Be5 | Bd5 | 2.5 |
| f | Bd5 | Be5 | 2.5 |

- **2.4 Shift to c5 and d5.** Both bishops step up-left.
  1. **2.4(1) Move to c5.** Start with the bishop on d4.
  2. **2.4(2) Move to d5.** Follow with the bishop on e4.
- **2.5 Cross to d5 and e5.** The bishops exchange files as they advance.
  1. **2.5(1) Cross with the first bishop.** Use the first move in the
     chosen row.
  2. **2.5(2) Complete the central pair on rank five.** Make the second
     move in that row.

### Phase three. Shrink six squares to two or force the escape

Choose the column for the new pair. In the right column the targets
are one file farther right.

| | c5 and d5 | d5 and e5 |
| --- | --- | --- |
| Six squares | c7, d7, b8–e8 | d7, e7, c8–f8 |
| Goal for our king | e6 | f6 |
| Wait if the goal is guarded | Against Kd7 play Ke5 | Against Ke7 switch from f5 to g5 or from g5 to f5 |

- **3.1 Wait beside the pair.** If Black guards the goal, play the waiting
  move in the table.
- **3.2 Take the lead.** Play our king to the goal.
- **3.3 Step to the seventh rank.** If Black is now directly above the
  left bishop on rank 7, step our king straight up. This means Ke7
  against Kc7 in the first column, Kf7 against Kd7 in the second.
- **3.4 Shift to the sixth rank.** Both bishops step up-left. Choose their
  order using Black's current square.
  1. **3.4(1) Raise the first bishop.** Start with the left bishop unless
     Black is on rank 8 on our king's file. In that case start with the right.
  2. **3.4(2) Complete the pair on rank six.** Move the other bishop.

| Order | From c5 and d5 | From d5 and e5 |
| --- | --- | --- |
| Left first | Bb6, Bc6 | Bc6, Bd6 |
| Right first | Bc6, Bb6 | Bd6, Bc6 |

### Phase four. Mate in the corner

Look at Black's square after the reply to the second bishop move.
If Black ran to the right, play 4.1–4.2. If Black is above the pair,
start with 4.3.

**Black ran to the right**

- **4.1 Follow Black to g6.** Against Kf8 play Kf6, Kg6. Against Kg8
  our king is already on f6, so play Kg6.
- **4.2 Mate on h8.** Play the same three moves whatever Black does.
  1. **4.2(1) Move to c5.** Play Bc5.
  2. **4.2(2) Check on d5.** Play Bd5+.
  3. **4.2(3) Mate on d4.** Play Bd4#.

**Black stayed above the bishops**

Black can only move back and forth. Leave the bishops in place until
our king has reached the left side of the pair.

| Bishops | Black's two squares | Walk | Extra step if needed | Turn up |
| --- | --- | --- | --- | --- |
| b6 and c6 | b8, c8 | Kd6, Kc5, Kb5 | Ka5 if Black is now on b8 | Ka6 |
| c6 and d6 | c8, d8 | Ke6, Kd5, Kc5 | Kb5 if Black is now on c8 | Kb6 |

- **4.3 Walk behind the bishops.** Play the three king moves in the row.
- **4.4 Wait on the fifth rank.** If Black is now above the left bishop,
  take the extra step in that row.
- **4.5 Step alongside the pair.** Turn up as shown. Black will reply
  by moving above the left bishop.

From a6 play 4.6. From b6 play 4.7.

- **4.6 Mate from a6.** With Black on b8 play **Bd7, Bc5, Bd6+, Bc6#**.
  1. **4.6(1) Cover c8 from d7.** Play Bd7.
  2. **4.6(2) Wait on c5.** Play Bc5.
  3. **4.6(3) Check on d6.** Play Bd6+.
  4. **4.6(4) Mate on c6.** Play Bc6#.
- **4.7 Mate from b6.** With Black on c8 play **Be7, Bd7, Ka6, Bd6+, Bc6#**.
  1. **4.7(1) Move to e7.** Play Be7.
  2. **4.7(2) Move to d7.** Play Bd7.
  3. **4.7(3) Move to a6.** Play Ka6.
  4. **4.7(4) Check on d6.** Play Bd6+.
  5. **4.7(5) Mate on c6.** Play Bc6#.

## Explanations

### How to find the entry square

**Neither bishop in the centre.** In the [Ba6 game](examples/kbbk/ba6.pgn)
Black stands on e3. From c4 our bishop would aim at d5, but Black
could guard it immediately with Kd4. From a6 the bishop aims at b7,
four king steps from e3. After **1.Ba6** every reply allows **2.Bb7**.
In general, the three steps keep Black from guarding the entry on
the next turn. Still check whether the other bishop is safe.

**One bishop in the centre.** In the [long-diagonal game](examples/kbbk/diagonals.pgn)
our king on a1 cannot block the way to the centre. Play **1.Be5**.
Against 1...Kd2, 1...Ke2 or 1...Kf2, play **2.Be4**. Look again.
Against **2...Ke2**, play **3.Bd4** to hold six. Against **2...Ke3**,
play **3.Bd5** to save the bishop on e4 and hold twelve.

After **1...Kf3**, Black guards e4. Look at the other central square on
a8–h1. **2.Bb3** aims at d5, two king steps from f3. Play **3.Bd5**
unless Black answers **2...Ke4**. In that case retreat with **3.Bh8**.
The bishop on h8 covers d4 and e5, and the bishop on b3 covers d5.
Black must leave e4 and can no longer guard d5. Play **4.Bd5**. After
Black replies, play **Be5** if Black is below the centre or **Bd4** if
Black is on the right.

**When Black occupies the centre**, rule 1.6 can let us aim at a
guarded square. Compare these two reflected positions with our king
on a1 and the dark-squared bishop on h8.

| Light-squared bishop | Black king | A check loses the bishop | Line up | Enter after any reply |
| --- | --- | --- | --- | --- |
| a4 | d5 | Bc6+ Kxc6 | Bc2 | Be4 |
| d1 | e4 | Bf3+ Kxf3 | Bb3 | Bd5 |

In each case Black occupies one of the central squares on a8–h1 and
guards the other. Aim at the empty one. Moving back and forth between
a4 and d1 would let Black shuttle between d5 and e4.

### Why the order matters

**When Black guards both entries.** Rule 1.7a applies only after
the earlier rules have run out of moves. With our king in a corner
and Black on e4, look along the diagonal a3–f8. From g1 the bishop
can reach [c5](examples/kbbk/bc5.pgn). From h2 it can reach
[d6](examples/kbbk/bd6.pgn). Both routes let the bishop aim at b2
from a3 or at g7 from f8. Look again after each Black reply. If a
long diagonal is available immediately, rule 1.4 comes first.

**Control before occupation.** In the [video position](examples/kbbk/corner.pgn)
the moves 1.Bg2+ Ke5 2.Bb2+ cover the four central squares. After
2...Kf5 3.Bd4, look at Black's reply. Against 3...Kf4 play 4.Bd5,
putting the bishops on one file. Against 3...Ke6 play 4.Be4, putting
them on one rank. Both positions give the same twelve-square picture
after turning the board.

**The two directions.** The [arrows at 3:25](https://youtu.be/uimbIq9h_7A?t=205)
show f5 with both bishops going up-left. The
[other picture at 3:40](https://youtu.be/uimbIq9h_7A?t=220) shows c5 with
both bishops going up-right. Rule 2.1 lets us use one set of directions
for both. The first game takes the f5 route. With Black guarding f5 from
e6, 8.Kg5 waits without disturbing either bishop.

**A different defence.** After 8...Ke7 9.Kf5, Black can choose 9...Kf7.
Then 10.Bc5 Kg8 11.Bd5+ Kh8 lets Black escape the six squares.
Rule 2.5 gives **10.Bd5+** and **11.Be5** against every reply.
The order changes against a king on e7. After 8...Kd7 9.Kf5 Ke7,
10.Bd5 Kd6 11.Be5+ Kxd5 would lose a bishop. Play **10.Be5** first.

**The last shift.** With Ke6, Bc5, Bd5 against Kd8, 15.Bc6 Kc7 attacks
the bishop on c6. Following with 16.Bb6+ would allow 16...Kxc6.
Instead **15.Bb6+** forces Black to choose a direction. If Black were
already on e8 at the start of the shift, we would reverse the order,
**Bc6+ Kd8 Bb6+ Kc8**. These are different starting squares for Black.

**The last tempo.** With Ka6, Bb6, Bc6 against Kb8, play Bd7. Black
has only Ka8. The tempting Bc7 takes away b8 and
[stalemates Black](https://youtu.be/uimbIq9h_7A?t=545). The waiting
move **Bc5** leaves b8 open. Black returns there and the two checks finish.

### Reading the game scores

The move columns give the actual squares. The rule names use the board
as we see it after turning or reflecting it. The first three games follow
the three mating lines in Daniel's reconstruction of Jerry's example.
From the same start, **1.Bb2 Kf3 2.Ba6** can lead to a longer game
of 27 moves.
In a viewer that supports PGN arrows and square marks, pause after
4.Be4 and 12.Bd5 to see the twelve and the six. After 16.Bc6 in the
first game, look for the two remaining squares and the king's goal, a6.
The three phase-zero games show Daniel's five-move finish and both
defences in the six-move finish. In the other twelve games both sides
prolong play at every choice.

Three scores show **unresolved phase-one king moves** in the current
draft. They occur on move 2 in the [defended b2 game](examples/kbbk/defended.pgn),
moves 1, 2 and 4 in the [change of squares](examples/kbbk/switch.pgn),
and moves 1 and 3 in the [longest game](examples/kbbk/longest.pgn).

### Black stays on the left

After **14...Kd8**, play **15.Bb6+**. With **15...Kc8** Black chooses
the smaller cage. After **16.Bc6** leave both bishops in place while
our king walks round them. At move 22, **Bc5** leaves b8 free.
**Bc7** would stalemate.

<!-- kbbk corner -->

`8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bg2+ | 1.4 Take a long diagonal | Ke5 |
| 2 | Bb2+ | 1.4 Take a long diagonal | Kf5 |
| 3 | Bd4 | 1.3 Occupy the centre | Ke6 |
| 4 | Be4 | 1.3 Occupy the centre | Ke7 |
| 5 | Kf2 | 2.1 Approach c5 or f5 | Ke6 |
| 6 | Kf3 | 2.1 Approach c5 or f5 | Kd6 |
| 7 | Kf4 | 2.1 Approach c5 or f5 | Ke6 |
| 8 | Kg5 | 2.1 Approach c5 or f5 | Ke7 |
| 9 | Kf5 | 2.1 Approach c5 or f5 | Kd6 |
| 10 | Kf6 | 2.2 Step to f6 | Kd7 |
| 11 | Bc5 | 2.4(1) Move to c5 | Kd8 |
| 12 | Bd5 | 2.4(2) Move to d5 | Kd7 |
| 13 | Ke5 | 3.1 Wait beside the pair | Ke8 |
| 14 | Ke6 | 3.2 Take the lead | Kd8 |
| 15 | Bb6+ | 3.4(1) Raise the first bishop | Kc8 |
| 16 | Bc6 | 3.4(2) Complete the pair on rank six | Kb8 |
| 17 | Kd6 | 4.3 Walk behind the bishops | Kc8 |
| 18 | Kc5 | 4.3 Walk behind the bishops | Kb8 |
| 19 | Kb5 | 4.3 Walk behind the bishops | Kc8 |
| 20 | Ka6 | 4.5 Step alongside the pair | Kb8 |
| 21 | Bd7 | 4.6(1) Cover c8 from d7 | Ka8 |
| 22 | Bc5 | 4.6(2) Wait on c5 | Kb8 |
| 23 | Bd6+ | 4.6(3) Check on d6 | Ka8 |
| 24 | Bc6# | 4.6(4) Mate on c6 |  |

[Annotated PGN](examples/kbbk/corner.pgn)

<!-- /kbbk corner -->

### Black runs to the right and comes back to f8

This time **15...Ke8** lets Black run past our king. Go to g6 in two
steps. Against **18...Kf8** the first of our three bishop moves gives
check.

<!-- kbbk f8 -->

`8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bg2+ | 1.4 Take a long diagonal | Ke5 |
| 2 | Bb2+ | 1.4 Take a long diagonal | Kf5 |
| 3 | Bd4 | 1.3 Occupy the centre | Ke6 |
| 4 | Be4 | 1.3 Occupy the centre | Ke7 |
| 5 | Kf2 | 2.1 Approach c5 or f5 | Ke6 |
| 6 | Kf3 | 2.1 Approach c5 or f5 | Kd6 |
| 7 | Kf4 | 2.1 Approach c5 or f5 | Ke6 |
| 8 | Kg5 | 2.1 Approach c5 or f5 | Ke7 |
| 9 | Kf5 | 2.1 Approach c5 or f5 | Kd6 |
| 10 | Kf6 | 2.2 Step to f6 | Kd7 |
| 11 | Bc5 | 2.4(1) Move to c5 | Kd8 |
| 12 | Bd5 | 2.4(2) Move to d5 | Kd7 |
| 13 | Ke5 | 3.1 Wait beside the pair | Ke8 |
| 14 | Ke6 | 3.2 Take the lead | Kd8 |
| 15 | Bb6+ | 3.4(1) Raise the first bishop | Ke8 |
| 16 | Bc6+ | 3.4(2) Complete the pair on rank six | Kf8 |
| 17 | Kf6 | 4.1 Follow Black to g6 | Kg8 |
| 18 | Kg6 | 4.1 Follow Black to g6 | Kf8 |
| 19 | Bc5+ | 4.2(1) Move to c5 | Kg8 |
| 20 | Bd5+ | 4.2(2) Check on d5 | Kh8 |
| 21 | Bd4# | 4.2(3) Mate on d4 |  |

[Annotated PGN](examples/kbbk/f8.pgn)

<!-- /kbbk f8 -->

### Black goes straight to h8

After **18...Kh8**, play the same **19.Bc5**. It covers f8 without
giving check. Black still has to go to g8.

<!-- kbbk h8 -->

`8/8/8/8/4k3/8/8/2B1KB2 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bg2+ | 1.4 Take a long diagonal | Ke5 |
| 2 | Bb2+ | 1.4 Take a long diagonal | Kf5 |
| 3 | Bd4 | 1.3 Occupy the centre | Ke6 |
| 4 | Be4 | 1.3 Occupy the centre | Ke7 |
| 5 | Kf2 | 2.1 Approach c5 or f5 | Ke6 |
| 6 | Kf3 | 2.1 Approach c5 or f5 | Kd6 |
| 7 | Kf4 | 2.1 Approach c5 or f5 | Ke6 |
| 8 | Kg5 | 2.1 Approach c5 or f5 | Ke7 |
| 9 | Kf5 | 2.1 Approach c5 or f5 | Kd6 |
| 10 | Kf6 | 2.2 Step to f6 | Kd7 |
| 11 | Bc5 | 2.4(1) Move to c5 | Kd8 |
| 12 | Bd5 | 2.4(2) Move to d5 | Kd7 |
| 13 | Ke5 | 3.1 Wait beside the pair | Ke8 |
| 14 | Ke6 | 3.2 Take the lead | Kd8 |
| 15 | Bb6+ | 3.4(1) Raise the first bishop | Ke8 |
| 16 | Bc6+ | 3.4(2) Complete the pair on rank six | Kf8 |
| 17 | Kf6 | 4.1 Follow Black to g6 | Kg8 |
| 18 | Kg6 | 4.1 Follow Black to g6 | Kh8 |
| 19 | Bc5 | 4.2(1) Move to c5 | Kg8 |
| 20 | Bd5+ | 4.2(2) Check on d5 | Kh8 |
| 21 | Bd4# | 4.2(3) Mate on d4 |  |

[Annotated PGN](examples/kbbk/h8.pgn)

<!-- /kbbk h8 -->

### Mate before setting up

The bishop on d1 covers a4. **1.Bc5#** ends the game at once.

<!-- kbbk mate -->

`8/8/8/8/8/k7/8/K2B2B1 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bc5# | 1.1 Mate at once |  |

[Annotated PGN](examples/kbbk/mate.pgn)

<!-- /kbbk mate -->

### Daniel's position. Aim at the other central square

After **1.Be5** any reply on rank 2 allows **2.Be4**. The next
move depends on Black's reply.
In the game **1...Kf3** guards e4. Watch how **2.Bb3** and **3.Bh8**
make d5 available instead. After **4.Bd5** the reply decides the other
bishop's square. Here **4...Kc2** calls for **5.Be5**. The king on a1 waits
until the pair is in place.

<!-- kbbk diagonals -->

`8/8/8/8/8/4k3/2B4B/K7 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Be5 | 1.4 Take a long diagonal | Kf3 |
| 2 | Bb3 | 1.6 Line up a bishop | Ke4 |
| 3 | Bh8 | 1.5 Move the bishop next to Black | Kd3 |
| 4 | Bd5 | 1.4 Take a long diagonal | Kc2 |
| 5 | Be5 | 1.3 Occupy the centre | Kc1 |
| 6 | Ka2 | 2.1 Approach c5 or f5 | Kc2 |
| 7 | Ka3 | 2.1 Approach c5 or f5 | Kd2 |
| 8 | Kb4 | 2.1 Approach c5 or f5 | Kd3 |
| 9 | Kc5 | 2.1 Approach c5 or f5 | Kc2 |
| 10 | Kc4 | 2.1 Approach c5 or f5 | Kb1 |
| 11 | Kb4 | 2.3 Step to g5 | Kc1 |
| 12 | Be4 | 2.5(1) Cross with the first bishop | Kd1 |
| 13 | Bd4 | 2.5(2) Complete the central pair on rank five | Kd2 |
| 14 | Kc4 | 3.1 Wait beside the pair | Kd1 |
| 15 | Kc3 | 3.2 Take the lead | Ke2 |
| 16 | Kc2 | 3.3 Step to the seventh rank | Ke1 |
| 17 | Bf3 | 3.4(1) Raise the first bishop | Kf1 |
| 18 | Be3 | 3.4(2) Complete the pair on rank six | Ke1 |
| 19 | Kd3 | 4.3 Walk behind the bishops | Kf1 |
| 20 | Ke4 | 4.3 Walk behind the bishops | Ke1 |
| 21 | Kf4 | 4.3 Walk behind the bishops | Kf1 |
| 22 | Kg4 | 4.4 Wait on the fifth rank | Ke1 |
| 23 | Kg3 | 4.5 Step alongside the pair | Kf1 |
| 24 | Bd2 | 4.7(1) Move to e7 | Kg1 |
| 25 | Be2 | 4.7(2) Move to d7 | Kh1 |
| 26 | Kh3 | 4.7(3) Move to a6 | Kg1 |
| 27 | Be3+ | 4.7(4) Check on d6 | Kh1 |
| 28 | Bf3# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/diagonals.pgn)

<!-- /kbbk diagonals -->

### Daniel's five-move finish

Black threatens the bishop on b2. Our king on a4 protects a3, so
**1.Ba3** saves the bishop and forces **1...Ka1**. With **2.Bd5**
the other bishop gives up b1 and covers a2. After **3.Kb3**, our king
covers a2 and c2. The bishops return to their starting squares with
check and mate.

<!-- kbbk save -->

`8/8/8/8/K3B3/8/kB6/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ba3 | 0.1 Play Ba3 | Ka1 |
| 2 | Bd5 | 0.3 Step towards a8 | Kb1 |
| 3 | Kb3 | 0.4 Play Kb3 | Ka1 |
| 4 | Bb2+ | 0.5 Give the first check | Kb1 |
| 5 | Be4# | 0.6 Give the second check |  |

[Annotated PGN](examples/kbbk/save.pgn)

<!-- /kbbk save -->

### A bishop starts on c2 and Black chooses b1

From c2, one step towards a8 would put the bishop on b3. We need
that square for our king. Insert **2.Be4** before **3.Bd5+**.
After **3...Kb1 4.Kb3 Ka1**, the checks come in the same order as
in the five-move game.

<!-- kbbk c2-b1 -->

`8/8/8/8/K7/8/kBB5/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ba3 | 0.1 Play Ba3 | Ka1 |
| 2 | Be4 | 0.2 Clear b3 with Be4 | Ka2 |
| 3 | Bd5+ | 0.3 Step towards a8 | Kb1 |
| 4 | Kb3 | 0.4 Play Kb3 | Ka1 |
| 5 | Bb2+ | 0.5 Give the first check | Kb1 |
| 6 | Be4# | 0.6 Give the second check |  |

[Annotated PGN](examples/kbbk/c2-b1.pgn)

<!-- /kbbk c2-b1 -->

### Black chooses a1 instead

Against **3...Ka1**, play **4.Kb3** again. This time Black must go
to b1. The checks change order, **5.Be4+ Ka1 6.Bb2#**.

<!-- kbbk c2-a1 -->

`8/8/8/8/K7/8/kBB5/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ba3 | 0.1 Play Ba3 | Ka1 |
| 2 | Be4 | 0.2 Clear b3 with Be4 | Ka2 |
| 3 | Bd5+ | 0.3 Step towards a8 | Ka1 |
| 4 | Kb3 | 0.4 Play Kb3 | Kb1 |
| 5 | Be4+ | 0.5 Give the first check | Ka1 |
| 6 | Bb2# | 0.6 Give the second check |  |

[Annotated PGN](examples/kbbk/c2-a1.pgn)

<!-- /kbbk c2-a1 -->

### Our king protects b2 from c3

In this version of Daniel's five-move position our king starts on c3.
Now **1.Ba3** loses a bishop to **1...Kxa3**. Use phase one. The king
blocks the long diagonal, but **1.Kc2** would stalemate and every other
king move would leave b2 undefended. Rule 1.5 gives **1.Bc1**. After
**1...Ka1** our king can step off the diagonal with **2.Kd3**.

<!-- kbbk defended -->

`8/8/8/8/4B3/2K5/kB6/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bc1 | 1.5 Move the bishop next to Black | Ka1 |
| 2 | Kd3 | 1.2 Clear a long diagonal | Kb1 |
| 3 | Bf4 | 1.6 Line up a bishop | Ka1 |
| 4 | Be5+ | 1.4 Take a long diagonal | Kb1 |
| 5 | Bd5 | 1.1c Turn the central pair | Kc1 |
| 6 | Kc4 | 2.1 Approach c5 or f5 | Kb1 |
| 7 | Kb4 | 2.3 Step to g5 | Kc1 |
| 8 | Be4 | 2.5(1) Cross with the first bishop | Kd1 |
| 9 | Bd4 | 2.5(2) Complete the central pair on rank five | Kd2 |
| 10 | Kc4 | 3.1 Wait beside the pair | Kd1 |
| 11 | Kc3 | 3.2 Take the lead | Ke2 |
| 12 | Kc2 | 3.3 Step to the seventh rank | Ke1 |
| 13 | Bf3 | 3.4(1) Raise the first bishop | Kf1 |
| 14 | Be3 | 3.4(2) Complete the pair on rank six | Ke1 |
| 15 | Kd3 | 4.3 Walk behind the bishops | Kf1 |
| 16 | Ke4 | 4.3 Walk behind the bishops | Ke1 |
| 17 | Kf4 | 4.3 Walk behind the bishops | Kf1 |
| 18 | Kg4 | 4.4 Wait on the fifth rank | Ke1 |
| 19 | Kg3 | 4.5 Step alongside the pair | Kf1 |
| 20 | Bd2 | 4.7(1) Move to e7 | Kg1 |
| 21 | Be2 | 4.7(2) Move to d7 | Kh1 |
| 22 | Kh3 | 4.7(3) Move to a6 | Kg1 |
| 23 | Be3+ | 4.7(4) Check on d6 | Kh1 |
| 24 | Bf3# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/defended.pgn)

<!-- /kbbk defended -->

### Check from the centre to avoid stalemate

Both bishops are on their long diagonals. **1.Be4** would stalemate,
so use rule 1.7. The other bishop gives check with **1.Be5+**.
After **1...Ka7** the targets change to e4 and e5. Now **2.Be4**
completes the pair.

<!-- kbbk check -->

`1k1K4/8/2B5/8/3B4/8/8/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Be5+ | 1.7 Check from the centre | Ka7 |
| 2 | Be4 | 1.3 Occupy the centre | Kb6 |
| 3 | Kd7 | 2.1 Approach c5 or f5 | Kc5 |
| 4 | Ke6 | 2.1 Approach c5 or f5 | Kb6 |
| 5 | Kd6 | 2.1 Approach c5 or f5 | Ka7 |
| 6 | Kd7 | 2.3 Step to g5 | Ka6 |
| 7 | Bd4 | 2.5(1) Cross with the first bishop | Ka5 |
| 8 | Bd5 | 2.5(2) Complete the central pair on rank five | Kb5 |
| 9 | Kd6 | 3.1 Wait beside the pair | Ka4 |
| 10 | Kc6 | 3.2 Take the lead | Kb4 |
| 11 | Kb6 | 3.3 Step to the seventh rank | Ka4 |
| 12 | Bc3 | 3.4(1) Raise the first bishop | Ka3 |
| 13 | Bc4 | 3.4(2) Complete the pair on rank six | Ka4 |
| 14 | Kc5 | 4.3 Walk behind the bishops | Ka3 |
| 15 | Kd4 | 4.3 Walk behind the bishops | Ka4 |
| 16 | Kd3 | 4.3 Walk behind the bishops | Ka3 |
| 17 | Kd2 | 4.4 Wait on the fifth rank | Ka4 |
| 18 | Kc2 | 4.5 Step alongside the pair | Ka3 |
| 19 | Bb5 | 4.7(1) Move to e7 | Ka2 |
| 20 | Bb4 | 4.7(2) Move to d7 | Ka1 |
| 21 | Kc1 | 4.7(3) Move to a6 | Ka2 |
| 22 | Bc4+ | 4.7(4) Check on d6 | Ka1 |
| 23 | Bc3# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/check.pgn)

<!-- /kbbk check -->

### Make way for a bishop and finish from a6

**1.Ke7** clears the long diagonal and protects the bishop on f8.
After **2.Kd6 Kg8**, Black guards g7. The bishop tries another route
with **3.Be7**. After **3...Kg7**, the move **4.Ke6** lets our king
protect the bishop when it enters on f6.

With Black on h7, play **6.Bd5**. Black changes triangles with
**6...Kg8**, so play **7.Bd4 Kf8 8.Be4** before walking the king.
The last four moves show the finish from a6 in our turned picture.

<!-- kbbk switch -->

`B4Bk1/8/5K2/8/8/8/8/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ke7 | 1.2 Clear a long diagonal | Kh7 |
| 2 | Kd6 | 1.8 Approach the centre | Kg8 |
| 3 | Be7 | 1.10 Find another route | Kg7 |
| 4 | Ke6 | 1.9 Change squares beside the centre | Kg6 |
| 5 | Bf6 | 1.4 Take a long diagonal | Kh7 |
| 6 | Bd5 | 1.3 Occupy the centre | Kg8 |
| 7 | Bd4 | 1.3 Occupy the centre | Kf8 |
| 8 | Be4 | 1.1c Turn the central pair | Kg8 |
| 9 | Kd5 | 2.1 Approach c5 or f5 | Kf7 |
| 10 | Kc5 | 2.1 Approach c5 or f5 | Ke6 |
| 11 | Kc6 | 2.2 Step to f6 | Ke7 |
| 12 | Bf5 | 2.4(1) Move to c5 | Kf7 |
| 13 | Be5 | 2.4(2) Move to d5 | Ke7 |
| 14 | Kd5 | 3.1 Wait beside the pair | Ke8 |
| 15 | Kd6 | 3.2 Take the lead | Kf7 |
| 16 | Kd7 | 3.3 Step to the seventh rank | Kf8 |
| 17 | Bg6 | 3.4(1) Raise the first bishop | Kg8 |
| 18 | Bf6 | 3.4(2) Complete the pair on rank six | Kf8 |
| 19 | Ke6 | 4.3 Walk behind the bishops | Kg8 |
| 20 | Kf5 | 4.3 Walk behind the bishops | Kf8 |
| 21 | Kg5 | 4.3 Walk behind the bishops | Kg8 |
| 22 | Kh5 | 4.4 Wait on the fifth rank | Kf8 |
| 23 | Kh6 | 4.5 Step alongside the pair | Kg8 |
| 24 | Be7 | 4.6(1) Cover c8 from d7 | Kh8 |
| 25 | Bf5 | 4.6(2) Wait on c5 | Kg8 |
| 26 | Be6+ | 4.6(3) Check on d6 | Kh8 |
| 27 | Bf6# | 4.6(4) Mate on c6 |  |

[Annotated PGN](examples/kbbk/switch.pgn)

<!-- /kbbk switch -->

### The position that once took 50 moves

The bishop on h1 already controls its long diagonal. **1.Bc3** takes
the other one. After **3...Kc1**, turn the board halfway round.
Our bishops appear on d4 and e4, with Black above them. The longest
game from this start takes **26 moves**.

<!-- kbbk direct -->

`8/8/8/8/8/8/8/K1k1B2B w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bc3 | 1.4 Take a long diagonal | Kc2 |
| 2 | Be5 | 1.3 Occupy the centre | Kd2 |
| 3 | Bd5 | 1.3 Occupy the centre | Kc1 |
| 4 | Ka2 | 2.1 Approach c5 or f5 | Kc2 |
| 5 | Ka3 | 2.1 Approach c5 or f5 | Kd2 |
| 6 | Kb4 | 2.1 Approach c5 or f5 | Kd3 |
| 7 | Kc5 | 2.1 Approach c5 or f5 | Kc2 |
| 8 | Kc4 | 2.1 Approach c5 or f5 | Kb1 |
| 9 | Kb4 | 2.3 Step to g5 | Kc1 |
| 10 | Be4 | 2.5(1) Cross with the first bishop | Kd1 |
| 11 | Bd4 | 2.5(2) Complete the central pair on rank five | Kd2 |
| 12 | Kc4 | 3.1 Wait beside the pair | Kd1 |
| 13 | Kc3 | 3.2 Take the lead | Ke2 |
| 14 | Kc2 | 3.3 Step to the seventh rank | Ke1 |
| 15 | Bf3 | 3.4(1) Raise the first bishop | Kf1 |
| 16 | Be3 | 3.4(2) Complete the pair on rank six | Ke1 |
| 17 | Kd3 | 4.3 Walk behind the bishops | Kf1 |
| 18 | Ke4 | 4.3 Walk behind the bishops | Ke1 |
| 19 | Kf4 | 4.3 Walk behind the bishops | Kf1 |
| 20 | Kg4 | 4.4 Wait on the fifth rank | Ke1 |
| 21 | Kg3 | 4.5 Step alongside the pair | Kf1 |
| 22 | Bd2 | 4.7(1) Move to e7 | Kg1 |
| 23 | Be2 | 4.7(2) Move to d7 | Kh1 |
| 24 | Kh3 | 4.7(3) Move to a6 | Kg1 |
| 25 | Be3+ | 4.7(4) Check on d6 | Kh1 |
| 26 | Bf3# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/direct.pgn)

<!-- /kbbk direct -->

### Take the long diagonals through b7 and f6

After **1.Ba6 Kd4 2.Bb7 Kd3** Black guards c3. Look along the other
end of a1–h8. The square f6 is three king steps from d3. Play **3.Bh4**.
Whatever Black plays, the bishop can enter on f6 next move. The pair
reaches e5 and d5 on moves five and six in this game.

Compare **6...Kc1** here with **5...Kc1** in the
[long-diagonal game](examples/kbbk/diagonals.pgn). The pieces are on
the same squares and the rest of the moves are identical.

<!-- kbbk ba6 -->

`8/8/8/8/8/4k3/4B3/K3B3 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ba6 | 1.6 Line up a bishop | Kd4 |
| 2 | Bb7 | 1.4 Take a long diagonal | Kd3 |
| 3 | Bh4 | 1.6 Line up a bishop | Kc2 |
| 4 | Bf6 | 1.4 Take a long diagonal | Kd2 |
| 5 | Be5 | 1.3 Occupy the centre | Kc2 |
| 6 | Bd5 | 1.3 Occupy the centre | Kc1 |
| 7 | Ka2 | 2.1 Approach c5 or f5 | Kc2 |
| 8 | Ka3 | 2.1 Approach c5 or f5 | Kd2 |
| 9 | Kb4 | 2.1 Approach c5 or f5 | Kd3 |
| 10 | Kc5 | 2.1 Approach c5 or f5 | Kc2 |
| 11 | Kc4 | 2.1 Approach c5 or f5 | Kb1 |
| 12 | Kb4 | 2.3 Step to g5 | Kc1 |
| 13 | Be4 | 2.5(1) Cross with the first bishop | Kd1 |
| 14 | Bd4 | 2.5(2) Complete the central pair on rank five | Kd2 |
| 15 | Kc4 | 3.1 Wait beside the pair | Kd1 |
| 16 | Kc3 | 3.2 Take the lead | Ke2 |
| 17 | Kc2 | 3.3 Step to the seventh rank | Ke1 |
| 18 | Bf3 | 3.4(1) Raise the first bishop | Kf1 |
| 19 | Be3 | 3.4(2) Complete the pair on rank six | Ke1 |
| 20 | Kd3 | 4.3 Walk behind the bishops | Kf1 |
| 21 | Ke4 | 4.3 Walk behind the bishops | Ke1 |
| 22 | Kf4 | 4.3 Walk behind the bishops | Kf1 |
| 23 | Kg4 | 4.4 Wait on the fifth rank | Ke1 |
| 24 | Kg3 | 4.5 Step alongside the pair | Kf1 |
| 25 | Bd2 | 4.7(1) Move to e7 | Kg1 |
| 26 | Be2 | 4.7(2) Move to d7 | Kh1 |
| 27 | Kh3 | 4.7(3) Move to a6 | Kg1 |
| 28 | Be3+ | 4.7(4) Check on d6 | Kh1 |
| 29 | Bf3# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/ba6.pgn)

<!-- /kbbk ba6 -->

### Daniel's 1.Bc5 keeps the king on a1

Black guards both d4 and d5. **1.Bc5** puts the dark-squared bishop
on the a3–f8 diagonal. After **1...Ke5** play **2.Ba3** directly.
Every reply allows **3.Bb2**. In this game **3...Kc5** guards d5,
so **4.Bd1** aims at f3. The central pair is in place on move seven.
Only then does our king leave a1.

<!-- kbbk bc5 -->

`8/8/8/8/4k3/1B6/8/K5B1 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bc5 | 1.7a Play Bc5 or Bd6 | Ke5 |
| 2 | Ba3 | 1.6 Line up a bishop | Kd4 |
| 3 | Bb2+ | 1.4 Take a long diagonal | Kc5 |
| 4 | Bd1 | 1.6 Line up a bishop | Kb4 |
| 5 | Bf3 | 1.4 Take a long diagonal | Kb3 |
| 6 | Be5 | 1.3 Occupy the centre | Kc2 |
| 7 | Bd5 | 1.3 Occupy the centre | Kc1 |
| 8 | Ka2 | 2.1 Approach c5 or f5 | Kc2 |
| 9 | Ka3 | 2.1 Approach c5 or f5 | Kd2 |
| 10 | Kb4 | 2.1 Approach c5 or f5 | Kd3 |
| 11 | Kc5 | 2.1 Approach c5 or f5 | Kc2 |
| 12 | Kc4 | 2.1 Approach c5 or f5 | Kb1 |
| 13 | Kb4 | 2.3 Step to g5 | Kc1 |
| 14 | Be4 | 2.5(1) Cross with the first bishop | Kd1 |
| 15 | Bd4 | 2.5(2) Complete the central pair on rank five | Kd2 |
| 16 | Kc4 | 3.1 Wait beside the pair | Kd1 |
| 17 | Kc3 | 3.2 Take the lead | Ke2 |
| 18 | Kc2 | 3.3 Step to the seventh rank | Ke1 |
| 19 | Bf3 | 3.4(1) Raise the first bishop | Kf1 |
| 20 | Be3 | 3.4(2) Complete the pair on rank six | Ke1 |
| 21 | Kd3 | 4.3 Walk behind the bishops | Kf1 |
| 22 | Ke4 | 4.3 Walk behind the bishops | Ke1 |
| 23 | Kf4 | 4.3 Walk behind the bishops | Kf1 |
| 24 | Kg4 | 4.4 Wait on the fifth rank | Ke1 |
| 25 | Kg3 | 4.5 Step alongside the pair | Kf1 |
| 26 | Bd2 | 4.7(1) Move to e7 | Kg1 |
| 27 | Be2 | 4.7(2) Move to d7 | Kh1 |
| 28 | Kh3 | 4.7(3) Move to a6 | Kg1 |
| 29 | Be3+ | 4.7(4) Check on d6 | Kh1 |
| 30 | Bf3# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/bc5.pgn)

<!-- /kbbk bc5 -->

### The other route through d6

Our king is on h1 and Black is on e4. Play **1.Bd6** from h2.
After **1...Kd4 2.Bf8** we are ready to enter on g7. Black's
**2...Kc3** also opens d5. Here **3.Bd5 Kd4 4.Ba8** saves that
bishop on its long diagonal. The other one enters with **5.Bg7+**.
After **7...Kf1** our king can move for the first time.

<!-- kbbk bd6 -->

`8/8/8/8/4k3/1B6/7B/7K w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bd6 | 1.7a Play Bc5 or Bd6 | Kd4 |
| 2 | Bf8 | 1.6 Line up a bishop | Kc3 |
| 3 | Bd5 | 1.4 Take a long diagonal | Kd4 |
| 4 | Ba8 | 1.5 Move the bishop next to Black | Kc3 |
| 5 | Bg7+ | 1.4 Take a long diagonal | Kd2 |
| 6 | Be5 | 1.3 Occupy the centre | Ke2 |
| 7 | Bd5 | 1.3 Occupy the centre | Kf1 |
| 8 | Kh2 | 2.1 Approach c5 or f5 | Kf2 |
| 9 | Kh3 | 2.1 Approach c5 or f5 | Ke2 |
| 10 | Kg4 | 2.1 Approach c5 or f5 | Ke3 |
| 11 | Kf5 | 2.1 Approach c5 or f5 | Kf2 |
| 12 | Kf4 | 2.1 Approach c5 or f5 | Kg1 |
| 13 | Kg4 | 2.3 Step to g5 | Kf1 |
| 14 | Bd4 | 2.5(1) Cross with the first bishop | Ke1 |
| 15 | Be4 | 2.5(2) Complete the central pair on rank five | Ke2 |
| 16 | Kf4 | 3.1 Wait beside the pair | Kd1 |
| 17 | Kf3 | 3.2 Take the lead | Kd2 |
| 18 | Kf2 | 3.3 Step to the seventh rank | Kd1 |
| 19 | Bc3 | 3.4(1) Raise the first bishop | Kc1 |
| 20 | Bd3 | 3.4(2) Complete the pair on rank six | Kd1 |
| 21 | Ke3 | 4.3 Walk behind the bishops | Kc1 |
| 22 | Kd4 | 4.3 Walk behind the bishops | Kd1 |
| 23 | Kc4 | 4.3 Walk behind the bishops | Kc1 |
| 24 | Kb4 | 4.4 Wait on the fifth rank | Kd1 |
| 25 | Kb3 | 4.5 Step alongside the pair | Kc1 |
| 26 | Be2 | 4.7(1) Move to e7 | Kb1 |
| 27 | Bd2 | 4.7(2) Move to d7 | Ka1 |
| 28 | Ka3 | 4.7(3) Move to a6 | Kb1 |
| 29 | Bd3+ | 4.7(4) Check on d6 | Ka1 |
| 30 | Bc3# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/bd6.pgn)

<!-- /kbbk bd6 -->

### Take the six immediately

Play **1.Be4** first. It covers f3. After **1.Be5? Kf3** the move
**2.Be4** would lose the bishop. In the right order every reply
allows **2.Be5**. The bishops have already confined Black to g4, g5
and h3–h6. Leave them on e4 and e5 and walk **Kc3, Kd3, Ke3**.
In this game **5...Kg4** guards f3, so wait with **6.Ke2** before
playing **7.Kf3**.

<!-- kbbk six -->

`8/8/8/8/6k1/8/1K5B/1B6 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Be4 | 1.1b Prepare the six-square cage | Kh3 |
| 2 | Be5 | 1.1a Complete the six-square cage | Kg4 |
| 3 | Kc3 | 2.1 Approach c5 or f5 | Kh3 |
| 4 | Kd3 | 2.1 Approach c5 or f5 | Kh4 |
| 5 | Ke3 | 2.1 Approach c5 or f5 | Kg4 |
| 6 | Ke2 | 3.1 Wait beside the pair | Kh4 |
| 7 | Kf3 | 3.2 Take the lead | Kg5 |
| 8 | Kg3 | 3.3 Step to the seventh rank | Kh5 |
| 9 | Bf6 | 3.4(1) Raise the first bishop | Kh6 |
| 10 | Bf5 | 3.4(2) Complete the pair on rank six | Kh5 |
| 11 | Kf4 | 4.3 Walk behind the bishops | Kh6 |
| 12 | Ke5 | 4.3 Walk behind the bishops | Kh5 |
| 13 | Ke6 | 4.3 Walk behind the bishops | Kh6 |
| 14 | Ke7 | 4.4 Wait on the fifth rank | Kh5 |
| 15 | Kf7 | 4.5 Step alongside the pair | Kh6 |
| 16 | Bg4 | 4.7(1) Move to e7 | Kh7 |
| 17 | Bg5 | 4.7(2) Move to d7 | Kh8 |
| 18 | Kf8 | 4.7(3) Move to a6 | Kh7 |
| 19 | Bf5+ | 4.7(4) Check on d6 | Kh8 |
| 20 | Bf6# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/six.pgn)

<!-- /kbbk six -->

### Which bishop moves after Black leaves e7?

Our king is on b2, our bishops on e4 and e5. Black moves from e7.
The two bishops already control both long diagonals. Now turn the
pair towards the edge Black is heading for.

| Black plays | Our move | Why |
| --- | --- | --- |
| Kd7, Kd8, Ke8 or Kf8 | **Bd5** from e4 | The bishop covers e6 and the pair holds six. |
| Ke6 | **Bd4** from e5 | Save the attacked bishop. Bd5+ would lose either bishop. |
| Kf7 | **Bd4** from e5 | Hold twelve. Bd5+ would allow Kg6. |

After **...Kd7**, waiting with Kc3 gives Black time for **...Ke6**.
Play **Bd5** straight away. In the game below Black has chosen
**...Kf7**. Even though neither bishop is under attack, play **Bd4**
before bringing up the king.

<!-- kbbk turn -->

`8/5k2/8/4B3/4B3/8/1K6/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bd4 | 1.1c Turn the central pair | Ke6 |
| 2 | Kc3 | 2.1 Approach c5 or f5 | Kd6 |
| 3 | Kc4 | 2.1 Approach c5 or f5 | Kc7 |
| 4 | Kc5 | 2.1 Approach c5 or f5 | Kb8 |
| 5 | Kb5 | 2.3 Step to g5 | Kc7 |
| 6 | Be5+ | 2.5(1) Cross with the first bishop | Kc8 |
| 7 | Bd5 | 2.5(2) Complete the central pair on rank five | Kd7 |
| 8 | Kc5 | 3.1 Wait beside the pair | Kd8 |
| 9 | Kc6 | 3.2 Take the lead | Ke7 |
| 10 | Kc7 | 3.3 Step to the seventh rank | Ke8 |
| 11 | Bf6 | 3.4(1) Raise the first bishop | Kf8 |
| 12 | Be6 | 3.4(2) Complete the pair on rank six | Ke8 |
| 13 | Kd6 | 4.3 Walk behind the bishops | Kf8 |
| 14 | Ke5 | 4.3 Walk behind the bishops | Ke8 |
| 15 | Kf5 | 4.3 Walk behind the bishops | Kf8 |
| 16 | Kg5 | 4.4 Wait on the fifth rank | Ke8 |
| 17 | Kg6 | 4.5 Step alongside the pair | Kf8 |
| 18 | Bd7 | 4.7(1) Move to e7 | Kg8 |
| 19 | Be7 | 4.7(2) Move to d7 | Kh8 |
| 20 | Kh6 | 4.7(3) Move to a6 | Kg8 |
| 21 | Be6+ | 4.7(4) Check on d6 | Kh8 |
| 22 | Bf6# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/turn.pgn)

<!-- /kbbk turn -->

### A longest game with an unresolved setup

In the [six-square game](examples/kbbk/six.pgn) Black started on g4.
Move Black to e6. The draft gives **1.Kc2**
under rule 1.2 and **3.Kd2** under rule 1.8. The pair is complete
after **11...Kd6**. This game illustrates the draft's mating bound.
It still fails the bishop-only objective.

<!-- kbbk longest -->

`8/8/4k3/8/8/8/1K5B/1B6 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Kc2 | 1.2 Clear a long diagonal | Kf5 |
| 2 | Ba2 | 1.6 Line up a bishop | Ke4 |
| 3 | Kd2 | 1.8 Approach the centre | Kd4 |
| 4 | Bf4 | 1.10 Find another route | Ke4 |
| 5 | Bh6 | 1.6 Line up a bishop | Kf5 |
| 6 | Bd5 | 1.4 Take a long diagonal | Ke5 |
| 7 | Bh1 | 1.5 Move the bishop next to Black | Kf6 |
| 8 | Be3 | 1.6 Line up a bishop | Ke5 |
| 9 | Bg1 | 1.6 Line up a bishop | Kf5 |
| 10 | Bd4 | 1.4 Take a long diagonal | Ke6 |
| 11 | Be4 | 1.3 Occupy the centre | Kd6 |
| 12 | Kc3 | 2.1 Approach c5 or f5 | Ke6 |
| 13 | Kc4 | 2.1 Approach c5 or f5 | Kd6 |
| 14 | Kb5 | 2.1 Approach c5 or f5 | Ke6 |
| 15 | Kc5 | 2.1 Approach c5 or f5 | Kd7 |
| 16 | Bd5 | 2.5(1) Cross with the first bishop | Kc7 |
| 17 | Be5+ | 2.5(2) Complete the central pair on rank five | Kd7 |
| 18 | Kb5 | 3.1 Wait beside the pair | Kd8 |
| 19 | Kc6 | 3.2 Take the lead | Ke7 |
| 20 | Kc7 | 3.3 Step to the seventh rank | Ke8 |
| 21 | Bf6 | 3.4(1) Raise the first bishop | Kf8 |
| 22 | Be6 | 3.4(2) Complete the pair on rank six | Ke8 |
| 23 | Kd6 | 4.3 Walk behind the bishops | Kf8 |
| 24 | Ke5 | 4.3 Walk behind the bishops | Ke8 |
| 25 | Kf5 | 4.3 Walk behind the bishops | Kf8 |
| 26 | Kg5 | 4.4 Wait on the fifth rank | Ke8 |
| 27 | Kg6 | 4.5 Step alongside the pair | Kf8 |
| 28 | Bd7 | 4.7(1) Move to e7 | Kg8 |
| 29 | Be7 | 4.7(2) Move to d7 | Kh8 |
| 30 | Kh6 | 4.7(3) Move to a6 | Kg8 |
| 31 | Be6+ | 4.7(4) Check on d6 | Kh8 |
| 32 | Bf6# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/longest.pgn)

<!-- /kbbk longest -->

## Verification

The [standalone controller](../../kbbk/src/controller.rs) implements these
rules. Its [graph check](../../kbbk/src/audit.rs) takes the longest result
over White's permitted choices and over Black's legal replies. A separate
[retrograde test](../../kbbk/tests/domain.rs) works backwards from checkmate
with unrestricted legal play to check which starts are winning.

See the [development measurement](../../decisions/kbbk-six-square-entry-2026-12-22.md)
for the scope, source identity and result, and the [running instructions](../../kbbk/README.md)
to check a line or play a different defence.

## Related reading

Jerry of ChessNetwork shows the [twelve squares](https://youtu.be/uimbIq9h_7A?t=156),
the [corrected six](https://youtu.be/uimbIq9h_7A?t=338) and
[the final two](https://youtu.be/uimbIq9h_7A?t=513) in *Checkmate with Two
Bishops*. His [second shift](https://youtu.be/uimbIq9h_7A?t=370) also
shows a choice between e6 and b6. With bishops on c5 and d5 this procedure
uses e6. The setup priorities for arbitrary positions, the exact king walk,
the crossing, the extra waits and changes of order, and the finish from b6
extend the demonstration to other defences.

The use of neighbouring bishop diagonals to confine the king and the two
checks at the end are familiar ideas. Compare Jesús de la Villa, *100 Basic
Endgames You Must Know* (2026), chapter 1, ending 7, José Raúl Capablanca,
*Chess Fundamentals*, chapter I, example 3, and Carsten Hansen, *Chess
Endgames For Dummies*, chapter 2. For an example of the bishops advancing
together from the centre, see Anton Shuravin's
[How to Checkmate with Two Bishops](https://chessdoctrine.com/blog/how-to-checkmate-with-two-bishops/).
The setup rules, move order and continuations here form the project's
Central Pair procedure.
