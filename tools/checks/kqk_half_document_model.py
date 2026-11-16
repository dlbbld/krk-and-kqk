"""Independent model of the KQK half-board method, from the text alone.

The rules below are written from docs/methods/kqk-half-board-method.md and
import no controller code or earlier model. The chess mechanics are this
file's own; tests/test_kqk_half_document_model.py compares them with
python-chess. Gaps in the text are recorded, never repaired, and no
stalemate filter is applied.

  python tools/checks/kqk_half_document_model.py [--binary-dir DIR]
      [--graph PATH] [--output PATH]

It walks `kqk_daniel --half graph` and the model together from every legal
start. In every reached state it compares the rule label and the complete
set of permitted White moves, and it compares Black's legal replies. The
model keeps its own memory (the pending continuation or the held direction),
so the comparison does not depend on how the controller stores its state;
one controller state can be paired with more than one model memory. The
check passes only if every controller state was compared, nothing differs,
the text left no gap and every rule was used.
Default output: target/kqk-half-document-model.json (ignored).
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import checked_graph_source

FILES = "abcdefgh"
CORNERS = (0, 7, 56, 63)


# ---- Chess mechanics ------------------------------------------------------

def sq(f, r):
    return r * 8 + f if 0 <= f < 8 and 0 <= r < 8 else None


def fr(s):
    return s % 8, s // 8


def name(s):
    return FILES[s % 8] + str(s // 8 + 1)


def parse(text):
    return FILES.index(text[0]) + 8 * (int(text[1]) - 1)


def dist(a, b):
    (af, ar), (bf, br) = fr(a), fr(b)
    return max(abs(af - bf), abs(ar - br))


def knight(a, b):
    (af, ar), (bf, br) = fr(a), fr(b)
    return sorted((abs(af - bf), abs(ar - br))) == [1, 2]


RAYS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def queen_reach(q, blockers):
    """Squares a queen on q reaches; a blocker's own square is not included."""
    f, r = fr(q)
    out = []
    for df, dr in RAYS:
        x, y = f + df, r + dr
        while 0 <= x < 8 and 0 <= y < 8 and sq(x, y) not in blockers:
            out.append(sq(x, y))
            x, y = x + df, y + dr
    return out


def queen_hits(q, target, blockers):
    """Whether a queen on q attacks target; blockers stop the ray before them."""
    (f, r), (tf, tr) = fr(q), fr(target)
    df, dr = tf - f, tr - r
    if (df, dr) == (0, 0) or not (df == 0 or dr == 0 or abs(df) == abs(dr)):
        return False
    sf, sr = (df > 0) - (df < 0), (dr > 0) - (dr < 0)
    x, y = f + sf, r + sr
    while (x, y) != (tf, tr):
        if sq(x, y) in blockers:
            return False
        x, y = x + sf, y + sr
    return True


def king_steps(s):
    f, r = fr(s)
    return [sq(f + df, r + dr) for df, dr in RAYS if sq(f + df, r + dr) is not None]


def queen_moves(k, q, b):
    return queen_reach(q, {k, b})


def king_moves(k, q, b):
    return [t for t in king_steps(k) if t != q and dist(t, b) > 1]


def black_replies(k, q, b):
    """Black's legal king moves, including a capture of an unguarded queen."""
    out = []
    for t in king_steps(b):
        if dist(t, k) <= 1:
            continue
        if t != q and queen_hits(q, t, {k}):
            continue
        out.append(t)
    return out


def in_check(k, q, b):
    return queen_hits(q, b, {k})


# ---- The words --------------------------------------------------------------

def opposition(k, b):
    (kf, kr), (bf, br) = fr(k), fr(b)
    return kf == bf and abs(kr - br) == 2 or kr == br and abs(kf - bf) == 2


def axis_value(s, axis):
    """The rank number in rank play, the file number in file play."""
    return fr(s)[1] if axis == "R" else fr(s)[0]


def cross_value(s, axis):
    return fr(s)[0] if axis == "R" else fr(s)[1]


def make(axis, along, cross):
    """The square with the given line number and position along that line."""
    return sq(cross, along) if axis == "R" else sq(along, cross)


def half_cage(k, q, b, axis):
    """Rank cage or file cage: the kings on opposite sides of the queen's line."""
    line = axis_value(q, axis)
    return (axis_value(b, axis) - line) * (axis_value(k, axis) - line) < 0


def valid_cage(k, q, b, axis):
    return half_cage(k, q, b, axis) and not (b in CORNERS and knight(q, b))


def depth(q, b, axis):
    line = axis_value(q, axis)
    return 7 - line if axis_value(b, axis) > line else line


