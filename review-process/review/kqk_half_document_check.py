"""Independent check of the KQK half-board instructions, written from
docs/methods/kqk-half-board-method.md alone (no repository code imported).

Usage: python kqk_half_document_check.py GRAPH.tsv [--json OUT]
GRAPH.tsv is `kqk_daniel --half graph` output.

The model reads the document literally and records every place where the
text does not determine a move ("gaps") instead of repairing it. Squares are
0..63, a1 = 0, file = s % 8, rank = s // 8.
"""
import json
import sys
from functools import lru_cache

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


def candidates(k, q, b, moves):
    """Global condition: a move producing stalemate is not a candidate."""
    return [m for m in moves if not stalemate(m[0], m[1], b)]


def phase_one(k, q, b, legal):
    """Return (rule, moves) from B1-B3 for a phase-one position."""
    queen = [m for m in legal if m[0] == k]
    safe = [m for m in queen if not adjacent(m[1], b) or adjacent(m[1], k)]
    safe = candidates(k, q, b, safe)
    chosen = []
    for axis in (RANK, FILE):
        depths = {m: cage_depth(k, m[1], b, axis) for m in safe}
        have = [d for d in depths.values() if d is not None]
        if have:
            chosen += [m for m, d in depths.items() if d == min(have) and m not in chosen]
    if chosen:
        return "B1", chosen
    if not on_empty_edge_line(q, k, b) and q not in CORNERS:
        moves = [m for m in queen if on_empty_edge_line(m[1], k, b) and not adjacent(m[1], b)]
        return "B2", candidates(k, q, b, moves)
    moves = [m for m in queen if m[1] in CORNERS and not adjacent(m[1], b)]
    return "B3", candidates(k, q, b, moves)


def phase_three(k, q, b, axis, legal, gaps):
    """First of FR1..FR6 (or FF) that supplies a candidate."""
    p = "FR" if axis == RANK else "FF"
    depth = cage_depth(k, q, b, axis)
    if depth is None:
        gaps.append(("held cage missing", axis))
        return None, []
    qc, kc, bc = coord(q, axis), coord(k, axis), coord(b, axis)
    toward_black = 1 if bc > qc else -1
    # 1 Tighten cage: unattacked square, tighten as far as possible.
    t = [m for m in legal if m[0] == k and not adjacent(m[1], b)]
    def tightened(m):
        d = cage_depth(k, m[1], b, axis)
        return d is not None and d < depth

    t = [m for m in candidates(k, q, b, t) if tightened(m)]
    if t:
        best = min(cage_depth(k, m[1], b, axis) for m in t)
        return p + "1", [m for m in t if cage_depth(k, m[1], b, axis) == best]

    def two():
        one = make(axis, along(q, axis), qc + toward_black)
        if cage_depth(k, one, b, axis) is not None and adjacent(one, b):
            return (k, make(axis, far_edge(b, axis), qc))

    def four():
        if opposition(k, b, axis):
            return (k, make(axis, along(q, axis), bc))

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
            return p + "5?", []  # the text does not determine a move: report
        if move is None:
            continue
        if move in legal and candidates(k, q, b, [move]):
            return p + str(number), [move]
        why = "illegal" if move not in legal else "stalemate"
        key = f"{p}{number} {why}"
        FALLTHROUGH[key] = FALLTHROUGH.get(key, 0) + 1
    return None, []


FALLTHROUGH = {}


def instructed(k, q, b, memory, gaps, b2_reading="literal"):
    """List of (rule, move, next memory). memory: 'B', 'S', RANK or FILE.

    'B' = phase one (start without cage, or "continue with B1");
    'S' = phase two pending selection (start with cage, or after B1).
    b2_reading: "literal" applies B1 after a B2/B3 continuation even if a cage
    exists; "entry" treats that state as phase two.
    """
    legal = white_moves(k, q, b)
    has = [a for a in (RANK, FILE) if cage_depth(k, q, b, a) is not None]
    if memory == "B" and has and b2_reading == "entry":
        memory = "S"
    if memory == "B":
        rule, moves = phase_one(k, q, b, legal)
        nxt = "S" if rule == "B1" else "B"
        return [(rule, m, nxt) for m in moves]
    if memory == "S":
        if not has:
            gaps.append(("phase two without a cage", None))
            return []
        out = []
        for axis in has:  # S1, S2 or S3
            rule, moves = phase_three(k, q, b, axis, legal, gaps)
            out += [(rule, m, axis) for m in moves]
        return out
    rule, moves = phase_three(k, q, b, memory, legal, gaps)
    return [(rule, m, memory) for m in moves]


