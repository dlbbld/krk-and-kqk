# The half-board method, written out

The half-board method stated as instructions rather than code.  Everything
needed to produce a move from any position is here: the rules in order and the
constraints that apply to every move.

## Plan of play

1. Build a half cage.
2. Shrink it until mate.

## The words

### Distances and squares

**Opposition.** The kings share a rank or file with one square between them.

In rank play the kings share a file; in file play they share a rank.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

### Half cages

**Rank cage.** When the black king is on one side of the rook's rank and our
king is on the other, the ranks on the black king's side form a rank cage.

**File cage.** When the black king is on one side of the rook's file and our
king is on the other, the files on the black king's side form a file cage.

**Half cage.** A rank cage or a file cage.

**Depth.** For a rank cage, the number of ranks on the black king's
side, not counting the rook's rank. For a file cage, the number of
files on the black king's side, not counting the rook's file. A smaller
half cage has a smaller depth.

**Tightening.** Reducing the depth of a half cage.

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

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **R** and **F**, where present, identify rank and file play.
**0.1** is the rule of phase zero. The existing optional rules retain zero:
**2.R0** and **2.F0**.
Numbered steps in 0.1, 2.R5 and 2.F5 are continuations within their rule.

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

#### Phase zero: stalemate trap

**Enter if:** Black's king is in a corner, the kings are in opposition, and
either the kings share a rank and the rook stands on the neighbouring rank,
or the kings share a file and the rook stands on the neighbouring file.

**Exit state:** mate.
- **0.1 Stalemate trap.** Keep our king where it is. Perform the three steps
  of the case that holds on entering this phase.

  **The kings share a rank:**

  1. * Move the rook along its file one square further from the kings' rank -
     Then after any Black move, continue with step 2 of this rule.
  2. Move the rook along its rank to any square where Black's king does not
     attack it - Then after any Black move, continue with step 3 of this rule.
  3. * Move the rook along its rank onto Black's file: mate.

  **The kings share a file:**

  1. * Move the rook along its rank one square further from the kings' file -
     Then after any Black move, continue with step 2 of this rule.
  2. Move the rook along its file to any square where Black's king does not
     attack it - Then after any Black move, continue with step 3 of this rule.
  3. * Move the rook along its file onto Black's rank: mate.

#### Phase one: build a half cage

**Enter if:** there is no half cage.

**Exit state:** a half cage.
- **1.1 Half cage now.** If the rook can make a half cage by moving to a square that
  the black king does not attack or that our king guards, consider these
  moves:

  Compare depths separately for rank cages and file cages. Keep every move
  tied for the smallest depth in its direction.

  - If only rank cages can be made, make the smallest rank cage.
  - If only file cages can be made, make the smallest file cage.
  - If both rank cages and file cages can be made, make either the smallest
    rank cage or the smallest file cage, even when their depths differ.

  Then after any Black move, proceed to phase two.
- **1.2 Enter an empty edge line.** If the rook is not on an empty edge line and
  can move to an empty edge line where the black king does not attack it, move
  it to any such square, including a corner of that line, whether the other edge
  line through the corner is empty or occupied by either king - Then after any
  Black move, continue with 1.1.
- **1.3 Go to a corner.** If the rook is not in a corner, move it to a corner
  where the black king does not attack it - Then after any Black move,
  continue with 1.1.
- **1.4 Go to another corner.** Move the rook to another corner where the black
  king does not attack it - Then after any Black move, continue with 1.1.

#### Phase two: shrink the half cage and mate

**Enter if:** there is a half cage.

**Exit state:** mate.

##### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a rank cage exists, choose rank play.
- If only a file cage exists, choose file play.
- If both half cages exist, choose either direction.

Keep the chosen rank or file play. On the same turn, follow the rank or
file instructions below and make a move.

##### Rank Instructions
- **2.R1 Tighten the half cage.** * If you can tighten the rank cage by moving
  the rook to a square the black king does not attack, do so as far as possible - Then after any Black move,
  continue with 2.R1.
- **2.R2 Tightening square attacked.** * If moving the rook one square along
  its file towards Black would tighten the half cage, but that square is attacked,
  move the rook along its rank to the edge file farthest from the black
  king's file - Then after any Black move, continue with 2.R1.
- **2.R3 Evade rook.** *  If the black king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook along its rank to the
  edge file **farthest from the black king's file** - Then after any Black move,
  continue with 2.R1.
