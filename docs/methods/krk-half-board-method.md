# The half-board method, written out

The half-board method stated as instructions rather than code.  Everything
needed to produce a move from any position is here: the rules in order and the
constraints that apply to every move.

## Plan of play

1. Build a rook half cage.
2. Shrink it until mate.

## The words

### Distances and squares

**Opposition.** The kings share a rank or file with one square between them.

In rank play the kings share a file; in file play they share a rank.

**Bordering edge.** An edge rank or file meeting at Black's corner.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

### Rook half cages

**Rook rank cage.** When the black king is on one side of the rook's rank and our
king is on the other, the ranks on the black king's side form a rook rank cage.

**Rook file cage.** When the black king is on one side of the rook's file and our
king is on the other, the files on the black king's side form a rook file cage.

**Rook half cage.** A rook rank cage or a rook file cage.

**Depth.** For a rook rank cage, the number of ranks on the black king's
side, not counting the rook's rank. For a rook file cage, the number of
files on the black king's side, not counting the rook's file. A smaller
rook half cage has a smaller depth.

**Tightening.** Reducing the depth of a rook half cage.

### Edges

**Empty edge line.** One of the four outer lines - rank 1, rank 8, the a-file
or the h-file - with neither king standing on it.

### King approach

**King approach square.** For rank play: defined only when Black is on the
rank immediately next to the rook's rank. It lies on the rank
immediately next to the rook's rank on our king's side, a knight's move from
the black king, towards file h if Black is on files a-d, or towards file a if
Black is on files e-h.

For file play: defined only when Black is on the file immediately next to the
rook's file. It lies on the file immediately next to the rook's file on
our king's side, a knight's move from the black king, towards rank 8 if Black
is on ranks 1-4, or towards rank 1 if Black is on ranks 5-8.

**Moving our king towards a square.** Step towards it along the shared rank or
file. If neither is shared, step diagonally, reducing both coordinate
differences.

## How to play

### Instructions

We play White's king and rook against Black's king, with White to move,
in any legal position.

#### How to perform the instructions

Start with the first phase. Enter a phase if its entry condition holds;
otherwise skip it.

Phases go forward only. Once you leave or skip a phase, never return to it.

Check a phase's entry condition when starting the method or when told to
proceed to that phase. When told to proceed to a phase, enter it only if
its entry condition holds; otherwise continue to the next phase and apply
the same check.

When an instruction names a rule, continue at that rule without rechecking
a phase's entry condition. This applies both within a phase and when
continuing in a later phase. From there, check the rules in order and use
the first one that supplies a candidate.

On entering a phase, check its rules in order and use the first one that
supplies a candidate. If it supplies several candidates, any may be chosen.

(*) When this instruction applies, it allows exactly one move.
This describes positions reached by following the method and adds no check
for the player.

**Exit state** describes the position when a phase is left: after Black's
reply to the phase's last White move, or at mate. It adds no check for the
player.

**Note:** The instructions are designed so that, whenever you enter a phase,
one pass through its rules provides a move. We assume that the
half-move clock is zero in the starting position. Following the rules leads
to mate within 50 White moves, whichever permitted candidates and Black
replies are chosen.

#### Phase zero A: king corner opposition on a rank

**Enter if:** Black's king is in a corner, the kings are in opposition along
a bordering edge rank, and our rook stands on the neighbouring rank.

**Exit state:** mate.
- **ZA1 Corner mate — kings sharing a rank.** Play the following sequence.
  Keep our king where it is, and wait for Black's reply after each of the
  first two moves.

  1. Move the rook along its file **one rank farther from the rank on which the
     two kings stand**. *
  2. Move the rook along its rank **one file farther from the black king's
     file**.  If that would leave the board, move it one file the other way
     instead. *
  3. Move the rook along its rank onto the **black king's file**.  That is mate. *

#### Phase zero B: king corner opposition on a file

**Enter if:** Black's king is in a corner, the kings are in opposition along
a bordering edge file, and our rook stands on the neighbouring file.

**Exit state:** mate.
- **ZB1 Corner mate — kings sharing a file.** Play the following sequence.
  Keep our king where it is, and wait for Black's reply after each of the
  first two moves.

  1. Move the rook along its rank **one file farther from the file on which the
     two kings stand**. *
  2. Move the rook along its file **one rank farther from the black king's
     rank**.  If that would leave the board, move it one rank the other way
     instead. *
  3. Move the rook along its file onto the **black king's rank**.  That is mate. *

