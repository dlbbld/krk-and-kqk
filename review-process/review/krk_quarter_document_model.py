#!/usr/bin/env python3
"""Independent model of the KRK quarter-board method, from the text alone.

Written from docs/methods/krk-quarter-board-method.md ("The words" and "The
method"). Chess mechanics come from the sibling KRK half-board model, which
is checked against python-chess. The model follows every written
continuation literally and keeps the remembered facts the text asks for
(mating-task allowance, R3's pending rook step, the fixed final targets).
Gaps are counted, never repaired.

  python3 -X utf8 review-process/review/krk_quarter_document_model.py [GRAPH.tsv]

Compares every reached state with `krk_daniel --quarter graph`: rule and the
complete move set at the same position and controller memory class.
"""
import json
import subprocess
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from krk_half_document_model import (  # noqa: E402
    apply, black_in_check, black_moves, cheb, fen, legal_starts, sign, tmove,
    tpos, tr, uci, white_moves, CORNERS)

ROOT = HERE.parents[1]
GAPS = Counter()
NOTES = Counter()


def guarded(s, wk):
    return cheb(s, wk) == 1


def connected(pos):
    return cheb(pos[0], pos[1]) == 1


# ---- The words -------------------------------------------------------------

def cage(pos):
    """(corner, size, files, ranks) of the cage, or None."""
    wk, wr, bk = pos
    if bk[0] == wr[0] or bk[1] == wr[1]:
        return None
    corner = (0 if bk[0] < wr[0] else 7, 0 if bk[1] < wr[1] else 7)
    files = range(min(wr[0], corner[0]), max(wr[0], corner[0]) + 1)
    ranks = range(min(wr[1], corner[1]), max(wr[1], corner[1]) + 1)
    if wk[0] in files and wk[1] in ranks:
        return None
    return corner, len(files) * len(ranks), files, ranks


def in_block(s, c):
    return s[0] in c[2] and s[1] in c[3]


def one_line(pos):
    """'R' (rank cage), 'F' (file cage), 'both' or None."""
    c = cage(pos)
    if c is None:
        return None
    rank = abs(c[0][1] - pos[1][1]) == 1
    file = abs(c[0][0] - pos[1][0]) == 1
    if rank and file:
        return 'both'
    return 'R' if rank else 'F' if file else None


def shrink_targets(pos):
    wk, wr, bk = pos
    if bk[0] == wr[0] or bk[1] == wr[1]:
        return []
    return [(wr[0], wr[1] + sign(bk[1] - wr[1])), (wr[0] + sign(bk[0] - wr[0]), wr[1])]


def final_targets(corner):
    """For a rank cage at `corner`: (rook target, king target)."""
    sx = 1 if corner[0] == 0 else -1
    sy = 1 if corner[1] == 0 else -1
    return (corner[0] + 2 * sx, corner[1] + sy), (corner[0] + sx, corner[1] + 2 * sy)


def is_final_cage(pos, axis, corner):
    view, c = (pos, corner) if axis == 'R' else (tpos(pos), tr(corner))
    rook_t, king_t = final_targets(c)
    sx = 1 if c[0] == 0 else -1
    return view[1] == rook_t and view[0] == king_t and view[2] in (c, (c[0] + sx, c[1]))


# ---- Phase zero: the mating task -------------------------------------------

@lru_cache(maxsize=None)
def mates_within(pos, n):
    """White to move: a forced mate in at most n White moves exists."""
    return bool(task_moves(pos, n))


@lru_cache(maxsize=None)
def task_moves(pos, n):
    out = []
    for m in white_moves(*pos):
        after = apply(pos, m)
        replies = black_moves(*after)
        if not replies:
            if black_in_check(*after):
                out.append(m)
            continue
        if n == 1 or any(b == after[1] for b in replies):
            continue
        if all(mates_within((after[0], after[1], b), n - 1) for b in replies):
            out.append(m)
    return tuple(sorted(out))


