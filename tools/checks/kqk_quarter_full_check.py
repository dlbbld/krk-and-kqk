"""Full written unconnected KQK quarter-board method, every choice and reply.

Run both current Rust example exporters first. Startup is derived here from
the written Z/B rules; A/R/L/M move sets and replies are also compared with
their independent Python models and current Rust exports. No production
controller, added safety filter, mate override or implicit phase-result check.
Results in target/ are provisional until recorded against retained sources.
"""
from collections import Counter, defaultdict, deque
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

import chess
import chess.pgn

import kqk_quarter_reduction_check as g
import kqk_quarter_merged_check as reduction
import kqk_quarter_finish_check as finish

ROOT = g.ROOT
CORNERS = (0, 7, 56, 63)


def opposition(k, b):
    return ((g.F[k] == g.F[b] and abs(g.R[k] - g.R[b]) == 2) or
            (g.R[k] == g.R[b] and abs(g.F[k] - g.F[b]) == 2))


def knight(q, b):
    return sorted((abs(g.F[q] - g.F[b]), abs(g.R[q] - g.R[b]))) == [1, 2]


def at(corner, x, y):
    return chess.square(x if g.F[corner] == 0 else 7 - x,
                        y if g.R[corner] == 0 else 7 - y)


@lru_cache(None)
def is_final(k, q, b):
    return finish.final_cage(k, q, b)


def empty_edge(square, k, b):
    return ((g.F[square] in (0, 7) and g.F[k] != g.F[square] != g.F[b]) or
            (g.R[square] in (0, 7) and g.R[k] != g.R[square] != g.R[b]))


def enter(k, q, b, first):
    """Only sequential phase entry/skip, at an explicitly instructed handover."""
    if first == 0:
        if b in CORNERS and (opposition(k, b) or knight(q, b)):
            return (k, q, b, 'Z', b)
        first = 1
    if first <= 1 and not g.cage(k, q, b):
        return (k, q, b, 'B', -1)
    if first <= 2 and g.cage(k, q, b) and g.selections(k, q, b, 2)[1]:
        return (k, q, b, 'A', -1)
    if first <= 3 and not (g.cage(k, q, b) and min(g.dimensions(q, b)) == 1):
        return (k, q, b, 'R', -1)
    if first <= 4 and g.cage(k, q, b) and min(g.dimensions(q, b)) == 1 and not is_final(k, q, b):
        return (k, q, b, 'L', -1)
    if is_final(k, q, b):
        return (k, q, b, 'M', -1)
    return (k, q, b, 'GAP', -1)


def selections(state):
    k, q, b, phase, corner = state
    if phase == 'Z':
        board = g.board_at((k, q, b))
        if opposition(k, b):
            mates = set()
            for move in list(board.legal_moves):
                board.push(move)
                if board.is_checkmate():
                    mates.add((move.to_square if move.from_square == k else k,
                               move.to_square if move.from_square == q else q))
                board.pop()
            return 'Z1', mates
        along_rank = abs(g.F[q] - g.F[corner]) == 2
        lock = at(corner, 3, 1) if along_rank else at(corner, 1, 3)
        edge = at(corner, 3, 0) if along_rank else at(corner, 0, 3)
        if k not in (lock, edge):
            return 'Z2', {(k, lock)}
        return 'Z3', {(k, at(corner, 2, 2))}
    if phase == 'Z4':
        if k in (at(corner, 3, 1), at(corner, 3, 0)):
            return 'Z4', {(k, at(corner, 1, 3))}
        if k in (at(corner, 1, 3), at(corner, 0, 3)):
            return 'Z4', {(k, at(corner, 3, 1))}
        return 'Z4', set()
    if phase == 'B':
        destinations = set(g.bits(g.A[q][k] & g.A[q][b]))
        build = {(k, nq) for nq in destinations if g.cage(k, nq, b) and
                 g.dimensions(nq, b)[0] * g.dimensions(nq, b)[1] != 2}
        if build:
            return 'B1', build
        if q not in CORNERS and not empty_edge(q, k, b):
            edge = {(k, nq) for nq in destinations if empty_edge(nq, k, b) and g.distance(nq, b) > 1}
            if edge:
                return 'B2', edge
        return 'B3', {(k, nq) for nq in destinations if nq in CORNERS and g.distance(nq, b) > 1}
    if phase == 'A':
        return g.selections(k, q, b, 2)
    if phase == 'R':
        if not g.cage(k, q, b) or min(g.dimensions(q, b)) < 2:
            return 'R_ENTRY', set()
        return reduction.selections(k, q, b, True)
    if phase in ('L', 'M'):
        if not g.cage(k, q, b) or min(g.dimensions(q, b)) != 1:
            return phase + '_ENTRY', set()
        return finish.selections(k, q, b, 4 if phase == 'L' else 5)
    return 'PHASE_ENTRY', set()