- **2.R4 Check in king opposition.** * If the kings stand in opposition, move the rook along its
  file onto the black king's rank to check. A check on rank 1 or rank 8 is
  mate. If the check is on another rank, then after any Black move,
  continue with 2.R1.
- **2.R5 Mate trap check.** If the rank cage has depth greater than one,
  Black's king is two ranks from our king with the rook on the rank between
  them, and either our king is on file c with Black on file a or b, or our
  king is on file f with Black on file g or h, perform these steps:

  1. * Move the rook along its file onto Black's rank to check - Then after
     Black's reply, if Black is on the opposite side of the rook's rank from
     our king, continue with 2.R1 in the same direction. Otherwise continue
     with step 2 of this rule.
  2. * Keep our king fixed. Move the rook along its rank to the edge file
     farthest from Black's file. If it is already on that file, move it one
     square inward instead - Then after any Black move, continue with step 3
     of this rule.
  3. * Move the rook along its rank onto Black's file: mate.
- **2.R6 King approach.** * Determine the king approach square anew from Black's
  current position. If our king is not on it, move it towards that square - Then after any Black move,
  continue with 2.R1.
- **2.R7 Wait.** * Move the rook along its rank to the edge file farthest from
  the black king's file. If it is already on that file, move it one square
  inward instead - Then after any Black move, continue with 2.R1.

##### File Instructions
- **2.F1 Tighten the half cage.** * If you can tighten the file cage by moving
  the rook to a square the black king does not attack, do so as far as possible - Then after any Black move,
  continue with 2.F1.
- **2.F2 Tightening square attacked.** * If moving the rook one square along
  its rank towards Black would tighten the half cage, but that square is attacked,
  move the rook along its file to the edge rank farthest from the black
  king's rank - Then after any Black move, continue with 2.F1.
- **2.F3 Evade rook.** *  If the black king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook along its file to the
  edge rank **farthest from the black king's rank** - Then after any Black move,
  continue with 2.F1.
- **2.F4 Check in king opposition.** * If the kings stand in opposition, move the rook along its
  rank onto the black king's file to check. A check on the a-file or h-file
  is mate. If the check is on another file, then after any Black move,
  continue with 2.F1.
- **2.F5 Mate trap check.** If the file cage has depth greater than one,
  Black's king is two files from our king with the rook on the file between
  them, and either our king is on rank 3 with Black on rank 1 or 2, or our
  king is on rank 6 with Black on rank 7 or 8, perform these steps:

  1. * Move the rook along its rank onto Black's file to check - Then after
     Black's reply, if Black is on the opposite side of the rook's file from
     our king, continue with 2.F1 in the same direction. Otherwise continue
     with step 2 of this rule.
  2. * Keep our king fixed. Move the rook along its file to the edge rank
     farthest from Black's rank. If it is already on that rank, move it one
     square inward instead - Then after any Black move, continue with step 3
     of this rule.
  3. * Move the rook along its file onto Black's rank: mate.
- **2.F6 King approach.** * Determine the king approach square anew from Black's
  current position. If our king is not on it, move it towards that square - Then after any Black move,
  continue with 2.F1.
- **2.F7 Wait.** * Move the rook along its file to the edge rank farthest from
  the black king's rank. If it is already on that rank, move it one square
  inward instead - Then after any Black move, continue with 2.F1.

### Optional Optimization

The existing axis-switch extension keeps its earlier playing choices and its
**31-White-move** maximum. When using it, skip the new 2.R5 and 2.F5 edge-push
routines; use the other instructions below with 2.R0 and 2.F0 before
2.R1 and 2.F1 respectively, and apply the first applicable rule as usual.
After every Black move in phase two, start with 2.R0 or 2.F0 for the
direction being followed. Without this extension, use the instructions above.
- **2.R0 Switch to file play.** * If you can make the smallest available file
  cage on a square where the rook cannot be captured, tightening it if one
  already exists, and it is strictly smaller than the rank cage you could
  reach with 2.R1, or the existing rank cage if 2.R1
  is unavailable, play it - Then after any Black move, follow the file
  instructions, starting with 2.F0.
- **2.F0 Switch to rank play.** * If you can make the smallest available rank
  cage on a square where the rook cannot be captured, tightening it if one
  already exists, and it is strictly smaller than the file cage you could
  reach with 2.F1, or the existing file cage if 2.F1
  is unavailable, play it - Then after any Black move, follow the rank
  instructions, starting with 2.R0.

## Understanding the method

