# The KBBK Central Pair method

© 2026 Daniel Bächli. Instructions licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Development draft.** We play White's king and two bishops on opposite
colours against Black's lone king. White moves first. Start with a fresh
halfmove clock and no previous occurrences of the position.

The aim is to mate in at most 50 White moves from every winning start.
The [development check](../../decisions/kbbk-central-pair-2026-12-21.md)
found a maximum of **47 White moves** for the controller, counting every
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

**Next to.** One king step away, including diagonally. A bishop next to
Black's king is *attacked* even when our king protects it.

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

Start in phase one. Skip a completed phase as directed. Read the rules in
order from the indicated rule and play the first one that supplies a move.
A bold heading names the rule. Its number identifies the phase and the rule
within it. When several moves qualify, any of them will do. A rule that
gives a move without a condition always supplies that move when reached.

In **phases one and two**, consider only legal moves that meet these three
tests. Apply them before comparing distances.

- Black cannot capture either bishop on the next move.
- Black is not stalemated.
- If a bishop is in a corner after our move, check for one trap. Picture
  that bishop on a1. Avoid leaving Black's king on c1, our king on c3 and
  the other bishop on the b3–g8 diagonal, all at once. Check either edge
  from the corner. Black could play Kb1 and reach the second drawn start.

When told to move a bishop *away*, choose the qualifying destination farthest
from Black's king. Compare both bishops together when both qualify.

In **phases three to five**, play the stated moves. The three setup tests are
no longer needed. A number in parentheses marks a step of a manoeuvre.
Let Black reply after every White move, even between steps. Complete a
manoeuvre before making another decision. When a rule gives a move,
continue after Black's reply. When it gives no move, go straight to the
next instruction on the same turn. Checkmate ends play immediately.

## Playing instructions

### Phase one. Bring our king beside the centre

If our king already stands on one of the eight squares beside the centre,
proceed to phase two. Otherwise begin with 1.1. After each move, proceed
to phase two if our king has arrived. Otherwise continue with 1.1.

- **1.1 Approach the centre.** If our king can reduce his distance to the
  eight squares, move him as close to them as possible.
- **1.2 Clear a square beside a king.** If we can move a bishop that now
  stands next to either king, move such a bishop away.
- **1.3 Cover the square across the middle.** If we can move a bishop so
  that it then attacks a square just across a middle line from Black's king,
  move such a bishop away subject to that condition.
- **1.4 Bring a bishop inside.** If a bishop can move to one of the sixteen
  squares on files c to f and ranks 3 to 6, move a bishop away choosing
  among those destinations. The bishop may start inside.
- **1.5 Move a bishop away.** Move a bishop away.

### Phase two. Assemble the pair

Turn the board picture so that our king is on c4. Our targets are d4 and d5.
Leave each bishop that is already on a target there.

If both targets are occupied by our bishops, proceed to phase three.
Otherwise begin with 2.1. After each move, proceed to phase three if the
pair is complete. Otherwise continue with 2.1.

- **2.1 Put a bishop in place.** If a bishop can move to a target, do so.
- **2.2 Move an attacked bishop away.** If we can move an attacked bishop
  that is off its target, move it away.
- **2.3 Line up a bishop.** If a bishop can move onto an open diagonal to its
  target, do so. Look at the board immediately after our move. The line from
  the new square to the target must be clear.
- **2.4 Change sides.** If our king can move to c5, play Kc5. Swap top and
  bottom so that he is again on c4. The targets stay the same two squares.
- **2.5 Find another route.** Move a bishop that is off its target away.

### Phase three. Turn towards Black

Our pieces now stand on c4, d4 and d5. Use just one of the following rules,
then continue with phase four.

- **3.1 Black on a2.** If Black's king is on a2, play these five moves.
  1. **3.1(1) King to b4.** Kb4.
  2. **3.1(2) King to a4.** Ka4.
  3. **3.1(3) Bishop to e4.** Be4.
  4. **3.1(4) Back to b4.** Kb4.
  5. **3.1(5) King to c4.** Kc4.
- **3.2 Black on b1.** If Black's king is on b1, play these three moves.
  1. **3.2(1) King to b4.** Kb4.
  2. **3.2(2) Bishop to e4.** Be4.
  3. **3.2(3) King to c4.** Kc4.
