#!/usr/bin/env python3
"""Independent model of the KRK half-board core method, from the text alone.

Written from docs/methods/krk-half-board-method.md ("The words" and
"Instructions", core rules only; the optional FR0/FF0 are excluded). It
imports no repository code. Chess mechanics are hand-written and checked
against python-chess on every legal start. Gaps in the text are counted and
reported, never repaired: no stalemate filter, no fallback move.

  python3 -X utf8 review-process/review/krk_half_document_model.py [GRAPH.tsv]

Explores every legal start under every permitted White choice and every legal
Black reply, then compares every reached state with `krk_daniel --half graph`
(run when no TSV is given): rule, complete move set, and the axis carried by
phase-three moves. Writes a JSON summary to stdout.
"""
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = 'abcdefgh'


def sq(f, r):
    return (f, r)


def name(s):
    return FILES[s[0]] + str(s[1] + 1)


def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def on_board(f, r):
    return 0 <= f < 8 and 0 <= r < 8


def sign(x):
    return (x > 0) - (x < 0)


KING_STEPS = [(df, dr) for df in (-1, 0, 1) for dr in (-1, 0, 1) if df or dr]
CORNERS = {(0, 0), (0, 7), (7, 0), (7, 7)}


# ---- Chess mechanics -------------------------------------------------------

def rook_attacks(wr, blockers):
    """Squares the rook attacks, sliding until (and including) a blocker."""
    out = set()
    for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f, r = wr[0] + df, wr[1] + dr
        while on_board(f, r):
            out.add((f, r))
            if (f, r) in blockers:
                break
            f, r = f + df, r + dr
    return out


def black_in_check(wk, wr, bk):
    return wr is not None and bk in rook_attacks(wr, {wk, bk})


def black_moves(wk, wr, bk):
    """Legal black king destinations (capturing the rook allowed if unprotected)."""
    out = []
    for df, dr in KING_STEPS:
        t = (bk[0] + df, bk[1] + dr)
        if not on_board(*t) or cheb(t, wk) <= 1:
            continue
        if t == wr:
            out.append(t)  # protection already excluded by cheb(t, wk) <= 1
            continue
        if t in rook_attacks(wr, {wk}):  # black king removed: x-ray along the line
            continue
        out.append(t)
    return out


def white_moves(wk, wr, bk):
    """Legal White moves as (piece, from, to)."""
    out = []
    for df, dr in KING_STEPS:
        t = (wk[0] + df, wk[1] + dr)
        if on_board(*t) and t != wr and cheb(t, bk) > 1:
            out.append(('K', wk, t))
    for t in rook_attacks(wr, {wk, bk}):
        if t not in (wk, bk):
            out.append(('R', wr, t))
    return out


def apply(pos, move):
    wk, wr, bk = pos
    piece, _, to = move
    return (to, wr, bk) if piece == 'K' else (wk, to, bk)


def uci(move):
    return name(move[1]) + name(move[2])


def fen(pos):
    wk, wr, bk = pos
    rows = []
    for r in range(7, -1, -1):
        row, empty = '', 0
        for f in range(8):
            piece = {wk: 'K', wr: 'R', bk: 'k'}.get((f, r))
            if piece:
                row += (str(empty) if empty else '') + piece
                empty = 0
            else:
                empty += 1
        rows.append(row + (str(empty) if empty else ''))
    return '/'.join(rows) + ' w - - 0 1'


def legal_starts():
    squares = [(f, r) for r in range(8) for f in range(8)]
    for wk in squares:
        for wr in squares:
            for bk in squares:
                if len({wk, wr, bk}) == 3 and cheb(wk, bk) > 1 and not black_in_check(wk, wr, bk):
                    yield (wk, wr, bk)


# ---- Symmetry: file play is rank play on the transposed board -------------

def tr(s):
    return (s[1], s[0])


def tpos(pos):
    return tuple(tr(s) for s in pos)


def tmove(move):
    return (move[0], tr(move[1]), tr(move[2]))


# ---- The words -------------------------------------------------------------

def rank_cage(wk, wr, bk, black_to_move=False):
    """Depth of the rank cage, or None. Black to move: also capture-safe."""
    rr = wr[1]
    if not ((bk[1] > rr > wk[1]) or (bk[1] < rr < wk[1])):
        return None
    if black_to_move and cheb(bk, wr) == 1 and cheb(wk, wr) > 1:
        return None
    return 7 - rr if bk[1] > rr else rr


def file_cage(wk, wr, bk, black_to_move=False):
    return rank_cage(tr(wk), tr(wr), tr(bk), black_to_move)


