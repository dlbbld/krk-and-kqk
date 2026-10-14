# Review exchange

Rewritten half-board method. One serious defect: FR0/FF0 lost the rook-safety requirement, and following the rule text as written loses the rook in 124,152 of 175,168 starts.

Repository `https://github.com/dlbbld/krk-and-kqk.git`, branch `further-grinding`, commit `033869a` (uncommitted changes present).
Implementation source identity `3e945755b421909b`.

Everything below is inlined verbatim. The same files exist in the repository at the paths given. To reproduce the measurements:

```bash
cargo build --release --bins
./target/release/kqk_daniel audit
python tests/evidence_harness.py
```

## Contents

- `review/review15.md` (8,047 bytes)
- `review/review15_check.py` (13,818 bytes)

## `review/review15.md`

````markdown
# Review of e5dbc0c — the rewritten half-board method

Reviewed 14 October 2026 at Daniel's request, on commit **e5dbc0c** of branch
`further-grinding`, "Refine KRK instructions and separate half-board
optimization". Runtime source identity **`3e945755b421909b`**. Scope: the **KRK
half-board method**, re-derived from the ground up rather than diffed against
[review14.md](review14.md) — the document was rewritten by 751 lines and
`src/half.rs` by 270, with every rule renamed, so a diff would have been the
wrong instrument.

[review15_check.py](review15_check.py) implements the whole method from the new
document alone — both cages, B1–B3, S1–S3, FR1–FR6/FF1–FF6 and the optional
FR0/FF0 — and compares it with the implementation over the whole reachable
domain, separately for the base method and the optimization. Four figures come
from patched builds and say so.

**This review does not count towards the publication gate's two independent AI
reviews.**

**What was run.** `cargo test --all-targets` (60 tests), `krk_daniel --half
audit`, `--half-optimized audit`, both `graph` exports, `review15_check.py`, and
three patched builds.

## Verdict

**One defect, and it is serious.** FR0 and FF0 — the newly adopted optional
optimization — no longer state that the rook must not be capturable on its new
square. The previous wording said so in the rule. Following the rule text as it
now stands, **124,152 of 175,168 starting positions stop mating**: the rook is
simply taken. The implementation is right and the document is wrong (R15-1).

**Everything else checks out, and the restructure is good work.** Both the base
method and the optimization agree with an implementation written from the
document's words — **zero differences** across 241,680 and 240,880 states. Both
headline figures are exact: **47** White moves without the optimization and
**31** with it. The two corner sequences are exact over all 56 starts. The
simplified waiting rule and the promotion of the switch to an opt-in extension
are both faithfully implemented.

## Reproduced

| claim | result |
| --- | --- |
| base method: 175,168 / 175,168 mate, maximum 47, mean 21.982188528 | reproduced exactly |
| "the longest mate falls from **47 to 31** White moves" | `--half-optimized` gives maximum **31**, mean 16.770574534 |
| 241,840 states base, 241,040 optimized | reproduced |
| source identity `3e945755b421909b` | `build-id` matches |
| "one pass through the rules always provides a move" | **0** states without an instructed move, both variants |
| Q1 and Q2 each play a three-move sequence with one forced reply between | **56** starts, 28 per rule, all mate in 3, exactly one reply at each of the two intermediate turns |
| the document's rules against the implementation | **0** differences, base and optimized |
| 60 Rust tests, formatting, Clippy | pass |

## R15-1 FR0 and FF0 have lost the rook-safety requirement

The rules now read:

> **FR0 Switch to file play.** If you can make the smallest available file cage,
> tightening it if one already exists, and it is strictly smaller than the rank
> cage you could reach with FR1, or the existing rank cage if FR1 is
> unavailable, play it

Three conditions: smallest available, tightening an existing one, strictly
smaller than the same-axis alternative. The fourth is missing. The previous
wording carried it in the rule:

> This switch is optional; **the rook must not be capturable on its new square.**

