# Access Addendum — Stage 2 Preparation Follow-Up (`2026-10-26T19:39:35Z`)

## 1. Session & Model Identity
- **Stage:** Stage 2 Preparation Follow-Up Only (Generic Harness Reporting Revision for `--save-per-start` and Exact Integer Sums; `full_run_started = false`)
- **Timestamp (UTC):** `2026-10-26T19:39:35Z`
- **Conversation ID:** `8bf3fcd8-b914-4573-991f-c73e189de395`
- **Requested / Active Model:** `Gemini 4 Argon (High)` (`EFFORT LEVEL: 1.00` in system instruction)
- **Subagent Delegation / Model Switching:** None (`invoke_subagent`, `define_subagent`, `search_web` were never called; no model switch occurred).

## 2. Prior CLI Stream-Interruption & Server-Restart Notice Disclosure
- As disclosed in `/work/access.md`, `/work/access-supplement.md`, and `/work/measurement/access-stage2-prep.md`, earlier turns experienced provider stream interruptions (`Error: The stream was interrupted`) and CLI result status `ERROR` after saving deliverables even when the coordinator process exited zero.
- At the start of this turn (`2026-10-26T19:35:41Z`), a system notice reported a server restart (`All your subagents and background tasks have been stopped due to server restart`); no subagents or background tasks had been running.
- First-stage deliverables remain frozen in Git commit `c52a48e88e4461609b2728f75158ed02f9b3d063`, and the previous Stage 2 preparation state was committed in `1113a92` and preserved under `*_1113a92*` filenames.

## 3. Coordinator Feedback Addressed (Reporting-Only Revision)
- **Feedback:** The coordinator verified that the `1113a92` control rerun passed and the independent start count ran, but the intended full command (`python3 /work/measurement/harness.py full-run --output-json /work/measurement/full_run_summary.json --save-per-start /work/measurement/per_start_results.jsonl`) was rejected by `argparse` before traversal because `--save-per-start` was not yet registered in `harness.py`.
- **Exact Revision Made:**
  - Lines 1–859 of `/work/measurement/harness.py` (`enumerate_legal_kqk_starts()` and `MeasurementEngine`) are **completely unchanged** from `harness_1113a92.py`.
  - Lines 860–1115 of `/work/measurement/harness.py` were updated to:
    1. Add `build_per_start_record(start_index, ev)` and incremental per-start JSONL writing (`--save-per-start PATH`) on both `smoke` and `full-run` for every start (including failures).
    2. Add exact integer sums (`successful_cohort_sum_L`, `all_starts_sum_L`, `all_starts_denominator`, `failed_start_length_treatment`, `per_start_jsonl_path`, `per_start_records_written`) to the summary JSON while keeping all existing aggregate fields and witnesses.
    3. Factor out `build_arg_parser()` so `controls.py` (`control_8_per_start_jsonl_and_summary_sums`) directly verifies CLI argument parsing of the exact intended `full-run` command alongside mixed-batch per-start JSONL output.

## 4. Toolchain & Library Identities
- **Python:** `Python 3.14.4` (`/usr/bin/python3`)
- **Chess Mechanics Library:** Local read-only `python-chess` version `1.11.2` at `/work/chess` (`__version__ = "1.11.2"`)

