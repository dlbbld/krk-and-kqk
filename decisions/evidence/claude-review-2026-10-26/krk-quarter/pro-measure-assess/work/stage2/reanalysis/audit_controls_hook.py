"""Reanalysis R5b: second audit control, separate from R5 (audit_controls.py,
whose log is kept).  R5 fired only the gap form of the starred "supplies no
move" audit.  This control enters starred rules *directly* with constructed
memories, so that the hook form ("condition holds, rule gives nothing, the
selector moves on to a later rule") can fire:

  ('rule','R3')            on every board with a rook quarter cage
  ('rule','FR4'/'FF4')     and ('rule','FR5'/'FF5') with every finishing-square
                           set that the frozen determine_fin produces, on every
                           board with Black's king on that corner's lines
  ('rule','MR1'/'MF1'), ('rule','MR2'/'MF2') likewise, on every board with
                           Black's king on the target corner or its neighbour

Constructed (board, memory) pairs are generally unreachable; this tests the
audit code (A = committed adapter with hook, B = independent re-derivation),
not the method.

  PYTHONPATH=<python-chess> python3 /work/stage2/reanalysis/audit_controls_hook.py
"""
import collections
import sys

sys.path.insert(0, '/work/stage2/harness')
sys.path.insert(0, '/work/stage2/reanalysis')
import chess  # noqa: E402

import exhaust_core as core  # noqa: E402
import krk_adapter as ka  # noqa: E402
import independent_check as ic  # noqa: E402

ic.km = ka.km
km = ka.km
AD = ka.KRKAdapter(hook=True)

cnt = collections.Counter()
ex = {}
disagree = []


def check(board, st, tag):
    try:
        cands = AD.candidates(board, st)
        gap = None
    except km.InstructionGap as g:
        cands, gap = [], g
    except Exception as e:      # noqa: BLE001  (constructed memory may be meaningless)
        cnt[f'{tag}: selector exception {type(e).__name__}'] += 1
        return
    a = AD.white_audit(board, st, cands, gap)
    a_none = sorted({r for f, r, _ in a if f == core.ONE_NONE})
    b_none = []
    if cands:
        for r in ic.consulted_before(st, cands[0].rule, cands[0].state):
            if r in ic.STARRED and ic.starred_condition_holds(board, r, cands[0].state):
                b_none.append(r)
    if gap is None and a_none != sorted(set(b_none)):
        disagree.append((tag, board.fen(), st.describe(), a_none, b_none))
    for r in a_none:
        k = f'{tag}: one_move_claim_none {r}' + (' (with gap)' if gap else ' (selector moved on)')
        cnt[k] += 1
        ex.setdefault(k, (board.fen(), st.describe(), cands[0].rule if cands else 'gap ' + gap.rule))
    if cands and len(cands) > 1 and cands[0].rule in ka.STARRED:
        k = f'{tag}: one_move_claim_several {cands[0].rule}'
        cnt[k] += 1
        ex.setdefault(k, (board.fen(), st.describe(), [c.move.uci() for c in cands]))
    cnt[tag + ': nodes'] += 1


boards = [chess.Board(fen) for _, _, fen in ic.starts()]
fins = set()
for b in boards:
    cg = km.the_cage(b)
    if cg is not None:
        check(b, km.State(next=('rule', 'R3')), 'constructed rule R3')
        if km.connected(b) and len(cg.kinds()) == 1:
            try:
                fins.add(km.determine_fin(b, 'audit control'))
            except km.InstructionGap:
                pass
print('distinct finishing-square sets:', len(fins))
for fin in sorted(fins, key=repr):
    fam = 'R' if fin.family == 'rank' else 'F'
    for b in boards:
        bk = b.king(chess.BLACK)
        on_lines = chess.square_file(bk) == chess.square_file(fin.corner) or \
            chess.square_rank(bk) == chess.square_rank(fin.corner)
        if on_lines:
            for r in ('4', '5'):
                check(b, km.State(next=('rule', f'F{fam}{r}'), fin=fin), f'constructed rule F{fam}{r}')
        if bk in (fin.corner, fin.other):
            for r in ('1', '2'):
                check(b, km.State(next=('rule', f'M{fam}{r}'), fin=fin), f'constructed rule M{fam}{r}')

for k in sorted(cnt):
    print(f'{cnt[k]:7d}  {k}')
print('examples:')
for k in sorted(ex):
    print('  ', k, '->', ex[k])
print('A/B disagreements (nodes without gap):', len(disagree))
for d in disagree[:20]:
    print('  ', d)
fired = any('selector moved on' in k for k in cnt)
print('AUDIT CONTROLS (hook form):', 'fired' if fired else 'NEVER FIRED',
      '; implementations agree' if not disagree else '; IMPLEMENTATIONS DISAGREE')
sys.exit(0 if fired and not disagree else 1)
