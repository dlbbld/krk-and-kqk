# The half-board method, written out

The half-board method stated as instructions rather than code.  Everything
needed to produce a move from any position is here: the rules in order and the
constraints that apply to every move.

## How to play

### The words

**Rank cage.** When the black king is on one side of the rook's rank and
our king is on the other, the ranks on the black king's side form a **rank
cage**. Its **depth** is the number of those ranks, **not counting the rook's
rank**. For example, with the rook on rank 7 and the black king on rank 8,
the rank cage has depth one.

**File cage.** When the black king is on one side of the rook's file and
our king is on the other, the files on the black king's side form a **file
cage**. Its **depth** is the number of those files, **not counting the rook's
file**. For example, with the rook on the g-file and the black king on the
h-file, the file cage has depth one.

A **cage** is a rank cage or a file cage. Its **depth** is the rank-cage
depth or file-cage depth, respectively. **Smaller** means a smaller depth.
Both cages can exist in the same position. There is no rank cage if either
king is on the rook's rank or both kings are on the same side of that rank;
the corresponding condition applies to a file cage.

**An empty edge rank or edge file** is one of the four outer lines — **rank 1,
rank 8, the a-file, the h-file** — with **neither king standing on it**.  No
other line counts: not the b-file, not rank 2, however empty they are.

### The method in short

#### How to perform the instructions

Check **Q1** once, before the first move.  If the starting position matches Q1,
play its three-move sequence.  Otherwise, on each White turn, use **P1–P3** if
there is no cage.  Once there is a cage, use **CR1–CR6** for rank play or
**CF1–CF6** for file play, as chosen in C.  Do not check Q1 again during play.

For P, CR and CF, **start at the first rule and take the first rule that applies
and can be executed**.  Follow any explicit instruction to continue to another
rule, and play one White move.  After each Black move, start again from the
beginning of the set that now applies, rather than continuing where you left
off.

#### Quick — the one check at the start

If the starting position matches the following description, play **Q1**.

**Kings sharing a rank:** the black king is in a corner. Our king is on the
same rank, two squares from the black king, with one empty square between
them. That rank is an edge, so it has only **one** neighbouring rank, and the rook
stands on **any square of it**. Nothing has to be excluded: the one square that would
be wrong is the one from which the rook would be giving check to the black king, and
that cannot occur with White to move.

**Kings sharing a file:** the black king is in a corner. Our king is on the
same file, two squares from the black king, with one empty square between
them. That file is an edge, so it has only **one** neighbouring file, and the rook
stands on **any square of it**, for the same reason.

- **Q1 The corner mate.**  Our king does not move. Black has exactly one legal
  reply after each of the first two moves; play the whole sequence.

  **The kings share a rank:**

  1. Move the rook along its file **one rank farther from the rank on which the
     two kings stand**.
  2. Move the rook along its rank **one file farther from the black king's
     file**.  If that would leave the board, move it one file the other way
     instead.
  3. Move the rook along its rank onto the **black king's file**.  That is mate.

  **The kings share a file:**

  1. Move the rook along its rank **one file farther from the file on which the
     two kings stand**.
  2. Move the rook along its file **one rank farther from the black king's
     rank**.  If that would leave the board, move it one rank the other way
     instead.
  3. Move the rook along its file onto the **black king's rank**.  That is mate.

#### P — no cage yet

**Use these three rules only when there is no cage.**

- **P1 Enter an edge line.**  No cage can be made, and the rook is not on an
  empty edge rank or file: move it to any square on one where the black king
  does not attack it.  Among those the choice is free.
- **P2 Go to a corner.**  No cage can be made, and the rook is already on an
  empty edge rank or file—or is already on a corner: move it to a corner where
  the black king does not attack it.
- **P3 Cage now.**  A cage can be made: the rook to a square it cannot be
  captured on that shuts the black king in — the smallest rank cage or the
  smallest file cage, and which of the two is free.

#### C — the cage is there

**Use these rules only when there is a cage.  First settle which axis you play,
choosing from the cages that already exist.**

With a rank-only cage, choose rank play; with a file-only cage, choose file
play.  With both cages and no axis chosen yet, choose either, even if one
cage can still be tightened.  **P3 does not commit you to an axis:** apply
this choice at the start of your next turn after P3 and Black's reply.
Once you have chosen, keep that choice unless you take the optional switch
in CR1 or CF1.  That switch is available on your first turn after P3 too.

**If you have chosen rank play, follow CR1–CR6 below.  If you have chosen file
play, follow CF1–CF6.**

##### Rank instructions — CR1–CR6

- **CR1 Tighten cage.**  If you can tighten the rank cage by moving the rook to
  a square the black king does not attack, do so — **as far as possible**.
  Instead, you may move the rook to make the smallest available file cage,
  provided it is **strictly smaller than the smallest rank cage you could
  reach this move**.  If the rank cage cannot be tightened, compare with its
  current depth.  **If there is already a file cage, the move must also make it
  strictly smaller than it is now**.  This switch is optional; the rook must not
  be capturable on its new square.  If you switch, follow the **file
  instructions**, starting at **CF1 on your next turn**.  If you cannot tighten
  and decline the switch, continue with CR2 below.
