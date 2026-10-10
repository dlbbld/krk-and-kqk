# Review exchange

Ground-up re-review of the KQK method. One clarity regression, one simplification candidate; the checker reproduces every figure.

Repository `https://github.com/dlbbld/krk-and-kqk.git`, branch `experiment/mandatory-one-strip-switch`, commit `d845a22`.
Implementation source identity `296768064c0f1e99`.

Everything below is inlined verbatim. The same files exist in the repository at the paths given. To reproduce the measurements:

```bash
cargo build --release --bins
./target/release/kqk_daniel audit
python tests/evidence_harness.py
```

## Contents

- `review/review10.md` (14,206 bytes)
- `review/review10_check.py` (21,769 bytes)

## `review/review10.md`

```markdown
# Review of cc439eb — the KQK method, re-derived from the ground up

Reviewed 10 October 2026 at Daniel's request, on commit **cc439eb** of branch
`experiment/mandatory-one-strip-switch`. Runtime source identity
**`296768064c0f1e99`**. Scope: **KQK**.

Done the way review08 was done, not as an increment on review09: the document
read from its first line, `src/kqk.rs` read from its first line, and every claim
re-derived rather than carried over. The checker,
[review10_check.py](review10_check.py), implements the instructions **only** from
the document's wording — its own cage, cage size, validity, final cage, band and
all fourteen rules — and is then compared against the implementation over the
whole reachable domain.

**This review does not count towards the publication gate's two independent AI
reviews**: it was done with the implementation and the earlier reviews in hand.

**What was run.** `cargo test --all-targets` (56 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `kqk_daniel audit`, `graph`, `moves`,
`review10_check.py`, and five instruction experiments built from throw-away
copies of `src/`.

## Verdict

**The document and the implementation now say the same thing — everywhere.**
Across all **171,108** states and **474,760** White choices, the rule selected
and the exact set of moves permitted agree with an implementation written from
the document alone. **Zero differences.** That has not been true in any earlier
round: review09 found 80 positions where the document required a mate the code
would not play, and review08 found an instruction defect in the phase procedure.
Both are fixed, and fixed better than I proposed.

**The interior cage size is an exact restatement, not an approximation.** "A cage
with a cage size greater than two", with the walls uncounted, is identical to the
retired two-unattacked-square rule over **all 80,980** cage placements — zero
disagreements in either direction. It also removes the only arithmetic the player
had to do. This is the best single change the method has had: a reader counts
squares in a rectangle instead of reasoning about what is attacked.

**One substantive defect, and it is a regression.** "How to perform the
instructions" lost the two sentences that said rules are tried in order and that
a rule may permit several moves (R10-1). Rule order now decides the move in over
150,000 states, and the method's whole claim — every move the instructions allow
— is no longer stated anywhere.

**One simplification worth adopting.** Phases two and three can be merged, which
removes a phase, removes a rule, and makes the method *shorter*: maximum 32 → 30
White moves, mean 14.660 → 13.818, all 144,508 starts still mating (R10-4).

## Reproduced

| claim | source | result |
| --- | --- | --- |
| 144,508 / 144,508 starts mate under every choice and reply | [kqk-f4-adoption.md](kqk-f4-adoption.md) | `audit` reproduces it |
| maximum 32 White moves, mean 14.659506740 | the same report | reproduced exactly |
| 171,108 states, 474,760 White choices | the same | reproduced |
| source identity `296768064c0f1e99` | the same | `build-id` matches |
| "one pass through the phase's rules always provides a move" | the document | **0** states with no instructed move |
| "This phase takes at most three White moves" | phase one | longest run **3** |
| "at most two White moves. Only the queen moves" | phase two | longest run **2**, queen only |
| F1's step is unique, and establishes the final cage | phase three | **416** states, one move each, **416** leaving the final cage |
| "the queen is two squares from one of that corner's edges and three from the other" | phase three | offsets **{2,3}** in all 416 states |
| F2's destination is unique, and the inversion always shrinks the cage | phase three | **4,616** states, unique and strictly shrinking in every one |
| "every such king step lets the queen move again after any Black reply" | phase three, F4 | **18,944 of 18,944** resulting positions; no state can be followed by a second king march |
| cage sizes 42, 14, 15, 15, 6→10 in the examples | the document | all correct |
| invalid cage sizes two and one, with the a8 pictures | the document | 504 placements of size two, 20 of size one; the size-one picture is mate in all five legal king placements |
| the eight target bands | phase four | all eight reproduced square for square |
| the complete game mates in 13 | the document | C1, K1, F3×6, T2×3, T1, M1 — every move permitted, mate confirmed |
| phase four cannot break the final cage | not stated | **0** of 880 states |
| the final cage has one shape | not stated | **896** legal final cages, queen always three along the edge from the corner and one in |

## R10-1 The procedure no longer says that rules are tried in order

"How to perform the instructions" is now three sentences. Two sentences that were
there in review09's version are gone:

> Use the instructions of the current phase, starting with its first rule. Play a
> move allowed by the first rule that supplies one. If it allows several moves,
> any may be chosen.

Nothing replaced them. Only the `Note` — "one pass through the phase's rules" —
still hints that there is an order at all, and nothing at all says a rule may
permit more than one move.

That matters because the rules inside a phase are no longer written as
alternatives. The old L2 began "Otherwise, if…"; K2 now begins "If…". C3 began
"Otherwise move the queen…"; it now begins "Move the queen…". T2 and T3 lost
their "Otherwise" and "If no such step is possible" the same way. So where two
rules both apply, nothing on the page decides between them except the order they
are printed in. Measured over the reachable states, that is not an edge case:

| the earlier rule is used, and the later one would also have supplied a move | states |
| --- | ---: |
| K1 before K2 | 47,296 |
| C1 before C3 | 39,716 |
| C1 before C2 | 33,992 |
| F3 before F4 | 30,728 |
| F2 before F4 | 4,616 |
| F2 before F3 | 2,024 |
| T2 before T3 | 768 |
| F1 before F4 | 416 |

A reader who applies K2 where K1 also applies, or T3 where T2 also applies, is
playing a different method, and the document as written does not tell them they
are wrong. The second missing sentence matters just as much: there are **474,760
permitted choices across 171,108 states**, C1 alone offers up to sixteen, and a
reader of the current document has no way to know that choosing among them is
allowed.

**Suggested fix**, restoring one sentence to "How to perform the instructions":

> Use the rules of the current phase in order, and play a move allowed by the
> first rule that supplies one. If a rule allows several moves, any may be chosen.

## R10-2 K2 reads as though its move were unique

> **K2 Shrink the cage.** … play the one creating the smallest cage size

"The one" says there is exactly one. There are **1,432** reachable states where
two moves tie for the smallest cage size. The old L2 ended "If several moves give
the same smallest cage size, choose any"; that clause is gone. The document's own
example still shows a tie — "K2 permits **Qe3 or Qc5**. Both give the smallest
available cage, of 15 squares. Either may be played" — so the instruction and its
example now disagree about whether a choice exists.

Fixing R10-1 fixes this too, if the restored sentence covers ties. Otherwise K2
needs its clause back.

## R10-3 What was fixed, re-verified

Credit where it is due; I checked each of these rather than assuming.

- **Interior cage size.** Exactly equivalent to the retired rule, as above. The
  size-one picture that the four-picture wording missed — queen diagonally next to
  the corner, mate — is now correctly invalid, and the examples list it.
- **The phase procedure.** The per-rule continuations do the bookkeeping that
  review08's R8-1 asked for, and they do it precisely. A final cage can appear
  early: it happens under C1 (3,032 moves), K1 (4,304), K2 (4,336), F3 (2,056) and
  F1 (416). K2 and F3 name phase four explicitly, because their continuation is a
  *rule* ("continue with K1" / "continue with F1") and so triggers no entry check.
  C1 and K1 need no such clause because they say "proceed to phase two" and
  "proceed to phase three", and proceeding to a phase does check its entry
  condition. No other rule ever leaves a final cage — **zero** under C2, C3, F2 and
  F4 — so "continue with C1" and "continue with F1" are safe. The design is
  consistent, and the one case I broke it on in review09 is gone.
- **C2 and C3's continuation.** "Continue with C1" could waste a move if a C2 or C3
  move built a valid cage. It cannot: C2 and C3 are only reached when no queen move
  builds a valid cage, and their own moves are queen moves. Verified: **zero** C2 or
  C3 moves build a valid cage.
- **F4 without a distance test.** The explanation's claim is strong and it holds:
  of the 18,944 positions arising from F4's 7,424 king moves, **every one** lets
  the queen move again after Black's reply, and no F4 state can be followed by a
  second king march. "There is no need to compare distances to Black" is earned.
- **F1 and F2 omit the validity condition** the implementation applies. Verified
  vacuous: dropping the test changes the move set in **0 of 416** F1 states and
  **0 of 4,616** F2 states. The document is right to leave it out.

## R10-4 Phases two and three can be one phase, and the method gets shorter

K1 and F3 are the same rule. Both read: move the queen, without crossing Black's
rank or file, to a square at knight distance while keeping a valid cage. K1 is
that move made from a position not yet at knight distance; F3 is the same move
made from one. The split exists only because the phases are separate.

Merging them gives one phase — "reach the final cage" — with the rule list
**F1, F2, F3, K2, F4**, and phase two's entry condition and K1 both disappear.
A naive merge fails: 25,108 starts no longer mate, because F1 then fires from
positions where the queen has never been brought to knight distance, and its
one-square step only finishes from the offsets the queen reaches by that route.

Giving F1 the precondition the document already states as a fact — "the queen is
two squares from one of that corner's edges and three from the other" — fixes it
completely:

| | current five phases | merged, F1 given its scope |
| --- | ---: | ---: |
| starts mating | 144,508 / 144,508 | **144,508 / 144,508** |
| longest line | 32 | **30** |
| mean longest line | 14.659506740 | **13.817864755** |
| states | 171,108 | 144,868 |
| White choices | 474,760 | 438,040 |
| rules | 14 | **13** |
| phases | five | **four** |

Every structural guarantee survives, re-checked on the merged graph: no state
without a move, F1 still unique in 416 states, F2 unique in 2,312, K2's ties
unchanged at 1,432, phase one still at most three moves, the band phase still at
most six, the merged phase at most 21 where the two separate phases took 2 + 23.

The precondition is not really a cost. The document states the same fact today,
in prose, as the reason F1 works; moving it into the rule makes F1 self-checking
instead of dependent on a history the player cannot see — which also answers
review09's R9-4, where F1 is unavailable, ambiguous or ineffective in most
positions a learner could set up from a diagram.

This is independent of the diagonal-F3 tip in
[kqk-diagonal-follow.md](kqk-diagonal-follow.md), which reached 17/25 by a
different route and remains open. The two could compose.

## R10-5 Smaller items

1. **Phases three, four and five still have no Information paragraph.**
   PROJECT_DNA.md asks for the move bound and which piece moves to live there.
   Measured: phase three at most **23** White moves, queen and king; phase four at
   most **6**, king only; phase five **1**, queen. Nothing anywhere states that 32
   of 50 leaves 18 moves under the fifty-move rule.
2. **Retired vocabulary in three places.** Validity is now cage size, but the
   phase-three explanation still says "would leave only one unattacked square in
   the cage. Such a cage is invalid", the Qc7 example still says "a8 is the cage's
   only unattacked square", and the phase-three table is headed "Queen positions
   leaving only one unattacked square". Those now read as a rule the Words no
   longer contain. The phase-one explanation's use of "unattacked" is different and
   fine: there it explains *why* size two fails.
3. **Z1's list of mates is not exhaustive.** With Black on a1, our king on c1 and
   the queen on c2, Z1 permits **Qb1**, Qb2 and Qa4; with our king on a3, it permits
   **Qa2**, Qb2, Qc1 and Qd1. The explanation says "b2 or the a-file" and "b2 or the
   first rank", omitting the queen stepping between the kings in both. Nothing
   breaks — a listed pattern is always available — but Z1 says "play the mate in
   one", so the list should not read as closed.
4. **"Three squares opposite the final cage"** still calls the band opposite when
   it is parallel to Black's pair, two lines in, running away from the corner.
5. **One more term could go.** "King distance" is now used only to define "target
   band distance". Folding it in — "the larger of the file and rank difference
   between our king and the nearest band square" — removes an entry from the Words
   at no cost, since F4 no longer compares distances.
6. **The final cage's single shape is still unstated.** 896 legal final cages, and
   in every one the queen stands three squares along the edge from the corner and
   one square in: b4, d2, b5, d7, g4, e2, g5, e7. Phases four and five are one
   picture — Black on a1/a2, queen on b4, king to c1/c2/c3, mate — and a reader who
   holds that picture can see what F1 is for.

## What was not checked

The two KRK methods: untouched by these commits. No human play was observed, so
every statement here about what a reader will find easy or hard is a prediction,
not an observation. R10-4 changes the method and would need Daniel's decision and
its own verification report before adoption; R10-1, R10-2 and R10-5 are wording
only, with no effect on measured play.
```

