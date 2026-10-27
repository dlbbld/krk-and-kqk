#!/usr/bin/env python3
"""Independent literal KQK reader. No engine/tablebase, no search for White moves.
Run: python3 /work/method.py '<FEN>' [--cursor enter:ZA|rule:F1 ...]
select() returns ALL candidates from the first supplying rule or a labelled gap.
advance() is called only after a nonterminal White move AND a Black reply.
"""
from __future__ import annotations
import argparse
import json
import sys
from dataclasses import dataclass, asdict, field
from typing import Optional
sys.path.insert(0, '/mechanics')
import chess

PHASES = ['ZA', 'ZB', 'C', 'K', 'F', 'M']
RULES = {'ZA':['ZA1'], 'ZB':['ZB1'], 'C':['C1','C2','C3'],
         'K':['K1','K2','K3'], 'F':['F1','F2','F3','F4'], 'M':['M1','M2']}
STAR = {'ZB1','K3','F1','F2','M2'}
ROWS = [('a8','d7','b6','b7'), ('a8','b5','c7','b7'),
        ('h8','e7','g6','g7'), ('h8','g5','f7','g7'),
        ('a1','d2','b3','b2'), ('a1','b4','c2','b2'),
        ('h1','e2','g3','g2'), ('h1','g4','f2','g2')]
TABLE = [tuple(map(chess.parse_square, row)) for row in ROWS]
CORNERS = [chess.A1, chess.H1, chess.A8, chess.H8]

class InstructionGap(Exception):
    def __init__(self, rule, detail):
        self.rule, self.detail = rule, detail
        super().__init__(f'INSTRUCTION-GAP [{rule}]: {detail}')

def xy(s): return chess.square_file(s), chess.square_rank(s)
def dist(a,b): return max(abs(x-y) for x,y in zip(xy(a),xy(b)))
def knight(a,b): return sorted(abs(x-y) for x,y in zip(xy(a),xy(b))) == [1,2]
def edge(s): return any(v in (0,7) for v in xy(s))
def inside(s,q,c):
    return all(min(a,b) <= v <= max(a,b) for v,a,b in zip(xy(s),xy(q),xy(c)))
def pieces(b):
    qs = list(b.pieces(chess.QUEEN, chess.WHITE))
    if (len(qs) != 1 or len(b.piece_map()) != 3 or b.king(chess.WHITE) is None
            or b.king(chess.BLACK) is None):
        raise InstructionGap('POSITION', 'Expected exactly White king/queen and Black king.')
    return b.king(chess.WHITE), qs[0], b.king(chess.BLACK)

def cages(b):
    w,q,k = pieces(b)
    return [c for c in CORNERS if inside(k,q,c) and xy(k)[0] != xy(q)[0]
            and xy(k)[1] != xy(q)[1] and not inside(w,q,c) and not knight(q,c)]

def cage(b,rule):
    cs = cages(b)
    if len(cs) != 1:
        raise InstructionGap(rule, f'Needs one queen quarter cage; found {len(cs)}.')
    return cs[0]

def final_row(b):
    _,q,_ = pieces(b)
    rows = [r for r in TABLE if r[0] in cages(b) and r[1] == q]
    if len(rows)>1: raise InstructionGap('TABLE', 'Final cage has multiple table rows.')
    return rows[0] if rows else None

def one_line_lock(b,rule):
    c = cage(b,rule); _,q,_ = pieces(b)
    dx,dy = [abs(a-v) for a,v in zip(xy(q),xy(c))]
    # Interior excludes the queen's own rank/file, and includes the edge.
    rows = [r for r in TABLE if r[0] == c and
            ((dy == 1 and xy(r[1])[1] == xy(q)[1]) or
             (dx == 1 and xy(r[1])[0] == xy(q)[0]))]
    if not (dx == 1 or dy == 1):
        raise InstructionGap(rule, 'Assertion "There is a one-line cage" is false.')
    if len(rows) != 1:
        raise InstructionGap(rule, f'One-line cage lock lookup has {len(rows)} rows; no default.')
    return rows[0][1]