def q_rule(pos):
    """Which of Q1, Q2, Q3 applies, or None."""
    wk, _, bk = pos
    if bk in CORNERS:
        cf, cr = bk
        sx, sy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
        if wk in ((cf, cr + 2 * sy), (cf + 2 * sx, cr)):
            return 'Q1'
        if wk in ((cf + 2 * sx, cr + 2 * sy), (cf + sx, cr + 2 * sy), (cf + 2 * sx, cr + sy)):
            return 'Q2'
        return None
    for corner in CORNERS:
        cf, cr = corner
        sx, sy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
        diag = (cf + 2 * sx, cr + 2 * sy)
        if bk == (cf + sx, cr):  # beside the corner on the edge rank
            if wk in ((bk[0], bk[1] + 2 * sy), diag):
                return 'Q3'
        if bk == (cf, cr + sy):  # beside the corner on the edge file
            if wk in ((bk[0] + 2 * sx, bk[1]), diag):
                return 'Q3'
    return None


def zero_entry(pos):
    wk, _, bk = pos
    if bk in CORNERS and cheb(wk, bk) == 2:
        return True
    for corner in CORNERS:
        cf, cr = corner
        sx, sy = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
        diag = (cf + 2 * sx, cr + 2 * sy)
        if bk == (cf + sx, cr) and wk in ((bk[0], bk[1] + 2 * sy), diag):
            return True
        if bk == (cf, cr + sy) and wk in ((bk[0] + 2 * sx, bk[1]), diag):
            return True
    return False


def start_task(pos, label):
    moves = task_moves(pos, 3)
    if not moves:
        GAPS['mating task: no forced mate in three'] += 1
        return []
    return [(m, label, ('task', 2)) for m in moves]


# ---- Phases one to five ----------------------------------------------------

def rook_moves(pos):
    return [m for m in white_moves(*pos) if m[0] == 'R']


def king_moves(pos):
    return [m for m in white_moves(*pos) if m[0] == 'K']


def phase_one(pos):
    wk, wr, bk = pos
    if q_rule(pos) == 'Q1':  # C1
        return start_task(pos, 'C1')
    out = [m for m in rook_moves(pos) if guarded(m[2], wk) and cage(apply(pos, m))]
    if out:  # C2
        return [(m, 'C2', ('proceed', 3)) for m in out]
    out = [m for m in rook_moves(pos) if guarded(m[2], wk)]
    if out:  # C3
        return [(m, 'C3', ('proceed', 2)) for m in out]
    out = [m for m in rook_moves(pos)
           if (abs(m[2][0] - wk[0]) <= 1 or abs(m[2][1] - wk[1]) <= 1) and cheb(m[2], bk) > 1]
    if out:  # C4
        return [(m, 'C4', ('C1',)) for m in out]
    return []


def phase_two(pos):
    wk, wr, bk = pos
    if q_rule(pos) == 'Q1':  # B1
        return start_task(pos, 'B1')
    out = [m for m in rook_moves(pos) if guarded(m[2], wk) and cage(apply(pos, m))]
    if out:  # B2
        return [(m, 'B2', ('proceed', 3)) for m in out]
    out = [m for m in king_moves(pos) if guarded(wr, m[2]) and cage(apply(pos, m))]
    if out:  # B3
        return [(m, 'B3', ('proceed', 3)) for m in out]
    # B4: one square perpendicular to the line shared with our king
    if wk[1] == wr[1]:
        dests = [(wr[0], wr[1] + 1), (wr[0], wr[1] - 1)]
    elif wk[0] == wr[0]:
        dests = [(wr[0] + 1, wr[1]), (wr[0] - 1, wr[1])]
    else:
        GAPS['B4: king and rook share no rank or file'] += 1
        return []
    out = [m for m in rook_moves(pos) if m[2] in dests]
    return [(m, 'B4', ('B4 after',)) for m in out]


def r_continuation(after):
    return ('proceed', 4) if one_line(after) in ('R', 'F', 'both') else ('R1',)


