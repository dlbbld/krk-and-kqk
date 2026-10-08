"""Count distinct queen choices in every reachable, active KQK phase-three state.

Requires python-chess and the current release executable. Reads its complete
all-choice graph, checks ordinary Follow candidates independently, and reports
both geometric availability and the first-applicable-rule choice count.
"""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import chess


@lru_cache(None)
def rectangle(queen, black):
    qx, qy = queen % 8, queen // 8
    bx, by = black % 8, black // 8
    if qx == bx or qy == by:
        return 0
    xs = range(qx, 8) if bx > qx else range(qx + 1)
    ys = range(qy, 8) if by > qy else range(qy + 1)
    return sum(chess.BB_SQUARES[x + 8 * y] for x in xs for y in ys)


@lru_cache(None)
def valid_cage(king, queen, black):
    area = rectangle(queen, black)
    if not area or area & chess.BB_SQUARES[king]:
        return False
    board = chess.Board(None)
    board.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(queen, chess.Piece(chess.QUEEN, chess.WHITE))
    free = area & ~board.occupied & ~board.attacks_mask(king) & ~board.attacks_mask(queen)
    return free.bit_count() >= 2


def knight(queen, black):
    return bool(chess.BB_KNIGHT_ATTACKS[black] & chess.BB_SQUARES[queen])


def edge(square):
    return square % 8 in (0, 7) or square // 8 in (0, 7)


def same_side(old, new, black):
    return ((old % 8 > black % 8) == (new % 8 > black % 8)
            and (old // 8 > black // 8) == (new // 8 > black // 8))


def summarize(counts):
    total = sum(counts.values())
    return {"positions": total, "counts": dict(sorted(counts.items())),
            "percentages": {n: round(100 * count / total, 6)
                            for n, count in sorted(counts.items())}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    executable = args.root / 'target/release/kqk_daniel'
    source = subprocess.check_output([str(executable), 'build-id'], text=True).strip()
    sys.path.insert(0, str(args.root / 'tools'))
    from method_tools import source_digest
    assert source == source_digest(), 'Rebuild the executable for the current checkout.'
    nodes, moves, labels = {}, defaultdict(set), {}
    with tempfile.TemporaryDirectory(prefix='kqk-phase-three-') as temporary:
        graph = Path(temporary) / 'graph.tsv'
        with graph.open('w') as stream:
            subprocess.run([str(executable), 'graph'], stdout=stream, check=True)
        with graph.open() as stream:
            for row in stream:
                fields = row.rstrip('\n').split('\t')
                if fields[0] == 'source':
                    assert fields[1] == source
                elif fields[0] == 'node':
                    assert fields[3] == '0' and fields[4] != '-'
                    nodes[int(fields[1])] = (fields[5], fields[6])
                elif fields[0] == 'edge':
                    parent = int(fields[1])
                    label = fields[6].split()[0]
                    assert parent not in labels or labels[parent] == label
                    labels[parent] = label
                    moves[parent].add(fields[3])
    print('Graph loaded:', source, len(nodes), 'states.', flush=True)
    actual, raw, eligible, interior = Counter(), Counter(), Counter(), Counter()
    by_rule, raw_by_rule, example = defaultdict(Counter), defaultdict(Counter), {}
    unique_boards = {}
    active_graph_states = 0
    for index, (fen, memory) in nodes.items():
        label = labels[index]
        if label not in {'H1', 'H2', 'H3', 'H4'}:
            continue
        active_graph_states += 1
        board = chess.Board(fen)
        king = board.king(chess.WHITE)
        queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
        black = board.king(chess.BLACK)
        key = (king, queen, black)
        signature = (label, frozenset(moves[index]))
        if key in unique_boards:
            assert unique_boards[key] == signature
            continue
        unique_boards[key] = signature
        assert board.is_valid() and valid_cage(king, queen, black)
        legal = list(board.legal_moves)
        ordinary = {move.uci() for move in legal
                    if move.from_square == queen and knight(move.to_square, black)
                    and same_side(queen, move.to_square, black)
                    and valid_cage(king, move.to_square, black)}
        permitted_knight = {uci for uci in moves[index]
                            if chess.Move.from_uci(uci).from_square == queen
                            and knight(chess.Move.from_uci(uci).to_square, black)}
        if label in {'H1', 'H2', 'H3'}:
            for uci in permitted_knight:
                move = chess.Move.from_uci(uci)
                assert move in legal and move.from_square == queen
                assert knight(move.to_square, black)
                assert valid_cage(king, move.to_square, black)
            if label == 'H2':
                assert edge(queen) and knight(queen, black)
                assert len(permitted_knight) == 1
                destination = chess.Move.from_uci(next(iter(permitted_knight))).to_square
                assert not edge(destination)
                assert queen % 8 == destination % 8 or queen // 8 == destination // 8
            elif label == 'H3':
                assert permitted_knight == ordinary
        elif label == 'H4':
            assert not ordinary
        actual[len(permitted_knight)] += 1
        raw[len(ordinary)] += 1
        by_rule[label][len(permitted_knight)] += 1
        raw_by_rule[label][len(ordinary)] += 1
        if label in {'H3', 'H4'}:
            eligible[len(ordinary)] += 1
            if not edge(queen):
                interior[len(ordinary)] += 1
        example.setdefault(str((label, len(ordinary))),
                           {'fen': fen, 'ordinary_moves': sorted(ordinary),
                            'permitted_moves': sorted(moves[index])})
    assert len(unique_boards) == sum(actual.values())
    report = {'source': source, 'graph_states': len(nodes),
                      'active_phase_three_graph_states': active_graph_states,
                      'active_phase_three_distinct_positions': summarize(actual),
                      'ordinary_geometry_ignoring_H1_H2_priority': summarize(raw),
                      'after_H1_H2_do_not_apply': summarize(eligible),
                      'after_H1_H2_do_not_apply_queen_off_edge': summarize(interior),
                      'permitted_knight_choices_by_rule': dict(by_rule),
                      'ordinary_geometry_by_rule': dict(raw_by_rule),
                      'examples': example}
    print(json.dumps(report, indent=2), flush=True)


if __name__ == '__main__':
    main()