These explanations add no playing rule. The [illustrated companion](illustrated/krk-half-board.md)
introduces the visual plan and follows complete rank- and file-play games.
The definitions and instructions above remain authoritative. The companion
illustrates the 0.6.0 core, before the new edge-push rule, and is pending update.

### Why the method works

This section explains the playing instructions. It adds no rule or safety test
that the player must remember.

For example, with the rook on rank 7 and the black king on rank 8, the rank
cage has depth one. With the rook on file b and the black king on file a,
the file cage has depth one. The rook's own rank or file is not counted.

#### Phase zero: stalemate trap

In this shape Black's king has only one square left besides the corner, and
taking it away with the rook is stalemate. Phase zero mates with three rook
moves while our king stays where it is. Step 1 moves the rook one line
further from the corner; Black's king has exactly one move, out of the
corner. Step 2 is a waiting move along the rook's new line; Black's king has
exactly one move, back into the corner. Step 3 mates on the edge line.

The phase comes first, so it is also played when the rook stands next to
Black's king and a half cage already exists. It applies to **56** of the
legal starting positions. Phases go forward only: if the shape arises later
in a game, the rules of the current phase are played.

#### Phase one: build a half cage

1.2–1.4 name 1.1 as their continuation. Resume there without rechecking
phase one's entry condition. 1.1's successful construction then proceeds to
phase two after Black's reply.

When a safe half cage-making move exists, 1.1 makes a half cage immediately.
Otherwise, 1.2 places the rook on an empty edge line and 1.3 uses a corner to
prepare access to a half cage-making line. These are preparation moves, not
king-approach moves.

For example, with our king c4, rook c5 and Black's king b2, our king blocks
Rc3, the only separating rank between the kings. Their adjacent files offer
no separating file. The companion shows **1. Rc8 Kc1 2. Rh8 Kd2 3. Rh3**:
the edge and corner moves give the rook a clear route to the separating rank.
They solve an obstruction rather than shrink an existing half cage.

Against every Black reply and for every permitted preparation choice, a half cage is
established within at most **four White moves**. This bound includes Black's
intervening moves: it does not assume that 1.1, 1.2 and 1.3 each occur exactly once.

The preparation can produce a rank cage or a file cage. Both versions of the
method therefore need to be learned; the instructions do not promise rank play.
Rank play runs up and down the board; file play runs left and right.
Both directions are written out explicitly.

#### Phase two: shrink the half cage and mate

##### Select rank or file

Choose from the half cages that exist at the beginning of White's turn. 1.1 does
not commit you to an axis: make this choice after 1.1 and Black's reply.
Choose rank play when only a rank cage exists, file play when only a file
cage exists, or either direction when both exist, even if one half cage can
still be tightened. If a half cage already exists at startup, make this choice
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

The new 2.R5/2.F5 check applies only while the active half cage has depth greater
than one. For example, with Kc3/Rh4 against Ka5, Rh5+ either forces Black onto
rank 6, shrinking the rank cage from depth four to three, or allows ...Ka4.
In the latter case, keep our king on c3: Rg5 forces ...Ka3, then Ra5 is mate.
During this refusal finish there is temporarily no rank cage. Complete the
numbered steps directly instead of applying ordinary half-cage rules. The file
instructions give the corresponding finish after exchanging ranks and files.

With a depth-one half cage, use the existing approach, wait and edge-check finish.
The new check is not applied there. The corresponding core experiment has a
maximum of 37 White moves, compared with the 0.6.0 core's 47; see the
[retained measurements](../../decisions/krk-half-edge-push-2026-11-01.md).
These are measurements of the retained experimental implementation. The
current integration is being checked against it; no fresh whole-domain
measurement or independent review of this revised text is claimed.

The approach and waiting rules prepare that opposition without our king crossing
the rook's rank in rank play, or its file in file play. Black's replies
determine whether the next useful move is tightening, evading, approaching,
waiting or checking. Except during the explicit refusal finish, the half cage is retained.
The verified edge-push experiment confirms termination for the refined core; this explanatory outline is not
being presented as a separate formal proof.

#### The rook cannot be captured

A guarded rook may stand on a square attacked by Black.

This condition applies after our move. Black may attack an unguarded rook
with its reply; the geometric half cage still exists, and the evade rule handles
the attack. Safety is not part of the half cage definition.

The individual rules also supply safety through the moves they prescribe:

- 1.2, 1.3 and same-axis tightening explicitly use squares the black king does
  not attack.
- 1.1 and the optional axis switch may use an attacked square when our king
  protects it.
