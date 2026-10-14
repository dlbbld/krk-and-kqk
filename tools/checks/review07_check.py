"""Historical independent model of the KQK instructions after the F4 adoption.

**This is not a check of today's method.** It models the rules at runtime source
`296768064c0f1e99` at commit 3660e4f, where it independently matched 171,108
reachable KQK instruction states and 474,760 White choices, as
`decisions/kqk-f4-adoption.md` records. The rules have changed since,
so against a later build it asserts on a rule-and-move mismatch; the guard below
refuses such a build rather than letting the failure look like a defect in the
current method.

For the current method use `tests/evidence_harness.py`, which replays the whole
exported graph, and `target/release/kqk_daniel audit`. To reproduce this model's
measurement, use commit 3660e4f and its original checker and method document.
The release 0.2.0 measurement used the different checker stored at that tag.

Requires python-chess and a release KQK build.
"""
from pathlib import Path
from functools import lru_cache
import chess, re, subprocess

import argparse, tempfile

parser = argparse.ArgumentParser(description='Compare every KQK instruction choice and phase independently.')
parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
local = parser.parse_args().root
scratch = tempfile.TemporaryDirectory(prefix='kqk-instructions-')
executable = str(local/'target/release/kqk_daniel')
source = subprocess.check_output([executable, 'build-id'], text=True).strip()
if source != '296768064c0f1e99':
    raise SystemExit(
        f'Historical model of the F4-adoption KQK rules: this build is {source}, '
        'not 296768064c0f1e99. Use commit 3660e4f to reproduce it. For the '
        'current method run tests/evidence_harness.py and kqk_daniel audit.')
graph = Path(scratch.name) / 'graph.tsv'
with graph.open('w') as output:
    subprocess.run([executable, 'graph'], stdout=output, check=True)

def board_at(k,q,b,turn=True):
    board=chess.Board(None)
    for square,piece in [(k,chess.Piece(chess.KING,True)),(q,chess.Piece(chess.QUEEN,True)),(b,chess.Piece(chess.KING,False))]:board.set_piece_at(square,piece)
    board.turn=turn
    return board
