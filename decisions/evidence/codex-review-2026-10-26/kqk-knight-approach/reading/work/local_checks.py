#!/usr/bin/env python3
"""Five selected games and a short named-position probe suite; no enumeration.
Run: python3 /work/local_checks.py
Generates games.md and checks.json. White chooses only from method.select().
"""
import json
import random
from dataclasses import asdict
from pathlib import Path
import method as m
import chess

ROOT=Path(__file__).resolve().parent
STARTS=[
    ('A — cage building and a central defender','8/8/8/8/3Q4/1k6/8/K7 w - - 0 1',17),
    ('B — corner, cage-size ties, and stalemate risk','k7/8/8/8/3Q4/8/8/7K w - - 0 1',29),
    ('C — edge inversion','8/8/8/1k6/8/Q7/8/7K w - - 0 1',41),
    ('D — a final cage with a distant supporting king','K7/8/8/8/8/8/4Q3/7k w - - 0 1',53),
    ('E — guarded corner termination','7k/8/5KQ1/8/8/8/8/8 w - - 0 1',67),
]

def black_move(b,rng):
    choices=list(b.legal_moves)
    # Local geometric defence: maximize distance to White king, then distance
    # from the nearest edge. Seeded choice among equal scores. No game tree.
    def score(move):
        a=m.moved(b,move); w,k=a.king(chess.WHITE),a.king(chess.BLACK)
        x,y=m.xy(k)
        return m.dist(w,k),min(x,7-x,y,7-y)
    best=max(map(score,choices))
    return rng.choice(sorted([m for m in choices if score(m)==best],key=lambda x:x.uci()))

def game(title,fen,seed):
    b=chess.Board(fen); mem=m.Memory(); rng=random.Random(seed); rows=[]; issues=[]
    for _ in range(60): # diagnostic stop only; no method fallback or phase change
        d=m.select(b,mem)
        if d.status!='moves':
            return dict(title=title,start=fen,seed=seed,rows=rows,issues=issues,
                        stopped=asdict(d),outcome=str(b.outcome(claim_draw=False)))
        # Uniform seeded choice from the FULL returned set, including ties.
        uci=rng.choice(d.candidates); move=chess.Move.from_uci(uci)
        row={'fen':b.fen(),'input_memory':asdict(mem),'decision':asdict(d),
             'white_uci':uci,'white_san':b.san(move)}
        local=[]
        # Audit all permitted candidates at this visited node, without following
        # alternatives into games. This is a local check, not a game search.
        for candidate in d.candidates:
            for issue in m.audit_white(b,d,candidate)+m.audit_exit(b,d,candidate):
                local.append(dict(fen=b.fen(),memory=d.memory,candidate=candidate,**issue))
        issues.extend(local)
        row['chosen_white_audits']=m.audit_white(b,d,uci)
        before=b.copy(stack=True); b.push(move)
        if b.is_game_over(claim_draw=False):
            row['after_white_fen']=b.fen(); rows.append(row)
            issues.extend(m.audit_exit(before,d,uci))
            return dict(title=title,start=fen,seed=seed,rows=rows,issues=issues,
                        outcome=str(b.outcome(claim_draw=False)),terminal_fen=b.fen())
        black=black_move(b,rng); row['black_uci']=black.uci(); row['black_san']=b.san(black)
        b.push(black); row['after_black_fen']=b.fen()
        row['exit_audits']=m.audit_exit(before,d,uci,b); issues.extend(row['exit_audits'])
        rows.append(row)
        if b.is_game_over(claim_draw=False):
            return dict(title=title,start=fen,seed=seed,rows=rows,issues=issues,
                        outcome=str(b.outcome(claim_draw=False)),terminal_fen=b.fen())
        try: mem=m.advance(before,d,uci,b)
        except m.InstructionGap as e:
            return dict(title=title,start=fen,seed=seed,rows=rows,issues=issues,
                        stopped={'status':'instruction-gap','rule':e.rule,'detail':e.detail})
    return dict(title=title,start=fen,seed=seed,rows=rows,issues=issues,
                stopped={'status':'diagnostic-limit','detail':'60 White moves; no method fallback'})