`src/half.rs` still enforces it — `rook_safe(next_rook, black, king)` inside the
switch filter — so the implementation is sound, and **0** of the FR0/FF0 moves it
permits leave the rook loose. But the rule text is what a player follows, and in
**6,408** reachable positions the rule text as worded names a move the
implementation rejects.

Measured on a patched build that drops the safety test, i.e. plays FR0/FF0
exactly as written:

| | mating starts | longest |
| --- | ---: | ---: |
| FR0/FF0 as implemented | 175,168 / 175,168 | 31 |
| FR0/FF0 as worded | **51,016 / 175,168** | — |

**124,152 starting positions — 71% — stop mating.** The smallest example:

```text
White Ka1, Ra2, Black Kd3, rank play
```

Here FR1 can tighten, and FR0 as worded names **Rc2**: it makes a file cage,
that cage is the smallest available and strictly smaller than the rank cage FR1
could reach. It is also next to the black king on d3, and our king on a1 does not
guard c2. Black replies **Kxc2**. The implementation does not offer the move at
all; it plays FR5, `Kb1`.

The condition did not vanish — it moved into the explanations and changed from a
requirement into a permission:

> - B1 and the optional axis switch **may use an attacked square when our king
>   protects it**.

That sentence tells a reader what is allowed, not what is required, and it sits
390 lines after the rule. The fix is to put the old clause back into FR0 and FF0:
*the rook must not be capturable on its new square.*

Worth noting how this slipped through: the restructure split one rule into two
(CR1 became FR1 plus FR0), and the safety clause belonged to the half that became
FR0. The tests did not catch it because they test the implementation, and the
implementation never lost the condition.

## R15-2 FR4 and FF4 rely on a term defined only in an example

The rules now read "**If the kings stand in opposition**". "Opposition" is not in
the Words. Its only definitions are inside the examples, 390 and 560 lines later,
and they differ by axis — "Here opposition means the kings share a file with one
square between them" for rank play, and share a *rank* for file play. A reader
working from the instructions alone has no definition at the point of use, and
the natural chess reading of "opposition" does not say which axis.

The previous wording stated the geometry in the rule: "The kings stand on the
same file, two ranks apart, with the rook's rank between them."

The dropped second half — the rook's line between the kings — is required by the
implementation but turns out to be **harmless to omit**: on a patched build
without it the audit is unchanged, same state count and the same mean to nine
decimal places, so it does no work in reachable play. Only the definition of
"opposition" needs to move into the Words.

## R15-3 What landed well

Verified rather than assumed:

- **The switch as an opt-in extension.** Presenting the base method without any
  switch, and FR0/FF0 as an addition that takes 47 to 31, is a better answer than
  anything I proposed in review14 — the simple method stays simple and the
  efficiency is available to whoever wants it. Both numbers are exact, and the
  base method's 47 and the optimization's 31 reproduce my review14 measurements
  of "switch removed" and "switch compulsory" to nine decimal places.
- **FR6/FF6 simplified.** The old waiting rule had two cases turning on whether
  our king's file lay between the rook's and Black's. It now reads "to the edge
  file furthest from the black king, or one square inward if already there", and
  the implementation matches exactly. One fewer conditional in the hardest part
  of the method.
- **Q1 split into Q1 and Q2.** One rule with two cases became two rules, each
  with its own three-move sequence. Exact over all 56 starts.
- **"King target square" and "Moving our king towards a square" promoted to the
  Words**, which answers review14's R14-3.2: the target is now defined once,
  rather than described inside FR5.
- **Phase one reordered** so the productive rule, B1, comes first, and **phase
  two made an explicit no-move selection** (S1–S3) instead of a paragraph of
  prose about settling the axis.

## What was not checked

The quarter-board and KQK methods. The one-strip experiment module, which this
commit also touched. No human play was observed, so nothing here measures how a
reader fares with the new wording — which is the one thing that would have caught
R15-1, since a reader following FR0 literally loses a rook in the first game
where it applies.
````