def any_cage(pos):
    return rank_cage(*pos) is not None or file_cage(*pos) is not None


def empty_edge_lines(wk, bk):
    """Predicates for the empty edge ranks/files (neither king on them)."""
    lines = []
    for r in (0, 7):
        if wk[1] != r and bk[1] != r:
            lines.append(('rank', r))
    for f in (0, 7):
        if wk[0] != f and bk[0] != f:
            lines.append(('file', f))
    return lines


def on_line(s, line):
    return s[1] == line[1] if line[0] == 'rank' else s[0] == line[1]


# ---- Instructions ----------------------------------------------------------
# A candidate is (move, rule, next_memory). next_memory describes where to
# continue after Black's reply: ('B1',), ('P2',), ('ax', 'R'|'F', 1|3),
# ('Q', 1|2, step). 'start' is the first turn only.

GAPS = Counter()


def rook_move_to(pos, target):
    wk, wr, bk = pos
    for m in white_moves(*pos):
        if m[0] == 'R' and m[2] == target:
            return m
    return None


def phase_zero_rank(pos):
    """Q1 on this board orientation: kings share an edge rank, BK in corner."""
    wk, wr, bk = pos
    if bk not in CORNERS or wk[1] != bk[1] or abs(wk[0] - bk[0]) != 2:
        return None
    neighbour = 1 if bk[1] == 0 else 6
    if wr[1] != neighbour:
        return None
    farther = wr[1] + (1 if bk[1] == 0 else -1)
    return (wr[0], farther)


def q_step(pos, which, step):
    """Steps 2 and 3 of Q1 (which=1); Q2 is evaluated on the transposed board."""
    wk, wr, bk = pos
    if step == 2:
        d = sign(wr[0] - bk[0])
        if d == 0:
            GAPS['Q step 2: rook on black king file'] += 1
            return None
        f = wr[0] + d
        if not on_board(f, wr[1]):
            f = wr[0] - d
        return (f, wr[1])
    return (bk[0], wr[1])


def phase_one(pos):
    wk, wr, bk = pos
    # B1
    rank_c, file_c = [], []
    for m in white_moves(*pos):
        if m[0] != 'R':
            continue
        # B1 (2026-10-23 text): a geometric cage, made on a square that the
        # black king does not attack or that our king guards.
        if not (cheb(m[2], bk) > 1 or cheb(m[2], wk) <= 1):
            continue
        after = apply(pos, m)
        d = rank_cage(*after)
        if d is not None:
            rank_c.append((d, m))
        d = file_cage(*after)
        if d is not None:
            file_c.append((d, m))
    chosen = set()
    for group in (rank_c, file_c):
        if group:
            best = min(d for d, _ in group)
            chosen |= {m for d, m in group if d == best}
    if chosen:
        return [(m, 'B1', ('P2',)) for m in sorted(chosen)]
    # B2
    lines = empty_edge_lines(wk, bk)
    if not any(on_line(wr, line) for line in lines):  # B2 no longer excludes corners
        out = [m for m in white_moves(*pos) if m[0] == 'R'
               and any(on_line(m[2], line) for line in lines) and cheb(m[2], bk) > 1]
        if out:
            return [(m, 'B2', ('B1',)) for m in sorted(out)]
    # B3
    if wr not in CORNERS:
        out = [m for m in white_moves(*pos) if m[0] == 'R' and m[2] in CORNERS and cheb(m[2], bk) > 1]
        if out:
            return [(m, 'B3', ('B1',)) for m in sorted(out)]
    # B4
    out = [m for m in white_moves(*pos) if m[0] == 'R' and m[2] in CORNERS and cheb(m[2], bk) > 1]
    if out:
        return [(m, 'B4', ('B1',)) for m in sorted(out)]
    return []


