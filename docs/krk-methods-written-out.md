# The rook mate, written out

Both methods stated as instructions rather than code.  Everything needed to
produce a move from any position is here: the rules in order, the constraints
that apply to every move, and the tie-break that settles what the rules leave
equal.

Current as of 2026-08-29, except Method 2's rule 0 (mate in one), added
2026-09-06.

## The cage — the one definition both methods rest on

The rook's file and its rank cut the board into quarters.  The **cage** is the
rectangle containing the black king, bounded by those two lines.

It is **not** a cage if any of these hold:

- the black king stands on the rook's own file or rank — nothing is cut off;
- **our king is inside the rectangle** — it is not a cage if we are in it;
- **our king stands on one of the two walls** — it blocks the rook's line, so
  the wall is open beyond that square and the black king walks out.

## Method 1 — the quarter method

Mates from all 175,168 positions.  Average 21.006 moves, longest 32.

### Constraints on every move, before any rule applies

- **The rook may never be capturable.**  It may not end on a square the black
  king attacks, unless our own king defends it.
- **Never stalemate.**  Discard any move leaving the black king with no legal
  reply.
- **Every king move ends next to the rook.**  Our king does not leave the
  rook's side.
- **Our king never steps into the cage.**  When closing in, a destination
  inside the cage is not playable.

### The rules — apply the first that fits

1. **Mate in one.**  If a move gives mate, play it.

2. **Setup.**  If the rook is not beside our own king, move it to a square our
   king protects.  Choose, in order: the one making the **smallest cage**; if
   none makes a cage, the one **nearer the centre of the board**; then the one
   **nearest to where the rook stands**.

   If no protected square can be reached in one move, play the first leg of an
   L towards one.  Targets in order: the square on our king's file toward the
   centre, then the two squares beside our king ordered by distance from the
   rook.  For a given target, the **vertical leg before the horizontal**.

3. **Same line.**  If the rook and both kings stand on one rank, or one file,
   that is not a cage and cannot be shrunk: the rook steps one square off the
   shared line, away from the edge the black king is nearer to.

4. **Make a cage.**  With no cage, move the rook to a square our king protects
   that creates one, taking the **smallest** cage on offer.

5. **Shrink.**  With a cage, move the rook — still protected — to make the cage
   **strictly smaller**.  Among those, the smallest cage.

6. **Confinement.**  If the rook stands one line from an edge with the black
   king beyond it, **and that is a real cage**, our king comes **orthogonal**:
   to the square directly opposite the black king, one line beyond the rook,
   walking there by Manhattan distance.

7. **Close in.**  Our king moves to the square with the smallest **Manhattan**
   distance to the black king — never onto a square of the cage, and never
   leaving the rook's side.

8. **Waiting move.**  Otherwise play a rook move after which **every** black
   reply allows mate on the following move.

### The tie-break — wherever a rule leaves two moves equal

Prefer the move **along the rook's rank** rather than along its file.

This is what makes the method total: every tie that survives the rules above is
one square along the rook's rank against one along its file, mirror images
across the diagonal, so only a rule distinguishing rank from file can break
them.

## Method 2 — the half-board method

Mates from all 175,168 positions.  Where the method leaves a choice, every
allowed move is played out and the longest line counts.  Measured 2026-09-17
(`krk_multi`), each row converting all 175,168:

    nothing left free (always switch when strictly smaller)   15.804   31
    the shipped binary (ranks before files, fixed entry line) 16.322   33
    rule 3's entry line free                                  16.447   33
    rule 2's cross-axis switch optional                       19.932   47
    both, the method as ruled                                 20.107   47

The longest case is set by rule 2 alone: a player who declines the switch walks
the king instead of shrinking the cage, and that is what stretches 33 to 47.
Rule 3's freedom costs an eighth of a move on its own.

State the position in a **normalised frame** first: rotate and reflect the board
so the rook holds a *horizontal fence*, the black king is *above* it, and our
king is *below* it.  All the rules below are written in that frame; play the
move it gives, mapped back to the real board.

0. **Mate in one, ahead of everything.**  If a move gives mate, play it — added
   2026-09-06, Daniel's instruction, mirroring the quarter method's rule 1.
   Several mates may be available; the choice among them is not decided, since
   every one of them ends the game. Without this rule the method still mates
   from all 175,168 positions on its own (rule 6 already delivers the mate
   whenever the black king is confined to the edge and the kings stand in
   opposition) — this rule only shortens some games, sometimes by a lot: from
   [FEN "5k2/8/5K2/8/8/8/8/3R4 w - - 0 1"] it is the difference between 1 white
   move and 9.

### First, the caging layer

1. **Cage now.**  If a cage is available, build it: the rook to a square where
   it **cannot be captured** and which shuts the black king in, **smallest cage
   first**.  The square need not be one our king protects.

