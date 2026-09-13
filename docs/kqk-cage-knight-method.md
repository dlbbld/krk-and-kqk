# The queen mate — Daniel's cage method

King and queen against a lone king. Apply the first rule that fits, every move.

Complete: **100.0000% of all 144,508 legal White-to-move positions**, mean 9.749
white moves, worst 24. Verified by exhaustive fixpoint — every position must
mate against *every* black defence, not one traced line.

**There is no stalemate test anywhere in the method.** You never check a move to
see whether it stalemates. The cage rules make it impossible.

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

**Valid and invalid.** A cage leaving the black king **no square at all** is an
**invalid cage**. It does not count — you have not established a cage yet, and
you must go and build one. A **valid cage** leaves the black king at least one
square.

**The final cage** confines the black king to a corner and one square along a
rank or file. For the a8 corner there are two, [FEN "k7/8/8/1Q6/8/4K3/8/8 w - - 0 1"]
and [FEN "k7/3Q4/8/4K3/8/8/8/8 w - - 0 1"] — the queen on b5 or on d7.

**L-distance** means the queen stands a knight's move from the black king.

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

**If you have no valid cage, build one — any cage will do. The choice is
free.** At [FEN "k7/2Q5/3K4/8/8/8/8/8 w - - 0 1"] the queen may go to d7, c6,
h7, e7, f7, g7, c5, c4, c3 or c2. All of them are the method.

**If you have a valid cage, tighten it:**

- **any cage move at L-distance is taken unconditionally**, whether or not it
  shrinks the current cage;
- otherwise a **non-L cage move only if it strictly shrinks** the cage.

**Where the queen lands.** When the queen builds or shrinks the cage, it may
not land adjacent to the black king — one square away by rank, file or
diagonal — **unless our own king protects it**.

That is the whole of the queen's safety. There is no separate check that the
queen cannot be taken: at the start the queen is never adjacent to the black
king (that would be check), a cage at L-distance is never adjacent, every other
cage obeys the rule above, and a mating move by definition cannot be answered by
a capture. A king move cannot expose the queen either, because at White's move
the queen is never adjacent to the black king.

Measured with no separate check anywhere: the queen is never capturable in any
of the 144,508 positions (`kqk_daniel queen_capture_check`). Without the rule
above it would be left takeable in 7,316.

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
- If the game **begins** with the queen already on a barred square, the black
  king has no move at all and the queen must give it one: from b6 play b5, or
  c5 if our own king blocks b5; from c7 play d7, or d6 if our king blocks d7.
  **That square must itself give a cage** — at
  [FEN "k2K4/2Q5/8/8/8/8/8/8 w - - 0 1"] d7 gives none, because our own king on
  d8 stands on the queen's file, which is a wall. Rule 3 then applies normally
  and the move is Qc6.

The barred squares are exactly the two that stalemate a king on that corner.
That is why the method needs no stalemate test.

### 4. King march
When the queen has no cage move, walk our king one square closer to the black
king by **Manhattan distance**.

**Our king never enters the cage** — neither its interior nor either of its two
walls, since standing on a wall punctures the cage. This is unconditional: there
is no fallback into the cage when nothing outside qualifies.

If no king move reduces that distance — the two kings blocked face to face
across an open rank or file, two squares apart — step instead to a square a
knight's move from the black king.

### 5. Waiting move
When neither the queen nor the king has anything: play the queen move with the
smallest resulting cage, even though it cannot be smaller than the current one.
This hands the black king one square back without releasing the rest.

**This rule currently never fires** — 0 times across the whole audit. It was
load-bearing earlier (about 2,400 firings) and the rules stated since have made
it unnecessary. It is a candidate for deletion.

---

## An example

Generated by the current build and checked move-by-move in python-chess:

    printf '8/8/8/8/2k5/8/5KQ1/8 w - - 0 1\n' \
        | ./target/release/kqk_daniel game | .venv/bin/python tools/kqk_pgn.py

[Event "KQK candidate method (Daniel's cage method)"]
[Site "kqk_daniel, exhaustive fixpoint audit"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/2k5/8/5KQ1/8 w - - 0 1"]
[Result "1-0"]

1. Qf3 Kc5 2. Qd3 Kb4 3. Qc2 Ka3 4. Qb1 Ka4 5. Qb6 Ka3 6. Qb5 Ka2 7. Qb4 Ka1 8.
Ke1 Ka2 9. Kd1 Ka1 10. Kc1 Ka2 11. Qb2# 1-0

---

## Optimizations — free, not part of the method

These make the mate faster. **None is required**: the method mates without
them, and a player who ignores them still wins.

- **Prefer the final cage** when establishing a cage. Not automatic — over the
  3,420 positions with no valid cage where a final-cage move exists, the method
  plays one in 2,724 and something else in 696, e.g. at
  [FEN "8/8/8/8/8/3Q4/k7/2K5 w - - 0 1"] (`kqk_daniel final_cage_pref_check`).
- **Prefer the smallest cage** when establishing one. Free choice mates in
  10.562 white moves on average against 9.749 for smallest-cage-first, with the
  same worst case of 24.

---

## Running it

    cargo build --release --bin kqk_daniel
    ./target/release/kqk_daniel audit             # the method, checked exhaustively
    ./target/release/kqk_daniel explain "<fen>"   # which rule fires, and why
    ./target/release/kqk_daniel stalemate_check   # never plays a stalemating move

---

## Rules in force that are NOT Daniel's

Everything below is in the shipped method and was never stated by Daniel. It
was found by walking the policy code itself, not from memory — an earlier
version of this section listed only the last two. **Each needs a ruling.**

### Constraints

- **The knight-post king step in rule 4**, for the face-to-face block. That case
  had no rule; this one was invented to fill it.
- **The waiting move (rule 5).** Present since the first commit, attributed to
  nobody. It now fires **0** times across the audit — the rules stated since
  have made it unnecessary — so it can probably be deleted outright.

### Tie-breaks

Daniel has specified no tie-break anywhere. Every one below is a deterministic
choice invented so the code has something to do, and **none of them is a rule a
person could follow**:

- **Cage moves:** smallest cage, then same-side over crossing, then the lower
  square index.
- **King march:** nearest square, then the lower square index.
- **The corner move that confines the black king to two squares:** smallest
  cage, then the lower square index.
- **The corner-finish king march:** shortest path to the target band, avoiding
  the cage where possible, then the lower square index.
- **Mate in one:** after the deadly-embrace preference, whichever mating move
  the generator happens to produce first. Daniel has ruled that any mate in one
  is the method, so this choice is inside what he allows — but it is still
  arbitrary.