- **CR2 Tighten cage square attacked.**  The rook could move one square to
  tighten the cage, but it would then be attacked.  In this case, again move
  the rook to the end of the rank farther from the black king.
- **CR3 Evade rook.**  The black king attacks the rook (it does not matter
  whether our own king guards it or not): the rook goes to the end of the rank
  **farther from the black king**.
- **CR4 Check.**  The kings stand on the same file, two ranks apart, with the
  rook's rank between them: the rook moves along its file onto the black king's
  rank to check.  If that is rank 1 or rank 8, it is mate.
- **CR5 King approach.**  Determine the target square: on the rank immediately
  next to the rook's rank **on our king's side**, a knight's move from the black
  king, towards file h if Black is on files a–d, or towards file a if Black
  is on files e–h.

  If our king is not already on the target square, move it towards
  that square: along the target's file when our king is on that file, along
  the target's rank when our king is on that rank, and diagonally otherwise.

- **CR6 Wait.**  Our king stands on the target square **defined in CR5**, and the
  rook makes a waiting move along its rank.

  **If our king's file is between the rook's file and the black king's file**,
  the rook moves to the square farthest from the black king that it can reach on
  **our king's side** of the black king's file.  **Otherwise** it moves to the
  square farthest from the black king that it can reach along the rank, either
  side.  The square it stands on does not count: if the rook is already the
  farthest, it moves to the next square in.

##### File instructions — CF1–CF6

- **CF1 Tighten cage.**  If you can tighten the file cage by moving the rook to
  a square the black king does not attack, do so — **as far as possible**.
  Instead, you may move the rook to make the smallest available rank cage,
  provided it is **strictly smaller than the smallest file cage you could
  reach this move**.  If the file cage cannot be tightened, compare with its
  current depth.  **If there is already a rank cage, the move must also make it
  strictly smaller than it is now**.  This switch is optional; the rook must not
  be capturable on its new square.  If you switch, follow the **rank
  instructions**, starting at **CR1 on your next turn**.  If you cannot tighten
  and decline the switch, continue with CF2 below.
- **CF2 Tighten cage square attacked.**  The rook could move one square to
  tighten the cage, but it would then be attacked.  In this case, again move
  the rook to the end of the file farther from the black king.
- **CF3 Evade rook.**  The black king attacks the rook (it does not matter
  whether our own king guards it or not): the rook goes to the end of the file
  **farther from the black king**.
- **CF4 Check.**  The kings stand on the same rank, two files apart, with the
  rook's file between them: the rook moves along its rank onto the black king's
  file to check.  If that is the a-file or the h-file, it is mate.
- **CF5 King approach.**  Determine the target square: on the file immediately
  next to the rook's file **on our king's side**, a knight's move from the black
  king, towards rank 8 if Black is on ranks 1–4, or towards rank 1 if Black
  is on ranks 5–8.

  If our king is not already on the target square, move it towards
  that square: along the target's rank when our king is on that rank, along
  the target's file when our king is on that file, and diagonally otherwise.

- **CF6 Wait.**  Our king stands on the target square **defined in CF5**, and the
  rook makes a waiting move along its file.

  **If our king's rank is between the rook's rank and the black king's rank**,
  the rook moves to the square farthest from the black king that it can reach on
  **our king's side** of the black king's rank.  **Otherwise** it moves to the
  square farthest from the black king that it can reach along the file, either
  side.  The square it stands on does not count: if the rook is already the
  farthest, it moves to the next square in.

## Understanding the method

### Why the method works

This section explains the playing instructions. It adds no rule or safety test
that the player must remember.

#### Q1 removes the exceptional starting positions

Q1 handles the corner shape as a complete sequence. The black king has only one
legal reply after the first rook move, out of the corner, and only one after the
second, back into the corner. The third rook move mates.

Ordinary play cannot enter Q1's starting shape. This is why the player checks it
once and can then forget it. A position resembling an intermediate stage of the
sequence can occur later; the ordinary rules handle it without restarting Q1.

Without this separate startup sequence, the ordinary cage-building instructions
could produce stalemate in the exceptional shape. With Q1 handling that shape,
no move permitted by the remaining instructions produces stalemate. The player
does not need an extra instruction to avoid stalemate, or an exception forbidding
a one-line cage.

#### Preparation establishes a cage within four White moves

When a safe cage-making move exists, P3 makes a cage immediately. Otherwise, P1
places the rook on an empty edge line and P2 uses a corner to prepare access to a
cage-making line. These are preparation moves, not king-approach moves.

Against every Black reply and for every permitted preparation choice, a cage is
established within at most **four White moves**. This bound includes Black's
intervening moves: it does not assume that P1, P2 and P3 each occur exactly once.