def after(state, nk, nq, nb, rule):
    k, q, b, phase, corner = state
    if rule == 'Z3':
        return (nk, nq, nb, 'Z4', corner)
    if rule in ('Z2', 'Z4'):
        return enter(nk, nq, nb, 5)
    if rule == 'B1':
        return enter(nk, nq, nb, 2)
    if rule == 'B2':
        return enter(nk, nq, nb, 2) if g.cage(nk, nq, nb) else (nk, nq, nb, 'B', -1)
    if rule == 'B3':
        return (nk, nq, nb, 'B', -1)
    if rule == 'A1':
        return enter(nk, nq, nb, 3)
    if rule == 'R1':
        return enter(nk, nq, nb, 5 if is_final(nk, nq, nb) else 4)
    if rule in ('R2', 'R3', 'R4'):
        return (nk, nq, nb, 'R', -1)
    if rule == 'L1':
        return enter(nk, nq, nb, 5)
    if rule in ('L2', 'L3', 'L4'):
        return (nk, nq, nb, 'L', -1)
    if rule == 'M2':
        return (nk, nq, nb, 'M', -1)
    return (nk, nq, nb, 'GAP', -1)


def read_finish_export(build):
    rows = {}
    for line in (ROOT / 'target/kqk-quarter-finish-moves.tsv').read_text().splitlines():
        if line.startswith('# build-id '):
            assert line.split()[-1] == build
            continue
        raw, rule, encoded = line.split('|')
        state = tuple(map(int, raw.split(',')))
        moves = {}
        for item in encoded.split(';') if encoded else []:
            action, replies = item.split(':')
            moves[tuple(map(int, action.split(',')))] = {
                int(s.rstrip('x')): s.endswith('x') for s in replies.split(',') if s}
        assert state not in rows
        rows[state] = (rule, moves)
    return rows


def line_data(start, edges):
    board = g.board_at(start[:3])
    game = chess.pgn.Game.from_board(board)
    game.headers['Event'] = 'KQK quarter-board exhaustive method check'
    node, line = game, []
    for state, rule, wm, bm, _ in edges:
        move = chess.Move.from_uci(wm)
        san = board.san(move)
        board.push(move)
        node = node.add_variation(move)
        node.comment = rule
        item = dict(rule=rule, white=wm, san=san)
        if bm:
            move = chess.Move.from_uci(bm)
            item['black'], item['black_san'] = bm, board.san(move)
            board.push(move)
            node = node.add_variation(move)
        line.append(item)
    game.headers['Result'] = board.result()
    return dict(fen=g.board_at(start[:3]).fen(), white_moves=len(edges), line=line), str(game)


def universal_bounds(nodes):
    parents, remaining, worst, values, ready = defaultdict(list), {}, defaultdict(int), {}, deque()
    for state, (_, edges) in nodes.items():
        children = {child for _, _, child in edges if child is not None}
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
    return values, parents


