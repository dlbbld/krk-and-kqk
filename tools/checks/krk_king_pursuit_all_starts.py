"""Check the King-Pursuit rules of 15 December 2026 from every KRK position with White to move.

The rules are stated in decisions/drafts/krk-king-pursuit-all-starts.md. krk_king_pursuit_method.py checks
the rules that replaced them on 25 December. The experiments still use this file. The check follows every White
move they permit and every legal Black reply, from all 175,168 legal starts. It fails on a position
without a rule move, a lost rook, a stalemate or a repetition. It also replays the saved games and
checks that every White move in them is permitted. It takes about a minute.
"""

from collections import Counter, defaultdict
from pathlib import Path

import chess
import chess.pgn

GAMES = (Path(__file__).resolve().parents[2] / "decisions" / "evidence"
         / "krk-king-pursuit-all-starts" / "games.pgn")
STARTS = 175_168
LONGEST = 39

file_of, rank_of = chess.square_file, chess.square_rank
# A push is one of two kinds towards one of four corners.
PUSHES = [(right, up, kind) for right in (1, -1) for up in (1, -1) for kind in ("file", "rank")]
KNIGHT = [(1, 2), (2, 1)]
_moves = {}


def view(square, push):
    """(across, ahead): across in the rook's pushing direction, ahead in our king's."""
    right, up, kind = push
    x = file_of(square) if right == 1 else 7 - file_of(square)
    y = rank_of(square) if up == 1 else 7 - rank_of(square)
    return (x, y) if kind == "file" else (y, x)


def square_at(across, ahead, push):
    right, up, kind = push
    x, y = (across, ahead) if kind == "file" else (ahead, across)
    if not (0 <= x < 8 and 0 <= y < 8):
        return None
    return chess.square(x if right == 1 else 7 - x, y if up == 1 else 7 - y)


def position(king, rook, black):
    board = chess.Board(None)
    board.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(rook, chess.Piece(chess.ROOK, chess.WHITE))
    board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
    return board


def moves(king, rook, black):
    """Legal White moves as {(king, rook): Black's replies}. None: rook lost or stalemate. []: mate."""
    key = king, rook, black
    if key not in _moves:
        board, found = position(*key), {}
        for move in list(board.legal_moves):
            after = (move.to_square, rook) if move.from_square == king else (king, move.to_square)
            board.push(move)
            replies = [reply.to_square for reply in board.legal_moves]
            if after[1] in replies or (not replies and not board.is_check()):
                replies = None
            board.pop()
            found[after] = replies
        _moves[key] = found
    return _moves[key]


def on_edge(square):
    return file_of(square) in (0, 7) or rank_of(square) in (0, 7)


def in_corner(square):
    return file_of(square) in (0, 7) and rank_of(square) in (0, 7)


def steps(a, b):
    """Files plus ranks between two squares."""
    return abs(file_of(a) - file_of(b)) + abs(rank_of(a) - rank_of(b))


def rook_behind(king, rook, black):
    """The rook is on the other side of our king from Black, by files and by ranks."""
    for line in (file_of, rank_of):
        ahead = line(king) - line(rook)
        if ahead == 0 or (line(black) - line(king)) * ahead < 0:
            return False
    return True


def on_line_behind(king, square, black):
    """The square is on the file or rank next to our king, on the side away from Black."""
    for line in (file_of, rank_of):
        black_side, side = line(black) - line(king), line(square) - line(king)
        if abs(side) == 1 and side * black_side <= 0:
            return True
    return False


def forward(king, target, push):
    (k_across, k_ahead), (t_across, t_ahead) = view(king, push), view(target, push)
    return t_ahead > k_ahead or (t_ahead == k_ahead and t_across > k_across)


def push_rook(king, rook, black, push):
    """Part 2, rules 4 and 5."""
    (_, k_ahead), (r_across, r_ahead), (b_across, _) = (view(s, push) for s in (king, rook, black))
    if r_across != b_across - 1:
        targets = [(b_across - 1, r_ahead)]
    else:
        targets = [(r_across, ahead) for ahead in (r_ahead - 1, r_ahead + 1) if 0 <= ahead < k_ahead]
        targets = targets or [(r_across, r_ahead + 1)]
    available = moves(king, rook, black)
    squares = [square_at(*target, push) for target in targets]
    return [(king, square, push) for square in squares if (king, square) in available]


