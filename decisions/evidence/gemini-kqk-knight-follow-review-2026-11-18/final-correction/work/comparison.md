# Code-Aware Author Comparison: KQK Knight Follow Method

## 1. Executive Summary & Verdict

The coordinator executed the committed independent comparator ([comparison.py](file:///work/comparison.py), SHA-256 `98bd047d1ee583d4b06eebedc9e1e0da4b943928a3600826812cf854d9f3661d`) across the entire legal domain of 144,508 White-to-move starts and all reachable paired states in an isolated, network-disabled environment, requiring complete author-node coverage.

### Key Verification Verdicts
1. **Source Identity Verification: PASSED.**
   - Author runtime identity matches [build-identity.json](file:///work/author-comparison/build-identity.json) (`runtime: "f22ca3c8c77ccf8d"`).
   - Author graph file SHA-256 matches [input-hashes.json](file:///work/author-comparison/input-hashes.json) (`78b00743cd162a0a4e49e768118865909367bde8444067e94d1c7d61700b5b1c`).
   - Author uncompressed graph content SHA-256 matches [build-identity.json](file:///work/author-comparison/build-identity.json) (`76c3d29cbe07da6cfd450b88560014a037326e6ce84ef1d3e96a05f91bc00753`).
2. **Domain & Root Correspondence: 100% COMPLETE.**
   - All 144,508 legal KQK starts enumerated independently match the author root nodes one-to-one.
   - All 144,508 independent root longest-line values $L(s)$ match author root values with **0 differences**.
3. **Paired State Traversal: COMPLETE EQUIVALENCE.**
   - Visited 270,648 paired reachable states.
   - Evaluated 584,392 White candidate moves and 1,922,312 legal Black replies / successor memories.
   - Visited 176,756 author nodes out of 176,756 total (**100% author node coverage, 0 unexamined author nodes**).
   - **0 mismatches** across all 9 comparison categories.

---

## 2. Comparison Metrics & Verification Figures

The official run summary is recorded in `/work/comparison-results/full-comparison/work/full-comparison-summary.json`:

| Metric Category | Count / Value | Details |
| :--- | :--- | :--- |
| **Legal Starting Roots Examined** | **144,508 / 144,508** | Full legal KQK White-to-move domain ($100.0\%$) |
| **Paired Reachable States Visited** | **270,648** | BFS paired state graph traversal $(u, M)$ |
| **Author Nodes Examined** | **176,756 / 176,756** | **0 unexamined author nodes** ($100.0\%$ author graph coverage) |
| **White Candidate Sets Compared** | **270,648** | Complete candidate sets evaluated on White turns |
| **White Candidate Moves Compared** | **584,392** | Every individual permitted candidate move variant |
| **Black Replies Compared** | **1,922,312** | Every legal Black reply branching across all choices |
| **Successor Memories Compared** | **1,922,312** | Semantic equivalence evaluated on all successor turns |
| **Root Values $L(s)$ Compared** | **144,508** | Independent $L(s)$ vs Author node $L(s)$ |
| **White Candidate Mismatches** | **0** | No missing, extra, or mismatched candidate moves |
| **Selecting Rule Mismatches** | **0** | All selecting rules match normalized author labels |
| **Black Reply Mismatches** | **0** | Author edge replies exactly equal chess legal moves |
| **Successor Board Mismatches** | **0** | All destination board FENs match exact move outcomes |
| **Successor Memory Mismatches** | **0** | All successor memories match under semantic mapping |
| **Terminal Outcome Mismatches** | **0** | All 32 checkmates and non-terminal states match |
| **Root Value $L(s)$ Mismatches** | **0** | Every single root $L(s)$ matches author value |
| **Source Identity Mismatches** | **0** | Verified runtime `f22ca3c8c77ccf8d` and graph hashes |
| **Root Domain Mismatches** | **0** | Exact 1-to-1 bijection on 144,508 starts |
| **Traversal Execution Duration** | **857.27 s** | $14.28\,\text{min}$ in network-disabled bubblewrap container |

> [!NOTE]
> **Clarification on Bounded Smoke Test Domain Warning:**
> In the preliminary 200-root smoke test, `root_domain_mismatches` was reported as 2 because a 200-element slice was passed to the domain cardinality check (`len == 144508`). This was strictly a limitation of the bounded test scope. In the complete coordinator run, all 144,508 starts were supplied, confirming 0 root domain mismatches.

---

## 3. Semantic Mapping Across Representations

Equivalence was verified at the semantic level rather than requiring identical raw string representations:

### 3.1 Normalized Selecting Rules vs Descriptive Strings
- **Independent Selector:** Outputs canonical rule identifiers (`"1.1"`, `"1.2"`, `"1.3"`, `"2.1"`, `"3.1"`, `"3.2"`, `"3.3"`, `"3.4"`, `"3.5"`, `"3.6"`, `"4.1"`, `"4.2"`).
- **Author Graph:** Uses descriptive edge strings (`"1.1 Build a quarter cage"`, `"3.2 Invert from edge rank"`, etc.).
- **Normalization:** The leading token of the author edge string (`author_rule.split()[0]`) was extracted and compared against the independent selector's rule. The rule selection matched in **100% of the 270,648 compared states**.

### 3.2 Full Memory Semantics vs Raw State Memory
The author implementation represents memory as `Queen(Play { phase: Phase })` with `Phase` $\in$ `{BuildCage, ShrinkCage, ReachFinalCage, Mate}`. The independent implementation tracks explicit instruction continuation tokens:

1. **Root Position Dispatch:**
   - Independent starts in `phase: 1` and checks forward. If a valid quarter cage exists and can shrink, it advances forward to Phase 2; if it cannot shrink, to Phase 3; if target cage reached, to Phase 4.
   - Author calls `starting_phase(king, queen, black)` at node creation, dynamically assigning `BuildCage`, `ShrinkCage`, `ReachFinalCage`, or `Mate`.
   - *Equivalence:* Both evaluate to the identical operational phase on White turn entry, generating identical candidate move sets and choosing identical rules.

2. **Phase 1 Rule 1.2 Continuation:**
   - Independent assigns candidate successor memory `after_black_1.2`. Upon Black's reply, `next_memory_after_black` immediately evaluates the resulting board: if a valid cage exists, it sets `phase: 2`; otherwise `rule: 1.1`.
   - Author assigns `next_phase = Phase::BuildCage` to the White move action. The target White node retains `Queen(Play { phase: BuildCage })`. On White turn entry from that target node, author's `moves()` evaluates `starting_phase(king, queen, black)`: if a valid cage was formed, it resolves to `ShrinkCage` (or `ReachFinalCage`/`Mate`); if not, it remains `BuildCage` and continues with `1.1`.
   - *Equivalence:* Both representations activate the exact same effective phase and select the exact same rule and move on the successor turn.

3. **Phase 2 Skip:**
   - When a valid quarter cage cannot be shrunk further, independent falls forward from Phase 2 entry to Phase 3. Author reassigns `Phase::ReachFinalCage`. Both enter Phase 3 without defect.

4. **Phase 3 Target-Cage Transition:**
   - When Rule 3.1, 3.4, or 3.5 creates the target cage, independent sets `phase: 4` or `rule: 4.1`. Author checks `final_squares(...).is_some()` and sets `next_phase = Phase::Mate`. Both enter Phase 4.

5. **Terminal Checkmate:**
   - When a move delivers mate, independent sets `MethodMemory(kind="finished", target="mate")`. Author marks Black reply as `-` and target node as `-`. Both terminate immediately.

---

## 4. Control Suites & Actual Scopes

All controls were executed by the coordinator in network-disabled namespaces and passed completely:

### 4.1 Original Controls Suite (`test_comparison_controls.py`)
- `test_01` & `test_02`: Injected missing and extra White choices detected (`white_candidate_mismatches > 0`).
- `test_03`: Injected omitted Black reply detected (`black_reply_mismatches > 0`).
- `test_04` & `test_05`: Injected corrupted successor board and corrupted successor memory detected.
- `test_06` & `test_07`: Incomplete legal domain enumeration and hash mismatches rejected.
- `test_08`: Non-mate move claiming terminal mate detected (`terminal_mismatches > 0`).
- `test_09`–`test_12`: Positive controls on Rule 1.2 branching, Phase 2 skip, Phase 3 target cage transition, and Rule 4.1 king detour verified.
- `test_13`: Evaluated candidate grouping logic for multiple variants under identical UCI moves.

### 4.2 Additional Direct Controls Suite (`additional_comparison_controls.py`)
- **Same-Move / Wrong-Memory Variant Traversal:**
  Closed the scope gap of original `test_13` by actually invoking `Comparator.run_traversal` with an injected second candidate sharing the same UCI move (`b1b3`) but with a semantically wrong successor memory (`phase:1` instead of `phase:3`/`rule:3.1`), keeping the valid original candidate first. The comparator traversed all variants and detected **22 successor-memory mismatches** across downstream lines. This proves that any comparator silently collapsing candidates by UCI or choosing `matching[0]` would fail.
- **Changed Root Longest Value $L(s)$:**
  Corrupted an independent root value ($L=29$ vs author $L=19$) through `Comparator.compare_root_values`, successfully detecting `root_value_mismatches: 1`.
- **Runtime Header Identity Enforcement:**
  Constructed a test graph with consistent SHA-256 metadata matching `build-identity.json` but a corrupted line 1 runtime header (`corrupted_runtime_id_12345` vs expected `f22ca3c8c77ccf8d`), confirming that `verify_author_source_identity` raises `ValueError: Runtime identity mismatch` rather than short-circuiting on matching file hash.

---

## 5. Conclusion

The author's production implementation and the frozen independent implementation are **completely equivalent in game-playing semantics, rule selection, candidate sets, legal reply branching, destination boards, memory transitions, and longest line values across the entire legal domain of 144,508 starts**.
