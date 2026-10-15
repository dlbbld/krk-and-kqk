"""Independent model of the KQK half-board instructions of 2026-10-15,
written from docs/methods/kqk-half-board-method.md alone. It imports no
repository code; the corner-finish table is parsed from the document itself.

Usage: python kqk_half_review_check.py METHOD.md GRAPH.tsv [--json OUT]
GRAPH.tsv is `kqk_daniel --half graph` output.

The model reads the text literally. Where the text does not determine a move,
it records a gap instead of repairing it. It applies no stalemate filter:
a stalemating move is played and reported. Squares are 0..63, a1 = 0.
"""
import json
import sys
from collections import Counter, defaultdict

FILES = "abcdefgh"


def name(s):
    return FILES[s % 8] + str(s // 8 + 1)


def sq(f, r):
    return r * 8 + f if 0 <= f < 8 and 0 <= r < 8 else None


def fr(s):
    return s % 8, s // 8


def dist(a, b):
    (af, ar), (bf, br) = fr(a), fr(b)
    return max(abs(af - bf), abs(ar - br))


def adjacent(a, b):
    return a != b and dist(a, b) == 1


DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def queen_squares(q, blockers):
    """Squares the queen reaches; a blocker square is included (attacked) and stops the ray."""
    out = []
    f, r = fr(q)
    for df, dr in DIRS:
        nf, nr = f + df, r + dr
        while 0 <= nf < 8 and 0 <= nr < 8:
            s = sq(nf, nr)
            out.append(s)
            if s in blockers:
                break
            nf, nr = nf + df, nr + dr
    return out


def queen_attacks(q, target, blockers):
    return target in queen_squares(q, blockers)


def king_steps(s):
    f, r = fr(s)
    return [sq(f + df, r + dr) for df, dr in DIRS if sq(f + df, r + dr) is not None]


def legal_wtm(k, q, b):
    if len({k, q, b}) < 3 or dist(k, b) < 2:
        return False
    return not queen_attacks(q, b, {k})


def white_moves(k, q, b):
    """Legal White moves as (king, queen) after the move."""
    out = []
    for s in king_steps(k):
        if s != q and dist(s, b) >= 2:
            out.append((s, q))
    for s in queen_squares(q, {k, b}):
        if s not in (k, b):
            out.append((k, s))
    return out


def black_replies(k, q, b):
    """Legal Black king destinations, White having just moved."""
    out = []
    for s in king_steps(b):
        if s == k or dist(s, k) < 2:
            continue
        if s == q:
            if not adjacent(q, k):
                out.append(s)
            continue
        # The black king does not block the queen's line through its old square.
        if queen_attacks(q, s, {k}):
            continue
        out.append(s)
    return out


def in_check(k, q, b):
    return queen_attacks(q, b, {k})


def stalemate(k, q, b):
    return not in_check(k, q, b) and not black_replies(k, q, b)


def mate(k, q, b):
    return in_check(k, q, b) and not black_replies(k, q, b)


# ---- The words -------------------------------------------------------------

RANK, FILE = "rank", "file"


def coord(s, axis):
    """Coordinate measured across the axis' lines: rank index for rank play."""
    f, r = fr(s)
    return r if axis == RANK else f


def along(s, axis):
    f, r = fr(s)
    return f if axis == RANK else r


def cage_depth(k, q, b, axis):
    """Depth of the rank/file cage, or None. The queen's line strictly separates."""
    qc, kc, bc = coord(q, axis), coord(k, axis), coord(b, axis)
    if kc < qc < bc:
        return 7 - qc
    if bc < qc < kc:
        return qc
    return None


def edge_lines(s):
    f, r = fr(s)
    lines = []
    if r == 0:
        lines.append(("r", 0))
    if r == 7:
        lines.append(("r", 7))
    if f == 0:
        lines.append(("f", 0))
    if f == 7:
        lines.append(("f", 7))
    return lines


def on_empty_edge_line(s, k, b):
    occupied = set(edge_lines(k)) | set(edge_lines(b))
    return any(line not in occupied for line in edge_lines(s))


CORNERS = {0, 7, 56, 63}


def make(axis, a, c):
    """Square with along-coordinate a and across-coordinate c."""
    return sq(a, c) if axis == RANK else sq(c, a)


def king_target(k, q, b, axis):
    """Document's king target square, or None if the text defines none."""
    qc, kc, bc = coord(q, axis), coord(k, axis), coord(b, axis)
    side = -1 if kc < qc else 1
    tc = qc + side
    ba = along(b, axis)
    toward = 1 if ba <= 3 else -1  # towards file h / rank 8 when Black is on a-d / 1-4
    # A knight's move from Black on line tc, on the stated side of Black.
    for da, dc in [(1, 2), (2, 1)]:
        if abs(bc - tc) == dc:
            t = make(axis, ba + toward * da, tc)
            if t is not None:
                return t
    return None


def step_towards(k, t):
    (kf, kr), (tf, tr) = fr(k), fr(t)
    sgn = lambda x: (x > 0) - (x < 0)
    return sq(kf + sgn(tf - kf), kr + sgn(tr - kr))


def opposition(k, b, axis):
    # In rank play they share a file; in file play they share a rank.
    return along(k, axis) == along(b, axis) and abs(coord(k, axis) - coord(b, axis)) == 2


def far_edge(b, axis):
    """Along-coordinate of the edge line furthest from Black."""
    ba = along(b, axis)
    return 7 if ba <= 3 else 0


# ---- Instructions ----------------------------------------------------------


def knight_distance(a, b):
    (af, ar), (bf, br) = fr(a), fr(b)
    return {abs(af - bf), abs(ar - br)} == {1, 2}


def kings_opposition(k, b):
    """The kings share a rank or file with one square between them."""
    (kf, kr), (bf, br) = fr(k), fr(b)
    return (kf == bf and abs(kr - br) == 2) or (kr == br and abs(kf - bf) == 2)


def parse_square(text):
    return FILES.index(text[0]) + 8 * (int(text[1]) - 1)


def corner_table(markdown):
    """Rows of the document's corner-finish table: corner -> {post: (king target, mate)}."""
    table = {}
    for line in markdown.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and all(len(c) == 2 and c[0] in FILES and c[1].isdigit() for c in cells):
            corner, post, target, mating = (parse_square(c) for c in cells)
            table.setdefault(corner, {})[post] = (target, mating)
    assert sorted(table) == sorted(CORNERS) and all(len(v) == 2 for v in table.values()), table
    return table


TABLE = None  # set from the document in main()


def corner_outside(k, q, corner):
    """Our king beyond either queen line on the side away from the corner."""
    (kf, kr), (qf, qr), (cf, cr) = fr(k), fr(q), fr(corner)
    beyond_file = kf > qf if cf == 0 else kf < qf
    beyond_rank = kr > qr if cr == 0 else kr < qr
    return beyond_file or beyond_rank


def mates(k, q, b, legal):
    return [m for m in legal if mate(m[0], m[1], b)]


def phase_zero(k, q, b, memory, legal, gaps):
    """Phase zero. memory = ('P0', corner) | ('Z4', corner, blocked) | ('Z5', corner, post)."""
    kind, corner = memory[0], memory[1]
    posts = TABLE[corner]
    if kind == "P0":
        # Z1
        if kings_opposition(k, b):
            m = mates(k, q, b, legal)
            if m:
                return [("Z1", mv, None) for mv in m]
        # Z2 / Z3 need "the finishing post": the post one square along the
        # queen's rank or file away from the corner.
        shifted = [p for p in posts if dist(p, q) == 1 and (fr(p)[0] == fr(q)[0] or fr(p)[1] == fr(q)[1])
                   and dist(p, corner) > dist(q, corner)]
        if len(shifted) != 1:
            gaps.append(("Z2 finishing post undefined", name(q)))
            return []
        post = shifted[0]
        if post != k:
            mv = (k, post)
            if mv not in legal:
                gaps.append(("Z2 shift illegal", name(post)))
                return []
            return [("Z2", mv, ("Z5", corner, post))]
        # Z3: one square perpendicular to Z2's direction, away from the nearer edge.
        (qf, qrk), (pf, prk) = fr(q), fr(post)
        if pf != qf:  # Z2 moves along the rank: perpendicular is along the file
            dest = sq(qf, qrk + (1 if qrk < 7 - qrk else -1))
        else:
            dest = sq(qf + (1 if qf < 7 - qf else -1), qrk)
        if (k, dest) not in legal:
            gaps.append(("Z3 move illegal", name(dest)))
            return []
        return [("Z3", (k, dest), ("Z4", corner, post))]
    if kind == "Z4":
        blocked = memory[2]
        other = [p for p in posts if p != blocked][0]
        if dist(q, other) != 1 or fr(q)[0] == fr(other)[0] or fr(q)[1] == fr(other)[1]:
            gaps.append(("Z4 not a diagonal step", name(q) + name(other)))
        if (k, other) not in legal:
            gaps.append(("Z4 move illegal", name(other)))
            return []
        return [("Z4", (k, other), ("Z5", corner, other))]
    # Z5 / Z6
    post = memory[2]
    if q != post:
        gaps.append(("Z5 queen not on its post", name(q)))
    target, mating = posts[post]
    if k != target:
        steps = [m for m in legal if m[1] == q and m[0] != k and corner_outside(m[0], q, corner)]
        if not steps:
            gaps.append(("Z5 no available square", name(k)))
            return []
        best = min(dist(m[0], target) for m in steps)
        return [("Z5", m, ("Z5", corner, post)) for m in steps if dist(m[0], target) == best]
    mv = (k, mating)
    if mv not in legal:
        gaps.append(("Z6 mating square unreachable", name(mating)))
        return []
    return [("Z6", mv, ("end",))]


def corner_knight_excluded(b, moves):
    """B1/FR1/FF1: with Black in a corner, exclude queen destinations at knight distance."""
    if b not in CORNERS:
        return moves
    return [m for m in moves if not knight_distance(m[1], b)]


def phase_one(k, q, b, legal):
    queen = [m for m in legal if m[0] == k]
    safe = [m for m in queen if not adjacent(m[1], b) or adjacent(m[1], k)]
    safe = corner_knight_excluded(b, safe)
    chosen = []
    for axis in (RANK, FILE):
        depths = {m: cage_depth(k, m[1], b, axis) for m in safe}
        have = [d for d in depths.values() if d is not None]
        if have:
            chosen += [m for m, d in depths.items() if d == min(have) and m not in chosen]
    if chosen:
        return "B1", chosen, "B1c"
    if not on_empty_edge_line(q, k, b) and q not in CORNERS:
        moves = [m for m in queen if on_empty_edge_line(m[1], k, b) and not adjacent(m[1], b)]
        return "B2", moves, "B2c"
    moves = [m for m in queen if m[1] in CORNERS and not adjacent(m[1], b)]
    return "B3", moves, "B"


def phase_three(k, q, b, axis, legal, gaps):
    p = "FR" if axis == RANK else "FF"
    depth = cage_depth(k, q, b, axis)
    if depth is None:
        gaps.append(("held cage missing", axis))
        return None, []
    qc, kc, bc = coord(q, axis), coord(k, axis), coord(b, axis)
    toward_black = 1 if bc > qc else -1
    t = [m for m in legal if m[0] == k and not adjacent(m[1], b)]
    t = corner_knight_excluded(b, t)
    t = [m for m in t if (cage_depth(k, m[1], b, axis) or 99) < depth]
    if t:
        best = min(cage_depth(k, m[1], b, axis) for m in t)
        return p + "1", [m for m in t if cage_depth(k, m[1], b, axis) == best]

    def two():
        one = make(axis, along(q, axis), qc + toward_black)
        if cage_depth(k, one, b, axis) is not None and adjacent(one, b):
            return (k, make(axis, far_edge(b, axis), qc))

    def four():
        if not opposition(k, b, axis):
            return None
        dest = make(axis, along(q, axis), bc)
        if any(knight_distance(dest, c) for c in CORNERS):
            away = 1 if along(dest, axis) > along(b, axis) else -1
            dest = make(axis, along(dest, axis) + away, bc)
            if dest is None:
                gaps.append(("FR4 diagonal square off the board", axis))
                return None
            if dist(dest, q) != 1:
                gaps.append(("FR4 replacement is not a diagonal step", axis))
        return (k, dest)

    def five():
        target = king_target(k, q, b, axis)
        if target is None:
            gaps.append(("king target undefined", axis))
            return "undefined"
        if k != target:
            return (step_towards(k, target), q)

    def six():
        w = far_edge(b, axis)
        if along(q, axis) == w:
            w = 1 if w == 0 else 6
        return (k, make(axis, w, qc))

    for number, rule in ((2, two), (4, four), (5, five), (6, six)):
        move = rule()
        if move == "undefined":
            return p + "5?", []
        if move is None:
            continue
        if move in legal:
            return p + str(number), [move]
    return None, []


def phase_zero_entry(k, q, b):
    return b in CORNERS and (kings_opposition(k, b) or knight_distance(q, b))


def has_cage(k, q, b):
    return any(cage_depth(k, q, b, a) is not None for a in (RANK, FILE))


def resolve(k, q, b, memory):
    """Apply a pending continuation, evaluated with White to move."""
    if memory == "B1c":
        if b in CORNERS and knight_distance(q, b):
            return ("P0", b)
        return "S"
    if memory == "B2c":
        return "S" if has_cage(k, q, b) else "B"
    return memory


def start_memory(k, q, b):
    if phase_zero_entry(k, q, b):
        return ("P0", b)
    return "S" if has_cage(k, q, b) else "B"


def instructed(k, q, b, memory, gaps):
    """List of (rule, move, next memory)."""
    legal = white_moves(k, q, b)
    memory = resolve(k, q, b, memory)
    if isinstance(memory, tuple):
        return phase_zero(k, q, b, memory, legal, gaps)
    if memory == "B":
        rule, moves, nxt = phase_one(k, q, b, legal)
        return [(rule, m, nxt) for m in moves]
    if memory == "S":
        axes = [a for a in (RANK, FILE) if cage_depth(k, q, b, a) is not None]
        if not axes:
            gaps.append(("phase two without a cage", None))
            return []
        out = []
        for axis in axes:
            rule, moves = phase_three(k, q, b, axis, legal, gaps)
            out += [(rule, m, axis) for m in moves]
        return out
    rule, moves = phase_three(k, q, b, memory, legal, gaps)
    return [(rule, m, memory) for m in moves]


# ---- Exploration under the document alone ---------------------------------


def explore():
    starts = [(k, q, b) for k in range(64) for q in range(64) for b in range(64)
              if legal_wtm(k, q, b)]
    index, nodes, stack = {}, [], []

    def intern(state):
        if state not in index:
            index[state] = len(nodes)
            nodes.append(state)
            stack.append(state)
        return index[state]

    roots = [intern((k, q, b, start_memory(k, q, b))) for k, q, b in starts]
    edges, gaps_at, problems = {}, {}, Counter()
    while stack:
        state = stack.pop()
        k, q, b, mem = state
        gaps = []
        acts = instructed(k, q, b, mem, gaps)
        if gaps:
            gaps_at[state] = gaps
        out = []
        for rule, (nk, nq), nmem in acts:
            if mate(nk, nq, b):
                out.append((rule, None, "mate"))
                continue
            if stalemate(nk, nq, b):
                problems[(rule, "stalemate")] += 1
                out.append((rule, None, "fail"))
                continue
            if nmem == ("end",):
                problems[(rule, "no mate after Z6")] += 1
                out.append((rule, None, "fail"))
                continue
            for r in black_replies(nk, nq, b):
                if r == nq:
                    problems[(rule, "queen captured")] += 1
                    out.append((rule, r, "fail"))
                else:
                    out.append((rule, r, intern((nk, nq, r, nmem))))
        edges[state] = (acts, out)
    return starts, roots, nodes, edges, gaps_at, problems


def solve(nodes, edges):
    sys.setrecursionlimit(100_000)
    value, busy = {}, set()

    def val(s):
        if s in value:
            return value[s]
        if s in busy:
            return None
        busy.add(s)
        acts, out = edges[s]
        best = 0 if acts else None
        for rule, reply, tgt in out:
            if tgt == "mate":
                v = 1
            elif tgt == "fail":
                v = None
            else:
                sub = val(nodes[tgt])
                v = None if sub is None else sub + 1
            if v is None:
                best = None
                break
            best = max(best, v)
        busy.discard(s)
        value[s] = best
        return best

    for s in nodes:
        val(s)
    return value


# ---- Comparison with the exported Rust graph -------------------------------


def parse_fen(fen):
    pieces = {}
    for i, row in enumerate(fen.split()[0].split("/")):
        f = 0
        for ch in row:
            if ch.isdigit():
                f += int(ch)
            else:
                pieces[ch] = sq(f, 7 - i)
                f += 1
    return pieces["K"], pieces["Q"], pieces["k"]


def rust_memory(text, k, q, b):
    """Map the controller's remembered state to this model's, from the position."""
    axis = None if "axis: None" in text else RANK if "Rank" in text.split("phase")[0] else FILE
    if "phase: Start" in text:
        return ("P0", b)
    if "AfterBuild" in text:
        return "B1c"
    if "Finish" in text or "CompleteCorner" in text:
        corner = int(text.split("corner: ")[1].split(",")[0])
        if "Finish" in text:
            return ("Z5", corner, q)  # the queen stays on its post
        return ("Z4", corner, k)      # our king stands on the blocked post
    if axis is not None:
        return axis
    return "S" if has_cage(k, q, b) else "B"


def read_graph(path):
    nodes, edges, source = {}, defaultdict(list), None
    with open(path) as fh:
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if p[0] == "source":
                source = p[1]
            elif p[0] == "node":
                k, q, b = parse_fen(p[5])
                nodes[p[1]] = dict(k=k, q=q, b=b, root=p[2] == "1",
                                   value=None if p[4] == "-" else int(p[4]),
                                   mem=rust_memory(p[6], k, q, b), raw=p[6])
            elif p[0] == "edge":
                edges[p[1]].append(dict(white=p[3], target=p[5], label=p[6].split()[0]))
    return source, nodes, edges


def compare(path):
    source, rnodes, redges = read_graph(path)
    move_mismatch, cont_mismatch, examples = 0, 0, []
    for idx, n in rnodes.items():
        k, q, b = n["k"], n["q"], n["b"]
        mine = {}
        for rule, (nk, nq), nmem in instructed(k, q, b, n["mem"], []):
            frm, to = (k, nk) if nk != k else (q, nq)
            mine[(name(frm) + name(to), rule)] = nmem
        theirs = {(e["white"], e["label"]) for e in redges[idx]}
        if set(mine) != theirs:
            move_mismatch += 1
            if len(examples) < 10:
                examples.append(dict(position=f"K{name(k)} Q{name(q)} v K{name(b)}",
                                     memory=n["raw"], document=sorted(mine), rust=sorted(theirs)))
            continue
        for e in redges[idx]:
            if e["target"] == "-":
                continue
            t = rnodes[e["target"]]
            want = resolve(t["k"], t["q"], t["b"], mine[(e["white"], e["label"])])
            got = resolve(t["k"], t["q"], t["b"], t["mem"])
            if want != got:
                cont_mismatch += 1
                if len(examples) < 10:
                    examples.append(dict(position=f"K{name(k)} Q{name(q)} v K{name(b)}",
                                         move=e["white"], document_next=str(want), rust_next=str(got)))
    roots = {(n["k"], n["q"], n["b"]): n["value"] for n in rnodes.values() if n["root"]}
    return source, len(rnodes), move_mismatch, cont_mismatch, examples, roots


def main():
    global TABLE
    doc, graph = sys.argv[1], sys.argv[2]
    out = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    TABLE = corner_table(open(doc).read())
    result = {}
    source, nstates, mm, cm, examples, rust_roots = compare(graph)
    result.update(rust_source=source, rust_states=nstates, rule_or_move_mismatch_states=mm,
                  continuation_mismatch_edges=cm, mismatch_examples=examples)
    print(json.dumps(result, indent=1))
    starts, roots, nodes, edges, gaps_at, problems = explore()
    value = solve(nodes, edges)
    root_vals = {nodes[r][:3]: value[nodes[r]] for r in roots}
    mating = [v for v in root_vals.values() if v is not None]
    differ = [p for p, v in root_vals.items() if v != rust_roots.get(p)]
    rule_use = Counter()
    for s in nodes:
        for rule in {r for r, _, _ in edges[s][0]}:
            rule_use[rule] += 1
    entry = Counter()
    for k, q, b in starts:
        if phase_zero_entry(k, q, b):
            entry["opposition" if kings_opposition(k, b) else "knight only"] += 1
    model = dict(
        starts=len(starts), states=len(nodes), mating_starts=len(mating),
        max_white_moves=max(mating) if mating else None,
        mean_longest=sum(mating) / len(mating) if mating else None,
        starts_whose_value_differs_from_rust=len(differ),
        differing_examples=[(f"K{name(p[0])} Q{name(p[1])} v K{name(p[2])}", root_vals[p], rust_roots.get(p))
                            for p in differ[:6]],
        gap_states=len(gaps_at),
        gaps=Counter(g[0] for gs in gaps_at.values() for g in gs),
        gap_examples=[f"K{name(s[0])} Q{name(s[1])} v K{name(s[2])} {s[3]}: {gs}"
                      for s, gs in list(gaps_at.items())[:8]],
        problems={f"{r} {w}": c for (r, w), c in problems.items()},
        rule_use_states=dict(sorted(rule_use.items())),
        phase_zero_starts=dict(entry),
    )
    result["document_model"] = model
    print(json.dumps(model, indent=1, default=str))
    if out:
        with open(out, "w") as fh:
            json.dump(result, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
