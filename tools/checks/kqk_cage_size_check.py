"""Check interior-size validity independently, using python-chess attacks.

Run: python tools/checks/kqk_cage_size_check.py
This enumerates safe cage placements, including legal checking positions after
a White move. It compares the new geometric definition with the previous
requirement of at least two squares not attacked by White.
"""

from collections import Counter

import chess


placements = 0
sizes = Counter()
for queen in range(64):
    qx, qy = queen % 8, queen // 8
    for black in range(64):
        bx, by = black % 8, black // 8
        if bx == qx or by == qy:
            continue
        files = range(qx) if bx < qx else range(qx + 1, 8)
        ranks = range(qy) if by < qy else range(qy + 1, 8)
        interior = {x + 8 * y for x in files for y in ranks}
        rectangle = (interior | {qx + 8 * y for y in ranks}
                     | {x + 8 * qy for x in files} | {queen})
        assert black in interior
        for king in range(64):
            if king in rectangle or chess.square_distance(king, black) <= 1:
                continue
            if chess.square_distance(queen, black) == 1 and chess.square_distance(queen, king) != 1:
                continue
            white = chess.Board(None)
            white.set_piece_at(king, chess.Piece(chess.KING, True))
            white.set_piece_at(queen, chess.Piece(chess.QUEEN, True))
            unattacked = interior - set(white.attacks(queen)) - set(white.attacks(king))
            assert (len(interior) > 2) == (len(unattacked) >= 2), (king, queen, black)
            placements += 1
            sizes[len(interior)] += 1

assert placements == 80980
assert sizes[1] == 20 and sizes[2] == 504
print(f'{placements:,} safe cage placements: zero validity disagreements.')
print(f'Invalid: {sizes[1]} cages of size one; {sizes[2]} cages of size two.')