def repetition_check(nodes, values):
    """Exact threefold-path check in the terminating graph, for either turn.

    A repeated board in one continuation context would itself give a cycle.
    Thus only boards with at least three contexts need a path calculation.
    No castling or en-passant rights exist in these three-piece positions.
    """
    white_groups, black_contexts = defaultdict(set), defaultdict(set)
    # Z2-Z4, ZA1 and ZB1-ZB5 are historical startup labels; Z1 is current (2026-10-27)
    # (ZB2 remembers Black's corner for ZB3, as Z3 did). M1 continues with M1.
    next_context = {'Z2': 'M', 'Z4': 'M', 'L1': 'M', 'M1': 'M', 'M2': 'M',
                    'Z3': 'Z4', 'ZA1': 'M', 'Z1': 'M', 'ZB1': 'ZB4', 'ZB2': 'ZB3',
                    'ZB3': 'ZB4', 'ZB4': 'ZB4', 'ZB5': 'M',
                    'B1': 'entry2', 'B2': 'conditional_entry2_or_B', 'B3': 'B', 'B4': 'B',
                    'A1': 'entry3', 'R1': 'entry4or5',
                    'R2': 'R', 'R3': 'R', 'R4': 'R', 'L2': 'L', 'L3': 'L', 'L4': 'L'}
    for state, (rule, edges) in nodes.items():
        white_groups[state[:3]].add(state)
        k, q, b, _, corner = state
        for wm in {wm for wm, bm, child in edges if bm is not None}:
            move = chess.Move.from_uci(wm)
            board = (move.to_square if move.from_square == k else k,
                     move.to_square if move.from_square == q else q, b)
            context = (next_context[rule], corner if rule in ('Z3', 'ZB2') else -1)
            black_contexts[board].add(context)
    white_candidates = {board: states for board, states in white_groups.items() if len(states) >= 3}
    black_candidates = {board for board, contexts in black_contexts.items() if len(contexts) >= 3}
    black_sources = defaultdict(set)
    for state, (_, edges) in nodes.items():
        k, q, b = state[:3]
        for wm in {wm for wm, bm, child in edges if bm is not None}:
            move = chess.Move.from_uci(wm)
            board = (move.to_square if move.from_square == k else k,
                     move.to_square if move.from_square == q else q, b)
            if board in black_candidates:
                black_sources[board].add(state)
    print(f'Threefold audit: {len(white_candidates):,} White-turn and '
          f'{len(black_candidates):,} Black-turn candidate boards.', flush=True)
    found = []
    for turn, candidates in (('white', white_candidates), ('black', black_sources)):
        for board, sources in candidates.items():
            # Start at an occurrence, not at every possible game root. Values
            # strictly decrease along every edge. Below the lowest occurrence
            # value, no later occurrence is possible; pruning there is exact.
            minimum = min(values[source] for source in sources)
            reachable, todo = set(sources), deque(sources)
            while todo:
                for _, _, child in nodes[todo.popleft()][1]:
                    if isinstance(child, tuple) and values[child] >= minimum and child not in reachable:
                        reachable.add(child)
                        todo.append(child)
            visits = {}
            for state in sorted(reachable, key=values.__getitem__):
                if turn == 'white':
                    visits[state] = int(state[:3] == board) + max(
                        (visits.get(child, 0) for _, _, child in nodes[state][1]), default=0)
                else:
                    k, q, b = state[:3]
                    maximum = 0
                    for wm, _, child in nodes[state][1]:
                        move = chess.Move.from_uci(wm)
                        position = (move.to_square if move.from_square == k else k,
                                    move.to_square if move.from_square == q else q, b)
                        maximum = max(maximum, int(position == board) + visits.get(child, 0))
                    visits[state] = maximum
            maximum = max((visits[source] for source in sources), default=0)
            if maximum >= 3:
                found.append(dict(turn=turn, board=board, occurrences=maximum))
    return dict(white_candidate_boards=len(white_candidates),
                black_candidate_boards=len(black_candidates), threefold_paths_found=found)