#### Phase one: build a rook half cage

**Enter if:** there is no rook half cage.

**Exit state:** a rook half cage.
- **B1 Rook half cage now.** If the rook can make a rook half cage by moving to a square that
  the black king does not attack or that our king guards, consider these
  moves:

  Compare depths separately for rook rank cages and rook file cages. Keep every move
  tied for the smallest depth in its direction.

  - If only rook rank cages can be made, make the smallest rook rank cage.
  - If only rook file cages can be made, make the smallest rook file cage.
  - If both rook rank cages and rook file cages can be made, make either the smallest
    rook rank cage or the smallest rook file cage, even when their depths differ.

  Then after any Black move, proceed to phase two.
- **B2 Enter an empty edge line.** If the rook is not on an empty edge line and
  can move to an empty edge line where the black king does not attack it, move
  it to any such square, including a corner of that line, whether the other edge
  line through the corner is empty or occupied by either king - Then after any
  Black move, continue with B1.
- **B3 Go to a corner.** If the rook is not in a corner, move it to a corner
  where the black king does not attack it - Then after any Black move,
  continue with B1.
- **B4 Go to another corner.** Move the rook to another corner where the black
  king does not attack it - Then after any Black move, continue with B1.

#### Phase two: shrink the rook half cage and mate

**Enter if:** there is a rook half cage.

**Exit state:** mate.

##### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a rook rank cage exists, choose rank play.
- If only a rook file cage exists, choose file play.
- If both rook half cages exist, choose either direction.

Keep the chosen rank or file play. On the same turn, follow the rank or
file instructions below and make a move.

##### Rank Instructions
- **FR1 Tighten the rook half cage.** * If you can tighten the rook rank cage by moving
  the rook to a square the black king does not attack, do so as far as possible
  - Then after any Black move, continue with FR1.
- **FR2 Tightening square attacked.** * If moving the rook one square along
  its file towards Black would tighten the rook half cage, but that square is attacked,
  move the rook along its rank to the edge file farthest from the black
  king's file - Then after any Black move, continue with FR1.
- **FR3 Evade rook.** *  If the black king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook along its rank to the
  edge file **farthest from the black king's file** - Then after any Black move,
  continue with FR1.
- **FR4 Check.** * If the kings stand in opposition, move the rook along its
  file onto the black king's rank to check. A check on rank 1 or rank 8 is
  mate. If the check is on another rank, then after any Black move,
  continue with FR1.
- **FR5 King approach.** * Determine the king approach square anew from Black's
  current position. If our king is not on it, move it towards that square
  - Then after any Black move, continue with FR1.
- **FR6 Wait.** * Move the rook along its rank to the edge file farthest from
  the black king's file. If it is already on that file, move it one square
  inward instead - Then after any Black move, continue with FR1.

##### File Instructions
- **FF1 Tighten the rook half cage.** * If you can tighten the rook file cage by moving
  the rook to a square the black king does not attack, do so as far as possible
  - Then after any Black move, continue with FF1.
- **FF2 Tightening square attacked.** * If moving the rook one square along
  its rank towards Black would tighten the rook half cage, but that square is attacked,
  move the rook along its file to the edge rank farthest from the black
  king's rank - Then after any Black move, continue with FF1.
- **FF3 Evade rook.** *  If the black king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook along its file to the
  edge rank **farthest from the black king's rank** - Then after any Black move,
  continue with FF1.
- **FF4 Check.** * If the kings stand in opposition, move the rook along its
  rank onto the black king's file to check. A check on the a-file or h-file
  is mate. If the check is on another file, then after any Black move,
  continue with FF1.
- **FF5 King approach.** * Determine the king approach square anew from Black's
  current position. If our king is not on it, move it towards that square
  - Then after any Black move, continue with FF1.
- **FF6 Wait.** * Move the rook along its file to the edge rank farthest from
  the black king's rank. If it is already on that rank, move it one square
  inward instead - Then after any Black move, continue with FF1.

### Optional Optimization

You can add FR0 and FF0 to shorten the mating lines. With these extra rules,
the longest mate falls from **47 to 31 White moves**. Include them before
FR1 and FF1 respectively, and apply the first applicable rule as usual.
After every Black move in phase two, start with FR0 or FF0 for the
direction being followed. Without this extension, use the instructions above.
- **FR0 Switch to file play.** * If you can make the smallest available rook file
  cage on a square where the rook cannot be captured, tightening it if one
  already exists, and it is strictly smaller than the rook rank cage you could
  reach with FR1, or the existing rook rank cage if FR1
  is unavailable, play it - Then after any Black move, follow the file
  instructions, starting with FF0.
