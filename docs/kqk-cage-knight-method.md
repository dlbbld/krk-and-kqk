# The queen mate — Daniel's cage method

King and queen against a lone king. **Four rules.** Apply the first one that fits,
every move.

Complete: **100.0000% of all 144,508 legal White-to-move positions.** Where the
method leaves a choice, every allowed move is played out and the longest line
counts: **worst 30 white moves**, mean 13.126. Verified by exhaustive fixpoint —
every position must mate against *every* black defence and after *every*
allowed choice, not one traced line (`kqk_daniel audit_l_establish`).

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
  an L move, and the method correctly plays Kb1 (ruled by Daniel, 2026-09-15).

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
free,** and it comes before the corner exception's two-square preference below:
the final cage is not required when building.

**If you have a valid cage, it matters whether it is an L cage.** An L cage is a
valid cage with the queen a knight's move from the black king.

- **You hold an L cage:** the queen moves only to another L cage, whether or not
  that shrinks the cage. **It never goes to a non-L cage, not even a smaller
  one.** The one exception is the **final cage**, the queen's last move before
  the mate. If no L move is available, the queen stays and our king marches
  (rule 4).

  At [FEN "8/8/8/8/8/k7/2Q5/1K6 w - - 0 1"] the queen holds an L cage and has no
  L move. Qb2 would give a smaller cage, but not an L cage, so the method plays
  Ka1 instead.

- **You hold a non-L cage:** go to an L cage if you can — **any L cage move is
  the method, of any size; there is no tie-break.** At
  [FEN "8/8/8/8/3k4/8/8/KQ6 w - - 0 1"] both Qb3 and Qc2 are correct, and both
  lead to a longest game of 20 moves. The choice can come up more than once in
  a game: the black king steps away from knight distance, and the queen may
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

Verified over all 144,508 positions: the queen is never left where the black
king can take it. Without the rule above it would be, in 7,316 of them.

**Crossing:** the queen may not cross the black king's current file or rank —
it must stay on the same side of both — **unless the queen already stands on
an edge of the board and already holds an L cage**. Standing on the edge alone
is not enough: at [FEN "8/8/8/8/3k4/8/8/KQ6 w - - 0 1"] the queen holds a cage
of 42 but not an L cage, so Qb5, which crosses the black king's rank, is not
allowed, and the queen goes to b3 or c2 instead (ruled by Daniel, 2026-09-15).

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
  d8 stands on the queen's file, which is a wall. Rule 3 then applies normally:
  the queen may go to c6, c5, c4, c3, c2 or c1.

The barred squares are exactly the two that stalemate a king on that corner.
That is why the method needs no stalemate test.

### 4. King march
When the queen has no cage move, walk our king one square closer to the black
king by **Manhattan distance**.

**Our king never enters the cage** — neither its interior nor either of its two
walls, since standing on a wall punctures the cage. This is unconditional: there
is no fallback into the cage when nothing outside qualifies.

**Knight-post step.** If no king move reduces that distance — the two kings
blocked face to face across an open rank or file, two squares apart — step
instead to a square a knight's move from the black king.

---

## An example

One line of the method, taking the smallest cage wherever the method leaves a
choice. Generated by the current build and checked move-by-move in
python-chess:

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

- **Prefer the final cage, then the smallest cage, whenever the method leaves a
  choice.** Played that way the method mates in 9.918 white moves on average,
  worst 25 (`kqk_daniel audit`), against 13.126 on average and worst 30 when
  every choice is played out.

---

## Running it

    cargo build --release --bin kqk_daniel
    ./target/release/kqk_daniel audit_l_establish # the method, every allowed choice
    ./target/release/kqk_daniel audit             # with the optimizations above
    ./target/release/kqk_daniel explain "<fen>"   # which rule fires, and why

---

## Rules in force that are NOT Daniel's

Everything below is in the shipped method and was never stated by Daniel. It
was found by walking the policy code itself, not from memory. **Each needs a
ruling.**

### Tie-breaks

Daniel has specified no tie-break anywhere. Every one below is a deterministic
choice invented so the code has something to do, and **none of them is a rule a
person could follow**:

- **Cage moves** where the method has not ruled the choice free — moving from
  one L cage to another, a strictly shrinking non-L cage move, the two-square
  corner move: smallest cage, then same-side over crossing, then the lower
  square index. Building a cage and reaching an L cage are free choices and
  have no tie-break.
- **King march:** nearest square, then the lower square index.
- **The corner move that confines the black king to two squares:** smallest
  cage, then the lower square index.
- **The corner-finish king march:** shortest path to the target band, avoiding
  the cage where possible, then the lower square index.
- **Mate in one:** after the deadly-embrace preference, whichever mating move
  the generator happens to produce first. Daniel has ruled that any mate in one
  is the method, so this choice is inside what he allows — but it is still
  arbitrary.

## Open: two rulings that disagree

At [FEN "k7/2Q5/3K4/8/8/8/8/8 w - - 0 1"] the black king has no square, so the
queen must build a cage. Daniel's ruling of 2026-09-12 on this position is that
any cage will do — d7, c6 and h7 were named. But the barred-square escape rule
(from c7 play d7, or d6) fires first and allows only Qd7.

Measured with every choice played out:

| | completeness | worst | mean |
|---|---|---|---|
| escape rule in force | 100.0000% | 30 | 13.126 |
| escape rule removed | 100.0000% | 30 | 13.139 |

Without the escape rule the position allows d7, e7, f7, g7, h7, c6, c5, c4, c3,
c2 and c1 — the free choice as ruled — and nothing is lost. The escape rule is
still in force until Daniel rules.
