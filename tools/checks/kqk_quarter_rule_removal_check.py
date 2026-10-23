"""Isolated phase-four deletion experiments; never changes the adopted rules.

Compare removing F2--F5 together and removing F2 alone. F1 and the approved
F6/R1/R2 candidate sets are unchanged, including any resulting forbidden cage.
All generated choices/replies are independently replayed with python-chess.
Output under target/ is provisional research, not committed-build evidence.
"""
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path

import chess

import kqk_quarter_reduction_check as m
import kqk_quarter_one_line_check as f

ROOT = m.ROOT


def selected(state, removed, include_r3=False):
    moves = f.selected(*state)
    if moves and not any(rule in removed for _, _, rule, _ in moves):
        return moves
    if state[3] != 0:
        assert not moves, 'Do not invent a replacement for a deleted explicit continuation'
        return set()
    rule, moves = m.selections(*state[:3], 3)
    allowed = ('R1', 'R2', 'R3') if include_r3 else ('R1', 'R2')
    return {(nk, nq, rule, 0) for nk, nq in moves} if rule in allowed else set()


def run(removed, include_r3=False):
    roots = {(k, q, b, 0) for k in range(64) for q in range(64) for b in range(64)
             if m.legal(k, q, b) and f.entry(k, q, b)}
    todo, seen = deque(sorted(roots)), set(roots)
    nodes, details, failures, counts = {}, {}, [], Counter()
    while todo:
        state = todo.popleft()
        k, q, b, stage = state
        board = m.board_at((k, q, b))
        assert board.is_valid()
        # F6 returns to the start of phase four. If that is no longer a
        # two-line cage, preserve the real failed handover; add no new phase.
        moves = selected(state, removed, include_r3) if stage or f.entry(k, q, b) else set()
        children, edges = set(), []
        if not moves:
            failures.append(dict(kind='move gap', fen=board.fen(), stage=stage))
            children.add('gap')
        for rule in {a[2] for a in moves}:
            counts[rule + '_states'] += 1
        for nk, nq, rule, next_stage in sorted(moves):
            counts[rule + '_choices'] += 1
            wm = chess.Move(k, nk) if nk != k else chess.Move(q, nq)
            assert wm in board.legal_moves
            board.push(wm)
            replies = list(board.legal_moves)
            if not replies and not board.is_checkmate():
                failures.append(dict(kind='stalemate', state=state, white=wm.uci()))
                children.add('stalemate')
            for bm in replies:
                counts[rule + '_replies'] += 1
                if board.is_capture(bm):
                    failures.append(dict(kind='capture', state=state, white=wm.uci(), black=bm.uci()))
                    children.add('capture')
                    continue
                nb = bm.to_square
                assert m.cage(nk, nq, nb)
                if next_stage == f.DONE:
                    assert min(m.dimensions(nq, nb)) == 1
                else:
                    child = (nk, nq, nb, next_stage)
                    children.add(child)
                    edges.append((rule, wm.uci(), bm.uci(), child))
                    if child not in seen:
                        seen.add(child)
                        todo.append(child)
            board.pop()
        nodes[state], details[state] = children, edges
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
    witness = None
    unresolved = sorted(roots - values.keys())
    if unresolved:
        start = unresolved[0]
        state, visited, line = start, {}, []
        while state not in visited:
            visited[state] = len(line)
            edge = next((e for e in details[state] if e[3] not in values), None)
            if edge is None:
                witness = dict(start_fen=m.board_at(start[:3]).fen(), line=line,
                               end_fen=m.board_at(state[:3]).fen(), failure='move gap')
                break
            rule, wm, bm, child = edge
            board = m.board_at(state[:3])
            white = chess.Move.from_uci(wm)
            white_san = board.san(white)
            board.push(white)
            black = chess.Move.from_uci(bm)
            black_san = board.san(black)
            board.push(black)
            line.append(dict(rule=rule, white=wm, black=bm, san=white_san + ' ' + black_san))
            state = child
        if witness is None:
            witness = dict(start_fen=m.board_at(start[:3]).fen(), line=line,
                           cycle_returns_to_step=visited[state])
    return dict(removed=sorted(removed), include_r3=include_r3, starts=len(roots), states=len(nodes),
                universally_successful=sum(s in values for s in roots),
                unresolved=len(unresolved),
                maximum_white_moves_among_successful=max((values[s] for s in roots if s in values), default=None),
                local_failure_count=len(failures), failures=failures[:8],
                counts=dict(counts), witness=witness)


if __name__ == '__main__':
    example = (chess.B5, chess.A6, chess.B8, 0)
    assert f.entry(*example[:3])
    assert not m.selections(*example[:3], 2)[1], 'Example must skip phase two'
    assert {a[2] for a in f.selected(*example)} == {'F2'}
    assert not selected(example, {'F2', 'F3', 'F4', 'F5'})
    assert not selected(example, {'F2'})
    result = dict(status='Unadopted rule-removal experiments; no playing instructions changed.',
                  reference_runtime_source_identity=m.source_digest(),
                  checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                  direct_counterexample=dict(fen=m.board_at(example[:3]).fen(),
                                             adopted_rule='F2 Qc6',
                                             without_F2_to_F5='no move',
                                             without_F2_alone='no move'),
                  experiments=[run({'F2', 'F3', 'F4', 'F5'}), run({'F2'}),
                               run({'F2', 'F3', 'F4', 'F5'}, include_r3=True),
                               run({'F2'}, include_r3=True),
                               run({'F2', 'F4'}, include_r3=True)])
    (ROOT / 'target/kqk-quarter-rule-removal-results.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2), flush=True)