## 5. SHA-256 Hashes of All Active & Preserved Files
| Path | SHA-256 | Role |
|---|---|---|
| `/work/prompt.md` | `5f8b5d6c30b48cf708a25650747b2b377006f1d240e34a0e3592e494bf414b13` | Frozen Stage 1 prompt |
| `/work/instructions.md` | `b0b1a7c04471d9d6c1506b3c00ef9e99397f16d672ca369e5ca77bc5cc8a4794` | Frozen Stage 1 instructions |
| `/work/reading.md` | `84976f25f3de715fa9ca10bff8cf614fe0fa762ea49db7270572991652c7e96f` | Frozen Stage 1 reading report |
| `/work/selector.py` | `f69baca76716a4e1b789ac5fec901433ab6ba5a055955c06f921b081878e5e90` | Frozen Stage 1 selector |
| `/work/measurement/harness.py` | `152756b385e9b7ed894342ab4d6d8a9b5c2d55d961d9f3b3be7ea2b866b64c95` | Revised generic measurement harness (`--save-per-start` + integer sums) |
| `/work/measurement/controls.py` | `87c6d7d3dc95edd3708727c847db8b787488a829996996bf40c107069ee9ba09` | Revised control suite (9 controls including CLI + JSONL control) |
| `/work/measurement/controls_output.json` | `2cd7661b2623e962f1a194ffcc0d61f40721dd85a95e6d92cad3c90bf3fe28c8` | Verified output of 9 controls (`all_controls_passed: true`) |
| `/work/measurement/controls_per_start_sample.jsonl` | `3c0b3761a5435814ee15f3906dcbed10ef2786d4362c1d898f1a176558695586` | Per-start JSONL sample from Control 8 (1 success + 1 failure) |
| `/work/measurement/count_starts_output.json` | `ac22c1e1b4bc0bedb9de3371ffb5ce1a55034f83f85162e49e0eceb0cbf91cc1` | Legal KQK start count output (`144,508`) |
| `/work/measurement/smoke_output.json` | `faeba7c5c142c8d2d0712d7c36cb4522f9e35739c50eb9ef91e8f36124fdb100` | Revised 6-position smoke summary output |
| `/work/measurement/smoke_per_start.jsonl` | `8fa727539c4db188ff8e929f20e76c0fc5f961919f04e684c36b05116e1ff503` | Revised 6-position smoke per-start JSONL output |
| `/work/measurement/measurement-plan.md` | `9e9d2382929e426a43ecfe7d70f8c63a75fec497647013c50eda7a0aded3bde4` | Updated Stage 2 measurement plan |
| `/work/measurement/access-stage2-prep.md` | `bf9840d791afb2393d24355fe96436b849827fb4163e2537cd3f2d49a7bb1467` | Preserved initial Stage 2 access addendum (`1113a92`) |
| `/work/measurement/harness_1113a92.py` | `1a44132e1d2ff02b1ee26fcd17a91c275d82e1894d6373e42cdd68c863abc57e` | Preserved `1113a92` version of `harness.py` |
| `/work/measurement/controls_1113a92.py` | `6b586eb0f8b4b2455582998dc156e9f9e7e272209a2bb078b619ae586dbf3b50` | Preserved `1113a92` version of `controls.py` |
| `/work/measurement/controls_output_1113a92.json` | `fe3592d0e4ee8b31b289286f3c0cdbb3c1417e7bb4d8c9ecf96aacd231aacd43` | Preserved `1113a92` version of `controls_output.json` |
| `/work/measurement/smoke_output_1113a92.json` | `8697d29a4c7e1ca9e6c7c19f5666bff3079641a8f4b6b8b175dfc425cce867e7` | Preserved `1113a92` version of `smoke_output.json` |
| `/work/measurement/measurement-plan_1113a92.md` | `b84fd5b2ef9834e0ea307d115fcf87259e05fa33f64fda6d051701f5fc933ebe` | Preserved `1113a92` version of `measurement-plan.md` |
| `/work/measurement/measurement-ready_1113a92.json` | `275695a464f3d9cd39aaf4e253a180f9c77933f3f04d2c913b8ac7338a553537` | Preserved `1113a92` version of `measurement-ready.json` |
| `/work/measurement-ready_1113a92.json` | `275695a464f3d9cd39aaf4e253a180f9c77933f3f04d2c913b8ac7338a553537` | Preserved `1113a92` root copy of `measurement-ready.json` |
| `/work/measurement/harness_v1.py` | `6376a41860fa52affa5c0738407f48a6666403fe6fade4ef8230e76d16b61b54` | Preserved initial draft of `harness.py` |
| `/work/measurement/controls_v1.py` | `e0b00e87f431395f597d8c4223dedd23efba8ff974b9e3604561775528438c62` | Preserved first draft of `controls.py` |
| `/work/measurement/controls_v1_error.txt` | `625bb05a9f428668754a5f0c1136e3a4444cefc67034a57fcdaea1571315306b` | Preserved first draft failure traceback |
| `/work/measurement/controls_v2.py` | `5f0794f71c8f928873411c58e1a0b67cd0a45e29c74771309651ddf15f96f057` | Preserved second draft of `controls.py` |
| `/work/measurement/controls_v2_output.json` | `99cab552136c93973b99603670218de12105a80e5750ea5c29fd3d1971eae545` | Preserved second draft output |

## 6. Execution Boundary Confirmation
- Only the 9 synthetic controls (`controls.py`) and the 6-position limited smoke test (`harness.py smoke --output-json ... --save-per-start ...`) were run.
- **No full-domain traversal (`144,508` starts) or background job has been started (`full_run_started = false`).**
