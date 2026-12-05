"""Literal move selector for the supplied KRK half-board instructions."""

import argparse
import ast
from dataclasses import dataclass
import json

import chess


def start_memory(board):
    return ("phase", 0)


def after_reply(board, token):
    if token[0] == "trap-check":
        rule = token[1]
        direction = rule[2]
        wk, rook, bk = piece_squares(board)
        axis = 1 if direction == "R" else 0
        if cage_depth(wk, rook, bk, axis) is not None:
            return ("rule", f"2.{direction}1")
        return ("step", rule, 1)
    return token


def piece_squares(board):
    return (board.king(chess.WHITE),
            board.pieces(chess.ROOK, chess.WHITE).pop(),
            board.king(chess.BLACK))


def coord(square, axis):
    return chess.square_rank(square) if axis == 1 else chess.square_file(square)


def adjacent(first, second):
    return chess.square_distance(first, second) == 1


def cage_depth(wk, rook, bk, axis):
    white, line, black = (coord(square, axis) for square in (wk, rook, bk))
    if white < line < black:
        return 8 - line
    if black < line < white:
        return line + 1
    return None


def opposition(wk, bk):
    return ((abs(chess.square_rank(wk) - chess.square_rank(bk)),
             abs(chess.square_file(wk) - chess.square_file(bk)))
            in {(0, 2), (2, 0)})


def is_edge(square):
    return any(coord(square, axis) in (0, 7) for axis in (0, 1))


def is_corner(square):
    return all(coord(square, axis) in (0, 7) for axis in (0, 1))


def far_edge(black):
    return 7 if black < 4 else 0


def gap(rule, reason):
    return {"gap": rule, "reason": reason}


def entries(moves, rule, token, *, step=None, one_move=False, expect="reply"):
    return [
        {"move": move.uci(), "rule": rule, "step": step, "one_move": one_move,
         "expect": expect, "token": token}
        for move in moves
    ]


@dataclass(frozen=True)
class Position:
    wk: int
    rook: int
    bk: int
    rook_moves: tuple
    king_moves: tuple

    def rook_to(self, axis, target):
        return [move for move in self.rook_moves
                if coord(move.to_square, axis) == target
                and coord(self.rook, axis) != target]

    def depth(self, axis):
        return cage_depth(self.wk, self.rook, self.bk, axis)

    def smallest(self, axis, *, guard_counts=False, smaller_than=None):
        by_depth = {}
        for move in self.rook_moves:
            square = move.to_square
            if adjacent(self.bk, square) and not (guard_counts and adjacent(self.wk, square)):
                continue
            depth = cage_depth(self.wk, square, self.bk, axis)
            if depth is not None and (smaller_than is None or depth < smaller_than):
                by_depth.setdefault(depth, []).append(move)
        return by_depth[min(by_depth)] if by_depth else []

    def waiting(self, axis):
        here = coord(self.rook, axis)
        target = far_edge(coord(self.bk, axis))
        if here == target:
            target = 1 if target == 0 else 6
        return self.rook_to(axis, target)


def manoeuvre(pos, rule, step):
    if rule in ("0.1", "0.2"):
        travel = 1 if rule == "0.1" else 0
        across = 1 - travel
        if step == 1:
            edge = coord(pos.wk, across)
            if edge not in (0, 7):
                return gap(rule, "No preparation line is specified for these kings.")
            moves = pos.rook_to(across, 2 if edge == 0 else 5)
        elif step == 2:
            here = coord(pos.rook, travel)
            black = coord(pos.bk, travel)
            farther = [target for target in (here - 1, here + 1)
                       if abs(target - black) > abs(here - black)]
            targets = [target for target in farther if target in range(8)]
            if not targets:
                targets = [2 * here - target for target in farther]
            moves = [move for target in targets for move in pos.rook_to(travel, target)]
        else:
            moves = pos.rook_to(travel, coord(pos.bk, travel))
        final = step == 3
    else:
        across = 0 if rule == "2.R5" else 1
        final = step == 2
        if final:
            moves = pos.rook_to(across, coord(pos.bk, across))
        else:
            moves = pos.waiting(across)

    options = entries(moves, rule, None if final else ("step", rule, step + 1),
                      step=step, one_move=True, expect="mate" if final else "reply")
    if not options:
        return {"options": [], "notes": [f"{rule} step {step} (*) supplies no legal move."]}
    return options


def phase_one(pos):
    rank = pos.smallest(1, guard_counts=True) if pos.depth(1) is None else []
    file = pos.smallest(0, guard_counts=True) if pos.depth(0) is None else []
    if rank or file:
        return entries(rank + file, "1.1", ("phase", 2))

    safe = [move for move in pos.rook_moves if not adjacent(pos.bk, move.to_square)]
    if not is_edge(pos.rook):
        moves = [move for move in safe if is_edge(move.to_square)]
        if moves:
            return entries(moves, "1.2", ("rule", "1.1"))

    moves = [move for move in safe if is_corner(move.to_square)]
    if moves:
        rule = "1.4" if is_corner(pos.rook) else "1.3"
        return entries(moves, rule, ("rule", "1.1"))
    return {"options": [], "notes": ["1.4: the phase-one pass supplies no candidate."]}


