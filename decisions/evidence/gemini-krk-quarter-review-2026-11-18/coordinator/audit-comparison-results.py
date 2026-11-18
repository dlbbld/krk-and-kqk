"""Coordinator consistency audit of complete comparison data and graph coverage."""
from pathlib import Path
import json,gzip,hashlib
root=Path('decisions/evidence/gemini-krk-quarter-review-2026-11-18')
s=json.loads((root/'full-comparison/work/comparison-summary.json').read_text())
m=json.loads((root/'full-independent/work/measurement-summary.json').read_text())
gp=root/'comparison-source-v2/work/author-comparison/author-graph.tsv.gz'
nodes=roots=edges=terminal_edges=0;choices=set();gh=hashlib.sha256()
with gzip.open(gp,'rb') as f:
 for line in f:
  gh.update(line);p=line.decode().rstrip('\n').split('\t')
  if p[0]=='node':nodes+=1;roots+=int(p[2])
  if p[0]=='edge':
   edges+=1;choices.add((int(p[1]),int(p[2])));terminal_edges+=int(p[4]=='-')
c=s['coverage'];a=s['supplemental_frozen_selector_audit'];l=s['root_L_comparison']
assert gh.hexdigest()==s['hashes_sha256']['author_graph_uncompressed']
assert nodes==c['author_total_nodes']==c['author_visited_nodes']==c['author_nodes_reachable_from_author_roots']
assert roots==s['domain_and_roots']['expected_legal_starts']==s['domain_and_roots']['roots_paired']==m['domain']['legal_starts_examined']
assert c['author_unvisited_nodes']==c['author_nodes_unreachable_in_author_graph']==c['author_nodes_reachable_but_unvisited']==0
assert c['unpaired_ind_variants']==c['unpaired_auth_variants']==c['unpaired_ind_replies']==c['unpaired_auth_replies']==0
assert c['paired_white_states_examined']==c['paired_white_states_matched']
assert c['paired_black_states_compared']==c['paired_black_states_matched']
assert c['paired_successors_compared']==c['paired_successors_memory_matched']
assert s['mismatches']['total_mismatch_events']==0
assert l['roots_compared']==l['roots_matched']==roots and l['roots_mismatched']==0
assert l['ind_sum_L']==l['auth_sum_L']==m['chess_outcomes']['succeeding_cohort_sum_L_exact']
assert l['ind_max_L']==l['auth_max_L']==m['chess_outcomes']['all_start_max_L']
assert a['distinct_reached_ind_states_audited']==c['visited_ind_nodes']==m['cache_telemetry']['trans_evals']
assert sum(a['per_rule_invocation_counts'].values())==a['distinct_reached_ind_states_audited']
for rule,count in a['per_rule_invocation_counts'].items():assert sum(a['per_rule_cardinality_distributions'][rule].values())==count
r=a['rule_3_4_audit'];assert r['cardinality_not_2_count']==0 and r['cardinality_buckets']['2']==r['total_reached_3_4_states']>0
assert a['states_with_any_diagnostic']==0
assert s['states_jsonl_mode']=='mismatches' and s['states_jsonl_records_written']==0
assert (root/'full-comparison/work/comparison-states.jsonl').stat().st_size==0
result={'coordinator_audit':True,'scope':'Actual author graph counts and retained comparison/independent result consistency; not another method implementation','author_nodes':nodes,'author_roots':roots,'author_edges':edges,'author_choices':len(choices),'author_terminal_edges':terminal_edges,'all_author_nodes_covered':True,'all_independent_nodes_audited':c['visited_ind_nodes'],'paired_successors':c['paired_successors_compared'],'rule_3_4_states_with_two_candidates':r['total_reached_3_4_states'],'mismatch_events':0,'all_assertions_passed':True,'checker_sha256_raw':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
out=root/'coordinator-comparison-data-audit.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
