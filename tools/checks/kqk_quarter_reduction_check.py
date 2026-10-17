"""Independent board mechanics and historical A1/R1--R3 research model.

The current command delegates to kqk_quarter_merged_check, which validates
A1 and the approved merged R1--R4 phase against the current Rust exporter.
legacy_main and selections retain the old >2-target model for experiments.
"""
from collections import Counter, defaultdict, deque
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest

F = [s % 8 for s in range(64)]
R = [s // 8 for s in range(64)]


def distance(a, b):
    return max(abs(F[a] - F[b]), abs(R[a] - R[b]))


N = [sum(1 << t for t in range(64) if distance(s, t) == 1) for s in range(64)]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def attacks(q, blocker):
    result = 0
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                   (1, 1), (1, -1), (-1, 1), (-1, -1)):
        x, y = F[q] + dx, R[q] + dy
        while 0 <= x < 8 and 0 <= y < 8:
            s = 8 * y + x
            if s == blocker:
                break
            result |= 1 << s
            x, y = x + dx, y + dy
    return result


A = [[attacks(q, k) for k in range(64)] for q in range(64)]


def legal(k, q, b):
    return len({k, q, b}) == 3 and not (N[k] >> b) & 1 and not (A[q][k] >> b) & 1


def outside(k, q, b):
    return not ((F[k] <= F[q] if F[b] < F[q] else F[k] >= F[q]) and
                (R[k] <= R[q] if R[b] < R[q] else R[k] >= R[q]))


def cage(k, q, b):
    return (F[q] != F[b] and R[q] != R[b] and outside(k, q, b) and
            (not (N[b] >> q) & 1 or (N[k] >> q) & 1))


def dimensions(q, b):
    return (F[q] if F[b] < F[q] else 7 - F[q],
            R[q] if R[b] < R[q] else 7 - R[q])


def size(q, b):
    w, h = dimensions(q, b)
    return (w + 1) * (h + 1)


def phase_three(k, q, b):
    w, h = dimensions(q, b)
    return cage(k, q, b) and w > 2 and h > 2


def same_side(q, nq, b):
    return ((F[q] - F[b]) * (F[nq] - F[b]) > 0 and
            (R[q] - R[b]) * (R[nq] - R[b]) > 0)


def replies(k, q, b):
    return N[b] & ~(N[k] | (1 << k) | A[q][k])


@lru_cache(None)
def target_distances(q, b):
    w, h = dimensions(q, b)
    targets = []
    if w > 2:
        targets.append(q + (1 if F[b] > F[q] else -1))
    if h > 2:
        targets.append(q + (8 if R[b] > R[q] else -8))
    result = [999] * 64
    todo = deque(s for s in range(64) if outside(s, q, b) and
                 any(distance(s, t) == 1 for t in targets))
    for s in todo:
        result[s] = 1
    while todo:
        s = todo.popleft()
        for t in bits(N[s]):
            if outside(t, q, b) and result[t] == 999:
                result[t] = result[s] + 1
                todo.append(t)
    return result


def selections(k, q, b, phase):
    queen_moves = bits(A[q][k] & A[q][b])
    shrinking = []
    for nq in queen_moves:
        if not same_side(q, nq, b) or not cage(k, nq, b) or size(nq, b) >= size(q, b):
            continue
        if phase == 2:
            w, h = dimensions(nq, b)
            if w * h != 2:
                shrinking.append((k, nq))
        elif distance(q, nq) == 1 and (F[q] == F[nq] or R[q] == R[nq]):
            w, h = dimensions(nq, b)
            if w * h != 2:
                shrinking.append((k, nq))
    if phase == 2:
        minimum = min((size(nq, b) for _, nq in shrinking), default=None)
        return 'A1', {(k, nq) for k, nq in shrinking if size(nq, b) == minimum}
    if shrinking:
        return 'R1', set(shrinking)
    distances = target_distances(q, b)
    initial = distances[k]
    moves = {(nk, q) for nk in bits(N[k] & ~(N[b] | (1 << b) | (1 << q)))
             if outside(nk, q, b) and
             (distances[nk] < initial if initial > 1 else distances[nk] == 1)}
    if initial == 1:
        targets = (q + (1 if F[b] > F[q] else -1),
                   q + (8 if R[b] > R[q] else -8))
        moves = {(nk, nq) for nk, nq in moves if any(
            distance(k, t) == 1 and distance(nk, t) == 1 for t in targets)}
    return ('R2' if initial > 1 else 'R3'), moves