- **FF0 Switch to rank play.** * If you can make the smallest available rook rank
  cage on a square where the rook cannot be captured, tightening it if one
  already exists, and it is strictly smaller than the rook file cage you could
  reach with FF1, or the existing rook file cage if FF1
  is unavailable, play it - Then after any Black move, follow the rank
  instructions, starting with FR0.

## Understanding the method

### Why the method works

This section explains the playing instructions. It adds no rule or safety test
that the player must remember.

For example, with the rook on rank 7 and the black king on rank 8, the rook rank
cage has depth one. With the rook on file b and the black king on file a,
the rook file cage has depth one. The rook's own rank or file is not counted.

#### Phases zero A and B

ZA1 and ZB1 handle the rank and file corner shapes as complete sequences.
The kings' shared line is an edge, so it has only one neighbouring line.
The rook can stand on any square of that neighbouring line in a legal
White-to-move position; the square giving check to Black is already excluded
by legality.

The black king has only one legal reply after the first rook move, out of the
corner, and only one after the
second, back into the corner. The third rook move mates.

Ordinary play cannot enter either starting shape. This is why the player checks
phases zero A and B once and can then forget them. A position resembling an intermediate
stage of a sequence can occur later; the ordinary rules handle it without
restarting ZA1 or ZB1.

Without this separate startup sequence, the ordinary rook half cage-building instructions
could produce stalemate in these exceptional shapes. With ZA1 and ZB1 handling them,
no move permitted by the remaining instructions produces stalemate. The player
does not need an extra instruction to avoid stalemate, or an exception forbidding
a rook half cage of depth one.

#### Phase one: build a rook half cage

When a safe rook half cage-making move exists, B1 makes a rook half cage immediately.
Otherwise, B2 places the rook on an empty edge line and B3 uses a corner to
prepare access to a rook half cage-making line. These are preparation moves, not
king-approach moves.

Against every Black reply and for every permitted preparation choice, a rook half cage is
established within at most **four White moves**. This bound includes Black's
intervening moves: it does not assume that B1, B2 and B3 each occur exactly once.

The preparation can produce a rook rank cage or a rook file cage. Both versions of the
method therefore need to be learned; the instructions do not promise rank play.
Rank play may feel more familiar because it runs up and down the board, whereas
file play runs left and right. Both are written out explicitly for that reason.

#### Phase two: shrink the rook half cage and mate

##### Select rank or file

Choose from the rook half cages that exist at the beginning of White's turn. B1 does
not commit you to an axis: make this choice after B1 and Black's reply.
Choose rank play when only a rook rank cage exists, file play when only a rook file
cage exists, or either direction when both exist, even if one rook half cage can
still be tightened. If a rook half cage already exists at startup, make this choice
before the first move in phase two. Selection consumes no move.

Once chosen, the direction stays fixed in the core instructions.

##### Shrinking and mating

The rook's rank in rank play, or its file in file play, separates the kings.
The rook controls that rank or file, while our king stays on the other side.
Tightening moves this boundary towards the black king. Moving the rook along
its rank in rank play, or its file in file play, leaves the boundary unchanged.

When the kings reach the stated opposition, the rook checks. Our king prevents
the black king from coming towards it, and the rook prevents the black king from
staying on the checked line. The black king must retreat towards the edge. At
the final edge, that check is mate.

The approach and waiting rules prepare that opposition without our king crossing
the rook's rank in rank play, or its file in file play. Black's replies
determine whether the next useful move is tightening, evading, approaching,
waiting or checking. The complete audit verifies that this process cannot
continue indefinitely or lose its rook half cage; this explanatory outline is not
being presented as a separate formal proof.

#### The rook cannot be captured

A guarded rook may stand on a square attacked by Black.

This condition applies after our move. Black may attack an unguarded rook
with its reply; the geometric rook half cage still exists, and the evade rule handles
the attack. Safety is not part of the rook half cage definition.

The individual rules also supply safety through the moves they prescribe:

- B2, B3 and same-axis tightening explicitly use squares the black king does
  not attack.
- B1 and the optional axis switch may use an attacked square when our king
  protects it.
- FR2/FF2 and FR3/FF3 take the rook to the specified far end. In the positions
  where these rules apply, that move is reachable and safe.
- The prescribed checking and waiting moves are safe in their applicable
  positions.
