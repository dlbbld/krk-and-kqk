"""Independent exhaustive A1 and merged R1--R4 implementation check.

Export kqk_quarter_reduction into target/kqk-quarter-reduction-moves.tsv first.
Compare every candidate and reply with the current Rust build. The approved
targets include dimensions of two. --experiments also checks the superseded
target restriction in isolation. All results are provisional scratch output.
"""
from collections import Counter, defaultdict, deque
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys

import chess

import kqk_quarter_reduction_check as m

ROOT = m.ROOT


def targets(q, b, include_two):
    w, h = m.dimensions(q, b)
    threshold = 1 if include_two else 2
    return ([q + (1 if m.F[b] > m.F[q] else -1)] if w > threshold else []) + (
        [q + (8 if m.R[b] > m.R[q] else -8)] if h > threshold else [])


@lru_cache(None)
def distances(q, b, include_two):
    ts = targets(q, b, include_two)
    result = [999] * 64
    todo = deque(s for s in range(64) if m.outside(s, q, b) and
                 any(m.distance(s, t) == 1 for t in ts))
    for s in todo:
        result[s] = 1
    while todo:
        s = todo.popleft()
        for t in m.bits(m.N[s]):
            if m.outside(t, q, b) and result[t] == 999:
                result[t] = result[s] + 1
                todo.append(t)
    return result


def selections(k, q, b, include_two):
    one_line = set()
    for nq in m.bits(m.A[q][k] & m.A[q][b]):
        if m.distance(q, nq) == 1 and m.cage(k, nq, b):
            w, h = m.dimensions(nq, b)
            if min(w, h) == 1 and w * h != 2:
                one_line.add((k, nq))
    if one_line:
        minimum = min(m.size(nq, b) for _, nq in one_line)
        return 'R1', {move for move in one_line if m.size(move[1], b) == minimum}
    rule, moves = m.selections(k, q, b, 3)
    if rule == 'R1':  # The historical independent selector uses the old numbering.
        return 'R2', moves
    metric = distances(q, b, include_two)
    initial = metric[k]
    ts = targets(q, b, include_two)
    moves = {(nk, q) for nk in m.bits(m.N[k] & ~(m.N[b] | (1 << b) | (1 << q)))
             if m.outside(nk, q, b) and
             (metric[nk] < initial if initial > 1 else any(
                 m.distance(k, t) == 1 and m.distance(nk, t) == 1 for t in ts))}
    return ('R3' if initial > 1 else 'R4'), moves


def read_export():
    rows, build = {}, None
    for line in (ROOT / 'target/kqk-quarter-reduction-moves.tsv').read_text().splitlines():
        if line.startswith('# build-id '):
            build = line.split()[-1]
            continue
        raw, rule, encoded = line.split('|')
        state = tuple(map(int, raw.split(',')))
        moves = {}
        for item in encoded.split(';') if encoded else []:
            action, replies = item.split(':')
            move = tuple(map(int, action.split(',')))
            assert move not in moves
            moves[move] = {int(s.rstrip('x')): s.endswith('x')
                           for s in replies.split(',') if s}
        key = (state, 2 if rule == 'A1' else 3)
        assert key not in rows
        rows[key] = (rule, moves)
    assert build == m.source_digest(), 'Exporter does not match current source'
    return build, rows


def check_a1(rows):
    expected = set()
    counts = Counter()
    for k in range(64):
        for q in range(64):
            for b in range(64):
                state = (k, q, b)
                if not m.legal(*state) or not m.cage(*state):
                    continue
                expected.add((state, 2))
                rule, moves = m.selections(*state, 2)
                rust_rule, rust_moves = rows[state, 2]
                assert (rule, moves) == (rust_rule, set(rust_moves)), state
                counts['cage_entries'] += 1
                counts['entries_with_a1'] += bool(moves)
                board = m.board_at(state)
                assert board.is_valid()
                for nk, nq in moves:
                    move = chess.Move(q, nq)
                    assert move in board.legal_moves
                    board.push(move)
                    replies = list(board.legal_moves)
                    assert rust_moves[nk, nq] == {r.to_square: board.is_capture(r) for r in replies}
                    assert replies or board.is_checkmate(), ('A1 stalemate', state, nq)
                    for reply in replies:
                        assert not board.is_capture(reply)
                        assert m.cage(nk, nq, reply.to_square)
                    counts['choices'] += 1
                    counts['black_replies'] += len(replies)
                    board.pop()
    return expected, dict(counts)