def main():
    # Negative controls: a terminal branch cannot hide a gap or a cycle,
    # and the bound must include the longer of two permitted continuations.
    a, b, c = (0,), (1,), (2,)
    assert universal_bounds({a: ('x', [('m', None, None), ('n', None, 'gap')])})[0] == {}
    assert universal_bounds({a: ('x', [('m', 'b', a)])})[0] == {}
    assert universal_bounds({a: ('x', [('m', None, None), ('n', 'b', b)]),
                             b: ('x', [('m', 'b', c)]), c: ('x', [('m', None, None)])})[0][a] == 3
    build, rust_reduction = reduction.read_export()
    rust_finish = read_finish_export(build)
    roots, todo, seen, predecessor = [], deque(), set(), {}
    for k in range(64):
        for q in range(64):
            for b in range(64):
                if not g.legal(k, q, b):
                    continue
                state = enter(k, q, b, 0)
                roots.append(state)
                seen.add(state)
                todo.append(state)
                predecessor[state] = None
    assert len(roots) == 144508
    print(f'All {len(roots):,} legal White-to-move starts; building full continuation graph.', flush=True)
    nodes, failures, counts = {}, [], Counter()
    while todo:
        state = todo.popleft()
        k, q, b, phase, _ = state
        board = g.board_at((k, q, b))
        assert board.is_valid()
        rule, moves = selections(state)
        counts[rule + '_states'] += 1
        rust_moves = None
        if phase in ('A', 'R') and moves:
            rust_rule, rust_moves = rust_reduction[(k, q, b), 2 if phase == 'A' else 3]
            assert (rule, moves) == (rust_rule, set(rust_moves)), state
        elif phase in ('L', 'M') and moves:
            rust_rule, rust_moves = rust_finish[k, q, b, 4 if phase == 'L' else 5]
            assert (rule, moves) == (rust_rule, set(rust_moves)), state
        edges = []
        if not moves:
            failures.append(dict(kind='move gap', state=state, rule=rule, fen=board.fen()))
            edges.append((None, None, 'gap'))
        for nk, nq in sorted(moves):
            counts[rule + '_choices'] += 1
            move = chess.Move(k, nk) if nk != k else chess.Move(q, nq)
            assert move in board.legal_moves, (state, rule, move)
            board.push(move)
            replies = list(board.legal_moves)
            if rust_moves is not None:
                assert rust_moves[nk, nq] == {r.to_square: board.is_capture(r) for r in replies}
            if not replies:
                mate = board.is_checkmate()
                counts[rule + ('_mate' if mate else '_stalemate')] += 1
                edges.append((move.uci(), None, None if mate else 'stalemate'))
                if not mate:
                    failures.append(dict(kind='stalemate', state=state, rule=rule, white=move.uci()))
            if rule in ('Z1', 'M1') and not board.is_checkmate():
                failures.append(dict(kind='prescribed mate is not mate', state=state, rule=rule))
                edges.append((move.uci(), None, 'not mate'))
            for reply in replies:
                counts[rule + '_replies'] += 1
                if board.is_capture(reply):
                    failures.append(dict(kind='queen capture', state=state, rule=rule,
                                         white=move.uci(), black=reply.uci()))
                    edges.append((move.uci(), reply.uci(), 'capture'))
                    continue
                nb = reply.to_square
                if phase in ('A', 'R', 'L', 'M') or rule == 'B1':
                    assert g.cage(nk, nq, nb), (state, rule, move, reply)
                child = after(state, nk, nq, nb, rule)
                edges.append((move.uci(), reply.uci(), child))
                if child not in seen:
                    seen.add(child)
                    todo.append(child)
                    predecessor[child] = (state, rule, move.uci(), reply.uci())
            board.pop()
        nodes[state] = (rule, edges)
        if len(nodes) % 20000 == 0:
            print(f'{len(nodes):,} states checked; {len(todo):,} pending; {len(failures):,} local failures.', flush=True)
    values, _ = universal_bounds(nodes)
    repetition = repetition_check(nodes, values) if len(values) == len(nodes) else None
    successful = [s for s in roots if s in values]
    start = max(successful, key=lambda s: (values[s], s)) if successful else None
    longest, pgn = None, ''
    if start:
        path, state = [], start
        while True:
            rule, edges = nodes[state]
            wm, bm, child = max(edges, key=lambda e: values.get(e[2], 0))
            path.append((state, rule, wm, bm, child))
            if child is None:
                break
            state = child
        longest, pgn = line_data(start, path)
        assert longest['white_moves'] == values[start]
    failure_paths = []
    for failure in failures[:8]:
        state, path = tuple(failure['state']), []
        while predecessor[state] is not None:
            previous, rule, wm, bm = predecessor[state]
            path.append((previous, rule, wm, bm, state))
            state = previous
        path.reverse()
        if failure.get('white'):
            path.append((tuple(failure['state']), failure['rule'], failure['white'], failure.get('black'), None))
        data, _ = line_data(state, path)
        failure_paths.append(dict(failure=failure, starting_line=data))
    unresolved = set(nodes) - values.keys()
    cycle = None
    for candidate in sorted(unresolved):
        walk, index, current = [], {}, candidate
        while current not in index:
            index[current] = len(walk)
            rule, edges = nodes[current]
            choices = [e for e in edges if isinstance(e[2], tuple) and e[2] in unresolved]
            if not choices:
                break
            wm, bm, child = sorted(choices)[0]
            walk.append((current, rule, wm, bm, child))
            current = child
        else:
            cycle, _ = line_data(current, walk[index[current]:])
            break
    sources = [Path(__file__), Path(reduction.__file__), Path(finish.__file__),
               Path(g.__file__), ROOT / 'tools/checks/kqk_quarter_one_line_check.py',
               ROOT / 'tools/method_tools.py', ROOT / 'docs/methods/kqk-quarter-board-method.md']
    result = dict(
        status='Provisional full written-method test; no additional playing corrections adopted.',
        tested_git_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        runtime_source_identity=build,
        input_sha256_lf={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest() for p in sources},
        initial_half_move_clock=0, legal_starting_positions=len(roots), states=len(nodes),
        universally_mating_starts=len(successful), unresolved_starts=len(roots) - len(successful),
        maximum_white_moves_to_mate=max((values[s] for s in successful), default=None),
        starts_exceeding_50_white_moves=sum(values[s] > 50 for s in successful),
        maximum_half_move_clock_at_mate=max((2 * values[s] - 1 for s in successful), default=None),
        repetition_check=repetition,
        move_count_distribution=dict(sorted(Counter(values[s] for s in successful).items())),
        counts=dict(counts), local_failure_count=len(failures), failures=failures[:24],
        failure_paths=failure_paths, repeating_line=cycle, longest_mating_line=longest,
    )
    (ROOT / 'target/kqk-quarter-full-results.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    (ROOT / 'target/kqk-quarter-full-longest.pgn').write_text(pgn + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in result.items() if key not in ('counts', 'input_sha256_lf', 'move_count_distribution', 'longest_mating_line')}, indent=2), flush=True)
    print('Maximum White moves:', result['maximum_white_moves_to_mate'], flush=True)
    if (failures or len(successful) != len(roots) or result['starts_exceeding_50_white_moves'] or
            (repetition and repetition['threefold_paths_found'])):
        raise SystemExit('Full method test failed; playing instructions and controller are unchanged.')


if __name__ == '__main__':
    main()
