# The KBBK Central Pair method

© 2026 Daniel Bächli. Instructions licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Development draft.** We play White's king and two bishops on opposite
colours against Black's lone king. White moves first. Start with a fresh
halfmove clock and no previous occurrences of the position.

The [development check](../../decisions/kbbk-single-step-2026-12-21.md)
found a maximum of **50 White moves** for the controller, counting every
permitted White choice and every legal Black reply. The two drawn patterns
below explain why the starting domain matters.

## Plan of play

1. Walk our king to a square beside the centre.
2. Bring the two bishops together under his protection.
3. Turn the formation so that Black's king is ahead of the bishops.
4. Move the bishops forward as a pair until they reach the sixth rank.
5. Slide the formation along that rank to the corner and give two checks.

The same advance works on the fourth and fifth ranks. The same four moves
slide the formation one file at a time.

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
right on the same rank and Black above them. **Keep this picture to the
end of the game.**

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

### Phase five. Slide to the corner and mate

- **5.1 Start a slide.**
  1. **5.1(1) Bishop down and right.** Move the right bishop one
     diagonal step down-right.
  2. **5.1(2) King one file left.** Move our king onto the square the
     bishop vacated.

  If our king has reached **b6**, go straight to 5.3. Otherwise use 5.2.

- **5.2 Complete the slide.** Move the same bishop twice.
  1. **5.2(1) Bishop down and left.** Take one diagonal step down-left.
  2. **5.2(2) Bishop two squares up and left.** Go two diagonal steps
     up-left in a single move.

  That bishop is now the left bishop. Repeat from 5.1 with the new right bishop.

- **5.3 Give two checks.** Our bishops are on a6 and c5. Both take
  one diagonal step **up-right**.
  1. **5.3(1) Check.** Start with the bishop that gives check.
  2. **5.3(2) Mate.** Move the other bishop to give mate.

  Against Ka8 play **Bb7+** then **Bd6#**. Against Kb8 play **Bd6+**
  then **Bb7#**.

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

**Sliding.** With bishops on d6 and e6 and our king on f6, play Bf5,
Ke6, Be4, Bc6. The other bishop stays on d6. Now the d6 bishop takes
the same route one file farther left. On the final slide, stop as soon
as our king reaches b6 and give the two checks.

### Reading the game scores

The moves use the actual squares. Directions in the rule names use the
current board picture. Each game follows one of the longest permitted
lines from its starting position. Both sides prolong the game whenever
they have a choice.

### The corner and the two checks

Turn the board halfway around to see Black on a2. We change sides with
Kf4+ and open the diagonal with Bd4. From move 3 the picture matches
the actual board. Black is on f7, to the right of the pair, so our right
bishop leads with Bf5. After 30...Kb8, Bd6 gives the first check.

<!-- kbbk corner -->

