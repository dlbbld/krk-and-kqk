"""Select and independently replay three structurally different longest KQK games."""

# Historical driver for runtime source c8f7fee9c367a45f; it refuses other checkouts.

from historical_scope import require_checkout_source

import argparse
import ast
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
import re
import sys

import chess
import chess.pgn


def canonical(fen):
    board = chess.Board(fen)
    pieces = (board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False))
    variants = []
    for reflected in (False, True):
        for rotation in range(4):
            transformed = []
            for square in pieces:
                x, y = square % 8, square // 8
                if reflected:
                    x = 7 - x
                for _ in range(rotation):
                    x, y = 7 - y, x
                transformed.append(x + 8 * y)
            variants.append(tuple(transformed))
    return min(variants)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graph', type=Path, help='Complete graph of the recorded historical KQK source')
    args = parser.parse_args()
    require_checkout_source('c8f7fee9c367a45f', 'longest-game selection', commit='0c86e9f')
    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(root / 'tools'))
    from method_tools import artifact_identity, build_game
    identity = artifact_identity('queen')
    nodes, values, roots = {}, {}, []
    with args.graph.open() as stream:
        for row in stream:
            fields = row.rstrip('\n').split('\t')
            if fields[0] == 'source':
                assert fields[1] == identity[0]
            elif fields[0] == 'node':
                index = int(fields[1])
                assert fields[3] == '0' and fields[4] != '-'
                nodes[index] = fields[5]
                values[index] = int(fields[4])
                if fields[2] == '1':
                    roots.append(index)
    maximum = max(values[index] for index in roots)
    roots = [index for index in roots if values[index] == maximum]
    edges = defaultdict(list)
    with args.graph.open() as stream:
        for row in stream:
            fields = row.rstrip('\n').split('\t')
            if fields[0] != 'edge':
                continue
            parent = int(fields[1])
            child = None if fields[5] == '-' else int(fields[5])
            if (1 if child is None else values[child] + 1) == values[parent]:
                edges[parent].append((fields[3], fields[4], child, fields[6].split()[0]))
    reachable, todo = set(), roots.copy()
    while todo:
        index = todo.pop()
        if index in reachable:
            continue
        reachable.add(index)
        todo.extend(edge[2] for edge in edges[index] if edge[2] is not None)
    labels = sorted({edge[3] for index in reachable for edge in edges[index]})
    zeros = (0,) * len(labels)
    label_index = {label: index for index, label in enumerate(labels)}
    geometries = {index: canonical(nodes[index]) for index in reachable}
    ordered = sorted(reachable, key=lambda index: (values[index], index))

    def profile_after(profile, label):
        updated = list(profile)
        updated[label_index[label]] += 1
        return tuple(updated)

    def options(penalties):
        result = {}
        for index in ordered:
            best = {}
            for edge in edges[index]:
                continuations = {zeros: (0, None)} if edge[2] is None else result[edge[2]]
                for profile, (score, _) in continuations.items():
                    profile = profile_after(profile, edge[3])
                    score += penalties.get(geometries[index], 0)
                    candidate = (score, edge)
                    if profile not in best or candidate < best[profile]:
                        best[profile] = candidate
            result[index] = best
        return result

    available = options({})
    profiles = sorted({profile for index in roots for profile in available[index]})
    distance = lambda a, b: sum(abs(x - y) for x, y in zip(a, b))
    chosen_profiles = max(combinations(profiles, 3),
                          key=lambda triple: sum(distance(a, b) for a, b in combinations(triple, 2)))
    # Present the game that enters phase two first, followed by the two that skip it.
    chosen_profiles = sorted(chosen_profiles,
                             key=lambda profile: (-profile[label_index['K1']],
                                                  -profile[label_index['C3']], profile))
    selected, used_classes, penalties = [], set(), Counter()
    for profile in chosen_profiles:
        available = options(penalties)
        candidates = [index for index in roots
                      if profile in available[index] and geometries[index] not in used_classes]
        assert candidates
        index = min(candidates, key=lambda index: (available[index][profile][0], index))
        start = index
        line, remaining = [], profile
        while index is not None:
            edge = available[index][remaining][1]
            line.append((index, edge))
            rest = list(remaining)
            rest[label_index[edge[3]]] -= 1
            remaining = tuple(rest)
            index = edge[2]
        assert remaining == zeros and len(line) == maximum
        selected.append((start, profile, line))
        used_classes.add(geometries[start])
        penalties.update(geometries[index] for index, _ in line)

    # Reuse only the independent pure instruction functions, without running its
    # complete-graph checker or its command-line entry code.
    tree = ast.parse((root / 'tools/checks/review07_check.py').read_text())
    definitions = ast.Module(body=[node for node in tree.body if isinstance(node, ast.FunctionDef)],
                             type_ignores=[])
    independent = {'chess': chess, 'lru_cache': lru_cache, 're': re}
    exec(compile(definitions, 'independent_kqk_instructions', 'exec'), independent)
    output = root / 'decisions/evidence/kqk-longest-examples'
    output.mkdir(exist_ok=True)
    combined, report = [], []
    rule_names = {'C1': 'Build a valid cage', 'C2': 'Reach an empty edge line',
                  'C3': 'Reach a corner', 'K1': 'Bring the queen to knight distance',
                  'F1': 'Build the final cage', 'F3': 'Follow', 'F4': 'King march',
                  'T1': 'Reach the target band', 'T2': 'Reduce target-band distance',
                  'T3': 'Keep target-band distance', 'M1': 'Mate in one'}
    for number, (start, profile, line) in enumerate(selected, 1):
        tokens = []
        for _, (white, black, _, _) in line:
            tokens.append(white)
            if black != '-':
                tokens.append(black)
        game = build_game(nodes[start], tokens, 'queen')
        game.headers['Event'] = f'KQK development: longest example {number}'
        game.headers['Source'] = identity[0]
        game.headers['BinarySHA256'] = identity[1]
        game.headers['WhiteMoves'] = str(maximum)
        game.headers['Annotator'] = 'Graph maximum and independent instruction replay checked'
        board = chess.Board(nodes[start])
        king = board.king(True)
        queen = next(iter(board.pieces(chess.QUEEN, True)))
        black = board.king(False)
        phase = independent['initial'](king, queen, black)
        game_node = game
        notes = []
        for turn, (index, edge) in enumerate(line, 1):
            assert board.board_fen() == chess.Board(nodes[index]).board_fen()
            king = board.king(True)
            queen = next(iter(board.pieces(chess.QUEEN, True)))
            black = board.king(False)
            label, choices = independent['expected'](king, queen, black, phase)
            assert label == edge[3] and edge[0] in choices
            phase = choices[edge[0]]
            move = chess.Move.from_uci(edge[0])
            san = board.san(move)
            board.push(move)
            game_node = game_node.variation(0)
            game_node.comment = f'{label}: {rule_names[label]}'
            notes.append({'move': turn, 'white': san, 'rule': label,
                          'allowed_white_choices': len(choices)})
            if edge[1] != '-':
                reply = chess.Move.from_uci(edge[1])
                assert reply in board.legal_moves
                board.push(reply)
                game_node = game_node.variation(0)
        assert board.is_checkmate()
        text = game.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=True)) + '\n'
        (output / f'game-{number}.pgn').write_text(text, encoding='utf-8')
        combined.append(text)
        report.append({'game': number, 'fen': nodes[start], 'white_moves': maximum,
                       'rule_counts': dict(zip(labels, profile)), 'moves': notes,
                       'plain_movetext': game.accept(chess.pgn.StringExporter(
                           headers=False, variations=False, comments=False))})
    (output / 'three-games.pgn').write_text('\n'.join(combined), encoding='utf-8')
    summary = {'source': identity[0], 'maximum_white_moves': maximum,
               'maximum_start_positions': len(roots),
               'maximum_start_symmetry_classes': len({geometries[index] for index in roots}),
               'maximum_path_states': len(reachable),
               'rules_occurring_in_any_maximum_line': labels,
               'all_maximum_rule_count_profiles': [dict(zip(labels, profile)) for profile in profiles],
               'selection': 'Maximum pairwise L1 distance of rule-count profiles, then minimum shared '
                            'position geometry with previously selected games; distinct starting symmetry classes.',
               'games': report}
    (output / 'selection.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: value for key, value in summary.items() if key != 'games'}, indent=2))
    for game in report:
        print('Game', game['game'], game['fen'], game['rule_counts'])


if __name__ == '__main__':
    main()
