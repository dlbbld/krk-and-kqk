# Review exchange

Review of the adjacency-based phase two (K1/K2/K3). No defect; four small items. Figures agree with kqk-knight-adjacent-finish-adoption.md.

Repository `https://github.com/dlbbld/krk-and-kqk.git`, branch `further-grinding`, commit `2609c4d` (uncommitted changes present).
Implementation source identity `4551d43e2955e6a7`.

Everything below is inlined verbatim. The same files exist in the repository at the paths given. To reproduce the measurements:

```bash
cargo build --release --bins
./target/release/kqk_daniel audit
python tests/evidence_harness.py
```

## Contents

- `review/review11.md` (9,461 bytes)
- `review/review11_check.py` (12,940 bytes)

## `review/review11.md`

```markdown
# Review of b7c7c66 — adjacency instead of area in phase two

Reviewed 12 October 2026 at Daniel's request, on commit **b7c7c66** of branch
`further-grinding`, "Adopt adjacency-based KQK preparation with K3 final cage".
Runtime source identity **`4551d43e2955e6a7`**. Scope: **the change** — phase
two's K1/K2/K3, the `ContinuePreparation` continuation, and everything they
touch. The rest of the method was re-derived in [review10.md](review10.md) and
is only re-checked here where this change could have disturbed it.

[review11_check.py](review11_check.py) implements the instructions from
`docs/kqk-cage-knight-method.md` alone — including the new adjacency test and
the new continuation — and compares them with the implementation over the whole
reachable domain. Two figures come from throw-away builds and are named as such.

**This review does not count towards the publication gate's two independent AI
reviews.**

**What was run.** `cargo test --all-targets` (58 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `kqk_daniel audit`, `graph`, `moves`,
`band`, `review11_check.py`, and one patched build to price a design choice.

## Verdict

**The change is sound, and cheaper than it looks.** Dropping the
smallest-cage requirement costs **nothing in the worst case** — the maximum
stays at 32 White moves — and **0.063 moves on average**. In exchange, the
hardest thing phase two asked of a player is gone: no areas to compare, no
counting. "Is my queen's file next to his file, or my rank next to his rank"
is a glance.

**The document and the implementation agree everywhere**: all **193,772**
states and **520,928** White choices, against an implementation written from
the document's words. Zero differences, including the new remembered state.

**Every claim the new explanation makes holds.** K2 never reaches knight
distance by itself; K3 is always unique and always has Black in a corner;
phase two's bound is exactly the three moves now stated; the three-move
example is reproduced move for move.

No defect. Four small items below, the first of which is now a one-line change
with a measurable payoff.

## Reproduced

Independently, and in agreement with
[kqk-knight-adjacent-finish-adoption.md](kqk-knight-adjacent-finish-adoption.md)
figure for figure.

| claim | result |
| --- | --- |
| 144,508 / 144,508 starts mate under every choice and reply | reproduced |
| maximum 32 White moves | reproduced |
| mean longest line 14.722672793 | reproduced |
| 193,772 states, 520,928 White choices | reproduced |
| source identity `4551d43e2955e6a7` | `build-id` matches |
| phase two takes at most three White moves, queen only | longest run **3**, every rule a queen move |
| phase one ≤ 3, phase three ≤ 23, phase four ≤ 6 | unchanged by this commit |
| "one pass through the phase's rules always provides a move" | **0** states with no instructed move |
| "K2 cannot itself reach knight distance" | **0** of 33,200 K2 moves reach it |
| "Whenever K3 is reached, Black is in a corner and exactly one queen move creates the final cage" | **2,848** states, Black in a corner in every one, exactly one move in every one |
| K2 permits several moves | 2 to 5 choices, never fewer than two |
| the four phase-two examples | all four reproduce exactly |
| the three-move example `1. Qf5 Kh8 2. Qd7 Kg8 3. Qe7` | K2, K2, K1; `Qe7` does make the final cage g8/h8, band f6/g6/h6 |
| the complete game still mates in 13 | C1, K1, six F3, three T2, T1, M1 |

The cost of the change, against the previous source `296768064c0f1e99`:

| | smallest cage | wall next to Black |
| --- | ---: | ---: |
| mating starts | 144,508 / 144,508 | 144,508 / 144,508 |
| longest line | 32 | **32** |
| mean | 14.659506740 | 14.722672793 |
| phase-two bound | 2 moves | 3 moves |
| states | 171,108 | 193,772 |
| counting required in phase two | yes | **no** |

Also fixed in this commit, and verified: the sentence restoring rule order and
choice is back in "How to perform the instructions", which closes review10's
R10-1 and R10-2 together.

## R11-1 Counting now survives in exactly one place, and can be removed

No rule mentions cage size any more. "Cage size" remains in the Words for one
reason only: to define **Valid cage** as "a cage with a cage size greater than
two". That is now the sole arithmetic in the entire method.

It is removable, and the substitute is exact. Over **all 80,980** cage
placements with the queen safe and our king outside:

> **Valid cage.** A cage is valid unless the queen stands diagonally next to,
> or a knight's move from, the board corner inside the cage.

gives **zero disagreements** with the area test. It is not an approximation but
the same statement: the interior is exactly the queen's two distances from that
corner multiplied, so an area of one or two means those distances are (1,1),
(1,2) or (2,1) — the queen diagonally beside the corner, or a knight's move from
it. Three squares per corner, twelve on the board, and the player never counts.

`kqk-knight-adjacent-finish-adoption.md` calls this "the practical
corner-specific validity explanation … a separate tracked task". It is worth
promoting: with K2's area comparison gone, this is all that stands between the
method and needing no arithmetic anywhere.

## R11-2 Phase two's stated Result is now one of three

The header still reads **Result:** queen knight distance. Phase two can now also
end in the final cage — that is K3's whole purpose, and the explanation says K1
and K2 can do it too. The three continuations are right and the explanation is
honest; it is the one-line Result that has fallen behind. "Queen knight
distance, or the final cage" would cover it.

## R11-3 "one wall next to Black" cannot mean exactly one

K2 says "to a valid cage with one wall next to Black", which can be read as
*exactly* one. It never is: **0 of 33,200** permitted K2 moves put both walls
next to Black, and that is provable rather than lucky — both walls adjacent puts
the queen diagonally beside Black, which leaves an interior of one square and so
no valid cage at all. Reading "a wall" instead of "one wall" removes the
question without changing anything.

## R11-4 K3's guarantee depends on how you arrived

The document scopes it correctly — "Whenever K3 is reached" — and over the 2,848
reachable states it is exact. Over every legal position matching K3's *visible*
condition (a valid non-final cage, the queen not at knight distance, a wall
already next to Black, and no K1 move):

| finishing moves available | positions |
| --- | ---: |
| exactly one | 1,648, of which 16 do not have Black in a corner |
| none | **80**, none with Black in a corner |

Phase two has no rule after K3, so a learner who sets up one of those 80
positions from a diagram finds nothing to play. This is the same class as F1's
scope note in review09, and far smaller — 80 positions against F1's 2,644 — but
it is the second rule whose availability rests on the route rather than on
anything visible. If F1 ever gets its precondition stated in the rule, K3's
"Black is in a corner" belongs there for the same reason.

## R11-5 Skipping the entry check after K2 is almost free

The explanation is explicit that this is deliberate: "After K2, continue directly
with K1, even if Black's reply puts the queen at knight distance; the phase entry
condition is not checked again." It bites in **3,528** of the 22,760
`ContinuePreparation` states, and K1 supplies a move in every one of them, so
there is no dead end — which is what made the same wording unsafe before K3
existed.

Priced on a patched build: re-checking the entry condition instead gives mean
**14.715642041** against the adopted **14.722672793**, with the same 32-move
maximum and the same 193,772 states. Seven thousandths of a move. The
simplification is justified by its own measurement, and the document is right to
state the choice rather than leave it implicit.

## R11-6 Vocabulary left behind by the two definition changes

Validity has been stated by area since `97f4ad4` and will likely be stated by
picture next, but the older wording survives in three places that read like the
criterion rather than an explanation of it:

- the phase-three explanation, "would leave only one unattacked square in the
  cage. Such a cage is invalid";
- the Qc7 example, "a8 is the cage's only unattacked square";
- the phase-three table heading, "Queen positions leaving only one unattacked
  square".

The phase-one explanation's use of "unattacked" is different and should stay:
there it explains *why* a size-two cage fails. The examples heading "Invalid
cage sizes" is the only other surviving mention of cage size.

## Still open from review10

Unaffected by this commit: no Information paragraph for phases three, four and
five (measured again here: 23, 6 and 1 White moves); Z1's list of mates omitting
the queen stepping between the kings (`Qb1` with our king on c1, `Qa2` with it on
a3); "Three squares opposite the final cage" describing a band that is parallel;
and "King distance" now being needed only to define the target band distance.

## What was not checked

The two KRK methods, untouched by this commit. No human play was observed, so
every statement here about ease of play is a prediction — including the central
one, that adjacency is easier than area, which is the change's whole
justification and the one thing measurement cannot confirm.
```