- The king-approach rule is reached only after any attack on the rook has
  already been handled. Its prescribed step does not expose the rook to capture.

Thus a player need not add a general “keep the rook protected” test. The rook is
often unprotected, which is harmless when the black king cannot capture it.
The all-choices audit includes every legal Black reply, not merely replies that
leave the rook alone.

#### Axis choice is part of playing the method

Only rook half cages that already exist are available for the initial axis choice. A
rook half cage that could be made on the next move is not an existing rook half cage.

B1 does not fix the later axis: after Black replies, choose from the rook half cages then
present. Once chosen, the axis is remembered. A second rook half cage appearing does not
by itself change the instructions being followed.

The optional extension can change the chosen axis; its rules and examples
are kept separate from the core instructions.

#### The king stays outside the rook half cage as a consequence

FR5/FF5 describe the move towards the target. Following those instructions keeps
our king off the rook's rank in rank play, or its file in file play, and on
its original side. This is a consequence, not a
separate restriction to be carried in the player's memory. When FR6/FF6 is
reached, our king is already on the target; otherwise the preceding approach
instruction would have supplied its move.

### Measurements and source status

The core instructions mate from all **175,168** legal starting positions,
with a longest line of **47 White moves** and mean longest line **21.982188528**.
Adding FR0/FF0 and taking the first applicable rule on every turn reduces
the maximum to **31** and the mean longest line to **16.770574534**.
Both measurements include every permitted White choice and legal Black reply.
These are longest-line bounds, not average game lengths.
See [the optimization verification](../../decisions/krk-half-optional-optimization.md).

### The rules in detail, with examples

The examples illustrate the short instructions; they do not introduce extra
rules. Each gives the axis already being followed where relevant, the three
pieces and their squares, the FEN, and **every White move the method permits
in that position**, in SAN. Alternatives are choices for the current turn,
not a sequence. ZA1 and ZB1 instead show their three White moves in order, with Black's
forced replies between them.

The move lists are checked against the current program with the stated axis
remembered. Core examples use FR1–FR6/FF1–FF6. The separate optimization examples
state whether FR0/FF0 are included.

The rank and file cases are written out separately below so the reader need not
mentally rotate a position to follow the explanation.

#### Phases zero A and B — the corner sequences

These starting positions are special because an ordinary rook move can
stalemate immediately.

**When the kings share a rank,** any non-checking rook move that stays on
**the rook's current rank** produces stalemate. Our king covers the black
king's neighbouring square on the two kings' rank, and the rook cuts off
the neighbouring rank. The black king is not in check and has no legal move.

**When the kings share a file,** any non-checking rook move that stays on
**the rook's current file** produces stalemate. Our king covers the black
king's neighbouring square on the two kings' file, and the rook cuts off
the neighbouring file. Again, the black king is not in check and has no
legal move.

“The rook's current rank or file” here is the one beside the kings, not
the rank or file shared by the kings. Checking moves are excluded from
this stalemate statement; that does not make them part of ZA1 or ZB1.
Each sequence instead starts by moving the rook away, giving the black king a legal
reply and setting up the forced mate.

ZA1 and ZB1 each own 28 starting positions, 56 in total: the kings' line is an
edge, so it has one neighbouring line, and the rook may stand on any square of
it that does not give check — seven of its eight squares, over eight symmetries.
All 56 mate in exactly three, and ordinary play cannot reach one of them.

Recognise the whole starting shape before using the sequence. The king remains
in place throughout ZA1 or ZB1. Study the rank case first, then the file case: the
first two rook moves use one line and the mating move uses the other.

**Example — ZA1: kings sharing a rank**

Follow all three White moves as one sequence. Black has exactly one legal reply
after each of the first two.

White king C1, White rook F2, Black king A1.

[FEN "8/8/8/8/8/8/5R2/k1K5 w - - 0 1"].

White plays **Rf3**, then **Rg3**, then **Ra3#**.

**Example — ZB1: kings sharing a file**

Follow all three White moves as one sequence. Black has exactly one legal reply
after each of the first two.

White king A3, White rook B6, Black king A1.

[FEN "8/8/1R6/8/8/K7/8/k7 w - - 0 1"].

White plays **Rc6**, then **Rc7**, then **Rc1#**.

#### Phase one: build a rook half cage

##### B1 — make a rook half cage

