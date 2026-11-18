# The KRK half-board method

We play White's king and rook against Black's king, with White to move
in any legal position.

The KRK half-board method gives concrete instructions for choosing White's
moves, including the mating manoeuvres. We assume that the halfmove clock
is zero in the starting position. Following the instructions leads to
checkmate within 50 White moves, whichever permitted moves White chooses
and however Black replies.

The instructions are written in detail to minimize ambiguity. Their length
gives little indication of how difficult the individual steps are to play.
In my informal judgment, the steps are generally straightforward for an
average club player. I have played through and tested the method myself;
broader testing with other players has not yet been conducted.

Text introduced by **Note** provides explanation outside the playing
instructions.

## Plan of play

This plan is an informal overview; the playing instructions follow under
Playing instructions.

1. Build a half cage.
2. Shrink it until mate.

## Definitions

### Distances and squares

**Opposition.** The kings share a rank or file with one square between them.

**Inward.** Away from the specified board edge or edges, towards the board's
interior.

### Half cages

**Rank cage.** When Black's king and our king are on opposite sides of the
rook's rank, we call the ranks on Black's king's side, including the rook's
rank, the rank cage.

**File cage.** When Black's king and our king are on opposite sides of the
rook's file, we call the files on Black's king's side, including the rook's
file, the file cage.

**Half cage.** A rank cage or a file cage.

**Depth.** The number of ranks in a rank cage or files in a file cage.
A smaller half cage has a smaller depth.

**Tightening.** Reducing the depth of a half cage.

### Edges

**King-free edge line.** One of the four outer lines - rank 1, rank 8, the
a-file or the h-file - with neither king standing on it. Each line includes
its two corner squares.

**Note:** A king elsewhere on the other edge line through a corner does not
affect whether the chosen line is king-free.

### King approach

**King approach square.** For rank play, this square is defined only when
Black's king is on a rank immediately next to the rook's rank. Locate it in
two steps.

1. Find the square on Black's king's file, on the rank immediately next to
   the rook's rank on the opposite side from Black's king.
2. The king approach square is the neighbouring square on that rank towards
   file h if Black's king is on files a-d, or towards file a if Black's king
   is on files e-h.

For file play, this square is defined only when Black's king is on a file
immediately next to the rook's file. Locate it in two steps.

1. Find the square on Black's king's rank, on the file immediately next to
   the rook's file on the opposite side from Black's king.
2. The king approach square is the neighbouring square on that file towards
   rank 8 if Black's king is on ranks 1-4, or towards rank 1 if Black's king
   is on ranks 5-8.

**Note:** The king approach square is a knight's move from Black's king.

**Moving our king towards a square.** Step towards it along the shared rank or
file. If neither is shared, step diagonally, reducing both coordinate
differences.

## How to follow the instructions

A **manoeuvre** is a sequence of numbered White moves, with a Black reply
between successive moves. Perform its steps in order before resuming the
rule checks as instructed.

Each rule and each manoeuvre step begins with a bold heading that describes
its purpose. The headings add no instruction.

Rule numbers identify the phase and the rule within it: **1.1** is the first
rule of phase one. **R** and **F**, where present, identify rank and file play.
**0.1** and **0.2** are the rules of phase zero.
The numbered steps in 0.1, 0.2, 2.R5 and 2.F5 are the moves of a manoeuvre
within their rule.

Start with the first phase. Enter it only if its entry condition holds;
otherwise proceed to the next phase. Whenever you proceed to a phase,
including when a rule tells you to do so, check its entry condition. If it
does not hold, proceed to the next phase and apply the same check.

**Note:** Phases go forward only. Once you leave or skip a phase, the
instructions never lead you back to it.

When an instruction refers you to a rule, resume checking at the rule you
are referred to, without rechecking the phase's entry condition. This applies
both within the current phase and when a rule in the current phase refers
you to a rule in a later phase. From there, check the rules in order and use
the first one that supplies a candidate.

On entering a phase, check its rules in order and use the first one that
supplies a candidate. If it supplies several candidates, any may be chosen.

