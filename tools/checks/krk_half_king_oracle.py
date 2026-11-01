"""Longest-start diagnostic, not an adopted playing rule or a whole-domain bound.

Run in WSL after compiling the production library and the adjacent Rust driver.
The base implementation is pinned; checker and root inputs must be committed.
Graphs stay in target/, receipts and illustrative PGNs may be retained.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import heapq
import json
from pathlib import Path
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import method_tools as mt

BASE = '9033172'
SOURCE = '111d899f16384bef'
INPUT = 'decisions/evidence/krk-half-king-oracle-2026-10-31/roots.json'
CHECKERS = ('tools/checks/krk_half_king_oracle.py', 'tools/checks/krk_half_king_oracle.rs', INPUT)


def solve(nodes, actions, optimize):
    """Independent AND/OR attractor. None means no finite forced-mate value."""
    parents = defaultdict(list)
    remaining, longest = {}, Counter()
    count = [len(row) for row in actions]
    state_max = Counter()
    heap = []
    for p, row in enumerate(actions):
        for a, action in enumerate(row):
            nk, nr, bad, label, replies = action
            key = p, a
            if bad:
                continue
            children = [child for _, child in replies if child is not None]
            remaining[key] = len(children)
            for child in children:
                parents[child].append(key)
            if not children:
                heapq.heappush(heap, (1, p, a))
    values = {}
    while heap:
        v, p, a = heapq.heappop(heap)
        if p in values:
            continue
        count[p] -= 1
        state_max[p] = max(state_max[p], v)
        if not (optimize and nodes[p][3]) and count[p]:
            continue
        values[p] = state_max[p]
        for key in parents[p]:
            remaining[key] -= 1
            longest[key] = max(longest[key], values[p])
            if not remaining[key]:
                heapq.heappush(heap, (longest[key] + 1, *key))
    return values


def negative_controls():
    # MIN can escape a cycle; MAX cannot disregard a permitted cyclic choice.
    nodes = [(0, 0, 0, True)]
    actions = [[(0, 0, False, '', [(None, None)]), (0, 0, False, '', [(0, 0)])]]
    assert solve(nodes, actions, True) == {0: 1}
    assert solve(nodes, actions, False) == {}
    assert solve(nodes, [[(0, 0, True, '', [(None, None)])]], True) == {}
    # Every Black reply must win; a terminal reply cannot hide a cyclic reply.
    assert solve(nodes, [[(0, 0, False, '', [(None, None), (0, 0)])]], True) == {}


def load(path, optimize):
    nodes, actions, roots = [], [], []
    with path.open() as stream:
        assert stream.readline().strip() == 'source\t' + SOURCE
        assert stream.readline().strip() == 'mode\t' + ('king' if optimize else 'baseline')
        for line in stream:
            row = line.rstrip('\n').split('\t')
            if row[0] == 'root':
                roots.append(int(row[1]))
            elif row[0] == 'node':
                _, i, k, r, b, approach, value, memory = row
                assert int(i) == len(nodes)
                nodes.append((int(k), int(r), int(b), approach == '1', None if value == '-' else int(value), memory))
                actions.append([])
            elif row[0] == 'action':
                _, p, a, nk, nr, bad, label = row
                assert int(a) == len(actions[int(p)])
                actions[int(p)].append((int(nk), int(nr), bad == '1', label, []))
            else:
                assert row[0] == 'reply'
                _, p, a, nb, child = row
                actions[int(p)][int(a)][4].append((None if nb == '-' else int(nb), None if child == '-' else int(child)))
    return nodes, actions, roots


def board_for(k, r, b):
    board = chess.Board(None)
    for square, kind, color in ((k, chess.KING, chess.WHITE), (r, chess.ROOK, chess.WHITE), (b, chess.KING, chess.BLACK)):
        board.set_piece_at(square, chess.Piece(kind, color))
    return board


def cage(k, r, b, rank):
    coordinate = chess.square_rank if rank else chess.square_file
    return (coordinate(k) - coordinate(r)) * (coordinate(b) - coordinate(r)) < 0


def verify(nodes, actions, roots, optimize):
    edge_count = 0
    for p, (k, r, b, approach, reported, memory) in enumerate(nodes):
        board = board_for(k, r, b)
        assert board.is_valid()
        row = actions[p]
        assert approach == (bool(row) and all(a[3].startswith(('2.R5 ', '2.F5 ')) for a in row))
        if optimize and approach:
            rank = row[0][3].startswith('2.R')
            expected = {(m.to_square, r) for m in board.legal_moves if m.from_square == k
                        and cage(m.to_square, r, b, rank)
                        and (chess.square_distance(r, b) > 1 or chess.square_distance(r, m.to_square) == 1)}
            assert {(a[0], a[1]) for a in row} == expected
            assert len(expected) == len(row)
        for nk, nr, bad, label, replies in row:
            move = chess.Move(k, nk) if nk != k else chess.Move(r, nr)
            assert (nk != k) != (nr != r)
            assert move in board.legal_moves
            after = board.copy(stack=False)
            after.push(move)
            legal = list(after.legal_moves)
            assert len(replies) == max(1, len(legal))
            assert {nb for nb, _ in replies} == ({m.to_square for m in legal} if legal else {None})
            actual_bad = not legal and not after.is_checkmate()
            for nb, child in replies:
                edge_count += 1
                if nb is None:
                    assert child is None
                    continue
                reply = chess.Move(b, nb)
                captured = after.is_capture(reply)
                actual_bad |= captured
                if captured:
                    assert child is None
                else:
                    assert child is not None and nodes[child][:3] == (nk, nr, nb)
            assert bad == actual_bad
    values = solve(nodes, actions, optimize)
    assert all(values.get(i) == row[4] for i, row in enumerate(nodes))
    assert all(i in values for i in roots)
    return values, dict(states=len(nodes), actions=sum(map(len, actions)), reply_edges=edge_count,
                        finite_value_states=len(values), approach_states=sum(n[3] for n in nodes))


def action_value(action, values):
    if action[2] or any(child is not None and child not in values for _, child in action[4]):
        return float('inf')
    return 1 + max((values[child] for _, child in action[4] if child is not None), default=0)


def game(nodes, actions, values, root, optimize):
    k, r, b = nodes[root][:3]
    board = board_for(k, r, b)
    result = chess.pgn.Game()
    result.setup(board)
    result.headers['Event'] = 'Experimental king oracle' if optimize else 'Adopted half-board baseline'
    result.headers['Result'] = '1-0'
    cursor, p = result, root
    rules = Counter()
    visits = Counter([board._transposition_key()])
    while True:
        k, r, b, approach = nodes[p][:4]
        ranked = [(action_value(a, values), i, a) for i, a in enumerate(actions[p])]
        v, _, action = (min if optimize and approach else max)(ranked, key=lambda t: (t[0], -t[1]))
        assert v == values[p]
        nk, nr, _, label, replies = action
        move = chess.Move(k, nk) if nk != k else chess.Move(r, nr)
        assert move in board.legal_moves
        board.push(move)
        cursor = cursor.add_variation(move)
        cursor.comment = ('EXPERIMENTAL solver-selected king move; ' if optimize and approach else '') + label
        rules[label.split()[0]] += 1
        visits[board._transposition_key()] += 1
        assert visits[board._transposition_key()] < 3
        assert not board.can_claim_fifty_moves()
        if board.is_checkmate():
            break
        nb, child = max(replies, key=lambda pair: values.get(pair[1], -1))
        assert child is not None and values[child] == values[p] - 1
        reply = chess.Move(b, nb)
        assert reply in board.legal_moves
        board.push(reply)
        cursor = cursor.add_variation(reply)
        visits[board._transposition_key()] += 1
        assert visits[board._transposition_key()] < 3
        assert not board.can_claim_fifty_moves()
        p = child
    assert sum(rules.values()) == values[root]
    return result, dict(rules)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--reuse', action='store_true')
    args = parser.parse_args()
    negative_controls()
    base = subprocess.check_output(['git', 'rev-parse', BASE], cwd=ROOT, text=True).strip()
    checker_commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    for name in mt.SOURCE_FILES:
        assert (ROOT/name).read_bytes().replace(b'\r\n', b'\n') == subprocess.check_output(['git', 'show', base+':'+name], cwd=ROOT).replace(b'\r\n', b'\n')
    assert mt.source_digest() == SOURCE
    hashes = {}
    for name in CHECKERS:
        data = (ROOT/name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', checker_commit+':'+name], cwd=ROOT).replace(b'\r\n', b'\n')
        hashes[name] = hashlib.sha256(data).hexdigest()
    roots_fen = json.loads((ROOT/INPUT).read_text())['fens']
    triples = []
    for fen in roots_fen:
        board = mt.position(fen, 'half')
        triples.append((board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK)))
    assert len(triples) == len(set(triples)) == 60
    text = ''.join('%d %d %d\n' % row for row in triples)
    work = ROOT/'target/krk-half-king-oracle'
    work.mkdir(exist_ok=True)
    all_data, results = {}, {}
    for mode in ('baseline', 'king'):
        graph = work/(mode+'.tsv')
        if not args.reuse:
            with graph.open('w') as out:
                subprocess.run([str(args.binary.resolve()), mode], input=text, text=True, stdout=out, check=True)
        print(mode+': independently replaying graph and recomputing values', flush=True)
        nodes, actions, roots = load(graph, mode == 'king')
        assert [nodes[i][:3] for i in roots] == triples
        values, summary = verify(nodes, actions, roots, mode == 'king')
        lengths = [values[i] for i in roots]
        if mode == 'baseline':
            assert lengths == [47]*60
        summary.update(maximum_white_moves=max(lengths), mean_over_selected_starts=sum(lengths)/60,
                       length_distribution=dict(sorted(Counter(lengths).items())), graph_sha256=hashlib.sha256(graph.read_bytes()).hexdigest())
        results[mode] = summary
        all_data[mode] = nodes, actions, roots, values
        print(mode+': '+json.dumps(summary), flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    comparisons = []
    for index, fen in enumerate(roots_fen):
        lengths = {m:d[3][d[2][index]] for m,d in all_data.items()}
        assert lengths['king'] <= lengths['baseline']
        comparisons.append(dict(fen=fen, **lengths, saving=lengths['baseline']-lengths['king']))
    selected = sorted(range(60), key=lambda i: (-comparisons[i]['saving'], roots_fen[i]))[:3]
    games = []
    for i in selected:
        pair = {}
        for mode, (nodes, actions, roots, values) in all_data.items():
            example, counts = game(nodes, actions, values, roots[i], mode == 'king')
            games.append(str(example))
            pair[mode] = counts
        comparisons[i]['example_move_counts'] = pair
    pgn = args.output.with_suffix('.pgn')
    pgn.write_text('\n\n'.join(games)+'\n')
    receipt = dict(base_commit=base, runtime_source=SOURCE, checker_commit=checker_commit,
                   checker_hashes_lf=hashes, validation='Ubuntu/WSL; python-chess replay and independent AND/OR values',
                   scope='60 retained worst-case starts only; optimize at 2.R5/2.F5; all other White choices and every Black reply adversarial',
                   method_changed=False, negative_controls_passed=True, results=results, comparisons=comparisons,
                   examples=pgn.name, examples_sha256=hashlib.sha256(pgn.read_bytes()).hexdigest())
    args.output.write_text(json.dumps(receipt, indent=2)+'\n')
    print('Wrote '+str(args.output), flush=True)


if __name__ == '__main__':
    main()
