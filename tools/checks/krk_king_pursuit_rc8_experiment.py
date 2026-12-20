"""Isolated King-Pursuit experiment for Daniel's 4.Rc8 lines.

Run with python tools/checks/krk_king_pursuit_rc8_experiment.py
from the repository at 02e2a917 plus this script. No lookup table.
Use --pgn FILE to save the longest game and the three defences to Rc8.

Picture White Kb1, Black Kb3, rook f8. Rotate or reflect as needed.
After checking for mate, if the kings are in opposition on the second
file from the edge, cut on the third file at least three ranks beyond
Black. Keep the chosen orientation, even while the rook is in front.
While the rook is in front, take forward opposition if safe. Otherwise
bring it down the same file to the first rank. After that, march straight
if four ranks behind, otherwise use the normal push in this direction.
Include Daniel's direct opposition against the corner and the option to
tighten the cut when both kings are on the edge. See pursuit_moves.
These are experimental instructions. The adopted checker is unchanged.
"""
import argparse
from collections import Counter
from functools import lru_cache
import io
from pathlib import Path

import chess
import chess.pgn

import krk_king_pursuit_all_starts as base


def cut(king, rook, black):
    """In base.view the near edge is file h, so b and c become g and f."""
    if chess.square_distance(king, black) != 2:
        return []
    found = []
    for way in base.PUSHES:
        kx, ky = base.view(king, way)
        bx, by = base.view(black, way)
        if kx != 6 or bx != 6 or by != ky + 2:
            continue
        rx, ry = base.view(rook, way)
        if rx == 5 or ry < by + 3:
            continue
        target = base.square_at(5, ry, way)
        if base.moves(king, rook, black).get((king, target)) is not None:
            found.append((king, target, ("front", way)))
    return found


def pursuit_moves(king, rook, black, mode):
    stage, way = mode
    available = base.moves(king, rook, black)
    mates = [(a, r, mode) for (a, r), replies in available.items() if replies == []]
    if mates:
        return "mate", mates
    kx, ky = base.view(king, way)
    bx, by = base.view(black, way)
    rx, ry = base.view(rook, way)
    opposition = base.square_at(bx, by - 2, way)
    can_follow = (available.get((opposition, rook)) is not None
                  and base.forward(king, opposition, way))
    if stage == "front":
        if can_follow:
            return "pursue", [(opposition, rook, mode)]
        return "return on the cut", [(king, base.square_at(rx, 0, way), ("back", way))]

    if by - ky >= 4:
        # In Daniel's 8...Kb8 position this is exactly rule 1.4, Kb5.
        return "walk", [(base.square_at(kx, ky + 1, way), rook, mode)]
    label, normal = base.rule_moves(king, rook, black, way)
    choices = [(a, r, mode) for a, r, _ in normal]
    if label == "push: corner" and can_follow:
        # 9...Ka8 10.Ka6 in addition to 10.Kb6.
        choices.append((opposition, rook, mode))
    if label == "push: opposition" and kx == bx == 7 and rx == 5:
        # 6...Ka4 7.Ka2 Kb4 8.Rc2 Ka5 9.Rb2 in addition to 9.Ka3.
        tighter = base.square_at(6, ry, way)
        if available.get((king, tighter)) is not None:
            choices.append((king, tighter, mode))
    return label, choices


def rule_moves(king, rook, black, mode=None):
    if mode and mode[0] in ("front", "back"):
        return pursuit_moves(king, rook, black, mode)
    label, moves = base.rule_moves(king, rook, black, mode)
    if mode is None and label != "mate":
        options = cut(king, rook, black)
        if options:
            return "cut", options
    return label, moves


def successors(state, selector):
    king, rook, black, _ = state
    label, choices = selector(*state)
    if not choices:
        raise ValueError(("missing move", state, label))
    for a, r, mode in choices:
        replies = base.moves(king, rook, black).get((a, r))
        if replies is None:
            raise ValueError(("illegal move, rook loss or stalemate", state, label, a, r))
        if not replies:
            board = base.position(a, r, black)
            board.turn = chess.BLACK
            if not board.is_checkmate():
                raise ValueError(("false mate", state))
        yield (a, r, mode), [(a, r, b, mode) for b in replies]


