# The KBBK Central Pair method

© 2026 Daniel Bächli. Instructions licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Development draft.** We play White's king and two bishops on opposite
colours against Black's lone king. White moves first. Start with a fresh
halfmove clock and no previous occurrences of the position.

The [development check](../../decisions/kbbk-cages-2026-12-22.md) found a
maximum of **33 White moves** over all winning starts, all permitted
White choices and every legal Black reply.

## Plan of play

**Control the centre, occupy it, then bring up the king.** The two bishops
enclose Black in one of four triangles. The king helps them advance twice.
Remember the sizes of the cages, **12 → 6 → 2**.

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

**Long diagonals.** The diagonals a1–h8 and a8–h1. Each bishop can reach
only the one of its own colour. The diagonals divide the remaining
squares into four triangles, one opening towards each edge.

**Centre.** The four squares d4, e4, d5, e5. The eight squares beside
the centre are c4, c5, d3, d6, e3, e6, f4, f5. Each shares a side with it.

**Distance.** Count files plus ranks. From b1 to d4 the distance is
2 + 3 = 5. For a group, use the nearest square. When the rule says
**king steps**, count diagonal steps too. From b1 to d4 takes three king
steps. Ignore other pieces when measuring. **Next to** means one king
step away.

**Clear line.** No piece stands strictly between the bishop and the
specified square. A piece on the square itself does not interrupt
the line to it.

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

Start in phase one. Use the first applicable rule. Play only legal moves.
Let Black reply after **each** White move, including between numbered
steps. Stop immediately on checkmate. If moves remain tied, choose any
of them.

### Phase one. Control and occupy the centre

Recheck Black's triangle before every White turn in this phase. Our targets
are the two central squares on the **far side** from Black. With both
bishops already on the current targets, go straight to phase two.

| Black's triangle opens towards | Targets |
| --- | --- |
| Rank 8 | d4 and e4 |
| File h | d4 and d5 |
| Rank 1 | d5 and e5 |
| File a | e4 and e5 |

If Black stands on a long diagonal, there are no targets this turn.

**Choosing a move in phase one**

- Exclude moves that stalemate Black or let Black take a bishop immediately.
- After rule 1.1, all king moves in this phase must land off both long
  diagonals. Prefer the destination closest to the eight squares beside
  the centre.
- In 1.3–1.6 compare both bishops together. After any preference in the
  rule, choose the destination farthest from Black's king.

Play one move, then repeat this phase.

- **1.1 Mate at once.** Play any mate in one.
- **1.2 Clear a long diagonal.** If our king is on a long diagonal, step off.
- **1.3 Occupy the centre.** If both bishops are on their long diagonals,
  put one on its target.
- **1.4 Take a long diagonal.** Bring a bishop onto its long diagonal
  from outside it. Prefer check.
- **1.5 Move the bishop next to Black.** Move a bishop that stands on
  its long diagonal next to Black's king, even if defended. Prefer a move
  that both keeps it on that diagonal and puts it at least three king
  steps from Black.
- **1.6 Line up a bishop.** Move a bishop that is off its long diagonal
  so that it has a clear line to a square on that diagonal which our
  king guards or which is at least three king steps from Black.
- **1.7 Wait off the diagonals.** If both bishops are on their long
  diagonals, make a king move.
- **1.8 Approach the centre.** Move our king closer to the eight squares.
- **1.9 Change squares beside the centre.** From one of the eight, move
  our king to the other square on the same side, for example c4 to c5.
- **1.10 Find another route.** Move a bishop that is off its long diagonal.
  Prefer a move giving a clear line to that diagonal. Then choose the
  destination closest to the central four, comparing both bishops.

### Phase two. Shrink twelve squares to six

Turn the picture so the bishops are on **d4 and e4** with Black above.
The twelve squares are **d6, e6, c7–f7 and b8–g8**.

- **2.1 Approach c5 or f5.** Before each move, look at the board with our
  king in the right half, reflecting left and right if necessary. Stop
  the walk on **f5**, or on **g5 with Black on the f- or g-file**. Otherwise
  make a king move that avoids stalemate and lets Black reply only within
  the twelve squares. Among these moves choose a destination closest to
  either c5 or f5, even if we cannot get closer. Repeat 2.1.

When the walk stops, **keep this picture for the rest of the game**.
Check 2.2 and 2.3 once before moving the bishops.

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

### Why the order matters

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
In a viewer that supports PGN arrows and square marks, pause after
4.Be4 and 12.Bd5 to see the twelve and the six. After 16.Bc6 in the
first game, look for the two remaining squares and the king's goal, a6.
In the other five games both sides prolong play at every choice.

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

Our king is on a long diagonal, but **1.Bc5#** ends the game at once.

<!-- kbbk mate -->

