"""Independent exhaustive L1--L3/M1--M2 replay and termination check.

Export `cargo run --release --example kqk_quarter_finish` into
target/kqk-quarter-finish-moves.tsv first. Checks all legal one-line cages
except forbidden two-square interiors (handled by phase zero). Every tied
candidate and Black reply is retained. Output is provisional working-tree
data, not permanent evidence for a committed production build.
"""
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path

import chess

import kqk_quarter_reduction_check as m
from kqk_quarter_one_line_check import final_cage

ROOT = m.ROOT
ROWS = [tuple(chess.parse_square(s) for s in row.split()) for row in (
    'a8 d7 b6 b7', 'a8 b5 c7 b7', 'h8 e7 g6 g7', 'h8 g5 f7 g7',
    'a1 d2 b3 b2', 'a1 b4 c2 b2', 'h1 e2 g3 g2', 'h1 g4 f2 g2')]


def finishing_row(q, b):
    w, h = m.dimensions(q, b)
    corner = (0 if m.F[b] < m.F[q] else 7) + (0 if m.R[b] < m.R[q] else 56)
    matches = [row[1:] for row in ROWS if row[0] == corner and
               (m.R[row[1]] == m.R[q] if h == 1 else m.F[row[1]] == m.F[q])]
    assert min(w, h) == 1 and len(matches) == 1
    return matches[0]


def selections(k, q, b, phase):
    board = m.board_at((k, q, b))
    legal = list(board.legal_moves)
    lock, support, mate = finishing_row(q, b)
    if phase == 5:
        if not final_cage(k, q, b):
            return 'M1', set()
        if k == support:
            return 'M1', {(k, mate)} if chess.Move(q, mate) in legal else set()
        moves = {(move.to_square, q) for move in legal if move.from_square == k and
                 m.outside(move.to_square, q, b)}
        minimum = min((m.distance(nk, support) for nk, _ in moves), default=None)
        return 'M2', {mv for mv in moves if m.distance(mv[0], support) == minimum}
    not_past = lambda nq: ((m.F[q] - m.F[b]) * (m.F[nq] - m.F[b]) >= 0 and
                          (m.R[q] - m.R[b]) * (m.R[nq] - m.R[b]) >= 0)
    direct = chess.Move(q, lock)
    if direct in legal and not_past(lock) and (m.distance(lock, b) > 1 or m.distance(lock, k) == 1):
        return 'L1', {(k, lock)}
    moves = set()
    for move in legal:
        nq = move.to_square
        if move.from_square != q or not (m.F[q] == m.F[nq] or m.R[q] == m.R[nq]) or not not_past(nq):
            continue
        w, h = m.dimensions(nq, b)
        if (m.cage(k, nq, b) and min(w, h) == 1 and w * h != 2 and
                m.distance(nq, lock) < m.distance(q, lock)):
            moves.add((k, nq))
    if moves:
        minimum = min(m.distance(nq, lock) for _, nq in moves)
        return 'L2', {mv for mv in moves if m.distance(mv[1], lock) == minimum}
    moves = {(move.to_square, q) for move in legal if move.from_square == k and
             m.outside(move.to_square, q, b)}
    if k == support:
        return 'L3', {mv for mv in moves if m.distance(mv[0], support) == 1}
    minimum = min((m.distance(nk, support) for nk, _ in moves), default=None)
    return 'L3', {mv for mv in moves if m.distance(mv[0], support) == minimum}


def bounds(nodes, phase_four_only=False):
    parents, worst = defaultdict(list), defaultdict(int)
    remaining, values, todo = {}, {}, deque()
    for state, children in nodes.items():
        if phase_four_only and state[3] != 4:
            continue
        children = {c for c in children if not (
            phase_four_only and isinstance(c, tuple) and c[3] == 5)}
        remaining[state] = len(children)
        for child in children:
            if isinstance(child, tuple):
                parents[child].append(state)
        if not children:
            values[state] = 1
            todo.append(state)
    while todo:
        child = todo.popleft()
        for parent in parents[child]:
            remaining[parent] -= 1
            worst[parent] = max(worst[parent], values[child])
            if remaining[parent] == 0:
                values[parent] = worst[parent] + 1
                todo.append(parent)
    return values