- **3.3 Turn the pair.** If Black's king is closer to the nearest side file
  (a or h) than to the nearest end rank (1 or 8), play Kd3.
- **3.4 Open the diagonal.** Play Be4.

### Phase four. Advance the pair

Turn the picture so that the bishops stand side by side on a rank, our king
is immediately to their right on the same rank and Black's king is above them.
The bishops will be on d4 and e4 or on d5 and e5.

Begin with 4.1. Each advance takes the pair up one rank. Keep the original
two bishop squares in mind until the advance ends, even after a waiting move.

- **4.1 Shift towards Black.** If Black's king is to the left of both bishop
  files or to the right of both, move both bishops diagonally up one step
  towards that side.
  1. **4.1(1) Outside bishop.** Move the bishop nearer that side first.
  2. **4.1(2) Second bishop.** Move the other bishop in the same direction.

  After a shift to the right, swap left and right. After a shift to the left,
  keep the picture. Continue with 4.5.

- **4.2 Lead with the king.** Our king's destination is one step diagonally
  up and right from the right bishop. If Black's king guards that square,
  move our king one square farther right than the destination, on the
  destination rank, and continue with 4.1. Otherwise move our king to the
  destination and continue with 4.3.

- **4.3 Wait with the right bishop.** If Black's king is exactly two ranks
  above the left bishop on its file, move the right bishop one step
  diagonally down and right. Continue with 4.4. If the condition does not
  hold, use 4.4 now.

- **4.4 Advance the pair.** Look at Black's king now. Choose the row below
  using the original bishop files. Both destinations are **one rank above
  the original pair**. The bishop on the right may have waited in 4.3.

  | Black's king | First destination | Second destination |
  | --- | --- | --- |
  | On the left bishop's file or farther left | One file left of the left bishop | Left bishop's file |
  | On the right bishop's file | Right bishop's file | Left bishop's file |
  | Farther right | Left bishop's file | Right bishop's file |

  1. **4.4(1) First destination.** Move a bishop to the first destination.
  2. **4.4(2) Second destination.** Move the other bishop to the second
     destination, keeping the chosen row whatever Black replies.

  Keep the picture and continue with 4.5.

- **4.5 Rejoin the pair.** Our king belongs immediately to the right of the
  new pair on its rank. If he is already there, finish the advance now.
  Otherwise use these directions until he arrives.
  - If our king is left of the right bishop's file, move him one file right,
    landing on the rank just below the bishops. Continue with 4.5.
  - Otherwise move him directly to his place and finish the advance.

  At the end of an advance, continue with 4.1 for a pair on rank 5 or with
  5.1 for a pair on rank 6.

### Phase five. Slide to the corner and mate

Keep the board picture from phase four.

- **5.1 Slide left.** If the left bishop is not on b6, slide the formation
  one file to the left. Move only the right bishop and our king.
  1. **5.1(1) Bishop down and right.** Move the right bishop one diagonal
     step down and right.
  2. **5.1(2) King one file left.** Move our king left onto the square the
     bishop left.
  3. **5.1(3) Bishop down and left.** Move that same bishop one diagonal
     step down and left.
  4. **5.1(4) Bishop two squares up and left.** Move it two diagonal steps
     up and left in a single move. It becomes the new left bishop.

  Continue with 5.1.

- **5.2 Walk to b5.** The bishops are on b6 and c6.
  1. **5.2(1) King to c5.** Kc5.
  2. **5.2(2) King to b5.** Kb5.

  Continue with 5.3.

- **5.3 Wait on a5.** If Black's king is on b8, play Ka5 and continue
  with 5.4. Otherwise use 5.4 now.
- **5.4 Mate in the corner.** Play the following five moves.
  1. **5.4(1) King to a6.** Ka6.
  2. **5.4(2) Bishop to d7.** Bd7.
  3. **5.4(3) Bishop to c5.** Bc5.
  4. **5.4(4) Check on d6.** Bd6+.
  5. **5.4(5) Mate on c6.** Bc6#.

## Explanations

### What to look for

**Setup.** The aim in 1.1 is to reach any of the eight squares. To find
their distance from outside the centre, count files plus ranks to the
nearest of the four centre squares and subtract one. From inside the
centre the distance is one.

From a1, Kb2 shortens the distance by two. Ka2 and Kb1 each shorten it by one.
If all three are available, choose Kb2. Once our king reaches c4 in the
board picture, he can protect both bishops at once on d4 and d5.