def phase_three(pos):
    wk, wr, bk = pos
    c = cage(pos)
    if c is None:
        GAPS['phase three without a cage'] += 1
    else:  # R1
        out = []
        for m in rook_moves(pos):
            if guarded(m[2], wk):
                after = apply(pos, m)
                c2 = cage(after)
                if c2 and c2[0] == c[0] and c2[1] < c[1]:
                    out.append((c2[1], m))
        if out:
            best = min(size for size, _ in out)
            return [(m, 'R1', r_continuation(apply(pos, m))) for size, m in out if size == best]
    targets = shrink_targets(pos)
    out = [m for m in king_moves(pos) if m[2] in targets]
    if out:  # R3 step 1
        return [(m, 'R3', ('R3 rook', c[0] if c else None)) for m in out]
    for t in targets:  # R4
        if cheb(wk, t) == 1 and cheb(t, bk) == 1:
            out = [m for m in king_moves(pos) if guarded(wr, m[2]) and cheb(m[2], t) == 1]
            if out:
                return [(m, 'R4', ('R1',)) for m in out]
    out = [m for m in king_moves(pos) if (m[2][0] == wk[0] or m[2][1] == wk[1]) and guarded(wr, m[2])]
    if out:  # R5
        return [(m, 'R5', ('R1',)) for m in out]
    return []


def r3_rook(pos, corner):
    wk = pos[0]
    out, other = [], []
    for m in rook_moves(pos):
        if guarded(m[2], wk):
            c = cage(apply(pos, m))
            if c and c[0] == corner:
                out.append(m)
            elif c:
                other.append(m)
    if other:
        NOTES['R3 step 2: guarded restoring move with another corner exists'] += 1
    if not out:
        GAPS['R3 step 2: no guarded restoring move'] += 1
    return [(m, 'R3.2', r_continuation(apply(pos, m))) for m in out]


def four_rank(pos, corner):
    """FR1-FR4 on a rank cage at `corner` (file cages use the transpose)."""
    wk, wr, bk = pos
    rook_t, king_t = final_targets(corner)
    c = cage(pos)
    if wr != rook_t and c is not None:  # FR1
        d = sign(bk[0] - wr[0])
        best = None
        for m in rook_moves(pos):
            t = m[2]
            if t[1] != wr[1] or sign(t[0] - wr[0]) != d or not guarded(t, wk):
                continue
            if sign(rook_t[0] - wr[0]) != d:
                NOTES['FR1: final rook target lies behind the rook'] += 1
                continue
            if abs(t[0] - wr[0]) > abs(rook_t[0] - wr[0]):
                continue  # passes the final rook target
            after = apply(pos, m)
            c2 = cage(after)
            if c2 and c2[0] == corner and c2[1] < c[1] and one_line(after) in ('R', 'both'):
                if best is None or abs(t[0] - wr[0]) > abs(best[2][0] - wr[0]):
                    best = m
        if best:
            return [(best, 1, 'F')]
    if wr == rook_t:  # FR2
        out = [m for m in king_moves(pos) if m[2] == king_t]
        if out:
            return [(m, 2, 'P5') for m in out]
    if wk[0] == bk[0] and abs(wk[1] - bk[1]) == 2:  # FR3
        out = [m for m in king_moves(pos) if m[2][0] == wr[0] and guarded(wr, m[2])]
        if out:
            return [(m, 3, 'F') for m in out]
    if c is None:
        GAPS['FR4: no cage to stay outside'] += 1
        return []
    out = [m for m in king_moves(pos) if guarded(wr, m[2]) and not in_block(m[2], c)]
    if out:  # FR4
        best = min(cheb(m[2], king_t) for m in out)
        return [(m, 4, 'F') for m in out if cheb(m[2], king_t) == best]
    return []


def five_rank(pos, corner, only_m1=False):
    wk, wr, bk = pos
    sx = 1 if corner[0] == 0 else -1
    sy = 1 if corner[1] == 0 else -1
    out = []
    if bk == corner:  # MR1
        out = [(m, 1, 'done') for m in rook_moves(pos) if m[2] == (wr[0], bk[1])]
    elif not only_m1 and bk == (corner[0] + sx, corner[1]):  # MR2
        out = [(m, 2, 'MR1') for m in rook_moves(pos) if m[2] == (wr[0], wr[1] + sy)]
    if not out:
        GAPS['phase five: no move' + (' (MR1 after MR2)' if only_m1 else '')] += 1
    return out