`8/8/8/8/8/k7/8/K2B2B1 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bc5# | 1.1 Mate at once |  |

[Annotated PGN](examples/kbbk/mate.pgn)

<!-- /kbbk mate -->

### Wait twice

Both bishops are already on long diagonals. **1.Be4** would stalemate,
so play **1.Ke7** first. Later, after **15...Kb8**, insert **16.Ka5**.
Now **17.Ka6** will leave Black on b8 for the four-move finish.

<!-- kbbk wait -->

`1k1K4/8/2B5/8/3B4/8/8/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ke7 | 1.7 Wait off the diagonals | Kc7 |
| 2 | Be4 | 1.3 Occupy the centre | Kb8 |
| 3 | Kf6 | 2.1 Approach c5 or f5 | Kc7 |
| 4 | Kf5 | 2.1 Approach c5 or f5 | Kd6 |
| 5 | Kf6 | 2.2 Step to f6 | Kc7 |
| 6 | Bc5 | 2.4(1) Move to c5 | Kc8 |
| 7 | Bd5 | 2.4(2) Move to d5 | Kd7 |
| 8 | Ke5 | 3.1 Wait beside the pair | Kc8 |
| 9 | Ke6 | 3.2 Take the lead | Kc7 |
| 10 | Ke7 | 3.3 Step to the seventh rank | Kc8 |
| 11 | Bb6 | 3.4(1) Raise the first bishop | Kb8 |
| 12 | Bc6 | 3.4(2) Complete the pair on rank six | Kc8 |
| 13 | Kd6 | 4.3 Walk behind the bishops | Kb8 |
| 14 | Kc5 | 4.3 Walk behind the bishops | Kc8 |
| 15 | Kb5 | 4.3 Walk behind the bishops | Kb8 |
| 16 | Ka5 | 4.4 Wait on the fifth rank | Kc8 |
| 17 | Ka6 | 4.5 Step alongside the pair | Kb8 |
| 18 | Bd7 | 4.6(1) Cover c8 from d7 | Ka8 |
| 19 | Bc5 | 4.6(2) Wait on c5 | Kb8 |
| 20 | Bd6+ | 4.6(3) Check on d6 | Ka8 |
| 21 | Bc6# | 4.6(4) Mate on c6 |  |

[Annotated PGN](examples/kbbk/wait.pgn)

<!-- /kbbk wait -->

### Make way for the bishop and finish from b6

Our king blocks the path from h7 to e4. **1.Kf4** clears it.
After **6.Bd5** the bishops stand on d5 and e5. They will go to
c6 and d6, so our king walks to b6. Watch how **17.Be7** and
**18.Bd7** give our king time for **19.Ka6**.

<!-- kbbk switch -->

`5k2/7B/8/5K2/3B4/8/8/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Kf4 | 1.9 Change squares beside the centre | Ke7 |
| 2 | Be4 | 1.4 Take a long diagonal | Ke6 |
| 3 | Kg5 | 2.1 Approach c5 or f5 | Kd6 |
| 4 | Kf5 | 2.1 Approach c5 or f5 | Ke7 |
| 5 | Be5 | 2.5(1) Cross with the first bishop | Kd7 |
| 6 | Bd5 | 2.5(2) Complete the central pair on rank five | Ke7 |
| 7 | Kg5 | 3.1 Wait beside the pair | Kd8 |
| 8 | Kf6 | 3.2 Take the lead | Kd7 |
| 9 | Kf7 | 3.3 Step to the seventh rank | Kd8 |
| 10 | Bc6 | 3.4(1) Raise the first bishop | Kc8 |
| 11 | Bd6 | 3.4(2) Complete the pair on rank six | Kd8 |
| 12 | Ke6 | 4.3 Walk behind the bishops | Kc8 |
| 13 | Kd5 | 4.3 Walk behind the bishops | Kd8 |
| 14 | Kc5 | 4.3 Walk behind the bishops | Kc8 |
| 15 | Kb5 | 4.4 Wait on the fifth rank | Kd8 |
| 16 | Kb6 | 4.5 Step alongside the pair | Kc8 |
| 17 | Be7 | 4.7(1) Move to e7 | Kb8 |
| 18 | Bd7 | 4.7(2) Move to d7 | Ka8 |
| 19 | Ka6 | 4.7(3) Move to a6 | Kb8 |
| 20 | Bd6+ | 4.7(4) Check on d6 | Ka8 |
| 21 | Bc6# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/switch.pgn)

<!-- /kbbk switch -->

### The position that once took 50 moves

From this start the longest game now takes **27 moves**. After
**5...Kc2**, turn the board halfway round. The bishops are on d4 and
e4 in our picture. The finish from b6 starts with **23.Bd2**, which
is Be7 in that picture.

<!-- kbbk direct -->

`8/8/8/8/8/8/8/K1k1B2B w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ka2 | 1.2 Clear a long diagonal | Kc2 |
| 2 | Bh4 | 1.6 Line up a bishop | Kc1 |
| 3 | Bf6 | 1.4 Take a long diagonal | Kd1 |
| 4 | Be5 | 1.3 Occupy the centre | Kc1 |
| 5 | Bd5 | 1.3 Occupy the centre | Kc2 |
| 6 | Ka3 | 2.1 Approach c5 or f5 | Kd2 |
| 7 | Kb4 | 2.1 Approach c5 or f5 | Kd3 |
| 8 | Kc5 | 2.1 Approach c5 or f5 | Kc2 |
| 9 | Kc4 | 2.1 Approach c5 or f5 | Kb1 |
| 10 | Kb4 | 2.3 Step to g5 | Kc1 |
| 11 | Be4 | 2.5(1) Cross with the first bishop | Kd1 |
| 12 | Bd4 | 2.5(2) Complete the central pair on rank five | Kd2 |
| 13 | Kc4 | 3.1 Wait beside the pair | Kd1 |
| 14 | Kc3 | 3.2 Take the lead | Ke2 |
| 15 | Kc2 | 3.3 Step to the seventh rank | Ke1 |
| 16 | Bf3 | 3.4(1) Raise the first bishop | Kf1 |
| 17 | Be3 | 3.4(2) Complete the pair on rank six | Ke1 |
| 18 | Kd3 | 4.3 Walk behind the bishops | Kf1 |
| 19 | Ke4 | 4.3 Walk behind the bishops | Ke1 |
| 20 | Kf4 | 4.3 Walk behind the bishops | Kf1 |
| 21 | Kg4 | 4.4 Wait on the fifth rank | Ke1 |
| 22 | Kg3 | 4.5 Step alongside the pair | Kf1 |
| 23 | Bd2 | 4.7(1) Move to e7 | Kg1 |
| 24 | Be2 | 4.7(2) Move to d7 | Kh1 |
| 25 | Kh3 | 4.7(3) Move to a6 | Kg1 |
| 26 | Be3+ | 4.7(4) Check on d6 | Kh1 |
| 27 | Bf3# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/direct.pgn)

