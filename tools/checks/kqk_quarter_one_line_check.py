"""Historical F1--F6 model, retained for isolated removal experiments.

The adopted merged phase no longer uses F rules. The former Rust exporter
has been removed; this legacy replay requires its matching retained export
and source snapshot. Use kqk_quarter_merged_check for the current method.
"""
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path

import chess

import kqk_quarter_reduction_check as m

ROOT = m.ROOT
DONE = 257


def entry(k, q, b):
    w, h = m.dimensions(q, b)
    return m.cage(k, q, b) and ((w == 2 and h >= 2) or (h == 2 and w >= 2))


def at(c, transpose, x, y):
    if transpose:
        x, y = y, x
    return chess.square((x if c % 8 == 0 else 7 - x),
                        (y if c // 8 == 0 else 7 - y))


def selected(k, q, b, stage):
    board = m.board_at((k, q, b))
    legal = list(board.legal_moves)
    if stage == 0:
        moves = set()
        for move in legal:
            nq = move.to_square
            if move.from_square != q or not m.cage(k, nq, b):
                continue
            w, h = m.dimensions(nq, b)
            if (w == 1 or h == 1) and w * h != 2:
                moves.add((k, nq, 'F1', DONE))
        if moves:
            minimum = min(m.size(nq, b) for _, nq, _, _ in moves)
            return {a for a in moves if m.size(a[1], b) == minimum}
        for c in (0, 7, 56, 63):
            for transpose in (False, True):
                if q == at(c, transpose, 0, 2) and b == at(c, transpose, 1, 0):
                    return {(k, at(c, transpose, 2, 2), 'F2', 1 + 2 * c + transpose)}
        for c in (0, 7, 56, 63):
            for transpose in (False, True):
                if q == at(c, transpose, 2, 2) and b == at(c, transpose, 0, 1):
                    return selected(k, q, b, 1 + 2 * c + transpose)
        rule, moves = m.selections(k, q, b, 3)
        return {(nk, nq, rule, 0) for nk, nq in moves}
    waiting = stage >= 129
    frame = stage - (129 if waiting else 1)
    c, transpose = frame // 2, bool(frame % 2)
    assert c in (0, 7, 56, 63)
    assert q == at(c, transpose, 2, 2)
    assert b == at(c, transpose, 1 if waiting else 0, 0 if waiting else 1)
    if waiting:
        return {(k, at(c, transpose, 3, 1), 'F5', DONE)}
    if k in (at(c, transpose, 0, 3), at(c, transpose, 1, 3)):
        return {(move.to_square, q, 'F3', 129 + 2 * c + transpose)
                for move in legal if move.from_square == k and m.outside(move.to_square, q, b)}
    return {(k, at(c, transpose, 1, 3), 'F4', DONE)}


def final_cage(k, q, b):
    # Verify both edges of the two-square alternation, not merely a table label.
    if not m.cage(k, q, b):
        return False
    w, h = m.dimensions(q, b)
    if w * h <= 2:
        return False
    board = m.board_at((k, q, b))
    board.turn = chess.BLACK
    replies = list(board.legal_moves)
    if len(replies) != 1 or board.is_capture(replies[0]):
        return False
    other = replies[0].to_square
    if abs(m.F[b] - m.F[other]) + abs(m.R[b] - m.R[other]) != 1:
        return False
    if not {b, other}.intersection((0, 7, 56, 63)):
        return False
    board.push(replies[0])
    board.turn = chess.BLACK
    return [move.to_square for move in board.legal_moves] == [b]


def main():
    source = ROOT / 'target/kqk-quarter-one-line-moves.tsv'
    rows = {}
    build = None
    for line in source.read_text().splitlines():
        if line.startswith('# build-id '):
            build = line.split()[-1]
            continue
        raw_state, encoded = line.split('|')
        state = tuple(map(int, raw_state.split(',')))
        moves = {}
        for raw in encoded.split(';') if encoded else []:
            action, raw_replies = raw.split(':')
            nk, nq, rule, next_stage = action.split(',')
            key = (int(nk), int(nq), rule, int(next_stage))
            assert key not in moves
            moves[key] = {int(s.rstrip('x')): s.endswith('x')
                          for s in raw_replies.split(',') if s}
        assert state not in rows
        rows[state] = moves
    assert build == m.source_digest(), 'Rebuild the exporter: source identity mismatch'
    roots = {(k, q, b, 0) for k in range(64) for q in range(64) for b in range(64)
             if m.legal(k, q, b) and entry(k, q, b)}
    todo, seen = deque(sorted(roots)), set(roots)
    nodes, failures, counts = {}, [], Counter()
    while todo:
        state = todo.popleft()
        k, q, b, stage = state
        board = m.board_at((k, q, b))
        assert board.is_valid()
        expected = selected(*state)
        assert state in rows, ('missing exported state', state)
        assert expected == set(rows[state]), ('Rust/model move-set disagreement', state)
        children = set()
        if not expected:
            failures.append(dict(kind='move gap', fen=board.fen(), stage=stage))
            children.add('gap')
        state_rules = {a[2] for a in expected}
        assert len(state_rules) <= 1
        for rule in state_rules:
            counts[rule + '_states'] += 1
        for nk, nq, rule, next_stage in sorted(expected):
            counts[rule + '_choices'] += 1
            move = chess.Move(k, nk) if nk != k else chess.Move(q, nq)
            assert move in board.legal_moves, (state, move)
            board.push(move)
            rb = list(board.legal_moves)
            assert rows[state][nk, nq, rule, next_stage] == {
                move.to_square: board.is_capture(move) for move in rb}
            post_move_cage = m.cage(nk, nq, b)
            w, h = m.dimensions(nq, b)
            if next_stage == DONE and not (post_move_cage and (w == 1 or h == 1)):
                failures.append(dict(kind='not one-line cage', state=state, white=move.uci()))
                children.add('not one-line cage')
            if not rb:
                kind = 'mate' if board.is_checkmate() else 'stalemate'
                counts[rule + '_' + kind] += 1
                if kind != 'mate':
                    failures.append(dict(kind=kind, state=state, white=move.uci()))
                    children.add(kind)
            for reply in rb:
                counts[rule + '_replies'] += 1
                if board.is_capture(reply):
                    failures.append(dict(kind='queen capture', state=state, white=move.uci(), black=reply.uci()))
                    children.add('capture')
                    continue
                board.push(reply)
                nb = reply.to_square
                if not m.cage(nk, nq, nb):
                    failures.append(dict(kind='cage lost', state=state, white=move.uci(), black=reply.uci()))
                    children.add('cage lost')
                elif next_stage == DONE:
                    assert min(m.dimensions(nq, nb)) == 1
                    if rule in ('F4', 'F5') and not final_cage(nk, nq, nb):
                        failures.append(dict(kind='not final cage', state=state, white=move.uci(), black=reply.uci()))
                        children.add('not final cage')
                    counts['final_cage_exits' if final_cage(nk, nq, nb) else 'other_one_line_exits'] += 1
                else:
                    child = (nk, nq, nb, next_stage)
                    children.add(child)
                    if child not in seen:
                        todo.append(child)
                        seen.add(child)
                board.pop()
            board.pop()
        nodes[state] = children
    assert set(rows) == seen, 'Extraneous exported states'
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
    distribution = Counter(values[s] for s in roots if s in values)
    result = dict(
        status='Provisional working-tree measurement, not committed production evidence.',
        scope='All legal two-line cages and every F1--F6 choice/reply; smallest inclusive-area F1 and approved R1/R2/R3 continuation.',
        runtime_source_identity=build,
        checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        document_sha256_lf=hashlib.sha256((ROOT / 'docs/methods/kqk-quarter-board-method.md').read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        entries=len(roots), states_including_continuations=len(nodes),
        universally_reach_one_line=sum(s in values for s in roots),
        unresolved_entries=sum(s not in values for s in roots),
        maximum_white_moves=max(distribution, default=None),
        maximum_moves_distribution=dict(distribution), counts=dict(counts),
        failure_count=len(failures), failures=failures[:20],
    )
    (ROOT / 'target/kqk-quarter-one-line-results.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2), flush=True)
    if failures or any(s not in values for s in roots):
        raise SystemExit('Written phase-four failure; no correction adopted.')


if __name__ == '__main__':
    main()
