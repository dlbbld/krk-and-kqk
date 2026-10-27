"""Verify the committed Knight Approach maximum-shrink adoption, in Linux/WSL.

Require exact committed runtime, document and checker sources. Check every
graph edge with python-chess, every reached instruction/model pair, phase
exits, skipped conditions, explicit continuations and both-turn board history.
No extra playing condition or fallback is introduced by this checker.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import method_tools as mt
import method_graph
import live_checks
import explicit_continuations_check as ec

SELF = 'tools/checks/kqk_knight_max_shrink_adoption.py'
DEPENDENCIES = (*mt.SOURCE_FILES, SELF, 'tools/method_tools.py', 'tools/method_graph.py',
                'tools/live_checks.py', 'tools/checks/acyclic_board_history.py',
                'tools/checks/kqk_knight_document_model.py', 'tools/checks/exit_state_check.py',
                'tools/checks/skipped_condition_check.py', 'tools/checks/explicit_continuations_check.py',
                'docs/methods/kqk-knight-approach-method.md')
TRIAL_BODY_SHA256 = '45c37a19950eb254f349afb60a1b5cc192442d54a98785a91b6f4f0df5bbb5b4'


def sources(commit):
    hashes = {}
    for name in DEPENDENCIES:
        expected = subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT).replace(b'\r\n',b'\n')
        actual = (ROOT/name).read_bytes().replace(b'\r\n',b'\n')
        assert expected == actual, 'source must match committed snapshot: '+name
        hashes[name] = hashlib.sha256(actual).hexdigest()
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    hashes = sources(commit)
    binary_dir = args.binary_dir.resolve()
    binary = binary_dir/'kqk_daniel'
    identity = mt.source_digest()
    assert subprocess.check_output([str(binary),'build-id'],text=True).strip() == identity
    work = ROOT/'target/kqk-knight-max-shrink-adoption'
    work.mkdir(parents=True,exist_ok=True)
    graph = work/'kqk-knight-approach.tsv'
    with graph.open('wb') as stream:
        subprocess.run([str(binary),'--knight-approach','graph'],stdout=stream,check=True)
    raw = graph.read_bytes()
    body_hash = hashlib.sha256(raw.split(b'\n',1)[1]).hexdigest()
    assert body_hash == TRIAL_BODY_SHA256, 'adopted graph differs from the measured literal trial'
    print('Committed source and exact trial/adoption graph comparison pass.',flush=True)
    checks = {}
    with graph.open() as stream:
        roots,mates,longest = method_graph.verify(stream,'queen')
    checks['independent_graph_replay'] = dict(legal_starts=roots,mating_starts=mates,longest=longest)
    assert roots == mates == 144508 and longest == 33
    print('Every graph edge, legal reply and longest-line value passes independent replay.',flush=True)
    command = [sys.executable,str(ROOT/'tools/checks/kqk_knight_document_model.py'),
               '--binary-dir',str(binary_dir),'--output',str(work/'document-model.json')]
    subprocess.run(command,cwd=ROOT,check=True)
    checks['document_model'] = json.loads((work/'document-model.json').read_text())
    for name,arguments in [
        ('exit_states',['exit_state_check.py','kqk-knight-approach',str(graph),'--json',str(work/'exit-states.json')]),
        ('skipped_conditions',['skipped_condition_check.py','kqk-knight-approach',str(graph)])]:
        output = subprocess.check_output([sys.executable,str(ROOT/'tools/checks'/arguments[0]),*arguments[1:]],cwd=ROOT,text=True)
        checks[name] = dict(passed=True,output=output)
        print(name+' passes.',flush=True)
    _,fens,labels,edges = ec.read_graph(raw.decode())
    now,_,_,_,_ = ec.gaps(ec.KNIGHT_APPROACH,fens,labels,edges)
    wrong,_,_,_,_ = ec.gaps(ec.KNIGHT_APPROACH_REPEAT_SHRINK_CONTROL,fens,labels,edges)
    assert not now and wrong == ec.EXPECTED_PREVIOUS['KQK knight approach']
    markdown = (ROOT/'docs/methods/kqk-knight-approach-method.md').read_text()
    assert not ec.text_problems(markdown,ec.TEXT['KQK knight approach'])
    assert not ec.table_problems('KQK knight approach',ec.KNIGHT_APPROACH,ec.TEXT['KQK knight approach'],labels)
    assert not ec.ending_problems(ec.TEXT['KQK knight approach'],labels,edges)
    checks['continuations'] = dict(passed=True,wrong_repeat_shrink_control=wrong)
    # Check the written uniqueness markers against every reached rule's moves.
    moves_by_node = {}
    for node,white,_,_,label in edges:
        moves_by_node.setdefault((node,label),set()).add(white)
    counts = {}
    for (_,label),moves in moves_by_node.items():
        counts.setdefault(label,Counter())[len(moves)] += 1
    import re
    marked = set(re.findall(r'^- \*\*([A-Z]+\d+)\b[^\n]*\*\* \*',markdown.split('## Explanations',1)[0],re.M))
    unique = {label for label,dist in counts.items() if set(dist)=={1}}
    assert marked == unique, (marked,unique)
    checks['move_choices'] = dict(marked_rules=sorted(marked),
                                 counts={k:dict(v) for k,v in sorted(counts.items())})
    live_checks.GRAPHS = work
    passed,history = live_checks.board_history('kqk-knight-approach')
    assert passed
    checks['board_history'] = history
    print('Explicit continuations, uniqueness markers and both-turn repetition checks pass.',flush=True)
    assert sources(commit) == hashes
    assert mt.source_digest() == identity
    result = dict(source_commit=commit,runtime_source_identity=identity,
                  source_sha256_lf=hashes,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                  graph_sha256=hashlib.sha256(raw).hexdigest(),trial_graph_body_sha256=body_hash,
                  graph_matches_literal_trial=True,source_verified_at_recording=True,
                  platform='Ubuntu through WSL; separate target/wsl-tests build; native Windows execution not claimed',
                  checks=checks,passed=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=True,source_commit=commit,runtime_source_identity=identity,
                          legal_starts=roots,mating_starts=mates,longest=longest,
                          paired_states=checks['document_model']['paired_states']),indent=2))


if __name__=='__main__':
    main()
