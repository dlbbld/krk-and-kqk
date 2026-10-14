"""Research R1 without crossing; derive every choice, reply and remembered state.

Historical driver for runtime source ed05c9b06ff01c97; it refuses other checkouts.

Uses the independently checked coordinate rules from review12, updated for the
guarded cage, open C2, complete mating allowance and five reduction rules.
Baseline is checked against the retained production graph. Variants are built
from all legal roots, including positions absent from the baseline's path.
This script changes no production instruction or runtime source.
"""

from historical_scope import require_checkout_source
import ast
from collections import Counter, defaultdict
from functools import lru_cache
import gc
import hashlib
from itertools import product
import json
from pathlib import Path
import pickle
import re
import sys

import chess
import chess.pgn
from graph_tools import solve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest

SCRATCH = ROOT / 'target/quarter-noncrossing-shrink'


def model():
    path = ROOT / 'tools/checks/review12_check.py'
    tree = ast.parse(path.read_text(encoding='utf-8'))
    m = {'Counter': Counter, 'defaultdict': defaultdict, 'lru_cache': lru_cache,
         'product': product,
         'FRAME_ORDER': [(fx, fy, swap) for fx in (0, 1) for fy in (0, 1) for swap in (0, 1)]}
    exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef)],
                            type_ignores=[]), str(path), 'exec'), m)
    raw_cage = m['cage_size']
    @lru_cache(None)
    def cage(k, r, b):
        return raw_cage(k, r, b) if m['adj'](k, r) else None
    m['cage_size'] = cage
    m['quick_moves'] = lambda k, r, b: bounded(m, k, r, b, 3)
    original_connection = m['phase_one']
    def connection(k, r, b):
        label, moves = original_connection(k, r, b)
        if label == 'C2':
            moves = [v for v in m['white_moves'](k, r, b)
                     if v[0] == k and cage(*v, b) is not None]
        return label, moves
    m['phase_one'] = connection
    return m


def bounded(m, k, r, b, remaining):
    return [v for v in m['white_moves'](k, r, b)
            if remaining > 0 and m['forces_mate'](*v, b, remaining)]


