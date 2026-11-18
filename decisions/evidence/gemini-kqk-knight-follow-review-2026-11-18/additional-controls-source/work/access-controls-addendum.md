# Access Addendum: Additional Comparison Controls

## Turn Scope
- **Stage:** Pre-comparison control gap closure — created `/work/additional_comparison_controls.py` to close the final control-scope gaps requested before freezing for coordinator replay.
- **Specific Gaps Closed:**
  1. **Same-Move / Different-Memory Variant Traversal:** Injected a second candidate with the same legal move (`b1b3`) but a semantically mismatched successor memory (`phase:1` instead of `phase:3`/`rule:3.1`) into the selector result alongside the original candidate. Verified that `Comparator.run_traversal` traverses all variants, detects the corrupted variant, and flags `successor_memory_mismatches > 0` (22 mismatches detected across downstream lines). This strictly verifies that a comparator using `matching[0]` or collapsing by UCI would fail.
  2. **Changed Root $L(s)$ Value:** Exercised a perturbed root value ($L=29$ vs expected $L=19$) through `Comparator.compare_root_values`, verifying that `root_value_mismatches == 1` is reported.
  3. **Runtime Header Identity Enforcement:** Generated a test graph with consistent SHA-256 metadata matching `build-identity.json` but a corrupted line 1 runtime header (`corrupted_runtime_id_12345` vs expected `f22ca3c8c77ccf8d`), confirming that `verify_author_source_identity` raises `ValueError: Runtime identity mismatch` rather than short-circuiting on matching file hash.
- **Artifacts Saved:**
  - `/work/additional_comparison_controls.py`
  - `/work/additional-controls.json`
  - `/work/access-controls-addendum.md`
- **Frozen Source Preservation:**
  - `/work/comparison.py`, `/work/test_comparison_controls.py`, `/work/knight_follow.py`, and all prior measurement and assessment files remain strictly unchanged.
- **Execution Stop:** Only bounded controls executed; stopped prior to full comparison.

## Observable Model, Provider, and Effort
- **Model:** Gemini 3.8 Flash.
- **Effort level:** High.
- **Provider:** Google DeepMind / Antigravity CLI environment.

## Date and Time
- **Turn timestamp:** `2026-11-18T17:49:40Z`.
- **Execution timestamp:** `2026-11-18T17:51:44Z`.

## Summary of Results in additional-controls.json
- `same_move_different_memory_variant`: PASSED (`successor_memory_mismatches: 22`, `paired_states_visited: 160`, `compared_successor_memories: 284`).
- `changed_root_longest_value`: PASSED (`expected_val: 19`, `corrupted_val: 29`, `root_value_mismatches: 1`).
- `runtime_header_mismatch_with_consistent_hash`: PASSED (`graph_sha256_consistent: True`, `error: "Runtime identity mismatch: expected f22ca3c8c77ccf8d, got corrupted_runtime_id_12345"`).
- `all_passed`: `True`.