## `review/review10_check.py`

```python
"""Independent checks for review10: a ground-up re-derivation of the KQK method.

Requires python-chess and a release build of `kqk_daniel`. Read-only. Every
figure in `review10.md` comes from here. Nothing is imported from `src/kqk.rs`;
the predicates below are written from the document's wording.

    python review/review10_check.py [--root <checkout>]
"""

import argparse
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path

import chess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
root = parser.parse_args().root

CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)

# --------------------------------------------------------------------------
# The document's words.
# --------------------------------------------------------------------------


def xy(square):
    return square % 8, square // 8


def adjacent(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by)) == 1


def corner(square):
    return square % 8 in (0, 7) and square // 8 in (0, 7)


def on_edge(square):
    return square % 8 in (0, 7) or square // 8 in (0, 7)


def knight(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return sorted((abs(ax - bx), abs(ay - by))) == [1, 2]


def manhattan(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return abs(ax - bx) + abs(ay - by)


def king_distance(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by))


def edge_distance(square):
    x, y = xy(square)
    return min(x, 7 - x, y, 7 - y)


def position(king, queen, black, white_to_move=True):
    board = chess.Board(None)
    board.set_piece_at(king, chess.Piece(chess.KING, True))
    board.set_piece_at(queen, chess.Piece(chess.QUEEN, True))
    board.set_piece_at(black, chess.Piece(chess.KING, False))
    board.turn = white_to_move
    return board


def interior(queen, black):
    """The cage's interior: the rectangle without the queen's walls."""
    qx, qy = xy(queen)
    bx, by = xy(black)
    if qx == bx or qy == by:
        return None
    files = (0, qx - 1) if bx < qx else (qx + 1, 7)
    ranks = (0, qy - 1) if by < qy else (qy + 1, 7)
    return files, ranks


def walls(queen, black):
    """The whole rectangle, interior plus the queen's rank and file."""
    inner = interior(queen, black)
    if inner is None:
        return None
    (left, right), (bottom, top) = inner
    qx, qy = xy(queen)
    return (min(left, qx), max(right, qx)), (min(bottom, qy), max(top, qy))


def inside(square, rect):
    x, y = xy(square)
    return rect[0][0] <= x <= rect[0][1] and rect[1][0] <= y <= rect[1][1]


@lru_cache(None)
def cage(king, queen, black):
    """The document's cage: Black inside, our king outside the walls, queen safe."""
    rect = walls(queen, black)
    if rect is None or inside(king, rect):
        return None
    if adjacent(queen, black) and not adjacent(queen, king):
        return None
    return rect


@lru_cache(None)
def cage_size(king, queen, black):
    """The document's cage size: squares inside the cage, walls not counted."""
    if cage(king, queen, black) is None:
        return None
    (left, right), (bottom, top) = interior(queen, black)
    return (right - left + 1) * (top - bottom + 1)


@lru_cache(None)
def valid(king, queen, black):
    """The document: a cage with a cage size greater than two."""
    size = cage_size(king, queen, black)
    return size is not None and size > 2


@lru_cache(None)
def unattacked_in_walls(king, queen, black):
    """The retired wording: cage squares unoccupied by White and unattacked."""
    rect = cage(king, queen, black)
    if rect is None:
        return None
    board = position(king, queen, black)
    attacked = set(board.attacks(king)) | set(board.attacks(queen))
    return [s for s in range(64) if s != queen and inside(s, rect) and s not in attacked]


@lru_cache(None)
def replies(king, queen, black):
    board = position(king, queen, black, white_to_move=False)
    return tuple((m.to_square, board.is_capture(m)) for m in board.legal_moves)


@lru_cache(None)
def final_cage(king, queen, black):
    """A valid cage confining Black to a corner and the square next to it."""
    if not valid(king, queen, black):
        return None
    answers = replies(king, queen, black)
    if len(answers) != 1 or answers[0][1]:
        return None
    other = answers[0][0]
    if manhattan(black, other) != 1 or replies(king, queen, other) != ((black, False),):
        return None
    if corner(black):
        return black, other
    if corner(other):
        return other, black
    return None


def target_band(king, queen, black):
    pair = final_cage(king, queen, black)
    if pair is None:
        return None
    place, other = pair
    x, y = xy(place)
    dx = 2 if x == 0 else -2
    dy = 2 if y == 0 else -2
    if x == other % 8:
        return tuple(sorted(((x + dx) + 8 * y, (x + dx) + 8 * (other // 8),
                             (x + dx) + 8 * (y + dy))))
    return tuple(sorted((x + 8 * (y + dy), (other % 8) + 8 * (y + dy),
                         (x + dx) + 8 * (y + dy))))


def crosses(old, new, black):
    """A straight queen move crosses Black's rank or file iff it changes side."""
    return not (((old % 8 > black % 8) == (new % 8 > black % 8))
                and ((old // 8 > black // 8) == (new // 8 > black // 8)))


def queen_destinations(king, queen, black):
    return [m.to_square for m in position(king, queen, black).legal_moves
            if m.from_square == queen]


def king_destinations(king, queen, black):
    return [m.to_square for m in position(king, queen, black).legal_moves
            if m.from_square == king]


# --------------------------------------------------------------------------
# The document's rules, written from the document.
# --------------------------------------------------------------------------

PHASE_OF = {'Z1': 0, 'C1': 1, 'C2': 1, 'C3': 1, 'K1': 2, 'K2': 2,
            'F1': 3, 'F2': 3, 'F3': 3, 'F4': 3, 'T1': 4, 'T2': 4, 'T3': 4, 'M1': 5}


def mates(king, queen, black):
    out = []
    for move in position(king, queen, black).legal_moves:
        nk = move.to_square if move.from_square == king else king
        nq = move.to_square if move.from_square == queen else queen
        board = position(nk, nq, black, white_to_move=False)
        if board.is_checkmate():
            out.append(move.to_square)
    return out


def empty_edge_line(square, king, black):
    return any((square % 8 == e and king % 8 != e and black % 8 != e)
               or (square // 8 == e and king // 8 != e and black // 8 != e)
               for e in (0, 7))


def phase_one(king, queen, black):
    build = [d for d in queen_destinations(king, queen, black) if valid(king, d, black)]
    if build:
        return 'C1', sorted(build)
    if not (corner(queen) or empty_edge_line(queen, king, black)):
        return 'C2', sorted(d for d in queen_destinations(king, queen, black)
                            if empty_edge_line(d, king, black) and not adjacent(d, black))
    return 'C3', sorted(d for d in queen_destinations(king, queen, black)
                        if corner(d) and not adjacent(d, black))


def phase_two(king, queen, black):
    kept = [d for d in queen_destinations(king, queen, black)
            if not crosses(queen, d, black) and valid(king, d, black)]
    reach = sorted(d for d in kept if knight(d, black))
    if reach:
        return 'K1', reach
    current = cage_size(king, queen, black)
    smaller = [d for d in kept if cage_size(king, d, black) < current]
    if not smaller:
        return 'K2', []
    best = min(cage_size(king, d, black) for d in smaller)
    return 'K2', sorted(d for d in smaller if cage_size(king, d, black) == best)


def phase_three(king, queen, black):
    if corner(black):
        here = edge_distance(queen)
        return 'F1', sorted(d for d in queen_destinations(king, queen, black)
                            if manhattan(queen, d) == 1 and edge_distance(d) < here
                            and valid(king, d, black))
    if on_edge(queen) and knight(queen, black):
        return 'F2', sorted(d for d in queen_destinations(king, queen, black)
                            if not on_edge(d) and knight(d, black)
                            and (d % 8 == queen % 8 or d // 8 == queen // 8)
                            and valid(king, d, black))
    follow = sorted(d for d in queen_destinations(king, queen, black)
                    if d != queen and knight(d, black)
                    and not crosses(queen, d, black) and valid(king, d, black))
    if follow:
        return 'F3', follow
    rect = cage(king, queen, black)
    return 'F4', sorted(d for d in king_destinations(king, queen, black)
                        if rect is not None and not inside(d, rect))


def phase_four(king, queen, black, band):
    rect = cage(king, queen, black)
    steps = [d for d in king_destinations(king, queen, black)
             if rect is not None and not inside(d, rect)]
    on_band = sorted(d for d in steps if d in band)
    if on_band:
        return 'T1', on_band
    distance = lambda square: min(king_distance(square, t) for t in band)
    here = distance(king)
    closer = sorted(d for d in steps if distance(d) < here)
    if closer:
        return 'T2', closer
    return 'T3', sorted(d for d in steps if distance(d) == here)


def instructed(king, queen, black, phase):
    """The document's rule and every move it permits, for a remembered phase."""
    if phase == 'Quick':
        return 'Z1', sorted(mates(king, queen, black))
    band = target_band(king, queen, black)
    if phase == 'Mate' or (band and king in band):
        return 'M1', sorted(mates(king, queen, black))
    if band:
        return phase_four(king, queen, black, band)
    if phase == 'BuildCage' and not valid(king, queen, black):
        return phase_one(king, queen, black)
    if phase in ('BuildCage', 'ReachKnightDistance') and not knight(queen, black):
        return phase_two(king, queen, black)
    return phase_three(king, queen, black)


# --------------------------------------------------------------------------
# The exported graph.
# --------------------------------------------------------------------------

scratch = tempfile.TemporaryDirectory(prefix='review10-')
graph_path = Path(scratch.name) / 'graph.tsv'
with graph_path.open('w') as stream:
    subprocess.run([str(root / 'target/release/kqk_daniel'), 'graph'], stdout=stream, check=True)

nodes, rules, choices, value = {}, defaultdict(set), defaultdict(set), {}
successors = defaultdict(list)
source = None
with graph_path.open() as stream:
    for row in stream:
        field = row.rstrip('\n').split('\t')
        if field[0] == 'source':
            source = field[1]
        elif field[0] == 'node':
            index = int(field[1])
            board = chess.Board(field[5])
            nodes[index] = (board.king(True),
                            next(iter(board.pieces(chess.QUEEN, True))),
                            board.king(False),
                            re.search(r'phase: (.+?) \}', field[6]).group(1),
                            field[2] == '1', field[3] == '1')
            value[index] = None if field[4] == '-' else int(field[4])
        elif field[0] == 'edge':
            index = int(field[1])
            rules[index].add(field[6].split()[0])
            choices[index].add(field[3])
            if field[5] != '-':
                successors[index].append((field[3], int(field[5])))

print(f'graph: source {source}, {len(nodes)} states, '
      f'{sum(len(c) for c in choices.values())} distinct White choices')
rule_of = {i: next(iter(rules[i])) for i in nodes}

# 1 -- every state supplies a move, and the document agrees with the code.
print(f'1. states with no instructed move: {sum(1 for i in nodes if not choices[i])}; '
      f'failed: {sum(1 for i in nodes if nodes[i][5])}; '
      f'unresolved: {sum(1 for i in nodes if value[i] is None)}')

mismatch = []
for index, (king, queen, black, phase, _root, _failed) in nodes.items():
    rule, moves = instructed(king, queen, black, phase)
    mine = {chess.square_name(queen if rule in ('T1', 'T2', 'T3', 'F4') else king)
            + chess.square_name(d) for d in moves}
    mine = {(chess.square_name(king) if rule in ('T1', 'T2', 'T3', 'F4')
             else chess.square_name(queen)) + chess.square_name(d) for d in moves}
    if rule in ('Z1', 'M1'):
        mine = set()
        for d in moves:
            for origin in (king, queen):
                if chess.Move(origin, d) in position(king, queen, black).legal_moves:
                    mine.add(chess.square_name(origin) + chess.square_name(d))
    if rule != rule_of[index] or mine != choices[index]:
        mismatch.append((index, king, queen, black, phase, rule, sorted(mine),
                         rule_of[index], sorted(choices[index])))
print(f'2. states where the document and the implementation differ: {len(mismatch)}')
for row in mismatch[:5]:
    index, king, queen, black, phase, rule, mine, theirs, played = row
    name = chess.square_name
    print(f'      K{name(king)} Q{name(queen)} k{name(black)} [{phase}]: '
          f'document {rule} {mine}; code {theirs} {played}')

# 3 -- choices per rule: where the document implies one move and more exist.
spread = defaultdict(Counter)
for index in nodes:
    spread[rule_of[index]][len(choices[index])] += 1
print('3. choices per rule:')
for rule in sorted(spread, key=lambda r: (PHASE_OF[r], r)):
    print(f'      {rule}: {dict(sorted(spread[rule].items()))}')

# 4 -- the per-rule continuations against the final cage appearing early.
CONTINUATION = {'C1': 'phase two', 'C2': 'C1', 'C3': 'C1',
                'K1': 'phase three', 'K2': 'phase four if final cage, else K1',
                'F1': 'phase four', 'F2': 'F1',
                'F3': 'phase four if final cage, else F1', 'F4': 'F1'}
early = Counter()
for index, (king, queen, black, _phase, _root, _failed) in nodes.items():
    rule = rule_of[index]
    if rule not in CONTINUATION:
        continue
    for uci in choices[index]:
        move = chess.Move.from_uci(uci)
        nk = move.to_square if move.from_square == king else king
        nq = move.to_square if move.from_square == queen else queen
        if final_cage(nk, nq, black) is not None:
            early[rule] += 1
print('4. moves that leave a final cage, by rule:', dict(sorted(early.items())))
print('      the document sends these to phase four only from K2, F1 and F3:',
      {r: n for r, n in sorted(early.items()) if r not in ('K2', 'F1', 'F3')} or 'no others')

# 5 -- F1 and F2: availability, uniqueness, and the conditions the document omits.
f1_states = [i for i in nodes if rule_of[i] == 'F1']
f2_states = [i for i in nodes if rule_of[i] == 'F2']
f1_final = sum(1 for i in f1_states for uci in choices[i]
               if final_cage(nodes[i][0], chess.Move.from_uci(uci).to_square, nodes[i][2]))
f1_offsets = Counter()
for i in f1_states:
    king, queen, black, *_ = nodes[i]
    px, py = xy(black)
    f1_offsets[tuple(sorted((abs((queen % 8) - px), abs((queen // 8) - py))))] += 1
print(f'5. F1: {len(f1_states)} states, '
      f'{sum(len(choices[i]) for i in f1_states)} moves, {f1_final} leaving the final cage; '
      f'queen offsets from the corner {dict(f1_offsets)}')
f2_shrink = all(cage_size(nodes[i][0], chess.Move.from_uci(uci).to_square, nodes[i][2])
                < cage_size(*nodes[i][:3])
                for i in f2_states for uci in choices[i])
print(f'   F2: {len(f2_states)} states, all unique: '
      f'{all(len(choices[i]) == 1 for i in f2_states)}, all strictly shrinking: {f2_shrink}')

# 6 -- F4's claim: every king step lets the queen move again after any Black reply.
f4_states = [i for i in nodes if rule_of[i] == 'F4']
queen_again = again_total = 0
for i in f4_states:
    for uci, child in successors[i]:
        again_total += 1
        if rule_of[child] in ('F1', 'F2', 'F3', 'T1', 'T2', 'T3', 'M1'):
            queen_again += 1
print(f'6. F4: {len(f4_states)} states, {sum(len(choices[i]) for i in f4_states)} king moves; '
      f'of {again_total} resulting positions, {queen_again} let the queen move again '
      f'(or have reached the final cage)')
consecutive = Counter()
for i in f4_states:
    for _uci, child in successors[i]:
        if rule_of[child] == 'F4':
            consecutive[i] += 1
print(f'   states whose king step can be followed by another king march: {len(consecutive)}')

# 7 -- phase bounds.
sys.setrecursionlimit(1 << 16)
longest = {}


def run(index, phase):
    if (index, phase) in longest:
        return longest[(index, phase)]
    longest[(index, phase)] = 0
    best = 1
    for _uci, child in successors[index]:
        if PHASE_OF[rule_of[child]] == phase:
            best = max(best, 1 + run(child, phase))
    longest[(index, phase)] = best
    return best


print('7. longest run of consecutive White moves inside a phase:')
for phase in (1, 2, 3, 4):
    runs = [run(i, phase) for i in nodes if PHASE_OF[rule_of[i]] == phase]
    print(f'      phase {phase}: {len(runs)} states, longest {max(runs) if runs else 0}')

# 8 -- the new validity wording against the retired one.
differ = Counter()
placements = 0
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    if cage(king, queen, black) is None:
        continue
    placements += 1
    free = unattacked_in_walls(king, queen, black)
    if valid(king, queen, black) != (len(free) >= 2):
        differ[(valid(king, queen, black), len(free))] += 1
print(f'8. {placements} cage placements: "cage size greater than two" versus the retired '
      f'"two unattacked squares": {dict(differ) or "identical"}')
sizes = Counter()
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    size = cage_size(king, queen, black)
    if size is not None and size <= 2:
        sizes[size] += 1
print(f'   invalid placements by cage size: {dict(sorted(sizes.items()))}')

# 9 -- the final cage still has one shape; the band table.
shapes = Counter()
bands = defaultdict(set)
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    if position(king, queen, black).is_check():
        continue
    pair = final_cage(king, queen, black)
    if pair is None:
        continue
    place, other = pair
    px, py = xy(place)
    fx, fy = (1 if px == 0 else -1), (1 if py == 0 else -1)
    offset = (((queen % 8) - px) * fx, ((queen // 8) - py) * fy)
    along = (((other % 8) - px) * fx, ((other // 8) - py) * fy)
    if along == (1, 0):
        offset = (offset[1], offset[0])
    shapes[offset] += 1
    shape = 'rank' if place // 8 == other // 8 else 'file'
    bands[(chess.square_name(place), shape)].add(
        (tuple(chess.square_name(s) for s in target_band(king, queen, black)),
         chess.square_name(queen)))
print(f'9. final-cage queen offsets from the corner, normalised: {dict(shapes)}')
documented = {('a1', 'rank'): ('a3', 'b3', 'c3'), ('a1', 'file'): ('c1', 'c2', 'c3'),
              ('a8', 'rank'): ('a6', 'b6', 'c6'), ('a8', 'file'): ('c6', 'c7', 'c8'),
              ('h1', 'rank'): ('f3', 'g3', 'h3'), ('h1', 'file'): ('f1', 'f2', 'f3'),
              ('h8', 'rank'): ('f6', 'g6', 'h6'), ('h8', 'file'): ('f6', 'f7', 'f8')}
agree = all({b for b, _q in bands[key]} == {tuple(sorted(documented[key]))}
            for key in bands)
print(f'   all eight documented bands reproduced: {agree and len(bands) == 8}')

# 10 -- phase four cannot break the final cage.
broken = 0
for index, (king, queen, black, *_rest) in nodes.items():
    if rule_of[index] not in ('T1', 'T2', 'T3'):
        continue
    for uci in choices[index]:
        move = chess.Move.from_uci(uci)
        nk = move.to_square if move.from_square == king else king
        if final_cage(nk, queen, black) is None:
            broken += 1
print(f'10. phase-four king moves that destroy the final cage: {broken}')

# 11 -- scope of F1 outside the method's own path.
scope = Counter()
pointless = 0
for king, queen, black in product(range(64), repeat=3):
    if len({king, queen, black}) != 3 or adjacent(king, black):
        continue
    if position(king, queen, black).is_check() or not corner(black):
        continue
    if not valid(king, queen, black) or final_cage(king, queen, black):
        continue
    here = edge_distance(queen)
    steps = [d for d in queen_destinations(king, queen, black)
             if manhattan(queen, d) == 1 and edge_distance(d) < here and valid(king, d, black)]
    scope[len(steps)] += 1
    if len(steps) == 1 and final_cage(king, steps[0], black) is None:
        pointless += 1
print(f'11. F1 over all legal valid non-final cages with Black in a corner: '
      f'{dict(sorted(scope.items()))} steps; {pointless} unique steps that do not finish')

# 12 -- checks given before the mate.
checks = Counter()
for index, (king, queen, black, *_rest) in nodes.items():
    for uci in choices[index]:
        move = chess.Move.from_uci(uci)
        nk = move.to_square if move.from_square == king else king
        nq = move.to_square if move.from_square == queen else queen
        board = position(nk, nq, black, white_to_move=False)
        if board.is_check() and list(board.legal_moves):
            checks[rule_of[index]] += 1
print(f'12. non-mating checks by rule: {dict(sorted(checks.items()))}')
```

