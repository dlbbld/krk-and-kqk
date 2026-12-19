import sys, pickle
sys.path.insert(0, "/Users/claudecode/krk-and-kqk/tools/checks")
import chess
import krk_king_pursuit_all_starts as k
starts, length, info = pickle.load(open("/private/tmp/claude-506/s/995144866266/scratchpad/kpdoc/solved.pkl", "rb"))
CORN = {(1, 1): "h8", (-1, 1): "a8", (1, -1): "h1", (-1, -1): "a1"}
def play(fen):
    b = chess.Board(fen); push = None; out = []; first_push = None
    while not b.is_game_over():
        st = k.state_of(b, push); lab, moves = info[st]
        avail = k.moves(*st[:3])
        best = None
        for kk, r, way in moves:
            reps = avail[kk, r]
            v = 0 if reps == [] else max(length[(kk, r, x, way)] for x in reps)
            mv = chess.Move(st[0], kk) if kk != st[0] else chess.Move(st[1], r)
            key = (v, b.san(mv))
            key = (-v, b.san(mv))
            if best is None or key < best[0]: best = (key, mv, kk, r, way)
        _, mv, kk, r, way = best
        if way and push is None: first_push = (b.fullmove_number, way)
        lab2 = lab if not (push is None and lab.startswith("2.")) else "1.2, then " + lab
        san = b.san(mv); b.push(mv); push = way
        if b.is_game_over(): out.append((san, lab2, "")); break
        reps = list(b.legal_moves)
        rep = max(reps, key=lambda m: length[k.state_of(b.copy(stack=False) if False else (lambda bb: (bb.push(m), bb)[1])(b.copy()), push)])
        out.append((san, lab2, b.san(rep))); b.push(rep)
    return out, first_push
def pgn(fen, title):
    out, fp = play(fen)
    s = f'[Event "{title}"]\n[FEN "{fen}"]\n\n'
    for i, (w, lab, bl) in enumerate(out, 1):
        s += f"{i}. {w} {{{lab}}} " + (f"{i}... {bl} " if bl else "")
    n, way = fp
    print(s + "1-0", f"\n-- push begins move {n}: {way[2]} push, corner {CORN[(way[0], way[1])]}, {len(out)} moves\n")
for fen, t in [(l.split("|")[0], l.split("|")[1]) for l in sys.argv[1:]]:
    pgn(fen, t)
