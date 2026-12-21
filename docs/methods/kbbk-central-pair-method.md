# The KBBK Central Pair method

© 2026 Daniel Bächli. Instructions licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Development draft.** We play White's king and two bishops on opposite
colours against Black's lone king. White moves first. Start with a fresh
halfmove clock and no previous occurrences of the position.

The [development check](../../decisions/kbbk-direct-finish-2026-12-21.md)
found a maximum of **38 White moves** for the controller, counting every
permitted White choice and every legal Black reply. The two drawn patterns
below explain why the starting domain matters.

## Plan of play

1. Walk our king to a square beside the centre.
2. Bring the two bishops together under his protection.
3. Turn the formation so that Black's king is ahead of the bishops.
4. Move the bishops forward as a pair until they reach the sixth rank.
5. Put our king on the side of the nearer corner and mate there.

## Definitions

**Next to.** One king step away, including diagonally.

**Distance.** Count files plus ranks. From b1 to d4 the distance is 2 + 3 = 5.
The distance to a group of squares is the distance to its nearest member.
Ignore occupied squares when measuring.

**Centre.** The four squares d4, e4, d5 and e5. The eight squares beside the
centre are c4, c5, d3, d6, e3, e6, f4 and f5. Each shares a side with the centre.

**Middle lines.** The line between files d and e and the line between ranks
4 and 5. A king touching one has a square just across it, one horizontal
or vertical step away. From e4 the two such squares are d4 and e5. From
d2 there is only e2. From c3 there is none.

**Board picture.** Imagine turning the board or looking at its mirror image
until the named pieces are in the places described. Read all squares and
directions in that picture until the instructions change it. Up means towards
rank 8, right means towards file h. A diagonal step changes both file and
rank by one.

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

## How to follow the instructions

Start in phase one. Use the first rule that supplies a move, skipping a
completed phase as directed. If several moves remain tied after applying
the rule, choose any of them. Let Black reply after **every** White move,
including between steps of a manoeuvre. Checkmate ends play immediately.

In **phases one and two**, consider only legal moves that pass these tests
before comparing destinations.

- Black cannot capture either bishop on the next move.
- Black is not stalemated.
- We do not move a bishop **into** a corner. A bishop already there may
  stay if the rules call for another move.

In **phases three to five**, simply play the stated moves. A number in
parentheses identifies one step of a manoeuvre. If an instruction gives
no move, continue on the same turn.

## Playing instructions

### Phase one. Bring our king beside the centre

If our king occupies one of **c4, c5, d3, d6, e3, e6, f4 or f5**, go to
phase two. Otherwise play one move and repeat this phase.

For every bishop rule in this phase, choose the qualifying destination
**farthest from Black's king**. Count files plus ranks. Compare both
bishops together when both qualify under the same rule.

- **1.1 Leave a corner.** Move a bishop out of a corner.
- **1.2 Approach the centre.** If our king can reduce his distance to
  the eight squares, bring him as close to them as possible.
- **1.3 Clear a square beside our king.** Move a bishop that now stands
  next to our king, including diagonally.
- **1.4 Cover the square across the middle.** Move a bishop so that it
  then attacks a square just across a middle line from Black's king.
  Count the attack even if Black could not move there anyway.
- **1.5 Move a bishop away.** Make any bishop move, still choosing the
  farthest qualifying destination.

### Phase two. Assemble the pair

Turn the picture so our king is on c4. Our targets are **d4 and d5**.
Leave each bishop already on a target there. If both are in place, go
to phase three. Otherwise play one move and repeat this phase.

For every bishop rule in this phase, choose the **lowest numbered
destination rank** available under that rule in the current picture.
Compare both bishops together when both qualify.

- **2.1 Put a bishop in place.** Move a bishop onto a target.
- **2.2 Line up a bishop.** Move a bishop so that it has a clear diagonal
  to its target immediately after our move.
- **2.3 Change sides.** Play Kc5 and swap top and bottom. Our king is
  again on c4 in the picture. The targets stay the same two squares.
- **2.4 Find another route.** Move a bishop that is off its target,
  still choosing the lowest destination rank.

### Phase three. Turn towards Black

Our pieces are on c4, d4 and d5. Check 3.1 once, then choose between
3.2 and 3.3.

- **3.1 Change sides if Black is next to a1.** If Black is on a2 or b1,
  play Kc5 and swap top and bottom as in 2.3. Use Black's new position
  after the reply for the next decision.
