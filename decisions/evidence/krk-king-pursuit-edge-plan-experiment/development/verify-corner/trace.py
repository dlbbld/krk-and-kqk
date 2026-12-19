import sys
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge")
sys.path.insert(0, "/private/tmp/claude-506/s/995144866266/scratchpad/edge/verify-corner")
import chess
import harness as H
import corner_verify as C
import krk_king_pursuit_all_starts as k

args = [a for a in sys.argv[1:] if "=" in a and not a.startswith("fen")]
for kv in args:
    key, val = kv.split("="); C.OPT[key] = val == "1"
fen = [a for a in sys.argv[1:] if a not in args][0]
b = chess.Board(fen)
s = (b.king(chess.WHITE), next(iter(b.pieces(chess.ROOK, chess.WHITE))), b.king(chess.BLACK), None)
R = H.solve(C.rule_moves, [s])
print("solved" if s in R["length"] else "unsolved", R["length"].get(s))
seen = []
n = 0
while s not in seen and n < 60:
    seen.append(s); n += 1
    lab, mv = C.rule_moves(*s)
    av = k.moves(*s[:3])
    bad = None
    for kk, r, p in mv:
        for x in av[kk, r] or []:
            c = (kk, r, x, p)
            if c not in R["length"]:
                bad = (kk, r, x, p); break
            if bad is None or R["length"].get(c, 0) > R["length"].get(bad, 0):
                pass
        if bad: break
    if bad is None:
        # longest line
        best = None
        for kk, r, p in mv:
            for x in av[kk, r] or []:
                c = (kk, r, x, p)
                if best is None or R["length"][c] > R["length"][best]: best = c
        bad = best
    print(H.fen(s).split()[0], s[3], lab, [(chess.square_name(a), chess.square_name(b_)) for a, b_, _ in mv])
    if bad is None:
        break
    s = bad