def rule_moves(king, rook, black, push=None):
    """(rule, permitted moves). A move is (king, rook, push afterwards)."""
    available = moves(king, rook, black)

    def safe(new_king, new_rook):
        return available.get((new_king, new_rook)) is not None

    mates = [(k, r, push) for (k, r), replies in available.items() if replies == []]
    if mates:
        return "mate", mates

    if push:
        if view(black, push) == (7, 7):
            target = square_at(6, 5, push)
            if (target, rook) in available:
                return "push: corner", [(target, rook, push)]
        across, ahead = view(black, push)
        target = square_at(across, ahead - 2, push)
        if target is not None and (target, rook) in available and forward(king, target, push):
            return "push: opposition", [(target, rook, push)]
        return "push: rook", push_rook(king, rook, black, push)

    # Part 1, step 2: start the push.
    if not in_corner(black):
        found = []
        for way in PUSHES:
            across, ahead = view(black, way)
            target = square_at(across, ahead - 2, way)
            r_across, r_ahead = view(rook, way)
            if (target is not None and safe(target, rook) and forward(king, target, way)
                    and r_across < across and r_ahead < ahead - 2):
                found.append((target, rook, way))
        if found:
            return "2 opposition", found
        if rook_behind(king, rook, black):
            for way in PUSHES:
                (k_across, k_ahead), (r_across, r_ahead), (b_across, b_ahead) = (
                    view(s, way) for s in (king, rook, black))
                if (k_across == b_across and b_ahead - k_ahead == 2
                        and r_across < k_across and r_ahead < k_ahead):
                    found += push_rook(king, rook, black, way)
            if found:
                return "2 already in opposition", found

    king_moves = [k for k, r in available if r == rook and k != king and safe(k, r)]
    rook_moves = [r for k, r in available if k == king and r != rook and safe(k, r)]

    # Step 3: king off the edge.
    if on_edge(king):
        off = [k for k in king_moves if not on_edge(k)]
        if off:
            return "3 king off the edge", [(k, rook, None) for k in off]
        if in_corner(king) and king_moves:
            return "3 out of the corner", [(k, rook, None) for k in king_moves]
        beside = set()
        for way in PUSHES:
            k_across, k_ahead = view(king, way)
            if k_ahead != 0:
                continue                    # our king's edge at the bottom
            b_across, b_ahead = view(black, way)
            side = b_across - k_across
            files = {b_across - 1, b_across + 1} if side == 0 else {b_across - (1 if side > 0 else -1)}
            beside |= {r for r in rook_moves
                       if view(r, way)[0] in files and view(r, way)[1] - b_ahead >= 3}
        if beside:
            return "3 rook beside Black", [(king, r, None) for r in sorted(beside)]
        far = max((steps(r, black) for r in rook_moves), default=0)
        return "3 rook far away", [(king, r, None) for r in rook_moves if steps(r, black) == far]

    # Step 4: walk to Black.
    if rook_behind(king, rook, black):
        targets = [s for s in chess.SQUARES
                   if (abs(file_of(s) - file_of(black)), abs(rank_of(s) - rank_of(black))) in KNIGHT]
        walk = [(min(steps(k, t) for t in targets), k) for k in king_moves if rook_behind(k, rook, black)]
        if walk:
            nearest = min(walk)[0]
            return "4 walk", [(k, rook, None) for distance, k in walk if distance == nearest]

    # Steps 5 and 6: rook behind the king.
    placed = [r for r in rook_moves
              if chess.square_distance(r, king) == 1 and rook_behind(king, r, black)]
    if placed:
        return "5 rook behind", [(king, r, None) for r in placed]
    return "6 line behind", [(king, r, None) for r in rook_moves if on_line_behind(king, r, black)]


def solve():
    """Backward analysis. Returns the starts, White moves to mate, and how often each rule applies."""
    starts = []
    for king in chess.SQUARES:
        for rook in chess.SQUARES:
            for black in chess.SQUARES:
                if (len({king, rook, black}) == 3 and chess.square_distance(king, black) > 1
                        and position(king, rook, black).is_valid()):
                    starts.append((king, rook, black, None))
    todo, seen, used = list(starts), set(starts), Counter()
    before, waiting, level = defaultdict(list), {}, []
    while todo:
        state = todo.pop()
        rule, permitted = rule_moves(*state)
        used[rule] += 1
        if not permitted:
            raise ValueError(f"no rule move at {position(*state[:3]).fen()}, push {state[3]}")
        available, children = moves(*state[:3]), set()
        for king, rook, push in permitted:
            replies = available[king, rook]
            if replies is None:
                raise ValueError(f"rook lost or stalemate at {position(*state[:3]).fen()}, rule {rule}")
            children |= {(king, rook, reply, push) for reply in replies}
        waiting[state] = len(children)
        for child in children:
            before[child].append(state)
            if child not in seen:
                seen.add(child)
                todo.append(child)
        if not children:
            level.append(state)
    length, number = {}, 0
    while level:
        number, following = number + 1, []
        for state in level:
            length[state] = number
        for state in level:
            for earlier in before[state]:
                waiting[earlier] -= 1
                if waiting[earlier] == 0:
                    following.append(earlier)
        level = following
    return starts, length, used


def state_of(board, push):
    rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    return board.king(chess.WHITE), rook, board.king(chess.BLACK), push


def check_games(length):
    with GAMES.open(encoding="utf-8") as source:
        while game := chess.pgn.read_game(source):
            if game.errors:
                raise ValueError(game.errors)
            board, push = game.board(), None
            bound = length[state_of(board, None)]
            for move in game.mainline_moves():
                if board.turn == chess.WHITE:
                    king, rook, black, _ = state_of(board, push)
                    after = (move.to_square, rook) if move.from_square == king else (king, move.to_square)
                    ways = [way for k, r, way in rule_moves(king, rook, black, push)[1] if (k, r) == after]
                    if not ways:
                        raise ValueError(f"{board.san(move)} is not permitted at {board.fen()}")
                    push = ways[0]
                board.push(move)
            if game.headers["Result"] == "1-0" and (not board.is_checkmate() or board.fullmove_number != bound):
                raise ValueError(f"{game.headers['Event']} must end in mate on move {bound}")
            print(f"  {game.headers['Event']}: mate within {bound}, every White move permitted")


def main():
    starts, length, used = solve()
    lengths = [length[state] for state in starts if state in length]
    print(f"{len(lengths):,} of {len(starts):,} starts mate; longest {max(lengths)} White moves, "
          f"mean {sum(lengths) / len(lengths):.4f}")
    if len(starts) != STARTS or len(lengths) != STARTS or max(lengths) != LONGEST:
        raise ValueError("the result differs from the recorded one")
    for rule, count in sorted(used.items()):
        print(f"  {rule}: {count:,} positions")
    print("Saved games:")
    check_games(length)


if __name__ == "__main__":
    main()