The preparation can produce a rank cage or a file cage. Both versions of the
method therefore need to be learned; the instructions do not promise rank play.
Rank play may feel more familiar because it runs up and down the board, whereas
file play runs left and right. Both are written out explicitly for that reason.

#### Once a cage exists, it is kept

The rook's rank in rank play, or its file in file play, separates the kings.
The rook controls that rank or file, while our king stays on the other side.
Tightening moves this boundary towards the black king. Moving the rook along
its rank in rank play, or its file in file play, leaves the boundary unchanged.

When the kings reach the stated opposition, the rook checks. Our king prevents
the black king from coming towards it, and the rook prevents the black king from
staying on the checked line. The black king must retreat towards the edge. At
the final edge, that check is mate.

The approach and waiting rules prepare that opposition without our king crossing
the rook's rank in rank play, or its file in file play. Black's replies determine whether the next useful move is tightening,
evading, approaching, waiting or checking. The complete audit verifies that this
process cannot continue indefinitely or lose its cage; this explanatory outline
is not being presented as a separate formal proof.

#### The rook cannot be captured

The rules supply the needed safety in the moves they prescribe:

- P1, P2 and same-axis tightening explicitly use squares the black king does
  not attack.
- P3 and the optional axis switch explicitly require that the rook cannot be
  captured. They may use an attacked square when our king protects it.
- CR2/CF2 and CR3/CF3 take the rook to the specified far end. In the positions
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

Only cages that already exist are available for the initial axis choice. A cage
that could be made on the next move is not an existing cage.

P3 does not fix the later axis: after Black replies, choose from the cages then
present. Once chosen, the axis is remembered. A second cage appearing does not
by itself change the instructions being followed.

A switch must improve on the best cage available on the held axis. If a cage
already exists on the other axis, the switch must also reduce that cage's depth.
Moving along the rook's file does not tighten a file cage; moving along its
rank does not tighten a rank cage. The switch is optional;
a smaller cage is not a promise of a shorter game in every individual position.

#### The king stays outside the cage as a consequence

CR5/CF5 describe the move towards the target. Following those instructions keeps
our king off the rook's rank in rank play, or its file in file play, and on
its original side. This is a consequence, not a
separate restriction to be carried in the player's memory. When CR6/CF6 is
reached, our king is already on the target; otherwise the preceding approach
instruction would have supplied its move.

### The numbers

These counts describe an exhaustive set of legal KRK positions with **White to
move**. They are not frequencies measured in human games. Rotations and reflections
are counted as separate board positions.

#### What preparation is usually needed?

There are **175,168** legal starting positions in the audit. **56** use Q1 and
mate in three White moves. The table below concerns the remaining **175,112**
ordinary starting positions.

For each starting position, count the longest preparation permitted by the
instructions against every Black reply.

| White moves needed to establish a cage | Starting positions | Share of ordinary positions |
| --- | ---: | ---: |
| 0 — a cage already exists | 87,800 | 50.14% |
| 1 | 82,404 | 47.06% |
| 2 | 2,964 | 1.69% |
| 3 | 1,520 | 0.87% |
| 4 | 424 | 0.24% |

So a cage already exists or is established within one White move in
**170,204 positions — 97.20%** of the ordinary starting set. Only **4,908**
positions require more preparation.  The five rows sum to 175,112, which is the
ordinary set exactly.

These are starting-position counts, not a claim that a particular instruction
accounts for the same proportion of all moves in a game.

#### How long can the whole method take?

| Choices followed | Reachable position-plus-axis states | Average White moves | Maximum White moves |
| --- | ---: | ---: | ---: |
| Every choice allowed by the method | 190,512 | 21.818 | 47 |
| Take an offered switch to a two-line cage when holding a deeper cage | 189,960 | 19.250 | 39 |
| Take every offered switch | 188,768 | 16.648 | 31 |

Every state in each row mates. The two latter rows measure optional habits, not
additional requirements of the method. Both use only switches CR1/CF1 actually
offer. Q1's separate starting positions always take three White moves.

The averages are averages of **worst-case remaining lengths over reachable
position-plus-axis states**. They are not expected game lengths for a typical
human game, and the rows do not average over exactly the same state set. The
maximum of 47 includes all permitted White choices and all Black defences.

These move counts start at the position being audited. They do not restore any
of a real game's fifty-move allowance that has already been used.

#### Checks behind the figures

| Property checked | Result |
| --- | --- |
| Ordinary program versus the independent coordinate reading | 275,456 action-set comparisons; zero differences |
| Q1's full sequence | 56 of 56 starting positions mate in exactly three |
| Ordinary play entering Q1's starting shape | Zero |
| Positions in which ordinary play loses its existing cage after White's move and Black's reply | Zero among 112,896 cage positions |
| Black-to-move stalemates producible by the method | Zero of the 68 legal stalemate positions |

The comparison domain includes possible held-axis states beyond the smaller set
reachable in actual method play; this is why its state count differs from the
headline game audit.

### Optimal play within the method

This section concerns playing the method more efficiently, not a claim of
shortest-possible chess. The choice discussed here is the **optional axis
switch in CR1/CF1**, not the required tightening on the axis already held.