def rank_play(pos, first):
    """FR rules from FR`first`; on a transposed board this is file play."""
    wk, wr, bk = pos
    rr = wr[1]
    depth = rank_cage(*pos)
    d = sign(bk[1] - rr) if depth is not None else 0
    if depth is None:
        GAPS['phase three without a cage on the chosen axis'] += 1
    far_end = 0 if bk[0] >= 4 else 7
    rules = []
    if first <= 1 and depth is not None:  # FR1
        between = [t for t in range(rr + d, bk[1], d)]
        safe = [t for t in between if cheb((wr[0], t), bk) > 1]
        if safe:
            t = max(safe, key=lambda t: abs(t - rr))
            m = rook_move_to(pos, (wr[0], t))
            if m is None:
                GAPS['FR1 destination unreachable'] += 1
            else:
                return [(m, 1, 1)]
    if first <= 2 and depth is not None and abs(bk[1] - rr) >= 2:  # FR2
        if cheb((wr[0], rr + d), bk) <= 1:
            if wr[0] == far_end:
                GAPS['FR2 rook already on the farther end'] += 1
            else:
                m = rook_move_to(pos, (far_end, rr))
                if m is None:
                    GAPS['FR2 farther end unreachable'] += 1
                else:
                    return [(m, 2, 1)]
    if cheb(wr, bk) == 1:  # FR3
        if wr[0] == far_end:
            GAPS['FR3 rook already on the farther end'] += 1
        else:
            m = rook_move_to(pos, (far_end, rr))
            if m is None:
                GAPS['FR3 farther end unreachable'] += 1
            else:
                return [(m, 3, 1)]
    if wk[0] == bk[0] and abs(wk[1] - bk[1]) == 2:  # FR4
        m = rook_move_to(pos, (wr[0], bk[1]))
        if m is None:
            GAPS['FR4 check square unreachable'] += 1
        else:
            return [(m, 4, 3)]
    if depth is not None:  # FR5
        trank = rr - d
        if abs(bk[1] - trank) != 2:
            GAPS['FR5 target undefined (no knight square on target rank)'] += 1
        else:
            target = (bk[0] + 1 if bk[0] <= 3 else bk[0] - 1, trank)
            if wk != target:
                if wk[1] == target[1]:
                    step = (wk[0] + sign(target[0] - wk[0]), wk[1])
                elif wk[0] == target[0]:
                    step = (wk[0], wk[1] + sign(target[1] - wk[1]))
                else:
                    step = (wk[0] + sign(target[0] - wk[0]), wk[1] + sign(target[1] - wk[1]))
                m = ('K', wk, step)
                if m not in white_moves(*pos):
                    GAPS['FR5 prescribed step illegal'] += 1
                    return []
                return [(m, 5, 1)]
    # FR6
    dest = far_end if wr[0] != far_end else (1 if far_end == 0 else 6)
    m = rook_move_to(pos, (dest, rr))
    if m is None:
        GAPS['FR6 destination unreachable'] += 1
        return []
    return [(m, 6, 1)]


def phase_three(pos, axis, first=1):
    if axis == 'R':
        return [(m, f'FR{n}', ('ax', 'R', k)) for m, n, k in rank_play(pos, first)]
    out = rank_play(tpos(pos), first)
    return [(tmove(m), f'FF{n}', ('ax', 'F', k)) for m, n, k in out]


def phase_two_then_three(pos):
    if not any_cage(pos):  # entry fails: skip phase two; phase three not entered
        GAPS['phase two skipped: no cage'] += 1
        return []
    axes = []
    if rank_cage(*pos) is not None:
        axes.append('R')
    if file_cage(*pos) is not None:
        axes.append('F')
    out = []
    for axis in axes:  # S1, S2 or S3
        out += phase_three(pos, axis)
    return out


def candidates(pos, memory):
    kind = memory[0]
    if kind == 'start':
        target = phase_zero_rank(pos)
        if target:
            return [(rook_move_to(pos, target), 'Q1', ('Q', 1, 2))]
        target = phase_zero_rank(tpos(pos))
        if target:
            return [(tmove(rook_move_to(tpos(pos), target)), 'Q2', ('Q', 2, 2))]
        if not any_cage(pos):
            return phase_one(pos)
        return phase_two_then_three(pos)
    if kind == 'B1':
        return phase_one(pos)
    if kind == 'P2':
        return phase_two_then_three(pos)
    if kind == 'ax':
        return phase_three(pos, memory[1], memory[2])
    _, which, step = memory
    view = pos if which == 1 else tpos(pos)
    target = q_step(view, which, step)
    if target is None:
        return []
    m = rook_move_to(view, target)
    if m is None:
        GAPS[f'Q{which} step {step} unreachable'] += 1
        return []
    m = m if which == 1 else tmove(m)
    nxt = ('Q', which, 3) if step == 2 else ('done',)
    return [(m, f'Q{which}', nxt)]


# ---- Exploration -----------------------------------------------------------