def empty_lines(b):
    w,_,k = pieces(b)
    return [('f',x) for x in (0,7) if xy(w)[0] != x and xy(k)[0] != x] + [
            ('r',y) for y in (0,7) if xy(w)[1] != y and xy(k)[1] != y]
def on_lines(s,lines):
    return any(xy(s)[0 if kind=='f' else 1] == v for kind,v in lines)
def inward_mate(c):
    x,y=xy(c); return chess.square(1 if x==0 else 6, 1 if y==0 else 6)
def safe_target(b,s):
    w,_,k=pieces(b)
    return dist(w,s)==1 or dist(k,s)>1

def moved(b,m):
    a=b.copy(stack=True); a.push(m); return a

@dataclass
class Memory:
    cursor: str = 'enter:ZA'
    corner: Optional[str] = None
    lock: Optional[str] = None
    support: Optional[str] = None
    mating: Optional[str] = None
    last_white_knight: Optional[bool] = None

@dataclass
class Decision:
    status: str
    fen: str
    memory: dict
    rule: Optional[str] = None
    candidates: list[str] = field(default_factory=list)
    claims: list[dict] = field(default_factory=list)
    detail: Optional[str] = None
    skipped_phases: list[str] = field(default_factory=list)

def entry(b,p):
    w,q,k=pieces(b)
    if p=='ZA':
        return k in CORNERS and ((xy(w)[0]==xy(k)[0] and abs(xy(w)[1]-xy(k)[1])==2)
                or (xy(w)[1]==xy(k)[1] and abs(xy(w)[0]-xy(k)[0])==2))
    if p=='ZB': return k in CORNERS and knight(q,k) and dist(w,inward_mate(k))==1
    if p=='C': return not cages(b)
    if p=='K': return not final_row(b) and not knight(q,k)
    if p=='F': return not final_row(b)
    if p=='M': return bool(final_row(b))
    raise InstructionGap('CONTROL', f'Unknown phase {p}.')

def active(b,mem):
    mem=Memory(**asdict(mem)); kind,name=mem.cursor.split(':',1); skipped=[]
    if kind=='enter':
        if name not in PHASES: raise InstructionGap('CONTROL', f'Unknown phase {name}.')
        for p in PHASES[PHASES.index(name):]:
            if entry(b,p):
                mem.cursor='rule:'+RULES[p][0]
                break
            skipped.append(p)
        else: raise InstructionGap('CONTROL', 'All remaining phase entries fail; no move specified.')
    elif kind!='rule': raise InstructionGap('CONTROL', f'Unknown cursor kind {kind}.')
    rule=mem.cursor.split(':',1)[1]
    if not any(rule in rs for rs in RULES.values()):
        raise InstructionGap('CONTROL', f'Unknown rule {rule}.')
    cs=cages(b)
    if cs:
        if len(cs)!=1: raise InstructionGap(rule,'Multiple cages; corner selection unspecified.')
        mem.corner=chess.square_name(cs[0])
    row=final_row(b)
    if row:
        mem.lock,mem.support,mem.mating=map(chess.square_name,row[1:])
    return mem,skipped