- **3.2 Turn the pair.** If Black is strictly closer to the nearest side
  file (a or h) than to the nearest end rank (1 or 8), play Kd3.
- **3.3 Open the diagonal.** Otherwise play Be4.

After Black replies to Kd3 or Be4, turn or reflect the picture until
the bishops stand side by side on a rank, our king immediately to their
right on the same rank and Black above them. **Keep this picture throughout
phase four.**

### Phase four. Advance the pair

Use the same procedure on the fourth and fifth ranks. Look at Black's
**current** square before each decision.

**Direction rule for both bishops.** Take one diagonal step up. Go
**up-right** if Black is strictly to the right of the bishop being moved
and the up-right square is empty. Otherwise go **up-left**, including
when Black is on that bishop's file.

- **4.1 Step forward.** If Black is to the right of both bishops or our
  king cannot legally step straight up, skip to 4.3. Otherwise move our
  king one square straight up and continue with 4.2.
- **4.2 Step forward again.** If Black is now exactly one rank above our
  king, step our king straight up once more. Continue with 4.3.
- **4.3 Advance the first bishop.** If Black is now to the right of both
  bishops, start with the right bishop. Otherwise start with the left.
  Move that bishop using the direction rule.
- **4.4 Advance the other bishop.** After Black replies, apply the same
  direction rule afresh to the other bishop.
- **4.5 Rejoin the pair.** If necessary, move our king in one step to
  the square immediately to the right of the new pair on its rank.
  With the bishops on rank 5, repeat from 4.1. On rank 6, go to 5.1.

### Phase five. Mate in the nearer corner

At the end of phase four our king stands immediately to the right of the
bishops. We want him on the **corner side** of the pair. In the picture
we use for the finish, the mating corner is a8.

- **5.1 Walk behind the bishops.** If both bishops are in the left half
  of the board (files a to d), walk our king around them in three moves.
  Step down-left, then left along rank 5, then up-left onto rank 6.
  Otherwise **swap left and right** in the picture without playing a move.
  This includes the central pair d6 and e6.

  Our king is now immediately to the left of the pair on a6, b6 or c6.
  Keep this picture until mate.

- **5.2 Clear the way.** If Black is on the right bishop's file, move
  the left bishop one diagonal step down-left. Otherwise go straight to 5.3.
- **5.3 Raise the right bishop.** Move the right bishop one diagonal
  step up-right.
- **5.4 Move the left bishop.** If our king is on a6, take the left
  bishop one step down-right and skip to 5.6. If our king is on b6 or c6,
  move the left bishop up-right to rank 7 in one move. It lands beside
  the other bishop. Continue with 5.5.
- **5.5 Step left.** Move our king one square left.
- **5.6 Bring the bishops to the sixth rank.** Count from our king's
  **current** square. Both destinations are on his rank.
  1. **5.6(1) Three files to the right.** Move a bishop to the square
     three files to the right of our king.
  2. **5.6(2) Two files to the right.** Move the other bishop to the
     square two files to his right.

  With our king on a6, the second move gives mate. With our king on b6,
  continue with 5.7.

- **5.7 Mate on d5.** Play Bd5#.

## Explanations

### What to look for

**Approaching the centre.** From outside the central four squares, count
files plus ranks to the nearest of those four and subtract one. From inside
the centre the distance to the eight destinations is one. From a1, Kb2
shortens the distance by two. Ka2 and Kb1 each shorten it by one. In 1.2,
choose Kb2 if all three are available.

**Choosing a rank.** With our king on c4, bishops on b1 and c1 and Black
on e1, Bb2 and Be3 would line up the c1 bishop for d4. Be4 would line up
the b1 bishop for d5. Rule 2.2 selects **Bb2** because rank 2 is the
lowest of the three. Likewise in 2.1, prefer d4 if both targets can be
occupied on this move.

**Reading Black's reply.** With our king on f4, bishops on d4 and e4
and Black on e6, Black guards f5. Skip both king steps. Black is on
the right bishop's file, so start with the left bishop and play Be5.
After ...Kd7 or ...Ke7 play Bd5. After ...Kf7 play Bf5 instead. The
second bishop responds to Black's new file.

**Timing the finish.** With our king on a6, the bishops on b6 and c6
and Black on c8, the immediate Bd7+ would lose a bishop to ...Kxd7.
Rule 5.2 gives Ba5, forcing ...Kb8. Now Bd7 forces ...Ka8. After
Bb4 and ...Kb8, count three files from a6 to d6 and two files to c6.
The finish is Bd6+ Ka8 Bc6#.

