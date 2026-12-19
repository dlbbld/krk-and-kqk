import sys, importlib, chess, chess.pgn
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import krk_king_pursuit_all_starts as k
PGN = "/private/tmp/claude-506/s/995144866266/scratchpad/daniel/lines.pgn"
def state_of(board, push):
    rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    return board.king(chess.WHITE), rook, board.king(chess.BLACK), push
def replay(rule_moves, verbose=False):
    g = chess.pgn.read_game(open(PGN))
    ok = tot = 0; bad = []
    def walk(node, push):
        nonlocal ok, tot
        board = node.board()
        for child in node.variations:
            mv = child.move; p2 = push
            if board.turn == chess.WHITE:
                kk, r, b, _ = state_of(board, push)
                after = (mv.to_square, r) if mv.from_square == kk else (kk, mv.to_square)
                lab, perm = rule_moves(kk, r, b, push)
                ways = [w for a, c, w in perm if (a, c) == after]
                tot += 1
                if ways:
                    ok += 1; p2 = ways[0]
                else:
                    bad.append((board.fullmove_number, board.san(mv), lab, [chess.square_name(a) + chess.square_name(c) for a, c, w in perm], board.fen(), push))
                    p2 = None
            walk(child, p2)
    walk(g, None)
    return ok, tot, bad
if __name__ == "__main__":
    m = importlib.import_module(sys.argv[1])
    ok, tot, bad = replay(m.rule_moves)
    print(f"permitted {ok}/{tot}")
    for b in bad: print("  not permitted:", b)