2. **Tighten.**  With a cage already there, move the rook to make it smaller.

   - **Tightening within the axis you already hold** — a rank cage stays a rank
     cage, a file cage stays a file cage — is **required** whenever available.
   - **The other axis is on offer only when it gives a strictly smaller cage.**
     If it does, taking it is **optional**: you may switch or stay.  **Equal size
     is not smaller** — then the cage on the axis you hold must be chosen
     (Daniel, 2026-09-17; this withdraws the 2026-09-15 reading that an
     equal-size rank/file pair was a free choice).
   - If the axis you hold offers no tightening at all and the other axis does,
     you may take it or decline it and play on.
   - **Hint, not a rule: take the smaller cage on the other axis.**  Always
     taking it mates in 15.804 moves on average, longest 31.  Never taking it:
     19.932 average, longest 47.  Treating it as optional, with every allowed
     choice required to mate, gives the same 19.932 and 47, the choice arising
     in 10,684 positions.  So the hint is worth about four moves a game and
     sixteen in the worst case.

   All readings convert all 175,168 positions (`krk_multi axis-fast`,
   `axis-same`, `axis-free`).

   **The shipped binary does not yet play this rule.**  It still prefers a rank
   cage over a file cage of equal size, which this ruling forbids, and measures
   16.322 average and 33 longest against the 15.804 and 31 of the rule as
   stated — so following the rule is also faster than the binary.  Changing
   `krk_daniel` means re-stamping the validator's constants, and is Daniel's
   call.

3. **Entry.**  Rook to a free line at the edge, so a corner cage becomes
   available.

   **Which free line is not decided.**  Measured 2026-09-17
   (`krk_multi entry-free`): allowing every edge square the rook can safely
   reach still mates from all 175,168 positions, average 16.447 moves against
   16.322, longest 33 either way, with the choice arising in 4,652 positions.
   At [FEN "8/8/8/8/k7/2KR4/8/8 w - - 0 1"] the allowed squares are h3, d8 and
   d1.  The shipped binary picks one of them by a three-part key - furthest
   from the black king, then nearer the centre, then staying on the rook's own
   rank - which is not Daniel's and is worth an eighth of a move a game.

### Then, the fence layer

4. **Evade.**  The black king attacks the rook: the rook goes to the **other
   end of the fence**.

5. **Advance square attacked.**  The square the rook wants to advance to is
   attacked: again the rook goes to the other end of the fence.

6. **Check.**  The kings stand in opposition: the rook moves up its file onto
   the black king's rank.  On the last rank that is mate.

7. **March.**  Otherwise our king walks to the **knight square towards the
   centre** — one file to the side of the black king, on the side nearer the
   middle, two ranks behind the black king — by **Manhattan** distance, taking
   the opposition on the way if it is on the route.

8. **Pass.**  Our king already on the knight square: slide the rook along the
   fence.  Two tests, in order:

   - **can the black king walk at the rook without meeting our king?**  If yes,
     the rook crosses to the far end — but only if the black king cannot attack
     that square on its very next move.  If no, the rook stays on its own side
     and steps one square;
   - among the squares that qualify, take the one **furthest from the black
     king's file**; on a tie, the one **nearer the centre**.

## How to verify another engine against this

Give the other system the instructions above and these positions.  Then check
its answers against the reference implementation rather than against this
description of it.

Quarter method:

    8/8/8/8/2k5/8/3K4/R7 w - - 0 1
    8/3RK3/7k/8/8/8/8/8 w - - 0 1
    8/8/8/8/8/8/3KR3/1k6 w - - 0 1
    8/8/8/8/8/8/6k1/KR6 w - - 0 1
    8/8/8/1k6/8/8/2R5/2K5 w - - 0 1
    8/8/8/8/8/2R5/8/K2k4 w - - 0 1
    5R2/5K2/8/8/8/8/8/6k1 w - - 0 1
    8/8/8/8/8/k7/3R4/2K5 w - - 0 1

Half-board method:

    8/8/8/8/8/8/6k1/K6R w - - 0 1
    8/8/8/8/8/1k6/8/K1R5 w - - 0 1
    7R/6k1/8/8/8/8/8/K7 w - - 0 1
    8/8/8/8/8/8/2RK4/k7 w - - 0 1
    8/8/8/8/8/8/k1KR4/8 w - - 0 1
    8/8/8/8/2R5/8/1k1K4/8 w - - 0 1
    8/8/8/8/3K4/8/1k6/R7 w - - 0 1
    8/8/8/8/8/8/3R4/K1k5 w - - 0 1

Put the positions in a file, one per line, and ask the reference for the move
and the rule that produced it:

```bash
./target/release/krk_daniel --quarter --depth=7 --cut=7 qrule < positions.txt
./target/release/krk_daniel --daniel  --depth=7 --cut=7 qrule < positions.txt
```

For a whole game from any position, with every move checked for legality and
the mate confirmed:

```bash
printf '8/8/8/8/2k5/8/3K4/R7 w - - 0 1\n' | .venv/bin/python tools/krk_pgn.py --quarter
```

## What this document cannot promise

**These instructions are a description of the method, not the method itself.**
The proof that all 175,168 positions mate is a proof about the program.  Prose
can be read more than one way, and several of these rules took three attempts
to state correctly — the confinement rule was published for weeks under a
heading that described something different from what actually fired.

So expect a second engine reading this to *diverge somewhere*, and treat each
divergence as a question about which of the two is wrong.  That is the useful
outcome: every place the wording is loose enough for a careful reader to go
elsewhere is a place the method is not yet properly stated.