def probe(name,fen,cursor='enter:ZA'):
    b=chess.Board(fen); d=m.select(b,m.Memory(cursor=cursor))
    return dict(name=name,decision=asdict(d),
                audits={u:m.audit_white(b,d,u)+m.audit_exit(b,d,u) for u in d.candidates})

def main():
    games=[game(*s) for s in STARTS]
    probes=[
        probe('ZA corner opposition','k1K5/7Q/8/8/8/8/8/8 w - - 0 1'),
        probe('M1 already on support; direct M2','k7/3Q4/1K6/8/8/8/8/8 w - - 0 1'),
        probe('K3 one-rank cage','k7/4Q3/8/8/8/8/8/7K w - - 0 1'),
        probe('F3 follow after knight distance was lost','8/8/1k6/3Q4/8/8/8/7K w - - 0 1','rule:F1'),
        probe('C2 empty-edge fallback','3k4/8/3K4/8/8/8/3Q4/8 w - - 0 1'),
        probe('C3 corner fallback','2k5/8/2K5/8/8/8/8/2Q5 w - - 0 1'),
        probe('F4 king march unblocks a follow','8/8/k7/2K5/1Q6/8/8/8 w - - 0 1'),
        probe('K3 one-file cage','k7/8/8/8/8/8/1Q6/7K w - - 0 1'),
        probe('K1 before a reply that leaves knight distance','8/8/1k6/8/8/3Q4/8/7K w - - 0 1'),
    ]
    result={'scope':'5 selected games + 9 named positions; no exhaustive measurement',
            'games':games,'probes':probes}
    (ROOT/'checks.json').write_text(json.dumps(result,indent=2)+'\n')
    lines=['# Five selected local games','',
        'These are chosen examples, not a sample supporting a population claim. All start with half-move clock zero. '+
        'White uses the full candidate set returned by `method.select`, with Python `random.Random(seed)` choice from the sorted UCI set. '+
        'Black maximizes king distance from the White king, then distance from the nearest edge, with seeded choice among tied replies. '+
        'This is a stated local defensive policy, not optimal defence or an engine. `checks.json` retains every candidate and audit.','',
        'Memory notation: `cursor` is the next entry check or named-rule resume point. The decision memory records the resolved phase/rule start; '+
        'the selecting rule can be later in that same ordered pass. Corner and final-cage table values are read from the position; '+
        'last_white_knight records the K1 exit fact and need not remain true after Black replies.','']
    for g in games:
        lines += ['## '+g['title'],'',f"Start: `{g['start']}`. Seed: {g['seed']}.",'']
        for i,r in enumerate(g['rows'],1):
            d=r['decision']
            lines += [f"{i}. **{r['white_san']}** (`{r['white_uci']}`), **{d['rule']}**; "+
                      (f"Black **{r['black_san']}** (`{r['black_uci']}`)." if 'black_san' in r else 'White ends the game.'),
                      f"   - Before White: `{r['fen']}`",
                      '   - Required/resolved memory: `'+json.dumps(d['memory'],sort_keys=True)+'`',
                      '   - All candidates: '+', '.join('`'+u+'`' for u in d['candidates'])+'.']
            if d['skipped_phases']: lines += ['   - Skipped entry checks: '+', '.join(d['skipped_phases'])+'.']
            if d['claims']: lines += ['   - Exactly-one findings: `'+json.dumps(d['claims'])+'`.']
            if r['chosen_white_audits']: lines += ['   - **AUDIT:** `'+json.dumps(r['chosen_white_audits'])+'`.']
            lines += ['']
        lines += ['Outcome: '+g.get('outcome','unfinished')+'.',
                  'Terminal FEN: `'+g.get('terminal_fen','none')+'`.',
                  'Instruction audits: `'+json.dumps(g['issues'])+'`.']
        if 'stopped' in g: lines += ['Stopped: `'+json.dumps(g['stopped'])+'`.']
        lines += ['']
    (ROOT/'games.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps([{'game':g['title'],'white_moves':len(g['rows']),
                       'rules':list(dict.fromkeys(r['decision']['rule'] for r in g['rows'])),
                       'issues':g['issues'],'outcome':g.get('outcome'), 'stopped':g.get('stopped')}
                      for g in games],indent=2))
    print(json.dumps(probes,indent=2))
if __name__=='__main__': main()
