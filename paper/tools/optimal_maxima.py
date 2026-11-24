#!/usr/bin/env python3
"""Longest optimal mate for KRK and KQK, White to move, by retrograde analysis.

Supports the paper's comparison with optimal play. Self-contained: it uses
neither the project's controllers nor a chess library. For each material it
prints the number of legal positions with White to move, how many of them are
won, and the largest number of White moves that best play by both sides needs.

Usage: python3 paper/tools/optimal_maxima.py
"""

FILE = [s % 8 for s in range(64)]
RANK = [s // 8 for s in range(64)]


def dist(a, b):
    return max(abs(FILE[a] - FILE[b]), abs(RANK[a] - RANK[b]))


NEIGHBOURS = [[t for t in range(64) if dist(s, t) == 1] for s in range(64)]
STRAIGHT = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIAGONAL = ((1, 1), (1, -1), (-1, 1), (-1, -1))


def rays(square, directions):
    result = []
    for df, dr in directions:
        ray, f, r = [], FILE[square] + df, RANK[square] + dr
        while 0 <= f < 8 and 0 <= r < 8:
            ray.append(r * 8 + f)
            f, r = f + df, r + dr
        result.append(ray)
    return result


def solve(directions):
    ray_table = [rays(s, directions) for s in range(64)]

    def attacks(piece, target, blocker):
        for ray in ray_table[piece]:
            for square in ray:
                if square == blocker:
                    break
                if square == target:
                    return True
        return False

    def index(king, piece, black):
        return (king * 64 + piece) * 64 + black

    # Black to move: None while unknown, -1 for a draw, otherwise White moves to mate.
    black_value, black_moves = {}, {}
    for king in range(64):
        for piece in range(64):
            for black in range(64):
                if len({king, piece, black}) < 3 or dist(king, black) < 2:
                    continue
                moves, draw = [], False
                for target in NEIGHBOURS[black]:
                    if dist(target, king) < 2:
                        continue
                    if target == piece:
                        draw = draw or dist(king, piece) > 1
                    elif not attacks(piece, target, king):
                        moves.append(index(king, piece, target))
                key = index(king, piece, black)
                if draw:
                    black_value[key] = -1
                elif moves:
                    black_value[key], black_moves[key] = None, moves
                else:
                    black_value[key] = 0 if attacks(piece, black, king) else -1

    white_value, white_moves = {}, {}
    for king in range(64):
        for piece in range(64):
            for black in range(64):
                if len({king, piece, black}) < 3 or dist(king, black) < 2:
                    continue
                if attacks(piece, black, king):
                    continue
                moves = [index(target, piece, black) for target in NEIGHBOURS[king]
                         if target != piece and dist(target, black) > 1]
                for ray in ray_table[piece]:
                    for square in ray:
                        if square in (king, black):
                            break
                        moves.append(index(king, square, black))
                key = index(king, piece, black)
                white_value[key], white_moves[key] = None, moves

    depth = 0
    while True:
        depth += 1
        won = [key for key, value in white_value.items() if value is None
               and any(black_value[move] == depth - 1 for move in white_moves[key])]
        for key in won:
            white_value[key] = depth
        lost = [key for key, value in black_value.items() if value is None
                and all(white_value[move] is not None for move in black_moves[key])]
        for key in lost:
            black_value[key] = depth
        if not won and not lost:
            break
    values = list(white_value.values())
    return len(values), sum(value is not None for value in values), max(v for v in values if v)


if __name__ == '__main__':
    for name, directions in (('KRK', STRAIGHT), ('KQK', STRAIGHT + DIAGONAL)):
        starts, won, longest = solve(directions)
        print(f'{name}: {starts} legal positions with White to move, {won} won, '
              f'longest optimal mate {longest} White moves')
