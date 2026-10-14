"""Research shortest king routes avoiding the rook, with unchanged-distance fallback.

All allowed king choices are measured; a lost cage is restored by R2. Existing
R1 and all other phases stay fixed. Production instructions/source are untouched.
"""
from collections import Counter, defaultdict, deque
from functools import lru_cache
import gc
import hashlib
import json
import os
from pathlib import Path
import pickle
import re
import shlex
import shutil
import subprocess
import sys

import chess
import chess.pgn
import krk_quarter_noncrossing_shrink_check as old
from krk_quarter_noncrossing_runtime_check import linux_path, run_binary
from kqk_f4_check import solve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from method_tools import source_digest, SOURCE_FILES
SCRATCH = ROOT/'target/quarter-rook-route-distance'


@lru_cache(None)
def king_neighbors(s):
    x, y = s % 8, s // 8
    return tuple(nx + 8*ny for nx in range(max(0, x-1), min(7, x+1)+1)
                 for ny in range(max(0, y-1), min(7, y+1)+1) if (nx, ny) != (x, y))


@lru_cache(None)
def routes_from(k, r):
    assert k != r
    distances = [None]*64
    distances[k] = 0
    queue = deque([k])
    while queue:
        s = queue.popleft()
        for n in king_neighbors(s):
            if n == r or distances[n] is not None:
                continue
            distances[n] = distances[s]+1
            queue.append(n)
    assert all(d is not None for i, d in enumerate(distances) if i != r)
    return tuple(distances)


def route_distance(k, b, r):
    return routes_from(k, r)[b]