- 2.R2/2.F2 and 2.R3/2.F3 take the rook to the specified far end. In the positions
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

Only half cages that already exist are available for the initial axis choice. A
half cage that could be made on the next move is not an existing half cage.

1.1 does not fix the later axis: after Black replies, choose from the half cages then
present. Once chosen, the axis is remembered. A second half cage appearing does not
by itself change the instructions being followed.

The optional extension can change the chosen axis; its rules and examples
are kept separate from the core instructions.

#### The king stays outside the half cage as a consequence

2.R6/2.F6 describe the move towards the target. Following those instructions keeps
our king off the rook's rank in rank play, or its file in file play, and on
its original side. This is a consequence, not a
separate restriction to be carried in the player's memory. When 2.R7/2.F7 is
reached, our king is already on the target; otherwise the preceding approach
instruction would have supplied its move.

### Measurements and source status

The current core, measured on 2026-11-12 with phase zero, mates from all
**175,168** legal starting positions, with a longest line of **37 White
moves** and mean longest line **18.143610705**. Phase zero changes the play in
56 starting positions; each of them is mated in three White moves, where the
earlier rules needed up to 11. The earlier core, with rule 1.0 in place of
phase zero, had the same maximum and mean **18.146076909**; its source
identity and complete evidence are in the
[edge-push record](../../decisions/krk-half-edge-push-2026-11-01.md).

The existing axis-switch extension skips 2.R5/2.F5; with phase zero its
maximum is **31** and its mean **16.770574534**. Release 0.6.0 retains the former
47-move core. These are longest-line bounds under every permitted White choice
and legal Black reply, not average game lengths or human-usability results.

### The rules in detail, with examples

The examples below were prepared for the 0.6.0 core. They are pending a
refresh for the mate trap check; they do not add playing rules. Each gives the axis already being followed where relevant, the three
pieces and their squares, the FEN, and **every White move the method permits
in that position**, in SAN. Alternatives are choices for the current turn,
not a sequence. 0.1 shows the rook move of its first step.

The move lists were checked against the 0.6.0 program with the stated axis
remembered. References to king approach and wait now use rules 6 and 7. The separate optimization examples
state whether 2.R0/2.F0 are included.

The rank and file cases are written out separately below so the reader need not
mentally rotate a position to follow the explanation.

#### Phase zero: stalemate trap

##### 0.1 — stalemate trap

The kings share a file: with Ka3/Rb5 against Ka1, Rb2 would stalemate. Step 1
plays Rc5. After the forced ...Kb1, step 2 moves the rook along the c-file
to c3, c4, c6, c7 or c8; Black's king attacks c1 and c2. After the forced
...Ka1, step 3 plays Rc1 mate.

The kings share a rank: with Kc1/Rf2 against Ka1, step 1 plays Rf3. After the
forced ...Ka2, step 2 moves the rook along the third rank to c3, d3, e3, g3
or h3; Black's king attacks a3 and b3. After the forced ...Ka1, step 3 plays
Ra3 mate.

**Example — 0.1: stalemate trap with kings sharing a rank**

Step 1 moves the rook along its file, one square further from the kings' rank.

White king C1, White rook F2, Black king A1.

[FEN "8/8/8/8/8/8/5R2/k1K5 w - - 0 1"].

White plays **Rf3**.

**Example — 0.1: stalemate trap with kings sharing a file**

Step 1 moves the rook along its rank, one square further from the kings' file.

White king A3, White rook B6, Black king A1.

[FEN "8/8/1R6/8/8/K7/8/k7 w - - 0 1"].

White plays **Rc6**.

#### Phase one: build a half cage

##### 1.1 — make a half cage

Find the smallest available rank cage and the smallest available file cage,
using squares on which the rook cannot be captured. If both are available,
either may be chosen. This is not the later switch rule: 1.1 does not require
choosing the smaller of the two axes. After Black replies, choose your playing
axis from the half cages that then exist.

The three 1.1 cases describe what the eligible rook moves can make. They do
not classify half cages already on the board: 1.1 starts without a half cage. One rook
move changes only its rank or its file, so it cannot create both half cages from
that start. Both half cages can nevertheless exist in a position, including after
Black's reply; phase two then permits either playing direction.

**Example — 1.1: choose the smallest rank cage**

This starting position offers a smallest half cage on each axis. Rd5 makes the
rank cage; Rb1 makes the file cage. Both are permitted.

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — 1.1: choose the smallest file cage**

