# The queen mate — Daniel's cage-and-knight-distance method

King and queen against a lone king. Apply the first rule that fits, every move.

Complete: **100.0000% of all 144,508 legal White-to-move positions**, mean 9.749
white moves, worst 24. Verified by exhaustive fixpoint — every position must
mate against *every* black defence, not one traced line.

**No stalemate test anywhere in the method.** You never check a move to see
whether it stalemates; the cage rules make it impossible.

---

## The cage

The queen's **file and rank** cut the board into quarters. The **cage** is the
rectangle holding the black king, bounded by those two lines and the board
edges. Its **size** is the number of squares in that rectangle.

It is **not** a cage if:

- the black king stands on the queen's own file or rank — nothing is cut off;
- our king is inside the rectangle;
- our king stands on one of the two walls — the wall is open there and the
  black king walks out.

The queen's diagonals are ignored for this: they only ever restrict the black
king further, never less.

**L-distance** means the queen stands a knight's move from the black king.

A cage that leaves the black king **no square at all** is an **invalid cage**:
it does not count, and you are still trying to establish one. A **valid cage**
leaves it at least one square.

The **final cage** confines the black king to a corner and one square along a
rank or file — for the a8 corner, the queen on b5 or on d7.

---

## The rules

### 1. Mate in one
If a move mates, play it. Prefer the **deadly embrace**: the queen mating from
one square straight off the black king — same rank or file, not diagonal — with
the black king on an edge and the queen defended by our king.

### 2. Corner finish
Once the black king is confined to exactly a corner and the one square next to
it, **stop moving the queen**. March our king by **Chebyshev distance** to the
nearest square of the target band, then mate.

The band is the two squares opposite the black king's two available squares
with one square in between, plus the corner's diagonal square two steps out.
At [FEN "k7/3Q4/8/5K2/8/8/8/8 w - - 0 1"] the band is **a6, b6, c6**; at
[FEN "k7/8/5K2/1Q6/8/8/8/8 w - - 0 1"] it is **c8, c7, c6**.
`kqk_daniel band "<fen>"` reports it for any position.

### 3. Cage
The queen makes a cage, or shrinks the one that is there:

- **Any cage move at L-distance is taken unconditionally**, whether or not it
  shrinks the current cage. Among several, take the smallest cage.
- Otherwise take a **non-L cage move only if it strictly shrinks** the cage.
  Smallest cage wins.

This applies whether or not the queen is currently at L-distance.

**Crossing:** the queen may not cross the black king's current file or rank —
it must stay on the same side of both — **unless the queen already stands on
an edge of the board**, in which case crossing is allowed.

**Corner exception.** When the black king stands on a corner, or one square
from a corner along a rank or file:

| corner | in scope | barred squares |
|---|---|---|
| a1 | a1, a2, b1 | b3, c2 |
| a8 | a8, a7, b8 | b6, c7 |
| h1 | h1, g1, h2 | f2, g3 |
| h8 | h8, g8, h7 | f7, g6 |

- **The two barred squares are forbidden to the queen.** They are the squares a
  knight's move from *the corner* — not from the black king. That distinction
  matters: at [FEN "8/k7/8/2KQ4/8/8/8/8 w - - 0 1"] the queen may still go to
  c6, which is a knight's move from the black king but not from a8.
- **If a queen move confines the black king to exactly two squares, play it.**
  For the a8 corner those are b5, leaving a7 and a8, and d7, leaving a8 and b8.
- **Otherwise the ordinary cage rule above.**
- **If the game begins with the queen already on a barred square**, the black
  king has no move at all and the queen must give it one: from b6 play b5, or
  c5 if our own king blocks b5; from c7 play d7, or d6 if our king blocks d7.
  Measured over every such position: the first choice is available 432 times
  out of 440 and the fallback covers the other 8, so this never runs out.
  **The escape square must itself give a cage** — at
  [FEN "k2K4/2Q5/8/8/8/8/8/8 w - - 0 1"] the square d7 leaves none, because our
  own king on d8 stands on the queen's own file, which is a wall.

The barred squares are exactly the two that stalemate a king on that corner, so
this is the rule that makes the method stalemate-free by construction — you
never have to test a move for stalemate. The two parts never collide: b5 and d7
are not a knight's move from a8.

### 4. King march
When the queen has no cage move, walk our king one square closer to the black
king by **Manhattan distance**.

If no king move reduces that distance — the two kings blocked face to face
across an open rank or file, two squares apart — step instead to a square a
knight's move from the black king.

### 5. Waiting move
When neither the queen nor the king has anything: play the queen move with the
smallest resulting cage, even though it cannot be smaller than the current one.
This hands the black king one square back without releasing the rest.

---

## An example

Generated by the current build and checked move-by-move in python-chess:

    printf '8/8/8/8/2k5/8/5KQ1/8 w - - 0 1\n' \
        | ./target/release/kqk_daniel game | .venv/bin/python tools/kqk_pgn.py

[Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
[Site "kqk_daniel, exhaustive fixpoint audit"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/2k5/8/5KQ1/8 w - - 0 1"]
[Result "1-0"]

1. Qf3 Kc5 2. Qd3 Kb4 3. Qc2 Ka3 4. Qb1 Ka4 5. Qb6 Ka3 6. Qb5 Ka2 7. Qb4 Ka1 8.
Ke1 Ka2 9. Kd1 Ka1 10. Kc1 Ka2 11. Qb2# 1-0

---

## Running it

    cargo build --release --bin kqk_daniel
    ./target/release/kqk_daniel audit             # the method, checked exhaustively
    ./target/release/kqk_daniel explain "<fen>"   # which rule fires, and why

---

## Rules in force that are NOT Daniel's

These are in the shipped method but Daniel never stated them. They are listed
because the percentage is partly a measurement of them, not only of the method.
**Each needs a ruling.**

- **"Our king never enters the cage" as a preference rather than a ban.** The
  rule is Daniel's, carried from the rook method; the weakening to a preference
  is not. Daniel: it is **mandatory**. Enforced as a hard ban, the method
  measured 47–55%.
- **The knight-post king step in rule 4**, for the face-to-face block. That
  case had no rule; this one was invented to fill it.

Next step, on Daniel's word: restore the first as a hard ban, re-measure, and
report every position where the method then stalemates, cycles, or has no rule
— as findings, not as fixes.

---

## Open, awaiting a ruling

**Is the final cage preferred when establishing a cage?** Not automatically.
Measured over all positions that have no valid cage and where a final-cage move
is actually available (`kqk_daniel final_cage_pref_check`): 3,420 such
positions, and the method plays a final-cage move in 2,724 of them — so in
**696** it plays something else. At
[FEN "8/8/8/8/8/3Q4/k7/2K5 w - - 0 1"] it plays Qb5 while the final cage is
available at e3, f3, g3 and h3.

Daniel's stated order is final cage, then L cage, then any cage. That
preference is **not implemented** — a rule entering the method is Daniel's
call.