def corner_knight_bar(square, b, include_corner):
    """A square a knight's move from a corner with Black's king next to that
    corner (and, where the rule says so, in that corner)."""
    for corner in CORNERS:
        if knight(square, corner) and (dist(b, corner) == 1 or include_corner and b == corner):
            return True
    return False


def empty_edge_lines(k, b):
    lines = []
    for axis, value in (("R", 0), ("R", 7), ("F", 0), ("F", 7)):
        if axis_value(k, axis) != value and axis_value(b, axis) != value:
            lines.append((axis, value))
    return lines


def on_line(s, line):
    return axis_value(s, line[0]) == line[1]


def approach_square(q, b, axis):
    """Defined only when Black is on the line immediately next to the queen's line."""
    line, black_line = axis_value(q, axis), axis_value(b, axis)
    if abs(black_line - line) != 1:
        return None
    cross = cross_value(b, axis)
    return make(axis, line - (black_line - line), cross + (1 if cross <= 3 else -1))


def towards(k, target):
    (kf, kr), (tf, tr) = fr(k), fr(target)
    step = lambda a, b: (b > a) - (b < a)
    if kf == tf or kr == tr:
        return sq(kf + step(kf, tf), kr + step(kr, tr))
    return sq(kf + step(kf, tf), kr + step(kr, tr))


# ---- Phase one ----------------------------------------------------------------

def phase_one_entry(k, q, b):
    cages = [axis for axis in "RF" if half_cage(k, q, b, axis)]
    if not cages:
        return True
    if b in CORNERS and knight(q, b):
        return True
    return any(knight(q, corner) and dist(b, corner) == 1 for corner in CORNERS)


def rule_1_1(k, q, b):
    made = {"R": [], "F": []}
    for t in queen_moves(k, q, b):
        if corner_knight_bar(t, b, include_corner=False):
            continue
        if dist(t, b) <= 1 and dist(t, k) > 1:
            continue
        for axis in "RF":
            if valid_cage(k, t, b, axis):
                made[axis].append(t)
    out = set()
    for axis in "RF":
        if made[axis]:
            smallest = min(depth(t, b, axis) for t in made[axis])
            out |= {t for t in made[axis] if depth(t, b, axis) == smallest}
    return [(q, t) for t in sorted(out)]


def rule_1_2(k, q, b):
    lines = empty_edge_lines(k, b)
    if any(on_line(q, line) for line in lines):
        return []
    return [(q, t) for t in queen_moves(k, q, b)
            if dist(t, b) > 1 and any(on_line(t, line) for line in lines)]


def corner_moves(k, q, b):
    return [(q, t) for t in queen_moves(k, q, b) if t in CORNERS and dist(t, b) > 1]


def phase_one(k, q, b, first=1):
    """Check the rules in order from 1.<first>; the first that supplies a candidate."""
    if first <= 1:
        moves = rule_1_1(k, q, b)
        if moves:
            return "1.1", moves
    moves = rule_1_2(k, q, b)
    if moves:
        return "1.2", moves
    if q not in CORNERS:
        moves = corner_moves(k, q, b)
        if moves:
            return "1.3", moves
    moves = corner_moves(k, q, b)
    if moves:
        return "1.4", moves
    return None, []


# ---- Phase two ----------------------------------------------------------------

def tighten(k, q, b, axis):
    if not valid_cage(k, q, b, axis):
        return []
    now = depth(q, b, axis)
    found = [t for t in queen_moves(k, q, b)
             if dist(t, b) > 1 and valid_cage(k, t, b, axis) and depth(t, b, axis) < now]
    if not found:
        return []
    best = min(depth(t, b, axis) for t in found)
    found = [t for t in found if depth(t, b, axis) == best]
    at_knight = [t for t in found if knight(t, b)]
    return [(q, t) for t in (at_knight or found)]


def crossing(k, q, b, axis):
    if not valid_cage(k, q, b, axis):
        return []
    line, black_line = axis_value(q, axis), axis_value(b, axis)
    step = 1 if black_line > line else -1
    cross = cross_value(q, axis)
    square = make(axis, line + step, cross)
    if square is None or square == b:
        return []
    would_tighten = valid_cage(k, square, b, axis) and depth(square, b, axis) < depth(q, b, axis)
    if not would_tighten or dist(square, b) > 1:
        return []
    black_cross = cross_value(b, axis)
    out = []
    for t in queen_moves(k, q, b):
        if axis_value(t, axis) != line or not knight(t, b):
            continue
        # Across the black king's line: on the other side of it from the queen.
        if (cross_value(t, axis) - black_cross) * (cross - black_cross) < 0:
            out.append((q, t))
    return out