## `review/review15_check.py`

```python
"""Independent checks for review15: the rewritten half-board method.

Needs no chess library. Takes the exported graph, and "optimized" when the graph
came from the optional optimization:

    ./target/release/krk_daniel --half graph > /tmp/h.tsv
    python review/review15_check.py /tmp/h.tsv
    ./target/release/krk_daniel --half-optimized graph > /tmp/ho.tsv
    python review/review15_check.py /tmp/ho.tsv optimized

Every rule is written from `docs/methods/krk-half-board-method.md` alone: the two cages,
B1-B3, S1-S3, FR1-FR6/FF1-FF6 and the optional FR0/FF0. FR0/FF0 are implemented
here **with** the requirement that the rook not be capturable, which the rule
text omits and the explanation implies; review15.md reports what happens without
it. The patched-build figures quoted there are not produced here.
"""
"""The half-board method from its document, against the implementation."""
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



# ----------------------------------------------------------------- B1 B2 B3
def phase_one(k, r, b):
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]
    makers = [m for m in rook_moves
              if rook_safe(m[1], b, k)
              and (rank_cage(k, m[1], b) is not None or file_cage(k, m[1], b) is not None)]
    if makers:
        out = []
        for fn in (rank_cage, file_cage):
            depths = [fn(k, m[1], b) for m in makers if fn(k, m[1], b) is not None]
            if not depths:
                continue
            best = min(depths)
            out += [('B1', m) for m in makers if fn(k, m[1], b) == best]
        return [e for i, e in enumerate(out) if e not in out[:i]]
    if not (empty_edge(r, k, b) or is_corner(r)):
        return [('B2', m) for m in rook_moves if empty_edge(m[1], k, b) and not adj(m[1], b)]
    return [('B3', m) for m in rook_moves if is_corner(m[1]) and not adj(m[1], b)]


def switch(k, r, b, axis):
    """FR0/FF0, with the safety requirement the explanation implies."""
    other = 'File' if axis == 'Rank' else 'Rank'
    depth = cage(k, r, b, axis)
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]
    same = [m for m in rook_moves if not adj(m[1], b)
            and cage(k, m[1], b, axis) is not None and cage(k, m[1], b, axis) < depth]
    best_same = min((cage(k, m[1], b, axis) for m in same), default=depth)
    current = cage(k, r, b, other)
    cands = [m for m in rook_moves
             if rook_safe(m[1], b, k)
             and cage(k, m[1], b, other) is not None
             and cage(k, m[1], b, other) < best_same
             and (current is None or cage(k, m[1], b, other) < current)]
    if not cands:
        return []
    best = min(cage(k, m[1], b, other) for m in cands)
    tag = 'FR0' if axis == 'Rank' else 'FF0'
    return [(tag, m, other) for m in cands if cage(k, m[1], b, other) == best]


def play_axis(k, r, b, axis, optimized):
    if optimized:
        s = switch(k, r, b, axis)
        if s:
            return s
    depth = cage(k, r, b, axis)
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]
    same = [m for m in rook_moves if not adj(m[1], b)
            and cage(k, m[1], b, axis) is not None and cage(k, m[1], b, axis) < depth]
    if same:
        best = min(cage(k, m[1], b, axis) for m in same)
        tag = 'FR1' if axis == 'Rank' else 'FF1'
        return [(tag, m, axis) for m in same if cage(k, m[1], b, axis) == best]
    return follow(k, r, b, axis)


def follow(k, r, b, axis):
    rank = axis == 'Rank'
    kx, ky = xy(k); rx, ry = xy(r); bx, by = xy(b)
    if rank:
        ka, kc, ra, rc, ba, bc = kx, ky, rx, ry, bx, by
    else:
        ka, kc, ra, rc, ba, bc = ky, kx, ry, rx, by, bx
    toward = 1 if bc > rc else -1
    far_end = 7 if ba <= 3 else 0
    tag = 'FR' if rank else 'FF'
    real = (lambda a, c: sq(a, c)) if rank else (lambda a, c: sq(c, a))
    along = [(nk, nr) for nk, nr in white_moves(k, r, b)
             if nk == k and (xy(nr)[1] if rank else xy(nr)[0]) == rc]
    axis_of = lambda nr: (xy(nr)[0] if rank else xy(nr)[1])
    advance = real(ra, rc + toward)
    adv_ok = (0 <= rc + toward < 8 and (rc + toward - bc) * toward < 0
              and advance != k and advance != b)
    if adv_ok and adj(advance, b):
        return [(tag + '2', m, axis) for m in along if axis_of(m[1]) == far_end]
    if adj(r, b):
        return [(tag + '3', m, axis) for m in along if axis_of(m[1]) == far_end]
    if ka == ba and (bc - kc) * toward == 2 and (rc - kc) * toward > 0 and (bc - rc) * toward > 0:
        movement = (k, real(ra, bc))
        return [(tag + '4', m, axis) for m in white_moves(k, r, b) if m == movement]
    target = real(ba + (1 if ba <= 3 else -1), rc - toward)
    if k != target:
        tx, ty = xy(target)
        step = sq(kx + (1 if tx > kx else -1 if tx < kx else 0),
                  ky + (1 if ty > ky else -1 if ty < ky else 0))
        movement = (step, r)
        return [(tag + '5', m, axis) for m in white_moves(k, r, b) if m == movement]
    edge = far_end
    want = (1 if edge == 0 else 6) if ra == edge else edge
    return [(tag + '6', m, axis) for m in along if axis_of(m[1]) == want]


def instructed(k, r, b, held, quick, optimized):
    if quick is not None:
        return None
    if rank_cage(k, r, b) is None and file_cage(k, r, b) is None:
        return [(rule, m, None) for rule, m in phase_one(k, r, b)]
    axes = [held] if held else [a for a in ('Rank', 'File') if cage(k, r, b, a) is not None]
    out = []
    for axis in axes:
        for e in play_axis(k, r, b, axis, optimized):
            if e not in out:
                out.append(e)
    return out


# ------------------------------------------------------------------- the graph
import re as _re
def parse(fen):
    p = {}
    for rank, line in enumerate(fen.split()[0].split('/')):
        file = 0
        for ch in line:
            if ch.isdigit(): file += int(ch)
            else: p[ch] = sq(file, 7 - rank); file += 1
    return p['K'], p['R'], p['k']

OPT = len(sys.argv) > 2 and sys.argv[2] == 'optimized'
nodes, edges = {}, defaultdict(set)
with open(GRAPH) as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            i = int(f[1])
            axis = _re.search(r'axis: Some\((\w+)\)', f[6])
            quick = _re.search(r'quick: Some', f[6])
            nodes[i] = (*parse(f[5]), axis.group(1) if axis else None,
                        True if quick else None, f[5])
        elif f[0] == 'edge':
            edges[int(f[1])].add((f[6].split()[0], f[3]))

def uci(a, b_):
    return 'abcdefgh'[a % 8] + str(a // 8 + 1) + 'abcdefgh'[b_ % 8] + str(b_ // 8 + 1)

print(f"graph: {len(nodes)} states, {sum(len(e) for e in edges.values())} rule-and-move pairs"
      f"  ({'optimized' if OPT else 'base'})")
bad = Counter(); examples = {}; skipped = 0
for i, (k, r, b, held, quick, fen) in nodes.items():
    if quick:
        skipped += 1
        continue
    mine_entries = instructed(k, r, b, held, quick, OPT)
    mine = {(rule, uci(k, m[0]) if m[0] != k else uci(r, m[1])) for rule, m, _a in mine_entries}
    theirs = edges[i]
    if mine != theirs:
        key = tuple(sorted({x for x, _ in theirs})) or ('none',)
        bad[key] += 1
        examples.setdefault(key, (fen, held, sorted(mine), sorted(theirs)))
print(f"states compared: {len(nodes) - skipped} (corner sequences skipped: {skipped})")
print(f"states differing: {sum(bad.values())}")
for key, n in bad.most_common(5):
    fen, held, mine, theirs = examples[key]
    print(f"   code {key}: {n}")
    print(f"      e.g. {fen}  axis {held}")
    print(f"           document {mine}")
    print(f"           code     {theirs}")


# ------------------------------------------------- the two corner sequences
roots_quick = []
succ = defaultdict(list)
with open(GRAPH) as fh:
    for row in fh:
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node' and f[2] == '1' and 'quick: Some' in f[6]:
            roots_quick.append(int(f[1]))
        elif f[0] == 'edge':
            succ[int(f[1])].append((f[3], f[4], f[5], f[6].split()[0]))
lengths = Counter(); replies = Counter(); by_rule = Counter(); problems = 0
for root in roots_quick:
    node, plies = root, 0
    while True:
        rows = succ[node]
        by_rule[rows[0][3]] += 1
        whites = {e[0] for e in rows}
        if len(whites) != 1:
            problems += 1
            break
        plies += 1
        answers = {e[1] for e in rows if e[1] != '-'}
        if not answers:
            lengths[plies] += 1
            break
        replies[len(answers)] += 1
        if len(answers) != 1:
            problems += 1
            break
        child = [e[2] for e in rows if e[2] != '-']
        if not child:
            problems += 1
            break
        node = int(child[0])
print()
print(f"corner-sequence starts: {len(roots_quick)}, by rule {dict(by_rule)}")
print(f"   White moves to mate {dict(lengths)}, Black replies per turn {dict(replies)}, "
      f"problems {problems}")

# ------------------------------------- does any FR0/FF0 move leave the rook loose?
loose = 0
for i, (k, r, b, held, quick, fen) in nodes.items():
    if quick or held is None:
        continue
    for rule, move in edges[i]:
        if rule not in ('FR0', 'FF0'):
            continue
        dest = 'abcdefgh'.index(move[2]) + 8 * (int(move[3]) - 1)
        if adj(dest, b) and not adj(dest, k):
            loose += 1
print(f"FR0/FF0 moves the implementation permits that leave the rook capturable: {loose}")

# ------------------------------- what the rule text alone would additionally permit
unsafe = 0
sample = None
for i, (k, r, b, held, quick, fen) in nodes.items():
    if quick or held is None:
        continue
    with_safety = {m for _rule, m, _a in switch(k, r, b, held)}
    other = 'File' if held == 'Rank' else 'Rank'
    depth = cage(k, r, b, held)
    if depth is None:
        continue
    rook_moves = [(nk, nr) for nk, nr in white_moves(k, r, b) if nk == k]
    same = [m for m in rook_moves if not adj(m[1], b)
            and cage(k, m[1], b, held) is not None and cage(k, m[1], b, held) < depth]
    best_same = min((cage(k, m[1], b, held) for m in same), default=depth)
    current = cage(k, r, b, other)
    worded = [m for m in rook_moves
              if cage(k, m[1], b, other) is not None
              and cage(k, m[1], b, other) < best_same
              and (current is None or cage(k, m[1], b, other) < current)]
    if not worded:
        continue
    best = min(cage(k, m[1], b, other) for m in worded)
    worded = {m for m in worded if cage(k, m[1], b, other) == best}
    extra_moves = worded - with_safety
    if extra_moves:
        unsafe += 1
        if sample is None:
            m = sorted(extra_moves)[0]
            sample = (fen, held, m, adj(m[1], b), adj(m[1], k))
print(f"states where FR0/FF0 as worded names a move the implementation rejects: {unsafe}")
if sample:
    fen, held, m, touches, guarded = sample
    name = lambda s: 'abcdefgh'[s % 8] + str(s // 8 + 1)
    print(f"   e.g. {fen} ({held} play): rook to {name(m[1])}; "
          f"next to the black king {touches}, guarded by our king {guarded}")
```

