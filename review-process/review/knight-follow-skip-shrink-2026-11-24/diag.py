"""Diagonal-first reading of the adjacent rank-or-file move, read from the reading-G graph (KF_SKIP=7).
Q1: is a diagonal queen move to an adjacent rank or file always a smaller cage than an orthogonal one?
Q2: taking a diagonal move whenever there is one, is the queen on White's next move at knight
distance or able to move to it?
Usage: python3 diag.py <graph of KF_SKIP=7>"""
import sys, collections
nodes={}; edges=collections.defaultdict(list)
for line in open(sys.argv[1]):
    f=line.rstrip('\n').split('\t')
    if f[0]=='node': nodes[f[1]]=(f[2]=='1',f[5])
    elif f[0]=='edge': edges[f[1]].append((f[3],f[4],f[5],f[6]))
A='2.1 Shrink as much as possible'
def pieces(fen):
    out={}; r=7
    for row in fen.split()[0].split('/'):
        c=0
        for ch in row:
            if ch.isdigit(): c+=int(ch)
            else: out[ch]=(c,r); c+=1
        r-=1
    return out['K'],out['Q'],out['k']
def sq(s): return (ord(s[0])-97,int(s[1])-1)
def size(q,k):   # the cage as the controller counts it: interior, both walls and the queen's square
    w=(7-q[0]) if k[0]>q[0] else q[0]
    h=(7-q[1]) if k[1]>q[1] else q[1]
    return (w+1)*(h+1), w*h
def kd(q,k): return sorted((abs(q[0]-k[0]),abs(q[1]-k[1])))==[1,2]
def corner(k): return k[0] in (0,7) and k[1] in (0,7)
E=[n for n in nodes if nodes[n][0] and any(l==A for *_,l in edges[n])]
print('positions meeting the entry condition with an adjacent-line move:',len(E))
both=diag_only=orth_only=0
allsmaller=bestsmaller=besttie=bestlarger=0; ex_larger=[]; ex_notall=[]
inward_only=0; outward=0; ex_out=[]
q2=collections.Counter(); q2pos_fail=set(); ex_fail=[]; q2orth=collections.Counter(); q2all=collections.Counter()
nmoves=collections.Counter()
for n in E:
    K,Q,k=pieces(nodes[n][1])
    cand={}
    for mv,r,to,l in edges[n]:
        if l==A: cand.setdefault(mv,[]).append((r,to))
    d=[m for m in cand if abs(sq(m[2:])[0]-Q[0])==abs(sq(m[2:])[1]-Q[1])]
    o=[m for m in cand if m not in d]
    for m in d:
        t=sq(m[2:])
        if abs(t[0]-k[0])>abs(Q[0]-k[0]) or abs(t[1]-k[1])>abs(Q[1]-k[1]):
            outward+=1
            if len(ex_out)<3: ex_out.append((nodes[n][1],m))
    if d and o:
        both+=1
        ds=[size(sq(m[2:]),k)[0] for m in d]; os=[size(sq(m[2:]),k)[0] for m in o]
        if max(ds)<min(os): allsmaller+=1
        elif len(ex_notall)<3: ex_notall.append((nodes[n][1],d,ds,o,os))
        if min(ds)<min(os): bestsmaller+=1
        elif min(ds)==min(os): besttie+=1
        else:
            bestlarger+=1
            if len(ex_larger)<3: ex_larger.append((nodes[n][1],d,ds,o,os))
    elif d: diag_only+=1
    else: orth_only+=1
    chosen=d if d else o
    nmoves[len(chosen)]+=1
    def outcome(to):
        if to=='-': return 'mate'
        K2,Q2,k2=pieces(nodes[to][1]); labs={l for *_,l in edges[to]}
        if not edges[to]: return 'no move (Black in corner, no lock square in reach)' if corner(k2) else 'no move'
        lab=sorted(labs)[0]
        if lab.startswith('3.6'): return 'king waiting move, queen at knight distance' if kd(Q2,k2) else 'king waiting move, queen NOT at knight distance'
        return lab
    for group,counter in ((chosen,q2),(o if d else [],q2orth),(list(cand),q2all)):
        for m in group:
            for r,to in cand[m]:
                oc=outcome(to); counter[oc]+=1
                if counter is q2 and ('NOT' in oc or oc.startswith('no move')):
                    q2pos_fail.add(n)
                    if len(ex_fail)<4: ex_fail.append((nodes[n][1],m,r,oc))