**Lining up.** With our king on c4, bishops on b1 and c1 and Black's king
on e1, rule 2.3 allows Bb2 or Be3 with the c1 bishop, or Be4 with the
b1 bishop. From b2 or e3 the bishop can reach d4. From e4 it can reach
d5. There is no distance comparison in this rule.

**The two corner starts.** In 3.1 Black replies to Kb4 with Kb1. We have
already started the five moves, so play Ka4 next. Use the shorter 3.2 only
when Black was on b1 at the start of phase three.

**Turning the pair.** In the longest game Black is on g3 after move 19,
one file from h and two ranks from rank 1. Rule 3.3 gives Kd3. The
bishops stay on d4 and d5. After ...Kf4 picture the h-file at the top
and rank 1 on the right. Our king is now on f4 in the picture.

**The advance.** With bishops on d5 and e5, our king on f5 and Black on
e7, the destination f6 is guarded. Play Kg6. After ...Kd8, Black is still
on a bishop file, so play Kf6. After ...Kd7 the waiting move is Bf4.
If Black then plays ...Ke8, choose the middle row of 4.4. Play Be6 with
the d5 bishop, then Bd6 from f4. Our king is already in place. This is
moves 6 to 10 in the first game.

**The slide.** With bishops on d6 and e6 and our king on f6, play Bf5,
Ke6, Be4, Bc6. The other bishop stays on d6. Now the d6 bishop takes
the same route one file farther left. The two bishops arrive on b6 and c6.

### Reading the game scores

Move notation gives the actual squares. A rule name such as *King to a6*
uses the current board picture. Each score follows one of the longest
permitted lines from its start. The two players both prolong the game
when given a choice.

### The corner and the two checks

Start with the picture turned halfway around. After move 5, use the actual
board for phases four and five. Watch the bishop on f4 wait, rejoin the
pair, then take part in the first slide.

<!-- kbbk corner -->