def phase_four(pos, axis, corner):
    view, c = (pos, corner) if axis == 'R' else (tpos(pos), tr(corner))
    out = four_rank(view, c)
    conv = (lambda m: m) if axis == 'R' else tmove
    prefix = 'FR' if axis == 'R' else 'FF'
    res = []
    for m, n, nxt in out:
        memory = ('F', axis, corner) if nxt == 'F' else ('proceed', 5, axis, corner)
        res.append((conv(m), f'{prefix}{n}', memory))
    return res


def phase_five(pos, axis, corner, only_m1=False):
    view, c = (pos, corner) if axis == 'R' else (tpos(pos), tr(corner))
    out = five_rank(view, c, only_m1)
    conv = (lambda m: m) if axis == 'R' else tmove
    prefix = 'MR' if axis == 'R' else 'MF'
    return [(conv(m), f'{prefix}{n}', ('done',) if nxt == 'done' else ('M1', axis, corner))
            for m, n, nxt in out]


def determine_targets(pos):
    kind = one_line(pos)
    if not connected(pos) or kind is None:
        GAPS['phase four entered without connected pieces and a one-line cage'] += 1
        return None
    if kind == 'both':
        GAPS['phase four: cage is both a rank and a file cage'] += 1
        return None
    return kind, cage(pos)[0]


def proceed(pos, phase, axis=None, corner=None):
    """Enter `phase` if its entry condition holds, otherwise the next one."""
    if phase <= 1 and not connected(pos):
        return phase_one(pos)
    if phase <= 2 and cage(pos) is None:
        return phase_two(pos)
    if phase <= 3 and one_line(pos) is None:
        return phase_three(pos)
    if phase <= 4:
        targets = determine_targets(pos)
        if targets is None:
            return []
        axis, corner = targets
        if not is_final_cage(pos, axis, corner):
            return phase_four(pos, axis, corner)
    if is_final_cage(pos, axis, corner):
        return phase_five(pos, axis, corner)
    GAPS[f'no phase entered (from phase {phase})'] += 1
    return []


def candidates(pos, memory):
    kind = memory[0]
    if kind == 'start':
        if zero_entry(pos):
            rule = q_rule(pos)
            if rule is None:
                GAPS['phase zero entered but no Q rule applies'] += 1
                return []
            return start_task(pos, rule)
        return proceed(pos, 1)
    if kind == 'task':
        moves = task_moves(pos, memory[1]) if memory[1] > 0 else ()
        if not moves:
            GAPS['mating task: allowance exhausted or no forced mate'] += 1
            return []
        return [(m, 'Quick', ('task', memory[1] - 1)) for m in moves]
    if kind == 'proceed':
        return proceed(pos, *memory[1:])
    if kind == 'C1':
        return phase_one(pos)
    if kind == 'B4 after':
        return proceed(pos, 3) if cage(pos) else phase_two(pos)
    if kind == 'R1':
        return phase_three(pos)
    if kind == 'R3 rook':
        return r3_rook(pos, memory[1])
    if kind == 'F':
        return phase_four(pos, memory[1], memory[2])
    if kind == 'M1':
        return phase_five(pos, memory[1], memory[2], only_m1=True)
    raise ValueError(memory)


# ---- Exploration and comparison --------------------------------------------

def explore():
    roots = list(legal_starts())
    graph, failures = {}, defaultdict(set)
    stack = [(p, ('start',)) for p in roots]
    while stack:
        state = stack.pop()
        if state in graph:
            continue
        pos, memory = state
        cands = candidates(pos, memory)
        if not cands:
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
            if nxt == ('done',):
                failures['announced mate is not mate'].add(state)
            children = []
            for b in replies:
                if b == after[1]:
                    failures['rook lost'].add(state)
                    children.append('fail')
                    continue
                child = ((after[0], after[1], b), nxt)
                children.append(child)
                stack.append(child)
            out.append((m, rule, nxt, children))
        graph[state] = out
    return roots, graph, failures