def start_memory(k, q, b):
    has = any(cage_depth(k, q, b, a) is not None for a in (RANK, FILE))
    return "S" if has else "B"


# ---- Full exploration ------------------------------------------------------


def explore(b2_reading):
    starts = [
        (k, q, b)
        for k in range(64)
        for q in range(64)
        for b in range(64)
        if legal_wtm(k, q, b)
    ]
    index, nodes, gaps_at = {}, [], {}
    stack = []

    def intern(state):
        if state not in index:
            index[state] = len(nodes)
            nodes.append(state)
            stack.append(state)
        return index[state]

    roots = [intern((k, q, b, start_memory(k, q, b))) for k, q, b in starts]
    edges = {}
    while stack:
        state = stack.pop()
        k, q, b, mem = state
        gaps = []
        acts = instructed(k, q, b, mem, gaps, b2_reading)
        if gaps:
            gaps_at[state] = gaps
        out = []
        for rule, (nk, nq), nmem in acts:
            if mate(nk, nq, b):
                out.append((rule, (nk, nq), None, "mate"))
                continue
            for r in black_replies(nk, nq, b):
                if r == nq:
                    out.append((rule, (nk, nq), r, "capture"))
                else:
                    out.append((rule, (nk, nq), r, intern((nk, nq, r, nmem))))
        edges[state] = (acts, out)
    return starts, roots, nodes, edges, gaps_at


def solve(nodes, edges):
    """Longest line under all permitted choices and replies; None = fails."""
    sys.setrecursionlimit(100_000)
    value, busy = {}, set()

    def val(s):
        if s in value:
            return value[s]
        if s in busy:
            return None  # cycle: no guaranteed mate
        busy.add(s)
        acts, out = edges[s]
        best = 0 if acts else None
        for rule, mv, reply, tgt in out:
            if tgt == "mate":
                v = 1
            elif tgt == "capture":
                v = None
            else:
                sub = val(_NODES[tgt])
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


_NODES = []


def phase_one_bound(nodes, edges):
    """Longest run of White moves made in phase one (memory 'B')."""
    memo = {}

    def run(s):
        if s in memo:
            return memo[s]
        memo[s] = None
        acts, out = edges[s]
        best = 0
        for rule, mv, reply, tgt in out:
            if not rule.startswith("B"):
                continue
            v = 1
            if isinstance(tgt, int) and _NODES[tgt][3] == "B":
                sub = run(_NODES[tgt])
                if sub is None:
                    return None
                v = 1 + sub
            best = max(best, v)
        memo[s] = best
        return best

    return max((run(s) or 0) for s in nodes if s[3] == "B")


# ---- Comparison with the exported Rust graph ------------------------------


def parse_square(text):
    return FILES.index(text[0]) + 8 * (int(text[1]) - 1)


def parse_fen(fen):
    rows = fen.split()[0].split("/")
    pieces = {}
    for i, row in enumerate(rows):
        f = 0
        for ch in row:
            if ch.isdigit():
                f += int(ch)
            else:
                pieces[ch] = sq(f, 7 - i)
                f += 1
    return pieces["K"], pieces["Q"], pieces["k"]


