"""Independent move-set check for the FR2/FR7 close-wait experiments."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

import chess


def alignment(path, fallback=False, crossing_area=False, priority=False):
    nodes, actual = {}, defaultdict(set)
    with path.open(encoding='utf-8') as stream:
        for raw in stream:
            f = raw.rstrip('\n').split('\t')
            if f[0] == 'node':
                nodes[int(f[1])] = f[5]
            elif f[0] == 'edge' and f[6].split()[0] in ('FR2', 'FF2', 'FR7', 'FF7'):
                actual[int(f[1]), f[6].split()[0]].add(f[3])
    counts = Counter()
    for (index, rule), moves in actual.items():
        board = chess.Board(nodes[index])
        king, black = board.king(True), board.king(False)
        queen = next(iter(board.pieces(chess.QUEEN, True)))
        rank_play = rule.startswith('FR')

        def raw_frame(square):
            x, y = chess.square_file(square), chess.square_rank(square)
            return (x, y) if rank_play else (y, x)

        flip = raw_frame(king)[1] > raw_frame(queen)[1]

        def frame(square):
            x, y = raw_frame(square)
            return x, 7 - y if flip else y

        qx, qy = frame(queen)
        bx, by = frame(black)
        assert frame(king)[1] < qy < by
        crossing = rule.endswith('2') and not priority
        if crossing:
            assert qy + 1 < by and max(abs(qx - bx), abs(qy + 1 - by)) == 1
        eligible = []
        for move in board.legal_moves:
            if move.from_square != queen or board.gives_check(move):
                continue
            x, y = frame(move.to_square)
            if y != qy:
                continue
            width = 8 - x if x < bx else x + 1
            if width * (8 - y) == 6:
                continue
            side = (qx - bx) * (x - bx)
            if crossing:
                if side >= 0 or sorted((abs(x - bx), abs(y - by))) != [1, 2]:
                    continue
            elif not crossing_area and side <= 0:
                continue
            eligible.append(move)
        if not crossing and eligible:
            def size(move):
                x, y = frame(move.to_square)
                width = 8 - x if x < bx else x + 1
                return width * (8 - y) if crossing_area else abs(x - bx)

            minimum = min(map(size, eligible))
            eligible = [m for m in eligible if size(m) == minimum]
        if priority and rule.endswith('2'):
            width = 8 - qx if qx < bx else qx + 1
            current_area = width * (8 - qy)
            eligible = [m for m in eligible if size(m) < current_area]
        if eligible:
            counts[rule + ' primary source states'] += 1
        elif fallback:
            far = 7 if bx <= 3 else 0
            target = far
            if not crossing and qx == far:
                target = 1 if far == 0 else 6
            eligible = [m for m in board.legal_moves if m.from_square == queen
                        and frame(m.to_square) == (target, qy)]
            counts[rule + ' fallback source states'] += 1
        expected = {move.uci() for move in eligible}
        assert expected == moves, (nodes[index], rule, expected, moves)
        for move in eligible:
            assert not board.gives_check(move), (rule, nodes[index], move)
            x, y = frame(move.to_square)
            width = 8 - x if x < bx else x + 1
            assert width * (8 - y) != 6, (rule, nodes[index], move)
        if crossing and qx not in (0, 7):
            counts[rule + ' queen not at edge source states'] += 1
    return {
        'changed_rule_source_states_checked': len(actual), 'move_set_mismatches': 0,
        'all_checked_moves_nonchecking_and_not_six_square_boxes': True,
        'counts': dict(sorted(counts.items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graph', type=Path)
    parser.add_argument('--fallback', action='store_true')
    parser.add_argument('--crossing-area', action='store_true')
    parser.add_argument('--priority', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.priority:
        assert args.crossing_area and not args.fallback
    result = alignment(args.graph, args.fallback, args.crossing_area, args.priority)
    result['checker_sha256_lf'] = hashlib.sha256(
        Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    result['graph_sha256'] = hashlib.sha256(args.graph.read_bytes()).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