**Counting from the king.** If our king starts the finish on c6, he
steps to b6 in 5.5. The two destinations in 5.6 are now e6 and d6.
The bishop on e6 gives mate on d5.

### Reading the game scores

The moves use the actual squares. Directions in the rule names use the
current board picture. In five games both sides prolong the game whenever
they have a choice. The 31-move game shows a particular defence and can
be compared with the longest defence from the same position.

### The two central files

Turn the board halfway around to see Black on a2. We change sides with
Kf4+ and open the diagonal with Bd4. From moves 3 to 10 the picture
matches the actual board. Black is on f7, to the right of the pair,
so our right bishop leads with Bf5.

After 10...Kd8 our bishops stand on d6 and e6. We choose the corner
on our king's side, h8, and swap left and right. Our king is now on c6
in the picture. Rule 5.7 gives mate on d5, which is e5 on the actual board.

<!-- kbbk corner -->

`8/7k/8/4BK2/4B3/8/8/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Kf4+ | 3.1 Change sides if Black is next to a1 | Kg8 |
| 2 | Bd4 | 3.3 Open the diagonal | Kf7 |
| 3 | Bf5 | 4.3 Advance the first bishop | Ke7 |
| 4 | Be5 | 4.4 Advance the other bishop | Kf7 |
| 5 | Kg5 | 4.5 Rejoin the pair | Ke8 |
| 6 | Kg6 | 4.1 Step forward | Ke7 |
| 7 | Kg7 | 4.2 Step forward again | Ke8 |
| 8 | Bd6 | 4.3 Advance the first bishop | Kd8 |
| 9 | Be6 | 4.4 Advance the other bishop | Ke8 |
| 10 | Kf6 | 4.5 Rejoin the pair | Kd8 |
| 11 | Bf5 | 5.2 Clear the way | Ke8 |
| 12 | Bc7 | 5.3 Raise the right bishop | Kf8 |
| 13 | Bd7 | 5.4 Move the left bishop | Kg8 |
| 14 | Kg6 | 5.5 Step left | Kf8 |
| 15 | Bd6+ | 5.6(1) Three files to the right | Kg8 |
| 16 | Be6+ | 5.6(2) Two files to the right | Kh8 |
| 17 | Be5# | 5.7 Mate on d5 |  |

[Annotated PGN](examples/kbbk/corner.pgn)

<!-- /kbbk corner -->

### A game with twenty-one rules

This game uses every rule in phases one and two. On move 3, Bh4 clears
e1 beside our king. On move 4, Bf1 covers d3 across the middle from
Black's king on e3. Watch the two changes of sides. Ke3 on move 14
helps us assemble the pair. Kd3 on move 17 responds to Black's approach
to the corner.

<!-- kbbk setup -->

`8/8/8/8/3k4/8/8/2K1B2B w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bg2 | 1.1 Leave a corner | Ke3 |
| 2 | Kd1 | 1.2 Approach the centre | Kd3 |
| 3 | Bh4 | 1.3 Clear a square beside our king | Ke3 |
| 4 | Bf1 | 1.4 Cover the square across the middle | Kf3 |
| 5 | Kd2 | 1.2 Approach the centre | Ke4 |
| 6 | Bf2 | 1.4 Cover the square across the middle | Kf3 |
| 7 | Ba7 | 1.5 Move a bishop away | Ke4 |
| 8 | Bb8 | 1.4 Cover the square across the middle | Kf3 |
| 9 | Kd3 | 1.2 Approach the centre | Kf2 |
| 10 | Be2 | 2.4 Find another route | Kg2 |
| 11 | Ba7 | 2.2 Line up a bishop | Kg3 |
| 12 | Bd4 | 2.1 Put a bishop in place | Kf4 |
| 13 | Bd1 | 2.4 Find another route | Kg3 |
| 14 | Ke3 | 2.3 Change sides | Kg2 |
| 15 | Bf3+ | 2.2 Line up a bishop | Kg1 |
| 16 | Be4 | 2.1 Put a bishop in place | Kh2 |
| 17 | Kd3 | 3.1 Change sides if Black is next to a1 | Kg3 |
| 18 | Bd5 | 3.3 Open the diagonal | Kg4 |
| 19 | Ke3 | 4.1 Step forward | Kf5 |
| 20 | Kf3 | 4.2 Step forward again | Kg5 |
| 21 | Be6 | 4.3 Advance the first bishop | Kh4 |
| 22 | Be5 | 4.4 Advance the other bishop | Kg5 |
| 23 | Ke4 | 4.5 Rejoin the pair | Kh5 |
| 24 | Kf4 | 4.1 Step forward | Kg6 |
| 25 | Kg4 | 4.2 Step forward again | Kh6 |
| 26 | Bf7 | 4.3 Advance the first bishop | Kh7 |
| 27 | Bf6 | 4.4 Advance the other bishop | Kh6 |
| 28 | Kf5 | 4.5 Rejoin the pair | Kh7 |
| 29 | Ke6 | 5.1 Walk behind the bishops | Kh6 |
| 30 | Ke7 | 5.1 Walk behind the bishops | Kh7 |
| 31 | Kf8 | 5.1 Walk behind the bishops | Kh6 |
| 32 | Be8 | 5.2 Clear the way | Kh7 |
| 33 | Bg5 | 5.3 Raise the right bishop | Kh8 |
| 34 | Bd7 | 5.4 Move the left bishop | Kh7 |
| 35 | Bf5+ | 5.6(1) Three files to the right | Kh8 |
| 36 | Bf6# | 5.6(2) Two files to the right |  |