def rule_candidates(b,rule):
    """No implicit mate/capture/stalemate safety filters. Legality is mechanics."""
    w,q,k=pieces(b)
    legal=list(b.legal_moves)
    qm=[m for m in legal if m.from_square==q]
    km=[m for m in legal if m.from_square==w]
    if rule=='ZA1': return [m for m in legal if moved(b,m).is_checkmate()],True
    if rule=='ZB1':
        if k not in CORNERS:
            raise InstructionGap(rule, 'Black has no corner for the inward-square lookup.')
        return [m for m in qm if m.to_square==inward_mate(k)],True
    if rule=='C1': return [m for m in qm if safe_target(b,m.to_square) and cages(moved(b,m))],True
    if rule=='C2':
        lines=empty_lines(b)
        applies=q not in CORNERS and not on_lines(q,lines)
        return ([m for m in qm if on_lines(m.to_square,lines) and dist(k,m.to_square)>1]
                if applies else []),applies
    if rule=='C3': return [m for m in qm if m.to_square in CORNERS and
                           b.piece_at(m.to_square) is None and dist(k,m.to_square)>1],True
    if rule=='K1':
        c=cage(b,rule)
        return [m for m in qm if knight(m.to_square,k) and c in cages(moved(b,m))],True
    if rule=='K2':
        adjacent = abs(xy(k)[0]-xy(q)[0])==1 or abs(xy(k)[1]-xy(q)[1])==1
        if adjacent: return [],False
        c=cage(b,rule)
        return [m for m in qm if safe_target(b,m.to_square) and c in cages(moved(b,m))
                and (abs(xy(k)[0]-xy(m.to_square)[0])==1 or
                     abs(xy(k)[1]-xy(m.to_square)[1])==1)],True
    if rule=='K3':
        target=one_line_lock(b,rule)
        return [m for m in qm if m.to_square==target],True
    if rule=='F1':
        if k not in CORNERS: return [],False
        targets=[r[1] for r in TABLE if r[0]==k]
        return [m for m in qm if m.to_square in targets],True
    if rule=='F2':
        if not (edge(q) and knight(q,k)): return [],False
        # At a board corner, orthogonal travel moves along one bordering edge,
        # not away from BOTH specified edges. That case is left unresolved.
        if q in CORNERS:
            raise InstructionGap(rule, '"orthogonally inward" at a board corner: edge choice unspecified.')
        x,y=xy(q)
        def inward(s):
            a,v=xy(s)
            if x==0: return v==y and a>x
            if x==7: return v==y and a<x
            if y==0: return a==x and v>y
            if y==7: return a==x and v<y
            return False
        return [m for m in qm if inward(m.to_square) and knight(m.to_square,k)],True
    if rule=='F3':
        c=cage(b,rule)
        return [m for m in qm if knight(m.to_square,k) and c in cages(moved(b,m))],True
    if rule=='F4':
        c=cage(b,rule)
        return [m for m in km if not inside(m.to_square,q,c)],True
    if rule in ('M1','M2'):
        row=final_row(b)
        if row is None: raise InstructionGap(rule, 'No final cage: support/mating lookup undefined.')
        c,lock,support,mate=row
        if rule=='M1':
            if w==support: return [],False
            choices=[m for m in km if not inside(m.to_square,q,c)]
            if not choices: return [],True
            minimum=min(dist(m.to_square,support) for m in choices)
            return [m for m in choices if dist(m.to_square,support)==minimum],True
        return [m for m in qm if m.to_square==mate],True
    raise InstructionGap(rule,'Rule not implemented.')

def select(b,mem=None):
    mem=mem or Memory(); claims=[]; skipped=[]; rule='POSITION'
    try:
        if not b.is_valid() or b.turn!=chess.WHITE:
            raise InstructionGap('POSITION','Needs a legal KQK position with White to move.')
        pieces(b)
        if b.is_game_over(claim_draw=False):
            return Decision('terminal',b.fen(),asdict(mem),detail=str(b.outcome(claim_draw=False)))
        mem,skipped=active(b,mem)
        start=mem.cursor.split(':',1)[1]
        phase=next(p for p in PHASES if start in RULES[p])
        for rule in RULES[phase][RULES[phase].index(start):]:
            candidates,applies=rule_candidates(b,rule)
            if rule in STAR and applies and len(candidates)!=1:
                claims.append({'type':'EXACTLY-ONE-CLAIM-FAILURE','rule':rule,
                               'count':len(candidates),'candidates':[m.uci() for m in candidates]})
            if candidates:
                return Decision('moves',b.fen(),asdict(mem),rule,
                                sorted(m.uci() for m in candidates),claims,skipped_phases=skipped)
        raise InstructionGap(rule,'No remaining rule supplies a move; no fallback is written.')
    except InstructionGap as e:
        return Decision('instruction-gap',b.fen(),asdict(mem),e.rule,claims=claims,
                        detail=e.detail,skipped_phases=skipped)