`8/7k/8/4BK2/4B3/8/8/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Kf4+ | 3.1 Change sides if Black is next to a1 | Kg8 |
| 2 | Bd4 | 3.3 Open the diagonal | Kf7 |
| 3 | Bf5 | 4.3 Advance the first bishop | Ke7 |
| 4 | Be5 | 4.4 Advance the other bishop | Kf7 |
| 5 | Kg5 | 4.5 Rejoin the pair | Kg8 |
| 6 | Bg6 | 4.3 Advance the first bishop | Kf8 |
| 7 | Bf6 | 4.4 Advance the other bishop | Kg8 |
| 8 | Kh6 | 4.5 Rejoin the pair | Kf8 |
| 9 | Bh5 | 5.1(1) Bishop down and right | Kg8 |
| 10 | Kg6 | 5.1(2) King one file left | Kf8 |
| 11 | Bg4 | 5.2(1) Bishop down and left | Ke8 |
| 12 | Be6 | 5.2(2) Bishop two squares up and left | Kf8 |
| 13 | Bg5 | 5.1(1) Bishop down and right | Ke8 |
| 14 | Kf6 | 5.1(2) King one file left | Kd8 |
| 15 | Bf4 | 5.2(1) Bishop down and left | Ke8 |
| 16 | Bd6 | 5.2(2) Bishop two squares up and left | Kd8 |
| 17 | Bf5 | 5.1(1) Bishop down and right | Ke8 |
| 18 | Ke6 | 5.1(2) King one file left | Kd8 |
| 19 | Be4 | 5.2(1) Bishop down and left | Kc8 |
| 20 | Bc6 | 5.2(2) Bishop two squares up and left | Kd8 |
| 21 | Be5 | 5.1(1) Bishop down and right | Kc8 |
| 22 | Kd6 | 5.1(2) King one file left | Kb8 |
| 23 | Bd4 | 5.2(1) Bishop down and left | Kc8 |
| 24 | Bb6 | 5.2(2) Bishop two squares up and left | Kb8 |
| 25 | Bd5 | 5.1(1) Bishop down and right | Kc8 |
| 26 | Kc6 | 5.1(2) King one file left | Kb8 |
| 27 | Bc4 | 5.2(1) Bishop down and left | Ka8 |
| 28 | Ba6 | 5.2(2) Bishop two squares up and left | Kb8 |
| 29 | Bc5 | 5.1(1) Bishop down and right | Ka8 |
| 30 | Kb6 | 5.1(2) King one file left | Kb8 |
| 31 | Bd6+ | 5.3(1) Check | Ka8 |
| 32 | Bb7# | 5.3(2) Mate |  |

[Annotated PGN](examples/kbbk/corner.pgn)

<!-- /kbbk corner -->

### A game with seventeen rules

This game uses every rule in phases one and two. On move 3, Bh4 clears
e1 beside our king. On move 4, Bf1 covers d3 across the middle from
Black's king on e3. Watch the two changes of sides. Ke3 on move 14
helps us assemble the pair. Kd3+ on move 17 responds to Black's approach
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
| 15 | Bf3+ | 2.2 Line up a bishop | Kf1 |
| 16 | Be4 | 2.1 Put a bishop in place | Kg1 |
| 17 | Kd3+ | 3.1 Change sides if Black is next to a1 | Kh2 |
| 18 | Bd5 | 3.3 Open the diagonal | Kg3 |
| 19 | Be3 | 4.3 Advance the first bishop | Kh2 |
| 20 | Be4 | 4.4 Advance the other bishop | Kg3 |
| 21 | Ke2 | 4.5 Rejoin the pair | Kh2 |
| 22 | Bf2 | 4.3 Advance the first bishop | Kh3 |
| 23 | Bf3 | 4.4 Advance the other bishop | Kh2 |
| 24 | Kf1 | 4.5 Rejoin the pair | Kh3 |
| 25 | Be1 | 5.1(1) Bishop down and right | Kh2 |
| 26 | Kf2 | 5.1(2) King one file left | Kh3 |
| 27 | Bd2 | 5.2(1) Bishop down and left | Kh2 |
| 28 | Bf4+ | 5.2(2) Bishop two squares up and left | Kh3 |
| 29 | Be2 | 5.1(1) Bishop down and right | Kh4 |
| 30 | Kf3 | 5.1(2) King one file left | Kh3 |
| 31 | Bd3 | 5.2(1) Bishop down and left | Kh4 |
| 32 | Bf5 | 5.2(2) Bishop two squares up and left | Kh5 |
| 33 | Be3 | 5.1(1) Bishop down and right | Kh4 |
| 34 | Kf4 | 5.1(2) King one file left | Kh5 |
| 35 | Bd4 | 5.2(1) Bishop down and left | Kh4 |
| 36 | Bf6+ | 5.2(2) Bishop two squares up and left | Kh5 |
| 37 | Be4 | 5.1(1) Bishop down and right | Kh6 |
| 38 | Kf5 | 5.1(2) King one file left | Kh5 |
| 39 | Bd5 | 5.2(1) Bishop down and left | Kh6 |
| 40 | Bf7 | 5.2(2) Bishop two squares up and left | Kh7 |
| 41 | Be5 | 5.1(1) Bishop down and right | Kh6 |
| 42 | Kf6 | 5.1(2) King one file left | Kh7 |
| 43 | Bd6 | 5.2(1) Bishop down and left | Kh6 |
| 44 | Bf8+ | 5.2(2) Bishop two squares up and left | Kh7 |
| 45 | Be6 | 5.1(1) Bishop down and right | Kh8 |
| 46 | Kf7 | 5.1(2) King one file left | Kh7 |
| 47 | Bf5+ | 5.3(1) Check | Kh8 |
| 48 | Bg7# | 5.3(2) Mate |  |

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
| 6 | Kd5 | 4.5 Rejoin the pair | Kb4 |
| 7 | Bc4 | 4.3 Advance the first bishop | Ka5 |
| 8 | Bc5 | 4.4 Advance the other bishop | Ka4 |
| 9 | Kc6 | 4.5 Rejoin the pair | Ka5 |
| 10 | Bd6 | 5.1(1) Bishop down and right | Ka4 |
| 11 | Kc5 | 5.1(2) King one file left | Ka3 |
| 12 | Be5 | 5.2(1) Bishop down and left | Ka4 |
| 13 | Bc3 | 5.2(2) Bishop two squares up and left | Ka3 |
| 14 | Bd5 | 5.1(1) Bishop down and right | Ka4 |
| 15 | Kc4 | 5.1(2) King one file left | Ka3 |
| 16 | Be4 | 5.2(1) Bishop down and left | Ka2 |
| 17 | Bc2 | 5.2(2) Bishop two squares up and left | Ka3 |
| 18 | Bd4 | 5.1(1) Bishop down and right | Ka2 |
| 19 | Kc3 | 5.1(2) King one file left | Ka1 |
| 20 | Be3 | 5.2(1) Bishop down and left | Ka2 |
| 21 | Bc1 | 5.2(2) Bishop two squares up and left | Ka1 |
| 22 | Bd3 | 5.1(1) Bishop down and right | Ka2 |
| 23 | Kc2 | 5.1(2) King one file left | Ka1 |
| 24 | Bb2+ | 5.3(1) Check | Ka2 |
| 25 | Bc4# | 5.3(2) Mate |  |

[Annotated PGN](examples/kbbk/switch.pgn)

<!-- /kbbk switch -->

### Black starts on b1

Play Kc5 and swap top and bottom. After 1...Kc1, Black is on c8 in the
picture. Open the diagonal with Be5 on the actual board. From move 3,
look at the board turned halfway around. At the end, 30...Kh1 puts
Black on a8 in this picture. The check on b7 comes first this time.

<!-- kbbk b1 -->

`8/8/8/3B4/2KB4/8/8/1k6 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Kc5 | 3.1 Change sides if Black is next to a1 | Kc1 |
| 2 | Be5 | 3.3 Open the diagonal | Kb1 |
| 3 | Bc4 | 4.3 Advance the first bishop | Kc1 |
| 4 | Bd4 | 4.4 Advance the other bishop | Kb1 |
| 5 | Kb4 | 4.5 Rejoin the pair | Kc2 |
| 6 | Bc3 | 4.3 Advance the first bishop | Kb1 |
| 7 | Bb3 | 4.4 Advance the other bishop | Kc1 |
| 8 | Ka3 | 4.5 Rejoin the pair | Kb1 |
| 9 | Ba4 | 5.1(1) Bishop down and right | Kc1 |
| 10 | Kb3 | 5.1(2) King one file left | Kb1 |
| 11 | Bb5 | 5.2(1) Bishop down and left | Kc1 |
| 12 | Bd3 | 5.2(2) Bishop two squares up and left | Kd1 |
| 13 | Bb4 | 5.1(1) Bishop down and right | Kc1 |
| 14 | Kc3 | 5.1(2) King one file left | Kd1 |
| 15 | Bc5 | 5.2(1) Bishop down and left | Kc1 |
| 16 | Be3+ | 5.2(2) Bishop two squares up and left | Kd1 |
| 17 | Bc4 | 5.1(1) Bishop down and right | Ke1 |
| 18 | Kd3 | 5.1(2) King one file left | Kd1 |
| 19 | Bd5 | 5.2(1) Bishop down and left | Ke1 |
| 20 | Bf3 | 5.2(2) Bishop two squares up and left | Kf1 |
| 21 | Bd4 | 5.1(1) Bishop down and right | Ke1 |
| 22 | Ke3 | 5.1(2) King one file left | Kf1 |
| 23 | Be5 | 5.2(1) Bishop down and left | Ke1 |
| 24 | Bg3+ | 5.2(2) Bishop two squares up and left | Kf1 |
| 25 | Be4 | 5.1(1) Bishop down and right | Kg1 |
| 26 | Kf3 | 5.1(2) King one file left | Kf1 |
| 27 | Bf5 | 5.2(1) Bishop down and left | Kg1 |
| 28 | Bh3 | 5.2(2) Bishop two squares up and left | Kh1 |
| 29 | Bf4 | 5.1(1) Bishop down and right | Kg1 |
| 30 | Kg3 | 5.1(2) King one file left | Kh1 |
| 31 | Bg2+ | 5.3(1) Check | Kg1 |
| 32 | Be3# | 5.3(2) Mate |  |

