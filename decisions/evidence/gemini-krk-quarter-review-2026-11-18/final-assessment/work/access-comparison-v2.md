# Stage-Three Revised Comparator (`v2`) Access Log

> Supplements [access.md](file:///work/access.md), [access-implementation.md](file:///work/access-implementation.md), [access-measurement.md](file:///work/access-measurement.md), [access-assessment.md](file:///work/access-assessment.md), and [access-comparison.md](file:///work/access-comparison.md) without modifying any prior frozen file.

## Observable Model, Environment, and Libraries

- **Date / Timestamp (UTC metadata):** `2026-11-18T13:56:12Z` onward (Stage-3 `v2` comparator preparation checkpoint)
- **Agent / Harness:** Antigravity CLI (Google DeepMind)
- **Observable Model / Effort:** Gemini 4 Argon (effort level: High), unchanged (no model switching; exact checkpoint/build version unknown).
- **OS / Runtime:** Linux; `Python 3.14.4`; `python-chess 1.11.2`.
- **Tools Used:** `write_file`, `edit_file`, `run_command` (sandboxed, no network access, no browsing, no delegation, no Rust rebuild, no full comparison run yet).

## New Inputs Received

- User instruction requesting a separately named revised comparator extending paired traversal to audit `step.diagnostics`, explicit Rule `3.4` cardinality buckets (`0`, `1`, `2`, `>2`) with witnesses, per-rule invocation counts and candidate-cardinality distributions, a negative control detecting a suppressed `3.4` alternative, and strict separation between behavioral equivalence and the supplemental instruction-audit verdict, while leaving all earlier files and the frozen selector unchanged. No new author material or clarifications were supplied.

## Files Created in This Checkpoint

1. [comparison_v2.py](file:///work/comparison_v2.py) (`sha256: 0aa9a7a5b63f9738951ead231e9eb9369946d976056cbf4db9d43e9cfb8615eb`) — Revised comparator importing `comparison.py` helpers and adding the supplemental frozen-selector diagnostic, Rule `3.4` cardinality, and per-rule reachability audits.
2. [test_comparison_v2_controls.py](file:///work/test_comparison_v2_controls.py) (`sha256: e72b3b94998e0f514da717576d9e258ec5000e9db777cb3d955e5daaeeac1f68`) — Control suite regressing base Controls 1–10 plus Control 11 (positive `3.4`/reachability audit) and Control 12 (negative suppressed-`3.4` controls 12a/12b/12c, including unmodified `krk_quarter_board.py` emitting real `3.4_NOTE` diagnostics).
3. [comparison-v2-controls-output.log](file:///work/comparison-v2-controls-output.log) — Verbatim passing control output under `ulimit -v 6291456`.
4. [comparison-plan-v2.md](file:///work/comparison-plan-v2.md) — Explicit SHA-256 table, full-run command, supplemental audit schema, verdict separation, and passing control table.
5. [access-comparison-v2.md](file:///work/access-comparison-v2.md) — This access addendum.

## Frozen File Integrity

- Unchanged frozen selector: [krk_quarter_board.py](file:///work/krk_quarter_board.py) (`sha256: 5d295d08b4e3a2120ea5b628781090ef58c31e0dddd8f8433b74f6131864626d`).
- Unchanged frozen v1 comparator and controls: [comparison.py](file:///work/comparison.py) (`sha256: dd439e85cf3147664b445a312596286e5f5c8c7aeeffa89420ab8df1e6d90fac`), [test_comparison_controls.py](file:///work/test_comparison_controls.py) (`sha256: 7790c65f89b6f6600ea80dc1774000db3697da20167fffcfaa4b1e2c8c42a0a7`).
- All Stage-1 and Stage-2 artifacts (including `independent-measurement-assessment.md` and `measurement.md` with their original Stage-2 reporting limitation) remain completely unchanged.
