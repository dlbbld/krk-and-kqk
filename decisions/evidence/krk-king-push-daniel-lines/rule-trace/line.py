"""Print the longest method game (SAN tie-break) from a position given as start FEN + SAN moves; first White move may be forced."""
import sys
import chess
import common
from common import kp
import longest
_, length, _ = common.solved()
START = "8/8/8/8/8/8/2k5/K2R4 w - - 0 1"


def show(moves):
    b = chess.Board(START)
    for m in moves.split():
        b.push_san(m)
    if b.turn == chess.BLACK:
        # list Black replies with remaining length
        prev = b.copy(); prev.pop()
        out = []
        for reply in b.legal_moves:
            b2 = b.copy(); b2.push(reply)
            out.append((b.san(reply), length[kp.state_of(b2, None)]))
        print(moves, "replies (remaining after reply):", sorted(out, key=lambda x: -x[1]))
        return
    s = kp.state_of(b, None)
    seq = []
    st = s
    while True:
        label, (k, r, w, bl) = longest.step(st)
        board = kp.position(*st[:3])
        mv = chess.Move(st[0], k) if k != st[0] else chess.Move(st[1], r)
        san = board.san(mv); board.push(mv)
        seq.append(f"{san}[{label}]" + (f" {board.san(chess.Move(st[2], bl))}" if bl is not None else ""))
        if bl is None:
            break
        st = (k, r, bl, w)
    print(moves, "->", length[s], ":", " ".join(seq))


for arg in sys.argv[1:]:
    show(arg)