In the same position, Rb1 makes the file cage and Rd5 makes the rank cage. 1.1
does not require comparing the two depths to choose the smaller axis.

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — 1.1: an attacked but protected half cage square**

The rook arrives on a square attacked by the black king, but our king protects
it. 1.1 permits this because the rook cannot be captured.

White king B1, White rook H1, Black king D2.

[FEN "8/8/8/8/8/8/3k4/1K5R w - - 0 1"].

White plays **Rc1**.

##### 1.2 — enter an empty edge line

1.2 is reached when the rook cannot make a half cage now. An empty edge line has
neither king on it. It need not be empty of the rook. Choose among the reachable
squares on such lines where the black king does not attack the rook.

**Example — 1.2: enter an empty edge line**

Neither a half cage nor a half cage-making move is available. The rook is not
yet on an empty edge line. All permitted choices are listed below.

White king C1, White rook B3, Black king E2.

[FEN "8/8/8/8/8/1R6/4k3/2K5 w - - 0 1"].

White may play **Ra3**, **Rb8**, or **Rh3**.

##### 1.3 — go to a corner

This is still preparation: the rook cannot make a half cage now, and it already
stands on an empty edge line, but not in a corner.

**Example — 1.3: from an empty edge line to a corner**

The rook already stands on an empty edge line, but it cannot make a half cage.
Choose a reachable corner where the black king does not attack the rook.

White king D3, White rook D1, Black king C8.

[FEN "2k5/8/8/8/8/3K4/8/3R4 w - - 0 1"].

White may play **Ra1** or **Rh1**.

##### 1.4 — go to another corner

The rook cannot make a half cage and already stands in a corner. Being in a corner
is not permission to stay there: the rook moves to another corner.

**Example — 1.4: the rook is already on a corner**

Already being on a corner does not mean waiting in place: the rook moves to
another permitted corner.

White king E1, White rook H1, Black king C1.

[FEN "8/8/8/8/8/8/8/2k1K2R w - - 0 1"].

White plays **Rh8**.

#### Phase two: shrink the half cage and mate

##### Select rank or file

The 1.1 rank cage and file cage examples above start from the same
position.
After Rd5 and Black's reply, only the rank cage exists, so choose rank
play. After Rb1 and Black's reply, only the file cage exists, so choose
file play. Neither selection adds a move to the game.

The optional-optimization example with Ka1/Rb2 against Ke3 has both half cages.
At startup, the selection subsection allows either direction; the example
follows rank play.

##### Shrinking and mating

##### Rank Instructions

##### 2.R1 — tighten the rank cage

Tighten as far as possible to a square Black does not attack.

**Example — 2.R1: tighten as far as possible**

The move takes the greatest available tightening, not just a one-square advance.
Such a large first tightening can occur in a starting position.

Following **rank instructions**. White king A1, White rook H2, Black king D6.

[FEN "8/8/3k4/8/8/8/7R/K7 w - - 0 1"].

White plays **Rh5**.

**Example — 2.R1: an equally small other half cage is not a switch**

The other axis is not preferred merely because it can also make a small half
cage: only a strictly smaller result can qualify. Here both axes can reach the
same depth, so tighten the held half cage.

Following **rank instructions**. White king A1, White rook A2, Black king G7.

[FEN "8/6k1/8/8/8/8/R7/K7 w - - 0 1"].

White plays **Ra6**.

##### 2.R2 — the rank-tightening square is attacked

Read this when 2.R1 cannot tighten. The
rook's one-square advance would tighten the rank cage, but the black king
attacks the destination. Instead, move the rook along its rank to the edge
file farthest from the black king's file.

**Example — 2.R2: the tightening square is attacked**

The rook is not currently attacked, but its one-square tightening destination
is. The move relocates the rook to the farther end of its current rank.

Following **rank instructions**. White king A1, White rook B2, Black king C4.

[FEN "8/8/8/8/2k5/8/1R6/K7 w - - 0 1"].

White plays **Rh2**.

##### 2.R3 — evade along the rank

Here the black king attacks the rook where it stands. Evade even if our king
protects it. The destination is the edge file farthest from the black king's
file, not merely any safe square along the rank.

**Example — 2.R3: evade even when our king protects the rook**

The rook is currently attacked and protected. Protection does not cancel the
Evade instruction.

Following **rank instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rh2**.

##### 2.R4 — check in king opposition along the file