Find the smallest available rook rank cage and the smallest available rook file cage,
using squares on which the rook cannot be captured. If both are available,
either may be chosen. This is not the later switch rule: B1 does not require
choosing the smaller of the two axes. After Black replies, choose your playing
axis from the rook half cages that then exist.

The three B1 cases describe what the eligible rook moves can make. They do
not classify rook half cages already on the board: B1 starts without a rook half cage. One rook
move changes only its rank or its file, so it cannot create both rook half cages from
that start. Both rook half cages can nevertheless exist in a position, including after
Black's reply; phase two then permits either playing direction.

**Example — B1: choose the smallest rook rank cage**

This starting position offers a smallest rook half cage on each axis. Rd5 makes the
rook rank cage; Rb1 makes the rook file cage. Both are permitted.

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — B1: choose the smallest rook file cage**

In the same position, Rb1 makes the rook file cage and Rd5 makes the rook rank cage. B1
does not require comparing the two depths to choose the smaller axis.

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — B1: an attacked but protected rook half cage square**

The rook arrives on a square attacked by the black king, but our king protects
it. B1 permits this because the rook cannot be captured.

White king B1, White rook H1, Black king D2.

[FEN "8/8/8/8/8/8/3k4/1K5R w - - 0 1"].

White plays **Rc1**.

##### B2 — enter an empty edge line

B2 is reached when the rook cannot make a rook half cage now. An empty edge line has
neither king on it. It need not be empty of the rook. Choose among the reachable
squares on such lines where the black king does not attack the rook.

**Example — B2: enter an empty edge line**

Neither a rook half cage nor a rook half cage-making move is available. The rook is not
yet on an empty edge line. All permitted choices are listed below.

White king C1, White rook B3, Black king E2.

[FEN "8/8/8/8/8/1R6/4k3/2K5 w - - 0 1"].

White may play **Ra3**, **Rb8**, or **Rh3**.

##### B3 — go to a corner

This is still preparation: the rook cannot make a rook half cage now, and it already
stands on an empty edge line, but not in a corner.

**Example — B3: from an empty edge line to a corner**

The rook already stands on an empty edge line, but it cannot make a rook half cage.
Choose a reachable corner where the black king does not attack the rook.

White king D3, White rook D1, Black king C8.

[FEN "2k5/8/8/8/8/3K4/8/3R4 w - - 0 1"].

White may play **Ra1** or **Rh1**.

##### B4 — go to another corner

The rook cannot make a rook half cage and already stands in a corner. Being in a corner
is not permission to stay there: the rook moves to another corner.

**Example — B4: the rook is already on a corner**

Already being on a corner does not mean waiting in place: the rook moves to
another permitted corner.

White king E1, White rook H1, Black king C1.

[FEN "8/8/8/8/8/8/8/2k1K2R w - - 0 1"].

White plays **Rh8**.

#### Phase two: shrink the rook half cage and mate

##### Select rank or file

The B1 rook rank cage and rook file cage examples above start from the same
position.
After Rd5 and Black's reply, only the rook rank cage exists, so choose rank
play. After Rb1 and Black's reply, only the rook file cage exists, so choose
file play. Neither selection adds a move to the game.

The optional-optimization example with Ka1/Rb2 against Ke3 has both rook half cages.
At startup, the selection subsection allows either direction; the example
follows rank play.

##### Shrinking and mating

##### Rank Instructions

##### FR1 — tighten the rook rank cage

Tighten as far as possible to a square Black does not attack.

**Example — FR1: tighten as far as possible**

The move takes the greatest available tightening, not just a one-square advance.
Such a large first tightening can occur in a starting position.

Following **rank instructions**. White king A1, White rook H2, Black king D6.

[FEN "8/8/3k4/8/8/8/7R/K7 w - - 0 1"].

White plays **Rh5**.

**Example — FR1: an equally small other rook half cage is not a switch**

The other axis is not preferred merely because it can also make a small rook half
cage: only a strictly smaller result can qualify. Here both axes can reach the
same depth, so tighten the held rook half cage.

Following **rank instructions**. White king A1, White rook A2, Black king G7.

[FEN "8/6k1/8/8/8/8/R7/K7 w - - 0 1"].

White plays **Ra6**.

##### FR2 — the rank-tightening square is attacked

Read this when FR1 cannot tighten. The
rook's one-square advance would tighten the rook rank cage, but the black king
attacks the destination. Instead, move the rook along its rank to the edge
file farthest from the black king's file.

**Example — FR2: the tightening square is attacked**

The rook is not currently attacked, but its one-square tightening destination
is. The move relocates the rook to the farther end of its current rank.