def xy(s):return s%8,s//8
def kingdist(a,b):return chess.square_distance(a,b)
def taxidist(a,b):return abs(a%8-b%8)+abs(a//8-b//8)
def knight(a,b):return sorted((abs(a%8-b%8),abs(a//8-b//8)))==[1,2]
def edge(s):return s%8 in (0,7) or s//8 in (0,7)
def corner(s):return s%8 in (0,7) and s//8 in (0,7)
def rectangle(q,b):
    x,y=xy(q);bx,by=xy(b)
    if x==bx or y==by:return None
    return (0,x) if bx<x else (x,7), (0,y) if by<y else (y,7)
def inside(s,rect):return rect[0][0]<=s%8<=rect[0][1] and rect[1][0]<=s//8<=rect[1][1]
@lru_cache(None)
def black_options(k,q,b):
    board=board_at(k,q,b,False)
    return tuple((m.to_square,board.is_capture(m)) for m in board.legal_moves),board.is_check()
@lru_cache(None)
def cage(k,q,b):
    rect=rectangle(q,b)
    if rect is None or inside(k,rect):return None
    if kingdist(q,b)==1 and kingdist(q,k)!=1:return None
    size=(rect[0][1]-rect[0][0])*(rect[1][1]-rect[1][0])
    return size if size>2 else None
@lru_cache(None)
def band(k,q,b):
    if cage(k,q,b) is None:return None
    replies,_=black_options(k,q,b)
    if len(replies)!=1 or replies[0][1]:return None
    other=replies[0][0]
    if taxidist(b,other)!=1 or black_options(k,q,other)[0]!=((b,False),):return None
    c=b if corner(b) else other if corner(other) else None
    if c is None:return None
    other=other if c==b else b
    x,y=xy(c);dx=2 if x==0 else -2;dy=2 if y==0 else -2
    if c%8==other%8:return ((x+dx)+8*y,(x+dx)+8*(other//8),(x+dx)+8*(y+dy))
    return (x+8*(y+dy),(other%8)+8*(y+dy),(x+dx)+8*(y+dy))
def same_side(old,new,b):
    return (old%8>b%8)==(new%8>b%8) and (old//8>b//8)==(new//8>b//8)

def opposition(k,b):
    return corner(b) and ((k%8==b%8 and abs(k//8-b//8)==2) or (k//8==b//8 and abs(k%8-b%8)==2))

def ordinary_phase(k,q,b):
    target=band(k,q,b)
    if target:return 'Mate' if k in target else 'ReachBand'
    if cage(k,q,b) is None:return 'BuildCage'
    return 'ReachFinalCage' if knight(q,b) else 'ReachKnightDistance'

def initial(k,q,b):return 'Quick' if opposition(k,b) else ordinary_phase(k,q,b)

def expected(k,q,b,phase):
    legal=list(board_at(k,q,b).legal_moves)
    def after(m):return (m.to_square,q) if m.from_square==k else (k,m.to_square)
    def is_mate(m):
        replies,check=black_options(*after(m),b)
        return not replies and check
    if phase=='Quick':
        return 'Z1',{m.uci():'Mate' for m in legal if is_mate(m)}
    target=band(k,q,b)
    if phase=='Mate' or target and k in target:
        return 'M1',{m.uci():'Mate' for m in legal if is_mate(m)}
    rect=rectangle(q,b)
    steps=[m for m in legal if m.from_square==k and rect and not inside(m.to_square,rect)]
    if target:
        direct=[m for m in steps if m.to_square in target]
        if direct:return 'T1',{m.uci():'Mate' for m in direct}
        distance=lambda s:min(kingdist(s,t) for t in target)
        closer=[m for m in steps if distance(m.to_square)<distance(k)]
        if closer:return 'T2',{m.uci():'ReachBand' for m in closer}
        return 'T3',{m.uci():'ReachBand' for m in steps if distance(m.to_square)==distance(k)}
    if phase=='BuildCage':phase=ordinary_phase(k,q,b)
    elif phase=='ReachKnightDistance' and knight(q,b):phase='ReachFinalCage'
    def result(label,moves,next_phase=None):
        choices={}
        for m in moves:
            nk,nq=after(m);following=next_phase or phase
            if label=='C1':following='ReachKnightDistance'
            if band(nk,nq,b):following=ordinary_phase(nk,nq,b)
            choices[m.uci()]=following
        return label,choices
    queens=[m for m in legal if m.from_square==q and cage(k,m.to_square,b) is not None
            and (kingdist(m.to_square,b)!=1 or kingdist(m.to_square,k)==1)]
    if phase=='BuildCage':
        if queens:return result('C1',queens)
        def empty(s):return any((s%8==e and k%8!=e and b%8!=e) or (s//8==e and k//8!=e and b//8!=e) for e in (0,7))
        to_corner=corner(q) or empty(q)
        return result('C3' if to_corner else 'C2',[m for m in legal if m.from_square==q
                      and kingdist(m.to_square,b)!=1 and (corner(m.to_square) if to_corner else empty(m.to_square))])
    same=[m for m in queens if same_side(q,m.to_square,b)]
    knight_moves=[m for m in same if knight(m.to_square,b)]
    if phase=='ReachKnightDistance':
        if knight_moves:return result('K1',knight_moves,'ReachFinalCage')
        shrinks=[m for m in same if cage(k,m.to_square,b)<cage(k,q,b)]
        smallest=min((cage(k,m.to_square,b) for m in shrinks),default=None)
        return result('K2',[m for m in shrinks if cage(k,m.to_square,b)==smallest])
    assert phase=='ReachFinalCage',phase
    if corner(b):
        edge_distance=lambda s:min(s%8,7-s%8,s//8,7-s//8)
        final_moves=[m for m in queens if taxidist(q,m.to_square)==1
                     and edge_distance(m.to_square)<edge_distance(q)]
        assert len(final_moves)==1,('Corner finish must exist and be unique',k,q,b,final_moves)
        assert band(k,final_moves[0].to_square,b),('Corner step must establish the final cage',k,q,b)
        return result('F1',final_moves)
    if edge(q) and knight(q,b):
        inward=[m for m in queens if not edge(m.to_square) and knight(m.to_square,b)
                and (q%8==m.to_square%8 or q//8==m.to_square//8)]
        assert len(inward)==1,('Inversion must exist and be unique',k,q,b,inward)
        return result('F2',inward)
    queen_choices=[m for m in same if knight(m.to_square,b)]
    if queen_choices:return result('F3',queen_choices)
    return result('F4',steps)

nodes={};edges={};rules={};root_quick=[];source=None
with graph.open() as stream:
    for row in stream:
        f=row.rstrip('\n').split('\t')
        if f[0]=='source':source=f[1]
        elif f[0]=='node':
            i=int(f[1]);board=chess.Board(f[5]);k=board.king(True);q=next(iter(board.pieces(chess.QUEEN,True)));b=board.king(False)
            phase=re.search(r'phase: (.+?) \}',f[6]).group(1)
            nodes[i]=(k,q,b,phase)
            if f[2]=='1':
                assert phase==initial(k,q,b)
                if phase=='Quick':root_quick.append(i)
            assert f[3]=='0' and f[4]!='-',('Unresolved state',f)
        elif f[0]=='edge':
            i=int(f[1]);rules.setdefault(i,set()).add(f[6].split()[0]);edges.setdefault(i,{}).setdefault(f[3],set()).add(None if f[5]=='-' else int(f[5]))
print('Exported current graph:',source,len(nodes),'states',flush=True)
count=0;h1=0;k2_metric_changes=0
follow_sizes={'smaller':0,'equal':0,'larger':0};maximum_follow_increase=0
for i,(k,q,b,phase) in nodes.items():
    label,choices=expected(k,q,b,phase)
    assert rules.get(i,set())=={label},(i,nodes[i],rules.get(i),label)
    assert set(edges[i])==set(choices),(i,nodes[i],set(edges[i]),set(choices))
    if label=='K2':
        def old_size(square):
            rect=rectangle(square,b)
            return (rect[0][1]-rect[0][0]+1)*(rect[1][1]-rect[1][0]+1)
        old_shrinks=[m for m in board_at(k,q,b).legal_moves if m.from_square==q
                     and cage(k,m.to_square,b) is not None and same_side(q,m.to_square,b)
                     and old_size(m.to_square)<old_size(q)]
        smallest=min(old_size(m.to_square) for m in old_shrinks)
        old_choices={m.uci() for m in old_shrinks if old_size(m.to_square)==smallest}
        k2_metric_changes+=old_choices!=set(choices)
    for move,next_phase in choices.items():
        for child in edges[i][move]:
            if child is not None:assert nodes[child][3]==next_phase,(i,move,next_phase,nodes[child])
        destination=chess.Move.from_uci(move).to_square
        if label=='F4':
            assert knight(q,b) and not edge(q),('Reachable F4 geometry',k,q,b)
            assert cage(destination,q,b) is not None,('King march must keep a valid cage',k,q,b,move)
            for child in edges[i][move]:
                assert child is not None and rules[child] in ({'F1'},{'F3'}),('Queen must move after F4',i,move,child)
        if label=='F3':
            difference=cage(k,destination,b)-cage(k,q,b)
            follow_sizes['smaller' if difference<0 else 'larger' if difference>0 else 'equal']+=1
            maximum_follow_increase=max(maximum_follow_increase,difference)
        if label=='F2':
            assert edge(q) and knight(q,b) and not edge(destination)
            assert q%8==destination%8 or q//8==destination//8
            assert cage(k,destination,b)<cage(k,q,b)
            assert taxidist(q,destination) in (2,4)
            h1+=1
        count+=1
print('Instruction alignment:',len(nodes),'states and',count,'White choices agree, including every next phase.',flush=True)
print('K2 states with changed choices from replacing wall-inclusive size:',k2_metric_changes,flush=True)
print('F2 inversions are unique, move two or four squares and strictly shrink for all',h1,'states.',flush=True)
print('F3 Follow cage sizes:',follow_sizes,'maximum increase:',maximum_follow_increase,'squares.',flush=True)
assert len(root_quick)==376
q1_choices = 0
for i in root_quick:
    k,q,b,_=nodes[i];dx=1 if b%8==0 else -1;dy=1 if b//8==0 else -1
    b2=chess.square(b%8+dx,b//8+dy)
    mating_edge = {chess.square(f,b//8) for f in range(8)} if k%8==b%8 else {chess.square(b%8,r) for r in range(8)}
    patterns=[m for m in board_at(k,q,b).legal_moves if m.from_square==q and m.to_square in mating_edge|{b2}
              and black_options(k,m.to_square,b)==((),True)]
    assert patterns,('Missing Z1 mate pattern',nodes[i])
    for targets in edges[i].values():assert targets=={None},('Z1 nonmate',i,targets)
    q1_choices += len(edges[i])
print('Z1:',len(root_quick),'starts,',q1_choices,'choices, all mate in one; both corner patterns verified.',flush=True)

values={i:0 for i,(_,_,_,phase) in nodes.items() if phase!='BuildCage'}
pending=set(nodes)-set(values)
while pending:
    resolved=[]
    for i in pending:
        successors=[child for targets in edges[i].values() for child in targets]
        if all(child is None or child in values for child in successors):
            values[i]=1+max((values[child] if child is not None else 0 for child in successors),default=0)
            resolved.append(i)
    assert resolved,'Cage-building cycle'
    pending.difference_update(resolved)
print('Phase one longest completion:',max(values.values()),'White moves.',flush=True)

@lru_cache(None)
def phase_two_duration(i):
    if i is None or rules[i].isdisjoint({'K1','K2'}):return 0
    return 1+max(phase_two_duration(child) for targets in edges[i].values() for child in targets)

phase_two=[i for i in nodes if not rules[i].isdisjoint({'K1','K2'})]
phase_two_longest=max(phase_two_duration(i) for i in phase_two)
assert phase_two_longest==2,phase_two_longest
ties=[i for i in phase_two if rules[i]=={'K2'} and len(edges[i])>1]
assert ties
print('Phase two longest completion:',phase_two_longest,'White moves across',len(phase_two),'instruction states.',flush=True)
print('K2 tied-choice states:',len(ties),'largest tie:',max(len(edges[i]) for i in ties),flush=True)

@lru_cache(None)
def phase_three_duration(i):
    if i is None or rules[i].isdisjoint({'F1','F2','F3','F4'}):return 0
    return 1+max(phase_three_duration(child) for targets in edges[i].values() for child in targets)

phase_three=[i for i in nodes if not rules[i].isdisjoint({'F1','F2','F3','F4'})]
phase_three_longest=max(phase_three_duration(i) for i in phase_three)
assert phase_three_longest==23,phase_three_longest
f4=[i for i in nodes if rules[i]=={'F4'}]
next_rules={label:sum(1 for i in f4 for targets in edges[i].values()
                     for child in targets if rules[child]=={label}) for label in ('F1','F3')}
print('Phase three longest completion:',phase_three_longest,'White moves across',len(phase_three),'instruction states.',flush=True)
print('F4:',len(f4),'states,',sum(len(edges[i]) for i in f4),'White choices; every reply allows a queen move:',next_rules,flush=True)

def check_line(fen,line):
    board=chess.Board(fen);assert board.is_valid();phase=initial(board.king(True),next(iter(board.pieces(chess.QUEEN,True))),board.king(False));turns=0
    for token in re.sub(r'\d+\.(?:\.\.)?','',line).split():
        m=board.parse_san(token)
        if board.turn:
            k=board.king(True);q=next(iter(board.pieces(chess.QUEEN,True)));b=board.king(False)
            label,choices=expected(k,q,b,phase);assert m.uci() in choices,(board.fen(),token,label,choices)
            phase=choices[m.uci()];turns+=1
        board.push(m)
    return board,phase,turns
doc=(local/'docs/methods/kqk-cage-knight-method.md').read_text();lines=re.findall(r'```text\n(.*?)\n```',doc,re.S)
board,_,_=check_line('5k2/8/4K3/8/8/8/4Q3/8 w - - 0 1',lines[0])
assert cage(board.king(True),next(iter(board.pieces(chess.QUEEN,True))),board.king(False)) is not None
fen=re.search(r'\[FEN "([^"]+)"\]',doc).group(1)
board,_,turns=check_line(fen,lines[1]);assert board.is_checkmate()
print('Both documented sequences follow the rules; full game mates in',turns,'White moves.',flush=True)
board,phase,_=check_line('8/8/8/8/8/8/4k3/KQ6 w - - 0 1','1. Qc1 Kf2 2. Qd1')
assert phase=='ReachFinalCage' and knight(chess.D1,board.king(False))
board,phase,_=check_line('8/8/8/4K3/8/3Q4/1k6/8 w - - 0 1','1. Qc4 Ka1 2. Qb4')
assert phase=='ReachBand' and band(board.king(True),chess.B4,board.king(False))
print('Edge-restoration and corner-final-cage examples follow the rules.',flush=True)
label,choices=expected(chess.C3,chess.G4,chess.E5,'ReachFinalCage')
assert label=='F4' and set(choices)=={'c3b2','c3c2','c3d2','c3b3','c3d3'}
board,phase,_=check_line('8/8/8/3k4/8/2K5/8/6Q1 w - - 0 1','1. Qg4 Ke5 2. Kb2')
assert phase=='ReachFinalCage' and kingdist(chess.B2,chess.E5)>kingdist(chess.C3,chess.E5)
print('New F4 five-choice example agrees; moving farther from Black preserves phase three.',flush=True)
for fen,line in [
    ('8/8/8/8/8/8/8/k1KQ4 w - - 0 1','1. Qa4#'),
    ('8/8/8/8/7Q/K7/8/k7 w - - 0 1','1. Qh1#'),
    ('8/8/8/8/8/K7/2Q5/k7 w - - 0 1','1. Qb2#')]:
    board,_,_=check_line(fen,line)
    assert board.is_checkmate()
print('Z1 a-file, first-rank and b2 mating examples replay to mate.',flush=True)