The instructions guarantee that a rule whose condition holds supplies at
least one move. They also guarantee that, whenever you enter a phase or
resume checking at the rule you are referred to, one pass through the
applicable rules supplies a move.

An instruction marked (*) allows exactly one move when it applies. This
applies to positions reached by following the method and adds no check
for the player.

**Exit state** describes the position in which a phase is left: after Black's
reply to the phase's last White move, or immediately after that White move if
it delivers the phase's prescribed checkmate. A phase that can end the game
says so in its exit state. It adds no check for the player.

## Playing instructions

### Phase zero: stalemate prevention

**Enter if:** Black's king is in a corner, the kings are in opposition, and
either the kings share a file and the rook stands on the neighbouring file,
or the kings share a rank and the rook stands on the neighbouring rank.

**Exit state:** checkmate.
- **0.1 Stalemate prevention - sharing a file.** If the kings share a file,
  perform this three-move manoeuvre:

  1. **Prepare rook waiting move.** Move the rook along its rank one square further
     from the kings' file. *
  2. **Rook waiting move.** After Black's reply, move the rook one square along its
     file farther from Black's king's rank. If that would leave the board,
     move it one square the other way instead. *
  3. **Rank mate.** After Black's reply, move the rook along its file onto
     Black's king's rank: mate. *
- **0.2 Stalemate prevention - sharing a rank.** Perform
  this three-move manoeuvre:

  1. **Prepare rook waiting move.** Move the rook along its file one square further
     from the kings' rank. *
  2. **Rook waiting move.** After Black's reply, move the rook one square along its
     rank farther from Black's king's file. If that would leave the board,
     move it one square the other way instead. *
  3. **File mate.** After Black's reply, move the rook along its rank onto
     Black's king's file: mate. *

### Phase one: build a half cage

**Enter if:** there is no half cage.

**Exit state:** a half cage.
- **1.1 Half cage now.** If the rook can make a half cage by moving to a square that
  Black's king does not attack or that our king guards, make the smallest
  rank cage or the smallest file cage such a move can make. If both can be
  made, either may be chosen, even when their depths differ - Then after any
  Black move, proceed to phase two.
- **1.2 Reach a king-free edge line.** If the rook is not on a king-free edge
  line and can move to a king-free edge line where Black's king does not
  attack it, move it to any such square, including a corner - Then after any
  Black move, continue with 1.1.
- **1.3 Go to a corner.** If the rook is not in a corner, move it to a corner
  where Black's king does not attack it - Then after any Black move,
  continue with 1.1.
- **1.4 Go to another corner.** Move the rook to another corner where Black's
  king does not attack it - Then after any Black move, continue with 1.1.

### Phase two: shrink the half cage and mate

**Enter if:** there is a half cage.

**Exit state:** checkmate.

#### Select rank or file

Before your first move in this phase, select the playing direction:

- If only a rank cage exists, the playing direction is rank play.
- Otherwise, if only a file cage exists, it is file play.
- Otherwise, both half cages exist: choose either direction.

Keep the chosen playing direction for the rest of the game. Continue
immediately with the corresponding rank or file instructions below and
make a move.

#### Rank Instructions
- **2.R1 Tighten the rank cage.** * If you can tighten the rank cage by moving
  the rook to a square Black's king does not attack, tighten as much as
  possible - Then after any Black move, continue with 2.R1.
- **2.R2 Tightening square attacked.** * If moving the rook one square along
  its file towards Black's king would tighten the rank cage, but Black's king attacks that square,
  move the rook along its rank to the edge file farthest from Black's
  king's file - Then after any Black move, continue with 2.R1.
- **2.R3 Evade rook.** *  If Black's king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook along its rank to the
  edge file farthest from Black's king's file - Then after any Black move,
  continue with 2.R1.
- **2.R4 Check in king opposition.** * If the kings stand in opposition, move
  the rook along its file onto Black's king's rank to check. A check on rank
  1 or rank 8 is mate. If the check is on another rank, then after any Black
  move, continue with 2.R1.
