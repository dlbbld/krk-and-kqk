# Stage-Three Access Addendum: Author Comparison Setup & Controls

## Turn Scope
- **Stage:** Code-aware author comparison setup — inspected author inputs under `/work/author-comparison/`, verified author source identity and SHA-256 hashes, implemented the paired reachable-state comparator (`/work/comparison.py`), implemented and passed all 13 fault-injection controls (`/work/test_comparison_controls.py`), ran a bounded 200-root smoke test producing `/work/comparison-summary.json` and `/work/comparison-states.jsonl`, documented `/work/comparison-plan.md`, and saved this access addendum.
- **Stop Boundary Enforced:** Bounded controls and smoke test completed; stopped prior to running full 144,508-start domain traversal for coordinator source freeze.
- **No modifications were made to frozen independent artifacts:** `/work/instructions.md`, `/work/prompt.md`, `/work/reading.md`, `/work/knight_follow.py`, `/work/games.md`, `/work/erratum.md`, `/work/usability.md`, `/work/measurement.py`, `/work/measurement.md`, `/work/independent-measurement-assessment.md`, `/work/replay-independent.py`, `/work/replay-independent.json`, and all prior `access*.md` records remain frozen and unchanged.
- **No browsing, no delegation, and no model switch occurred.**

## Observable Model, Provider, and Effort
- **Model:** Gemini 3.8 Flash (switched by user in metadata from Gemini 4 Argon prior to turn; observable in session context).
- **Effort level:** High.
- **Provider / Agent harness:** Google DeepMind / Antigravity CLI environment.
- **Exact model version / checkpoint / API identifier:** Unknown (not exposed in session metadata).

## Date and Time
- **Turn invocation timestamp (from `<ADDITIONAL_METADATA>`):** `2026-11-18T17:38:37Z`.
- **Pre-freeze controls verification timestamp:** `2026-11-18T17:47:28Z`.

## Runtime, Tools, and Libraries Used
- **Python:** `Python 3.14.4`
- **External chess library:** `python-chess` `1.11.2` (from `/work/chess`, ordinary chess move legality and terminal position checks).
- **Python standard library modules:** `__future__`, `argparse`, `collections`, `copy`, `dataclasses`, `gzip`, `hashlib`, `json`, `os`, `sys`, `time`, `typing`, `unittest`.
- **Tools used in this turn:**
  - `read_file` (inspected `/work/author-comparison/03-compare.md`, `build-identity.json`, `build.log`, `source/src/bin/kqk_daniel.rs`, `source/src/bin/support/measurement.rs`, `source/src/kqk/knight_follow.rs`, `source/src/kqk/geometry.rs`, `source/src/board.rs`, and previous `access-assessment.md`)
  - `write_file` (created `/work/comparison.py`, `/work/test_comparison_controls.py`, `/work/comparison-plan.md`, `/work/access-comparison.md`)
  - `edit_file` (targeted updates to `/work/comparison.py` and `/work/test_comparison_controls.py`)
  - `run_command` (sandboxed, `BypassSandbox: false`; verified SHA-256 hashes, ran unittest suite `test_comparison_controls.py`, ran 200-root smoke test of `comparison.py`)
  - `manage_task` (monitored background tasks)
- **Prohibited tools not used:** `search_web`, delegation/subagents, `swarm`, `run_workflow`, model switching.

## Files Read in This Turn
- `/work/author-comparison/03-compare.md`
- `/work/author-comparison/build-identity.json`
- `/work/author-comparison/build.log`
- `/work/author-comparison/input-hashes.json`
- `/work/author-comparison/author-graph.tsv.gz` (streamed and indexed for verification and comparison)
- `/work/author-comparison/source/src/bin/kqk_daniel.rs`
- `/work/author-comparison/source/src/bin/support/measurement.rs`
- `/work/author-comparison/source/src/kqk/knight_follow.rs`
- `/work/author-comparison/source/src/kqk/geometry.rs`
- `/work/author-comparison/source/src/board.rs`
- `/work/independent-results/full-independent/work/measurement-per-start.csv.gz`
- `/work/knight_follow.py` (imported unchanged at runtime)

## Author Source Identity
- **Author Candidate Commit:** `db07505aeccc5e7821bf128bf7ced447141f827d`
- **Author Runtime Identity:** `f22ca3c8c77ccf8d`
- **Author Binary SHA-256:** `271ee040096528294f95d75984d0c047f0344b3781b09f4f455b0e3d9db3bbe1`
- **Author Graph Compressed File SHA-256:** `78b00743cd162a0a4e49e768118865909367bde8444067e94d1c7d61700b5b1c`
- **Author Graph Uncompressed Content SHA-256:** `76c3d29cbe07da6cfd450b88560014a037326e6ce84ef1d3e96a05f91bc00753`

## Files Created in This Turn
- `/work/comparison.py` (`sha256: 98bd047d1ee583d4b06eebedc9e1e0da4b943928a3600826812cf854d9f3661d`)
- `/work/test_comparison_controls.py`
- `/work/comparison-summary.json`
- `/work/comparison-states.jsonl`
- `/work/comparison-plan.md`
- `/work/access-comparison.md`