def diagonal_check(k, q, b, axis):
    """2.R3 with an edge file; 2.F3 with an edge rank."""
    edge = cross_value(k, axis)
    if not (opposition(k, b) and cross_value(b, axis) == edge and edge in (0, 7)):
        return []
    for corner in CORNERS:
        if cross_value(corner, axis) != edge or dist(b, corner) != 1:
            continue
        cf, cr = fr(corner)
        inward = sq(cf + (2 if cf == 0 else -2), cr + (2 if cr == 0 else -2))
        if q != inward:
            continue
        black_line = axis_value(b, axis)
        if abs(black_line - axis_value(q, axis)) != 1:
            continue
        cross = cross_value(q, axis)
        away = cross + (1 if cross > edge else -1)
        target = make(axis, black_line, away)
        if target is not None and target in queen_moves(k, q, b):
            return [(q, target)]
    return []


def straight_check(k, q, b, axis):
    if not opposition(k, b):
        return []
    black_line = axis_value(b, axis)
    if abs(black_line - axis_value(q, axis)) != 1:
        return []
    target = make(axis, black_line, cross_value(q, axis))
    return [(q, target)] if target in queen_moves(k, q, b) else []


def check_push(k, q, b, axis):
    line, black_line = axis_value(q, axis), axis_value(b, axis)
    if abs(black_line - line) != 1:
        return []
    black_cross = cross_value(b, axis)
    escapes = [make(axis, line, black_cross + d) for d in (-1, 0, 1)]
    escapes = [s for s in escapes if s is not None]
    out = []
    for d in (-2, 2):
        target = make(axis, black_line, black_cross + d)
        if target is None or target not in queen_moves(k, q, b):
            continue
        if corner_knight_bar(target, b, include_corner=False):
            continue
        if all(queen_hits(target, s, {k, b}) or dist(k, s) == 1 for s in escapes):
            out.append((q, target))
    return out


def to_knight_distance(k, q, b, axis):
    line, black_line = axis_value(q, axis), axis_value(b, axis)
    if abs(black_line - line) != 1 or knight(q, b):
        return []
    black_cross = cross_value(b, axis)
    on_side_edge = black_cross in (0, 7) and black_line not in (0, 7)
    king_cross = cross_value(k, axis)
    king_behind = (axis_value(k, axis) == line - (black_line - line)
                   and abs(king_cross - black_cross) in (1, 2))
    out = []
    for d in (-2, 2):
        target = make(axis, line, black_cross + d)
        if target is None or target not in queen_moves(k, q, b):
            continue
        other_side = king_behind and (king_cross - black_cross) * d < 0
        if not (on_side_edge or other_side):
            continue
        if corner_knight_bar(target, b, include_corner=True):
            continue
        out.append((q, target))
    return out


def king_approach(k, q, b, axis):
    target = approach_square(q, b, axis)
    if target is None or k == target:
        return []
    step = towards(k, target)
    return [(k, step)] if step in king_moves(k, q, b) else []


def wait(k, q, b, axis):
    line = axis_value(q, axis)
    cross, black_cross, king_cross = (cross_value(s, axis) for s in (q, b, k))
    between = lambda x, a, c: min(a, c) < x < max(a, c)
    target = None
    if between(black_cross, cross, king_cross) or between(king_cross, cross, black_cross):
        side = 1 if king_cross > black_cross else -1
        near = make(axis, line, black_cross + side)
        if near is not None and corner_knight_bar(near, b, include_corner=False):
            beyond = make(axis, line, black_cross + 2 * side)
            if beyond is not None and beyond != q:
                target = beyond
        else:
            target = near
    if target is None:
        edge = 7 if black_cross <= 3 else 0
        if cross == edge:
            edge += -1 if edge == 7 else 1
        target = make(axis, line, edge)
    return [(q, target)] if target in queen_moves(k, q, b) else []


RULES = [tighten, crossing, diagonal_check, straight_check, check_push,
         to_knight_distance, king_approach, wait]


def phase_two(k, q, b, axis):
    for number, rule in enumerate(RULES, 1):
        moves = rule(k, q, b, axis)
        if moves:
            return f"2.{axis}{number}", moves
    return None, []


# ---- Continuations ---------------------------------------------------------

def choices(memory, k, q, b, gaps):
    """The permitted (label, move) pairs in a state, with the next memory."""
    def select():
        valid = [axis for axis in "RF" if valid_cage(k, q, b, axis)]
        if not valid:
            gaps["phase two entered without a valid half cage"] += 1
        out = []
        for axis in valid:
            label, moves = phase_two(k, q, b, axis)
            if label is None:
                gaps["no rule supplies a move in phase two"] += 1
            out += [(label, move, axis) for move in moves]
        return out

    def one(first):
        label, moves = phase_one(k, q, b, first)
        if label is None:
            gaps["no rule supplies a move in phase one"] += 1
        after = {"1.1": "proceed 2", "1.2": "after 1.2"}.get(label, "continue 1.1")
        return [(label, move, after) for move in moves]

    if memory == "start":
        return one(1) if phase_one_entry(k, q, b) else select()
    if memory == "proceed 2":
        return select()
    if memory == "after 1.2":
        return select() if any(valid_cage(k, q, b, axis) for axis in "RF") else one(1)
    if memory == "continue 1.1":
        return one(1)
    label, moves = phase_two(k, q, b, memory)
    if label is None:
        gaps["no rule supplies a move in phase two"] += 1
    return [(label, move, memory) for move in moves]