Following **rank instructions**. White king A1, White rook B2, Black king C4.

[FEN "8/8/8/8/2k5/8/1R6/K7 w - - 0 1"].

White plays **Rh2**.

##### FR3 — evade along the rank

Here the black king attacks the rook where it stands. Evade even if our king
protects it. The destination is the edge file farthest from the black king's
file, not merely any safe square along the rank.

**Example — FR3: evade even when our king protects the rook**

The rook is currently attacked and protected. Protection does not cancel the
Evade instruction.

Following **rank instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rh2**.

##### FR4 — check along the file

The rook rank cage puts the rook's rank between the kings in opposition. The rook
checks by moving along its own file onto the black king's rank. On rank 1 or
rank 8, this is mate. The first example is an ordinary driving check; the
second is the same rule mating at the edge.

After a non-mating check, restart with FR1. FR1 and FR2 cannot apply,
because Black now stands on the rank next to the rook, so the rook half cage cannot be
tightened. Black's reply can attack an
unguarded rook, making FR3 necessary before FR5. For example, Kc1/Ra2 against
Kc3 permits Ra3+ Kb4, and FR3 plays Rh3.

**Example — FR4: check before the final edge**

The kings are in the required opposition with the rook's rank between them. The
first check is not yet mate; continue the instructions after Black replies.

Following **rank instructions**. White king D5, White rook A6, Black king D7.

[FEN "8/3k4/R7/3K4/8/8/8/8 w - - 0 1"].

White plays **Ra7+**.

**Example — FR4: the final check is mate**

Here the same checking instruction reaches the edge and ends the game. No
separate optional mate-in-one rule is needed.

Following **rank instructions**. White king D6, White rook A7, Black king D8.

[FEN "3k4/R7/3K4/8/8/8/8/8 w - - 0 1"].

White plays **Ra8#**.

##### FR5 — approach the rank-play target

Determine the target from the current black king position. It is on the rank
beside the rook's rank on our king's side, a knight's move from the black king.
The side is towards file h for a black king on files a–d, and towards file a for
one on files e–h. A king on the target rank approaches along that rank; a king
on the target file approaches along that file; otherwise it steps diagonally
towards the target. Determine the target again on the next turn, not once for
the whole game.

**Example — FR5: already on the target rank**

Our king is already on the target rank, so it approaches along that line.

Following **rank instructions**. White king B5, White rook A6, Black king C7.

[FEN "8/2k5/R7/1K6/8/8/8/8 w - - 0 1"].

White plays **Kc5**.

**Example — FR5: already on the target file**

Our king is already on the target file, so it approaches along that line.

Following **rank instructions**. White king D3, White rook A6, Black king C7.

[FEN "8/2k5/R7/8/8/3K4/8/8 w - - 0 1"].

White plays **Kd4**.

**Example — FR5: on neither target line**

Our king is on neither of the two lines through the target, so the first step is
diagonal towards it. Determine the target again after Black replies.

Following **rank instructions**. White king F3, White rook A6, Black king C7.

[FEN "8/2k5/R7/8/8/5K2/8/8 w - - 0 1"].

White plays **Ke4**.

**Example — FR5: the target on the other half of the board**

The black king is in the other half of the board, so the target is on the other
side of the black king. The approach rule itself is unchanged.

Following **rank instructions**. White king G5, White rook H6, Black king F7.

[FEN "8/5k2/7R/6K1/8/8/8/8 w - - 0 1"].

White plays **Kf5**.

##### FR6 — wait along the rank

When FR6 is reached, our king stands on the king approach square and the rook
makes a waiting move along its rank. The target places our king one file from
Black towards the centre. The edge file farthest from the black king's file is
therefore on that same side, so no comparison of our king's file with the rook's
file is needed. Go to that edge; if already there, step one square inward. The
second example illustrates the inward step, and the third shows crossing from
the opposite edge. See the [equivalence
check](../../decisions/krk-half-wait-edge-adoption.md).

**Example — FR6: wait on our king's side**

Our king is on the target. The a-file is farthest from Black, so the rook
moves there.

Following **rank instructions**. White king D1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/3K4 w - - 0 1"].

White plays **Ra2**.

**Example — FR6: already on the farthest square**

Our king is on the target and the rook is already at the farthest permitted end.
Its present square is not a move: use the next square in.

Following **rank instructions**. White king D1, White rook A2, Black king E3.