def measure():
    active = set()
    periods = {"front": set(), "back": set()}

    def mark(king, rook, black, mode, turn):
        if mode and mode[0] in periods:
            periods[mode[0]].add((king, rook, black, turn, mode[1]))

    @lru_cache(None)
    def visit(state, selector):
        if state in active:
            raise ValueError(("cycle", state))
        active.add(state)
        mark(*state, chess.WHITE)
        longest = setup = 0
        for (king, rook, mode), children in successors(state, selector):
            mark(king, rook, state[2], mode, chess.BLACK)
            for child in children:
                total, before = visit(child, selector)
                longest = max(longest, total)
                if mode is None:
                    setup = max(setup, 1 + before)
        active.remove(state)
        return 1 + longest, setup

    changes = Counter()
    totals = Counter()
    sum_before = baseline = max_before = 0
    witness = None
    best = 0
    for king in chess.SQUARES:
        for rook in chess.SQUARES:
            for black in chess.SQUARES:
                if len({king, rook, black}) < 3 or not base.position(king, rook, black).is_valid():
                    continue
                state = (king, rook, black, None)
                moves, before = visit(state, rule_moves)
                old, _ = visit(state, base.rule_moves)
                changes[moves - old] += 1
                totals[moves] += 1
                baseline = max(baseline, old)
                sum_before += before
                max_before = max(max_before, before)
                if moves > best:
                    best, witness = moves, state
        if len(base._moves) > 25000:
            base._moves.clear()
        if king % 16 == 15:
            print("Starts checked", sum(totals.values()), flush=True)

    # A board with the same turn cannot recur within a fixed phase and
    # orientation: that would be a cycle, also for a Black-to-move board
    # since its legal replies are identical. Ordinary paths have two phases.
    # A cut path has three, with the same orientation before and after the
    # rook returns. A threefold thus needs the board in BOTH of these sets.
    overlap = periods["front"] & periods["back"]
    if overlap:
        raise ValueError(("repetition proof inconclusive", next(iter(overlap))))
    count = sum(totals.values())
    if count != base.STARTS or baseline != base.LONGEST:
        raise ValueError(("unexpected domain or baseline", count, baseline))
    print("All starts mate. No cycles or threefold repetition on either turn.")
    print("Longest, count, mean", best, totals[best], sum(n*c for n,c in totals.items()) / count)
    print("Maximum and mean moves before cut, ordinary push or mate", max_before, sum_before / count)
    print("Adopted maximum", baseline, "Changes", sorted(changes.items()))
    print("One longest start", base.position(*witness[:3]).fen())
    return visit, witness


def record_game(start, visit, prefix, title):
    """Force only the indicated prefix, then maximize at every choice."""
    game = chess.pgn.Game()
    board = base.position(*start[:3])
    game.setup(board)
    game.headers.update(Event=title, White="King-Pursuit experiment", Black="Longest defence",
                        Result="1-0")
    node = game
    state = start
    tokens = iter(prefix.split())
    while not board.is_checkmate():
        a, r, b, mode = state
        label, _ = rule_moves(*state)
        white = next(tokens, None)
        black = next(tokens, None)
        options = []
        for (x, y, q), children in successors(state, rule_moves):
            move = chess.Move(a, x) if x != a else chess.Move(r, y)
            if white and board.san(move) != white:
                continue
            if not children:
                options.append((0, move, None, None))
            for child in children:
                reply = chess.Move(b, child[2])
                if black and reply.to_square != chess.parse_square(black[1:]):
                    continue
                options.append((visit(child, rule_moves)[0], move, reply, child))
        _, move, reply, state = max(options, key=lambda item: item[0])
        node = node.add_variation(move)
        if label in ("cut", "pursue", "return on the cut", "walk"):
            node.comment = label.capitalize()
        board.push(move)
        if reply:
            node = node.add_variation(reply)
            board.push(reply)
    game.headers["PlyCount"] = str(board.ply())
    print(title, board.fullmove_number, game.board().variation_san(game.mainline_moves()))
    return game


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pgn", type=Path)
    args = parser.parse_args()
    visit, witness = measure()
    start = (chess.A1, chess.D1, chess.C2, None)
    print("Daniel's start", visit(start, rule_moves), "before Rc8",
          visit((chess.B1, chess.F8, chess.B3, None), rule_moves))
    games = [record_game(witness, visit, "", "A longest game")]
    prefix = "Rf1 Kb3 Kb1 Kc3 Rf8 Kb3 Rc8 "
    for reply in ("Ka3", "Ka4", "Kb4"):
        games.append(record_game(start, visit, prefix + reply, "After 4.Rc8 " + reply))
    text = "\n\n".join(str(game) for game in games) + "\n"
    stream = io.StringIO(text)
    for game in games:
        saved = chess.pgn.read_game(stream)
        if (saved.errors or not saved.end().board().is_checkmate()
                or list(saved.mainline_moves()) != list(game.mainline_moves())):
            raise ValueError("PGN replay failed")
    if args.pgn:
        args.pgn.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