def explore():
    roots = list(legal_starts())
    graph = {}
    failures = defaultdict(set)
    stack = [(p, ('start',)) for p in roots]
    while stack:
        state = stack.pop()
        if state in graph:
            continue
        pos, memory = state
        cands = candidates(pos, memory)
        if not cands or any(m is None for m, _, _ in cands):
            failures['no move'].add(state)
            graph[state] = []
            continue
        out = []
        for m, rule, nxt in cands:
            after = apply(pos, m)
            replies = black_moves(*after)
            if not replies:
                if black_in_check(*after):
                    out.append((m, rule, nxt, None))
                else:
                    failures['stalemate'].add(state)
                    out.append((m, rule, nxt, 'fail'))
                continue
            children = []
            for b in replies:
                if b == after[1]:
                    failures['rook lost'].add(state)
                    children.append('fail')
                    continue
                child = ((after[0], after[1], b), nxt)
                if nxt == ('done',):
                    failures['Q sequence did not mate'].add(state)
                    children.append('fail')
                    continue
                children.append(child)
                stack.append(child)
            out.append((m, rule, nxt, children))
        graph[state] = out
    return roots, graph, failures


def longest(graph):
    """Longest White-move count to mate under all choices/replies; cycle check."""
    value, colour, cyclic = {}, {}, set()
    for start in graph:
        if start in value:
            continue
        work = [(start, False)]
        while work:
            s, done = work.pop()
            if done:
                best = 0
                for _, _, _, children in graph[s]:
                    if children is None:
                        best = max(best, 1)
                    elif children == 'fail':
                        best = float('inf')
                    else:
                        for c in children:
                            v = float('inf') if c == 'fail' else value.get(c, float('inf'))
                            best = max(best, v + 1)
                if not graph[s]:
                    best = float('inf')
                value[s] = best
                colour[s] = 2
                continue
            if colour.get(s) == 2:
                continue
            if colour.get(s) == 1:
                continue
            colour[s] = 1
            work.append((s, True))
            for _, _, _, children in graph[s]:
                if isinstance(children, list):
                    for c in children:
                        if c == 'fail':
                            continue
                        if colour.get(c) == 1:
                            cyclic.add(c)
                        elif colour.get(c) is None:
                            work.append((c, False))
    return value, cyclic


def board_cycles(graph):
    """Any cycle in the board-only projection (White-to-move boards)?"""
    succ = defaultdict(set)
    for (pos, _), out in graph.items():
        for _, _, _, children in out:
            if isinstance(children, list):
                succ[pos] |= {c[0] for c in children if c != 'fail'}
    indeg = Counter()
    for p, cs in succ.items():
        for c in cs:
            indeg[c] += 1
    nodes = set(succ) | {c for cs in succ.values() for c in cs}
    ready = [n for n in nodes if indeg[n] == 0]
    seen = 0
    while ready:
        n = ready.pop()
        seen += 1
        for c in succ.get(n, ()):
            indeg[c] -= 1
            if indeg[c] == 0:
                ready.append(c)
    return len(nodes) - seen


def real_repetitions(graph):
    """Boards on projected cycles: can one actual line visit them twice?

    Checks White-to-move boards and the Black-to-move boards after White's
    move, following the state graph (memory included), so only real lines.
    """
    succ = {s: [c for _, _, _, ch in out if isinstance(ch, list) for c in ch if c != 'fail']
            for s, out in graph.items()}
    after_board = defaultdict(set)  # Black-to-move board -> states that produce it
    for s, out in graph.items():
        for m, _, _, _ in out:
            after_board[apply(s[0], m)].add(s)
    by_board = defaultdict(list)
    for s in graph:
        by_board[s[0]].append(s)

    def reach(starts):
        seen, work = set(starts), list(starts)
        while work:
            for c in succ[work.pop()]:
                if c not in seen:
                    seen.add(c)
                    work.append(c)
        return seen

    white_rep = black_rep = 0
    for board, states in by_board.items():
        if len(states) < 2:
            continue
        for s in states:
            later = reach(succ[s])
            if any(t in later for t in states):
                white_rep += 1
                break
    for board, producers in after_board.items():
        if len(producers) < 2:
            continue
        for s in producers:
            later = reach(succ[s])
            if any(t in later for t in producers):
                black_rep += 1
                break
    return white_rep, black_rep


# ---- Comparison with the controller graph ----------------------------------

def load_controller(path):
    if path:
        lines = Path(path).read_text().splitlines()
        source = None
    else:
        exe = ROOT / 'target/release/krk_daniel'
        lines = subprocess.run([str(exe), '--half', 'graph'], check=True,
                               capture_output=True, text=True).stdout.splitlines()
    nodes, edges = {}, defaultdict(set)
    header = {}
    for line in lines:
        f = line.split('\t')
        if f[0] in ('source', 'method'):
            header[f[0]] = f[1]
        elif f[0] == 'node':
            nodes[int(f[1])] = (f[2] == '1', f[4], f[5], f[6])
        elif f[0] == 'edge':
            edges[int(f[1])].add((f[3], f[6].split()[0], None if f[5] == '-' else int(f[5])))
    def axis(i):
        mem = nodes[i][3]
        return 'R' if 'Some(Rank)' in mem.split('quick')[0] else 'F' if 'Some(File)' in mem.split('quick')[0] else None
    by_fen = defaultdict(list)
    for i, (root, value, fen_, mem) in nodes.items():
        sig = set()
        for move, rule, child in edges[i]:
            nxt = axis(child) if child is not None and rule[:2] in ('FR', 'FF') else None
            sig.add((move, rule, nxt))
        by_fen[fen_].append((frozenset(sig), root, value, i))
    return header, nodes, by_fen