## `review/review11_check.py`

```python
"""Independent checks for review11: the adjacency-based phase two (K1, K2, K3).

Requires python-chess and a release build of `kqk_daniel`. Read-only. Every
figure in `review11.md` comes from here except the two throw-away-build
measurements, which `review11.md` names as such.

The rules below are written from `docs/kqk-cage-knight-method.md` alone,
including the new K2 adjacency test and the ContinuePreparation continuation,
and are then compared with the implementation over the whole reachable domain.

    python review/review11_check.py
"""
import re, subprocess, sys, tempfile
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
import chess

ROOT = Path(__file__).resolve().parents[1]

def xy(s): return s % 8, s // 8
def adj(a, b):
    ax, ay = xy(a); bx, by = xy(b); return max(abs(ax-bx), abs(ay-by)) == 1
def corner(s): return s % 8 in (0, 7) and s // 8 in (0, 7)
def on_edge(s): return s % 8 in (0, 7) or s // 8 in (0, 7)
def knight(a, b):
    ax, ay = xy(a); bx, by = xy(b); return sorted((abs(ax-bx), abs(ay-by))) == [1, 2]
def manhattan(a, b):
    ax, ay = xy(a); bx, by = xy(b); return abs(ax-bx) + abs(ay-by)
def kingdist(a, b):
    ax, ay = xy(a); bx, by = xy(b); return max(abs(ax-bx), abs(ay-by))
def edge_distance(s):
    x, y = xy(s); return min(x, 7-x, y, 7-y)
def wall_next_to(q, b):
    """The document: the queen's file is next to Black's file, or its rank next to his rank."""
    return abs(q % 8 - b % 8) == 1 or abs(q // 8 - b // 8) == 1
def pos(k, q, b, turn=True):
    bd = chess.Board(None)
    bd.set_piece_at(k, chess.Piece(chess.KING, True)); bd.set_piece_at(q, chess.Piece(chess.QUEEN, True))
    bd.set_piece_at(b, chess.Piece(chess.KING, False)); bd.turn = turn; return bd
def interior(q, b):
    qx, qy = xy(q); bx, by = xy(b)
    if qx == bx or qy == by: return None
    return ((0, qx-1) if bx < qx else (qx+1, 7)), ((0, qy-1) if by < qy else (qy+1, 7))
def walls(q, b):
    inner = interior(q, b)
    if inner is None: return None
    (l, r), (bo, t) = inner; qx, qy = xy(q)
    return (min(l, qx), max(r, qx)), (min(bo, qy), max(t, qy))
def inside(s, rect):
    x, y = xy(s); return rect[0][0] <= x <= rect[0][1] and rect[1][0] <= y <= rect[1][1]
@lru_cache(None)
def cage(k, q, b):
    rect = walls(q, b)
    if rect is None or inside(k, rect): return None
    if adj(q, b) and not adj(q, k): return None
    return rect
@lru_cache(None)
def size(k, q, b):
    if cage(k, q, b) is None: return None
    (l, r), (bo, t) = interior(q, b); return (r-l+1) * (t-bo+1)
@lru_cache(None)
def valid(k, q, b):
    s = size(k, q, b); return s is not None and s > 2
@lru_cache(None)
def replies(k, q, b):
    bd = pos(k, q, b, False)
    return tuple((m.to_square, bd.is_capture(m)) for m in bd.legal_moves)
@lru_cache(None)
def final_cage(k, q, b):
    if not valid(k, q, b): return None
    r = replies(k, q, b)
    if len(r) != 1 or r[0][1]: return None
    o = r[0][0]
    if manhattan(b, o) != 1 or replies(k, q, o) != ((b, False),): return None
    if corner(b): return b, o
    if corner(o): return o, b
    return None
def band(k, q, b):
    pair = final_cage(k, q, b)
    if pair is None: return None
    c, o = pair; x, y = xy(c)
    dx = 2 if x == 0 else -2; dy = 2 if y == 0 else -2
    if x == o % 8:
        return tuple(sorted(((x+dx)+8*y, (x+dx)+8*(o//8), (x+dx)+8*(y+dy))))
    return tuple(sorted((x+8*(y+dy), (o%8)+8*(y+dy), (x+dx)+8*(y+dy))))
def crosses(o, n, b):
    return not (((o % 8 > b % 8) == (n % 8 > b % 8)) and ((o // 8 > b // 8) == (n // 8 > b // 8)))
def qmoves(k, q, b):
    return [m.to_square for m in pos(k, q, b).legal_moves if m.from_square == q]
def kmoves(k, q, b):
    return [m.to_square for m in pos(k, q, b).legal_moves if m.from_square == k]
def mates(k, q, b):
    out = []
    for m in pos(k, q, b).legal_moves:
        nk = m.to_square if m.from_square == k else k
        nq = m.to_square if m.from_square == q else q
        if pos(nk, nq, b, False).is_checkmate(): out.append(m)
    return out

def phase_one(k, q, b):
    build = [d for d in qmoves(k, q, b) if valid(k, d, b)]
    if build: return 'C1', sorted(build)
    def empty_edge(s):
        return any((s % 8 == e and k % 8 != e and b % 8 != e)
                   or (s // 8 == e and k // 8 != e and b // 8 != e) for e in (0, 7))
    if not (corner(q) or empty_edge(q)):
        return 'C2', sorted(d for d in qmoves(k, q, b) if empty_edge(d) and not adj(d, b))
    return 'C3', sorted(d for d in qmoves(k, q, b) if corner(d) and not adj(d, b))

def phase_two(k, q, b):
    kept = [d for d in qmoves(k, q, b) if not crosses(q, d, b) and valid(k, d, b)]
    reach = sorted(d for d in kept if knight(d, b))
    if reach: return 'K1', reach
    if not wall_next_to(q, b):
        return 'K2', sorted(d for d in kept if wall_next_to(d, b))
    return 'K3', sorted(d for d in qmoves(k, q, b) if final_cage(k, d, b))

def phase_three(k, q, b):
    if corner(b):
        here = edge_distance(q)
        return 'F1', sorted(d for d in qmoves(k, q, b)
                            if manhattan(q, d) == 1 and edge_distance(d) < here and valid(k, d, b))
    if on_edge(q) and knight(q, b):
        return 'F2', sorted(d for d in qmoves(k, q, b)
                            if not on_edge(d) and knight(d, b)
                            and (d % 8 == q % 8 or d // 8 == q // 8) and valid(k, d, b))
    follow = sorted(d for d in qmoves(k, q, b)
                    if d != q and knight(d, b) and not crosses(q, d, b) and valid(k, d, b))
    if follow: return 'F3', follow
    rect = cage(k, q, b)
    return 'F4', sorted(d for d in kmoves(k, q, b) if rect is not None and not inside(d, rect))

def phase_four(k, q, b, bd):
    rect = cage(k, q, b)
    steps = [d for d in kmoves(k, q, b) if rect is not None and not inside(d, rect)]
    on = sorted(d for d in steps if d in bd)
    if on: return 'T1', on
    dist = lambda s: min(kingdist(s, t) for t in bd)
    here = dist(k)
    closer = sorted(d for d in steps if dist(d) < here)
    if closer: return 'T2', closer
    return 'T3', sorted(d for d in steps if dist(d) == here)

def instructed(k, q, b, phase):
    if phase == 'Quick': return 'Z1', [m for m in mates(k, q, b)]
    bd = band(k, q, b)
    if phase == 'Mate' or (bd and k in bd): return 'M1', [m for m in mates(k, q, b)]
    if bd: return phase_four(k, q, b, bd)
    if phase == 'ContinuePreparation': return phase_two(k, q, b)
    if phase == 'BuildCage' and not valid(k, q, b): return phase_one(k, q, b)
    if phase in ('BuildCage', 'ReachKnightDistance') and not knight(q, b): return phase_two(k, q, b)
    return phase_three(k, q, b)

scratch = tempfile.TemporaryDirectory()
gp = Path(scratch.name) / 'g.tsv'
with gp.open('w') as s:
    subprocess.run([str(ROOT / 'target/release/kqk_daniel'), 'graph'], stdout=s, check=True)
nodes, rules, choices, succ, value = {}, defaultdict(set), defaultdict(set), defaultdict(list), {}
with gp.open() as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            i = int(f[1]); bo = chess.Board(f[5])
            nodes[i] = (bo.king(True), next(iter(bo.pieces(chess.QUEEN, True))), bo.king(False),
                        re.search(r'phase: (.+?) \}', f[6]).group(1), f[5])
            value[i] = None if f[4] == '-' else int(f[4])
        elif f[0] == 'edge':
            i = int(f[1]); rules[i].add(f[6].split()[0]); choices[i].add(f[3])
            if f[5] != '-': succ[i].append(int(f[5]))
rule_of = {i: next(iter(rules[i])) for i in nodes}
print(f"graph: {len(nodes)} states, {sum(len(c) for c in choices.values())} White choices")
print(f"states with no instructed move: {sum(1 for i in nodes if not choices[i])}; "
      f"unresolved: {sum(1 for i in nodes if value[i] is None)}")

bad = []
for i, (k, q, b, phase, fen) in nodes.items():
    rule, moves = instructed(k, q, b, phase)
    if rule in ('Z1', 'M1'):
        mine = {chess.square_name(m.from_square) + chess.square_name(m.to_square) for m in moves}
    elif rule in ('T1', 'T2', 'T3', 'F4'):
        mine = {chess.square_name(k) + chess.square_name(d) for d in moves}
    else:
        mine = {chess.square_name(q) + chess.square_name(d) for d in moves}
    if rule != rule_of[i] or mine != choices[i]:
        bad.append((fen, phase, rule, sorted(mine), rule_of[i], sorted(choices[i])))
print(f"states where the document and the implementation differ: {len(bad)}")
for row in bad[:5]:
    print(f"   {row[0]} [{row[1]}]: document {row[2]} {row[3]}; code {row[4]} {row[5]}")

spread = defaultdict(Counter)
for i in nodes: spread[rule_of[i]][len(choices[i])] += 1
print("choices per rule:")
for r in sorted(spread): print(f"   {r}: {dict(sorted(spread[r].items()))}")

# the claims in the phase-two explanation
k3 = [i for i in nodes if rule_of[i] == 'K3']
print(f"K3 states: {len(k3)}; Black in a corner in all of them: "
      f"{all(corner(nodes[i][2]) for i in k3)}; exactly one move in all: "
      f"{all(len(choices[i]) == 1 for i in k3)}")
k2 = [i for i in nodes if rule_of[i] == 'K2']
print(f"K2 states: {len(k2)}; any K2 move itself at knight distance: "
      f"{sum(1 for i in k2 for u in choices[i] if knight(chess.parse_square(u[2:4]), nodes[i][2]))}")
print(f"   K2 states with no move at all: {sum(1 for i in k2 if not choices[i])}")
GROUP = {'Z1':0,'C1':1,'C2':1,'C3':1,'K1':2,'K2':2,'K3':2,'F1':3,'F2':3,'F3':3,'F4':3,
         'T1':4,'T2':4,'T3':4,'M1':5}
sys.setrecursionlimit(1 << 16); longest = {}
def run(i, g):
    if (i, g) in longest: return longest[(i, g)]
    longest[(i, g)] = 0; best = 1
    for c in succ[i]:
        if GROUP[rule_of[c]] == g: best = max(best, 1 + run(c, g))
    longest[(i, g)] = best; return best
for g in (1, 2, 3, 4):
    runs = [run(i, g) for i in nodes if GROUP[rule_of[i]] == g]
    print(f"   phase {g}: {len(runs)} states, longest run {max(runs) if runs else 0}")

# --------------------------------------------------------------------------
# What the document claims about K2 and K3, and how far it holds.
# --------------------------------------------------------------------------

def both_walls(q, b):
    return abs(q % 8 - b % 8) == 1 and abs(q // 8 - b // 8) == 1


both = sum(1 for i in nodes if rule_of[i] == 'K2' for u in choices[i]
           if both_walls(chess.parse_square(u[2:4]), nodes[i][2]))
print(f"K2 moves putting both walls next to Black: {both} of "
      f"{sum(len(choices[i]) for i in nodes if rule_of[i] == 'K2')}")

cont = [i for i in nodes if nodes[i][3] == 'ContinuePreparation']
at_kd = [i for i in cont if knight(nodes[i][1], nodes[i][2])]
print(f"ContinuePreparation states: {len(cont)}; queen already at knight distance in "
      f"{len(at_kd)}, where the rule applied is "
      f"{dict(Counter(rule_of[i] for i in at_kd))}")

scope = Counter()
corner_split = Counter()
for k, q, b in product(range(64), repeat=3):
    if len({k, q, b}) != 3 or adj(k, b):
        continue
    if pos(k, q, b).is_check():
        continue
    if not valid(k, q, b) or final_cage(k, q, b) or knight(q, b):
        continue
    if not wall_next_to(q, b):
        continue
    reachable_by_k1 = any(knight(d, b) and not crosses(q, d, b) and valid(k, d, b)
                          for d in qmoves(k, q, b))
    if reachable_by_k1:
        continue
    n = sum(1 for d in qmoves(k, q, b) if final_cage(k, d, b))
    scope[n] += 1
    corner_split[(corner(b), n)] += 1
print(f"K3's visible condition over every legal position: final-cage moves available "
      f"{dict(sorted(scope.items()))}; (Black in a corner, moves) {dict(sorted(corner_split.items()))}")

# the four documented phase-two examples
S = chess.parse_square
examples = [
    ('a1', 'b1', 'd4', 'K1', ['b3', 'c2']),
    ('a1', 'b1', 'g4', 'K2', ['b3', 'd3', 'f1']),
    ('a1', 'c1', 'f6', 'K2', ['c5', 'e1', 'e3']),
    ('d6', 'h7', 'a8', 'K3', ['d7']),
]
print("the documented phase-two examples:")
for wk, wq, bk, rule, moves in examples:
    got_rule, got = phase_two(S(wk), S(wq), S(bk))
    names = sorted(chess.square_name(d) for d in got)
    ok = got_rule == rule and names == sorted(moves)
    print(f"   K{wk} Q{wq} k{bk}: {got_rule} {names}  matches the document: {ok}")

# cage size is now used by nothing but validity, and that test needs no counting
mismatch = 0
for k, q, b in product(range(64), repeat=3):
    if len({k, q, b}) != 3 or adj(k, b):
        continue
    if cage(k, q, b) is None:
        continue
    rect = walls(q, b)
    corner_file = 0 if interior(q, b)[0][0] == 0 else 7
    corner_rank = 0 if interior(q, b)[1][0] == 0 else 7
    offset = sorted((abs(q % 8 - corner_file), abs(q // 8 - corner_rank)))
    geometric = offset not in ([1, 1], [1, 2])
    if geometric != valid(k, q, b):
        mismatch += 1
print('"cage size greater than two" versus the corner picture (queen diagonally')
print(f'next to, or a knight move from, the enclosed corner): {mismatch} disagreements')
```