The rank cage puts the rook's rank between the kings in opposition. The rook
checks by moving along its own file onto the black king's rank. On rank 1 or
rank 8, this is mate. The first example is an ordinary driving check; the
second is the same rule mating at the edge.

After a non-mating check, restart with 2.R1. 2.R1 and 2.R2 cannot apply,
because Black now stands on the rank next to the rook, so the half cage cannot be
tightened. Black's reply can attack an
unguarded rook, making 2.R3 necessary before 2.R6. For example, Kc1/Ra2 against
Kc3 permits Ra3+ Kb4, and 2.R3 plays Rh3.

**Example — 2.R4: check before the final edge**

The kings are in the required opposition with the rook's rank between them. The
first check is not yet mate; continue the instructions after Black replies.

Following **rank instructions**. White king D5, White rook A6, Black king D7.

[FEN "8/3k4/R7/3K4/8/8/8/8 w - - 0 1"].

White plays **Ra7+**.

**Example — 2.R4: the final check is mate**

Here the same checking instruction reaches the edge and ends the game. No
separate optional mate-in-one rule is needed.

Following **rank instructions**. White king D6, White rook A7, Black king D8.

[FEN "3k4/R7/3K4/8/8/8/8/8 w - - 0 1"].

White plays **Ra8#**.

##### 2.R6 — approach the rank-play target

Determine the target from the current black king position. It is on the rank
beside the rook's rank on our king's side, a knight's move from the black king.
The side is towards file h for a black king on files a–d, and towards file a for
one on files e–h. A king on the target rank approaches along that rank; a king
on the target file approaches along that file; otherwise it steps diagonally
towards the target. Determine the target again on the next turn, not once for
the whole game.

**Example — 2.R6: already on the target rank**

Our king is already on the target rank, so it approaches along that line.

Following **rank instructions**. White king B5, White rook A6, Black king C7.

[FEN "8/2k5/R7/1K6/8/8/8/8 w - - 0 1"].

White plays **Kc5**.

**Example — 2.R6: already on the target file**

Our king is already on the target file, so it approaches along that line.

Following **rank instructions**. White king D3, White rook A6, Black king C7.

[FEN "8/2k5/R7/8/8/3K4/8/8 w - - 0 1"].

White plays **Kd4**.

**Example — 2.R6: on neither target line**

Our king is on neither of the two lines through the target, so the first step is
diagonal towards it. Determine the target again after Black replies.

Following **rank instructions**. White king F3, White rook A6, Black king C7.

[FEN "8/2k5/R7/8/8/5K2/8/8 w - - 0 1"].

White plays **Ke4**.

**Example — 2.R6: the target on the other half of the board**

The black king is in the other half of the board, so the target is on the other
side of the black king. The approach rule itself is unchanged.

Following **rank instructions**. White king G5, White rook H6, Black king F7.

[FEN "8/5k2/7R/6K1/8/8/8/8 w - - 0 1"].

White plays **Kf5**.

##### 2.R7 — wait along the rank

When 2.R7 is reached, our king stands on the king approach square and the rook
makes a waiting move along its rank. The target places our king one file from
Black towards the centre. The edge file farthest from the black king's file is
therefore on that same side, so no comparison of our king's file with the rook's
file is needed. Go to that edge; if already there, step one square inward. The
second example illustrates the inward step, and the third shows crossing from
the opposite edge. See the [equivalence
check](../../decisions/krk-half-wait-edge-adoption.md).

**Example — 2.R7: wait on our king's side**

Our king is on the target. The a-file is farthest from Black, so the rook
moves there.

Following **rank instructions**. White king D1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/3K4 w - - 0 1"].

White plays **Ra2**.

**Example — 2.R7: already on the farthest square**

Our king is on the target and the rook is already at the farthest permitted end.
Its present square is not a move: use the next square in.

Following **rank instructions**. White king D1, White rook A2, Black king E3.

[FEN "8/8/8/8/8/4k3/R7/3K4 w - - 0 1"].

White plays **Rb2**.

**Example — 2.R7: wait using the whole rank**

The rook is on the opposite edge and crosses our king's file to reach
the edge farthest from Black.

Following **rank instructions**. White king D1, White rook H2, Black king E3.

[FEN "8/8/8/8/8/4k3/7R/3K4 w - - 0 1"].

White plays **Ra2**.

##### File Instructions

##### 2.F1 — tighten the file cage

Tighten as far as possible to a square Black does not attack.

**Example — 2.F1: tighten as far as possible**