`8/7k/8/4BK2/4B3/8/8/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Kg5+ | 3.1(1) King to b4 | Kg8 |
| 2 | Kh5 | 3.1(2) King to a4 | Kf7 |
| 3 | Bd5+ | 3.1(3) Bishop to e4 | Ke7 |
| 4 | Kg5 | 3.1(4) Back to b4 | Kd7 |
| 5 | Kf5 | 3.1(5) King to c4 | Ke7 |
| 6 | Kg6 | 4.2 Lead with the king | Kd8 |
| 7 | Kf6 | 4.2 Lead with the king | Kd7 |
| 8 | Bf4 | 4.3 Wait with the right bishop | Ke8 |
| 9 | Be6 | 4.4(1) First destination | Kd8 |
| 10 | Bd6 | 4.4(2) Second destination | Ke8 |
| 11 | Bf5 | 5.1(1) Bishop down and right | Kd8 |
| 12 | Ke6 | 5.1(2) King one file left | Kc8 |
| 13 | Be4 | 5.1(3) Bishop down and left | Kd8 |
| 14 | Bc6 | 5.1(4) Bishop two squares up and left | Kc8 |
| 15 | Be5 | 5.1(1) Bishop down and right | Kd8 |
| 16 | Kd6 | 5.1(2) King one file left | Kc8 |
| 17 | Bd4 | 5.1(3) Bishop down and left | Kb8 |
| 18 | Bb6 | 5.1(4) Bishop two squares up and left | Kc8 |
| 19 | Kc5 | 5.2(1) King to c5 | Kb8 |
| 20 | Kb5 | 5.2(2) King to b5 | Kc8 |
| 21 | Ka6 | 5.4(1) King to a6 | Kb8 |
| 22 | Bd7 | 5.4(2) Bishop to d7 | Ka8 |
| 23 | Bc5 | 5.4(3) Bishop to c5 | Kb8 |
| 24 | Bd6+ | 5.4(4) Check on d6 | Ka8 |
| 25 | Bc6# | 5.4(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/corner.pgn)

<!-- /kbbk corner -->

### A game with eighteen rules

On move 1 the king cannot get nearer. The bishop on c2 can go to d1, b3
or a4 under 1.5. All three destinations are nine files plus ranks from h6.
On move 6, Ba1 covers d4 across the middle from Black's king on e4.
On move 17, 4.2 takes our king to f4. Going back to f5 instead would
repeat the position after our moves 13 and 15 for a third time.

<!-- kbbk setup -->

`8/8/5B1k/8/7K/8/2B5/8 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bd1 | 1.5 Move a bishop away | Kg6 |
| 2 | Ba1 | 1.2 Clear a square beside a king | Kf5 |
| 3 | Bc3 | 1.4 Bring a bishop inside | Ke4 |
| 4 | Kg4 | 1.1 Approach the centre | Kd3 |
| 5 | Bh8 | 1.2 Clear a square beside a king | Ke4 |
| 6 | Ba1 | 1.3 Cover the square across the middle | Kd3 |
| 7 | Kf5 | 1.1 Approach the centre | Kd2 |
| 8 | Bh5 | 2.2 Move an attacked bishop away | Kd3 |
| 9 | Be5 | 2.1 Put a bishop in place | Ke3 |
| 10 | Bg6 | 2.5 Find another route | Kf3 |
| 11 | Bh7 | 2.5 Find another route | Ke3 |
| 12 | Bg8 | 2.5 Find another route | Kd2 |
| 13 | Bd5 | 2.3 Line up a bishop | Kc1 |
| 14 | Be4 | 2.1 Put a bishop in place | Kd2 |
| 15 | Bd5 | 3.4 Open the diagonal | Ke3 |
| 16 | Kg4 | 4.2 Lead with the king | Kd2 |
| 17 | Kf4 | 4.2 Lead with the king | Kd3 |
| 18 | Bf6 | 4.3 Wait with the right bishop | Kc2 |
| 19 | Bc4 | 4.4(1) First destination | Kb1 |
| 20 | Bd4 | 4.4(2) Second destination | Kc1 |
| 21 | Ke4 | 4.5 Rejoin the pair | Kd2 |
| 22 | Kf3 | 4.2 Lead with the king | Ke1 |
| 23 | Be3 | 4.1(1) Outside bishop | Kd1 |
| 24 | Bd3 | 4.1(2) Second bishop | Ke1 |
| 25 | Ke4 | 4.5 Rejoin the pair | Kd1 |
| 26 | Kd4 | 4.5 Rejoin the pair | Ke1 |
| 27 | Kc3 | 4.5 Rejoin the pair | Kd1 |
| 28 | Bc4 | 5.1(1) Bishop down and right | Ke1 |
| 29 | Kd3 | 5.1(2) King one file left | Kd1 |
| 30 | Bd5 | 5.1(3) Bishop down and left | Ke1 |
| 31 | Bf3 | 5.1(4) Bishop two squares up and left | Kf1 |
| 32 | Bd4 | 5.1(1) Bishop down and right | Ke1 |
| 33 | Ke3 | 5.1(2) King one file left | Kf1 |
| 34 | Be5 | 5.1(3) Bishop down and left | Ke1 |
| 35 | Bg3+ | 5.1(4) Bishop two squares up and left | Kf1 |
| 36 | Kf4 | 5.2(1) King to c5 | Kg1 |
| 37 | Kg4 | 5.2(2) King to b5 | Kf1 |
| 38 | Kh3 | 5.4(1) King to a6 | Kg1 |
| 39 | Be2 | 5.4(2) Bishop to d7 | Kh1 |
| 40 | Bf4 | 5.4(3) Bishop to c5 | Kg1 |
| 41 | Be3+ | 5.4(4) Check on d6 | Kh1 |
| 42 | Bf3# | 5.4(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/setup.pgn)

<!-- /kbbk setup -->

### Changing sides during setup

On move 2 the king changes sides. His bishop on d4 stays put. On move 6
the five-move corner manoeuvre begins. Near the end, watch for the extra
king move before 5.4.

<!-- kbbk switch -->

