"""Reachability of Kb3/Re4 v Ka5 and its safe-rook rank-play family.

Read-only analysis of retained baseline/refined graphs; no new playing rule.
Existential reachability is not an empirical or random-play frequency.
"""
import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import subprocess

import chess
import chess.pgn
import krk_half_edge_push_experiment as original
import krk_half_edge_push_interior_experiment as interior

ROOT = original.ROOT
SELF = 'tools/checks/krk_half_edge_knight_reachability.py'
EXACT = '8/8/8/k7/4R3/1K6/8/8 w - - 0 1'


def raw_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def board_shape(board):
    k, b = board.king(chess.WHITE), board.king(chess.BLACK)
    r = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    return (abs(k // 8 - b // 8) == 2 and 2 * (r // 8) == k // 8 + b // 8
            and ((k % 8 == 1 and b % 8 == 0) or (k % 8 == 6 and b % 8 == 7))
            and chess.square_distance(r, b) > 1)


def pgn(fen, path, event):
    game = chess.pgn.Game()
    board = chess.Board(fen)
    game.setup(board)
    game.headers['Event'] = event
    game.headers['Result'] = '*'
    node = game
    for white, black, _, label in path:
        for token in (white, black):
            assert token != '-'
            move = chess.Move.from_uci(token)
            assert move in board.legal_moves
            board.push(move)
            node = node.add_variation(move)
            if token == white:
                node.comment = label
    return str(game) + '\n', board


def analyse(graph, expected_hash, source, output):
    assert raw_hash(graph) == expected_hash
    assert graph.open().readline().strip() == 'source\t' + source
    roots, values, fens, memories, edges, _ = original.graph_data(graph)
    assert len(roots) == 175168 and all(v is not None for v in values)
    targets = set()
    for i, fen in enumerate(fens):
        if not any(e[3] == '2.R6 Wait' for e in edges[i]):
            continue
        board = chess.Board(fen)
        if board_shape(board):
            targets.add(i)
            rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
            black = board.king(chess.BLACK)
            checking = chess.Move(rook, chess.square(rook % 8, black // 8))
            assert checking in board.legal_moves
            board.push(checking)
            assert board.is_check()
            replies = list(board.legal_moves)
            assert replies or board.is_checkmate()
            for reply in replies:
                assert (reply.to_square // 8 - black // 8) == (1 if black // 8 > rook // 8 else -1)
    exact = {i for i in targets if fens[i] == EXACT}
    assert exact
    parents = [[] for _ in values]
    distance = [-1] * len(values)
    previous = [None] * len(values)
    for i in roots.values():
        distance[i] = 0
    for i in sorted(range(len(values)), key=values.__getitem__, reverse=True):
        assert distance[i] >= 0
        for e in edges[i]:
            child = e[2]
            if child is not None:
                assert values[child] < values[i]
                parents[child].append((i, e))
                if distance[i] + 1 > distance[child]:
                    distance[child], previous[child] = distance[i] + 1, (i, e)
    reached = set(targets)
    queue = deque(targets)
    while queue:
        child = queue.popleft()
        for parent, _ in parents[child]:
            if parent not in reached:
                reached.add(parent)
                queue.append(parent)
    incoming = {i for i in targets if parents[i]}
    # Require at least one played White move and Black reply, not zero-ply
    # presence at a root, even though every legal board is a graph root.
    positive_roots = sum(any(e[2] in reached for e in edges[i]) for i in roots.values())
    incoming_rules = Counter(e[3] for i in targets for _, e in parents[i])
    def witness(targets, name):
        end = max(targets, key=distance.__getitem__)
        cursor = end
        path = []
        while previous[cursor] is not None:
            parent, e = previous[cursor]
            path.append(e)
            cursor = parent
        text, board = pgn(fens[cursor], list(reversed(path)), name)
        assert board.board_fen() == chess.Board(fens[end]).board_fen()
        (output / (name + '.pgn')).write_text(text)
        return dict(white_moves_before_shape=distance[end], start=fens[cursor], end=fens[end])
    # Also locate a short compliant route from Daniel's original 47-move start.
    start = roots[original.START]
    seen = {start: None}
    queue = deque([start])
    found = None
    while queue:
        parent = queue.popleft()
        if parent in targets:
            found = parent
            break
        for e in edges[parent]:
            child = e[2]
            if child is not None and child not in seen:
                seen[child] = (parent, e)
                queue.append(child)
    shortest = None
    if found is not None:
        path, cursor = [], found
        while seen[cursor] is not None:
            parent, e = seen[cursor]
            path.append(e)
            cursor = parent
        text, board = pgn(original.START, list(reversed(path)), 'user-start-to-family')
        (output / 'user-start-to-family.pgn').write_text(text)
        shortest = dict(white_moves_before_shape=len(path), fen=fens[found])
    return dict(runtime_source_identity=source, graph_sha256_raw=expected_hash,
                graph_states=len(values), family_white_states=len(targets),
                family_distinct_boards=len({fens[i] for i in targets}),
                family_states_with_incoming_edges=len(incoming),
                family_incoming_reply_edges=sum(len(parents[i]) for i in targets),
                family_incoming_rules=dict(incoming_rules),
                legal_starts_with_a_permitted_positive_length_route_to_family=positive_roots,
                exact_incoming_reply_edges=sum(len(parents[i]) for i in exact),
                exact_longest_prefix=witness(exact, 'exact-longest-prefix'),
                family_longest_prefix=witness(targets, 'family-longest-prefix'),
                original_user_start_shortest_route=shortest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for name in (SELF, original.SELF):
        raw = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        assert raw == subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT).replace(b'\r\n', b'\n')
        hashes[name] = hashlib.sha256(raw).hexdigest()
    args.output.mkdir(parents=True)
    old = json.loads((ROOT / 'decisions/evidence/krk-half-edge-push-2026-11-01/primary/results.json').read_text())['variants']['baseline']
    new = json.loads((ROOT / 'decisions/evidence/krk-half-edge-push-2026-11-01/interior/results.json').read_text())
    result = dict(checker_commit=commit, checker_sha256_lf=hashes,
                  scope='Core rank play; supplied exact board and rank reflections with Black on a/h, our king on b/g, two ranks apart, rook between and not attacked. Reachability is existential, not play frequency.', methods={})
    for name, work, receipt in [('baseline', original.WORK / 'baseline', old), ('refined', interior.WORK, new)]:
        output = args.output / name
        output.mkdir()
        result['methods'][name] = analyse(work / 'half.tsv', receipt['methods']['half']['graph_sha256_raw'], receipt['runtime_source_identity'], output)
        print(name, json.dumps(result['methods'][name], indent=2), flush=True)
    (args.output / 'results.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