The move takes the greatest available tightening, not just a one-square advance.
Such a large first tightening can occur in a starting position.

Following **file instructions**. White king A1, White rook B8, Black king F4.

[FEN "1R6/8/8/8/5k2/8/8/K7 w - - 0 1"].

White plays **Re8**.

**Example — 2.F1: an equally small other half cage is not a switch**

The other axis is not preferred merely because it can also make a small half
cage: only a strictly smaller result can qualify. Here both axes can reach the
same depth, so tighten the held half cage.

Following **file instructions**. White king A1, White rook B1, Black king G7.

[FEN "8/6k1/8/8/8/8/8/KR6 w - - 0 1"].

White plays **Rf1**.

##### 2.F2 — the file-tightening square is attacked

Read this only after 2.F1 has not supplied a move. The rook's one-square advance
would tighten the file cage, but the black king attacks the destination.
Instead, move the rook along its file to the edge rank farthest from the black
king's rank.

**Example — 2.F2: the tightening square is attacked**

The rook is not currently attacked, but its one-square tightening destination
is. The move relocates the rook to the farther end of its current file.

Following **file instructions**. White king A1, White rook B2, Black king D3.

[FEN "8/8/8/8/8/3k4/1R6/K7 w - - 0 1"].

White plays **Rb8**.

##### 2.F3 — evade along the file

The black king attacks the rook where it stands. Whether our king protects it
makes no difference: the rook goes along its file to the edge rank farthest from
the black king's rank.

**Example — 2.F3: evade even when our king protects the rook**

The rook is currently attacked and protected. Protection does not cancel the
Evade instruction.

Following **file instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rb8**.

##### 2.F4 — check in king opposition along the rank

The file cage puts the rook's file between the kings in opposition. The rook
checks by moving along its own rank onto the black king's file. On the a-file
or h-file, this is mate.

After a non-mating check, restart with 2.F1. 2.F1 and 2.F2 cannot apply,
because Black now stands on the file next to the rook, so the half cage cannot be
tightened. Black's reply can attack an
unguarded rook, making 2.F3 necessary before 2.F6. For example, Ka3/Rb1 against
Kc3 permits Rc1+ Kd2. Immediately approaching with Kb3 leaves Rc1 capturable;
the method instead evades with Rc8. See the
[continuation check](../../decisions/krk-half-target-and-continuations.md).

**Example — 2.F4: check before the final edge**

The kings are in the required opposition with the rook's file between them. The
first check is not yet mate; continue the instructions after Black replies.

Following **file instructions**. White king E4, White rook F1, Black king G4.

[FEN "8/8/8/8/4K1k1/8/8/5R2 w - - 0 1"].

White plays **Rg1+**.

**Example — 2.F4: the final check is mate**

Here the same checking instruction reaches the edge and ends the game. No
separate optional mate-in-one rule is needed.

Following **file instructions**. White king F4, White rook G1, Black king H4.

[FEN "8/8/8/8/5K1k/8/8/6R1 w - - 0 1"].

White plays **Rh1#**.

##### 2.F6 — approach the file-play target

Determine the target from the current black king position. It is on the file
beside the rook's file on our king's side, a knight's move from the black king.
The side is towards rank 8 for a black king on ranks 1–4, and towards rank 1 for
one on ranks 5–8. A king on the target file approaches along that file; a king
on the target rank approaches along that rank; otherwise it steps diagonally
towards the target. Determine it again after Black replies.

**Example — 2.F6: already on the target file**

Our king is already on the target file, so it approaches along that line.

Following **file instructions**. White king E2, White rook F1, Black king G3.

[FEN "8/8/8/8/8/6k1/4K3/5R2 w - - 0 1"].

White plays **Ke3**.

**Example — 2.F6: already on the target rank**

Our king is already on the target rank, so it approaches along that line.

Following **file instructions**. White king C4, White rook F1, Black king G3.

[FEN "8/8/8/8/2K5/6k1/8/5R2 w - - 0 1"].

White plays **Kd4**.

**Example — 2.F6: on neither target line**

Our king is on neither of the two lines through the target, so the first step is
diagonal towards it. Determine the target again after Black replies.

Following **file instructions**. White king C6, White rook F1, Black king G3.

[FEN "8/8/2K5/8/8/6k1/8/5R2 w - - 0 1"].

White plays **Kd5**.

**Example — 2.F6: the target on the other half of the board**

The black king is in the other half of the board, so the target is on the other
side of the black king. The approach rule itself is unchanged.