- **2.R5 Check with mate trap.** * If the rank cage has depth greater than two,
  Black's king is two ranks from our king with the rook on the rank between
  them, and either our king is on file c with Black's king on file a or b, or our
  king is on file f with Black's king on file g or h, move the rook along its file
  onto Black's king's rank to check - Then after Black's reply, if we still have a rank
  cage, continue with 2.R1. Otherwise continue with this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook along its rank to the edge file farthest
     from Black's king's file. If it is already on that file, move it one
     square inward instead. *
  2. **File mate.** After Black's reply, move the rook along its rank onto
     Black's king's file: mate. *
- **2.R6 King approach.** * Determine the king approach square anew from
  Black's king's current position. If our king is not on it, move it towards that
  square - Then after any Black move, continue with 2.R1.
- **2.R7 Rook waiting move.** * Move the rook along its rank to the edge file farthest from
  Black's king's file. If it is already on that file, move it one square
  inward instead - Then after any Black move, continue with 2.R1.

#### File Instructions
- **2.F1 Tighten the file cage.** * If you can tighten the file cage by moving
  the rook to a square Black's king does not attack, tighten as much as
  possible - Then after any Black move, continue with 2.F1.
- **2.F2 Tightening square attacked.** * If moving the rook one square along
  its rank towards Black's king would tighten the file cage, but Black's king attacks that square,
  move the rook along its file to the edge rank farthest from Black's
  king's rank - Then after any Black move, continue with 2.F1.
- **2.F3 Evade rook.** *  If Black's king attacks the rook (it does not matter
  whether our own king guards it or not), move the rook along its file to the
  edge rank farthest from Black's king's rank - Then after any Black move,
  continue with 2.F1.
- **2.F4 Check in king opposition.** * If the kings stand in opposition, move
  the rook along its rank onto Black's king's file to check. A check on the
  a-file or h-file is mate. If the check is on another file, then after any
  Black move, continue with 2.F1.
- **2.F5 Check with mate trap.** * If the file cage has depth greater than two,
  Black's king is two files from our king with the rook on the file between
  them, and either our king is on rank 3 with Black's king on rank 1 or 2, or our
  king is on rank 6 with Black's king on rank 7 or 8, move the rook along its rank
  onto Black's king's file to check - Then after Black's reply, if we still have a file
  cage, continue with 2.F1. Otherwise continue with this two-move manoeuvre:

  1. **Rook waiting move.** Move the rook along its file to the edge rank farthest
     from Black's king's rank. If it is already on that rank, move it one
     square inward instead. *
  2. **Rank mate.** After Black's reply, move the rook along its file onto
     Black's king's rank: mate. *
- **2.F6 King approach.** * Determine the king approach square anew from
  Black's king's current position. If our king is not on it, move it towards that
  square - Then after any Black move, continue with 2.F1.
- **2.F7 Rook waiting move.** * Move the rook along its file to the edge rank farthest from
  Black's king's rank. If it is already on that rank, move it one square
  inward instead - Then after any Black move, continue with 2.F1.

## Explanations

These explanations add no playing rule. The [illustrated
companion](illustrated/krk-half-board.md) introduces the visual plan and
follows complete rank- and file-play games. The definitions and instructions
above remain authoritative. The companion shows both replies to Check with
mate trap in rank and file play.

### Why the method works

This section explains the playing instructions. It adds no rule or safety test
that the player must remember.

For example, with the rook on rank 7 and Black's king on rank 8, the rank
cage has depth two. With the rook on file b and Black's king on file a,
the file cage has depth two. The rook's own rank or file is included.

### Phase zero: stalemate prevention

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

### Phase one: build a half cage

1.2–1.4 name 1.1 as their continuation. Resume there without rechecking
phase one's entry condition. 1.1's successful construction then proceeds to
phase two after Black's reply.

When a safe half cage-making move exists, 1.1 makes a half cage immediately.
Otherwise, 1.2 places the rook on a king-free edge line and 1.3 uses a corner to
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

### Phase two: shrink the half cage and mate

#### Select rank or file

Choose from the half cages that exist at the beginning of White's turn. 1.1 does
not commit you to a playing direction: make this choice after 1.1 and Black's reply.
Choose rank play when only a rank cage exists, file play when only a file
cage exists, or either direction when both exist, even if one half cage can
still be tightened. If a half cage already exists at startup, make this choice
before the first move in phase two. Selection consumes no move.

