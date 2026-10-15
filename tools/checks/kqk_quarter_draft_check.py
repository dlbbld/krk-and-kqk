"""Record the incomplete quarter draft's failures and unchanged existing methods.

Completion of this diagnostic is not a passing method verification. The graph
is independently replayed, including failure flags and partial mating bounds.
The measured source/checker must be committed before retaining output.
"""
import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path
import subprocess

import chess

from kqk_half_implementation_check import ROOT, SOURCE_FILES, graph, run, source_digest, verify

SELF='tools/checks/kqk_quarter_draft_check.py'
BASELINE='decisions/evidence/kqk-fixed-finish-continuations.json'
INPUTS=(SELF,'tools/checks/kqk_half_implementation_check.py','tools/method_tools.py',
        'tools/method_graph.py','docs/methods/kqk-quarter-board-method.md',BASELINE)


def failures(path):
    nodes,edges={},defaultdict(list)
    for row in path.open():
        f=row.rstrip('\n').split('\t')
        if f[0]=='node':
            nodes[f[1]]=dict(root=f[2]=='1',failed=f[3]=='1',value=f[4],fen=f[5],memory=f[6])
        elif f[0]=='edge':
            edges[f[1]].append(dict(white=f[3],black=f[4],target=f[5],rule=f[6]))
    parents={i:None for i,n in nodes.items() if n['root']}
    todo=deque(parents)
    while todo:
        i=todo.popleft()
        for e in edges[i]:
            child=e['target']
            if child!='-' and child not in parents:
                parents[child]=(i,e);todo.append(child)

    def witness(i,terminal=None):
        path=[];current=i
        while parents[current] is not None:
            previous,e=parents[current]
            path.append(dict(fen=nodes[previous]['fen'],white=e['white'],black=e['black'],rule=e['rule']))
            current=previous
        path.reverse()
        if terminal:
            path.append(dict(fen=nodes[i]['fen'],white=terminal['white'],black=terminal['black'],rule=terminal['rule']))
        return dict(root_fen=nodes[current]['fen'],path=path,failing_state=nodes[i])

    local=Counter();unresolved=Counter();examples={};rule_counts=Counter()
    for i,n in nodes.items():
        if n['value']=='-':unresolved[n['memory']]+=1
        rule_counts.update({e['rule'] for e in edges[i]})
        if not n['failed']:continue
        if not edges[i]:
            key='move_gap: '+n['memory'];local[key]+=1
            examples.setdefault(key,witness(i))
            continue
        seen=set()
        for e in edges[i]:
            if e['white'] in seen:continue
            seen.add(e['white'])
            board=chess.Board(n['fen']);board.push_uci(e['white'])
            if board.is_stalemate():
                key='stalemate: '+e['rule'];local[key]+=1
                examples.setdefault(key,witness(i,e))
            elif any(board.is_capture(m) for m in board.legal_moves):
                key='queen_capture: '+e['rule'];local[key]+=1
                examples.setdefault(key,witness(i,e))
    return dict(states=len(nodes),local_failure_choice_or_gap_counts=dict(local),
                unresolved_states_by_memory=dict(unresolved),examples=examples,
                rule_state_counts=dict(rule_counts))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir',type=Path,default=ROOT/'target/wsl-tests/release')
    parser.add_argument('--output',type=Path,default=ROOT/'target/kqk-quarter-draft.json')
    args=parser.parse_args()
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    hashes={}
    for p in dict.fromkeys((*SOURCE_FILES,*INPUTS)):
        data=(ROOT/p).read_bytes().replace(b'\r\n',b'\n')
        assert data==subprocess.check_output(['git','show',f'{commit}:{p}'],cwd=ROOT).replace(b'\r\n',b'\n'),p
        hashes[p]=hashlib.sha256(data).hexdigest()
    identity=source_digest();baseline=json.loads((ROOT/BASELINE).read_text())['methods']
    existing={}
    for name,binary,flags in (
        ('KRK half-board','krk_daniel',['--half']),('KRK quarter-board','krk_daniel',['--quarter']),
        ('KQK cage-knight','kqk_daniel',['--cage-knight']),('KQK half-board','kqk_daniel',['--half'])):
        assert run(args.binary_dir,binary,flags,'build-id').strip()==identity
        payload=graph(args.binary_dir,binary,flags,identity)
        audit=run(args.binary_dir,binary,flags,'audit').strip().splitlines()
        assert payload==baseline[name]['graph_payload_sha256'] and audit==baseline[name]['audit'],name
        existing[name]=dict(graph_payload_sha256=payload,graph_and_audit_unchanged=True)
        print(name+': unchanged.',flush=True)
    path=ROOT/'target/kqk-quarter-draft.tsv'
    payload=graph(args.binary_dir,'kqk_daniel',['--quarter'],identity,path)
    diagnostics=failures(path)
    print('Draft local failures collected; independently replaying the complete graph.',flush=True)
    with path.open() as stream:
        roots,mating,maximum=verify(stream,'queen-quarter')
    assert roots==144508 and mating<roots
    audit=run(args.binary_dir,'kqk_daniel',['--quarter'],'audit').strip().splitlines()
    result=dict(diagnostic_completed=True,method_complete=False,production_adoption=False,
                measured_source_and_checker_commit=commit,runtime_source_identity=identity,
                checker_and_input_sha256_lf=hashes,python_chess_version=chess.__version__,
                execution='Ubuntu/WSL Rust binaries; Windows Python',existing_methods=existing,
                draft=dict(legal_starts=roots,universally_mating_starts=mating,failing_starts=roots-mating,
                           maximum_white_moves_among_mating_starts=maximum,graph_payload_sha256=payload,
                           audit=audit,diagnostics=diagnostics))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(method_complete=False,roots=roots,mating=mating,maximum_among_mating_starts=maximum,
                          local_failures=diagnostics['local_failure_choice_or_gap_counts']),indent=2))


if __name__=='__main__':main()
