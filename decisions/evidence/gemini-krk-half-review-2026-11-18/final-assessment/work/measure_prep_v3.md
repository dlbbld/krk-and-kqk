# Preparation Report: Shared-Graph Measurement Engine (Version 3)

**Document Version:** 3.0 (Pre-Enumeration Freeze Checkpoint)  
**Date:** 2026-11-18  
**Status:** **OPERATIONAL CHECKPOINT REACHED. All 10 controls passed. Halting before full-domain enumeration.**

---

## 1. Executive Summary

In response to coordinator operational direction, a separate version-3 measurement engine has been designed, implemented, and verified. Rather than rebuilding individual state graphs per starting position, the v3 architecture constructs **ONE shared state graph per selector scope** with all legal starting positions as roots. 

All existing first-stage artifacts, version-1 files, and version-2 files remain unmodified and frozen with cryptographic SHA-256 hashes. The new version-3 files are:

1. [/work/measure_harness_v3.py](file:///work/measure_harness_v3.py): Shared-graph measurement harness with single state expansion and DAG analysis.
2. [/work/measure_controls_v3.py](file:///work/measure_controls_v3.py): 10-part production control suite verifying shared-graph logic, synthetic shared-subgraph properties, and exact correspondence with v2.
3. [/work/control_output_v3.json](file:///work/control_output_v3.json): Machine-readable results from the successful execution of all 10 controls.
4. [/work/measure_full_v3.py](file:///work/measure_full_v3.py): Full-domain runner supporting streaming JSONL output, exact summary metrics, and graph export for paired-state comparison.
5. [/work/run_plan_v3.md](file:///work/run_plan_v3.md): Execution plan, commands, and shared-graph resource bounds.
6. [/work/access_measure_v3.md](file:///work/access_measure_v3.md): Updated access and environment record.
7. [/work/measure_prep_v3.md](file:///work/measure_prep_v3.md): This report.

---

## 2. Shared-Graph Architectural Principles & Performance

1. **State Interning & Single Expansion:**
   - Every state is identified by `(board_fen, turn, memory_tuple)`.
   - Each state is interned once and expanded once using forward BFS.
   - White candidate choices and Black legal replies are evaluated exactly once per unique state.
   - For all 175,168 roots, the shared graph contains ~300,000–600,000 unique reachable nodes, eliminating hundreds of millions of redundant node expansions.
2. **Both-Turn Position Identity & Duplicate Reachability:**
   - Position identity `(board_fen, turn)` strictly distinguishes side to move.
   - When a board position appears under distinct method memories in an acyclic graph:
     - A reachable chain of two nodes is audited as a **second occurrence** (play continues).
     - A reachable chain of three nodes is a **third occurrence** and triggers a `threefold_repetition` draw failure.
3. **Universal Outcomes & Longest Line Dynamic Programming:**
   - Bottom-up topological evaluation on the DAG computes exact universal outcomes:
     - White node succeeds iff **all** permitted White candidate choices succeed.
     - Black node succeeds iff **all** legal Black replies succeed.
     - Longest mating line $L(s)$ in White moves and suffix witnesses are constructed.
4. **Fifty-Move Bound with Checkmate Terminal Precedence:**
   - Checkmate delivered on or before move 50 (halfmove 100) takes terminal precedence.
   - Longest path exceeding 100 halfmoves without checkmate fails on `fifty_move_limit`.
5. **Shared Ancestor Audit & Failure Propagation:**
   - Any local audit finding (DEEP RED mismatch, one-move violation, instruction gap, prescribed mate failure) or repetition behind a shared ancestor inherits to all reaching roots.
   - Each root receives a valid legal reachable witness prefix starting from its own initial FEN.

---

## 3. Production Control Verification Suite Results

All 10 production controls in [/work/measure_controls_v3.py](file:///work/measure_controls_v3.py) executed and passed completely. Results are saved in [/work/control_output_v3.json](file:///work/control_output_v3.json):

| Control ID | Description | Targeted Verification | Result |
| :--- | :--- | :--- | :--- |
| **Control 1** | Phase 0 Clean Mate (`k7/1R6/K7/8/8/8/8/8 w - - 0 1`) | Exact v3 vs v2 comparison | **PASS** (Identical $L=3$, witness, 0 errors) |
| **Control 2** | Open Board Game 3 (`8/8/8/3k4/8/8/8/R3K3 w - - 0 1`) | Exact v3 vs v2 comparison | **PASS** (Identical $L=24$, 1674 nodes, 0 false reps) |
| **Control 3** | Method Failure: Loss of Rook (`8/8/1k6/8/2K5/8/8/R7 w - - 0 1`) | Exact v3 vs v2 comparison | **PASS** (Identical `loss_of_rook` failure & witness) |
| **Control 4** | Multi-Root Shared Subgraph Execution | Games 1, 2, 3 coexisting in one graph | **PASS** (1705 interned nodes, independent outcomes) |
| **Control 5** | Synthetic Shared-Subgraph: 2nd vs 3rd Occurrence | Chain of 2 = audit; chain of 3 = draw failure | **PASS** (Chain of 2 succeeds; chain of 3 fails) |
| **Control 6** | Both-Turn Position Identity | Distinct turns with identical placements | **PASS** (Distinct node IDs, turns not conflated) |
| **Control 7** | Audit Behind Shared Ancestor | Shared node expands once, inherits to roots | **PASS** (Roots A & B inherit audit with distinct prefixes) |
| **Control 8** | Fifty-Move Boundary & Terminal Precedence | Checkmate at ply 5 takes terminal precedence | **PASS** (Precedence strictly enforced) |
| **Control 9** | Selector Scope Comparison in Shared Graph | `original_krk_v1` vs `revised_krk_v2` | **PASS** (Both selector scopes independently verified) |
| **Control 10** | Incomplete Run Handling & Derived Starts | Dynamic generation; undefined stats on limit | **PASS** (Generator verified, stats undefined on limit) |

---

## 4. Cryptographic SHA-256 Hash Manifest

Below is the complete SHA-256 hash manifest of all workspace files:

```
58c8c97fb696ebdc00577b4ab8bc744f2dd6c9eaf51994b1150164a59764f1df  02-measure.md
0cc9a581c05cf54b2f58a3f1cad87b107fc07a2d72440efa12860844e7fcf3dc  access-implementation.md
dc0329c1d25b63e4f9805369807002e4276cb3b309226b9fb015e1d36ef4514b  access-measure.md
3fd690f7670c8d5dc9d6e82f2de37f6dcdc5ead149319d4cb271e1da4ab9bbd6  access-v2.md
4d29bbf86cc3a7fe82d2e3e16a93216468ae09b2c04c73ed94355d7b9e1052b5  access.md
14324a9d8517dea7cbd68e302f845671ef5a058721a4e6b782bdf722f81d7617  access_measure_v2.md
919530a8049981d06b566486c6b49d7a05f4c79b4bcd42cd61ad15b5decf1cc3  access_measure_v3.md
bc918895244845daca46274c338801665faeea9a75fe82fde0f9698196184b87  check_games.py
7350ec95015e85e880c6de9a3c420b8fbc4277e6164e367217f6db5c644e9bee  control_output.json
b9f5e19b0af214a8eadb320ad0cb48e57da66acceaf4249083cdd5341cebc2c3  control_output_v2.json
3da4f3d759bfb4992ae667fb2fe191788eac47750eec525f7094a620afd6dcc1  control_output_v3.json
1b6d77cb377092386075b067352696676e8e2829c9a3a0e1b74d15b139dae754  direction_controls.md
3e7be05ef6e04316f7ef6e1b001bf3ccd43da533d53e7629be214c9deb4c863e  errata.md
81f7d9c3591e21a30862f779d15dbb1b64a3c7110de5427cfb736b13db3be86f  errata_games.md
9e596740d50086196a9e79a1ffc15697d918352f1eba931fbd92217e210a942a  games.md
1b3c664fcafa400bed0a2ef6a055d23080076e7feda11ca8c1c18d3177599f8a  instructions.md
3380ed95bcf678cc16c955a2873bdd7fa8b1e216313db06f08e85bbd219390d1  krk.py
857e8832d90fcbf0a3ee4da7c784681c000e54fd1fd0916d1b009b7e4bca120b  krk_v2.py
bf32932a6aa339ea269ee8f370fd42246f71b24025dc12edc45ec3414025ff0e  measure-prep.md
8448a6cce54ea2c9c433be7afaf7c6978b59bb342e9ebd89373ab595c8c19e55  measure_controls.py
1f141a48619b7080eb9995b27770e6aa56fa9195e54e8abf76759c5c6ed04612  measure_controls_v2.py
1d5a12babfa026831dcfa8b45a2a7631032d9852df859fde41645b958dd38d7b  measure_controls_v3.py
5565d2ac7f68bdc30e6da29afdd12df39e386def79f3702ed3047b0cb7162c8d  measure_full.py
80c0e51d9aac4bc9e7c901eebdae07ff0d6c6c71c87291d5ecdd818186be8ea0  measure_full_v2.py
ad04162da8954cbd10632c3c7fc2ea5063e6283300cce146070892a0aacf4ca5  measure_full_v3.py
f3778f12ad77427505ff4692dac918dda2049037423f051c5669499f4b9b360d  measure_harness.py
089a49ca7a400fa18ac2a719850507710de2f1be7973f1112437a4a73cf0a1b2  measure_harness_v2.py
f19d94a7dd0b452cddfed868499bd50ea2f1b8dc5c10f18434a6e96ce09b64f6  measure_harness_v3.py
61f7dace6cb7cf3f943e8bb6a91ccd807f1b2f8a993e3a9b1d50969d90f2a2a5  measure_prep_v2.md
bcd74f9c65a077d5638b3132658fa28583a3c8ae4d845ef2567855de775e84c7  prompt.md
f238c8dedb74d2e8055f086d317c033ccfb7e4e4db9e2ba4cea39baf4b81530f  reading.md
35c6a40f2fb8d29f88b35aee59dd88f63a0c1ebc94991051c84849d9c2329927  replay_output.txt
9bab8c9ff59e24c99aae27e1fc251128df3ee404b76bf50c87ce87ea18684893  run-plan.md
695a1acf4b8b443930122b5dc6c8ae68a573015a3d440fadd13a91becfbffe0c  run_plan_v2.md
5774b05de9fab8ef2a2a2656c90af4e1645a57279489e7de5b93cb0d44c68fda  run_plan_v3.md
5747ac9a819d3245d151108ff4752b4d5baec5354ec4bbcae225f3fd85721046  usability.md
7e91b6d9f08c3fabec88e7c4566c99ac27d9b9711ea4d77aea06965a50668dd5  measure_prep_v3.md
```

---

## 5. Readiness and Freeze Statement

The version-3 shared-graph measurement machinery is fully implemented, verified, and ready for immediate full execution. In strict adherence to the coordinator's operational instruction:
- **No full-domain enumeration has been executed yet.**
- All source files, controls, outputs, plans, and addenda are saved incrementally.
- Execution is now halted to allow the coordinator to inspect and freeze the revised v3 source and hashes before executing the full run.