def main():
    rows, build = {}, None
    for line in (ROOT / 'target/kqk-quarter-finish-moves.tsv').read_text().splitlines():
        if line.startswith('# build-id '):
            build = line.split()[-1]
            continue
        raw, rule, encoded = line.split('|')
        state = tuple(map(int, raw.split(',')))
        moves = {}
        for text in encoded.split(';') if encoded else []:
            action, replies = text.split(':')
            movement = tuple(map(int, action.split(',')))
            assert movement not in moves
            moves[movement] = {int(s.rstrip('x')): s.endswith('x')
                               for s in replies.split(',') if s}
        assert state not in rows
        rows[state] = (rule, moves)
    assert build == m.source_digest(), 'Exporter does not match current source'
    roots = set()
    excluded = 0
    for k in range(64):
        for q in range(64):
            for b in range(64):
                if not m.legal(k, q, b) or not m.cage(k, q, b):
                    continue
                w, h = m.dimensions(q, b)
                if min(w, h) == 1:
                    if w * h == 2:
                        excluded += 1
                    else:
                        roots.add((k, q, b, 5 if final_cage(k, q, b) else 4))
    todo, seen = deque(sorted(roots)), set(roots)
    nodes, counts, failures = {}, Counter(), []
    while todo:
        state = todo.popleft()
        k, q, b, phase = state
        board = m.board_at((k, q, b))
        assert board.is_valid()
        rule, moves = selections(*state)
        assert state in rows
        rust_rule, rust_moves = rows[state]
        assert (rule, moves) == (rust_rule, set(rust_moves)), (state, rule, rust_rule)
        counts[rule + '_states'] += 1
        children = set()
        if not moves:
            failures.append(dict(kind='move gap', fen=board.fen(), phase=phase, rule=rule))
            children.add('gap')
        for nk, nq in sorted(moves):
            counts[rule + '_choices'] += 1
            move = chess.Move(k, nk) if nk != k else chess.Move(q, nq)
            assert move in board.legal_moves
            board.push(move)
            replies = list(board.legal_moves)
            assert rust_moves[nk, nq] == {reply.to_square: board.is_capture(reply) for reply in replies}
            if not replies:
                kind = 'mate' if board.is_checkmate() else 'stalemate'
                counts[rule + '_' + kind] += 1
                if kind != 'mate':
                    failures.append(dict(kind=kind, fen=board.fen(), rule=rule))
                    children.add(kind)
            if rule == 'M1' and not board.is_checkmate():
                failures.append(dict(kind='M1 not mate', fen=board.fen()))
                children.add('M1 not mate')
            for reply in replies:
                counts[rule + '_replies'] += 1
                if board.is_capture(reply):
                    failures.append(dict(kind='queen capture', fen=board.fen(), rule=rule))
                    children.add('capture')
                    continue
                nb = reply.to_square
                next_phase = 5 if phase == 5 or rule == 'L1' else 4
                child = (nk, nq, nb, next_phase)
                if not m.cage(nk, nq, nb):
                    failures.append(dict(kind='lost cage', state=state, white=move.uci(), black=reply.uci()))
                    children.add('lost cage')
                if next_phase == 5 and not final_cage(nk, nq, nb):
                    failures.append(dict(kind='not final cage', state=state, white=move.uci(), black=reply.uci()))
                    children.add('not final cage')
                children.add(child)
                if child not in seen:
                    seen.add(child)
                    todo.append(child)
            board.pop()
        nodes[state] = children
    assert seen == set(rows), 'Unexpected exported states'
    values, four_values = bounds(nodes), bounds(nodes, phase_four_only=True)
    four_roots = {s for s in roots if s[3] == 4}
    five_roots = roots - four_roots
    result = dict(
        status='Provisional working-tree measurement; not committed production evidence.',
        runtime_source_identity=build,
        checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        document_sha256_lf=hashlib.sha256((ROOT / 'docs/methods/kqk-quarter-board-method.md').read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        scope='All legal non-forbidden one-line cages; all approved L/M candidates and every Black reply; no extra filters or mate search.',
        forbidden_starting_cages_handled_by_phase_zero=excluded,
        phase_four_entries=len(four_roots), phase_five_entries=len(five_roots),
        total_states=len(nodes), universally_mating_entries=sum(s in values for s in roots),
        unresolved_entries=sum(s not in values for s in roots),
        maximum_phase_four_moves_to_final_cage_or_mate=max((four_values[s] for s in four_roots if s in four_values), default=None),
        maximum_phase_five_moves_to_mate=max((values[s] for s in five_roots if s in values), default=None),
        maximum_phase_four_and_five_moves_to_mate=max((values[s] for s in four_roots if s in values), default=None),
        counts=dict(counts), failure_count=len(failures), failures=failures[:20],
    )
    (ROOT / 'target/kqk-quarter-finish-results.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2), flush=True)
    if failures or len(values) != len(nodes):
        raise SystemExit('Finishing failure found; no additional correction adopted.')


if __name__ == '__main__':
    main()