def run(include_two, rows=None):
    roots = set()
    for k in range(64):
        for q in range(64):
            for b in range(64):
                if m.legal(k, q, b) and m.cage(k, q, b) and min(m.dimensions(q, b)) >= 2:
                    roots.add((k, q, b))
    nodes, failures, counts = {}, [], Counter()
    for state in sorted(roots):
        k, q, b = state
        board = m.board_at(state)
        rule, moves = selections(*state, include_two)
        if rows is not None:
            rust_rule, rust_moves = rows[state, 3]
            assert (rule, moves) == (rust_rule, set(rust_moves)), state
        children = set()
        counts[rule + '_states'] += 1
        if not moves:
            failures.append(dict(fen=board.fen(), kind='move gap', rule=rule,
                                 targets=[chess.square_name(t) for t in targets(q, b, include_two)]))
            children.add('gap')
        for nk, nq in moves:
            counts[rule + '_choices'] += 1
            wm = chess.Move(k, nk) if k != nk else chess.Move(q, nq)
            assert wm in board.legal_moves
            board.push(wm)
            replies = list(board.legal_moves)
            if rows is not None:
                assert rust_moves[nk, nq] == {r.to_square: board.is_capture(r) for r in replies}
            if not replies:
                if board.is_checkmate():
                    counts[rule + '_mates'] += 1
                else:
                    failures.append(dict(fen=board.fen(), kind='stalemate', rule=rule))
                    children.add('stalemate')
            for bm in replies:
                counts[rule + '_replies'] += 1
                if board.is_capture(bm):
                    failures.append(dict(fen=board.fen(), kind='capture', rule=rule))
                    children.add('capture')
                    continue
                nb = bm.to_square
                assert m.cage(nk, nq, nb)
                if rule == 'R1':
                    assert min(m.dimensions(nq, nb)) == 1
                    counts['one_line_exits'] += 1
                else:
                    child = (nk, nq, nb)
                    assert child in roots
                    children.add(child)
            board.pop()
        nodes[state] = children
    parents, worst = defaultdict(list), defaultdict(int)
    remaining, values, ready = {}, {}, deque()
    for state, children in nodes.items():
        remaining[state] = len(children)
        for child in children:
            if isinstance(child, tuple):
                parents[child].append(state)
        if not children:
            values[state] = 1
            ready.append(state)
    while ready:
        child = ready.popleft()
        for parent in parents[child]:
            remaining[parent] -= 1
            worst[parent] = max(worst[parent], values[child])
            if remaining[parent] == 0:
                values[parent] = worst[parent] + 1
                ready.append(parent)
    return dict(targets_include_two=include_two, entries=len(roots),
                universally_reach_one_line=len(values), unresolved=len(roots) - len(values),
                maximum_white_moves_among_successful=max(values.values(), default=None),
                local_failure_count=len(failures), failures=failures[:16], counts=dict(counts))


def main():
    build, rows = read_export()
    expected, a1 = check_a1(rows)
    result = run(True, rows)
    for k in range(64):
        for q in range(64):
            for b in range(64):
                state = (k, q, b)
                if m.legal(*state) and m.cage(*state) and min(m.dimensions(q, b)) >= 2:
                    expected.add((state, 3))
    assert expected == set(rows), 'Unexpected exported state coverage'
    result.update(status='Provisional working-tree measurement; not committed production evidence.',
                  runtime_source_identity=build, a1=a1,
                  checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                  document_sha256_lf=hashlib.sha256((ROOT / 'docs/methods/kqk-quarter-board-method.md').read_bytes().replace(b'\r\n', b'\n')).hexdigest())
    if '--experiments' in sys.argv:
        result['superseded_target_experiment'] = run(False)
    (ROOT / 'target/kqk-quarter-merged-results.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2), flush=True)
    if result['local_failure_count'] or result['unresolved']:
        raise SystemExit('Merged phase failure; no additional correction adopted.')


if __name__ == '__main__':
    main()