As practical advice, favour an offered switch to a strictly smaller cage. It
often saves moves, sometimes dramatically. A switch need not shorten every
individual game; its possible downside is described here only approximately as
**a few extra moves**, not as a verified upper bound. No new measurement of that
individual cost is claimed here.

#### Always take an offered switch

If you take every switch that CR1/CF1 offers, the measured result is:

- **188,768 of 188,768 reachable states mate**;
- **16.648 White moves on average**;
- **31 White moves at most**, compared with 47 when every optional choice is
  left free.

These figures use the same stateful measurement described in “The numbers.”
The switches must satisfy the whole CR1/CF1 rule, including improving any cage
already present on the other axis. Merely seeing a cage on that axis is not
enough.

#### Why a deep cage can produce a long game

A rank cage's depth counts the ranks on the black king's side of the rook's
rank, **not the rook's rank itself**. With the rook on rank 2 and the black
king above it, ranks 3–8 form the cage: depth six. A file cage's depth counts
the files on the black king's side of the rook's file, **not the rook's file
itself**. With the rook on the g-file and the black king to its right, only
the h-file forms the cage: depth one.

Six is the greatest possible depth of a rank cage: the rook occupies one
rank, and at least one rank on the other side is needed for our king. For a
file cage, the rook's file and at least one file for our king likewise leave
at most six files in the cage.

A six-rank cage can lead to a long chase when the black king delays by moving
back and forth across the board, reaching the side edges in turn while our
king follows. The maximum-length example below shows exactly that. Changing
to a shallow file cage can cut short this repeated side-to-side chase. The
same idea applies with ranks and files exchanged.

#### One switch shortens this maximum-length game from 47 to 21 moves

Both complete games begin at:

