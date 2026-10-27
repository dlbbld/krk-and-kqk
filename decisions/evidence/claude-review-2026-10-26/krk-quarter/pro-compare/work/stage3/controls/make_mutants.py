"""Harness controls: write mutated COPIES of the frozen selector so that the
comparison harness must report known kinds of mismatch. The frozen
/work/src/krk_method.py is only read. Each replacement must match exactly once.
"""
import hashlib
import os
import sys

SRC = '/work/src/krk_method.py'
OUT = sys.argv[1]

MUTANTS = {
    # drop C4 candidates that give check -> White candidate sets differ
    'm1_candidates': ("            if on_line and kdist(t, bk) > 1:\n",
                      "            if on_line and kdist(t, bk) > 1 and not after(board, m).is_check():\n",
                      ['white_candidates']),
    # relabel R2 step 2 -> rule labels differ
    'm2_rule_label': ("        label = 'R2 step 2' if rule == 'R2b' else rule\n",
                      "        label = 'R2 step two' if rule == 'R2b' else rule\n",
                      ['white_rule']),
    # MR2/MF2 continuation 'continue with' instead of 'play' -> successor memory class differs
    'm3_successor_memory': ("                    add(m, ('only', 'MR1' if fam == 'rank' else 'MF1'))\n",
                            "                    add(m, ('rule', 'MR1' if fam == 'rank' else 'MF1'))\n",
                            ['successor_memory_black_node', 'memory_class_white']),
    # remembered final targets swapped -> target memory differs
    'm4_target_memory': ("    return Fin(family, tc, frt, fkt, other)\n",
                         "    return Fin(family, tc, fkt, frt, other)\n",
                         ['target_memory']),
    # R4 raises a labelled gap -> mine gap
    'm5_gap': ("            if (F(t) == F(wk) or R(t) == R(wk)) and guarded_by(t, rook):\n                add(m, ('rule', 'R1'))\n",
               "            if (F(t) == F(wk) or R(t) == R(wk)) and guarded_by(t, rook):\n                raise InstructionGap('R4', fen, 'control mutant')\n",
               ['mine_gap_or_error']),
}

src = open(SRC).read()
os.makedirs(OUT, exist_ok=True)
for name, (old, new, expect) in MUTANTS.items():
    n = src.count(old)
    assert n == 1, (name, n)
    body = src.replace(old, new)
    p = os.path.join(OUT, name + '.py')
    with open(p, 'w') as f:
        f.write(body)
    print(name, hashlib.sha256(body.encode()).hexdigest(), 'expect', ','.join(expect))