def read_graph(path):
    nodes, edges = {}, {}
    source = None
    with open(path) as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if parts[0] == "source":
                source = parts[1]
            elif parts[0] == "node":
                idx = int(parts[1])
                k, q, b = parse_fen(parts[5])
                axis = parts[6].split("axis: ")[1]
                axis = None if axis.startswith("None") else RANK if "Rank" in axis else FILE
                nodes[idx] = dict(
                    k=k, q=q, b=b, axis=axis, root=parts[2] == "1",
                    failed=parts[3] == "1", value=None if parts[4] == "-" else int(parts[4]),
                )
                edges[idx] = []
            elif parts[0] == "edge":
                idx = int(parts[1])
                edges[idx].append(
                    dict(white=parts[3], black=parts[4], target=parts[5], label=parts[6])
                )
    return source, nodes, edges


def compare(path):
    source, rnodes, redges = read_graph(path)
    mismatches, axis_mismatch = [], 0
    for idx, n in rnodes.items():
        k, q, b = n["k"], n["q"], n["b"]
        has = any(cage_depth(k, q, b, a) is not None for a in (RANK, FILE))
        mem = n["axis"] if n["axis"] else ("S" if has else "B")
        gaps = []
        mine = {}
        for rule, (nk, nq), nmem in instructed(k, q, b, mem, gaps):
            frm, to = (k, nk) if nk != k else (q, nq)
            mine[(name(frm) + name(to), rule)] = nmem
        theirs = {}
        for e in redges[idx]:
            theirs[(e["white"], e["label"].split()[0])] = None
        if set(mine) != set(theirs):
            mismatches.append((idx, n, sorted(mine), sorted(theirs), gaps))
        # Next-memory check: each Rust edge's target memory against the document.
        for e in redges[idx]:
            if e["target"] == "-":
                continue
            t = rnodes[int(e["target"])]
            key = (e["white"], e["label"].split()[0])
            want = mine.get(key)
            if want is None:
                continue
            got = t["axis"] if t["axis"] else (
                "S" if any(cage_depth(t["k"], t["q"], t["b"], a) is not None for a in (RANK, FILE)) else "B"
            )
            if want != got:
                axis_mismatch += 1
    return source, rnodes, redges, mismatches, axis_mismatch


def fen_of(k, q, b):
    return f"White K{name(k)} Q{name(q)}, Black K{name(b)}"


def move_text(k, q, mv):
    nk, nq = mv
    return ("K" + name(nk)) if nk != k else ("Q" + name(nq))


def document_examples():
    """The worked examples in the document's Examples section."""
    def at(k, q, b, mem):
        gaps = []
        acts = instructed(sq_(k), sq_(q), sq_(b), mem, gaps)
        return sorted({(r, move_text(sq_(k), sq_(q), m)) for r, m, _ in acts}), gaps

    out = {}
    out["Kc4 Qg4 v Ka4"] = at("c4", "g4", "a4", "B")
    out["Kc4 Qh4 v Ka3 after B2"] = at("c4", "h4", "a3", "B")
    out["Kc4 Qh4 v Ka5 after B2"] = at("c4", "h4", "a5", "B")
    out["Ka1 Qc3 v Ke4 cages"] = [a for a in (RANK, FILE) if cage_depth(sq_("a1"), sq_("c3"), sq_("e4"), a)]
    out["Ka1 Qc5 v Ka8"] = at("a1", "c5", "a8", "S")
    out["Ka1 Qb6 v Ka8"] = at("a1", "b6", "a8", "S")
    out["Ka1 Qc7 v Ka8"] = at("a1", "c7", "a8", "S")
    out["Ka3 Qc2 v Ka1"] = at("a3", "c2", "a1", "S")
    out["Qc1 mates"] = mate(sq_("a3"), sq_("c1"), sq_("a1"))
    out["Qc7 stalemates (Ka1 v Ka8)"] = stalemate(sq_("a1"), sq_("c7"), sq_("a8"))
    out["Kb2 stalemates (Qc7 v Ka8)"] = stalemate(sq_("b2"), sq_("c7"), sq_("a8"))
    return out


def sq_(text):
    return parse_square(text)