def board_at(state):
    board = chess.Board(None)
    for s, p in zip(state, ('K', 'Q', 'k')):
        board.set_piece_at(s, chess.Piece.from_symbol(p))
    return board


def legacy_main():
    path = ROOT / 'target/kqk-quarter-reduction-moves.tsv'
    rows = {}
    build = None
    for line in path.read_text().splitlines():
        if line.startswith('# build-id '):
            build = line.split()[-1]
            continue
        raw_state, rule, raw_moves = line.split('|')
        state = tuple(map(int, raw_state.split(',')))
        moves = {}
        for raw in raw_moves.split(';') if raw_moves else []:
            movement, raw_replies = raw.split(':')
            move = tuple(map(int, movement.split(',')))
            assert move not in moves
            moves[move] = {int(s.rstrip('x')): s.endswith('x')
                           for s in raw_replies.split(',') if s}
        key = (state, 2 if rule == 'A1' else 3)
        assert key not in rows
        rows[key] = (rule, moves)
    assert build == source_digest(), 'Rust export does not match current source'
    counts = Counter()
    nodes = {}
    after_a1 = set()
    skipped_a1 = set()
    failures = []
    expected_rows = set()
    for k in range(64):
        for q in range(64):
            for b in range(64):
                state = (k, q, b)
                if not legal(*state):
                    continue
                counts['legal_starts'] += 1
                if not cage(*state):
                    continue
                counts['cage_starts'] += 1
                board = board_at(state)
                assert board.is_valid()
                library = set(board.legal_moves)
                for phase in (2, 3) if phase_three(*state) else (2,):
                    expected_rows.add((state, phase))
                    rule, moves = selections(*state, phase)
                    rust_rule, rust_moves = rows[state, phase]
                    assert (rule, moves) == (rust_rule, set(rust_moves)), (state, phase)
                    counts[rule + '_states'] += 1
                    children = set()
                    if phase == 2 and not moves and phase_three(*state):
                        skipped_a1.add(state)
                    if phase == 3 and not moves:
                        failures.append(dict(phase=3, kind='move gap', fen=board.fen(), rule=rule))
                        children.add('gap')
                    for nk, nq in moves:
                        counts[rule + '_choices'] += 1
                        move = chess.Move(k, nk) if nk != k else chess.Move(q, nq)
                        assert move in library, (state, move)
                        board.push(move)
                        rb = replies(nk, nq, b)
                        assert {m.to_square for m in board.legal_moves} == set(bits(rb))
                        assert rust_moves[nk, nq] == {nb: nb == nq for nb in bits(rb)}
                        if not rb:
                            kind = 'mate' if board.is_checkmate() else 'stalemate'
                            counts[rule + '_' + kind] += 1
                            if kind != 'mate':
                                failures.append(dict(phase=phase, kind=kind, fen=board.fen(), move=move.uci()))
                                children.add(kind)
                        for nb in bits(rb):
                            counts[rule + '_replies'] += 1
                            if nb == nq or not cage(nk, nq, nb):
                                kind = 'capture' if nb == nq else 'lost cage'
                                failures.append(dict(phase=phase, kind=kind, state=state, move=move.uci(), black=nb))
                                children.add(kind)
                            elif phase_three(nk, nq, nb):
                                child = (nk, nq, nb)
                                if phase == 2:
                                    after_a1.add(child)
                                else:
                                    children.add(child)
                            else:
                                counts[rule + '_phase_exits'] += 1
                        board.pop()
                    if phase == 3:
                        nodes[state] = (rule, children)
                if counts['cage_starts'] % 10000 == 0:
                    print('Checked cage starts:', counts['cage_starts'], flush=True)
    assert expected_rows == set(rows), 'Missing or extraneous exported positions'
    print('Move sets and legal replies agree in Rust, independent model and python-chess.', flush=True)
    parents = defaultdict(list)
    remaining, values, worst = {}, {}, defaultdict(int)
    todo = deque()
    for state, (_, children) in nodes.items():
        remaining[state] = len(children)
        for child in children:
            if isinstance(child, tuple):
                assert child in nodes
                parents[child].append(state)
        if not children:
            values[state] = 1
            todo.append(state)
    while todo:
        child = todo.popleft()
        for parent in parents[child]:
            worst[parent] = max(worst[parent], values[child])
            remaining[parent] -= 1
            if remaining[parent] == 0:
                values[parent] = worst[parent] + 1
                todo.append(parent)
    reachable = set(after_a1)
    todo = deque(after_a1)
    while todo:
        state = todo.popleft()
        for child in nodes[state][1]:
            if isinstance(child, tuple) and child not in reachable:
                reachable.add(child)
                todo.append(child)
    witness = None
    # Prefer a two-turn R3 cycle, rather than a long arbitrary unresolved walk.
    for state in sorted(reachable - values.keys()):
        if nodes[state][0] != 'R3':
            continue
        for child in sorted(c for c in nodes[state][1] if isinstance(c, tuple)):
            if nodes[child][0] == 'R3' and state in nodes[child][1]:
                line = []
                board = board_at(state)
                for before, after in ((state, child), (child, state)):
                    k, q, b = before
                    nk, nq, nb = after
                    wm = chess.Move(k, nk) if nk != k else chess.Move(q, nq)
                    bm = chess.Move(b, nb)
                    assert wm in board.legal_moves
                    white_san = board.san(wm)
                    board.push(wm)
                    assert bm in board.legal_moves
                    black_san = board.san(bm)
                    board.push(bm)
                    line.append(dict(rule=nodes[before][0], white=wm.uci(),
                                     black=bm.uci(), san=white_san + ' ' + black_san))
                assert board.board_fen() == board_at(state).board_fen()
                witness = dict(fen=board_at(state).fen(), line=line,
                               reached_after_a1=state in after_a1)
                break
        if witness:
            break
    result = dict(
        status='Provisional working-tree measurement; not committed production evidence.',
        scope='A1 and phase three only; all tied A1 minima, R choices and Black replies; no added fallback or stalemate filter.',
        runtime_source_identity=build,
        checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        document_sha256_lf=hashlib.sha256((ROOT / 'docs/methods/kqk-quarter-board-method.md').read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
        counts=dict(counts),
        all_phase_three_entries=len(nodes),
        universally_successful_phase_three_entries=len(values),
        unresolved_phase_three_entries=len(nodes) - len(values),
        maximum_phase_three_white_moves=max(values.values(), default=0),
        distinct_phase_three_entries_after_a1=len(after_a1),
        phase_three_states_reachable_after_a1=len(reachable),
        unresolved_after_a1=len(after_a1 - values.keys()),
        maximum_phase_three_white_moves_after_a1=max((values[s] for s in after_a1 if s in values), default=0),
        phase_three_entries_skipping_a1=len(skipped_a1),
        maximum_phase_three_white_moves_skipping_a1=max(
            (values[s] for s in skipped_a1 if s in values), default=0),
        distinct_actual_phase_three_entries=len(after_a1 | skipped_a1),
        local_failure_count=len(failures), local_failures=failures[:20],
        waiting_cycle=witness,
    )
    destination = ROOT / 'target/kqk-quarter-reduction-results.json'
    destination.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2), flush=True)
    if failures or len(values) != len(nodes):
        raise SystemExit('Draft failure found; no correction has been adopted.')


if __name__ == '__main__':
    from kqk_quarter_merged_check import main
    main()
