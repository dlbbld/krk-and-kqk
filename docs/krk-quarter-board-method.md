# The quarter-board method

The method stated as instructions.  Everything needed to produce a move from any
position is here: the check before the first move, and then the phases and rules in
order.

**WHERE IT STANDS** (rebuild in progress):

    174,183 of 175,168 positions mate — 99.4377%    mean 21.442 White moves    worst 33

The 985 that fail all fail the same way: **a line stalemates**.  Nothing loses the
rook, nothing loops, and no position is left without a move.

There are **no constraints applying to every move of every rule**.  Whatever a rule
needs — the rook protected, the rook not given away, our king off a line — that rule
says so itself.

## The check before the first move

Run this ONCE, before the first move, and then forget it.  It is not consulted again,
and it is not a rule of the method.

**The shape**, for the a1 corner and read in all four by symmetry:

    black king a1  ->  our king a3, b3, c3, c2 or c1
    black king b1  ->  our king b3 or c3
    black king a2  ->  our king c2 or c3

with the rook anywhere and the position legal.  **Then play the mate, which is never
more than three moves.**  1,824 positions: 952 mate in one, 684 in two, 188 in three.

Giving b1 and a2 all five of our king's squares breaks the bound — 40 of those need
five or seven — so the narrowing is what the three-move guarantee rests on.

## The cage

Both of the rook's lines cut the board into four rectangles; the **cage** is the one
holding the black king, and its **size** is its square count.  It is not a cage if the
black king stands on the rook's file or rank, if our own king is inside the rectangle,
or if our own king stands on a rook line between the rook and the black king.

## F — Finish: the rook target square is reached

**The shape.**  The rook on **c2**, the black king shut into **a1 and b1**, all four
corners by symmetry.

1. **Our king walks to b3**, always keeping the rook defended and never stepping onto
   the line the black king is shut onto.
2. **Our king on b3, black king on a1 — Rc1 mate.**
3. **Our king on b3, black king on b1 — Rc3.**  The black king must go to a1, and Rc1
   mates.

## P — Push the black king along the line

**Entered once the cage is one line**: the black king on a single rank or file with the
rook on the line beside it.  Stated with that line as the first rank, the rook on the
second, the cage running to the right.

1. **If the cage is one square, the rook backs off one file** so it is two.
2. **The rook shrinks the cage if it can, staying protected** — along its own rank
   towards the black king, onto a square our king stands next to, **at most to the file
   two from the far edge**.  One further leaves a single square, and that is stalemate.
3. **Otherwise our king marches** to the rook's diagonal square beyond the cage line
   towards the black king — c3 for a rook on b2 — **always protecting the rook and never
   stepping onto the cage line**.

## The two phases before that: connect, then cage

**Connect.**  If our king and rook are not standing next to each other, connect them,
and where there is a choice connect so that the cage comes with it.

**The cage.**  Once connected: it may be there already; otherwise the rook makes it in
one move; otherwise our king makes it.  **Connected stays connected** — the rook's
cage-making move lands beside our king, our king's cage-making step lands beside the
rook.

The cage takes at most **4** White moves to create.

## The rules, in the order they are played

Take the first rule that applies and can be executed, play one White move, and after
each Black move start again from the first.  The counts are what DECIDED a position and
sum to 175,168.

### 2 — Setup: the protected square — 80,568

While the rook is not next to our own king, move the ROOK in one move to a square our
king protects, making the **smallest cage**.  Among squares that cage equally, any.

Our king a1, rook c1, the black king d2 — **Rb1**.

### 2p — Setup: the preparation move — 73,012

When no protected square is one rook move away, take two: **a file move then a rank
move, or a rank move then a file move, where the first destination square is not
attacked by the black king.**  Every square our king stands next to is a target, and
every preparation move meeting that condition is allowed.

Our king a1, rook c3, the black king d1 — **Rb3**.

### 3 — Cage creation — 5,980

No cage, and the rook can reach a square our king protects that makes one.  Do it.

Our king b1, rook a1, the black king c3 — **Ra2**.

### 3k — Cage creation by a king move — 720

No cage, the rook cannot make one in a single move beside our king, and a step by our
KING gives one.  Our king must land **beside the rook**.  Smallest cage first.

Our king b2, rook b1, the black king a4 — **Kc2**.

### 3o — No cage either way: the rook steps one square orthogonal — 600

Our king and rook connected, no cage, and neither can make one.  The rook goes **one
square perpendicular to the line it shares with our king**.  In all 600 such positions
the two stand on one rank or file and the move exists, and it keeps the rook protected.

Rook a1, our king b1, the black king d1 — **Ra2**.

### 4 — Shrink — 8,232

The rook moves to a square our own king stands next to, making the cage strictly
smaller.  Any such move.

Our king a1, rook b1, the black king a3 — **Rb2**.

### 6 — Confinement: come orthogonal — 0

Once the black king is confined to a single rank or file, our king comes orthogonal to
that line, to the square directly opposite the black king one line beyond the rook,
walking by Manhattan distance.  **Decides nothing now** — P took it over.

### 7 — Close in — 3,056

Our king moves nearer the black king by Manhattan distance, and **never by a step that
hands the rook over**.  It is played if it strictly reduces the Chebyshev distance.

Our king a1, rook b1, the black king c2 — **Ka2**.

### 9 — Waiting move — 0

The rook passes, only when some safe rook move leaves the black king no reply that
escapes mate next move.  **Decides nothing now.**

## What is still open

1. **985 stalemates.**  The only failure left.
2. **The king manoeuvre that makes a shrink possible is not stated.**  It steps onto
   the rook's own line, and the rook cannot force a shrink without it; Close in produces
   it as a side effect of walking nearer, which is not the same as saying it.  Where our
   king stands on one of the rook's two wall-side neighbours a protected shrink is
   available in 1,176 of 1,176 positions — so the manoeuvre is sound and wants writing
   out as an opposition rule.
3. **Rules 6 and 9 decide nothing** and can go.