# ---- Comparison with the controller's graph -------------------------------

def read_graph(text):
    source = checked_graph_source(text, 'queen-half')
    lines = text.splitlines()
    nodes, roots, edges = {}, [], {}
    for line in lines[2:]:
        f = line.split("\t")
        if f[0] == "node":
            index = int(f[1])
            board = f[5].split()[0]
            pieces, s = {}, 56
            for ch in board:
                if ch == "/":
                    s -= 16
                elif ch.isdigit():
                    s += int(ch)
                else:
                    pieces[ch] = s
                    s += 1
            nodes[index] = (pieces["K"], pieces["Q"], pieces["k"])
            if f[2] == "1":
                roots.append(index)
        elif f[0] == "edge":
            choice = edges.setdefault(int(f[1]), {}).setdefault(
                (f[3], f[6].split()[0]), [])
            choice.append((f[4], None if f[5] == "-" else int(f[5])))
    return source, nodes, roots, edges


def compare(text):
    source, nodes, roots, edges = read_graph(text)
    gaps, differences, used, examples = Counter(), Counter(), Counter(), []
    seen = {(root, "start") for root in roots}
    stack = list(seen)
    while stack:
        index, memory = stack.pop()
        k, q, b = nodes[index]
        model = {}
        for label, (a, t), after in choices(memory, k, q, b, gaps):
            model[(name(a) + name(t), label)] = (a, t, after)
        graph = edges.get(index, {})
        if set(model) != set(graph):
            kind = "rule" if {l for _, l in model} != {l for _, l in graph} else "moves"
            differences[kind] += 1
            if len(examples) < 12:
                examples.append({"position": f"K{name(k)} Q{name(q)} k{name(b)}", "memory": memory,
                                 "model": sorted(f"{m} {l}" for m, l in model),
                                 "controller": sorted(f"{m} {l}" for m, l in graph)})
        for key in set(model) & set(graph):
            a, t, after = model[key]
            used[key[1]] += 1
            nk, nq = (t, q) if a == k else (k, t)
            replies = {name(b) + name(r) for r in black_replies(nk, nq, b)}
            listed = {reply for reply, _ in graph[key]}
            if not replies:
                if graph[key] != [("-", None)] or not in_check(nk, nq, b):
                    differences["terminal"] += 1
                continue
            if replies != listed or len(graph[key]) != len(replies):
                differences["black replies"] += 1
                continue
            for reply, target in graph[key]:
                if nodes.get(target) != (nk, nq, parse(reply[2:])):
                    differences["successor board"] += 1
                    continue
                state = (target, after)
                if state not in seen:
                    seen.add(state)
                    stack.append(state)
    return {"source": source, "starts": len(roots), "controller_states": len(nodes),
            "compared_controller_states": len({index for index, _ in seen}),
            "compared_state_pairs": len(seen), "differences": dict(differences),
            "gaps": dict(gaps), "rule_uses": dict(sorted(used.items())),
            "examples": examples}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary-dir", type=Path, default=ROOT / "target" / "release")
    parser.add_argument("--graph", type=Path, help="an exported graph instead of running the binary")
    parser.add_argument("--output", type=Path, default=ROOT / "target" / "kqk-half-document-model.json")
    args = parser.parse_args()
    if args.graph:
        text = args.graph.read_text(encoding='utf-8')
    else:
        text = subprocess.run([str(args.binary_dir / "kqk_daniel"), "--half", "graph"],
                              check=True, capture_output=True, text=True).stdout
    result = compare(text)
    checker = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    result["checker_sha256_lf"] = hashlib.sha256(checker).hexdigest()
    result["graph_sha256"] = hashlib.sha256(text.encode()).hexdigest()
    document = ROOT / 'docs/methods/kqk-half-board-method.md'
    result["document_sha256_lf"] = hashlib.sha256(
        document.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    expected = {f"1.{i}" for i in range(1, 5)} | {f"2.{axis}{i}" for axis in "RF" for i in range(1, 9)}
    result["passed"] = (not result["differences"] and not result["gaps"]
                        and result["starts"] == 144508
                        and result["compared_controller_states"] == result["controller_states"]
                        and set(result["rule_uses"]) == expected)
    print(json.dumps(result, indent=1))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=1) + "\n")
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