[FEN "8/8/8/8/8/4k3/R7/3K4 w - - 0 1"].

White plays **Rb2**.

**Example — FR6: wait using the whole rank**

The rook is on the opposite edge and crosses our king's file to reach
the edge farthest from Black.

Following **rank instructions**. White king D1, White rook H2, Black king E3.

[FEN "8/8/8/8/8/4k3/7R/3K4 w - - 0 1"].

White plays **Ra2**.

##### File Instructions

##### FF1 — tighten the rook file cage

Tighten as far as possible to a square Black does not attack.

**Example — FF1: tighten as far as possible**

The move takes the greatest available tightening, not just a one-square advance.
Such a large first tightening can occur in a starting position.

Following **file instructions**. White king A1, White rook B8, Black king F4.

[FEN "1R6/8/8/8/5k2/8/8/K7 w - - 0 1"].

White plays **Re8**.

**Example — FF1: an equally small other rook half cage is not a switch**

The other axis is not preferred merely because it can also make a small rook half
cage: only a strictly smaller result can qualify. Here both axes can reach the
same depth, so tighten the held rook half cage.

Following **file instructions**. White king A1, White rook B1, Black king G7.

[FEN "8/6k1/8/8/8/8/8/KR6 w - - 0 1"].

White plays **Rf1**.

##### FF2 — the file-tightening square is attacked

Read this only after FF1 has not supplied a move. The rook's one-square advance
would tighten the rook file cage, but the black king attacks the destination.
Instead, move the rook along its file to the edge rank farthest from the black
king's rank.

**Example — FF2: the tightening square is attacked**

The rook is not currently attacked, but its one-square tightening destination
is. The move relocates the rook to the farther end of its current file.

Following **file instructions**. White king A1, White rook B2, Black king D3.

[FEN "8/8/8/8/8/3k4/1R6/K7 w - - 0 1"].

White plays **Rb8**.

##### FF3 — evade along the file

The black king attacks the rook where it stands. Whether our king protects it
makes no difference: the rook goes along its file to the edge rank farthest from
the black king's rank.

**Example — FF3: evade even when our king protects the rook**

The rook is currently attacked and protected. Protection does not cancel the
Evade instruction.

Following **file instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rb8**.

##### FF4 — check along the rank

The rook file cage puts the rook's file between the kings in opposition. The rook
checks by moving along its own rank onto the black king's file. On the a-file
or h-file, this is mate.

After a non-mating check, restart with FF1. FF1 and FF2 cannot apply,
because Black now stands on the file next to the rook, so the rook half cage cannot be
tightened. Black's reply can attack an
unguarded rook, making FF3 necessary before FF5. For example, Ka3/Rb1 against
Kc3 permits Rc1+ Kd2. Immediately approaching with Kb3 leaves Rc1 capturable;
the method instead evades with Rc8. See the
[continuation check](../../decisions/krk-half-target-and-continuations.md).

**Example — FF4: check before the final edge**

The kings are in the required opposition with the rook's file between them. The
first check is not yet mate; continue the instructions after Black replies.

Following **file instructions**. White king E4, White rook F1, Black king G4.

[FEN "8/8/8/8/4K1k1/8/8/5R2 w - - 0 1"].

White plays **Rg1+**.

**Example — FF4: the final check is mate**

Here the same checking instruction reaches the edge and ends the game. No
separate optional mate-in-one rule is needed.

Following **file instructions**. White king F4, White rook G1, Black king H4.

[FEN "8/8/8/8/5K1k/8/8/6R1 w - - 0 1"].

White plays **Rh1#**.

##### FF5 — approach the file-play target

Determine the target from the current black king position. It is on the file
beside the rook's file on our king's side, a knight's move from the black king.
The side is towards rank 8 for a black king on ranks 1–4, and towards rank 1 for
one on ranks 5–8. A king on the target file approaches along that file; a king
on the target rank approaches along that rank; otherwise it steps diagonally
towards the target. Determine it again after Black replies.

**Example — FF5: already on the target file**

Our king is already on the target file, so it approaches along that line.

Following **file instructions**. White king E2, White rook F1, Black king G3.

[FEN "8/8/8/8/8/6k1/4K3/5R2 w - - 0 1"].

White plays **Ke3**.

**Example — FF5: already on the target rank**

Our king is already on the target rank, so it approaches along that line.

Following **file instructions**. White king C4, White rook F1, Black king G3.

[FEN "8/8/8/8/2K5/6k1/8/5R2 w - - 0 1"].

