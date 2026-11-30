"""Check the Knight Follow book's restart claim on an exported article graph.

Run: python review-process/review/knight_follow_restart_review.py graph.tsv
The graph must be from the reviewed runtime. The ordinary move labels and
Black-reply sets are checked separately by the project document-model replay.
"""
from collections import defaultdict
from functools import cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools' / 'checks'))
import kqk_knight_document_model as model


def main(graph):
    board_ids = {}
    state_boards = []
    allowed = defaultdict(set)
    latest_phase = defaultdict(int)
    label = cache(lambda n: model.legacy('kqk-knight-follow', n))
    with graph.open(encoding='utf-8') as stream:
        assert next(stream).strip() == 'source\t893b5879864c4c90'
        assert next(stream).strip() == 'method\tKQK knight follow method'
        for line in stream:
            row = line.rstrip().split('\t')
            if row[0] == 'node':
                assert int(row[1]) == len(state_boards)
                placement = row[5].split()[0]
                board = board_ids.setdefault(placement, len(board_ids))
                state_boards.append(board)
            elif row[0] == 'edge':
                assert int(row[1]) == len(state_boards) - 1
                rule = row[6].split()[0]
                allowed[board].add((row[3], label(rule)))
                latest_phase[board] = max(latest_phase[board], int(rule[0]))

    # Merge all ordinary memories at each placement. This allows at least
    # as many paths as following the guide and occasionally restarting.
    children = defaultdict(set)
    with graph.open(encoding='utf-8') as stream:
        for line in stream:
            row = line.rstrip().split('\t')
            if row[0] == 'edge' and row[5] != '-':
                children[state_boards[int(row[1])]].add(state_boards[int(row[5])])

    for placement, board in board_ids.items():
        pieces = model.squares(placement + ' w - - 0 1')
        for phase in range(latest_phase[board] + 1):
            first = model.enter(model.PHASES[phase:], *pieces)
            rule, moves, _ = model.decide(first, *pieces)
            assert moves and all((move, rule) in allowed[board] for move in moves), (
                placement, phase, rule, moves)

    @cache
    def longest(board):
        # All terminal choices are verified mates. A directed cycle here
        # would prevent this recursion from producing a finite bound.
        return 1 + max((longest(child) for child in children[board]), default=0)

    assert len(board_ids) == 144508
    bound = max(map(longest, board_ids.values()))
    assert bound == 31
    print(f'{len(board_ids)} placements; every restart choice covered; maximum {bound} White moves')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
