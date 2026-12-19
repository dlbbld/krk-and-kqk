"""Replay Daniel's PGN (all variations): is every White move permitted by the variant's rules?"""
import sys, importlib, chess, chess.pgn
sys.path.insert(0, ".")
import harness
k = harness.k
PGN = "/private/tmp/claude-506/s/995144866266/scratchpad/daniel/lines.pgn"

def run(mod, verbose=True):
    m = importlib.import_module(mod)
    game = chess.pgn.read_game(open(PGN))
    tot = [0, 0]; rows = []
    def walk(node, board, push):
        for child in node.variations:
            b = board.copy(); mv = child.move; p = push
            if b.turn == chess.WHITE:
                rook = next(iter(b.pieces(chess.ROOK, chess.WHITE)))
                king, black = b.king(chess.WHITE), b.king(chess.BLACK)
                after = (mv.to_square, rook) if mv.from_square == king else (king, mv.to_square)
                lab, perm = m.rule_moves(king, rook, black, p)
                ways = [w for kk, r, w in perm if (kk, r) == after]
                ok = bool(ways)
                if not ok:
                    lab0, perm0 = m.rule_moves(king, rook, black, None)
                    ways0 = [w for kk, r, w in perm0 if (kk, r) == after]
                    p = ways0[0] if ways0 else None
                    lab = f"{lab} (not permitted; restarted: {'permitted ' + lab0 if ways0 else 'still not permitted'})"
                else:
                    p = ways[0]
                tot[0] += ok; tot[1] += 1
                rows.append((b.fullmove_number, b.san(mv), ok, lab, b.fen()))
            b.push(mv)
            walk(child, b, p)
    walk(game, game.board(), None)
    if verbose:
        for n, s, ok, lab, fen in rows:
            print(f"{n:3d}. {s:6s} {'ok ' if ok else 'NO '} {lab}   [{fen}]" if not ok else f"{n:3d}. {s:6s} ok  {lab}")
    print(f"{mod}: {tot[0]} of {tot[1]} White moves permitted")
    return tot

if __name__ == "__main__":
    run(sys.argv[1], len(sys.argv) < 3)
