#!/usr/bin/env python3
"""Small hand-calculated position checks and replay of five saved games.
No start-position enumeration, engine, or game-tree search.
"""
import json
from pathlib import Path
from dataclasses import asdict
import method as m
import chess

EXPECTED = [
 ('k1K5/7Q/8/8/8/8/8/8 w - - 0 1','ZA1',{'h7b7'}),
 ('7k/8/5KQ1/8/8/8/8/8 w - - 0 1','ZB1',{'g6g7'}),
 ('k7/8/8/8/3Q4/8/8/7K w - - 0 1','K2',{'d4b2','d4b4','d4d7','d4g7'}),
 ('8/8/8/1k6/8/Q7/8/7K w - - 0 1','F2',{'a3c3'}),
 ('k7/4Q3/8/8/8/8/8/7K w - - 0 1','K3',{'e7d7'}),
 ('k7/8/8/8/8/8/1Q6/7K w - - 0 1','K3',{'b2b5'}),
 ('8/8/k7/2K5/1Q6/8/8/8 w - - 0 1','F4',{'c5c4','c5c6','c5d4','c5d5','c5d6'}),
 ('k7/3Q4/1K6/8/8/8/8/8 w - - 0 1','M2',{'d7b7'}),
 ('3k4/8/3K4/8/8/8/3Q4/8 w - - 0 1','C2',
  {'d2a2','d2a5','d2c1','d2d1','d2e1','d2h2','d2h6'}),
 ('2k5/8/2K5/8/8/8/8/2Q5 w - - 0 1','C3',{'c1a1','c1h1'}),
]
for fen,rule,moves in EXPECTED:
    d=m.select(chess.Board(fen))
    assert (d.status,d.rule,set(d.candidates))==('moves',rule,moves),asdict(d)

# Check literal exclusion of a legal stalemate, without any added safety test.
b=chess.Board(EXPECTED[2][0]); bad=chess.Move.from_uci('d4b6')
assert bad in b.legal_moves and m.moved(b,bad).is_stalemate()
assert not m.cages(m.moved(b,bad)) # Qb6 is a knight's move from corner a8
assert 'd4b6' not in m.select(b).candidates

# K1 exits after its move, even when Black's reply leaves knight distance.
b=chess.Board('8/8/1k6/8/8/3Q4/8/7K w - - 0 1')
d=m.select(b); assert d.rule=='K1' and set(d.candidates)=={'d3c4','d3d5'}
a=m.moved(b,chess.Move.from_uci('d3d5'))
assert m.knight(m.pieces(a)[1],m.pieces(a)[2])
a.push_uci('b6a7'); assert not m.knight(m.pieces(a)[1],m.pieces(a)[2])
mem=m.advance(b,d,'d3d5',a)
assert mem.cursor=='enter:F' and mem.last_white_knight is True
assert m.select(a,mem).rule=='F3'
assert not m.audit_exit(b,d,'d3d5',a)

# K1 can itself create the final cage. F's entry is then skipped, rather than
# executing F1. A named M1 jump from K2 has different control flow.
b=chess.Board('8/k7/8/8/8/8/1Q6/7K w - - 0 1')
d=m.select(b); assert d.rule=='K1' and 'b2b5' in d.candidates
a=m.moved(b,chess.Move.from_uci('b2b5')); a.push_uci('a7a8')
mem=m.advance(b,d,'b2b5',a); e=m.select(a,mem)
assert e.rule=='M1' and e.skipped_phases==['F']
b=chess.Board(EXPECTED[2][0]); d=m.select(b)
a=m.moved(b,chess.Move.from_uci('d4d7')); a.push_uci('a8b8')
assert m.advance(b,d,'d4d7',a).cursor=='rule:M1'

# The M1 arrival move does not authorize immediate M2 before Black's reply.
b=chess.Board('k7/3Q4/2K5/8/8/8/8/8 w - - 0 1')
d=m.select(b); assert d.rule=='M1' and set(d.candidates)=={'c6b6'}
a=m.moved(b,chess.Move.from_uci('c6b6')); a.push_uci('a8b8')
mem=m.advance(b,d,'c6b6',a)
assert mem.cursor=='rule:M1' and m.select(a,mem).rule=='M2'

# Genuine dual definition: a terminal 2x2 cage matches BOTH lock rows.
b=chess.Board('k7/1Q6/2K5/8/8/8/8/8 b - - 1 1')
assert b.is_valid() and b.is_checkmate() and m.cages(b)==[chess.A8]
try: m.one_line_lock(b,'K3')
except m.InstructionGap as e: assert e.rule=='K3' and '2 rows' in e.detail
else: raise AssertionError('Ambiguous lookup silently resolved')

# Exact-one audits must return every literal candidate; check all reached
# starred rules and verify the game FEN/memory trail independently by replay.
x=json.loads((Path(__file__).resolve().parent/'checks.json').read_text())
white_count=0; rule_set=set(); star_nodes=0; all_candidates=0
for g in x['games']:
    b=chess.Board(g['start']); mem=m.Memory()
    assert b.halfmove_clock==0 and b.is_valid()
    for row in g['rows']:
        assert b.fen()==row['fen']
        assert asdict(mem)==row['input_memory']
        d=m.select(b,mem); assert asdict(d)==row['decision']
        rule_set.add(d.rule); white_count+=1; all_candidates+=len(d.candidates)
        if d.rule in m.STAR:
            star_nodes+=1; assert len(d.candidates)==1
        assert not d.claims
        for u in d.candidates: assert not m.audit_white(b,d,u)
        move=chess.Move.from_uci(row['white_uci']); assert move in b.legal_moves
        assert move.uci() in d.candidates and b.san(move)==row['white_san']
        before=b.copy(); b.push(move)
        if 'black_uci' in row:
            reply=chess.Move.from_uci(row['black_uci']); assert reply in b.legal_moves
            assert b.san(reply)==row['black_san']; b.push(reply)
            assert b.fen()==row['after_black_fen']
            assert not m.audit_exit(before,d,move.uci(),b)
            mem=m.advance(before,d,move.uci(),b)
        else:
            assert b.fen()==row['after_white_fen']
    assert b.is_checkmate() and b.fen()==g['terminal_fen']
for p in x['probes']:
    d=p['decision']; rule_set.add(d['rule'])
    if d['rule'] in m.STAR:
        star_nodes+=1; assert len(d['candidates'])==1
    assert not d['claims']
assert rule_set=={r for rs in m.RULES.values() for r in rs}
print(f'PASS: {len(EXPECTED)} hand-calculated sets; targeted timing/lookup checks; '
      f'5 complete game replays ({white_count} White moves; {all_candidates} returned candidates '
      f'at those nodes); {len(x["probes"])} named probes; all 14 rules exercised.')
print(f'Exactly-one: {star_nodes} selected starred nodes across saved games/probes, '
      'each has exactly one candidate. No zero/multiple case observed in these selected checks.')
print('No exhaustive measurement or universal compliance/success claim.')
