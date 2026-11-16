"""Export longest permitted core games that use Mate trap check at least once.

Reuse the pinned, completely verified graph. The constrained longest-path
recurrence includes shorter-than-unconditional-worst branches at any node.
No controller change, graph regeneration or combined PGN output.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

import chess
import krk_half_edge_push_experiment as original
import krk_half_edge_push_interior_experiment as interior
from krk_half_edge_push_integration_check import LABELS

ROOT = original.ROOT
SELF = 'tools/checks/krk_half_mate_trap_games.py'
GRAPH_HASH = '9653592ea3100e145a19ef49cbe8d1d0ae7c6410fbd8892647a01c68f9fd0b46'


def trap(edge):
    return edge[3].startswith(('EX.RCheck ', 'EX.FCheck '))


def constrained(values, edges):
    result = [None] * len(values)
    for i in sorted(range(len(values)), key=values.__getitem__):
        candidates = []
        for edge in edges[i]:
            child = edge[2]
            assert child is None or values[child] < values[i]
            tail = (0 if child is None else values[child]) if trap(edge) else (None if child is None else result[child])
            if tail is not None:
                candidates.append(1 + tail)
        if candidates:
            result[i] = max(candidates)
            assert result[i] <= values[i]
    return result


def symmetry(fen):
    board = chess.Board(fen)
    squares = (board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK))
    def transform(square, i):
        x, y = square % 8, square // 8
        if i >= 4:
            x = 7 - x
        for _ in range(i % 4):
            x, y = 7 - y, x
        return x + 8 * y
    return min(tuple(transform(square, i) for square in squares) for i in range(8))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    # A qualifying branch can be shorter than a state's unconditional maximum.
    edges = [[('', '', 1, 'ordinary'), ('', '', 2, 'EX.RCheck test')],
             [('', '', 2, 'ordinary')], [('', '', None, 'mate')]]
    assert constrained([3, 2, 1], edges) == [2, None, None]
    edges[0] = [('', '', 1, 'ordinary')]
    edges[1] = [('', '', 2, 'EX.FCheck test')]
    assert constrained([3, 2, 1], edges) == [3, 2, None]
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for name in (SELF, original.SELF, 'tools/checks/krk_half_edge_push_integration_check.py', 'tools/method_tools.py'):
        raw = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        assert raw == subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT).replace(b'\r\n', b'\n')
        hashes[name] = hashlib.sha256(raw).hexdigest()
    graph = interior.WORK / 'half.tsv'
    assert hashlib.sha256(graph.read_bytes()).hexdigest() == GRAPH_HASH
    assert graph.open().readline().strip() == 'source\t8a6b430200e3cfdc'
    roots, values, fens, memories, edges, _ = original.graph_data(graph)
    assert len(roots) == 175168 and all(v is not None for v in values)
    lengths = constrained(values, edges)
    maximum = max(lengths[i] for i in roots.values() if lengths[i] is not None)
    candidates = [fen for fen, i in roots.items() if lengths[i] == maximum]
    selected, classes = [], set()
    for fen in candidates:
        key = symmetry(fen)
        if key not in classes:
            selected.append(fen)
            classes.add(key)
        if len(selected) == 2:
            break
    assert len(selected) == 2, 'Need two different symmetry classes'
    args.output.mkdir(parents=True)
    games = []
    for number, fen in enumerate(selected, 1):
        i, need = roots[fen], True
        tokens, trace = [], []
        while True:
            def score(edge):
                child = edge[2]
                if not need or trap(edge):
                    return 1 + (0 if child is None else values[child])
                return -1 if child is None or lengths[child] is None else 1 + lengths[child]
            edge = max(edges[i], key=score)
            assert score(edge) == (lengths[i] if need else values[i])
            white, black, child, label = edge
            tokens.append(white)
            if black != '-':
                tokens.append(black)
            trace.append(dict(fen=fens[i], memory=memories[i], white=white, black=black, rule=LABELS.get(label, label)))
            need &= not trap(edge)
            if child is None:
                break
            i = child
        assert not need and (len(tokens) + 1) // 2 == maximum
        game = original.mt.build_game(fen, tokens, 'half')
        game.headers['Event'] = f'Longest KRK core game using Mate trap check — {number}'
        game.headers['Source'] = '8a6b430200e3cfdc'
        game.headers['Annotator'] = 'Retained verified graph; current rule names'
        node = game
        for item in trace:
            node = node.variations[0]
            node.comment = item['rule']
            if node.variations:
                node = node.variations[0]
        board = game.board()
        visits = Counter([(board.board_fen(), board.turn)])
        checks = []
        for ply, move in enumerate(game.mainline_moves()):
            if board.turn and 'Check with mate trap' in trace[ply // 2]['rule']:
                checks.append(dict(white_move=ply // 2 + 1, san=board.san(move), rule=trace[ply // 2]['rule']))
            assert move in board.legal_moves
            board.push(move)
            visits[board.board_fen(), board.turn] += 1
        assert board.is_checkmate() and checks and max(visits.values()) < 3
        name = f'mate-trap-longest-{number}.pgn'
        raw = (str(game) + '\n').encode('utf-8')
        (args.output / name).write_bytes(raw)
        games.append(dict(file=name, sha256_raw=hashlib.sha256(raw).hexdigest(), start=fen,
                          white_moves=maximum, mate_trap_checks=checks, final_halfmove_clock=board.halfmove_clock))
    result = dict(checker_commit=commit, dependency_sha256_lf=hashes, graph_sha256_raw=GRAPH_HASH,
                  measured_runtime_source_identity='8a6b430200e3cfdc', legal_starts=len(roots),
                  scope='Longest permitted core line containing at least one Mate trap check, over every legal start and all graph edges; not restricted to unconditional longest lines.',
                  maximum_white_moves_with_mate_trap_check=maximum,
                  starts_attaining_constrained_maximum=len(candidates),
                  selected_starts_in_distinct_symmetry_classes=True, games=games)
    (args.output / 'results.json').write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(dict(maximum=maximum, longest_start_count=len(candidates), games=games), indent=2))


if __name__ == '__main__':
    main()