`8/8/8/8/8/3K4/8/B4B1k w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bd4 | 2.1 Put a bishop in place | Kh2 |
| 2 | Ke3 | 2.4 Change sides | Kg1 |
| 3 | Ba6 | 2.2 Move an attacked bishop away | Kh1 |
| 4 | Bd3 | 2.3 Line up a bishop | Kg2 |
| 5 | Be4+ | 2.1 Put a bishop in place | Kg1 |
| 6 | Ke2+ | 3.1(1) King to b4 | Kh2 |
| 7 | Ke1 | 3.1(2) King to a4 | Kg3 |
| 8 | Be5+ | 3.1(3) Bishop to e4 | Kh3 |
| 9 | Ke2 | 3.1(4) Back to b4 | Kh4 |
| 10 | Ke3 | 3.1(5) King to c4 | Kg4 |
| 11 | Kf2 | 4.2 Lead with the king | Kh4 |
| 12 | Kf3 | 4.2 Lead with the king | Kh3 |
| 13 | Bf5+ | 4.4(1) First destination | Kh4 |
| 14 | Bf4 | 4.4(2) Second destination | Kh5 |
| 15 | Be3 | 5.1(1) Bishop down and right | Kh4 |
| 16 | Kf4 | 5.1(2) King one file left | Kh5 |
| 17 | Bd4 | 5.1(3) Bishop down and left | Kh4 |
| 18 | Bf6+ | 5.1(4) Bishop two squares up and left | Kh5 |
| 19 | Be4 | 5.1(1) Bishop down and right | Kh6 |
| 20 | Kf5 | 5.1(2) King one file left | Kh5 |
| 21 | Bd5 | 5.1(3) Bishop down and left | Kh6 |
| 22 | Bf7 | 5.1(4) Bishop two squares up and left | Kh7 |
| 23 | Ke6 | 5.2(1) King to c5 | Kh6 |
| 24 | Ke7 | 5.2(2) King to b5 | Kh7 |
| 25 | Ke8 | 5.3 Wait on a5 | Kh6 |
| 26 | Kf8 | 5.4(1) King to a6 | Kh7 |
| 27 | Bg5 | 5.4(2) Bishop to d7 | Kh8 |
| 28 | Be6 | 5.4(3) Bishop to c5 | Kh7 |
| 29 | Bf5+ | 5.4(4) Check on d6 | Kh8 |
| 30 | Bf6# | 5.4(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/switch.pgn)

<!-- /kbbk switch -->

### The shorter corner manoeuvre

Here Black starts on b1 with the pair already in place. Our first three
moves are Kb4, Be4 and Kc4.

<!-- kbbk b1 -->

`8/8/8/3B4/2KB4/8/8/1k6 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Kb4 | 3.2(1) King to b4 | Kc1 |
| 2 | Be4 | 3.2(2) Bishop to e4 | Kd1 |
| 3 | Kc4 | 3.2(3) King to c4 | Kd2 |
| 4 | Kb3 | 4.2 Lead with the king | Kd1 |
| 5 | Kc3 | 4.2 Lead with the king | Kc1 |
| 6 | Be3+ | 4.4(1) First destination | Kd1 |
| 7 | Bd3 | 4.4(2) Second destination | Ke1 |
| 8 | Bc4 | 5.1(1) Bishop down and right | Kd1 |
| 9 | Kd3 | 5.1(2) King one file left | Ke1 |
| 10 | Bd5 | 5.1(3) Bishop down and left | Kd1 |
| 11 | Bf3+ | 5.1(4) Bishop two squares up and left | Ke1 |
| 12 | Bd4 | 5.1(1) Bishop down and right | Kf1 |
| 13 | Ke3 | 5.1(2) King one file left | Ke1 |
| 14 | Be5 | 5.1(3) Bishop down and left | Kf1 |
| 15 | Bg3 | 5.1(4) Bishop two squares up and left | Kg1 |
| 16 | Kf4 | 5.2(1) King to c5 | Kf1 |
| 17 | Kg4 | 5.2(2) King to b5 | Kg1 |
| 18 | Kh4 | 5.3 Wait on a5 | Kf1 |
| 19 | Kh3 | 5.4(1) King to a6 | Kg1 |
| 20 | Be2 | 5.4(2) Bishop to d7 | Kh1 |
| 21 | Bf4 | 5.4(3) Bishop to c5 | Kg1 |
| 22 | Be3+ | 5.4(4) Check on d6 | Kh1 |
| 23 | Bf3# | 5.4(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/b1.pgn)

<!-- /kbbk b1 -->

### A longest defence

Our e1 bishop is attacked. The first choice is between Bh4 and Ba5. Both
end seven files plus ranks from d1. This line uses Bh4.

<!-- kbbk longest -->

`8/1B6/8/8/8/8/8/K2kB3 w - - 0 1`