[Annotated PGN](examples/kbbk/b1.pgn)

<!-- /kbbk b1 -->

### A longest defence

The bishop leaves h1 for b7. After 1...Kd1, Bh4 covers e1 across the
middle. On move 16 we change sides to finish assembling the pair. On
move 19 we change sides again because Black's king is next to a1 in
the new picture. The pair reaches the sixth rank on move 25. From
move 27, count five full slides and the start of a sixth before the
two checks.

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
| 27 | Ba5 | 5.1(1) Bishop down and right | Kb8 |
| 28 | Kb6 | 5.1(2) King one file left | Kc8 |
| 29 | Bb4 | 5.2(1) Bishop down and left | Kb8 |
| 30 | Bd6+ | 5.2(2) Bishop two squares up and left | Kc8 |
| 31 | Bb5 | 5.1(1) Bishop down and right | Kd8 |
| 32 | Kc6 | 5.1(2) King one file left | Kc8 |
| 33 | Bc4 | 5.2(1) Bishop down and left | Kd8 |
| 34 | Be6 | 5.2(2) Bishop two squares up and left | Ke8 |
| 35 | Bc5 | 5.1(1) Bishop down and right | Kd8 |
| 36 | Kd6 | 5.1(2) King one file left | Ke8 |
| 37 | Bd4 | 5.2(1) Bishop down and left | Kd8 |
| 38 | Bf6+ | 5.2(2) Bishop two squares up and left | Ke8 |
| 39 | Bd5 | 5.1(1) Bishop down and right | Kf8 |
| 40 | Ke6 | 5.1(2) King one file left | Ke8 |
| 41 | Be4 | 5.2(1) Bishop down and left | Kf8 |
| 42 | Bg6 | 5.2(2) Bishop two squares up and left | Kg8 |
| 43 | Be5 | 5.1(1) Bishop down and right | Kf8 |
| 44 | Kf6 | 5.1(2) King one file left | Kg8 |
| 45 | Bf4 | 5.2(1) Bishop down and left | Kf8 |
| 46 | Bh6+ | 5.2(2) Bishop two squares up and left | Kg8 |
| 47 | Bf5 | 5.1(1) Bishop down and right | Kh8 |
| 48 | Kg6 | 5.1(2) King one file left | Kg8 |
| 49 | Be6+ | 5.3(1) Check | Kh8 |
| 50 | Bg7# | 5.3(2) Mate |  |

[Annotated PGN](examples/kbbk/longest.pgn)

<!-- /kbbk longest -->

## Verification

The [standalone controller](../../kbbk/src/controller.rs) implements these
rules. Its [graph check](../../kbbk/src/audit.rs) takes the longest result
over White's permitted choices and over Black's legal replies. A separate
[retrograde test](../../kbbk/tests/domain.rs) works backwards from checkmate
with unrestricted legal play to check which starts are winning.

See the [development measurement](../../decisions/kbbk-single-step-2026-12-21.md)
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
