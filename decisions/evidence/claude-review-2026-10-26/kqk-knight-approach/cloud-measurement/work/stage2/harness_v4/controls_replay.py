"""Witness replay control (v4, added after controls.py; no harness source changed).

Replays engine witness lines with ONE persistent frozen Method object, exactly as
src/play.py does (no adapter memory reconstruction), checking that every White
move is among Method.choose's candidates, every Black move is legal, and the
claimed outcome (mate / third occurrence of a board) really happens.
Run: python3 stage2/harness_v4/controls_replay.py  (writes controls_replay_result.txt)
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine as E                      # noqa: E402
from engine import Graph                # noqa: E402
from kqk_adapter import KQKAdapter, sqt  # noqa: E402
import kqk_mechanics as M               # noqa: E402
import kqk_method as K                  # noqa: E402

lines, fails = [f"harness v4 witness-replay controls, {time.strftime('%Y-%m-%d %H:%M:%S %Z')}"], []


def replay(fen, phase, mode, strict, edges, g, ad):
    """Returns (ok, detail, board_counts_with_memory)."""
    p = M.from_fen(fen)
    m = K.Method(strict_star=strict)
    m.phase, m.mode = phase, mode
    seen = {}
    def mark(pos):
        key = (pos.wk, pos.wq, pos.bk, pos.white_to_move)
        seen[key] = seen.get(key, 0) + 1
        return seen[key]
    mark(p)
    maxocc = 1
    for e in edges:
        v = g.esrc[e]
        lab, c = g.label[e], g.child[e]
        if p.white_to_move:
            d = m.choose(p)
            piece = "Q" if lab < 64 else "K"
            mv = M.Move(piece, p.wq if piece == "Q" else p.wk, sqt(lab % 64))
            if mv not in d.candidates:
                return False, f"{mv} not a candidate at {p.fen()}", maxocc
            pa = M.apply_white(p, mv)
            m.after_white(d, mv, p, pa)
            st = M.black_status(pa)
            if c == E.MATE:
                return st == "mate", f"mate claimed, status {st}", maxocc
            p = pa
        else:
            to = sqt(lab)
            if to not in M.black_king_destinations(p):
                return False, f"illegal Black move at {p.fen()}", maxocc
            p = M.apply_black(p, to)
            m.after_black(p)
        maxocc = max(maxocc, mark(p))
    return True, "line ends without mate", maxocc


def build(fen, phase, mode, strict):
    ad = KQKAdapter(strict_star=strict, start_positions=[(fen, phase, mode)])
    g = Graph(ad, log=lambda *a: None)
    g.build()
    g.analyse()
    return g, ad


# 1. real memory cycle (positions.md P3, default reading): cycle twice => third occurrence
fen, phase, mode = "8/8/6Q1/8/8/7K/8/k7 w - - 0 1", "P3", ("rule", "F1")
g, ad = build(fen, phase, mode, False)
cyc_nodes = [v for v in range(g.n) if g.own[v] & E.F_CYCLE and g.side[v] == 0]
v = cyc_nodes[0]
path = g.line_to(v)
edges = [e for _, e in path[1:]]
cyc = g.cycle_witness(v)
ok, detail, occ = replay(fen, phase, mode, False, edges + cyc + cyc, g, ad)
good = ok and occ >= 3
lines.append(f"[{'PASS' if good else 'FAIL'}] P3 memory cycle replayed twice: max board occurrences {occ} ({detail})")
if not good:
    fails.append("cycle replay")

# 2. longest mating lines of the five game starts replay to mate with the persistent Method
for fen in ["8/8/8/4k3/8/8/8/3QK3 w - - 0 1", "8/8/2k5/8/8/5K2/8/Q7 w - - 0 1", "k7/8/1Q6/1K6/8/8/8/8 w - - 0 1",
            "8/8/8/8/8/1k6/8/K1Q5 w - - 0 1", "8/8/8/8/8/6K1/7Q/5k2 w - - 0 1"]:
    for strict in (False, True):
        g, ad = build(fen, None, ("start",), strict)
        s, f, L, wn = g.start_results()[0]
        edges = g.longest_mating_line(s)
        nwhite = sum(1 for e in edges if g.side[g.esrc[e]] == 0)
        ok, detail, occ = replay(fen, None, ("start",), strict, edges, g, ad)
        good = ok and nwhite == L
        lines.append(f"[{'PASS' if good else 'FAIL'}] longest line {fen} ({'strict' if strict else 'default'}): "
                     f"L={L}, replayed {nwhite} White moves, {detail}")
        if not good:
            fails.append(f"longest {fen}")
lines.append(f"RESULT: {'ALL REPLAY CONTROLS PASSED' if not fails else 'FAILED: ' + ', '.join(fails)}")
print("\n".join(lines))
open(os.path.join(HERE, "controls_replay_result.txt"), "w").write("\n".join(lines) + "\n")
sys.exit(1 if fails else 0)
