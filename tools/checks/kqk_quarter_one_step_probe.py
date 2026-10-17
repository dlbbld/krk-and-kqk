import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'tools/checks'))
import kqk_quarter_document_model as m
m.TABLE=m.finish_table(Path('docs/methods/kqk-quarter-board-method.md').read_text(encoding='utf-8'))
original=m.three
counters={"one_step_candidates":0,"crossing_candidates":0}
def one_step(k,q,b,legal,gaps):
    candidates=[]
    for move in m.queen_moves(k,legal):
        nq=move[1]
        if m.dist(q,nq)!=1:continue
        cage=m.cage(k,nq,b,True)
        if cage and m.one_line(cage) and not m.forbidden(nq,b):
            candidates.append((move,m.size(cage)))
            counters['one_step_candidates']+=1
            counters['crossing_candidates']+=not m.same_side(q,nq,b)
    if candidates:
        minimum=min(size for _,size in candidates)
        return 'R1',[move for move,size in candidates if size==minimum],('R1c',)
    saved=m.VARIANT
    m.VARIANT=saved|{'no-R1'}
    try:return original(k,q,b,legal,gaps)
    finally:m.VARIANT=saved
m.three=one_step
oldfour=m.four
line_examples=set()
def inspect_l1(k,q,b,legal,gaps):
    result=oldfour(k,q,b,legal,gaps)
    if result[0]=='L1':
        for nk,nq in result[1]:
            if m.fr(nq)[0]==m.fr(b)[0] or m.fr(nq)[1]==m.fr(b)[1]:
                line_examples.add((k,q,b,nq,m.mate(nk,nq,b)))
    return result
m.four=inspect_l1
print('Testing all legal starts: approved B2 exit plus one-square R1 experiment.',flush=True)
result=m.measure()
result['experiment']='R1 only one queen square, orthogonal or diagonal; B2 conditional exit adopted; no other changes.'
result['local_counts']=counters
result['L1_landing_on_black_line_examples']=[{'king':m.name(k),'queen':m.name(q),'black':m.name(b),'destination':m.name(nq),'mate':mate} for k,q,b,nq,mate in sorted(line_examples)[:8]]
Path('target/kqk-quarter-one-step-results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2),flush=True)
assert result['mating_starts']==result['starts']==144508 and not result['gaps'] and not result['problems']
assert not counters['crossing_candidates']
