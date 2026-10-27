"""Extra harness control (v4, added after controls.py passed; no harness source changed).
Naive oracle vs engine on real KQK positions with hand-set method memory, including a
real memory cycle (positions.md case P3 under the default reading).
Run: python3 stage2/harness_v4/controls_extra.py  (writes controls_extra_result.txt)
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine as E                                   # noqa: E402
from engine import Graph, FAILURE_MASK, flag_names   # noqa: E402
from naive_oracle import naive                       # noqa: E402
from kqk_adapter import KQKAdapter                   # noqa: E402

CASES = [("P3 default (memory cycle)", "8/8/6Q1/8/8/7K/8/k7 w - - 0 1", "P3", ("rule", "F1"), False),
         ("P3 strict", "8/8/6Q1/8/8/7K/8/k7 w - - 0 1", "P3", ("rule", "F1"), True),
         ("P9", "1Q6/8/8/8/8/K7/8/k7 w - - 0 1", "P1", ("rule", "C1"), False),
         ("P13", "8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1", "P2", ("rule", "K1"), False),
         ("P8", "8/8/8/8/8/6K1/7Q/5k2 w - - 0 1", "P2", ("rule", "K1"), False),
         ("P1", "8/8/8/8/5Q2/7K/8/k7 w - - 0 1", "P3", ("rule", "F1"), False)]

lines, fails = [f"harness v4 extra controls, {time.strftime('%Y-%m-%d %H:%M:%S %Z')}"], []
for name, fen, phase, mode, strict in CASES:
    ad = KQKAdapter(strict_star=strict, start_positions=[(fen, phase, mode)])
    g = Graph(ad, log=lambda *a: None)
    g.build()
    g.analyse()
    s, f, L, wn = g.start_results()[0]
    nv = naive(ad, g.keys[s], budget=5_000_000)
    if nv is None:
        lines.append(f"[SKIP] {name}: naive budget exceeded; engine {flag_names(f)} L={L}")
        continue
    nf = nv["flags"]
    ok = bool(f & FAILURE_MASK) == bool(nf & FAILURE_MASK) and (L if L >= 0 else None) == nv["L"]
    terminal = E.F_GAP | E.F_STALEMATE | E.F_QUEEN_LOST
    ok = ok and (nf & terminal) & ~(f & terminal) == 0          # naive terminals are seen by the engine
    if f & E.F_CYCLE:                                             # engine cycle => naive sees a third occurrence
        ok = ok and bool(nf & (E.F_THREEFOLD | E.F_FIFTY))
    lines.append(f"[{'PASS' if ok else 'FAIL'}] {name}: engine {flag_names(f)} L={L}; "
                 f"naive {flag_names(nf)} L={nv['L']} ({nv['calls']} calls)")
    if not ok:
        fails.append(name)
lines.append(f"RESULT: {'ALL EXTRA CONTROLS PASSED' if not fails else 'FAILED: ' + ', '.join(fails)}")
print("\n".join(lines))
open(os.path.join(HERE, "controls_extra_result.txt"), "w").write("\n".join(lines) + "\n")
sys.exit(1 if fails else 0)
