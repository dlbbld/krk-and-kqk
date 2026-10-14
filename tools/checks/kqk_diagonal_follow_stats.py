"""Supplemental diagonal-F3 statistics: local choices versus whole-game bounds.

Historical driver for runtime source c9bda8d47ee924c4; it refuses other checkouts.

    python tools/checks/kqk_diagonal_follow_stats.py

Regenerates the baseline graph; recomputes current/diagonal continuation values,
checks them against the preceding verified measurements, and compares both first
moves with the same continuation policy. Production playing rules are unchanged.
"""

from historical_scope import require_checkout_source
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import chess
import chess.pgn

from graph_tools import solve
from kqk_model import instruction_model
from kqk_model import movement_type

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from method_tools import executable, source_digest


def main():
    require_checkout_source('c9bda8d47ee924c4', 'diagonal-follow statistics', commit='1931ae7')
    evidence = json.loads((ROOT/'decisions/evidence/kqk-diagonal-follow-results.json').read_text())
    assert evidence['identity']['runtime_source'] == source_digest()
    for field, path in (('checker_sha256', 'tools/checks/kqk_diagonal_follow_check.py'),
                        ('shared_checker_sha256', 'tools/checks/kqk_f4_check.py'),
                        ('instruction_model_sha256', 'tools/checks/review07_check.py')):
        assert evidence['identity'][field] == hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
    producer = executable('queen')
    assert subprocess.check_output([producer, 'build-id'], text=True).strip()==source_digest()
    scratch = ROOT/'target/kqk-diagonal-follow'
    scratch.mkdir(parents=True, exist_ok=True)
    graph = scratch/'baseline.tsv'
    with graph.open('w', encoding='utf-8') as output:
        subprocess.run([producer, 'graph'], stdout=output, check=True)
    nodes, edges, values, rules, roots = [], [], [], [], []
    with graph.open(encoding='utf-8') as stream:
        for row in stream:
            f=row.rstrip('\n').split('\t')
            if f[0]=='source':
                assert f[1]==source_digest()
            elif f[0]=='node':
                assert int(f[1])==len(nodes) and f[3]=='0' and f[4]!='-'
                b=chess.Board(f[5])
                nodes.append((b.king(True), next(iter(b.pieces(chess.QUEEN, True))), b.king(False),
                              re.search(r'phase: (.+?) \}', f[6]).group(1)))
                edges.append([])
                rules.append(None)
                values.append(int(f[4]))
                if f[2]=='1':
                    roots.append(len(nodes)-1)
            elif f[0]=='edge':
                i=int(f[1])
                rule=f[6].split()[0]
                assert rules[i] in (None,rule)
                rules[i]=rule
                edges[i].append((f[3],f[4],None if f[5]=='-' else int(f[5])))
    assert len(roots)==144508 and len(nodes)==171108
    baseline=solve(edges,[False]*len(nodes))
    assert baseline==values
    diagonal=edges.copy()
    paired={}
    for i,rule in enumerate(rules):
        if rule!='F3':
            continue
        choices={white for white,_,_ in edges[i]}
        preferred={uci for uci in choices if movement_type(uci)=='diagonal'}
        assert len(preferred)<=1
        keep=preferred or choices
        diagonal[i]=[edge for edge in edges[i] if edge[0] in keep]
        if len(choices)==2:
            assert len(preferred)==1
            paired.setdefault(nodes[i][:3],i)
    diag_values=solve(diagonal,[False]*len(nodes))
    assert all(v is not None for v in diag_values)
    assert max(diag_values[i] for i in roots)==evidence['f3-diagonal']['overall_longest']
    distribution=Counter(baseline[i]-diag_values[i] for i in roots)
    assert dict(sorted(distribution.items()))=={int(k)*-1:v for k,v in evidence['f3-diagonal']['root_delta_counts'].items()}
    print('Baseline and diagonal full-game measurements independently recomputed and matched.',flush=True)

    results={'full_game':{'starts':len(roots),
                         'moves_saved_counts':dict(sorted(distribution.items())),
                         'moves_saved_percentages':{k:100*v/len(roots) for k,v in sorted(distribution.items())},
                         'shorter_starts':sum(v for k,v in distribution.items() if k>0),
                         'same_starts':distribution[0],
                         'longer_starts':sum(v for k,v in distribution.items() if k<0),
                         'mean_saving_all_starts':sum(k*v for k,v in distribution.items())/len(roots),
                         'mean_saving_among_improved_starts':sum(k*v for k,v in distribution.items())/sum(v for k,v in distribution.items() if k>0)}}
    print('Whole-game statistics:',json.dumps(results['full_game'],sort_keys=True),flush=True)

    # Illustrative chance models, not observations about human games. Each
    # permitted White choice is equally likely. Black is either equally likely
    # to choose each legal reply or maximizes expected remaining game length.
    order=sorted(range(len(nodes)),key=baseline.__getitem__)
    random_models={}
    for black_policy in ('uniform','longest-expected'):
        expected={}
        for white_policy,graph in (('current',edges),('diagonal',diagonal)):
            means=[None]*len(nodes)
            for i in order:
                groups={}
                for white,_,child in graph[i]:
                    assert child is None or baseline[child]<baseline[i]
                    groups.setdefault(white,[]).append(1+(means[child] if child is not None else 0))
                reply_values=[sum(v)/len(v) if black_policy=='uniform' else max(v) for v in groups.values()]
                means[i]=sum(reply_values)/len(reply_values)
            expected[white_policy]=means
        delta=[expected['current'][i]-expected['diagonal'][i] for i in roots]
        random_models[black_policy]={
            'current_mean_length':sum(expected['current'][i] for i in roots)/len(roots),
            'diagonal_mean_length':sum(expected['diagonal'][i] for i in roots)/len(roots),
            'mean_saving':sum(delta)/len(roots),
            'starts_with_lower_expected_length':sum(v>1e-9 for v in delta),
            'starts_with_same_expected_length':sum(abs(v)<=1e-9 for v in delta),
            'starts_with_higher_expected_length':sum(v< -1e-9 for v in delta),
            'largest_expected_increase_at_a_start':max(-v for v in delta),
            'largest_expected_decrease_at_a_start':max(delta)}
        print('Illustrative uniform-White model; Black '+black_policy+':',json.dumps(random_models[black_policy],sort_keys=True),flush=True)
    results['illustrative_random_choice_models']=random_models
    examples={}
    for policy,continuation in (('current',baseline),('diagonal',diag_values)):
        outcomes=Counter()
        differences=Counter()
        worst_diagonal=None
        for state,i in paired.items():
            costs={uci:1+max(continuation[child] if child is not None else 0
                              for white,_,child in edges[i] if white==uci)
                   for uci in {white for white,_,_ in edges[i]}}
            dc=next(v for u,v in costs.items() if movement_type(u)=='diagonal')
            sc=next(v for u,v in costs.items() if movement_type(u)=='straight')
            outcomes['diagonal_shorter' if dc<sc else 'equal' if dc==sc else 'diagonal_longer']+=1
            differences[dc-sc]+=1
            if worst_diagonal is None or dc-sc>worst_diagonal['extra_moves']:
                worst_diagonal={'state':state,'node':i,'costs':costs,'extra_moves':dc-sc}
        results['local_'+policy]={'boards':len(paired),'outcomes':dict(outcomes),
                                  'percentages':{k:100*v/len(paired) for k,v in outcomes.items()},
                                  'diagonal_minus_straight_counts':dict(sorted(differences.items()))}
        examples[policy]=worst_diagonal
        print('Local first-move comparison, subsequent '+policy+' policy:',json.dumps(results['local_'+policy],sort_keys=True),flush=True)
    assert results['local_diagonal']['outcomes']==evidence['paired_f3_first_move_comparison']

    # Reconfirm the specific reachable slower-diagonal example with current
    # future rules as well as the diagonal preference thereafter.
    target=(chess.A1,chess.C1,chess.F3)
    i=paired[target]
    model=instruction_model()
    board=model['board_at'](chess.A1,chess.B1,chess.E2)
    phase=model['initial'](chess.A1,chess.B1,chess.E2)
    rule,allowed=model['expected'](chess.A1,chess.B1,chess.E2,phase)
    assert rule=='K1' and allowed['b1c1']=='ReachFinalCage'
    board.push_uci('b1c1')
    assert chess.Move.from_uci('e2f3') in board.legal_moves
    board.push_uci('e2f3')
    assert model['expected'](*target,'ReachFinalCage')[1].keys()=={'c1d2','c1e1'}
    specific={'fen':board.fen(),'memory':'ReachFinalCage','costs':{}}
    for uci in ('c1d2','c1e1'):
        specific['costs'][board.san(chess.Move.from_uci(uci))]={policy:1+max(continuation[c] if c is not None else 0
                                                                 for w,_,c in edges[i] if w==uci)
                                                           for policy,continuation in (('current',baseline),('diagonal',diag_values))}
    results['checked_example']=specific
    print('Reachable slower-diagonal example:',json.dumps(specific,sort_keys=True),flush=True)

    def witness(first,policy):
        board=model['board_at'](*target)
        game=chess.pgn.Game()
        game.setup(board)
        game.headers.update(Event='Development local F3 diagonal-versus-straight comparison',Date='2026.10.10',Result='1-0')
        game.comment='Remembered phase three. First move '+first+'; subsequently '+policy+' F3 with current F4.'
        cursor=i
        node=game
        count=0
        continuation=baseline if policy=='current' else diag_values
        graph=edges if policy=='current' else diagonal
        while True:
            choices=[e for e in edges[cursor] if e[0]==first] if count==0 else graph[cursor]
            white,reply,child=max(choices,key=lambda e:continuation[e[2]] if e[2] is not None else 0)
            move=chess.Move.from_uci(white)
            assert move in board.legal_moves
            board.push(move)
            node=node.add_variation(move)
            node.comment=rules[cursor]
            if reply!='-':
                move=chess.Move.from_uci(reply)
                assert move in board.legal_moves
                board.push(move)
                node=node.add_variation(move)
            count+=1
            if child is None:
                assert board.is_checkmate()
                break
            cursor=child
        assert count==specific['costs']['Qd2' if first=='c1d2' else 'Qe1'][policy]
        (ROOT/f'decisions/evidence/kqk-follow-local-{policy}-{first}.pgn').write_text(str(game)+'\n',encoding='utf-8')
        return count
    results['replayed_local_witnesses']={f'{policy}-{first}':witness(first,policy)
                                         for policy in ('current','diagonal') for first in ('c1d2','c1e1')}
    results['identity']={'runtime_source':source_digest(),
                         'commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                         'checker_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (ROOT/'decisions/evidence/kqk-diagonal-follow-statistics.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print('All four local comparison witnesses independently replayed to mate.',flush=True)


if __name__=='__main__':
    main()