def main():
    global _NODES
    path = sys.argv[1]
    out = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    result = {}
    FALLTHROUGH.clear()
    source, rnodes, redges, mismatches, axis_mismatch = compare(path)
    result["rust_source"] = source
    result["rust_states"] = len(rnodes)
    result["rust_white_choices"] = sum(len({(e["white"], e["label"]) for e in es}) for es in redges.values())
    result["rule_or_move_mismatches"] = len(mismatches)
    result["continuation_mismatches"] = axis_mismatch
    result["mismatch_examples"] = [
        dict(state=idx, position=fen_of(n["k"], n["q"], n["b"]), axis=n["axis"],
             document=m, rust=r, gaps=g)
        for idx, n, m, r, g in mismatches[:10]
    ]
    result["fallthrough_on_rust_states"] = dict(sorted(FALLTHROUGH.items()))
    rust_label_use = {}
    for idx, es in redges.items():
        for lab in {e["label"].split()[0] for e in es}:
            rust_label_use[lab] = rust_label_use.get(lab, 0) + 1
    result["rust_rule_use_by_source_state"] = dict(sorted(rust_label_use.items()))
    rust_roots = {
        (n["k"], n["q"], n["b"]): n["value"] for n in rnodes.values() if n["root"]
    }
    result["examples"] = document_examples()

    # Initial selection counts (S1/S2/S3 or preparation).
    sel = {"S1": 0, "S2": 0, "S3": 0, "phase one": 0}
    for k, q, b in rust_roots:
        r_, f_ = (cage_depth(k, q, b, a) is not None for a in (RANK, FILE))
        sel["S3" if r_ and f_ else "S1" if r_ else "S2" if f_ else "phase one"] += 1
    result["initial_selection"] = sel
    print(json.dumps(result, indent=1, default=str))

    for reading in ("literal", "entry"):
        FALLTHROUGH.clear()
        starts, roots, nodes, edges, gaps_at = explore(reading)
        _NODES = nodes
        value = solve(nodes, edges)
        root_vals = {nodes[r][:3]: value[nodes[r]] for r in roots}
        mating = [v for v in root_vals.values() if v is not None]
        differ = [p for p, v in root_vals.items() if v != rust_roots.get(p)]
        b_cage = [
            s for s in nodes if s[3] == "B"
            and any(cage_depth(s[0], s[1], s[2], a) is not None for a in (RANK, FILE))
        ]
        rule_use = {}
        for s in nodes:
            for rule, mv, nmem in edges[s][0]:
                rule_use.setdefault(rule, set()).add(s)
        b_cage_examples = []
        for s in sorted(b_cage)[:4]:
            g = []
            lit = instructed(*s, g, "literal")
            ent = instructed(*s, g, "entry")
            b_cage_examples.append(dict(
                position=fen_of(*s[:3]),
                literal_B1=sorted({move_text(s[0], s[1], m) for _, m, _ in lit}),
                phase_entry=sorted({(r, move_text(s[0], s[1], m)) for r, m, _ in ent}),
            ))
        r = dict(
            starts=len(starts), states=len(nodes), mating_starts=len(mating),
            max_white_moves=max(mating) if mating else None,
            mean_longest=sum(mating) / len(mating) if mating else None,
            starts_whose_longest_line_differs_from_rust=len(differ),
            differing_examples=[(fen_of(*p), root_vals[p], rust_roots.get(p)) for p in differ[:5]],
            gap_states=len(gaps_at),
            gap_kinds=sorted({g[0] for gs in gaps_at.values() for g in gs}),
            gap_examples=[
                f"{fen_of(*s[:3])} [{s[3]}]: {gs}" for s, gs in list(gaps_at.items())[:8]
            ],
            phase_one_states_with_cage=len(b_cage),
            phase_one_with_cage_examples=b_cage_examples,
            phase_one_bound=phase_one_bound(nodes, edges),
            rule_use={k: len(v) for k, v in sorted(rule_use.items())},
            fallthrough=dict(sorted(FALLTHROUGH.items())),
        )
        result["document_" + reading] = r
        print(reading, json.dumps(r, indent=1, default=str))
    if out:
        with open(out, "w") as fh:
            json.dump(result, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
