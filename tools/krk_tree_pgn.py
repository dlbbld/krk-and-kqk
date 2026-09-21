#!/usr/bin/env python3
"""Turn krk_multi's cage-tree / rules-tree output into one checked PGN tree,
and optionally compare a hand-written PGN tree against it.

    ./target/release/krk_multi cage-tree "$FEN" \\
        | .venv/bin/python tools/krk_tree_pgn.py "$FEN" "event" [theirs.pgn]

Each input line is one leaf: the uci moves from the FEN to the first cage (or
to mate).  Every move is replayed in python-chess and must be legal; a leaf
that is checkmate is marked so.  With a third argument, every White move of
that PGN is checked against the method's allowed moves at the same position,
and every allowed move the PGN leaves out is listed; Black replies the PGN
leaves out are listed too.
"""
import sys

import chess
import chess.pgn


def method_tree(fen, lines):
    """{epd: set of allowed White uci} over every White-to-move node."""
    allowed = {}
    for line in lines:
        board = chess.Board(fen)
        for u in line:
            mv = chess.Move.from_uci(u)
            if mv not in board.legal_moves:
                raise SystemExit(f"ILLEGAL move {u} at {board.fen()}")
            if board.turn == chess.WHITE:
                allowed.setdefault(board.epd(), set()).add(u)
            board.push(mv)
    return allowed


def build_pgn(fen, lines, event):
    game = chess.pgn.Game()
    game.headers["Event"] = event
    game.headers["Site"] = "krk_multi, every line the method allows up to the first cage"
    game.headers["Variant"] = "From Position"
    game.headers["SetUp"] = "1"
    game.headers["FEN"] = fen
    game.headers["Result"] = "*"
    for line in lines:
        node = game
        board = chess.Board(fen)
        for u in line:
            mv = chess.Move.from_uci(u)
            nxt = node.variation(mv) if node.has_variation(mv) else node.add_variation(mv)
            board.push(mv)
            node = nxt
        if board.is_checkmate():
            node.comment = "mate"
    return game


def compare(fen, allowed, theirs):
    with open(theirs) as f:
        game = chess.pgn.read_game(f)
    if game.board().epd() != chess.Board(fen).epd():
        raise SystemExit(f"their PGN starts from {game.board().fen()}, not {fen}")
    bad, missing, black_missing = [], [], []

    def path(node):
        moves = []
        while node.parent is not None:
            moves.append(node)
            node = node.parent
        moves.reverse()
        b = chess.Board(fen)
        out = []
        for n in moves:
            if b.turn == chess.WHITE:
                out.append(f"{b.fullmove_number}. {b.san(n.move)}")
            else:
                out.append(f"{b.fullmove_number}... {b.san(n.move)}" if not out else b.san(n.move))
            b.push(n.move)
        return " ".join(out)

    def walk(node):
        board = node.board()
        if board.is_game_over():
            return
        epd = board.epd()
        played = {v.move.uci() for v in node.variations}
        if board.turn == chess.WHITE:
            ok = allowed.get(epd)
            if ok is None:
                if played:
                    for v in node.variations:
                        bad.append((path(v), "the method has already caged here (or never reaches this position)"))
                return
            for v in node.variations:
                if v.move.uci() not in ok:
                    bad.append((path(v), "not allowed by the method"))
            for u in sorted(ok - played):
                mv = chess.Move.from_uci(u)
                missing.append((path(node), board.san(mv)))
        else:
            legal = {m.uci() for m in board.legal_moves}
            if played and legal - played:
                for u in sorted(legal - played):
                    black_missing.append((path(node), board.san(chess.Move.from_uci(u))))
        for v in node.variations:
            walk(v)

    walk(game)
    print("== their White moves the method does not allow ==")
    for p, why in bad:
        print(f"  {p}   {why}")
    print("== moves the method allows that their tree leaves out ==")
    for p, san in missing:
        print(f"  after {p or '(start)'}: {san}")
    print("== Black replies their tree leaves out ==")
    for p, san in black_missing:
        print(f"  after {p}: {san}")
    print(f"({len(bad)} not allowed, {len(missing)} left out, {len(black_missing)} Black replies left out)")


def main():
    fen = sys.argv[1]
    event = sys.argv[2] if len(sys.argv) > 2 else "KRK half-board method"
    lines = [l.split() for l in sys.stdin.read().splitlines() if l.strip() and "(" not in l]
    allowed = method_tree(fen, lines)
    if len(sys.argv) > 3:
        compare(fen, allowed, sys.argv[3])
        print()
    print(build_pgn(fen, lines, event))


if __name__ == "__main__":
    main()
