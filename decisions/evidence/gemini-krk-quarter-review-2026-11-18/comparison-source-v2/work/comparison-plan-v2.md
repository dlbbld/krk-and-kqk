# Revised Comparison Plan (v2): Paired Graph Comparison + Supplemental Frozen-Selector Audit

> Status: Separately named revised comparator [comparison_v2.py](file:///work/comparison_v2.py) and its control suite [test_comparison_v2_controls.py](file:///work/test_comparison_v2_controls.py) are saved and passing under a 6 GiB address-space limit (`ulimit -v 6291456`). All earlier files — including frozen [comparison.py](file:///work/comparison.py), [comparison-plan.md](file:///work/comparison-plan.md), [krk_quarter_board.py](file:///work/krk_quarter_board.py), [measurement.md](file:///work/measurement.md), and [independent-measurement-assessment.md](file:///work/independent-measurement-assessment.md) — remain completely unchanged. **No full-domain comparison run has been launched yet.**

---

## 1. Purpose of Revision `v2` (Closing Reporting Limitation Without Retrofitting Stage 2)

In [independent-measurement-assessment.md](file:///work/independent-measurement-assessment.md) §5, we recorded two honest reporting limitations of the original Stage-2 independent measurement summary (`measure_krk.py`):
1. `measure_krk.py` did not aggregate `step.diagnostics` emitted by the frozen independent selector (`krk_quarter_board.py`), so the Stage-2 summary proved Rule `3.4` always supplied `>= 1` legal move (`0` gaps) but did not record whether Rule `3.4` supplied **both** (`2`) stated moves (`"Either move may be chosen"`) at every reached `3.4` state.
2. `measure_krk.py` did not retain per-rule invocation counts or candidate-cardinality distributions across the reachable state graph.

`comparison_v2.py` closes both gaps as **code-aware supplemental audits of the UNCHANGED frozen independent selector** collected during the paired graph traversal. The original independent measurement artifacts and their stated limitations remain preserved unchanged; these supplemental metrics are explicitly labelled as belonging to `comparison_v2`, not the Stage-2 summary.

---

## 2. Explicit Source and Input Hashes (SHA-256)

| File / Artifact | Role | SHA-256 |
| --- | --- | --- |
| [instructions.md](file:///work/instructions.md) | Supplied method prose (unchanged) | `f7ad8b6a63afa682c2b9ea5a4dd536a881d395e58f4de4cccc4f45de618c95ff` |
| [krk_quarter_board.py](file:///work/krk_quarter_board.py) | Frozen independent selector (unchanged) | `5d295d08b4e3a2120ea5b628781090ef58c31e0dddd8f8433b74f6131864626d` |
| [comparison.py](file:///work/comparison.py) | Frozen Stage-3 v1 comparator (unchanged) | `dd439e85cf3147664b445a312596286e5f5c8c7aeeffa89420ab8df1e6d90fac` |
| [test_comparison_controls.py](file:///work/test_comparison_controls.py) | Frozen Stage-3 v1 control suite (unchanged) | `7790c65f89b6f6600ea80dc1774000db3697da20167fffcfaa4b1e2c8c42a0a7` |
| [comparison_v2.py](file:///work/comparison_v2.py) | **Revised comparator with supplemental audit** | `0aa9a7a5b63f9738951ead231e9eb9369946d976056cbf4db9d43e9cfb8615eb` |
| [test_comparison_v2_controls.py](file:///work/test_comparison_v2_controls.py) | **Revised control suite (base 1–10 + 11–12)** | `e72b3b94998e0f514da717576d9e258ec5000e9db777cb3d955e5daaeeac1f68` |
| [author-graph.tsv.gz](file:///work/author-comparison/author-graph.tsv.gz) | Author production graph (compressed) | `9b664e96855ea5687a1ee09d33639a444b458fa6dc547d4eb7ffb2d12ce88bc4` |
| `author-graph.tsv` (uncompressed stream) | Verified against `build-identity.json` | `0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523` |
| [build-identity.json](file:///work/author-comparison/build-identity.json) | Author build identity (`runtime=f22ca3c8c77ccf8d`) | `0cf148d163d66b57c57697282ee84240938ebcdd0e68c94019e19daff758ec37` |
| [per-start-records.jsonl.gz](file:///work/independent-results/full-independent/work/per-start-records.jsonl.gz) | Independent full-run per-start `L(s)` | `68529e27ae2ab835ebaa41bbd31a41310ff2a802575edc388cddb8f07299ab0d` |

---

## 3. Single Full-Run Command (`comparison_v2.py` Under 6 GiB Limit)

Default practical run (writes `comparison-summary-v2.json`, `comparison-v2-progress.log`, and all mismatching records to `comparison-states-v2.jsonl`, with exact `--states-mode all` regeneration command embedded in the summary):

```bash
python3 /work/comparison_v2.py --author-graph /work/author-comparison/author-graph.tsv.gz --build-identity /work/author-comparison/build-identity.json --independent-per-start /work/independent-results/full-independent/work/per-start-records.jsonl.gz --summary /work/comparison-summary-v2.json --states-jsonl /work/comparison-states-v2.jsonl --states-mode mismatches --log /work/comparison-v2-progress.log --progress-every 25000
```

Exact command to regenerate every paired White and Black state record:

```bash
python3 /work/comparison_v2.py --author-graph /work/author-comparison/author-graph.tsv.gz --build-identity /work/author-comparison/build-identity.json --independent-per-start /work/independent-results/full-independent/work/per-start-records.jsonl.gz --summary /work/comparison-summary-v2.json --states-jsonl /work/comparison-states-v2.jsonl --states-mode all --log /work/comparison-v2-progress.log --progress-every 25000
```

---

## 4. Supplemental Audit Schema and Strict Verdict Separation

Inside `comparison-summary-v2.json`, `supplemental_frozen_selector_audit` audits every distinct reached independent `(board_key, canonical_method_state)` exactly once:

- `distinct_reached_ind_states_audited`: exact count of distinct `(board, canonical_method_state)` evaluated on the unchanged frozen selector.
- `covers_full_independent_reachable_graph`: `true` iff `is_full_domain`, `legal_domain_complete`, `unpaired_ind_variants == 0`, and `unpaired_ind_replies == 0`.
- `states_with_any_diagnostic`, `diagnostic_counts_by_prefix`, `diagnostic_counts_by_message`, `diagnostic_witnesses`: counts and concrete witnesses (FEN, `ind_state`, `active_state`, `selecting_rule`, `candidates`, `diagnostics`, and BFS-reconstructed `reaching_line` from a legal start) for every non-empty `step.diagnostics`.
- `rule_3_4_audit`:
  - `total_reached_3_4_states`
  - `cardinality_buckets`: explicit counts for `"0"`, `"1"`, `"2"`, and `">2"`
  - `cardinality_not_2_count`
  - `non_2_witnesses`: concrete FEN, memory, candidates, diagnostics, and reaching line from a legal start for any `3.4` state with cardinality `!= 2`.
- `per_rule_invocation_counts`, `per_rule_cardinality_distributions`, `per_rule_star_claimed`: exact reachability and candidate-cardinality histogram for every selecting rule reached across the full graph.

### Separate Verdicts
- `verdict.behavioral_equivalence`: `true` iff independent and author graphs match completely across all `175,168` starts, all paired states, all White candidate variants (including identical-UCI/different-memory), all Black replies, all terminals, all successor boards/memories, all root `L(s)` values, source identity, and 0 unvisited/unreachable author nodes.
- `verdict.supplemental_independent_instruction_audit_clean`: `true` iff `covers_full_independent_reachable_graph`, `states_with_any_diagnostic == 0`, `rule_3_4_audit.cardinality_not_2_count == 0`, `supplemental_star_violations == 0`, and `supplemental_instruction_gaps == 0`.
- **These two verdicts are independent:** matching implementations (`behavioral_equivalence == true`) do **not** settle an instruction-obligation or diagnostic failure (directly demonstrated by Control 12a).

---

## 5. Passing Controls for `comparison_v2.py`

Executed via `ulimit -v 6291456 && python3 /work/test_comparison_v2_controls.py` (verbatim log in [comparison-v2-controls-output.log](file:///work/comparison-v2-controls-output.log); exit status `0`, elapsed ~2s):

| Control | What It Verifies | Observed Result | Limitations |
| --- | --- | --- | --- |
| **Controls 1–10 (Regression)** | All 10 base controls from `test_comparison_controls.py` routed directly through `comparison_v2.run_comparison_v2` | `10/10` passed | Tests bounded mini fixtures, not the full 175,168-start production graph. |
| **Control 11 (Positive `3.4` & reachability audit)** | 6 real starts including `(e4, d5, a8)` directly reaching `3.4`; checks per-rule invocation sums, per-rule cardinality histograms, and `3.4` cardinality `== 2` | `distinct_audited=165`, `reached_rules=25`, `r34_buckets={'0': 0, '1': 0, '2': 17, '>2': 0}`, `behavioral_equivalence=True`, `supplemental_independent_instruction_audit_clean=True` | Bounded 6-start fixture. |
| **Control 12a (Negative suppressed `3.4` — BOTH sides match!)** | Both selector wrapper and matching author graph suppress `e4e5` on `k7/8/8/3R4/4K3/8/8/8 w - - 0 1`, emitting `1` candidate `e4d4` + `3.4_NOTE` diagnostic | `behavioral_equivalence=True` **AND** `supplemental_independent_instruction_audit_clean=False`, `r34_buckets['1']=1`, `states_with_any_diagnostic=1`, witness captured with FEN, state, candidates, and reaching line | Synthetic suppressed selector wrapper. |
| **Control 12b (Negative suppressed `3.4` card=1 via UNMODIFIED `krk_quarter_board.py`)** | Invokes **actual unmodified** `kqb.evaluate_white_turn` at `continue_rule("3.4")` on `8/8/8/3R4/4K3/2k5/8/8 w - - 0 1` (BK `c3` attacks `d4`) | Unmodified selector emits `candidates=['e4e5']` (card `1`) and `3.4_NOTE: geometric candidate e4d4 is illegal.`; `comparison_v2` catches `r34_buckets['1']=1`, `states_with_any_diagnostic=1`, witness captured, `supp_audit_clean=False` | Uses forced `continue_rule("3.4")` initial state to force a suppressed-target board through unmodified `krk_quarter_board.py`. |
| **Control 12c (Negative suppressed `3.4` card=0 via UNMODIFIED `krk_quarter_board.py`)** | Invokes **actual unmodified** `kqb.evaluate_white_turn` at `continue_rule("3.4")` on `k7/8/8/3R4/3K4/8/8/8 w - - 0 1` (WK `d4` on R's file, `d5` occupied by R) | Unmodified selector emits card `0`, `INSTRUCTION_GAP(3.4)`, and both real `3.4_NOTE` diagnostics; `comparison_v2` catches `r34_buckets['0']=1`, `supplemental_instruction_gaps=1`, witness captured | Uses forced `continue_rule("3.4")` initial state. |
