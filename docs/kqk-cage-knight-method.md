# The queen mate — Daniel's cage method

King and queen against a lone king. **Four groups, with eight named
instructions.** Apply the first one that fits, every move.

The implementation is in [`src/kqk.rs`](../src/kqk.rs). Chess legality is
in `src/kqk/position.rs`; measurement and commands are in `src/bin/support/`.
The code returns every move permitted by the deciding instruction.

**Verification status (2026-10-04):** the full harness and independent complete
graph check verify mate from all 144,508 legal starts. The mean longest line is
13.425969496 White moves and the maximum is 33, including every permitted choice
and every legal Black reply. The C2 crossing restriction and corner-only barred
squares are provisional instruction corrections applied under the request to
fix failures for the moment. See [the complete verification
report](../review/provisional-verification.md).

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
  black king walks out. This holds even when our king stands at the end of the
  wall on the board edge: at [FEN "8/8/8/8/8/3k4/5Q2/K7 w - - 0 1"] the queen
  move to e1 is a knight's move from the black king but not a cage, so it is not
  an L move, and the method correctly plays Kb1.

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

### M1 — Mate in one
If a move mates, play it. Prefer the **deadly embrace**: the queen mating from
one square straight off the black king — same rank or file, not diagonal — with
the black king on an edge and the queen defended by our king.

### F1 — Corner finish
Once the black king is confined to exactly a corner and the one square next to
it, **stop moving the queen**. Choose every legal king step outside the cage
nearest to the target band by **Chebyshev distance**, then mate. When the direct
approach is blocked, choose the nearest legal step even if it does not reduce
the distance.

The band is the two squares opposite the black king's two available squares
with one square in between, plus the corner's diagonal square two steps out.
At [FEN "k7/3Q4/8/5K2/8/8/8/8 w - - 0 1"] the band is **a6, b6, c6**; at
[FEN "k7/8/5K2/1Q6/8/8/8/8 w - - 0 1"] it is **c8, c7, c6**.
`kqk_daniel band "<fen>"` reports it for any position.

### C1–C4 — Cage

**C1 — Build a cage.** If you have no valid cage, build one. **If an L cage can
be built, build an L cage** — any of them, the choice among L cages is free.
**Only if no L cage can be built, any cage will do.** This comes before the
corner exception's two-square preference below: the final cage is not required
when building.

At [FEN "8/8/8/8/5k2/8/8/K5Q1 w - - 0 1"] Qg2 builds an L cage, so it is the
only move; Qh2+ also builds a cage, but not an L cage, and is not allowed.

**If you have a valid cage, it matters whether it is an L cage.** An L cage is a
valid cage with the queen a knight's move from the black king.

- **C2 — Hold an L cage:** the queen moves only to another L cage, whether or not
  that shrinks the cage. When using the edge-crossing exception, the resulting
  cage must be strictly smaller. **It never goes to a non-L cage, not even a
  smaller one.** The one exception is the **final cage**, the queen's last move before
  the mate. If no L move is available, the queen stays and our king marches
  (rule 4).

  At [FEN "8/8/8/8/8/k7/2Q5/1K6 w - - 0 1"] the queen holds an L cage and has no
  L move. Qb2 would give a smaller cage, but not an L cage, so the method plays
  Ka1 instead.

- **C3 — Leave a non-L cage:** go to an L cage if you can — **any L cage move is
  the method, of any size; there is no tie-break.** At
  [FEN "8/8/8/8/3k4/8/8/KQ6 w - - 0 1"] both Qb3 and Qc2 are permitted.
  The choice can come up more than once in a game: the black king steps away from knight distance, and the queen may
  again have two L moves. Without an L cage move, take a non-L cage move only
  if it strictly shrinks the cage.


**Where the queen lands.** When the queen builds or shrinks the cage, it may
not land adjacent to the black king — one square away by rank, file or
diagonal — **unless our own king protects it**.

That is the whole of the queen's safety. There is no separate check that the
queen cannot be taken: at the start the queen is never adjacent to the black
king (that would be check), a cage at L-distance is never adjacent, every other
cage obeys the rule above, and a mating move by definition cannot be answered by
a capture. A king move cannot expose the queen either, because at White's move
the queen is never adjacent to the black king.