[Annotated PGN](examples/kbbk/setup.pgn)

<!-- /kbbk setup -->

### Turning the pair and leading twice

Start with the picture turned halfway around. Black is on h7 in that
picture, so 3.2 gives Ke6 on the actual board. After 1...Kb3, put the
a-file at the top and rank 8 on the right. Our king is on f4 in the new
picture. He steps to f5, then to f6 because Black's reply has brought
the lone king to d6, just one rank ahead.

<!-- kbbk switch -->

`8/8/8/4BK2/4B3/8/k7/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Ke6 | 3.2 Turn the pair | Kb3 |
| 2 | Kd6 | 4.1 Step forward | Kc4 |
| 3 | Kc6 | 4.2 Step forward again | Kb3 |
| 4 | Bd3 | 4.3 Advance the first bishop | Ka2 |
| 5 | Bd4 | 4.4 Advance the other bishop | Ka3 |
| 6 | Kd5 | 4.5 Rejoin the pair | Ka2 |
| 7 | Kc5 | 4.1 Step forward | Kb3 |
| 8 | Kb5 | 4.2 Step forward again | Ka3 |
| 9 | Bc2 | 4.3 Advance the first bishop | Ka2 |
| 10 | Bc3 | 4.4 Advance the other bishop | Ka3 |
| 11 | Kc4 | 4.5 Rejoin the pair | Ka2 |
| 12 | Kd3 | 5.1 Walk behind the bishops | Ka3 |
| 13 | Kd2 | 5.1 Walk behind the bishops | Ka2 |
| 14 | Kc1 | 5.1 Walk behind the bishops | Ka3 |
| 15 | Bd1 | 5.2 Clear the way | Ka2 |
| 16 | Bb4 | 5.3 Raise the right bishop | Ka1 |
| 17 | Be2 | 5.4 Move the left bishop | Ka2 |
| 18 | Bc4+ | 5.6(1) Three files to the right | Ka1 |
| 19 | Bc3# | 5.6(2) Two files to the right |  |

[Annotated PGN](examples/kbbk/switch.pgn)

<!-- /kbbk switch -->

### Black starts on b1

Play Kc5 and swap top and bottom. After 1...Kc1, Black is on c8 in the
picture. Open the diagonal with Be5 on the actual board. From move 3,
look at the board turned halfway around. After 12...Kg1 the bishops
are on b6 and c6 in that picture. Our king walks behind them from d6
via c5 and b5 to a6.

<!-- kbbk b1 -->

`8/8/8/3B4/2KB4/8/8/1k6 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Kc5 | 3.1 Change sides if Black is next to a1 | Kc1 |
| 2 | Be5 | 3.3 Open the diagonal | Kd2 |
| 3 | Kc4 | 4.1 Step forward | Ke3 |
| 4 | Kc3 | 4.2 Step forward again | Ke2 |
| 5 | Bf4 | 4.3 Advance the first bishop | Kd1 |
| 6 | Be4 | 4.4 Advance the other bishop | Ke1 |
| 7 | Kd4 | 4.5 Rejoin the pair | Kf1 |
| 8 | Kd3 | 4.1 Step forward | Kf2 |
| 9 | Kd2 | 4.2 Step forward again | Kf1 |
| 10 | Bg3 | 4.3 Advance the first bishop | Kg1 |
| 11 | Bf3 | 4.4 Advance the other bishop | Kf1 |
| 12 | Ke3 | 4.5 Rejoin the pair | Kg1 |
| 13 | Kf4 | 5.1 Walk behind the bishops | Kf1 |
| 14 | Kg4 | 5.1 Walk behind the bishops | Kg1 |
| 15 | Kh3 | 5.1 Walk behind the bishops | Kf1 |
| 16 | Bh4 | 5.2 Clear the way | Kg1 |
| 17 | Be2 | 5.3 Raise the right bishop | Kh1 |
| 18 | Bg5 | 5.4 Move the left bishop | Kg1 |
| 19 | Be3+ | 5.6(1) Three files to the right | Kh1 |
| 20 | Bf3# | 5.6(2) Two files to the right |  |

