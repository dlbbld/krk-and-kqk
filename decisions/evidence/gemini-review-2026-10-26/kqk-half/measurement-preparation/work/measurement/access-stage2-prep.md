# Access Addendum — Stage 2 Preparation (`2026-10-26T19:17:30Z`)

## 1. Session & Model Identity
- **Stage:** Stage 2 Preparation Only (Exhaustive Measurement Harness, Controls, and Plan; `full_run_started = false`)
- **Timestamp (UTC):** `2026-10-26T19:17:30Z`
- **Conversation ID:** `8bf3fcd8-b914-4573-991f-c73e189de395`
- **Requested / Active Model:** `Gemini 4 Argon (High)` (`EFFORT LEVEL: 1.00` in system instruction)
- **Subagent Delegation / Model Switching:** None (`invoke_subagent`, `define_subagent`, `search_web` were never called; no model switch occurred).

## 2. Prior CLI Stream-Interruption Disclosure
- As disclosed in `/work/access.md` and `/work/access-supplement.md`, earlier turns experienced provider stream interruptions (`Error: The stream was interrupted`) and CLI result status `ERROR` after saving deliverables even when the coordinator process exited zero.
- Stage 1 deliverables were verified intact and retained by the coordinator in Git commit `c52a48e88e4461609b2728f75158ed02f9b3d063`.

## 3. Toolchain & Library Identities
- **Python:** `Python 3.14.4` (`/usr/bin/python3`)
- **Chess Mechanics Library:** Local read-only `python-chess` version `1.11.2` at `/work/chess` (`__version__ = "1.11.2"`)
- **Standard Library Modules Used:** `argparse`, `collections`, `dataclasses`, `hashlib`, `json`, `pathlib`, `sys`, `time`, `typing`

## 4. Frozen First-Stage Files Verified Unchanged (Commit `c52a48e88e4461609b2728f75158ed02f9b3d063`)
| Path | SHA-256 |
|---|---|
| `/work/prompt.md` | `5f8b5d6c30b48cf708a25650747b2b377006f1d240e34a0e3592e494bf414b13` |
| `/work/instructions.md` | `b0b1a7c04471d9d6c1506b3c00ef9e99397f16d672ca369e5ca77bc5cc8a4794` |
| `/work/reading.md` | `84976f25f3de715fa9ca10bff8cf614fe0fa762ea49db7270572991652c7e96f` |
| `/work/selector.py` | `f69baca76716a4e1b789ac5fec901433ab6ba5a055955c06f921b081878e5e90` |
| `/work/SELECTOR_README.md` | `94b250e0861eedad24ae9fe6289e9a106fd4796511ef6a757903b66ac8135879` |
| `/work/games.md` | `b50f63cdcf0825fee2c3de3c8514f35f42157f1b0b8ad43330a819d70d16bb14` |
| `/work/games_raw_output.json` | `daa5a66cfa6f63a3f7b86199a4faf1242c2f7b30f49ad9be236cf1bed6da5e4a` |
| `/work/usability.md` | `cba1490d870ed019ba8f9ed80eecb99171ea6fcc7c8826d3a6d233dc274ff7d5` |
| `/work/access.md` | `29b15cefbaa126c0adcc25ee1381ce3ad510d53ded37fa2735be81d6e2c3ce5e` |
| `/work/first-stage-errata.md` | `dfaac3ab0a8112826b484ca0983bbff251fc4e2b63e6d9f0b5a007a3312e5e1f1` |
| `/work/games-supplement.md` | `3d742de1e74e27b4dda5304fd0a7e30510a5720dd4fd02d5a6ecd90925d7c683` |
| `/work/game4_replacement_raw.json` | `174e8a64285b59bcfebf76e4029c961a130687e1e9935196c68f11c6dfc2ebf1` |
| `/work/access-supplement.md` | `696077fdbcf8061489e1f192930e0f78235559ed73173c7c8ff119c8b13f381f` |

## 5. Stage 2 Preparation Files Created in `/work/measurement/`
| Path | SHA-256 | Description |
|---|---|---|
| `/work/measurement/harness.py` | `1a44132e1d2ff02b1ee26fcd17a91c275d82e1894d6373e42cdd68c863abc57e` | Generic exhaustive measurement harness calling unchanged `/work/selector.py` |
| `/work/measurement/harness_v1.py` | `6376a41860fa52affa5c0738407f48a6666403fe6fade4ef8230e76d16b61b54` | Initial version of `harness.py` prior to adding depth bound in `_get_subtree_summary` and `if not is_state_cycle:` guard in `dfs_white` |
| `/work/measurement/controls.py` | `6b586eb0f8b4b2455582998dc156e9f9e7e272209a2bb078b619ae586dbf3b50` | Synthetic control suite (8 controls) testing universal quantification, 2-fold vs. 3-fold repetitions across distinct states on both turns, cycles, DEEP RED continuation mismatch, `(*)` violations, and gaps |
| `/work/measurement/controls_output.json` | `fe3592d0e4ee8b31b289286f3c0cdbb3c1417e7bb4d8c9ecf96aacd231aacd43` | Verified output of `controls.py` (`all_controls_passed: true`) |
| `/work/measurement/controls_v1.py` | `e0b00e87f431395f597d8c4223dedd23efba8ff974b9e3604561775528438c62` | First draft of `controls.py` (retained per protocol) |
| `/work/measurement/controls_v1_error.txt` | `625bb05a9f428668754a5f0c1136e3a4444cefc67034a57fcdaea1571315306b` | Traceback from `controls_v1.py` (unforced Black move on `b8` allowed `b8c7`) |
| `/work/measurement/controls_v2.py` | `5f0794f71c8f928873411c58e1a0b67cd0a45e29c74771309651ddf15f96f057` | Second draft of `controls.py` (retained per protocol) |
| `/work/measurement/controls_v2_output.json` | `99cab552136c93973b99603670218de12105a80e5750ea5c29fd3d1971eae545` | Output from `controls_v2.py` before changing `g6b6` (stalemate) to `g6a6` (mate) in Control 3 and `b1b8` to `b1b7` in Control 6 |
| `/work/measurement/count_starts_output.json` | `ac22c1e1b4bc0bedb9de3371ffb5ce1a55034f83f85162e49e0eceb0cbf91cc1` | Output of `harness.py count-starts` (`144,508` legal KQK starts) |
| `/work/measurement/smoke_output.json` | `8697d29a4c7e1ca9e6c7c19f5666bff3079641a8f4b6b8b175dfc425cce867e7` | Output of 6-position limited smoke test (`harness.py smoke`) |
| `/work/measurement/measurement-plan.md` | `b84fd5b2ef9834e0ea307d115fcf87259e05fa33f64fda6d051701f5fc933ebe` | Stage 2 measurement plan |

## 6. Execution Boundary Confirmation
- Only synthetic controls (`controls.py`), legal-start enumeration count (`harness.py count-starts`), and the 6-position smoke test (`harness.py smoke`) were executed.
- **No full-domain traversal (`144,508` starts) or background job has been started (`full_run_started = false`).**