[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"].

The first game is a **maximum-length, 47-White-move line** of the method. It
begins without a cage. Two preparation moves establish a rank cage of depth
six, after which the game keeps rank play throughout. Thus 47 includes
preparation; 45 White moves remain once that first cage has been established.

~~~pgn
[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"]

1. Rc8 Kb4 2. Rc2 Kb3 3. Rh2 Kc3 4. Kb1 Kd3 5. Kc1 Ke3 6. Kd1 Kf3 7. Ke1 Kg4 8.
Ra2 Kh3 9. Kf1 Kg3 10. Rb2 Kh3 11. Kg1 Kg4 12. Rb3 Kf4 13. Kf2 Ke4 14. Ke2 Kd4
15. Rh3 Kc4 16. Kd2 Kb4 17. Kc2 Ka4 18. Kb2 Kb5 19. Rh4 Kc5 20. Kc3 Kd5 21. Kd3
Ke5 22. Ra4 Kf5 23. Ke3 Kg5 24. Kf3 Kh5 25. Kg3 Kg6 26. Ra5 Kf6 27. Kf4 Ke6 28.
Ke4 Kd6 29. Rh5 Kc6 30. Kd4 Kb6 31. Kc4 Ka6 32. Kb4 Kb7 33. Rh6 Kc7 34. Kc5 Kd7
35. Kd5 Ke7 36. Ra6 Kf7 37. Ke5 Kg7 38. Kf5 Kh7 39. Kg5 Kg8 40. Ra7 Kf8 41. Kf6
Ke8 42. Ke6 Kd8 43. Rh7 Kc8 44. Kd6 Kb8 45. Kc6 Ka8 46. Kb6 Kb8 47. Rh8# 1-0
~~~

The second game has **the same first ten White moves and Black replies**. The
decision before White's eleventh move is:

[FEN "8/8/8/8/8/7k/1R6/5K2 w - - 20 11"].

The rook is still on rank 2, with a six-rank cage beyond it. At this
point CR1 offers a switch that puts the rook on the g-file and leaves the black
king in the single h-file. The rook's destination is attacked but protected
by our king, so the rook cannot be captured and the switch is permitted.

Take that switch and follow the file instructions. **No further axis switch
is made.** Even with the longest remaining continuation allowed by the
method after this decision, the game ends on White's twenty-first move.

~~~pgn
[FEN "8/8/8/8/8/1k6/8/K1R5 w - - 0 1"]

1. Rc8 Kb4 2. Rc2 Kb3 3. Rh2 Kc3 4. Kb1 Kd3 5. Kc1 Ke3 6. Kd1 Kf3 7. Ke1 Kg4 8.
Ra2 Kh3 9. Kf1 Kg3 10. Rb2 Kh3 11. Rg2 Kh4 12. Kf2 Kh3 13. Rg8 Kh4 14. Kf3 Kh5
15. Kf4 Kh6 16. Kf5 Kh7 17. Rg1 Kh8 18. Kf6 Kh7 19. Rg2 Kh8 20. Kf7 Kh7 21.
Rh2# 1-0
~~~

| Continuation after the shared first ten moves | Further White moves | Total White moves |
| --- | ---: | ---: |
| Keep rank play in the maximum-length line | 37 | 47 |
| Switch once from rank depth six to file depth one | 11 | 21 |

This one decision saves **26 White moves in the demonstrated comparison**.
The 21-move result is not a new guarantee from the original starting position
against every possible earlier Black reply: the two games deliberately share
their first ten moves, and the longest resistance is recalculated after the
switch. The general always-switch guarantee remains 31.

### The rules in detail, with examples

The examples illustrate the short instructions; they do not introduce extra
rules. Each gives the axis already being followed where relevant, the three
pieces and their squares, the FEN, and **every White move the method permits
in that position**, in SAN. Alternatives are choices for the current turn,
not a sequence. Q1 instead shows its three White moves in order, with Black's
forced replies between them.

The move lists are checked against the current program with the stated axis
remembered. They include both taking an optional switch and declining it.

The rank and file cases are written out separately below so the reader need not
mentally rotate a position to follow the explanation.

#### Q1 — the corner sequence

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
this stalemate statement; that does not make them part of Q1's instructions.
Q1 instead starts by moving the rook away, giving the black king a legal
reply and setting up the forced mate.

Q1 owns 56 starting positions: the kings' line is an edge, so it has one
neighbouring line, and the rook may stand on any square of it that does not give
check — which is seven of its eight squares, over eight symmetries.  All 56 mate in exactly three, and ordinary play
cannot reach one of them.

Recognise the whole starting shape before using the sequence. The king remains in place throughout Q1. Study the rank case first, then the file case: the first two rook moves use one line and the mating move uses the other.

**Example — Q1: kings sharing a rank**

Follow all three White moves as one sequence. Black has exactly one legal reply after each of the first two.

White king C1, White rook F2, Black king A1.

[FEN "8/8/8/8/8/8/5R2/k1K5 w - - 0 1"].

White plays **Rf3**, then **Rg3**, then **Ra3#**.

**Example — Q1: kings sharing a file**

Follow all three White moves as one sequence. Black has exactly one legal reply after each of the first two.

White king A3, White rook B6, Black king A1.

[FEN "8/8/1R6/8/8/K7/8/k7 w - - 0 1"].

White plays **Rc6**, then **Rc7**, then **Rc1#**.

#### P — preparation

##### P1 — enter an empty edge line

Both parts of the premise matter: no cage exists, and no cage can be made now. An empty edge line has neither king on it. It need not be empty of the rook. Choose among the reachable squares on such lines where the black king does not attack the rook.

**Example — P1: enter an empty edge line**

Neither a cage nor a cage-making move is available. The rook is not yet on an empty edge line. All permitted choices are listed below.

White king C1, White rook B3, Black king E2.

[FEN "8/8/8/8/8/1R6/4k3/2K5 w - - 0 1"].

White may play **Ra3**, **Rb8**, or **Rh3**.

##### P2 — go to a corner

This is still preparation: no cage exists and none can be made now. The rook is already on an empty edge line, or on a corner. It must make a move; being on a corner already is not permission to stay there.

**Example — P2: from an empty edge line to a corner**

The rook already stands on an empty edge line, but no cage can be made. Choose a reachable corner where the black king does not attack the rook.

White king D3, White rook D1, Black king C8.

[FEN "2k5/8/8/8/8/3K4/8/3R4 w - - 0 1"].

White may play **Ra1** or **Rh1**.

**Example — P2: the rook is already on a corner**

Already being on a corner does not mean waiting in place: the rook moves to another permitted corner.

White king E1, White rook H1, Black king C1.

[FEN "8/8/8/8/8/8/8/2k1K2R w - - 0 1"].

White plays **Rh8**.

##### P3 — make a cage

Find the smallest available rank cage and the smallest available file cage, using squares on which the rook cannot be captured. If both are available, either may be chosen. This is not the later switch rule: P3 does not require choosing the smaller of the two axes. After Black replies, choose your playing axis from the cages that then exist.

**Example — P3: choose the smallest rank cage**

This starting position offers a smallest cage on each axis. Rd5 makes the rank cage; Rb1 makes the file cage. Both are permitted.

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — P3: choose the smallest file cage**

In the same position, Rb1 makes the file cage and Rd5 makes the rank cage. P3 does not require comparing the two depths to choose the smaller axis.

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — P3: an attacked but protected cage square**

The rook arrives on a square attacked by the black king, but our king protects it. P3 permits this because the rook cannot be captured.

White king B1, White rook H1, Black king D2.

[FEN "8/8/8/8/8/8/3k4/1K5R w - - 0 1"].

White plays **Rc1**.

#### CR — rank play

##### CR1 — tighten or optionally switch from rank play

First consider the best rank tightening to an unattacked square. It is required unless you choose a permitted switch. A file cage offered as a switch must be strictly smaller than that best rank result, or than the current rank depth if no tightening is possible. If a file cage already exists, the switch must also make it smaller. Equal depths do not qualify. The examples show taking a switch and declining it from the same position.

**Example — CR1: tighten as far as possible**

The move takes the greatest available tightening, not just a one-square advance. Such a large first tightening can occur in a starting position.

Following **rank instructions**. White king A1, White rook H2, Black king D6.

[FEN "8/8/3k4/8/8/8/7R/K7 w - - 0 1"].

White plays **Rh5**.

**Example — CR1: optionally make a new file cage**

The held cage cannot tighten. The rook move takes the optional smaller cage on the other axis; the king move declines the switch and follows the approach rule. The rook is attacked on arrival but protected by our king: the switch requires that it cannot be captured, not that it is unattacked.

Following **rank instructions**. White king E1, White rook A2, Black king G3.

[FEN "8/8/8/8/8/6k1/R7/4K3 w - - 0 1"].

White may play **Kf1** or **Rf2**.

**Example — CR1: optionally tighten an existing file cage**

Both cages already exist. Rc2 improves the file cage as well as meeting the comparison with the held axis. Kb1 declines the switch and approaches with the king.

Following **rank instructions**. White king A1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"].

White may play **Kb1** or **Rc2**.

**Example — CR1: decline the optional switch**

The starting position and held axis are the same as in the preceding example. Declining the switch is allowed. Since the held cage cannot tighten, that choice continues down the rules to the king approach. The optional rook switch remains an alternative.

Following **rank instructions**. White king A1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"].

White may play **Kb1** or **Rc2**.

**Example — CR1: an equally small other cage is not a switch**

The other axis is not preferred merely because it can also make a small cage: only a strictly smaller result can qualify. Here both axes can reach the same depth, so tighten the held cage.

Following **rank instructions**. White king A1, White rook A2, Black king G7.

[FEN "8/6k1/8/8/8/8/R7/K7 w - - 0 1"].

White plays **Ra6**.

##### CR2 — the rank-tightening square is attacked

Read this only after CR1 has not supplied a move. The rook's one-square advance would tighten the rank cage, but the black king attacks the destination. Instead, move along the rook's current rank to the end farther from the black king.

**Example — CR2: the tightening square is attacked**

The rook is not currently attacked, but its one-square tightening destination is. The move relocates the rook to the farther end of its current rank.

Following **rank instructions**. White king A1, White rook B2, Black king C4.

[FEN "8/8/8/8/2k5/8/1R6/K7 w - - 0 1"].

White plays **Rh2**.

##### CR3 — evade along the rank

Here the black king attacks the rook where it stands. Evade even if our king protects it. The destination is the farther end of the rank, not merely any safe square along it.

**Example — CR3: evade even when our king protects the rook**

The rook is currently attacked and protected. Protection does not cancel the Evade instruction.

Following **rank instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rh2**.

##### CR4 — check along the file

The kings share a file and stand two ranks apart, with the rook's rank between them. The rook checks by moving along its own file onto the black king's rank. The first example is an ordinary driving check; the second is the same rule mating at the edge.

**Example — CR4: check before the final edge**

The kings are in the required opposition with the rook's rank between them. The first check is not yet mate; continue the instructions after Black replies.

Following **rank instructions**. White king D5, White rook A6, Black king D7.

[FEN "8/3k4/R7/3K4/8/8/8/8 w - - 0 1"].

White plays **Ra7+**.

**Example — CR4: the final check is mate**

Here the same checking instruction reaches the edge and ends the game. No separate optional mate-in-one rule is needed.

Following **rank instructions**. White king D6, White rook A7, Black king D8.

[FEN "3k4/R7/3K4/8/8/8/8/8 w - - 0 1"].

White plays **Ra8#**.

##### CR5 — approach the rank-play target

Determine the target from the current black king position. It is on the rank beside the rook's rank on our king's side, at knight distance from the black king. The side is towards file h for a black king on files a–d, and towards file a for one on files e–h. A king on the target rank approaches along that rank; a king on the target file approaches along that file; otherwise it steps diagonally towards the target. Determine the target again on the next turn, not once for the whole game.

**Example — CR5: already on the target rank**

Our king is already on the target rank, so it approaches along that line.

Following **rank instructions**. White king B5, White rook A6, Black king C7.

[FEN "8/2k5/R7/1K6/8/8/8/8 w - - 0 1"].

White plays **Kc5**.

**Example — CR5: already on the target file**

Our king is already on the target file, so it approaches along that line.

Following **rank instructions**. White king D3, White rook A6, Black king C7.

[FEN "8/2k5/R7/8/8/3K4/8/8 w - - 0 1"].

White plays **Kd4**.

**Example — CR5: on neither target line**

Our king is on neither of the two lines through the target, so the first step is diagonal towards it. Determine the target again after Black replies.

Following **rank instructions**. White king F3, White rook A6, Black king C7.

[FEN "8/2k5/R7/8/8/5K2/8/8 w - - 0 1"].

White plays **Ke4**.

**Example — CR5: the target on the other half of the board**

The black king is in the other half of the board, so the target is on the other side of the black king. The approach rule itself is unchanged.

Following **rank instructions**. White king G5, White rook H6, Black king F7.

[FEN "8/5k2/7R/6K1/8/8/8/8 w - - 0 1"].

White plays **Kf5**.

##### CR6 — wait along the rank

Our king has reached the target defined in CR5. Compare the files: if our king's file lies between the rook's file and the black king's file, keep the rook on our king's side of the black king's file. Otherwise the whole reachable rank is available. Choose the farthest reachable destination, excluding the rook's present square. The last example shows why a rook already at the far end steps inward.

**Example — CR6: wait using the whole rank**

Our king is on the target, but its line is not between the rook and the black king. The waiting destination is chosen over the whole reachable rank.

Following **rank instructions**. White king D1, White rook H2, Black king E3.

[FEN "8/8/8/8/8/4k3/7R/3K4 w - - 0 1"].

White plays **Ra2**.

**Example — CR6: wait on our king's side**

Our king is on the target and between the rook and the black king in the relevant coordinate. Keep the waiting move on our king's side.

Following **rank instructions**. White king D1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/3K4 w - - 0 1"].

White plays **Ra2**.

**Example — CR6: already on the farthest square**

Our king is on the target and the rook is already at the farthest permitted end. Its present square is not a move: use the next square in.

Following **rank instructions**. White king D1, White rook A2, Black king E3.

[FEN "8/8/8/8/8/4k3/R7/3K4 w - - 0 1"].

White plays **Rb2**.

#### CF — file play

##### CF1 — tighten or optionally switch from file play

First consider the best file tightening to an unattacked square. It is required unless you choose a permitted switch. A rank cage offered as a switch must be strictly smaller than that best file result, or than the current file depth if no tightening is possible. If a rank cage already exists, the switch must also make it smaller. Equal depths do not qualify. Taking the switch changes the instructions followed next turn to rank play.

**Example — CF1: tighten as far as possible**

The move takes the greatest available tightening, not just a one-square advance. Such a large first tightening can occur in a starting position.

Following **file instructions**. White king A1, White rook B8, Black king F4.

[FEN "1R6/8/8/8/5k2/8/8/K7 w - - 0 1"].

White plays **Re8**.

**Example — CF1: optionally make a new rank cage**

The held cage cannot tighten. The rook move takes the optional smaller cage on the other axis; the king move declines the switch and follows the approach rule. The rook is attacked on arrival but protected by our king: the switch requires that it cannot be captured, not that it is unattacked.

Following **file instructions**. White king A5, White rook B1, Black king C7.

[FEN "8/2k5/8/K7/8/8/8/1R6 w - - 0 1"].

White may play **Ka6** or **Rb6**.

**Example — CF1: optionally tighten an existing rank cage**

Both cages already exist. Rb3 improves the rank cage as well as meeting the comparison with the held axis. Ka2 declines the switch and approaches with the king.

Following **file instructions**. White king A1, White rook B2, Black king C5.

[FEN "8/8/8/2k5/8/8/1R6/K7 w - - 0 1"].

White may play **Ka2** or **Rb3**.

**Example — CF1: decline the optional switch**

The starting position and held axis are the same as in the preceding example. Declining the switch is allowed. Since the held cage cannot tighten, that choice continues down the rules to the king approach. The optional rook switch remains an alternative.

Following **file instructions**. White king A1, White rook B2, Black king C5.

[FEN "8/8/8/2k5/8/8/1R6/K7 w - - 0 1"].

White may play **Ka2** or **Rb3**.

**Example — CF1: an equally small other cage is not a switch**

The other axis is not preferred merely because it can also make a small cage: only a strictly smaller result can qualify. Here both axes can reach the same depth, so tighten the held cage.

Following **file instructions**. White king A1, White rook B1, Black king G7.

[FEN "8/6k1/8/8/8/8/8/KR6 w - - 0 1"].

White plays **Rf1**.

##### CF2 — the file-tightening square is attacked

Read this only after CF1 has not supplied a move. The rook's one-square advance would tighten the file cage, but the black king attacks the destination. Instead, move along the rook's current file to the end farther from the black king.

**Example — CF2: the tightening square is attacked**

The rook is not currently attacked, but its one-square tightening destination is. The move relocates the rook to the farther end of its current file.

Following **file instructions**. White king A1, White rook B2, Black king D3.

[FEN "8/8/8/8/8/3k4/1R6/K7 w - - 0 1"].

White plays **Rb8**.

##### CF3 — evade along the file

The black king attacks the rook where it stands. Whether our king protects it makes no difference: the rook goes to the farther end of its file.

**Example — CF3: evade even when our king protects the rook**

The rook is currently attacked and protected. Protection does not cancel the Evade instruction.

Following **file instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rb8**.

##### CF4 — check along the rank

The kings share a rank and stand two files apart, with the rook's file between them. The rook checks by moving along its own rank onto the black king's file. On the a-file or h-file, this is mate.

**Example — CF4: check before the final edge**

The kings are in the required opposition with the rook's file between them. The first check is not yet mate; continue the instructions after Black replies.

Following **file instructions**. White king E4, White rook F1, Black king G4.

[FEN "8/8/8/8/4K1k1/8/8/5R2 w - - 0 1"].

White plays **Rg1+**.

**Example — CF4: the final check is mate**

Here the same checking instruction reaches the edge and ends the game. No separate optional mate-in-one rule is needed.

Following **file instructions**. White king F4, White rook G1, Black king H4.

[FEN "8/8/8/8/5K1k/8/8/6R1 w - - 0 1"].

White plays **Rh1#**.

##### CF5 — approach the file-play target

Determine the target from the current black king position. It is on the file beside the rook's file on our king's side, at knight distance from the black king. The side is towards rank 8 for a black king on ranks 1–4, and towards rank 1 for one on ranks 5–8. A king on the target file approaches along that file; a king on the target rank approaches along that rank; otherwise it steps diagonally towards the target. Determine it again after Black replies.

**Example — CF5: already on the target file**

Our king is already on the target file, so it approaches along that line.

Following **file instructions**. White king E2, White rook F1, Black king G3.

[FEN "8/8/8/8/8/6k1/4K3/5R2 w - - 0 1"].

White plays **Ke3**.

**Example — CF5: already on the target rank**

Our king is already on the target rank, so it approaches along that line.

Following **file instructions**. White king C4, White rook F1, Black king G3.

[FEN "8/8/8/8/2K5/6k1/8/5R2 w - - 0 1"].

White plays **Kd4**.

**Example — CF5: on neither target line**

Our king is on neither of the two lines through the target, so the first step is diagonal towards it. Determine the target again after Black replies.

Following **file instructions**. White king C6, White rook F1, Black king G3.

[FEN "8/8/2K5/8/8/6k1/8/5R2 w - - 0 1"].

White plays **Kd5**.

**Example — CF5: the target on the other half of the board**

The black king is in the other half of the board, so the target is on the other side of the black king. The approach rule itself is unchanged.

Following **file instructions**. White king E7, White rook F8, Black king G6.

[FEN "5R2/4K3/6k1/8/8/8/8/8 w - - 0 1"].

White plays **Ke6**.

##### CF6 — wait along the file

Our king has reached the target defined in CF5. Compare the ranks: if our king's rank lies between the rook's rank and the black king's rank, keep the rook on our king's side of the black king's rank. Otherwise the whole reachable file is available. Choose the farthest reachable destination, excluding the rook's present square.

**Example — CF6: wait using the whole file**

Our king is on the target, but its line is not between the rook and the black king. The waiting destination is chosen over the whole reachable file.

Following **file instructions**. White king A4, White rook B8, Black king C5.

[FEN "1R6/8/8/2k5/K7/8/8/8 w - - 0 1"].

White plays **Rb1**.

**Example — CF6: wait on our king's side**

Our king is on the target and between the rook and the black king in the relevant coordinate. Keep the waiting move on our king's side.

Following **file instructions**. White king A4, White rook B2, Black king C5.

[FEN "8/8/8/2k5/K7/8/1R6/8 w - - 0 1"].

White plays **Rb1**.

**Example — CF6: already on the farthest square**

Our king is on the target and the rook is already at the farthest permitted end. Its present square is not a move: use the next square in.

Following **file instructions**. White king A4, White rook B1, Black king C5.

[FEN "8/8/8/2k5/K7/8/8/1R6 w - - 0 1"].

White plays **Rb2**.

### What has been established

The short instructions state how to play. The explanations say why those actions
work together; the examples make the main cases concrete. No extra safety rule,
tie-break or exception is left to be inferred from the examples.

The guarantee does not rest on the examples alone. Exhaustive audits check every
allowed White choice against every Black reply, and the program's allowed moves
agree with an independently implemented reading of the ordinary instructions.
Q1 has its own complete check, including both orientations.

This is strong evidence for a clear, usable and complete method. It is not a
measured percentage of how many readers will understand a sentence correctly.
The useful test of a remaining wording concern is concrete: identify a position
and the different move a reasonable reading would allow. That can be checked and,
if necessary, clarified. Natural language is not by itself a reason to doubt the
method's verified result.

### Reproducing the checks

The example games are generated and checked from the current build with:

```text
cargo build --release --bin krk_daniel --bin krk_multi
python tools/krk_pgn.py --half-board-examples --check
python tools/krk_pgn.py --half-board-efficiency --check
python review/review_b22be3c.py
```

The first example command verifies all 40 detailed examples: their positions,
complete lists of permitted White moves, and Q1's ordered sequences. It also
regenerates the supporting complete games and checks their legality, held-axis
choices and final mate. Those PGN files remain verification material; they are
not displayed in the detailed examples.
The efficiency command separately checks both complete comparison games, their
shared prefix, the six-to-one depth change, and the single axis switch.

The main measurements come from the krk_multi commands audit-stateful,
cage-time-free, cage-kept, corner-series, stale-entry and stalemate-census.
For the optional habits, run audit-stateful with AXIS=narrow or AXIS=fast.
