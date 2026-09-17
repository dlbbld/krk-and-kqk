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

Mates from all 175,168 positions.  The method leaves two choices free — rule
2's switch to the other axis, and rule 3's entry square — so every allowed move
is played out and the longest line counts: **average 20.046 moves, longest 47**
(`krk_multi audit`).

A player who always takes the optional switch mates in 15.804 on average,
longest 31.  That is the only hint that matters for speed; rule 3's freedom
costs 0.076 moves.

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

   - **Tightening within the axis you hold** — a rank cage stays a rank cage, a
     file cage stays a file cage — is **required** whenever it is available.
   - **The other axis is on offer only when it gives a strictly smaller cage**,
     and taking it is then **optional**: switch or stay, as you like.  Equal size
     is not smaller, so there the cage on the axis you hold must be taken.
   - If the axis you hold offers no tightening at all and the other axis does,
     take it or decline it and play on.
   - **Hint, not a rule: take the smaller cage on the other axis.**  Always
     taking it mates in 15.804 moves on average, longest 31.  The method's own
     figure, with the switch declined wherever the rule allows, is 20.046 and
     47 — so this hint is what the worst case turns on.

3. **Entry.**  With no cage, the rook goes to **the end of one of the two lines
   it stands on**: along its own file to rank 1 or rank 8, or along its own rank
   to the a-file or the h-file.  At most four squares, and **the choice among
   them is free**.

   A square counts only if the rook can reach it, cannot be captured there, and
   the move does not stalemate.  At least one of the four always qualifies:
   checked over all 87,360 positions with no cage, there is none where all four
   fail.

   At [FEN "8/8/8/8/k7/2KR4/8/8 w - - 0 1"] the rook may go to d1, d8 or h3.
   The fourth end, a3, is out: the black king would take it.

   With this rule the first cage takes at most **4** White moves, and in 96% of
   positions at most one.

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