def longest(graph):
    value, colour, cyclic = {}, {}, 0
    inf = float('inf')
    for start in graph:
        if start in value:
            continue
        work = [(start, False)]
        while work:
            s, done = work.pop()
            if done:
                best = 0 if graph[s] else inf
                for _, _, _, ch in graph[s]:
                    if ch is None:
                        best = max(best, 1)
                    elif ch == 'fail':
                        best = inf
                    else:
                        for c in ch:
                            best = max(best, (inf if c == 'fail' else value.get(c, inf)) + 1)
                value[s] = best
                colour[s] = 2
                continue
            if colour.get(s):
                continue
            colour[s] = 1
            work.append((s, True))
            for _, _, _, ch in graph[s]:
                if isinstance(ch, list):
                    for c in ch:
                        if c == 'fail':
                            continue
                        if colour.get(c) == 1:
                            cyclic += 1
                        elif not colour.get(c):
                            work.append((c, False))
    return value, cyclic


def controller_class(memory_text):
    if 'quick_task: true' in memory_text:
        return 'task'
    if 'rook_pending: true' in memory_text:
        return 'R3 rook'
    return 'plain'


def model_class(memory):
    if memory[0] == 'task':
        return 'task'
    if memory[0] == 'R3 rook':
        return 'R3 rook'
    return 'plain'


def load_controller(path):
    if path:
        lines = Path(path).read_text().splitlines()
    else:
        exe = ROOT / 'target/release/krk_daniel'
        lines = subprocess.run([str(exe), '--quarter', 'graph'], check=True,
                               capture_output=True, text=True).stdout.splitlines()
    nodes, edges, header = {}, defaultdict(set), {}
    for line in lines:
        f = line.split('\t')
        if f[0] in ('source', 'method'):
            header[f[0]] = f[1]
        elif f[0] == 'node':
            nodes[int(f[1])] = (f[2] == '1', f[4], f[5], f[6])
        elif f[0] == 'edge':
            edges[int(f[1])].add((f[3], f[6].split()[0]))
    index = {}
    for i, (root, value, fen_, mem) in nodes.items():
        index.setdefault((fen_, controller_class(mem)), []).append((frozenset(edges[i]), root, value, i))
    return header, nodes, index


def main():
    roots, graph, failures = explore()
    value, cyclic = longest(graph)
    root_values = [value[(p, ('start',))] for p in roots]
    ok = [v for v in root_values if v != float('inf')]
    complete = len(ok) == len(roots)
    summary = {
        'legal starts': len(roots),
        'starts mating under every choice and reply': len(ok),
        'max L(s)': max(ok) if complete else None,
        'mean L(s)': sum(ok) / len(ok) if complete else None,
        'model states (White to move)': len(graph),
        'failures': {k: len(v) for k, v in failures.items()},
        'failure examples': {k: [(fen(s[0]), s[1]) for s in list(v)[:3]] for k, v in failures.items()},
        'state cycles': cyclic,
        'gaps counted while exploring': dict(GAPS),
        'notes': dict(NOTES),
        'starred rules giving more than one move (states)': dict(Counter(
            rule for out in graph.values() for rule in {r for _, r, _, _ in out}
            if sum(r == rule for _, r, _, _ in out) > 1)),
    }
    header, nodes, index = load_controller(sys.argv[1] if len(sys.argv) > 1 else None)
    summary['controller'] = {**header, 'nodes': len(nodes)}
    unmatched, matched, values_differ = [], set(), 0
    for (pos, memory), out in graph.items():
        sig = frozenset((uci(m), rule) for m, rule, _, _ in out)
        hits = [h for h in index.get((fen(pos), model_class(memory)), []) if h[0] == sig]
        if not hits:
            unmatched.append({'fen': fen(pos), 'memory': memory, 'model': sorted(sig),
                              'controller': [sorted(h[0]) for h in index.get((fen(pos), model_class(memory)), [])]})
        for h in hits:
            matched.add(h[3])
            if memory == ('start',) and h[1] and str(value[(pos, memory)]) != h[2]:
                values_differ += 1
    kinds = Counter((u['memory'][0], tuple(sorted({r for _, r in u['model']}))) for u in unmatched)
    summary['comparison'] = {
        'model states without an identical controller node': len(unmatched),
        'by model memory and model rules': {f'{k[0]} {"/".join(k[1])}': v for k, v in kinds.most_common(20)},
        'controller nodes matched': len(matched),
        'controller nodes unmatched': len(nodes) - len(matched),
        'root longest-line values differing': values_differ,
        'examples': unmatched[:6],
    }
    print(json.dumps(summary, indent=1, default=str))


if __name__ == '__main__':
    main()