| Move | White | Rule | Black |
| --- | --- | --- | --- |
| 1 | Bh4 | 1.2 Clear a square beside a king | Kc2 |
| 2 | Ka2 | 1.1 Approach the centre | Kc3 |
| 3 | Ka3 | 1.1 Approach the centre | Kc4 |
| 4 | Ka4 | 1.1 Approach the centre | Kc5 |
| 5 | Ba6 | 1.3 Cover the square across the middle | Kb6 |
| 6 | Bf1 | 1.2 Clear a square beside a king | Kc5 |
| 7 | Be2 | 1.3 Cover the square across the middle | Kd4 |
| 8 | Kb5 | 1.1 Approach the centre | Ke3 |
| 9 | Bh5 | 1.2 Clear a square beside a king | Kd4 |
| 10 | Bg6 | 1.3 Cover the square across the middle | Kd5 |
| 11 | Bg3 | 1.3 Cover the square across the middle | Kd4 |
| 12 | Bh7 | 1.3 Cover the square across the middle | Ke3 |
| 13 | Kc4 | 1.1 Approach the centre | Kf3 |
| 14 | Bb8 | 2.2 Move an attacked bishop away | Kg4 |
| 15 | Be5 | 2.3 Line up a bishop | Kg5 |
| 16 | Bd4 | 2.1 Put a bishop in place | Kh6 |
| 17 | Bb1 | 2.2 Move an attacked bishop away | Kg5 |
| 18 | Be4 | 2.3 Line up a bishop | Kf4 |
| 19 | Bd5 | 2.1 Put a bishop in place | Kg3 |
| 20 | Kd3 | 3.3 Turn the pair | Kf4 |
| 21 | Ke2 | 4.2 Lead with the king | Kg3 |
| 22 | Be3 | 4.1(1) Outside bishop | Kh2 |
| 23 | Be4 | 4.1(2) Second bishop | Kg3 |
| 24 | Kd3 | 4.5 Rejoin the pair | Kh2 |
| 25 | Kd4 | 4.5 Rejoin the pair | Kg3 |
| 26 | Ke5 | 4.5 Rejoin the pair | Kg4 |
| 27 | Kf6 | 4.2 Lead with the king | Kh5 |
| 28 | Bf5 | 4.1(1) Outside bishop | Kh4 |
| 29 | Bf4 | 4.1(2) Second bishop | Kh5 |
| 30 | Ke5 | 4.5 Rejoin the pair | Kh4 |
| 31 | Ke4 | 4.5 Rejoin the pair | Kh5 |
| 32 | Kf3 | 4.5 Rejoin the pair | Kh4 |
| 33 | Be3 | 5.1(1) Bishop down and right | Kh5 |
| 34 | Kf4 | 5.1(2) King one file left | Kh4 |
| 35 | Bd4 | 5.1(3) Bishop down and left | Kh5 |
| 36 | Bf6 | 5.1(4) Bishop two squares up and left | Kh6 |
| 37 | Be4 | 5.1(1) Bishop down and right | Kh5 |
| 38 | Kf5 | 5.1(2) King one file left | Kh6 |
| 39 | Bd5 | 5.1(3) Bishop down and left | Kh5 |
| 40 | Bf7+ | 5.1(4) Bishop two squares up and left | Kh6 |
| 41 | Ke6 | 5.2(1) King to c5 | Kh7 |
| 42 | Ke7 | 5.2(2) King to b5 | Kh6 |
| 43 | Kf8 | 5.4(1) King to a6 | Kh7 |
| 44 | Bg5 | 5.4(2) Bishop to d7 | Kh8 |
| 45 | Be6 | 5.4(3) Bishop to c5 | Kh7 |
| 46 | Bf5+ | 5.4(4) Check on d6 | Kh8 |
| 47 | Bf6# | 5.4(5) Mate on c6 |  |

[Annotated PGN](examples/kbbk/longest.pgn)

<!-- /kbbk longest -->

## Verification

The [standalone controller](../../kbbk/src/controller.rs) implements these
rules. Its [graph check](../../kbbk/src/audit.rs) takes the longest result
over White's permitted choices and over Black's legal replies. A separate
[retrograde test](../../kbbk/tests/domain.rs) works backwards from checkmate
with unrestricted legal play to check which starts are winning.

See the [development measurement](../../decisions/kbbk-central-pair-2026-12-21.md)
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
The particular setup rules, move order and continuations here form a
development proposal for this project.