def crosses(r, nr, b):
    return ((r % 8 - b % 8) * (nr % 8 - b % 8) < 0
            or (r // 8 - b // 8) * (nr // 8 - b // 8) < 0)


def shrinking(m, k, r, b):
    size = m['cage_size'](k, r, b)
    return [v for v in m['white_moves'](k, r, b)
            if v[0] == k and m['cage_size'](*v, b) is not None
            and m['cage_size'](*v, b) < size]


def king_reduction(m, k, r, b):
    legal = m['white_moves'](k, r, b)
    targets = [m['square'](r % 8, r // 8 + (1 if b // 8 > r // 8 else -1)),
               m['square'](r % 8 + (1 if b % 8 > r % 8 else -1), r // 8)]
    arrivals = [(t, r) for t in targets if (t, r) in legal]
    if arrivals:
        return [('R3', *v) for v in arrivals]
    guards = [v for v in legal if v[1] == r and v[0] != k and m['adj'](v[0], r)]
    blocked = [t for t in targets if m['kdist'](k, t) == 1 and m['adj'](t, b)]
    if blocked:
        return [('R4', *v) for v in guards
                if any(m['kdist'](v[0], t) == 1 for t in blocked)]
    near = min(m['kdist'](k, t) for t in targets)
    return list(dict.fromkeys(('R5', *v) for t in targets if m['kdist'](k, t) == near
                for v in guards if m['kdist'](v[0], t) == near - 1))


def choices(m, state, policy):
    k, r, b, active, remaining, restore = state
    if active:
        return [('Quick', *v) for v in bounded(m, k, r, b, remaining)]
    if restore:
        return [('R2', *v) for v in m['white_moves'](k, r, b)
                if v[0] == k and m['cage_size'](*v, b) is not None]
    if m['adj'](k, r) and m['finish'](k, r, b) is None:
        size = m['cage_size'](k, r, b)
        if size is not None and min(m['cage_shape'](r, b)) > 1:
            all_shrinks = shrinking(m, k, r, b)
            if policy == 'baseline':
                return [('R1', *v) for v in all_shrinks] or king_reduction(m, k, r, b)
            straight = [v for v in all_shrinks if not crosses(r, v[1], b)]
            best = min((m['cage_size'](*v, b) for v in straight), default=None)
            minimal = [v for v in straight if m['cage_size'](*v, b) == best]
            ordinary = [('R1', *v) for v in minimal] or king_reduction(m, k, r, b)
            if policy == 'noncrossing':
                return ordinary
            # Optional crossings may be smaller than the best straight shrink.
            # If there is no straight shrink, the king continuation remains allowed.
            extra = [('R1', *v) for v in all_shrinks if crosses(r, v[1], b)
                     and (best is None or m['cage_size'](*v, b) < best)]
            if policy == 'optional-crossing':
                return ordinary + extra
            raise ValueError(policy)
    label, moves = m['instructed'](k, r, b, False, None)
    return [(label, *v) for v in moves]


def following(label, state):
    if state[3]:
        return True, state[4] - 1, False
    if label in ('C1', 'B1'):
        return True, 2, False
    return False, 0, label == 'R3'


def read_baseline(m):
    path = ROOT / 'target/quarter-five-reduction-rules/graph.tsv'
    nodes, edges, roots, reported = [], [], [], []
    for line in path.open(encoding='utf-8'):
        f = line.rstrip('\n').split('\t')
        if f[0] == 'source':
            assert f[1] == source_digest()
        elif f[0] == 'node':
            assert int(f[1]) == len(nodes) and f[3] == '0'
            board = chess.Board(f[5])
            state = (board.king(True), next(iter(board.pieces(chess.ROOK, True))),
                     board.king(False), 'quick_task: true' in f[6],
                     int(re.search(r'quick_remaining: (\d+)', f[6]).group(1)),
                     'restore_cage: true' in f[6])
            nodes.append(state)
            edges.append([])
            reported.append(int(f[4]))
            if f[2] == '1':
                roots.append(len(nodes) - 1)
        elif f[0] == 'edge':
            edges[int(f[1])].append((f[3], f[4], None if f[5] == '-' else int(f[5]),
                                   f[6].split()[0]))
    index = {s: i for i, s in enumerate(nodes)}
    for i, s in enumerate(nodes):
        k, r, b = s[:3]
        wanted = set()
        for label, nk, nr in choices(m, s, 'baseline'):
            white = m['uci'](k, nk) if nk != k else m['uci'](r, nr)
            replies = m['black_moves'](nk, nr, b)
            if not replies:
                assert m['rook_hits'](nr, b, nk)
                wanted.add((white, '-', None, label))
            for nb, cap in replies:
                assert not cap
                wanted.add((white, m['uci'](b, nb), index[(nk, nr, nb, *following(label, s))], label))
        assert wanted == set(edges[i]) and len(wanted) == len(edges[i]), (i, s)
        if i % 40000 == 0:
            print(f'Baseline alignment {i}/{len(nodes)}', flush=True)
    assert solve([[(w, b, c) for w, b, c, _ in e] for e in edges], [False]*len(nodes)) == reported
    legal = {(k, r, b) for k, r, b in product(range(64), repeat=3) if m['legal_wtm'](k, r, b)}
    assert legal == {nodes[i][:3] for i in roots} and len(roots) == 175168
    return [nodes[i] for i in roots], {s: reported[i] for i, s in enumerate(nodes)}


def geometry(m, starts):
    categories, axes, examples, crossing_sizes = Counter(), Counter(), {}, Counter()
    boards = []
    for k, r, b, *_ in starts:
        if m['cage_size'](k, r, b) is None or min(m['cage_shape'](r, b)) <= 1:
            continue
        all_shrinks = shrinking(m, k, r, b)
        straight = [v for v in all_shrinks if not crosses(r, v[1], b)]
        crossing = [v for v in all_shrinks if crosses(r, v[1], b)]
        category = ('both' if straight and crossing else 'noncrossing_only' if straight
                    else 'crossing_only' if crossing else 'neither')
        categories[category] += 1
        if straight:
            axes[len({'file' if v[1] % 8 == r % 8 else 'rank' for v in straight})] += 1
        crossing_sizes[len(crossing)] += 1
        if category not in examples:
            examples[category] = {'king': chess.square_name(k), 'rook': chess.square_name(r),
                'black': chess.square_name(b), 'size': m['cage_size'](k, r, b),
                'noncrossing': [(chess.square_name(v[1]), m['cage_size'](*v, b)) for v in straight],
                'crossing': [(chess.square_name(v[1]), m['cage_size'](*v, b)) for v in crossing]}
        boards.append((k, r, b))
    return {'phase_three_boards': len(boards), 'categories': dict(categories),
            'noncrossing_axis_counts': dict(axes), 'crossing_move_counts': dict(crossing_sizes),
            'examples': examples}


def build(m, starts, policy, baseline):
    nodes = list(starts)
    index = {s: i for i, s in enumerate(nodes)}
    roots = list(range(len(nodes)))
    edges, bad, labels_at = [], [], []
    failures, rule_states = Counter(), Counter()
    choice_count, restoration_count = 0, 0
    for i, s in enumerate(nodes):
        k, r, b = s[:3]
        options = choices(m, s, policy)
        assert len(options) == len(set(options))
        if s[5]:
            assert len(options) == 1, ('restoration not unique', s, options)
            restoration_count += 1
        labels_at.append({v[0] for v in options})
        rule_states.update(labels_at[-1])
        e = []
        failed = not options
        if failed:
            failures['no_move'] += 1
        for label, nk, nr in options:
            white = m['uci'](k, nk) if nk != k else m['uci'](r, nr)
            replies = m['black_moves'](nk, nr, b)
            if not replies:
                if m['rook_hits'](nr, b, nk):
                    e.append((white, '-', None))
                else:
                    failed = True
                    failures['stalemate'] += 1
            for nb, cap in replies:
                if cap:
                    failed = True
                    failures['capture'] += 1
                    continue
                child = (nk, nr, nb, *following(label, s))
                if child not in index:
                    index[child] = len(nodes)
                    nodes.append(child)
                e.append((white, m['uci'](b, nb), index[child]))
            choice_count += 1
        edges.append(e)
        bad.append(failed)
        if i % 40000 == 0:
            print(f'{policy} graph {i}/{len(nodes)}', flush=True)
    values = solve(edges, bad)
    solved = [values[i] for i in roots if values[i] is not None]
    phase = solve(edges, bad, active=[bool(l & {'R1', 'R2', 'R3', 'R4', 'R5'}) for l in labels_at])
    result = {'legal_starts': len(roots), 'mating_starts': len(solved),
              'longest': max(solved) if solved else None,
              'mean_longest': sum(solved)/len(solved) if solved else None,
              'phase_three_maximum': max(v for v in phase if v is not None),
              'phase_three_unresolved': sum(v is None for v in phase),
              'states': len(nodes), 'white_choices': choice_count,
              'reply_edges': sum(map(len, edges)), 'direct_failures': dict(failures),
              'restoration_states_with_one_move': restoration_count,
              'rule_states': dict(rule_states),
              'start_difference': dict(Counter('unresolved' if values[i] is None else
                    'longer' if values[i] > baseline[nodes[i]] else
                    'shorter' if values[i] < baseline[nodes[i]] else 'same' for i in roots))}
    with (SCRATCH / (policy + '.pickle')).open('wb') as out:
        pickle.dump((nodes, edges, bad, values), out)
    if len(solved) == len(roots):
        start = max(roots, key=lambda i: values[i])
        k, r, b = nodes[start][:3]
        board = chess.Board(None)
        for square, piece in [(k, chess.Piece(chess.KING, True)), (r, chess.Piece(chess.ROOK, True)),
                              (b, chess.Piece(chess.KING, False))]:
            board.set_piece_at(square, piece)
        game = chess.pgn.Game()
        game.setup(board)
        game.headers['Event'] = 'KRK quarter-board R1 research: ' + policy
        game.headers['Result'] = '1-0'
        current, ply = start, game
        while True:
            white, reply, child = max(edges[current], key=lambda e: 0 if e[2] is None else values[e[2]])
            mv = chess.Move.from_uci(white)
            assert mv in board.legal_moves
            nk, nr = (mv.to_square, nodes[current][1]) if mv.from_square == nodes[current][0] else (nodes[current][0], mv.to_square)
            label = next(l for l, ak, ar in choices(m, nodes[current], policy) if (ak, ar) == (nk, nr))
            board.push(mv)
            ply = ply.add_variation(mv)
            ply.comment = label
            if child is None:
                assert board.is_checkmate()
                break
            mv = chess.Move.from_uci(reply)
            assert mv in board.legal_moves
            board.push(mv)
            ply = ply.add_variation(mv)
            assert values[child] == values[current] - 1
            current = child
        pgn = str(game) + '\n'
        (ROOT / 'decisions/evidence' / ('krk-quarter-' + policy + '-longest.pgn')).write_text(pgn, encoding='utf-8')
        result['longest_start_fen'] = game.headers['FEN']
    print(json.dumps({policy: result}, indent=2), flush=True)
    return result


def main():
    require_checkout_source('ed05c9b06ff01c97', 'non-crossing shrink experiment', missing_snapshot=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    m = model()
    starts, baseline = read_baseline(m)
    local = geometry(m, starts)
    print(json.dumps({'geometry': local}, indent=2), flush=True)
    results = {'source': source_digest(), 'geometry': local, 'policies': {}}
    for policy in ('noncrossing', 'optional-crossing'):
        results['policies'][policy] = build(m, starts, policy, baseline)
        gc.collect()
    results['checker_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    results['model_sha256'] = hashlib.sha256((ROOT / 'tools/checks/review12_check.py').read_bytes()).hexdigest()
    results['baseline_graph_sha256'] = hashlib.sha256((ROOT / 'target/quarter-five-reduction-rules/graph.tsv').read_bytes()).hexdigest()
    (ROOT / 'decisions/evidence/krk-quarter-noncrossing-shrink-results.json').write_text(
        json.dumps(results, indent=2, sort_keys=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
