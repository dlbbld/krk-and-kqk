"""Replay Daniel's PGN (all variations): is each White move permitted by the variant? Restart push None where not."""
import sys, importlib
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess, chess.pgn
import krk_king_pursuit_all_starts as k
m = importlib.import_module(sys.argv[1])
PGN = "/private/tmp/claude-506/s/995144866266/scratchpad/daniel/lines.pgn"
game = chess.pgn.read_game(open(PGN))
tot = [0, 0]; fails = []
def st(board, push):
    rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    return board.king(chess.WHITE), rook, board.king(chess.BLACK), push
def walk(node, board, push, path):
    for child in node.variations:
        b = board.copy(); mv = child.move; p = push
        if b.turn == chess.WHITE:
            king, rook, black, _ = st(b, push)
            after = (mv.to_square, rook) if mv.from_square == king else (king, mv.to_square)
            lab, perm = m.rule_moves(king, rook, black, push)
            ways = [pp for kk, r, pp in perm if (kk, r) == after]
            tot[1] += 1
            san = f"{b.fullmove_number}.{b.san(mv)}"
            if ways:
                tot[0] += 1; p = ways[0]
                path2 = path + [san + "{" + lab + "}"]
            else:
                fails.append((" ".join(path[-3:]), san, lab, [chess.square_name(kk) + chess.square_name(r) for kk, r, pp in perm]))
                p = None
                path2 = path + [san + "{NOT: " + lab + "}"]
        else:
            path2 = path + [b.san(mv)]
        b.push(mv)
        walk(child, b, p, path2)
walk(game, game.board(), None, [])
print(f"Daniel's moves permitted: {tot[0]}/{tot[1]}")
for f in fails: print("  not permitted:", f)
