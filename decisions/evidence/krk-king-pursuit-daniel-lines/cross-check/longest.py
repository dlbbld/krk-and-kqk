import sys, chess
sys.path.insert(0, '/Users/claudecode/krk-and-kqk/tools/checks')
import krk_king_pursuit_all_starts as K
starts, length, used = K.solve()
def st(fen, push=None):
    b = chess.Board(fen); return K.state_of(b, push)
def per_move(fen):
    k, r, bl, p = st(fen)
    rule, perm = K.rule_moves(k, r, bl, p)
    out = {}
    av = K.moves(k, r, bl)
    for nk, nr, np_ in perm:
        reps = av[nk, nr]
        best = 0 if reps == [] else max(length[(nk, nr, rep, np_)] for rep in reps)
        out[chess.square_name(nk)+chess.square_name(nr)] = (best + 1, {chess.square_name(rep): length[(nk, nr, rep, np_)] for rep in (reps or [])})
    return rule, out
for name, fen in [("start","8/8/8/8/8/8/2k5/K2R4 w - - 0 1"),
                  ("move4","5R2/8/8/8/8/1k6/8/1K6 w - - 6 4"),
                  ("1.Rh1 Kd3","8/8/8/8/8/3k4/8/K6R w - - 2 2"),
                  ("4.Rc8 Ka3","2R5/8/8/8/8/k7/8/1K6 w - - 8 5"),
                  ("4.Rc8 Kb4","2R5/8/8/8/1k6/8/8/1K6 w - - 8 5"),
                  ("4.Ra8 Kc3","R7/8/8/8/8/2k5/8/1K6 w - - 8 5")]:
    print(name, length[st(fen)], per_move(fen))