def check_mechanics():
    """Every legal start, White move and Black reply against python-chess."""
    import chess
    n = 0
    for pos in legal_starts():
        board = chess.Board(fen(pos))
        mine = {uci(m) for m in white_moves(*pos)}
        if mine != {m.uci() for m in board.legal_moves}:
            raise SystemExit(f'White move mismatch at {fen(pos)}')
        for m in white_moves(*pos):
            after = apply(pos, m)
            b = board.copy(stack=False)
            b.push(chess.Move.from_uci(uci(m)))
            theirs = {x.uci()[2:] for x in b.legal_moves}
            if {name(t) for t in black_moves(*after)} != theirs:
                raise SystemExit(f'Black reply mismatch at {fen(pos)} after {uci(m)}')
            if black_in_check(*after) != b.is_check():
                raise SystemExit(f'check mismatch at {fen(pos)} after {uci(m)}')
            n += 1
    return n


def main():
    if '--mechanics' in sys.argv:
        sys.argv.remove('--mechanics')
        print(json.dumps({'mechanics: White moves checked with all Black replies': check_mechanics()}))
    roots, graph, failures = explore()
    value, cyclic = longest(graph)
    root_values = [value[(p, ('start',))] for p in roots]
    ok = [v for v in root_values if v != float('inf')]
    summary = {
        'legal starts': len(roots),
        'starts mating under every choice and reply': len(ok),
        'max L(s)': max(ok) if len(ok) == len(roots) else None,
        'mean L(s)': sum(ok) / len(ok) if len(ok) == len(roots) else None,
        'sum L(s)': sum(ok),
        'model states (White to move)': len(graph),
        'failures': {k: len(v) for k, v in failures.items()},
        'state cycles': len(cyclic),
        'board-projection nodes on cycles': board_cycles(graph),
        'boards repeatable on an actual line (White to move, Black to move)': real_repetitions(graph),
        'gaps counted while exploring': dict(GAPS),
        'starred rules giving more than one move (states)': dict(Counter(
            rule for out in graph.values() for rule in {r for _, r, _, _ in out}
            if rule[:2] in ('FR', 'FF', 'Q1', 'Q2') and sum(r == rule for _, r, _, _ in out) > 1)),
        'unstarred rules giving exactly one move (states)': dict(Counter(
            rule for out in graph.values() for rule in {r for _, r, _, _ in out}
            if rule[:1] == 'B' and sum(r == rule for _, r, _, _ in out) == 1)),
        'rule usage (candidate edges)': dict(Counter(rule for out in graph.values() for _, rule, _, _ in out)),
    }
    header, nodes, by_fen = load_controller(sys.argv[1] if len(sys.argv) > 1 else None)
    summary['controller'] = {**header, 'nodes': len(nodes)}
    matched, unmatched, values_differ = set(), [], []
    for (pos, memory), out in graph.items():
        sig = frozenset((uci(m), rule, nxt[1] if rule[:2] in ('FR', 'FF') and ch is not None else None)
                        for m, rule, nxt, ch in out)
        hits = [h for h in by_fen.get(fen(pos), []) if h[0] == sig]
        if not hits:
            unmatched.append({'fen': fen(pos), 'memory': memory,
                              'model': sorted(sig),
                              'controller': [sorted(h[0]) for h in by_fen.get(fen(pos), [])]})
        for h in hits:
            matched.add(h[3])
        if memory == ('start',) and hits:
            root = [h for h in hits if h[1]]
            v = value[(pos, memory)]
            if root and str(v) != root[0][2]:
                values_differ.append((fen(pos), v, root[0][2]))
    summary['comparison'] = {
        'model states without an identical controller node': len(unmatched),
        'controller nodes matched by some model state': len(matched),
        'controller nodes unmatched': len(nodes) - len(matched),
        'root longest-line values differing': len(values_differ),
        'examples': unmatched[:5],
        'value examples': values_differ[:5],
    }
    print(json.dumps(summary, indent=1, default=str))


if __name__ == '__main__':
    main()