<!-- /kbbk direct -->

### A longest game

The first twelve moves show seven different setup rules. Twice the
bishops need another route, **4.Bd6** and **8.Bb5**. After **12...Kf4**,
turn the board so that the h-file is at the top and h8 is on the left.
The final **33.Bf6#** is mate on c6 in that picture.

<!-- kbbk longest -->

`8/8/8/8/8/4k3/2B4B/K7 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ka2 | 1.2 Clear a long diagonal | Kd4 |
| 2 | Kb3 | 1.8 Approach the centre | Kd5 |
| 3 | Kb4 | 1.8 Approach the centre | Kd4 |
| 4 | Bd6 | 1.10 Find another route | Ke3 |
| 5 | Be5 | 1.4 Take a long diagonal | Kf3 |
| 6 | Ba4 | 1.6 Line up a bishop | Ke4 |
| 7 | Ba1 | 1.5 Move the bishop next to Black | Kd5 |
| 8 | Bb5 | 1.10 Find another route | Kd6 |
| 9 | Bf1 | 1.6 Line up a bishop | Kd5 |
| 10 | Bg2+ | 1.4 Take a long diagonal | Ke6 |
| 11 | Bd4 | 1.3 Occupy the centre | Kf5 |
| 12 | Bd5 | 1.3 Occupy the centre | Kf4 |
| 13 | Kc3 | 2.1 Approach c5 or f5 | Kg3 |
| 14 | Kd3 | 2.1 Approach c5 or f5 | Kh3 |
| 15 | Ke3 | 2.1 Approach c5 or f5 | Kh2 |
| 16 | Ke2 | 2.3 Step to g5 | Kg3 |
| 17 | Be5+ | 2.5(1) Cross with the first bishop | Kh3 |
| 18 | Be4 | 2.5(2) Complete the central pair on rank five | Kg4 |
| 19 | Ke3 | 3.1 Wait beside the pair | Kh4 |
| 20 | Kf3 | 3.2 Take the lead | Kg5 |
| 21 | Kg3 | 3.3 Step to the seventh rank | Kh5 |
| 22 | Bf6 | 3.4(1) Raise the first bishop | Kh6 |
| 23 | Bf5 | 3.4(2) Complete the pair on rank six | Kh5 |
| 24 | Kf4 | 4.3 Walk behind the bishops | Kh6 |
| 25 | Ke5 | 4.3 Walk behind the bishops | Kh5 |
| 26 | Ke6 | 4.3 Walk behind the bishops | Kh6 |
| 27 | Ke7 | 4.4 Wait on the fifth rank | Kh5 |
| 28 | Kf7 | 4.5 Step alongside the pair | Kh6 |
| 29 | Bg4 | 4.7(1) Move to e7 | Kh7 |
| 30 | Bg5 | 4.7(2) Move to d7 | Kh8 |
| 31 | Kf8 | 4.7(3) Move to a6 | Kh7 |
| 32 | Bf5+ | 4.7(4) Check on d6 | Kh8 |
| 33 | Bf6# | 4.7(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/longest.pgn)

<!-- /kbbk longest -->

## Verification

The [standalone controller](../../kbbk/src/controller.rs) implements these
rules. Its [graph check](../../kbbk/src/audit.rs) takes the longest result
over White's permitted choices and over Black's legal replies. A separate
[retrograde test](../../kbbk/tests/domain.rs) works backwards from checkmate
with unrestricted legal play to check which starts are winning.

See the [development measurement](../../decisions/kbbk-cages-2026-12-22.md)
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
