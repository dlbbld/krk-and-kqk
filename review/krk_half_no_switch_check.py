from collections import Counter
from pathlib import Path
import json

root=Path(__file__).resolve().parents[1]
import argparse
parser=argparse.ArgumentParser(description='Measure the half-board graph with optional axis switches removed.')
parser.add_argument('--graph',type=Path,default=root/'target/half-startup-split/wait-merged.tsv')
args=parser.parse_args()
p=args.graph
nodes={}; choices={}; identity=None
for line in p.open():
    v=line.rstrip('\n').split('\t')
    if v[0]=='source':identity=v[1]
    elif v[0]=='node':
        assert v[3]=='0' and v[4]!='-'
        nodes[int(v[1])]=(v[2]=='1',int(v[4]),v[5],v[6])
    elif v[0]=='edge':
        parent=int(v[1]);key=int(v[2]);child=None if v[5]=='-' else int(v[5])
        choices.setdefault(parent,{}).setdefault(key,[]).append((child,v[-1]))

values={};removed=Counter();branch_counts=Counter()
for parent in sorted(nodes,key=lambda n:nodes[n][1]):
    kept=[];switch=[];decline=[]
    for key,edges in choices[parent].items():
        labels={label for _,label in edges};assert len(labels)==1
        label=edges[0][1]
        switching=(label=='CR1 Optional switch' or
            label=='CF1 Tighten cage' and edges[0][0] is not None and
            'axis: Some(Rank)' in nodes[edges[0][0]][3])
        bound=1+max((nodes[child][1] if child is not None else 0) for child,_ in edges)
        if switching:
            removed[label]+=1;switch.append(bound)
        else:
            kept.append(1+max((values[child] if child is not None else 0) for child,_ in edges))
            decline.append(bound)
    assert kept,('no move after filtering',parent,nodes[parent])
    values[parent]=max(kept)
    assert values[parent]<=nodes[parent][1]
    # Compare individual optional choices against the worst non-switching choice
    # on a stated axis; omit initial positions with free direction selection.
    if switch and 'axis: None' not in nodes[parent][3]:
        for bound in switch:
            branch_counts['shorter' if bound<max(decline) else 'equal' if bound==max(decline) else 'longer']+=1

starts=[n for n in nodes if nodes[n][0]]
improved=[n for n in starts if values[n]<nodes[n][1]]
maximum=max(values[n] for n in starts)
result=dict(source=identity,starts=len(starts),mating_starts=len(starts),
            baseline_maximum=max(nodes[n][1] for n in starts),
            no_switch_maximum=maximum,
            baseline_mean=sum(nodes[n][1] for n in starts)/len(starts),
            no_switch_mean=sum(values[n] for n in starts)/len(starts),
            starts_with_lower_worst_bound_without_switch=len(improved),
            removed_choices=dict(removed),switch_vs_worst_decline=dict(branch_counts),
            longest_example=next(nodes[n][2] for n in starts if values[n]==maximum))
print(json.dumps(result,indent=2))
