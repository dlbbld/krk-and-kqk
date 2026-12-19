"""Check the six basic King-Pursuit rules from the study start.

The rules are stated in decisions/drafts/krk-king-pursuit-basic-method.md. The check follows every White
move they permit and every legal Black reply after 1.Rb3. It fails on a position without a rule move,
a repetition, a lost rook or a stalemate, and reports the longest mate.
"""

import argparse
from pathlib import Path

import chess
import chess.pgn

START = chess.Board("8/8/8/3k4/1K6/8/8/1R6 w - - 0 1")
LONGEST = (Path(__file__).resolve().parents[2] / "decisions" / "evidence"
           / "krk-king-pursuit-basic" / "longest.pgn")


def coordinates(square, push):
    """(across, ahead): across in the rook's pushing direction, ahead in our king's."""
    pair = chess.square_file(square), chess.square_rank(square)
    return pair if push == "file" else pair[::-1]


def square_at(across, ahead, push):
    if not (0 <= across < 8 and 0 <= ahead < 8):
        return None
    return chess.square(across, ahead) if push == "file" else chess.square(ahead, across)


def legal(board, origin, target):
    if target is None or target == origin:
        return []
    move = chess.Move(origin, target)
    return [move] if board.is_legal(move) else []


def is_mate(board, move):
    board.push(move)
    result = board.is_checkmate()
    board.pop()
    return result


def rule_moves(board, push=None):
    """The first applicable rule as a list of (rule, move, push direction afterwards)."""
    king, black = board.king(chess.WHITE), board.king(chess.BLACK)
    rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))

    mates = [move for move in board.legal_moves if is_mate(board, move)]
    if mates:
        return [(1, move, push) for move in mates]

    if push and black == chess.H8:
        corner = legal(board, king, chess.G6 if push == "file" else chess.F7)
        if corner:
            return [(2, corner[0], push)]

    found = []
    for way in [push] if push else ["file", "rank"]:
        (k_across, k_ahead), (r_across, r_ahead), (b_across, b_ahead) = (
            coordinates(s, way) for s in (king, rook, black))
        goal = b_across, b_ahead - 2
        in_front = goal[0] > r_across and (push or goal[1] >= r_ahead)
        forward = goal[1] > k_ahead or (goal[1] == k_ahead and goal[0] > k_across)
        if in_front and forward:
            found += [(3, move, way) for move in legal(board, king, square_at(*goal, way))]
    if found:
        return found

    if not push:
        held = []
        for way in ("file", "rank"):
            (k_across, k_ahead), (r_across, _), (b_across, b_ahead) = (
                coordinates(s, way) for s in (king, rook, black))
            if k_across == b_across and b_ahead - k_ahead == 2 and k_across > r_across:
                held.append(way)
        if not held:
            for way in ("file", "rank"):
                (r_across, r_ahead), (b_across, b_ahead) = (coordinates(s, way) for s in (rook, black))
                goal = square_at(b_across - 1, b_ahead - 2, way)
                if goal is None or b_across - 1 <= r_across or b_ahead - 2 < r_ahead:
                    continue
                if (chess.square_file(goal) >= chess.square_file(king)
                        and chess.square_rank(goal) >= chess.square_rank(king)):
                    found += [(4, move, None) for move in legal(board, king, goal)]
            return found
    for way in [push] if push else held:
        (_, k_ahead), (r_across, r_ahead), (b_across, _) = (
            coordinates(s, way) for s in (king, rook, black))
        if r_across != b_across - 1:
            found += [(5, move, way)
                      for move in legal(board, rook, square_at(b_across - 1, r_ahead, way))]
            continue
        steps = [ahead for ahead in (r_ahead - 1, r_ahead + 1) if 0 <= ahead < k_ahead]
        if not steps:
            steps = [r_ahead + 1]           # rook on the edge: step level with our king
            assert r_ahead == 0 and k_ahead == 1
        found += [(6, move, way) for ahead in steps
                  for move in legal(board, rook, square_at(r_across, ahead, way))]
    return found


def solve(board, push, lengths, longest, path):
    """The greatest number of White moves to mate over all permitted moves and replies."""
    state = board.board_fen(), push
    if state in lengths:
        return lengths[state]
    if state in path:
        raise ValueError(f"repetition at {board.fen()}")
    path.add(state)
    permitted = rule_moves(board, push)
    if not permitted:
        raise ValueError(f"no rule move at {board.fen()}, push {push}")
    best, line = 0, None
    for rule, move, after in permitted:
        board.push(move)
        if board.is_checkmate():
            length, reply = 1, None
        elif board.is_stalemate():
            raise ValueError(f"stalemate after {move} at {state}")
        else:
            length, reply = 0, None
            for answer in list(board.legal_moves):
                board.push(answer)
                if not board.pieces(chess.ROOK, chess.WHITE):
                    raise ValueError(f"rook lost after {move} {answer} at {state}")
                value = 1 + solve(board, after, lengths, longest, path)
                board.pop()
                if value > length:
                    length, reply = value, answer
        board.pop()
        if length > best:
            best, line = length, (move, reply, after)
    path.remove(state)
    lengths[state], longest[state] = best, line
    return best


def longest_game(longest, first_reply):
    board = START.copy()
    board.push_san("Rb3")
    board.push(first_reply)
    push = None
    while not board.is_checkmate():
        move, reply, push = longest[board.board_fen(), push]
        board.push(move)
        if reply:
            board.push(reply)
    return board


def saved_game():
    """Replay the saved game; every White move after 1.Rb3 must be permitted."""
    with LONGEST.open(encoding="utf-8") as source:
        game = chess.pgn.read_game(source)
    if game is None or game.errors or game.board().fen() != START.fen():
        raise ValueError("the saved game must start at the study position")
    board, push = game.board(), None
    for number, move in enumerate(game.mainline_moves()):
        if number == 0:
            if board.san(move) != "Rb3":
                raise ValueError("the saved game must begin 1.Rb3")
        elif board.turn == chess.WHITE:
            after = [way for _, allowed, way in rule_moves(board, push) if allowed == move]
            if not after:
                raise ValueError(f"{board.san(move)} is not permitted at {board.fen()}")
            push = after[0]
        board.push(move)
    if not board.is_checkmate():
        raise ValueError("the saved game must end in mate")
    return board.fullmove_number


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--print-longest", action="store_true", help="print a longest game as PGN")
    args = parser.parse_args()
    lengths, longest, results = {}, {}, []
    board = START.copy()
    board.push_san("Rb3")
    for reply in list(board.legal_moves):
        name = board.san(reply)
        board.push(reply)
        moves = sorted({board.san(move) for _, move, _ in rule_moves(board)})
        results.append((solve(board, None, lengths, longest, set()), name, " or ".join(moves), reply))
        board.pop()
    if args.print_longest:
        print(chess.pgn.Game.from_board(longest_game(longest, max(results, key=lambda r: r[0])[3])))
        return
    for length, name, moves, _ in results:
        print(f"1.Rb3 {name:3}  2.{moves:10}  mate within {length} more White moves")
    total = 1 + max(result[0] for result in results)
    print(f"{len(lengths):,} positions with White to move; mate within {total} White moves from the start.")
    if saved_game() != total:
        raise ValueError("the saved game does not attain the maximum")
    print("The saved game follows the rules and attains the maximum.")


if __name__ == "__main__":
    main()