def route(rule,after_white):
    if rule in ('ZA1','ZB1','M2'): return None
    if rule=='C1': return 'enter:K'
    if rule=='C2': return 'after-black:C2'
    if rule=='C3': return 'rule:C1'
    if rule=='K1': return 'enter:F'
    if rule=='K2': return 'rule:M1' if final_row(after_white) else 'rule:K1'
    if rule=='K3' or rule=='F1': return 'rule:M1'
    if rule in ('F2','F4'): return 'rule:F1'
    if rule=='F3': return 'rule:M1' if final_row(after_white) else 'rule:F1'
    if rule=='M1': return 'rule:M1'
    raise InstructionGap(rule,'Continuation not implemented.')

def audit_white(b,decision,uci):
    """Report terminal/continuation contradictions while preserving the move."""
    if uci not in decision.candidates: raise ValueError('Not a supplied candidate')
    a=moved(b,chess.Move.from_uci(uci)); r=decision.rule
    terminal=a.is_game_over(claim_draw=False)
    issues=[]
    if terminal and route(r,a) is not None:
        issues.append({'type':'DEEP-RED-INSTRUCTION-CONTINUATION-MISMATCH',
                       'rule':r,'required':route(r,a),
                       'actual':str(a.outcome(claim_draw=False)),
                       'detail':'Rule requires a Black reply; game already ended on White move.'})
    if r in ('ZA1','ZB1','M2') and not a.is_checkmate():
        issues.append({'type':'EXIT-STATE-FAILURE','rule':r,'required':'mate',
                       'actual':'nonmate terminal' if terminal else 'nonterminal',
                       'detail':'No continuation written after this promised mate.'})
    return issues

def advance(before,decision,uci,after_black):
    a=moved(before,chess.Move.from_uci(uci))
    if a.is_game_over(claim_draw=False):
        raise InstructionGap(decision.rule,'Cannot execute required Black reply after terminal White move.')
    continuation=route(decision.rule,a)
    if continuation is None:
        raise InstructionGap(decision.rule,'Promised mate did not occur; no continuation written.')
    if continuation=='after-black:C2':
        continuation='enter:K' if cages(after_black) else 'rule:C1'
    mem=Memory(**decision.memory)
    mem.cursor=continuation
    if decision.rule=='K1': mem.last_white_knight=knight(pieces(a)[1],pieces(a)[2])
    cs=cages(after_black)
    if len(cs)==1: mem.corner=chess.square_name(cs[0])
    row=final_row(after_black)
    if row: mem.lock,mem.support,mem.mating=map(chess.square_name,row[1:])
    return mem

def audit_exit(before,decision,uci,after_black=None):
    """Evaluate exits separately from candidate legality; never filter a move."""
    a=moved(before,chess.Move.from_uci(uci)); r=decision.rule
    if a.is_game_over(claim_draw=False): z=a
    elif after_black is not None: z=after_black
    else: return []
    if len(z.pieces(chess.QUEEN,chess.WHITE)) != 1:
        return [{'type':'EXIT-STATE-FAILURE','rule':r,'required':'method cage or mate',
                 'actual_fen':z.fen(),'detail':'White queen was captured; no cage or mate remains.'}]
    req=None; ok=True
    if r=='C1' or (r=='C2' and cages(z)):
        req='a queen quarter cage'; ok=bool(cages(z))
    elif r=='K1' or r=='K3' or (r=='K2' and final_row(a)):
        req='final cage, or a queen quarter cage whose last White move put Q at knight distance'
        ok=bool(final_row(z)) or (bool(cages(z)) and knight(pieces(a)[1],pieces(a)[2]))
    elif r=='F1' or (r=='F3' and final_row(a)):
        req='the final cage'; ok=bool(final_row(z))
    elif r in ('ZA1','ZB1','M2'):
        req='mate'; ok=z.is_checkmate()
    return [] if ok else [{'type':'EXIT-STATE-FAILURE','rule':r,'required':req,'actual_fen':z.fen()}]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('fen'); p.add_argument('--cursor',default='enter:ZA')
    args=p.parse_args(); b=chess.Board(args.fen)
    d=select(b,Memory(cursor=args.cursor))
    out=asdict(d)
    if d.status=='moves':
        out['san']={u:b.san(chess.Move.from_uci(u)) for u in d.candidates}
        out['white_audits']={u:audit_white(b,d,u)+audit_exit(b,d,u) for u in d.candidates
                             if audit_white(b,d,u) or audit_exit(b,d,u)}
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
