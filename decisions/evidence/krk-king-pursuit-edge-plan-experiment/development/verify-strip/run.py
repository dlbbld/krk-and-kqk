import sys, time, io
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-strip")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
import chess, chess.pgn
import harness as h
import verify_strip as v

t = time.time()
R = h.solve(v.rule_moves)
print(f"MIRROR={v.MIRROR} B_AFTER_A={v.B_AFTER_A}  ({time.time()-t:.0f}s)")
h.report("verify-strip", R)
L = R["length"]
cyc = [s for s in R["starts"] if s not in L]
for s in cyc[:5]:
    print("  unsolved start", h.fen(s))

PGN = open("/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-strip/designer_longest.pgn").read()
game = chess.pgn.read_game(io.StringIO(PGN))
board = game.board()
states = {(board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK), None)}
print("replay; my length for this start:", L.get(next(iter(states))))
ok = True
for move in game.mainline_moves():
    if board.turn == chess.WHITE:
        nxt, labs = set(), set()
        for (kk, rr, bb, ph) in states:
            lab, mv = v.rule_moves(kk, rr, bb, ph)
            after = (move.to_square, rr) if move.from_square == kk else (kk, move.to_square)
            for (a, b, p) in mv:
                if (a, b) == after:
                    nxt.add((a, b, p)); labs.add(lab)
        if not nxt:
            print("  NOT permitted:", board.fullmove_number, board.san(move), board.fen()); ok = False; break
        print(f"  {board.fullmove_number}. {board.san(move)}: {sorted(labs)}")
        pend = nxt
    else:
        states = {(a, b, move.to_square, p) for (a, b, p) in pend}
    board.push(move)
print("replay ok" if ok else "replay FAILED", "mate" if board.is_checkmate() else "no mate")