[Annotated PGN](examples/kbbk/b1.pgn)

<!-- /kbbk b1 -->

### The direct finish in 31 moves

After 26...Kc8 our king stands on a6 with the bishops on b6 and c6.
Use the actual board for the finish. Black is directly above the right
bishop, so 27.Ba5 forces 27...Kb8. Our king stays on a6. The bishops
finish the game with **28.Bd7 Ka8 29.Bb4 Kb8 30.Bd6+ Ka8 31.Bc6#**.
Every Black reply from 27.Ba5 is forced.

<!-- kbbk direct -->

`8/8/8/8/8/8/8/K1k1B2B w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bb7 | 1.1 Leave a corner | Kd1 |
| 2 | Bh4 | 1.4 Cover the square across the middle | Kc2 |
| 3 | Ka2 | 1.2 Approach the centre | Kc3 |
| 4 | Ka3 | 1.2 Approach the centre | Kc4 |
| 5 | Ka4 | 1.2 Approach the centre | Kc5 |
| 6 | Ba6 | 1.4 Cover the square across the middle | Kb6 |
| 7 | Bf1 | 1.5 Move a bishop away | Kc5 |
| 8 | Be2 | 1.4 Cover the square across the middle | Kd4 |
| 9 | Kb4 | 1.2 Approach the centre | Ke3 |
| 10 | Ba6 | 1.4 Cover the square across the middle | Ke4 |
| 11 | Kc4 | 1.2 Approach the centre | Ke5 |
| 12 | Bf2 | 2.2 Line up a bishop | Kd6 |
| 13 | Bd4 | 2.1 Put a bishop in place | Kc6 |
| 14 | Bb5+ | 2.4 Find another route | Kd6 |
| 15 | Ba4 | 2.4 Find another route | Kc7 |
| 16 | Kc5 | 2.3 Change sides | Kb7 |
| 17 | Bc6+ | 2.2 Line up a bishop | Ka6 |
| 18 | Bd5 | 2.1 Put a bishop in place | Ka7 |
| 19 | Kc4+ | 3.1 Change sides if Black is next to a1 | Kb8 |
| 20 | Be4 | 3.3 Open the diagonal | Kc7 |
| 21 | Bc5 | 4.3 Advance the first bishop | Kd7 |
| 22 | Bd5 | 4.4 Advance the other bishop | Kc7 |
| 23 | Kb5 | 4.5 Rejoin the pair | Kb8 |
| 24 | Bb6 | 4.3 Advance the first bishop | Kc8 |
| 25 | Bc6 | 4.4 Advance the other bishop | Kb8 |
| 26 | Ka6 | 4.5 Rejoin the pair | Kc8 |
| 27 | Ba5 | 5.2 Clear the way | Kb8 |
| 28 | Bd7 | 5.3 Raise the right bishop | Ka8 |
| 29 | Bb4 | 5.4 Move the left bishop | Kb8 |
| 30 | Bd6+ | 5.6(1) Three files to the right | Ka8 |
| 31 | Bc6# | 5.6(2) Two files to the right |  |

[Annotated PGN](examples/kbbk/direct.pgn)

<!-- /kbbk direct -->

### A longest defence

Compare the preceding game up to 17.Bc6+. Black now chooses 17...Ka7
and we eventually mate in the other corner. After 30...Kg8 our king on
e6 must pass behind the bishops on f6 and g6. Follow the king's path
through f5 and g5 to h6. The final five White moves are the mirror
image of moves 27 to 31 in the preceding game.

<!-- kbbk longest -->

`8/8/8/8/8/8/8/K1k1B2B w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bb7 | 1.1 Leave a corner | Kd1 |
| 2 | Bh4 | 1.4 Cover the square across the middle | Kc2 |
| 3 | Ka2 | 1.2 Approach the centre | Kc3 |
| 4 | Ka3 | 1.2 Approach the centre | Kc4 |
| 5 | Ka4 | 1.2 Approach the centre | Kc5 |
| 6 | Ba6 | 1.4 Cover the square across the middle | Kb6 |
| 7 | Bf1 | 1.5 Move a bishop away | Kc5 |
| 8 | Be2 | 1.4 Cover the square across the middle | Kd4 |
| 9 | Kb4 | 1.2 Approach the centre | Ke3 |
| 10 | Ba6 | 1.4 Cover the square across the middle | Ke4 |
| 11 | Kc4 | 1.2 Approach the centre | Ke5 |
| 12 | Bf2 | 2.2 Line up a bishop | Kd6 |
| 13 | Bd4 | 2.1 Put a bishop in place | Kc6 |
| 14 | Bb5+ | 2.4 Find another route | Kd6 |
| 15 | Ba4 | 2.4 Find another route | Kc7 |
| 16 | Kc5 | 2.3 Change sides | Kb7 |
| 17 | Bc6+ | 2.2 Line up a bishop | Ka7 |
| 18 | Bd5 | 2.1 Put a bishop in place | Kb8 |
| 19 | Kc4 | 3.1 Change sides if Black is next to a1 | Kc7 |
| 20 | Be4 | 3.3 Open the diagonal | Kd7 |
| 21 | Kc5 | 4.1 Step forward | Ke6 |
| 22 | Kc6 | 4.2 Step forward again | Ke7 |
| 23 | Bf5 | 4.3 Advance the first bishop | Kf7 |
| 24 | Be5 | 4.4 Advance the other bishop | Ke7 |
| 25 | Kd5 | 4.5 Rejoin the pair | Ke8 |
| 26 | Kd6 | 4.1 Step forward | Kf7 |
| 27 | Kd7 | 4.2 Step forward again | Kf8 |
| 28 | Bg6 | 4.3 Advance the first bishop | Kg8 |
| 29 | Bf6 | 4.4 Advance the other bishop | Kf8 |
| 30 | Ke6 | 4.5 Rejoin the pair | Kg8 |
| 31 | Kf5 | 5.1 Walk behind the bishops | Kf8 |
| 32 | Kg5 | 5.1 Walk behind the bishops | Kg8 |
| 33 | Kh6 | 5.1 Walk behind the bishops | Kf8 |
| 34 | Bh5 | 5.2 Clear the way | Kg8 |
| 35 | Be7 | 5.3 Raise the right bishop | Kh8 |
| 36 | Bg4 | 5.4 Move the left bishop | Kg8 |
| 37 | Be6+ | 5.6(1) Three files to the right | Kh8 |
| 38 | Bf6# | 5.6(2) Two files to the right |  |

