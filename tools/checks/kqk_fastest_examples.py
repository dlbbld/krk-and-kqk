"""Find minimum-length KQK method games, with optimal and cooperative defence."""

# Historical driver for runtime source c8f7fee9c367a45f; it refuses other checkouts.

from historical_scope import require_checkout_source

import argparse
import ast
from collections import defaultdict
from functools import lru_cache
import json
from pathlib import Path
import re
import sys

import chess
import chess.pgn


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graph', type=Path, help='Complete graph of the recorded historical KQK source')
    args = parser.parse_args()
    require_checkout_source('c8f7fee9c367a45f', 'fastest-game selection', commit='de7b3fa')
    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(root / 'tools'))
    from method_tools import artifact_identity, build_game
    identity = artifact_identity('queen')
    fens = [game['fen'] for game in json.loads(
        (root / 'decisions/evidence/kqk-longest-examples/selection.json').read_text())['games']]
    nodes, values, starts, phases = {}, {}, {}, {}
    edges = defaultdict(lambda: defaultdict(list))
    labels = {}
    with args.graph.open() as stream:
        for row in stream:
            fields = row.rstrip('\n').split('\t')
            if fields[0] == 'source':
                assert fields[1] == identity[0]
            elif fields[0] == 'node':
                index = int(fields[1])
                assert fields[3] == '0' and fields[4] != '-'
                nodes[index], values[index] = fields[5], int(fields[4])
                phases[index] = re.search(r'phase: (\w+)', fields[6]).group(1)
                if fields[2] == '1' and fields[5] in fens:
                    starts[fields[5]] = index
            elif fields[0] == 'edge':
                parent = int(fields[1])
                child = None if fields[5] == '-' else int(fields[5])
                edges[parent][fields[3]].append((fields[4], child))
                label = fields[6].split()[0]
                assert parent not in labels or labels[parent] == label
                labels[parent] = label
    assert set(starts) == set(fens)
    reachable, todo = set(), list(starts.values())
    while todo:
        index = todo.pop()
        if index in reachable:
            continue
        reachable.add(index)
        todo.extend(child for replies in edges[index].values() for _, child in replies
                    if child is not None)
    print('Reachable states from the three starts:', len(reachable), flush=True)
    forced, cooperative = {}, {}
    for index in sorted(reachable, key=lambda index: (values[index], index)):
        forced_scores, cooperative_scores = [], []
        for replies in edges[index].values():
            for _, child in replies:
                assert child is None or values[child] < values[index]
            forced_scores.append(max(1 if child is None else forced[child] + 1
                                     for _, child in replies))
            cooperative_scores.append(min(1 if child is None else cooperative[child] + 1
                                          for _, child in replies))
        forced[index] = min(forced_scores)
        cooperative[index] = min(cooperative_scores)
        assert 1 <= cooperative[index] <= forced[index] <= values[index]

    tree = ast.parse((root / 'tools/checks/review07_check.py').read_text())
    definitions = ast.Module(body=[node for node in tree.body if isinstance(node, ast.FunctionDef)],
                             type_ignores=[])
    independent = {'chess': chess, 'lru_cache': lru_cache, 're': re}
    exec(compile(definitions, 'independent_kqk_instructions', 'exec'), independent)
    for index in reachable:
        board = chess.Board(nodes[index])
        label, choices = independent['expected'](
            board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
            board.king(False), phases[index])
        assert label == labels[index] and set(choices) == set(edges[index])
        for white, replies in edges[index].items():
            after = board.copy(stack=False)
            move = chess.Move.from_uci(white)
            assert move in after.legal_moves
            after.push(move)
            legal_replies = {move.uci() for move in after.legal_moves}
            assert {black for black, _ in replies} == (legal_replies or {'-'})
            assert len(replies) == (len(legal_replies) or 1)
            for black, child in replies:
                if child is None:
                    assert black == '-' and after.is_checkmate()
                else:
                    assert phases[child] == choices[white]
                    successor = after.copy(stack=False)
                    successor.push(chess.Move.from_uci(black))
                    assert successor.board_fen() == chess.Board(nodes[child]).board_fen()
    print('All reachable instruction choices, Black replies and next phases agree independently.', flush=True)
    output = root / 'decisions/evidence/kqk-fastest-examples'
    output.mkdir(exist_ok=True)
    report = []
    for mode, evaluation in [('best-defence', forced), ('cooperative', cooperative)]:
        combined = []
        for number, fen in enumerate(fens, 1):
            index = starts[fen]
            tokens, line = [], []
            while index is not None:
                scored = []
                for white, replies in edges[index].items():
                    score = (max if mode == 'best-defence' else min)(
                        1 if child is None else evaluation[child] + 1 for _, child in replies)
                    scored.append((score, white, replies))
                score, white, replies = min(scored, key=lambda option: (option[0], option[1]))
                assert score == evaluation[index]
                black, child = (max if mode == 'best-defence' else min)(
                    replies, key=lambda reply: (
                        1 if reply[1] is None else evaluation[reply[1]] + 1, reply[0]))
                assert (1 if child is None else evaluation[child] + 1) == score
                line.append((index, white, black))
                tokens.append(white)
                if black != '-':
                    tokens.append(black)
                index = child
            game = build_game(fen, tokens, 'queen')
            assert len(line) == evaluation[starts[fen]]
            game.headers['Event'] = f'KQK development: fastest example {number}, {mode}'
            game.headers['Source'], game.headers['BinarySHA256'] = identity
            game.headers['WhiteMoves'] = str(len(line))
            game.headers['Black'] = ('Longest resistance to fastest permitted White play'
                                     if mode == 'best-defence' else 'Shortest permitted reply line')
            board = chess.Board(fen)
            phase = independent['initial'](board.king(True), next(iter(board.pieces(chess.QUEEN, True))),
                                           board.king(False))
            game_node, notes = game, []
            for index, white, black in line:
                assert board.board_fen() == chess.Board(nodes[index]).board_fen()
                label, choices = independent['expected'](
                    board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False), phase)
                assert label == labels[index] and white in choices
                phase = choices[white]
                move = chess.Move.from_uci(white)
                notes.append({'white_move': board.fullmove_number, 'san': board.san(move),
                              'rule': label, 'remaining_white_moves': evaluation[index]})
                board.push(move)
                game_node = game_node.variation(0)
                game_node.comment = f'{label}; mate in {evaluation[index]} White moves under {mode} play'
                if black != '-':
                    reply = chess.Move.from_uci(black)
                    assert reply in board.legal_moves
                    board.push(reply)
                    game_node = game_node.variation(0)
            assert board.is_checkmate()
            text = game.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=True)) + '\n'
            (output / f'{mode}-{number}.pgn').write_text(text, encoding='utf-8')
            combined.append(text)
            report.append({'position': number, 'mode': mode, 'fen': fen, 'white_moves': len(line),
                           'plain_movetext': game.accept(chess.pgn.StringExporter(
                               headers=False, variations=False, comments=False)), 'moves': notes})
        (output / f'{mode}-three-games.pgn').write_text('\n'.join(combined), encoding='utf-8')
    summary = {'source': identity[0], 'reachable_states_checked': len(reachable),
               'recurrence_best_defence': 'min over allowed White moves of max over legal Black replies of 1 + successor value; terminal mate = 1',
               'recurrence_cooperative': 'min over allowed White moves and legal Black replies of 1 + successor value; terminal mate = 1',
               'games': report}
    (output / 'measurement.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    for game in report:
        print('POSITION', game['position'], game['mode'], game['white_moves'], 'White moves')
        print(game['plain_movetext'])


if __name__ == '__main__':
    main()
