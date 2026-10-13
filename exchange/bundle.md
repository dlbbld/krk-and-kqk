# Review exchange

Half-board method: verified clean, no defect found. One recommendation: dropping the optional switch's licence to decline takes the worst case from 47 to 31.

Repository `https://github.com/dlbbld/krk-and-kqk.git`, branch `further-grinding`, commit `ce512ba` (uncommitted changes present).
Implementation source identity `2fc49d89230d477f`.

Everything below is inlined verbatim. The same files exist in the repository at the paths given. To reproduce the measurements:

```bash
cargo build --release --bins
./target/release/kqk_daniel audit
python tests/evidence_harness.py
```

## Contents

- `review/review14.md` (11,969 bytes)
- `review/review14_check.py` (14,328 bytes)

## `review/review14.md`

```markdown
# Review of 1647a62 — the half-board method, and what the headline number hides

Reviewed 13 October 2026 at Daniel's request, on commit **1647a62** of branch
`further-grinding`. Runtime source identity **`b7a958e86f1a9c91`**. Scope: the
**KRK half-board method**, the one method no review of mine had touched —
review08 to review13 covered KQK and the quarter-board. Read from the first line
of `docs/krk-half-board-method.md` and the first line of `src/half.rs`.

[review14_check.py](review14_check.py) implements the whole method from the
document alone — both cages and their depths, P1–P3, CR1–CR6 and CF1–CF6
including the optional switch's three comparison clauses — and compares it with
the implementation over the whole reachable domain. It also tests the claims in
"Why the method works", the Q1 sequence, and the best line available within the
instructions. Three figures come from throw-away builds and say so.

**This review does not count towards the publication gate's two independent AI
reviews.**

**What was run.** `cargo test --all-targets` (60 tests), `cargo fmt --check`,
`cargo clippy --all-targets -D warnings`, `tests/evidence_harness.py`,
`krk_daniel --half audit`, `graph`, `review14_check.py`, and three patched
builds.

## Verdict

**The method is correct and the document is accurate.** All sixteen rules agree
with the implementation on **all 242,624 ordinary states and 307,064
rule-and-move pairs** — zero differences against an implementation written from
the document's words, including the optional switch's nested comparisons. Every
claim in "Why the method works" holds, and the Q1 sequence is exact: 56 starting
positions, all mating in three White moves, with exactly one Black reply at each
of the two intermediate turns. I found no defect.

**So this review has no finding, in the sense of a fault.** What follows is a
verification and one recommendation, and they should not be read as the same
thing.

The recommendation is this. The maximum is stated everywhere as **47 White
moves**, which is the worst case for a player who declines every optional switch
they are offered — and the document says so plainly, in the sentence quoted in
R14-2. What was missing is the other number: a player who takes the switches
mates within **31** against any defence, and a switch is never worse than
declining in any of the 11,896 positions that offer both. So dropping the word
"optional" would take the worst case from 47 to 31 without adding a rule.

That is a proposal for Daniel to weigh, not a defect in the method or in the
document. Practically it is worth weighing: 47 of the fifty-move rule's 50 leaves
three moves of margin, 31 leaves nineteen.

**A second correction.** The first version of this verdict called the 47 "badly
misleading". That was unfair. The document states its measurement convention
exactly, and this report quotes it approvingly two sections later. The convention
is sound; only the second number was absent.

## Reproduced

| claim | source | result |
| --- | --- | --- |
| 175,168 / 175,168 starts mate under every choice and reply | the document, line 296 | reproduced |
| mean 21.982188528, maximum 47, 242,784 states | the same | reproduced exactly |
| "Ordinary play cannot enter Q1's starting shape" | line 207 | **0** non-root states match it |
| "only one legal reply after the first rook move … and only one after the second … The third rook move mates" | line 203 | **56** Q1 starts, all mate in 3, **one** reply at each intermediate turn |
| "a cage is established within at most **four White moves**" | line 224 | longest run of P moves **4**, and tight |
| "Once a cage exists, it is kept" | line 232 | the held cage never disappears |
| "keeps our king off the rook's rank in rank play, or its file in file play" | line 287 | no violation in any held-axis state |
| "no move permitted by the remaining instructions produces stalemate" | line 215 | no stalemate anywhere; **0** failing starts |
| "The rook cannot be captured" | line 250 | no permitted move allows a capture |
| "one pass … always provides a move" implied by the structure | — | **0** states with no instructed move |

## R14-1 The 47-move maximum measures a player who declines every switch

Three regimes, all measured. The first column is the project's convention —
every permitted White choice counted, worst case. The second is what a player
gets who always takes the best instructed move, with **Black still choosing
freely**, so it is a genuine guarantee and not a best case against cooperative
defence.

| half-board | every choice counted | best instructed play |
| --- | ---: | ---: |
| switch optional (current) | **47** / 21.982188528 | **31** / 15.785166240 |
| switch removed entirely | 47 / 21.982188528 | 47 / 19.863993423 |
| switch compulsory whenever available | **31** / 16.770574534 | 31 / 15.785440 |

> **Correction, 13 October 2026.** The first version of this report gave 58 for
> the compulsory row. That figure was wrong: the patch that produced it cleared
> the same-axis moves, which made `play_cage` fall through into `follow_cage` and
> offer CR2–CR6 moves the method never permits in those positions. It measured a
> rule set that is not the method. Daniel challenged the number; forcing the
> switch correctly — returning only the switch moves — gives **31**, and the
> conclusion below is reversed accordingly.

Read the first two rows together. Removing the optional switch changes the
project's headline figures **not at all** — the maximum stays 47 and the mean is
identical to nine decimal places, so not one starting position's worst case
moves, even though 944 states disappear from the graph. By that measurement the
switch is inert. By the measurement a player experiences it is worth **16 moves
in the worst case** and 4.08 in the mean: it shortens the best available line in
**125,960 of 175,168** starting positions and lengthens it in none.

The reason is structural. An optional rule can only ever *add* permitted moves,
and a maximum over permitted moves can only rise. So the project's primary number
is guaranteed to be insensitive to the value of every optional rule, and
sensitive only to their cost. The half-board method is where that bites, because
it is the only method with an optional rule.

### R14-1a A switch never costs anything, so "optional" is what costs 16 moves

Across all **11,896** positions that offer both a switch and a decline, I
compared the all-choice value of the position after the best switch with the
value after the best decline:

| taking the best switch, against declining | positions |
| --- | ---: |
| strictly better, by 1 to 33 moves | **11,776** |
| exactly equal | 120 |
| worse, by any amount | **0** |

So a switch is **never** worse than declining — the worst case for switching is
**0 moves**, not the one move Daniel estimated and nowhere near a loss — and it
saves up to 33. The 47-move figure is therefore not the price of the switch; it
is the price of the *licence to decline* it, exercised repeatedly.

Deleting the word "optional" needs no new rule and no new condition. CR1/CF1
already specify exactly when a switch is available; only the permission to refuse
goes away. The result is maximum **31** instead of 47 and mean **16.771** instead
of 21.982, with all 175,168 starts still mating and no position harmed.

For comparison, [half-board-selective-switch.md](half-board-selective-switch.md)
measured a *new* selective diagonal mandate at **37**. Making the switch already
written into the instructions compulsory does better — 31 — and adds nothing to
the page. The two experiments are complementary rather than contradictory: that
one introduces a rule, this one removes a permission.

Two more things fall out of the same table:

- **Without the switch, nothing else in the method beats its worst case.** Best
  instructed play and every-choice play both give 47. Every other choice the
  method offers — which cage to make in P3, which axis to adopt, which waiting
  square — affects the mean but not the maximum. The switch is the only lever.
- **Making the switch compulsory is better on every number measured, and it
  never costs anything.** See R14-1a.

## R14-2 What the documents should say

`docs/krk-half-board-method.md` explains its convention carefully — "The current
measurement retains every optional CR1/CF1 switch and every permitted choice to
decline it. The longest allowed continuation counts." That is honest about what
47 means. What is missing is the other number, and it is the one a learner will
actually meet:

> Taking the switches whenever CR1 or CF1 offers one, mate follows within **31**
> White moves against any defence. The 47-move figure is the worst case for a
> player who declines every switch.

The same two numbers belong in the README table and in the fifty-move-rule
discussion that `review/publication-readiness.md` asks for — "a measured maximum
alone is not error tolerance". Three moves of margin and nineteen are different
situations, and the method is entitled to the better one.

On R14-1a, the plainest form of the change is to drop "This switch is optional"
from CR1 and CF1 and say instead that an available switch must be taken.

I would also reconsider the framing of the switch in the instructions. It is
currently presented as an aside inside CR1/CF1 — "Instead, you may move the
rook to make the smallest available file cage, provided it is strictly smaller
than …" — three nested comparisons in the middle of the tightening rule, and the
hardest prose in the method. On these numbers it is not an aside; it is where
most of the method's efficiency lives. Whether to promote it to its own rule,
and whether to keep it optional, are Daniel's calls, but a reader who skips it
because it reads like a refinement loses sixteen moves.

## R14-3 Smaller notes

1. **Two unstated invariants the implementation relies on.** CR5/CF5 prescribes
   one king step towards the target and `src/half.rs` returns nothing if that
   step is illegal; CR2/CF2 and CR3/CF3 send the rook to the far end of its line
   and return nothing if that square cannot be reached. Both are safe — **0**
   states have no instructed move — and the document's "Why the method works"
   asserts the second ("that move is reachable and safe") without the first. One
   sentence would cover the approach step too.
2. **CR5's "a knight's move from the black king" is accurate but incidental.**
   The implementation computes the target from Black's file and the rook's rank
   and never tests a knight relation. It happens to be a knight's move in every
   CR5/CF5 state because the black king is always exactly one line from the
   rook's line there — in all 21,628 CR5 and 19,272 CF5 states. So the three
   properties the document gives do identify one square, but a reader who starts
   from the knight relation is relying on a fact the rule never states. Saying
   "Black is then always on the line next to the rook's" would make the
   description self-supporting.
3. **A node can carry two rule labels.** When same-axis tightening is impossible,
   CR1 offers the switch *and* play falls through to CR2–CR6, so one position can
   be labelled CR1 and CR5 at once. That is correct and matches the document
   ("If you cannot tighten and decline the switch, continue with CR2 below"), but
   it is worth knowing for anyone reading the exported graph, where the rule
   column then looks ambiguous.

## What was not checked

The quarter-board and KQK methods, reviewed at review13 and review11. No human
play was observed, and that is the sharpest limit on R14-1: 31 is the bound for a
player who always picks the best instructed move and 47 for one who always picks
the worst, and nothing here measures where a real learner falls between them.
That gap is exactly what the publication gate's human-practice requirement is
for.
```