[Annotated PGN](examples/kbbk/longest.pgn)

<!-- /kbbk longest -->

## Verification

The [standalone controller](../../kbbk/src/controller.rs) implements these
rules. Its [graph check](../../kbbk/src/audit.rs) takes the longest result
over White's permitted choices and over Black's legal replies. A separate
[retrograde test](../../kbbk/tests/domain.rs) works backwards from checkmate
with unrestricted legal play to check which starts are winning.

See the [development measurement](../../decisions/kbbk-direct-finish-2026-12-21.md)
for the scope, source identity and result, and the [running instructions](../../kbbk/README.md)
to check a line or play a different defence.

## Related reading

The use of neighbouring bishop diagonals to confine the king and the two
checks at the end are familiar ideas. Compare Jesús de la Villa, *100 Basic
Endgames You Must Know* (2026), chapter 1, ending 7, José Raúl Capablanca,
*Chess Fundamentals*, chapter I, example 3, and Carsten Hansen, *Chess
Endgames For Dummies*, chapter 2. For an example of the bishops advancing
together from the centre, see Anton Shuravin's
[How to Checkmate with Two Bishops](https://chessdoctrine.com/blog/how-to-checkmate-with-two-bishops/).
The setup rules, move order and continuations here form the project's
Central Pair procedure.