White plays **Kd4**.

**Example — FF5: on neither target line**

Our king is on neither of the two lines through the target, so the first step is
diagonal towards it. Determine the target again after Black replies.

Following **file instructions**. White king C6, White rook F1, Black king G3.

[FEN "8/8/2K5/8/8/6k1/8/5R2 w - - 0 1"].

White plays **Kd5**.

**Example — FF5: the target on the other half of the board**

The black king is in the other half of the board, so the target is on the other
side of the black king. The approach rule itself is unchanged.

Following **file instructions**. White king E7, White rook F8, Black king G6.

[FEN "5R2/4K3/6k1/8/8/8/8/8 w - - 0 1"].

White plays **Ke6**.

##### FF6 — wait along the file

When FF6 is reached, our king stands on the king approach square. Move the rook
along its file to the edge rank farthest from the black king's rank; if already
there, step one square inward. As in rank play, the target geometry makes the
comparison with our king's rank unnecessary.

**Example — FF6: wait using the whole file**

The rook is on the opposite edge and crosses our king's rank to reach
the edge farthest from Black.

Following **file instructions**. White king A4, White rook B8, Black king C5.

[FEN "1R6/8/8/2k5/K7/8/8/8 w - - 0 1"].

White plays **Rb1**.

**Example — FF6: wait on our king's side**

Our king is on the target. Rank 1 is farthest from Black, so the rook
moves there.

Following **file instructions**. White king A4, White rook B2, Black king C5.

[FEN "8/8/8/2k5/K7/8/1R6/8 w - - 0 1"].

White plays **Rb1**.

**Example — FF6: already on the farthest square**

Our king is on the target and the rook is already at the farthest permitted end.
Its present square is not a move: use the next square in.

Following **file instructions**. White king A4, White rook B1, Black king C5.

[FEN "8/8/8/2k5/K7/8/8/1R6 w - - 0 1"].

White plays **Rb2**.

### Implementation and verification

The code follows the short instructions through one complete stateful method.
The chosen axis is remembered; ZA1 and ZB1 each remain a complete three-move sequence.
Every permitted ordinary move is returned with its deciding rule and next axis.

The [current verification](../../decisions/krk-half-optional-optimization.md) checks
the core method and the optional extension separately, including every Black
reply, the illustrative examples, and their longest lines.

When execution is authorised:

```text
cargo test --all-targets
cargo build --release --bins
./target/release/krk_daniel --half audit
python tools/krk_validate.py --half --graph
python tools/krk_pgn.py --half-board-examples
```

The example generator queries the current permitted moves with the held axis
carried from turn to turn. Its lines use illustrative legal Black replies.
The measurement separately checks every permitted continuation and counts
the longest line.


### Optional optimization: explanations and examples

The extension is optional; once included, FR0/FF0 are checked first on
every phase-two turn. The examples below compare using it with omitting it.
A switch also has to tighten an existing rook half cage on the other axis: making the
smallest available rook half cage alone does not guarantee a reduction of that rook half cage.

**Example — FR0: optionally make a new rook file cage**

With the optional optimization included, play the switch.

Following **rank instructions**. White king E1, White rook A2, Black king G3.

[FEN "8/8/8/8/8/6k1/R7/4K3 w - - 0 1"].

White plays **Rf2**.

**Example — FR0: optionally tighten an existing rook file cage**

With the optional optimization included, play the switch.

Following **rank instructions**. White king A1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"].

White plays **Rc2**.

**Example — FR0: omit the optional optimization**

Without the optional optimization, the core method plays the king approach.

Following **rank instructions**. White king A1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"].

White plays **Kb1**.

**Example — FF0: optionally make a new rook rank cage**

With the optional optimization included, play the switch.

Following **file instructions**. White king A5, White rook B1, Black king C7.

[FEN "8/2k5/8/K7/8/8/8/1R6 w - - 0 1"].

White plays **Rb6**.

**Example — FF0: optionally tighten an existing rook rank cage**

With the optional optimization included, play the switch.

Following **file instructions**. White king A1, White rook B2, Black king C5.

[FEN "8/8/8/2k5/8/8/1R6/K7 w - - 0 1"].

White plays **Rb3**.

**Example — FF0: omit the optional optimization**

Without the optional optimization, the core method plays the king approach.

Following **file instructions**. White king A1, White rook B2, Black king C5.

[FEN "8/8/8/2k5/8/8/1R6/K7 w - - 0 1"].

White plays **Ka2**.