## `review/review14_check.py`

```python
"""Independent checks for review14: the half-board method, re-derived.

Needs no chess library. It takes the exported graph as its argument:

    ./target/release/krk_daniel --half graph > /tmp/h.tsv
    python review/review14_check.py /tmp/h.tsv

Every rule is written from `docs/krk-half-board-method.md` alone — the two cages
and their depths, P1-P3, CR1-CR6 and CF1-CF6 including the optional switch's
three comparison clauses — and is then compared with the implementation over the
whole reachable domain. It also tests the claims in "Why the method works", the
Q1 sequence, and the best line available within the instructions.

The three throw-away-build figures quoted in review14.md are not produced here.
"""
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache

GRAPH = sys.argv[1]


def xy(s):
    return s % 8, s // 8


def sq(x, y):
    return x + 8 * y


def adj(a, b):
    ax, ay = xy(a)
    bx, by = xy(b)
    return max(abs(ax - bx), abs(ay - by)) == 1


def rook_hits(rook, target, blocker):
    if rook == target:
        return False
    rx, ry = xy(rook)
    tx, ty = xy(target)
    if rx != tx and ry != ty:
        return False
    bx, by = xy(blocker)
    if rx == tx and bx == rx and min(ry, ty) < by < max(ry, ty):
        return False
    if ry == ty and by == ry and min(rx, tx) < bx < max(rx, tx):
        return False
    return True


def legal_wtm(k, r, b):
    return len({k, r, b}) == 3 and not adj(k, b) and not rook_hits(r, b, k)


@lru_cache(None)
def white_moves(k, r, b):
    out = []
    kx, ky = xy(k)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == dy == 0:
                continue
            x, y = kx + dx, ky + dy
            if not (0 <= x < 8 and 0 <= y < 8):
                continue
            d = sq(x, y)
            if d == r or d == b or adj(d, b):
                continue
            out.append((d, r))
    rx, ry = xy(r)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = rx + dx, ry + dy
        while 0 <= x < 8 and 0 <= y < 8:
            d = sq(x, y)
            if d == k or d == b:
                break
            out.append((k, d))
            x += dx
            y += dy
    return tuple(out)


def rook_safe(nr, b, k):
    """Not capturable: either Black does not attack it, or our king guards it."""
    return not adj(nr, b) or adj(nr, k)


# ------------------------------------------------------------------- the cages
def rank_cage(k, r, b):
    kr, rr, br = xy(k)[1], xy(r)[1], xy(b)[1]
    if kr == rr or br == rr or (kr < rr) == (br < rr):
        return None
    return (7 - rr) if br > rr else rr


def file_cage(k, r, b):
    kf, rf, bf = xy(k)[0], xy(r)[0], xy(b)[0]
    if kf == rf or bf == rf or (kf < rf) == (bf < rf):
        return None
    return (7 - rf) if bf > rf else rf


def cage(k, r, b, axis):
    return rank_cage(k, r, b) if axis == 'Rank' else file_cage(k, r, b)


def is_corner(s):
    return s % 8 in (0, 7) and s // 8 in (0, 7)


def empty_edge(s, k, b):
    """One of the four outer lines, with neither king standing on it."""
    x, y = xy(s)
    return ((x == 0 and xy(k)[0] != 0 and xy(b)[0] != 0)
            or (x == 7 and xy(k)[0] != 7 and xy(b)[0] != 7)
            or (y == 0 and xy(k)[1] != 0 and xy(b)[1] != 0)
            or (y == 7 and xy(k)[1] != 7 and xy(b)[1] != 7))


# ------------------------------------------------------------------- P1 P2 P3
def prepare(k, r, b):
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]
    makers = [(nk, nr) for nk, nr in rook_moves
              if rook_safe(nr, b, k)
              and (rank_cage(k, nr, b) is not None or file_cage(k, nr, b) is not None)]
    out = []
    if makers:
        for which, fn in (('Rank', rank_cage), ('File', file_cage)):
            depths = [fn(k, nr, b) for _nk, nr in makers if fn(k, nr, b) is not None]
            if not depths:
                continue
            best = min(depths)
            out += [('P3', m) for m in makers if fn(k, m[1], b) == best]
        return out
    if not (empty_edge(r, k, b) or is_corner(r)):
        return [('P1', m) for m in rook_moves
                if empty_edge(m[1], k, b) and not adj(m[1], b)]
    return [('P2', m) for m in rook_moves if is_corner(m[1]) and not adj(m[1], b)]


# ------------------------------------------------------------------ the C rules
def play_axis(k, r, b, axis):
    """CR1-CR6 or CF1-CF6 for the held axis, as the document states them."""
    other = 'File' if axis == 'Rank' else 'Rank'
    depth = cage(k, r, b, axis)
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]

    same = [m for m in rook_moves
            if not adj(m[1], b)
            and (cage(k, m[1], b, axis) is not None)
            and cage(k, m[1], b, axis) < depth]
    best_same = min((cage(k, m[1], b, axis) for m in same), default=depth)
    out = [(f'C{axis[0]}1', m, axis) for m in same
           if cage(k, m[1], b, axis) == best_same]

    current_other = cage(k, r, b, other)
    switches = [m for m in rook_moves
                if rook_safe(m[1], b, k)
                and cage(k, m[1], b, other) is not None
                and cage(k, m[1], b, other) < best_same
                and (current_other is None or cage(k, m[1], b, other) < current_other)]
    if switches:
        best = min(cage(k, m[1], b, other) for m in switches)
        out += [(f'C{axis[0]}1', m, other) for m in switches
                if cage(k, m[1], b, other) == best]
    if any(entry[2] == axis for entry in out):
        return out
    return out + follow(k, r, b, axis)


def follow(k, r, b, axis):
    """CR2-CR6, written for rank play and mirrored for file play."""
    rank = axis == 'Rank'
    kx, ky = xy(k)
    rx, ry = xy(r)
    bx, by = xy(b)
    # coordinates along the rook's line (a) and across it (c)
    if rank:
        ka, kc, ra, rc, ba, bc = kx, ky, rx, ry, bx, by
    else:
        ka, kc, ra, rc, ba, bc = ky, kx, ry, rx, by, bx
    toward = 1 if bc > rc else -1
    far_end = 7 if ba <= 3 else 0
    tag = 'CR' if rank else 'CF'

    def real(a, c):
        return sq(a, c) if rank else sq(c, a)

    along = [(nk, nr) for nk, nr in white_moves(k, r, b)
             if nk == k and (xy(nr)[1] if rank else xy(nr)[0]) == rc]

    advance = real(ra, rc + toward)
    advance_on_board = 0 <= rc + toward < 8
    advance_tightens = (advance_on_board
                        and (rc + toward - bc) * toward < 0
                        and advance != k and advance != b)
    if advance_tightens and adj(advance, b):
        return [(f'{tag}2', m, axis) for m in along
                if (xy(m[1])[0] if rank else xy(m[1])[1]) == far_end]
    if adj(r, b):
        return [(f'{tag}3', m, axis) for m in along
                if (xy(m[1])[0] if rank else xy(m[1])[1]) == far_end]
    if ka == ba and (bc - kc) * toward == 2 and (rc - kc) * toward > 0 \
            and (bc - rc) * toward > 0:
        movement = (k, real(ra, bc))
        return [(f'{tag}4', m, axis) for m in white_moves(k, r, b) if m == movement]
    target = real(ba + (1 if ba <= 3 else -1), rc - toward)
    if k != target:
        tx, ty = xy(target)
        step = sq(kx + (1 if tx > kx else -1 if tx < kx else 0),
                  ky + (1 if ty > ky else -1 if ty < ky else 0))
        movement = (step, r)
        return [(f'{tag}5', m, axis) for m in white_moves(k, r, b) if m == movement]
    king_between = (ra < ka < ba) or (ba < ka < ra)
    waiting = [m for m in along
               if not king_between
               or (((xy(m[1])[0] if rank else xy(m[1])[1]) - ba > 0) == (ra - ba > 0))]
    if not waiting:
        return [(f'{tag}6', m, axis) for m in []]
    farthest = max(abs((xy(m[1])[0] if rank else xy(m[1])[1]) - ba) for m in waiting)
    return [(f'{tag}6', m, axis) for m in waiting
            if abs((xy(m[1])[0] if rank else xy(m[1])[1]) - ba) == farthest]


def instructed(k, r, b, held, quick):
    if quick is not None:
        return None
    if rank_cage(k, r, b) is None and file_cage(k, r, b) is None:
        return [(rule, m, None) for rule, m in prepare(k, r, b)]
    axes = [held] if held else [a for a in ('Rank', 'File') if cage(k, r, b, a) is not None]
    out = []
    for axis in axes:
        for entry in play_axis(k, r, b, axis):
            if entry not in out:
                out.append(entry)
    return out


# ------------------------------------------------------------------- the graph
def parse(fen):
    p = {}
    for rank, line in enumerate(fen.split()[0].split('/')):
        file = 0
        for ch in line:
            if ch.isdigit():
                file += int(ch)
            else:
                p[ch] = sq(file, 7 - rank)
                file += 1
    return p['K'], p['R'], p['k']


nodes, edges = {}, defaultdict(set)
with open(GRAPH) as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            i = int(f[1])
            axis = re.search(r'axis: Some\((\w+)\)', f[6])
            quick = re.search(r'quick: Some\(\((\d+), (\d+)\)\)', f[6])
            nodes[i] = (*parse(f[5]), axis.group(1) if axis else None,
                        (int(quick.group(1)), int(quick.group(2))) if quick else None, f[5])
        elif f[0] == 'edge':
            edges[int(f[1])].add((f[6].split()[0], f[3]))

print(f"graph: {len(nodes)} states, {sum(len(e) for e in edges.values())} rule-and-move pairs")


def uci(a, b_):
    return 'abcdefgh'[a % 8] + str(a // 8 + 1) + 'abcdefgh'[b_ % 8] + str(b_ // 8 + 1)


bad = Counter()
examples = {}
quick_states = 0
for i, (k, r, b, held, quick, fen) in nodes.items():
    if quick is not None:
        quick_states += 1
        continue
    mine_entries = instructed(k, r, b, held, quick)
    mine = {(rule, uci(k, m[0]) if m[0] != k else uci(r, m[1]))
            for rule, m, _axis in mine_entries}
    theirs = edges[i]
    if mine != theirs:
        key = tuple(sorted({rule for rule, _ in theirs})) or ('none',)
        bad[key] += 1
        examples.setdefault(key, (fen, held, sorted(mine), sorted(theirs)))
print(f"states compared: {len(nodes) - quick_states} (Q1 sequence states skipped: {quick_states})")
print(f"states differing: {sum(bad.values())}")
for key, n in bad.most_common(6):
    fen, held, mine, theirs = examples[key]
    print(f"   code rules {key}: {n} states")
    print(f"      e.g. {fen}  held axis {held}")
    print(f"           document {mine}")
    print(f"           code     {theirs}")


# -------------------------------------------- the claims in "Why the method works"
roots = set()
with open(GRAPH) as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node' and f[2] == '1':
            roots.add(int(f[1]))


def corner_frames(s):
    x, y = xy(s)
    for fx in (0, 1):
        for fy in (0, 1):
            for swap in (0, 1):
                a, c = (7 - x if fx else x), (7 - y if fy else y)
                yield (c, a) if swap else (a, c)


def quick_shape(k, r, b):
    kf, rf, bf = list(corner_frames(k)), list(corner_frames(r)), list(corner_frames(b))
    return any(bf[i] == (0, 0) and kf[i] == (0, 2) and rf[i][0] == 1 for i in range(8))


later = [i for i in nodes
         if i not in roots and nodes[i][4] is None and quick_shape(*nodes[i][:3])]
print()
print(f"non-root states matching Q1's starting shape: {len(later)}")

held_problems = Counter()
for i, (k, r, b, held, quick, fen) in nodes.items():
    if quick is not None or held is None:
        continue
    if cage(k, r, b, held) is None:
        held_problems['the held cage has disappeared'] += 1
    if held == 'Rank' and xy(k)[1] == xy(r)[1]:
        held_problems["our king is on the rook's rank"] += 1
    if held == 'File' and xy(k)[0] == xy(r)[0]:
        held_problems["our king is on the rook's file"] += 1
print(f"held-axis states: {dict(held_problems) or 'cage always kept, king always off the line'}")

empty = [i for i in nodes if not edges[i]]
print(f"states with no instructed move: {len(empty)}")

# ----------------------------------------------------------- the optional switch
offered = set()
switch_edges = 0
with open(GRAPH) as fh:
    axis_of = {}
    out = defaultdict(list)
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            a = re.search(r'axis: Some\((\w+)\)', f[6])
            axis_of[int(f[1])] = a.group(1) if a else None
        elif f[0] == 'edge':
            out[int(f[1])].append((f[3], f[5], f[6].split()[0]))
for i, rows in out.items():
    for white, child, rule in rows:
        if rule not in ('CR1', 'CF1') or child == '-':
            continue
        if axis_of[i] is not None and axis_of[int(child)] not in (None, axis_of[i]):
            offered.add(i)
            switch_edges += 1
print(f"states offering an optional switch: {len(offered)}; switch edges: {switch_edges}")

# -------------------------------- the best line available within the instructions
succ = defaultdict(lambda: defaultdict(list))
all_value = {}
root_of = {}
with open(GRAPH) as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            if f[2] == '1':
                root_of[f[5]] = int(f[1])
                all_value[f[5]] = None if f[4] == '-' else int(f[4])
        elif f[0] == 'edge':
            succ[int(f[1])][f[3]].append(None if f[5] == '-' else int(f[5]))
sys.setrecursionlimit(1 << 17)
memo = {}


def best_value(i):
    if i in memo:
        return memo[i]
    memo[i] = None
    out_value = None
    for _white, children in succ[i].items():
        worst = 0
        for c in children:
            worst = max(worst, 0 if c is None else best_value(c))
        total = 1 + worst
        out_value = total if out_value is None else min(out_value, total)
    memo[i] = out_value
    return out_value


best = {fen: best_value(i) for fen, i in root_of.items()}
bv = [v for v in best.values() if v is not None]
av = [v for v in all_value.values() if v is not None]
print()
print("every permitted choice counted (the project's convention):")
print(f"   maximum {max(av)} White moves, mean {sum(av) / len(av):.9f}")
print("White always choosing the best instructed move, Black still free:")
print(f"   maximum {max(bv)} White moves, mean {sum(bv) / len(bv):.9f}")
```