Once chosen, the direction stays fixed.

#### Shrinking and mating

The rook's rank in rank play, or its file in file play, separates the kings.
The rook controls that rank or file, while our king stays on the other side.
Tightening moves this boundary towards Black's king. Moving the rook along
its rank in rank play, or its file in file play, leaves the boundary unchanged.

When the kings reach the stated opposition, the rook checks. Our king prevents
Black's king from coming towards it, and the rook prevents Black's king from
staying on the checked line. Black's king must retreat towards the edge. At
the final edge, that check is mate.

The new 2.R5/2.F5 check applies only while the active half cage has depth greater than two. For example, with Kc3/Rh4 against Ka5, Rh5+ either forces Black's king onto
rank 6, shrinking the rank cage from depth five to four, or allows ...Ka4.
In the latter case, keep our king on c3: Rg5 forces ...Ka3, then Ra5 is mate.
During this refusal finish there is temporarily no rank cage. Complete the
two-move manoeuvre directly instead of applying ordinary half-cage rules. The file
instructions give the corresponding finish after exchanging ranks and files.

With a depth-two half cage, use the existing approach, wait and edge-check finish.
The new check is not applied there. The current core, measured on 2026-11-16
with the prescribed phase-zero waiting move, has a maximum of 37 White moves; see
[Measurements and source status](#measurements-and-source-status) below and
the [approved-refinements record](../../decisions/approved-method-refinements-2026-11-16.md).
As dated history: the edge-push experiment of 2026-11-01 first measured that
maximum, compared with the 0.6.0 core's 47; see the
[retained measurements](../../decisions/krk-half-edge-push-2026-11-01.md).
No independent review of this revised text is claimed.

The approach and waiting rules prepare that opposition without our king
crossing the rook's rank in rank play, or its file in file play. Black's
replies determine whether the next useful move is tightening, evading,
approaching, waiting or checking. Except during the explicit refusal finish,
the half cage is retained. The verified edge-push experiment confirms
termination for the refined core; this explanatory outline is not being
presented as a separate formal proof.

#### The rook cannot be captured

A guarded rook may stand on a square attacked by Black.

This condition applies after our move. Black may attack an unguarded rook
with its reply; the geometric half cage still exists, and the evade rule handles
the attack. Safety is not part of the half cage definition.

The individual rules also supply safety through the moves they prescribe:

- 1.2, 1.3 and tightening in the chosen playing direction explicitly use squares Black's king does
  not attack.
- 1.1 may use an attacked square when our king guards it.
- 2.R2/2.F2 and 2.R3/2.F3 take the rook to the specified far end. In the positions
  where these rules apply, that move is reachable and safe.
- The prescribed checking and waiting moves are safe in their applicable
  positions.
- The king-approach rule is reached only after any attack on the rook has
  already been handled. Its prescribed step does not expose the rook to capture.

Thus a player need not add a general “keep the rook guarded” test. The rook is
often unguarded, which is harmless when Black's king cannot capture it.
The all-choices audit includes every legal Black reply, not merely replies that
leave the rook alone.

#### Choosing a playing direction is part of playing the method

Only half cages that already exist are available for the initial choice of playing direction. A
half cage that could be made on the next move is not an existing half cage.

1.1 does not fix the later playing direction: after Black replies, choose from the half cages then
present. Once chosen, the playing direction is remembered. A second half cage appearing does not
by itself change the instructions being followed.

A variant in which the rook may also switch between rank play and file play
during phase two was measured and is not part of these instructions. It adds
two rules that are checked first on every phase-two turn, and the direction
no longer stays fixed. See Measurements and source status below.

#### The king stays outside the half cage as a consequence

2.R6/2.F6 describe the move towards the target. Following those instructions keeps
our king off the rook's rank in rank play, or its file in file play, and on
its original side. This is a consequence, not a
separate restriction to be carried in the player's memory. When 2.R7/2.F7 is
reached, our king is already on the target; otherwise the preceding approach
instruction would have supplied its move.

### Measurements and source status

The current core, measured on 2026-11-16, mates from all
**175,168** legal starting positions, with a longest line of **37 White
moves** and mean longest line **18.143610705**; see the
[approved-refinements verification](../../decisions/approved-method-refinements-2026-11-16.md).
The prescribed waiting move retains the previous phase-zero bounds. Phase zero changes the play in
56 starting positions; each of them is mated in three White moves, where the
earlier rules needed up to 11. The earlier core, with rule 1.0 in place of
phase zero, had the same maximum and mean **18.146076909**; its source
identity and complete evidence are in the
[edge-push record](../../decisions/krk-half-edge-push-2026-11-01.md).

The rank/file switching variant was an optional optimization of these
instructions until 2026-11-12, when it was dropped from them. It skips
2.R5/2.F5; with phase zero its maximum is **31** and its mean
**16.770574534**. The
[switching comparison](../../decisions/krk-half-switching-comparison.md)
gives the figures side by side. Release 0.6.0 retains the former
47-move core. These are longest-line bounds under every permitted White choice
and legal Black reply, not average game lengths or human-usability results.

### The rules in detail, with examples

The examples below do not add playing rules. Each gives the playing direction already
being followed where relevant, the three pieces and their squares, the FEN,
and **every White move the method permits in that position**, in SAN.
Alternatives are choices for the current turn, not a sequence. 0.1, 0.2, 2.R5
and 2.F5 show the first move of their rule.

The move lists are generated from the current program with the stated playing direction
remembered, and a test compares them with this section.

The rank and file cases are written out separately below so the reader need not
mentally rotate a position to follow the explanation.

### Phase zero: stalemate prevention

#### 0.1 and 0.2 — stalemate prevention

0.2, the kings share a rank: with Kc1/Rf2 against Ka1, the first move of the
manoeuvre plays Rf3. After the forced ...Ka2, the second move takes the rook
one square along the third rank farther from Black's king's file, to g3.
After the forced ...Ka1, the third move plays Ra3 mate.

0.1, the kings share a file: with Ka3/Rb5 against Ka1, Rb2 would stalemate.
The first move of the manoeuvre plays Rc5. After the forced ...Kb1, the second
move takes the rook one square along the c-file farther from Black's king's
rank, to c6. After the forced ...Ka1, the third move plays Rc1 mate.

**Example — 0.2: stalemate prevention with kings sharing a rank**

Step 1 moves the rook along its file, one square further from the kings' rank.

White king C1, White rook F2, Black king A1.

[FEN "8/8/8/8/8/8/5R2/k1K5 w - - 0 1"].

White plays **Rf3**.

**Example — 0.1: stalemate prevention with kings sharing a file**

Step 1 moves the rook along its rank, one square further from the kings' file.

White king A3, White rook B6, Black king A1.

[FEN "8/8/1R6/8/8/K7/8/k7 w - - 0 1"].

White plays **Rc6**.

### Phase one: build a half cage

#### 1.1 — make a half cage

Find the smallest available rank cage and the smallest available file cage,
using squares on which the rook cannot be captured. If both are available,
either may be chosen: 1.1 does not require
choosing the smaller of the two half cages. After Black replies, choose your playing
direction from the half cages that then exist.

1.1 describes what the eligible rook moves can make. It does not classify half
cages already on the board: 1.1 starts without a half cage. One rook move
changes only its rank or its file, so it cannot create both half cages from
that start, and at most one move makes the smallest half cage in each
direction. Both half cages can nevertheless exist in a position, including
after Black's reply; phase two then permits either playing direction.

**Example — 1.1: choose the smallest rank cage**

This starting position offers a smallest half cage in each playing direction. Rd5 makes the
rank cage; Rb1 makes the file cage. Both are permitted.

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — 1.1: choose the smallest file cage**

In the same position, Rb1 makes the file cage and Rd5 makes the rank cage. 1.1
does not require comparing the two depths to choose the playing direction with the smaller half cage.

White king C4, White rook D1, Black king A6.

[FEN "8/8/k7/8/2K5/8/8/3R4 w - - 0 1"].

White may play **Rb1** or **Rd5**.

**Example — 1.1: an attacked but guarded half cage square**

The rook arrives on a square attacked by Black's king, but our king guards
it. 1.1 permits this because the rook cannot be captured.

White king B1, White rook H1, Black king D2.

[FEN "8/8/8/8/8/8/3k4/1K5R w - - 0 1"].

White plays **Rc1**.

#### 1.2 — reach a king-free edge line

1.2 is reached when the rook cannot make a half cage now. A king-free edge line has
neither king on it. It need not be empty of the rook. Choose among the reachable
squares on such lines where Black's king does not attack the rook.

**Example — 1.2: reach a king-free edge line**

Neither a half cage nor a half cage-making move is available. The rook is not
yet on a king-free edge line. All permitted choices are listed below.

White king C1, White rook B3, Black king E2.

[FEN "8/8/8/8/8/1R6/4k3/2K5 w - - 0 1"].

White may play **Ra3**, **Rb8**, or **Rh3**.

#### 1.3 — go to a corner

This is still preparation: the rook cannot make a half cage now, and it already
stands on a king-free edge line, but not in a corner.

**Example — 1.3: from a king-free edge line to a corner**

The rook already stands on a king-free edge line, but it cannot make a half cage.
Choose a reachable corner where Black's king does not attack the rook.

White king D3, White rook D1, Black king C8.

[FEN "2k5/8/8/8/8/3K4/8/3R4 w - - 0 1"].

White may play **Ra1** or **Rh1**.

#### 1.4 — go to another corner

The rook cannot make a half cage and already stands in a corner. Being in a corner
is not permission to stay there: the rook moves to another corner.

**Example — 1.4: the rook is already on a corner**

Already being on a corner does not mean waiting in place: the rook moves to
another permitted corner.

White king E1, White rook H1, Black king C1.

[FEN "8/8/8/8/8/8/8/2k1K2R w - - 0 1"].

White plays **Rh8**.

### Phase two: shrink the half cage and mate

#### Select rank or file

The 1.1 rank cage and file cage examples above start from the same
position.
After Rd5 and Black's reply, only the rank cage exists, so choose rank
play. After Rb1 and Black's reply, only the file cage exists, so choose
file play. Neither selection adds a move to the game.

With Ka1/Rb2 against Ke3, both half cages exist at startup. The selection
subsection allows either direction.

#### Shrinking and mating

#### Rank Instructions

#### 2.R1 — tighten the rank cage

Tighten as much as possible to a square Black's king does not attack.

**Example — 2.R1: tighten as much as possible**

The move takes the greatest available tightening, not just a one-square advance.
Such a large first tightening can occur in a starting position.

Following **rank instructions**. White king A1, White rook H2, Black king D6.

[FEN "8/8/3k4/8/8/8/7R/K7 w - - 0 1"].

White plays **Rh5**.

#### 2.R2 — the rank-tightening square is attacked

Read this when 2.R1 cannot tighten. The
rook's one-square advance would tighten the rank cage, but Black's king
attacks the destination. Instead, move the rook along its rank to the edge
file farthest from Black's king's file.

**Example — 2.R2: the tightening square is attacked**

The rook is not currently attacked, but its one-square tightening destination
is. The move relocates the rook to the farther end of its current rank.

Following **rank instructions**. White king A1, White rook B2, Black king C4.

[FEN "8/8/8/8/2k5/8/1R6/K7 w - - 0 1"].

White plays **Rh2**.

#### 2.R3 — evade along the rank

Here Black's king attacks the rook where it stands. Evade even if our king
guards it. The destination is the edge file farthest from Black's king's
file, not merely any safe square along the rank.

**Example — 2.R3: evade even when our king guards the rook**

The rook is currently attacked and guarded. Being guarded does not cancel the
Evade instruction.

Following **rank instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rh2**.

#### 2.R4 — check in king opposition along the file

The rank cage puts the rook's rank between the kings in opposition. The rook
checks by moving along its own file onto Black's king's rank. On rank 1 or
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

#### 2.R5 — check with mate trap

2.R5 applies when the rank cage has depth greater than two, Black's king is
two ranks from our king with the rook's rank between them, and our king is on
file c with Black's king on file a or b, or on file f with Black's king on file g or h. The
rook checks on Black's king's rank.

With Kc3/Rh4 against Ka5, 2.R5 plays Rh5+. If Black retreats to rank 6, the
rank cage has shrunk from depth five to four; resume with 2.R1. If Black
steps to a4, on our king's side of the rook's rank, there is no rank cage for
the moment and the two-move manoeuvre follows. The rook is already on file h,
the edge file farthest from Black's king's file, so it moves one square inward: Rg5.
After the forced ...Ka3, Ra5 is mate. Our king on c3 covers b2, b3 and b4, so
Black's king is held on the a-file.

**Example — 2.R5: check with mate trap**

The rank cage has depth five. Black's king is two ranks from ours with the
rook's rank between them, and our king is on file c with Black's king on file a.

Following **rank instructions**. White king C3, White rook H4, Black king A5.

[FEN "8/8/8/k7/7R/2K5/8/8 w - - 0 1"].

White plays **Rh5+**.

#### 2.R6 — approach the rank-play target

Determine the target from Black's king's current position. It is on the rank
beside the rook's rank on our king's side, a knight's move from Black's king.
The side is towards file h when Black's king is on files a–d, and towards file a
when it is on files e–h. A king on the target rank approaches along that rank; a king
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

Black's king is in the other half of the board, so the target is on the other
side of Black's king. The approach rule itself is unchanged.

Following **rank instructions**. White king G5, White rook H6, Black king F7.

[FEN "8/5k2/7R/6K1/8/8/8/8 w - - 0 1"].

White plays **Kf5**.

#### 2.R7 — wait along the rank

When 2.R7 is reached, our king stands on the king approach square and the rook
makes a waiting move along its rank. The target places our king one file from
Black towards the centre. The edge file farthest from Black's king's file is
therefore on that same side, so no comparison of our king's file with the rook's
file is needed. Go to that edge; if already there, step one square inward. The
second example illustrates the inward step, and the third shows crossing from
the opposite edge. See the [equivalence
check](../../decisions/krk-half-wait-edge-adoption.md).

**Example — 2.R7: wait on our king's side**

Our king is on the target. The a-file is farthest from Black's king, so the rook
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
the edge farthest from Black's king.

Following **rank instructions**. White king D1, White rook H2, Black king E3.

[FEN "8/8/8/8/8/4k3/7R/3K4 w - - 0 1"].

White plays **Ra2**.

#### File Instructions

#### 2.F1 — tighten the file cage

Tighten as much as possible to a square Black's king does not attack.

**Example — 2.F1: tighten as much as possible**

The move takes the greatest available tightening, not just a one-square advance.
Such a large first tightening can occur in a starting position.

Following **file instructions**. White king A1, White rook B8, Black king F4.

[FEN "1R6/8/8/8/5k2/8/8/K7 w - - 0 1"].

White plays **Re8**.

#### 2.F2 — the file-tightening square is attacked

Read this only after 2.F1 has not supplied a move. The rook's one-square advance
would tighten the file cage, but Black's king attacks the destination.
Instead, move the rook along its file to the edge rank farthest from Black's
king's rank.

**Example — 2.F2: the tightening square is attacked**

The rook is not currently attacked, but its one-square tightening destination
is. The move relocates the rook to the farther end of its current file.

Following **file instructions**. White king A1, White rook B2, Black king D3.

[FEN "8/8/8/8/8/3k4/1R6/K7 w - - 0 1"].

White plays **Rb8**.

#### 2.F3 — evade along the file

Black's king attacks the rook where it stands. Whether our king guards it
makes no difference: the rook goes along its file to the edge rank farthest from
Black's king's rank.

**Example — 2.F3: evade even when our king guards the rook**

The rook is currently attacked and guarded. Being guarded does not cancel the
Evade instruction.

Following **file instructions**. White king A1, White rook B2, Black king C3.

[FEN "8/8/8/8/8/2k5/1R6/K7 w - - 0 1"].

White plays **Rb8**.

#### 2.F4 — check in king opposition along the rank

The file cage puts the rook's file between the kings in opposition. The rook
checks by moving along its own rank onto Black's king's file. On the a-file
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

#### 2.F5 — check with mate trap

2.F5 applies when the file cage has depth greater than two, Black's king is
two files from our king with the rook's file between them, and our king is on
rank 3 with Black's king on rank 1 or 2, or on rank 6 with Black's king on rank 7 or 8. The
rook checks on Black's king's file.

With Kc3/Rd8 against Ke1, 2.F5 plays Re8+. If Black retreats to file f, the
file cage has shrunk from depth five to four; resume with 2.F1. If Black
steps to d1, on our king's side of the rook's file, there is no file cage for
the moment and the two-move manoeuvre follows. The rook is already on rank 8,
the edge rank farthest from Black's king's rank, so it moves one square inward: Re7.
After the forced ...Kc1, Re1 is mate. Our king on c3 covers b2, c2 and d2, so
Black's king is held on rank 1.

**Example — 2.F5: check with mate trap**

The file cage has depth five. Black's king is two files from ours with the
rook's file between them, and our king is on rank 3 with Black's king on rank 1.

Following **file instructions**. White king C3, White rook D8, Black king E1.

[FEN "3R4/8/8/8/8/2K5/8/4k3 w - - 0 1"].

White plays **Re8+**.

#### 2.F6 — approach the file-play target

Determine the target from Black's king's current position. It is on the file
beside the rook's file on our king's side, a knight's move from Black's king.
The side is towards rank 8 when Black's king is on ranks 1–4, and towards rank 1
when it is on ranks 5–8. A king on the target file approaches along that file; a king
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

Black's king is in the other half of the board, so the target is on the other
side of Black's king. The approach rule itself is unchanged.

Following **file instructions**. White king E7, White rook F8, Black king G6.

[FEN "5R2/4K3/6k1/8/8/8/8/8 w - - 0 1"].

White plays **Ke6**.

#### 2.F7 — wait along the file

When 2.F7 is reached, our king stands on the king approach square. Move the rook
along its file to the edge rank farthest from Black's king's rank; if already
there, step one square inward. As in rank play, the target geometry makes the
comparison with our king's rank unnecessary.

**Example — 2.F7: wait using the whole file**

The rook is on the opposite edge and crosses our king's rank to reach
the edge farthest from Black's king.

Following **file instructions**. White king A4, White rook B8, Black king C5.

[FEN "1R6/8/8/2k5/K7/8/8/8 w - - 0 1"].

White plays **Rb1**.

**Example — 2.F7: wait on our king's side**

Our king is on the target. Rank 1 is farthest from Black's king, so the rook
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
The chosen playing direction is remembered, and so is the current move of the 0.1, 0.2,
2.R5 or 2.F5 manoeuvre.
Every permitted ordinary move is returned with its deciding rule and next playing direction.

The [1.0 adoption
verification](../../decisions/krk-half-b0-adopted-2026-10-28.md) identifies
the evidence for the 0.6.0 core playing rules and the former optional
rank/file switching rules separately. It pairs their complete play with the
retained, independently replayed 1.0 experiment, including every choice, Black
reply, successor and mating value. This is evidence reuse through complete
pairing, not a newly repeated chess search for that adoption. Rule 1.0 handled
the corner stalemate shape with one rook move; phase zero replaced it on 2026-11-12
([decision](../../decisions/krk-half-phase-zero-2026-11-12.md)).

The [verification methodology](../verification-methodology.md) explains the
half-board checks of held direction, direct 1.1 continuations, rule priority,
phase exits and repetition on both turns. The retained refined-core experiment
has a maximum of 37 White moves; 47 belongs to the 0.6.0 core. The unchanged
31-move bound belongs to the rank/file switching variant, which is not part
of these instructions.
The means above average each legal start's longest permitted line; they are
not measurements of human play.

When execution is authorised:

```text
cargo test --all-targets
cargo build --release --bins
./target/release/krk_daniel --half audit
python tools/krk_validate.py --half --graph
python tools/krk_pgn.py --half-board-examples
```

The example generator queries the current permitted moves with the held playing direction
carried from turn to turn. Its lines use illustrative legal Black replies.
The measurement separately checks every permitted continuation and counts
the longest line.
