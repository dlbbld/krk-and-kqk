"""Reanalysis R5: controls for the KRK-specific audits that the toy controls do
not exercise (starred rule "applies but supplies no move", several moves,
labelled gaps of 'play MR1' / 'R2 step 2').  These use *constructed* method
memories on every KRK board with White to move; most of these (board, memory)
pairs are NOT reachable by the method.  They test the audit code, not the
method, and say nothing about the measured result.

Two audit implementations are compared on each constructed node:
  A  the committed harness adapter (krk_adapter.KRKAdapter.white_audit, with
     its observation hook on rule_cands);
  B  the independent re-derivation in independent_check.py (dispatch order +
     own condition code, no hook).

  PYTHONPATH=<python-chess> python3 /work/stage2/reanalysis/audit_controls.py
"""
import collections
import sys

sys.path.insert(0, '/work/stage2/harness')
sys.path.insert(0, '/work/stage2/reanalysis')
import chess  # noqa: E402

import exhaust_core as core  # noqa: E402
import krk_adapter as ka  # noqa: E402
import independent_check as ic  # noqa: E402

ic.km = ka.km           # same frozen module object; B uses no hook state
km = ka.km
AD = ka.KRKAdapter(hook=True)
from dataclasses import replace  # noqa: E402

cnt = collections.Counter()
ex = {}
disagree = []


def check(board, st, tag):
    try:
        cands = AD.candidates(board, st)
        gap = None
    except km.InstructionGap as g:
        cands, gap = [], g
    a = AD.white_audit(board, st, cands, gap)
    a_multi = bool(cands) and len(cands) > 1 and cands[0].rule in ka.STARRED
    b_none = []
    if cands:
        for r in ic.consulted_before(st, cands[0].rule, cands[0].state):
            if r in ic.STARRED and ic.starred_condition_holds(board, r, cands[0].state):
                b_none.append(r)
    b_multi = bool(cands) and len(cands) > 1 and cands[0].rule in ic.STARRED
    if gap is None:
        a_cmp = sorted({r for f, r, _ in a if f == core.ONE_NONE})
        if a_cmp != sorted(set(b_none)) or a_multi != b_multi:
            disagree.append((tag, board.fen(), st.describe(), a_cmp, b_none, a_multi, b_multi))
    for r in sorted({r for f, r, _ in a if f == core.ONE_NONE}):
        cnt[f'{tag}: one_move_claim_none {r}'] += 1
        ex.setdefault(f'{tag}: one_move_claim_none {r}', (board.fen(), st.describe(),
                                                         cands[0].rule if cands else ('gap ' + gap.rule)))
    if a_multi:
        cnt[f'{tag}: one_move_claim_several {cands[0].rule}'] += 1
        ex.setdefault(f'{tag}: one_move_claim_several {cands[0].rule}',
                      (board.fen(), st.describe(), [c.move.uci() for c in cands]))
    if gap is not None:
        cnt[f'{tag}: gap {gap.rule}'] += 1
        ex.setdefault(f'{tag}: gap {gap.rule}', (board.fen(), st.describe(), gap.detail))
    cnt[tag + ': nodes'] += 1


for bk, wk, fen in ic.starts():
    b = chess.Board(fen)
    cg = km.the_cage(b)
    if cg is not None:
        check(b, km.State(next=('rule', 'R1')), 'constructed rule R1')
        if km.connected(b) and len(cg.kinds()) == 1:
            try:
                fin = km.determine_fin(b, 'audit control')
            except km.InstructionGap:
                fin = None
            if fin is not None:
                first = 'FR1' if fin.family == 'rank' else 'FF1'
                check(b, km.State(next=('rule', first), fin=fin), 'constructed rule ' + first[:2] + '1')
                mr = 'MR1' if fin.family == 'rank' else 'MF1'
                check(b, km.State(next=('only', mr), fin=fin), 'constructed only ' + mr[:2] + '1')

for k in sorted(cnt):
    print(f'{cnt[k]:7d}  {k}')
print('examples:')
for k in sorted(ex):
    print('  ', k, '->', ex[k])
print('A/B disagreements:', len(disagree))
for d in disagree[:20]:
    print('  ', d)
fired = any('one_move_claim_none' in k for k in cnt)
print('AUDIT CONTROLS:', 'audit fired on constructed states' if fired else 'audit never fired',
      '; implementations agree' if not disagree else '; IMPLEMENTATIONS DISAGREE')
sys.exit(0 if fired and not disagree else 1)