def sign(value):
    return (value > 0) - (value < 0)


def approach(pos, axis):
    across = 1 - axis
    line = coord(pos.rook, axis)
    black = coord(pos.bk, axis)
    if abs(line - black) != 1:
        return None
    target_line = 2 * line - black
    other = coord(pos.bk, across)
    target_other = other + (1 if other < 4 else -1)
    if target_line not in range(8):
        return None
    x, y = ((target_other, target_line) if axis == 1
            else (target_line, target_other))
    return chess.square(x, y)


def phase_two(pos, direction):
    axis = 1 if direction == "R" else 0
    across = 1 - axis
    prefix = f"2.{direction}"
    restart = ("rule", prefix + "1")
    depth = pos.depth(axis)
    if depth is None:
        return gap(prefix + "1", "No cage in the retained direction has a depth to tighten.")

    moves = pos.smallest(axis, smaller_than=depth)
    if moves:
        return entries(moves, prefix + "1", restart, one_move=True)

    line = coord(pos.rook, axis)
    black = coord(pos.bk, axis)
    black_other = coord(pos.bk, across)
    wk_other = coord(pos.wk, across)
    edge = far_edge(black_other)
    notes = []

    # A determined empty set does not select a rule in an ordered pass.
    for number, applies in (
        (2, abs(line - black) == 2 and abs(coord(pos.rook, across) - black_other) == 1),
        (3, adjacent(pos.bk, pos.rook)),
        (4, opposition(pos.wk, pos.bk)),
        (5, abs(line - black) == 1 and coord(pos.wk, axis) == 2 * line - black
         and black not in (0, 7)
         and ((wk_other == 2 and black_other in (0, 1))
              or (wk_other == 5 and black_other in (6, 7)))),
    ):
        if not applies:
            continue
        rule = prefix + str(number)
        moves = pos.rook_to(across, edge) if number in (2, 3) else pos.rook_to(axis, black)
        if moves:
            mate = number == 4 and black in (0, 7)
            token = ("trap-check", rule) if number == 5 else None if mate else restart
            options = entries(moves, rule, token, one_move=True,
                              expect="mate" if mate else "reply")
            return {"options": options, "notes": notes} if notes else options
        notes.append(f"{rule} (*) has a true condition but supplies no legal move.")

    rule = prefix + "6"
    target = approach(pos, axis)
    if target is None:
        return gap(rule, "The king approach square is undefined in this position.")
    if target != pos.wk:
        x, y = chess.square_file(pos.wk), chess.square_rank(pos.wk)
        step = chess.square(x + sign(chess.square_file(target) - x),
                            y + sign(chess.square_rank(target) - y))
        moves = [move for move in pos.king_moves if move.to_square == step]
        if moves:
            options = entries(moves, rule, restart, one_move=True)
            return {"options": options, "notes": notes} if notes else options
        notes.append(f"{rule} (*) directs a king step that is not legal.")

    rule = prefix + "7"
    options = entries(pos.waiting(across), rule, restart, one_move=True)
    if not options:
        notes.append(f"{rule} (*) supplies no legal move.")
    return {"options": options, "notes": notes} if notes else options


def decide(board, memory):
    wk, rook, bk = piece_squares(board)
    legal = tuple(board.legal_moves)
    pos = Position(wk, rook, bk,
                   tuple(move for move in legal if move.from_square == rook),
                   tuple(move for move in legal if move.from_square == wk))
    kind, number, *rest = memory
    if kind == "step":
        return manoeuvre(pos, number, rest[0])
    if kind == "rule":
        return phase_one(pos) if number == "1.1" else phase_two(pos, number[2])

    if number == 0 and is_corner(bk) and opposition(wk, bk):
        if coord(wk, 0) == coord(bk, 0) and abs(coord(rook, 0) - coord(bk, 0)) == 1:
            return manoeuvre(pos, "0.1", 1)
        if coord(wk, 1) == coord(bk, 1) and abs(coord(rook, 1) - coord(bk, 1)) == 1:
            return manoeuvre(pos, "0.2", 1)

    if number <= 1 and pos.depth(1) is None and pos.depth(0) is None:
        return phase_one(pos)

    directions = [direction for direction, axis in (("R", 1), ("F", 0))
                  if pos.depth(axis) is not None]
    if not directions:
        return gap("Select rank or file", "Neither half cage exists on entry to phase two.")
    options = []
    notes = []
    for direction in directions:
        result = phase_two(pos, direction)
        if isinstance(result, dict):
            if "gap" in result:
                return result
            options.extend(result["options"])
            notes.extend(result["notes"])
        else:
            options.extend(result)
    return {"options": options, "notes": notes} if notes else options


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fen")
    parser.add_argument("memory", nargs="?", type=ast.literal_eval)
    args = parser.parse_args()
    position = chess.Board(args.fen)
    memory = start_memory(position) if args.memory is None else args.memory
    print(json.dumps(decide(position, memory), indent=2))
