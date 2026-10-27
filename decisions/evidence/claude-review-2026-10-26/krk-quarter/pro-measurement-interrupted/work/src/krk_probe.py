"""List every candidate the method allows in one position.

  python3 /work/src/krk_probe.py "FEN" [NEXT]
NEXT is the remembered continuation, e.g. enter:0 (default, method start),
rule:R1, rule:B1, enter:3.  For rule:FR*/FF*/MR*/MF* the finishing squares
are determined from the given position (they must be determinable there).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
from dataclasses import replace
from krk_method import (State, InstructionGap, candidates, the_cage,
                        determine_fin, after)


def probe(fen, nxt='enter:0', out=print):
    b = chess.Board(fen)
    kind, val = nxt.split(':')
    st = State(next=(kind, int(val) if kind in ('enter', 'task') else val))
    if kind == 'rule' and val[0] in 'FM':
        st = replace(st, fin=determine_fin(b, 'probe'))
    cg = the_cage(b)
    out(f"FEN {fen}  memory {st.describe()}  cage {cg.describe() if cg else '-'}")
    try:
        cs = candidates(b, st)
    except InstructionGap as g:
        out(f"  {g}")
        return None
    for c in sorted(cs, key=lambda c: c.move.uci()):
        a = after(b, c.move)
        tag = ' CHECKMATE' if a.is_checkmate() else (' STALEMATE' if a.is_stalemate() else '')
        out(f"  {b.san(c.move):6} [{c.rule}] cont={c.cont} {c.note}{tag}")
    return cs


if __name__ == '__main__':
    probe(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'enter:0')