**Crossing:** while a cage already exists, the queen may not cross the black
king's current file or rank — it must stay on the same side of both — **unless
the queen already stands on an edge of the board and already holds an L cage**.
In C1, the queen may cross either line to build the cage. In C2, a crossing move
must strictly shrink the cage. C4's final-cage preference keeps its priority.
Standing on the edge alone is not enough: at [FEN "8/8/8/8/3k4/8/8/KQ6 w - - 0 1"] the queen holds a cage
of 42 but not an L cage, so Qb5, which crosses the black king's rank, is not
allowed, and the queen goes to b3 or c2 instead.

**Corner exception.** When the black king stands on a corner, or one square
from a corner along a rank or file:

| corner | C4 scope | squares barred only with Black on the corner |
|---|---|---|
| a1 | a1, a2, b1 | b3, c2 |
| a8 | a8, a7, b8 | b6, c7 |
| h1 | h1, g1, h2 | f2, g3 |
| h8 | h8, g8, h7 | f7, g6 |

- **The two barred squares are forbidden to the queen only while Black stands
  on the corner itself.** They are the squares a
  knight's move from *the corner* — not from the black king. That distinction
  matters: at [FEN "8/k7/8/2KQ4/8/8/8/8 w - - 0 1"] the queen may still go to
  c6, which is a knight's move from the black king but not from a8.
- **C4 — Final cage.** If a queen move confines the black king to exactly two
  squares, play it.
- If the game **begins** with Black on the corner and the queen already on
  a barred square, the black king has no square at all: that is an invalid cage, so there is no cage yet
  and you build one — any cage will do. At
  [FEN "k2K4/2Q5/8/8/8/8/8/8 w - - 0 1"] the queen may go to c6, c5, c4, c3, c2
  or c1; at [FEN "k7/2Q5/3K4/8/8/8/8/8 w - - 0 1"] to c6, c5, c4, c3, c2, c1,
  d7, e7, f7, g7 or h7.

The barred squares are exactly the two that stalemate a king on that corner.
That is why the method needs no stalemate test.

### K1–K2 — King march
When the queen has no cage move, walk our king one square closer to the black
king by **Manhattan distance**.

**Our king never enters the cage** — neither its interior nor either of its two
walls, since standing on a wall punctures the cage. This is unconditional: there
is no fallback into the cage when nothing outside qualifies.

This ordinary step is **K1 — King march**.

**K2 — Knight-post step.** If no king move reduces that distance — the two kings
blocked face to face across an open rank or file, two squares apart — step
instead to a square a knight's move from the black king.

---

## An example

An earlier recorded illustration of the method, with its original source
header. It has not been regenerated for the current implementation:

    printf '8/8/8/8/2k5/8/5KQ1/8 w - - 0 1\n' \
        | ./target/release/kqk_daniel game | .venv/bin/python tools/kqk_pgn.py

```
[Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
[Site "kqk_daniel, exhaustive fixpoint audit"]
[Date "????.??.??"]
[Round "?"]
[White "the KQK cage-and-knight-distance method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/2k5/8/5KQ1/8 w - - 0 1"]
[Annotator "kqk_daniel source:ed3b42a2e13586c1 (verified) binary-sha256:72a750c382e312cd (observed, unverified)"]
[Opening "flags: (none) | control flags: (none) | env: (none)"]

1. Qf3 Kc5 2. Qd3 Kb4 3. Qc2 Ka3 4. Qb1 Ka4 5. Qb2 Ka5 6. Qb3 Ka6 7. Qb4 Ka7 8.
Qb5 Ka8 9. Ke3 Ka7 10. Kd4 Ka8 11. Kc5 Ka7 12. Kc6 Ka8 13. Qb7# 1-0
```

---

## Running it

```text
cargo build --release --bin kqk_daniel
./target/release/kqk_daniel moves "<White-to-move FEN>"
./target/release/kqk_daniel band "<White-to-move FEN>"
```

When measurement is authorised, `audit` evaluates every allowed White choice
and every legal Black reply. `game` returns a longest line; `graph` exports the
complete reachable graph for the independent checker. There are no alternative
policies or optimization controls.

F1's blocked approach is interpreted as choosing every nearest legal step to
the target band by Chebyshev distance, retaining ties. This interpretation
awaits confirmation; see [the implementation guide](implementation.md).