print('with diagonal and orthogonal moves:',both,' diagonal only:',diag_only,' orthogonal only:',orth_only)
print('Q1 among positions with both: every diagonal smaller than every orthogonal:',allsmaller,
      '| smallest diagonal smaller:',bestsmaller,'equal:',besttie,'larger:',bestlarger)
print('   examples not all smaller:',ex_notall); print('   examples smallest diagonal larger:',ex_larger)
print('diagonal moves that move one wall away from Black:',outward,ex_out)
print('number of moves the diagonal-first rule permits:',sorted(nmoves.items()))
print('Q2 diagonal-first, next White move by move-and-reply pair:')
for k_,v in sorted(q2.items()): print('  ',v,k_)
print('   positions with a failing reply:',len(q2pos_fail),ex_fail)
print('for comparison, every adjacent-line move (reading G):')
for k_,v in sorted(q2all.items()): print('  ',v,k_)
print('orthogonal moves set aside by diagonal-first:')
for k_,v in sorted(q2orth.items()): print('  ',v,k_)

# further counts
def fails(n,m,cand):
    return any(to!='-' and not edges[to] for r,to in cand[m])
incorner=0; nosafe=0; ex_nosafe=[]; small_fail=0; diag_is_small=0; diag_pos=0; safe_diag_exists=0; diagfailpos=0
allfail=0
for n in E:
    K,Q,k=pieces(nodes[n][1])
    if corner(k): incorner+=1
    cand={}
    for mv,r,to,l in edges[n]:
        if l==A: cand.setdefault(mv,[]).append((r,to))
    if any(fails(n,m,cand) for m in cand): allfail+=1
    if all(fails(n,m,cand) for m in cand):
        nosafe+=1
        if len(ex_nosafe)<3: ex_nosafe.append(nodes[n][1])
    s={m:size(sq(m[2:]),k)[0] for m in cand}; mn=min(s.values())
    if any(fails(n,m,cand) for m in cand if s[m]==mn): small_fail+=1
    d=[m for m in cand if abs(sq(m[2:])[0]-Q[0])==abs(sq(m[2:])[1]-Q[1])]
    if d:
        diag_pos+=1
        if min(s[m] for m in d)==mn: diag_is_small+=1
print('entry positions with Black already in a corner:',incorner)
print('positions where some adjacent-line move can fail:',allfail,' where every one can fail:',nosafe,ex_nosafe)
print('positions where a smallest-cage adjacent-line move can fail:',small_fail)
print('positions with a diagonal move:',diag_pos,' where a diagonal move gives the smallest cage of the adjacent-line moves:',diag_is_small)
noc=[n for n in nodes if nodes[n][0] and not any(l==A for *_,l in edges[n])]
c=collections.Counter()
for n in noc:
    K,Q,k=pieces(nodes[n][1]); labs=sorted({l for *_,l in edges[n]})
    if not edges[n]: c['no move, corner' if corner(k) else 'no move']+=1
    elif labs[0].startswith('3.6') and not kd(Q,k): c['king waiting move, not at knight distance']+=1
print('starts in phase three without an adjacent-line move:',dict(c))
# split by Black's king in a corner at entry
for want in (False,True):
    c=collections.Counter(); pos=0; failpos=0; lockreach=0
    for n in E:
        K,Q,k=pieces(nodes[n][1])
        if corner(k)!=want: continue
        pos+=1
        cand={}
        for mv,r,to,l in edges[n]:
            if l==A: cand.setdefault(mv,[]).append((r,to))
        d=[m for m in cand if abs(sq(m[2:])[0]-Q[0])==abs(sq(m[2:])[1]-Q[1])]
        bad=False
        for m in (d or list(cand)):
            for r,to in cand[m]:
                if to=='-': c['mate']+=1
                elif not edges[to]: c['no move']+=1; bad=True
                else:
                    K2,Q2,k2=pieces(nodes[to][1]); lab=sorted({l for *_,l in edges[to]})[0]
                    c[lab if not lab.startswith('3.6') else lab+(' at kd' if kd(Q2,k2) else ' NOT at kd')]+=1
        failpos+=bad
        if want:
            cx,cy=k; locks=[(cx+(3 if cx==0 else -3),cy+(1 if cy==0 else -1)),(cx+(1 if cx==0 else -1),cy+(3 if cy==0 else -3))]
            def reach(a,b): return a!=b and (a[0]==b[0] or a[1]==b[1] or abs(a[0]-b[0])==abs(a[1]-b[1]))
            lockreach+=any(reach(Q,l) for l in locks)
    print('Black in corner at entry' if want else 'Black off the corners at entry',pos,'positions; with a failing reply',failpos, '; lock square in line (corner entries)',lockreach, sorted(c.items()))
