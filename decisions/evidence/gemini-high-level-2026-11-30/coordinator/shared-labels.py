"""Compare rule numbers on shared moves, including boards with unequal move sets."""
from pathlib import Path
from collections import defaultdict,Counter
import gzip,json,sys
sys.path.insert(0,str(Path('tools').resolve()))
from high_level_review_compare import author_tables,read_reached,read_per_start
co=Path('/var/tmp/gemini-high-level-d3de1c19-nov30/coordinator')
k=sys.argv[1]
fr=co/'frozen'/k/'work'
with (co/(k+'.tsv')).open() as f:a,ar=author_tables(f)
with (fr/'reached.tsv').open() as f:rr=read_reached(f)
with (fr/'per-start.tsv').open() as f:r=read_per_start(f)
counts=Counter()
examples={}
def emit(f,kind,board,first,second):
 rec=[kind,board+' w - - 0 1',first,second]
 counts[kind]+=1;examples.setdefault(kind,rec);f.write(json.dumps(rec)+'\n')
with gzip.open(co/(k+'-all-differences.jsonl.gz'),'wt',encoding='utf-8') as f:
 for b in sorted(a.keys()|r.keys()):
  if b not in a or b not in r:
   emit(f,'start presence',b,b in a,b in r);continue
  al,am=a[b];rl,rm=r[b]
  if al!=rl:emit(f,'start length',b,al,rl)
  if am!=rm:emit(f,'start moves',b,sorted(am),sorted(rm))
 for b in sorted(ar.keys()|rr.keys()):
  if b not in ar or b not in rr:
   emit(f,'reached board presence',b,b in ar,b in rr);continue
  left=defaultdict(set);right=defaultdict(set)
  for m,n in ar[b]:left[m].add(n)
  for m,n in rr[b]:right[m].add(n)
  if left.keys()!=right.keys():emit(f,'reached moves',b,sorted(left),sorted(right))
  for m in sorted(left.keys()&right.keys()):
   if left[m]!=right[m]:emit(f,'shared move rule labels',b,[m,sorted(left[m])],[m,sorted(right[m])])
(co/(k+'-all-differences-summary.json')).write_text(json.dumps({'counts':counts,'first_examples':examples},indent=2)+'\n')