def verify_metric():
    count = 0
    for r in range(64):
        for k in range(64):
            if k == r:
                continue
            distances = routes_from(k, r)
            for b in range(64):
                if b == r:
                    continue
                dx, dy = abs(k % 8 - b % 8), abs(k // 8 - b // 8)
                blocked = (dx == dy and abs(r % 8 - k % 8) == abs(r // 8 - k // 8)
                    and (r % 8 - k % 8)*(r % 8 - b % 8) < 0
                    and (r // 8 - k // 8)*(r // 8 - b // 8) < 0)
                assert distances[b] == max(dx, dy)+int(blocked), (k, b, r)
                count += 1
    assert route_distance(chess.A2, chess.C4, chess.B3) == 3
    assert route_distance(chess.A4, chess.C4, chess.B3) == 2
    print(f'Rook-route metric: {count} BFS/formula comparisons agree.', flush=True)
    return {'all_route_comparisons': count, 'bfs_matches_runtime_formula': True,
            'a2_to_c4_with_rook_b3': 3, 'a4_to_c4_with_rook_b3': 2}


def choices(m, state):
    k, r, b, active, remaining, restore = state
    if active:
        return [('Quick', *v) for v in old.bounded(m, k, r, b, remaining)]
    if restore and m['cage_size'](k, r, b) is None:
        return [('R2', *v) for v in m['white_moves'](k, r, b)
                if v[0] == k and m['cage_size'](*v, b) is not None]
    if m['adj'](k, r) and m['finish'](k, r, b) is None:
        size = m['cage_size'](k, r, b)
        if size is not None and min(m['cage_shape'](r, b)) > 1:
            straight = [v for v in old.shrinking(m, k, r, b) if not old.crosses(r, v[1], b)]
            if straight:
                minimum = min(m['cage_size'](*v, b) for v in straight)
                return [('R1', *v) for v in straight if m['cage_size'](*v, b) == minimum]
            guards = [v for v in m['white_moves'](k, r, b)
                      if v[1] == r and v[0] != k and m['adj'](v[0], r)]
            d = route_distance(k, b, r)
            reducing = [v for v in guards if route_distance(v[0], b, r) < d]
            unchanged = [v for v in guards if route_distance(v[0], b, r) == d]
            return [('R3', *v) for v in reducing or unchanged]
    label, moves = m['instructed'](k, r, b, False, None)
    return [(label, *v) for v in moves]


def following(label, state):
    return old.following(label, state)


def baseline(m):
    path = ROOT/'target/quarter-noncrossing-adoption/graph.tsv'
    nodes, edges, values, roots = [], [], [], []
    for row in path.open(encoding='utf-8'):
        f = row.rstrip('\n').split('\t')
        if f[0] == 'source':
            assert f[1] == source_digest()
        elif f[0] == 'node':
            assert int(f[1]) == len(nodes) and f[3] == '0'
            board = chess.Board(f[5])
            nodes.append((board.king(True), next(iter(board.pieces(chess.ROOK, True))),
                board.king(False), 'quick_task: true' in f[6],
                int(re.search(r'quick_remaining: (\d+)', f[6]).group(1)), 'restore_cage: true' in f[6]))
            edges.append([])
            values.append(int(f[4]))
            if f[2] == '1':
                roots.append(len(nodes)-1)
        elif f[0] == 'edge':
            edges[int(f[1])].append((f[3], f[4], None if f[5] == '-' else int(f[5]), f[6].split()[0]))
    index = {s: i for i, s in enumerate(nodes)}
    for i, s in enumerate(nodes):
        k, r, b = s[:3]
        if s[3]:
            options = [('Quick', *v) for v in old.bounded(m, k, r, b, s[4])]
        elif s[5]:
            options = [('R2', *v) for v in m['white_moves'](k, r, b)
                       if v[0] == k and m['cage_size'](*v, b) is not None]
            assert len(options) == 1
        else:
            options = old.choices(m, s, 'noncrossing')
        wanted = set()
        for label, nk, nr in options:
            white = m['uci'](k, nk) if nk != k else m['uci'](r, nr)
            replies = m['black_moves'](nk, nr, b)
            if not replies:
                assert m['rook_hits'](nr, b, nk)
                wanted.add((white, '-', None, label))
            for nb, cap in replies:
                assert not cap
                wanted.add((white, m['uci'](b, nb), index[(nk, nr, nb, *following(label, s))], label))
        assert wanted == set(edges[i]) and len(wanted) == len(edges[i])
        if i % 40000 == 0:
            print(f'Baseline alignment {i}/{len(nodes)}', flush=True)
    assert solve([[(w, b, c) for w, b, c, _ in e] for e in edges], [False]*len(nodes)) == values
    assert len(roots) == 175168
    return [nodes[i] for i in roots], {nodes[i]: values[i] for i in roots}


def board_for(s):
    board = chess.Board(None)
    for square, piece in [(s[0], chess.Piece(chess.KING, True)),
                          (s[1], chess.Piece(chess.ROOK, True)), (s[2], chess.Piece(chess.KING, False))]:
        board.set_piece_at(square, piece)
    return board


def witness(m, nodes, edges, values, start):
    board = board_for(nodes[start])
    game = chess.pgn.Game()
    game.setup(board)
    game.headers['Event'] = 'Quarter-board rook-avoiding king-route research'
    current, seen, ply, turns = start, {}, game, 0
    failed = values[start] is None
    while current not in seen:
        seen[current] = turns
        options = edges[current]
        if not options:
            ply.comment += ' No instructed move.'
            return game, {'type': 'no_move', 'white_moves': turns, 'failure_fen': board.fen()}
        if failed:
            unresolved = [e for e in options if e[2] is not None and values[e[2]] is None]
            if not unresolved:
                return game, {'type': 'direct_failure', 'white_moves': turns, 'failure_fen': board.fen()}
            white, reply, child = unresolved[0]
        else:
            white, reply, child = max(options, key=lambda e: 0 if e[2] is None else values[e[2]])
        k, r, b = nodes[current][:3]
        move = chess.Move.from_uci(white)
        assert move in board.legal_moves
        nk, nr = (move.to_square, r) if move.from_square == k else (k, move.to_square)
        label = next(l for l, ak, ar in choices(m, nodes[current]) if (ak, ar) == (nk, nr))
        before = route_distance(k, b, r)
        board.push(move)
        ply = ply.add_variation(move)
        ply.comment = label + (f': rook-avoiding route distance {before} to {route_distance(nk, b, r)}' if label == 'R3' else '')
        turns += 1
        if child is None:
            assert board.is_checkmate()
            game.headers['Result'] = '1-0'
            return game, {'type': 'mate', 'white_moves': turns}
        move = chess.Move.from_uci(reply)
        assert move in board.legal_moves
        board.push(move)
        ply = ply.add_variation(move)
        current = child
    ply.comment = 'The same position and method state repeats; this sequence can continue indefinitely.'
    return game, {'type': 'cycle', 'white_moves': turns, 'cycle_start_white_turn': seen[current]+1,
                  'cycle_white_moves': turns-seen[current], 'repeated_fen': board.fen(),
                  'repeated_state': nodes[current]}


def build(m, starts, base):
    nodes, index = list(starts), {s: i for i, s in enumerate(starts)}
    edges, bad, labels = [], [], []
    direct, restore_counts = Counter(), Counter()
    choices_count = 0
    for i, s in enumerate(nodes):
        k, r, b = s[:3]
        options = choices(m, s)
        assert len(options) == len(set(options))
        if s[5] and m['cage_size'](k, r, b) is None:
            restore_counts[len(options)] += 1
        labels.append({v[0] for v in options})
        e, fail = [], not options
        if fail:
            direct['no_move'] += 1
        for label, nk, nr in options:
            white = m['uci'](k, nk) if nk != k else m['uci'](r, nr)
            replies = m['black_moves'](nk, nr, b)
            if not replies:
                if m['rook_hits'](nr, b, nk):
                    e.append((white, '-', None))
                else:
                    fail = True
                    direct['stalemate'] += 1
            for nb, cap in replies:
                if cap:
                    fail = True
                    direct['capture'] += 1
                    continue
                child = (nk, nr, nb, *following(label, s))
                if child not in index:
                    index[child] = len(nodes)
                    nodes.append(child)
                e.append((white, m['uci'](b, nb), index[child]))
            choices_count += 1
        edges.append(e)
        bad.append(fail)
        if i % 40000 == 0:
            print(f'Rook-route-distance graph {i}/{len(nodes)}', flush=True)
    values = solve(edges, bad)
    solved = [values[i] for i in range(len(starts)) if values[i] is not None]
    result = {'source': source_digest(), 'legal_starts': len(starts), 'mating_starts': len(solved),
              'unresolved_starts': len(starts)-len(solved), 'states': len(nodes),
              'white_choices': choices_count, 'reply_edges': sum(map(len, edges)),
              'direct_failures': dict(direct), 'restoration_choice_counts': dict(restore_counts),
              'longest_among_solved_starts': max(solved),
              'mean_longest_among_solved_starts': sum(solved)/len(solved),
              'start_difference': dict(Counter('unresolved' if values[i] is None else
                  'longer' if values[i] > base[s] else 'shorter' if values[i] < base[s]
                  else 'same' for i, s in enumerate(starts)))}
    if len(solved) != len(starts):
        start = next(i for i in range(len(starts)) if values[i] is None)
        game, detail = witness(m, nodes, edges, values, start)
        result['counterexample'] = {'initial_fen': game.headers['FEN'], **detail}
        (ROOT/'decisions/evidence/krk-quarter-rook-route-distance-counterexample.pgn').write_text(str(game)+'\n', encoding='utf-8')
    else:
        start = max(range(len(starts)), key=lambda i: values[i])
        game, detail = witness(m, nodes, edges, values, start)
        result['longest_game'] = {'initial_fen': game.headers['FEN'], **detail}
        (ROOT/'decisions/evidence/krk-quarter-rook-route-distance-longest.pgn').write_text(str(game)+'\n', encoding='utf-8')
    with (SCRATCH/'model.pickle').open('wb') as out:
        pickle.dump((nodes, edges, bad, values), out)
    print(json.dumps(result, indent=2), flush=True)
    return result


def runtime(result):
    variant = SCRATCH/'runtime'
    variant.mkdir(parents=True, exist_ok=True)
    for name in ('Cargo.toml', 'Cargo.lock'):
        shutil.copy2(ROOT/name, variant/name)
    shutil.copytree(ROOT/'src', variant/'src', dirs_exist_ok=True)
    path = variant/'src/quarter.rs'
    text = path.read_text(encoding='utf-8')
    # Each experimental king move records a phase-three continuation. A still
    # present cage needs no restoration; a lost cage must use R2 first.
    before = '''        if self.restore_cage {
            self.restore_cage = false;
            let mut legal = Vec::new();
            white_moves(king, rook, black, &mut legal);
            return result(
                Rule::R2,
                legal.into_iter().filter(|&(next_king, next_rook)| {
                    next_king == king && cage_size(king, next_rook, black).is_some()
                }),
            );
        }'''
    after = '''        if self.restore_cage {
            self.restore_cage = false;
            if cage_size(king, rook, black).is_none() {
                let mut legal = Vec::new();
                white_moves(king, rook, black, &mut legal);
                return result(Rule::R2, legal.into_iter().filter(|&(nk, nr)| {
                    nk == king && cage_size(king, nr, black).is_some()
                }));
            }
        }'''
    assert text.count(before) == 1
    text = text.replace(before, after)
    replacement = '''fn reduce_king_moves(king: u8, rook: u8, black: u8, legal: &[Move]) -> (Option<Rule>, Vec<Move>) {
    let guards: Vec<_> = legal.iter().copied().filter(|&(nk, nr)| {
        nk != king && nr == rook && adjacent(nk, rook)
    }).collect();
    let distance = rook_route_distance(king, black, rook);
    let closer: Vec<_> = guards.iter().copied().filter(|&(nk, _)| {
        rook_route_distance(nk, black, rook) < distance
    }).collect();
    if !closer.is_empty() { return result(Rule::R3, closer); }
    result(Rule::R3, guards.into_iter().filter(|&(nk, _)| rook_route_distance(nk, black, rook) == distance))
}

fn rook_route_distance(king: u8, black: u8, rook: u8) -> i32 {
    let dx = (file_of(king)-file_of(black)).abs();
    let dy = (rank_of(king)-rank_of(black)).abs();
    let blocked = dx == dy
        && (file_of(rook)-file_of(king)).abs() == (rank_of(rook)-rank_of(king)).abs()
        && (file_of(rook)-file_of(king))*(file_of(rook)-file_of(black)) < 0
        && (rank_of(rook)-rank_of(king))*(rank_of(rook)-rank_of(black)) < 0;
    king_distance(king, black)+i32::from(blocked)
}

'''
    text, count = re.subn(r'fn reduce_king_moves\(.*?(?=fn push_moves\()', lambda _: replacement,
                          text, count=1, flags=re.S)
    assert count == 1
    text = text.replace('"R3 Reach a shrink target"', '"R3 King distance"')
    path.write_text(text, encoding='utf-8')
    build_dir = SCRATCH/'wsl-tests'
    command = ['cargo', 'build', '--release', '--offline', '--bin', 'krk_daniel', '--target-dir', str(build_dir)]
    if os.name == 'nt':
        command = ['wsl', '-d', 'Ubuntu', '--cd', linux_path(variant), '--', 'sh', '-lc',
                   'cargo build --release --offline --bin krk_daniel --target-dir '+shlex.quote(linux_path(build_dir))]
    print('Building isolated rook-route-distance Rust variant.', flush=True)
    with (SCRATCH/'build.log').open('w') as log:
        subprocess.run(command, cwd=variant, stdout=log, stderr=subprocess.STDOUT, check=True)
    binary = build_dir/'release/krk_daniel'
    identity = run_binary(binary, 'build-id', capture_output=True, text=True).stdout.strip()
    digest = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        for byte in (variant/name).read_bytes().replace(b'\r\n', b'\n'):
            digest = ((digest ^ byte)*0x100000001b3) & 0xffffffffffffffff
    assert identity == f'{digest:016x}'
    graph = SCRATCH/'runtime.tsv'
    with graph.open('w', encoding='utf-8') as out:
        run_binary(binary, 'graph', stdout=out)
    with (SCRATCH/'model.pickle').open('rb') as stream:
        nodes, edges, bad, values = pickle.load(stream)
    index = {s: i for i, s in enumerate(nodes)}
    mapping, exported, roots = [], [], []
    for row in graph.open(encoding='utf-8'):
        f = row.rstrip('\n').split('\t')
        if f[0] == 'source':
            assert f[1] == identity
        elif f[0] == 'node':
            assert int(f[1]) == len(mapping)
            board = chess.Board(f[5])
            s = (board.king(True), next(iter(board.pieces(chess.ROOK, True))), board.king(False),
                 'quick_task: true' in f[6], int(re.search(r'quick_remaining: (\d+)', f[6]).group(1)),
                 'restore_cage: true' in f[6])
            i = index[s]
            assert (f[3] == '1') == bad[i]
            assert (None if f[4] == '-' else int(f[4])) == values[i]
            mapping.append(i)
            exported.append([])
            if f[2] == '1':
                roots.append(i)
        elif f[0] == 'edge':
            exported[int(f[1])].append((f[3], f[4], None if f[5] == '-' else int(f[5])))
    assert len(mapping) == len(nodes) and len(set(mapping)) == len(nodes)
    assert set(roots) == set(range(175168))
    for j, i in enumerate(mapping):
        mapped = [(w, b, None if c is None else mapping[c]) for w, b, c in exported[j]]
        assert set(mapped) == set(edges[i]) and len(mapped) == len(edges[i])
    result['runtime_confirmation'] = {'variant_source': identity,
        'platform': 'Ubuntu/WSL' if os.name == 'nt' else sys.platform,
        'executable_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
        'all_choices_replies_values_match': True}


def main():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    metric = verify_metric()
    m = old.model()
    starts, base = baseline(m)
    result = build(m, starts, base)
    result['metric'] = metric
    gc.collect()
    runtime(result)
    result['checker_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result['model_sha256'] = hashlib.sha256((ROOT/'tools/checks/review12_check.py').read_bytes()).hexdigest()
    result['helper_sha256'] = hashlib.sha256((ROOT/'tools/checks/krk_quarter_noncrossing_shrink_check.py').read_bytes()).hexdigest()
    (ROOT/'decisions/evidence/krk-quarter-rook-route-distance-results.json').write_text(
        json.dumps(result, indent=2, sort_keys=True)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