Following **file instructions**. White king E7, White rook F8, Black king G6.

[FEN "5R2/4K3/6k1/8/8/8/8/8 w - - 0 1"].

White plays **Ke6**.

##### 2.F7 — wait along the file

When 2.F7 is reached, our king stands on the king approach square. Move the rook
along its file to the edge rank farthest from the black king's rank; if already
there, step one square inward. As in rank play, the target geometry makes the
comparison with our king's rank unnecessary.

**Example — 2.F7: wait using the whole file**

The rook is on the opposite edge and crosses our king's rank to reach
the edge farthest from Black.

Following **file instructions**. White king A4, White rook B8, Black king C5.

[FEN "1R6/8/8/2k5/K7/8/8/8 w - - 0 1"].

White plays **Rb1**.

**Example — 2.F7: wait on our king's side**

Our king is on the target. Rank 1 is farthest from Black, so the rook
moves there.

Following **file instructions**. White king A4, White rook B2, Black king C5.

[FEN "8/8/8/2k5/K7/8/1R6/8 w - - 0 1"].

White plays **Rb1**.

**Example — 2.F7: already on the farthest square**

Our king is on the target and the rook is already at the farthest permitted end.
Its present square is not a move: use the next square in.

Following **file instructions**. White king A4, White rook B1, Black king C5.

[FEN "8/8/8/2k5/K7/8/8/1R6 w - - 0 1"].

White plays **Rb2**.

### Implementation and verification

The code follows the short instructions through one complete stateful method.
The chosen axis is remembered, and so is the current step of 0.1, 2.R5 or 2.F5.
Every permitted ordinary move is returned with its deciding rule and next axis.

The [1.0 adoption verification](../../decisions/krk-half-b0-adopted-2026-10-28.md)
identifies the evidence for the 0.6.0 core playing rules and the optional
extension separately. It pairs their complete play with the retained,
independently replayed 1.0 experiment, including every choice, Black reply,
successor and mating value. This is evidence reuse through complete pairing,
not a newly repeated chess search for that adoption. Rule 1.0 handled the
stalemate trap with one rook move; phase zero replaced it on 2026-11-12
([decision](../../decisions/krk-half-phase-zero-2026-11-12.md)).

The [verification methodology](../verification-methodology.md) explains the
half-board checks of held direction, direct 1.1 continuations, rule priority,
phase exits and repetition on both turns. The retained refined-core experiment
has a maximum of 37 White moves; 47 belongs to the 0.6.0 core. The unchanged
31-move bound belongs to the existing optional extension.
The means above average each legal start's longest permitted line; they are
not measurements of human play. Practical usability has not been tested.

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

The extension is optional; once included, 2.R0/2.F0 are checked first on
every phase-two turn. The examples below compare using it with omitting it.
A switch also has to tighten an existing half cage on the other axis: making the
smallest available half cage alone does not guarantee a reduction of that half cage.

**Example — 2.R0: optionally make a new file cage**

With the optional optimization included, play the switch.

Following **rank instructions**. White king E1, White rook A2, Black king G3.

[FEN "8/8/8/8/8/6k1/R7/4K3 w - - 0 1"].

White plays **Rf2**.

**Example — 2.R0: optionally tighten an existing file cage**

With the optional optimization included, play the switch.

Following **rank instructions**. White king A1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"].

White plays **Rc2**.

**Example — 2.R0: omit the optional optimization**

Without the optional optimization, the core method plays the king approach.

Following **rank instructions**. White king A1, White rook B2, Black king E3.

[FEN "8/8/8/8/8/4k3/1R6/K7 w - - 0 1"].

White plays **Kb1**.

**Example — 2.F0: optionally make a new rank cage**

With the optional optimization included, play the switch.

Following **file instructions**. White king A5, White rook B1, Black king C7.

[FEN "8/2k5/8/K7/8/8/8/1R6 w - - 0 1"].

White plays **Rb6**.

**Example — 2.F0: optionally tighten an existing rank cage**

With the optional optimization included, play the switch.

Following **file instructions**. White king A1, White rook B2, Black king C5.

[FEN "8/8/8/2k5/8/8/1R6/K7 w - - 0 1"].

White plays **Rb3**.

**Example — 2.F0: omit the optional optimization**

Without the optional optimization, the core method plays the king approach.

Following **file instructions**. White king A1, White rook B2, Black king C5.

[FEN "8/8/8/2k5/8/8/1R6/K7 w - - 0 1"].

White plays **Ka2**.
