# Final Review and Assessment: KRK Half-Board Method

**Candidate Commit:** `8cd7d8c8a512ec7efbe200151825634d2599ccd5`  
**Runtime Source Identity:** `f22ca3c8c77ccf8d`  
**Binary SHA-256:** `8e31820aa0394a2aeb46c8970db3fae7ed2645a77f55f076862d218feda3b96c`  
**Author Production Graph SHA-256:** `8f99d046f3e11f1c6448965d75f362bfcfbae64ecd3c480005cca8a01587b78d`  
**Reviewer Independent Selector (Corrected):** [krk_v3.py](file:///work/krk_v3.py) (SHA-256: `d6d353c43f00c718f26663598fb222b2ae606524fd86f9537af88c7add8785d0`)  
**Comparator Engine:** [comparison_v2.py](file:///work/comparison_v2.py) (SHA-256: `225f9050d24aec39075823f1040f57a358a568692d0765b50f2388e7254f9478`)  
**Coordinator Comparison Execution Status:** Clean exit (code 0), 296.31s, peak RSS 540.12 MiB  
**Date:** 2026-11-18  

---

## 1. Executive Summary & Three Distinct Review Verdicts

This document delivers the final evaluation of the KRK Half-Board Method specified in [instructions.md](file:///work/instructions.md) and implemented in the candidate's reference Rust source ([half.rs](file:///work/author-comparison/source/src/krk/half.rs), candidate commit `8cd7d8c8a512ec7efbe200151825634d2599ccd5`, runtime `f22ca3c8c77ccf8d`).

### 1.1 Verdict on Understanding: HIGH / SOUND AUTOMATON
The author's underlying mathematical design of the half-board method is **rigorous, robust, and universally terminating**. When modeled as a state automaton, the method partitions the endgame into three structured phases (Phase 0: Edge Opposition Manoeuvres; Phase 1: Half-Cage Establishment; Phase 2: Cage Reduction, Refusal Manoeuvres, King Opposition, and Checkmate). Across the complete universe of 175,168 legal KRK starting positions, every single start terminates in legal checkmate against all legal Black replies. There are zero dead ends, zero stalemates, zero circular infinite cycles, and zero losses of the rook.

### 1.2 Verdict on Independent Play / Derivation: QUALIFIED SUCCESS / RECONCILED
Independent derivation from the literal prose of [instructions.md](file:///work/instructions.md) was a non-trivial process that revealed critical tensions between natural language phrasing and formal automata specifications:
- The initial reviewer reading ([reading.md](file:///work/reading.md)) raised 10 technical findings and 3 wording concerns.
- Initial implementations ([krk.py](file:///work/krk.py) and [krk_v2.py](file:///work/krk_v2.py)) suffered from a reviewer self-guarding implementation bug in Rule 1.1 that caused 20,452 `loss_of_rook` failures.
- Once corrected in [krk_v3.py](file:///work/krk_v3.py) to check the White King's guard directly, the independent selector achieved **100.0% universal success (175,168 / 175,168)**.
- Code-aware comparison against the author's production graph revealed that while physical chess moves, legal replies, destination FENs, and successor memories are **100.0% identical**, rule attribution diverged on 23,056 transitions (6.42%) because the author's code includes an implicit cage-tightening feasibility condition (`advance_tightens`) at cage depth $\le 2$ that was omitted from the reviewer's selector.

### 1.3 Verdict on Readability & Player Obligations: SUBSTANTIAL GAPS / UNTESTED
While the method is mathematically sound, its practical human readability and cognitive feasibility suffer from substantial gaps:
- **Practical Human Usability is Untested:** No human usability experiment has been conducted. It cannot be asserted that a human player would not be misled or overburdened.
- **Heavy Mental State Tracking:** The player is obligated to maintain abstract mental state variables that cannot be deduced from the physical board alone: the active cage direction (`rank` vs `file`), current phase, refusal manoeuvre step counters (Step 1 waiting move vs Step 2 checkmate), and continuation rules across multiple turns.
- **Unstated Chess Conventions:** The text relies on implicit chess conventions without stating them—most critically, that delivering immediate checkmate overrides subsequent continuation clauses.
- **Subtle Precedence Rules:** The distinction between Rule 2.R2 (*"Tightening square attacked"*) and Rule 2.R3 (*"Evade rook"*) at minimal cage depth depends on an unwritten geometric condition regarding whether an advance actually shrinks the cage.

---

## 2. Universal Measurement Baseline & Exhaustive Comparison Metrics

Exhaustive full-domain measurement ([independent-measurement-assessment.md](file:///work/independent-measurement-assessment.md)) and full paired-state comparison ([comparison.md](file:///work/comparison.md)) establish the exact quantitative profile of the method across all 175,168 legal starts.

### Table 1: Global Measurement Baseline ([summary.json](file:///work/independent-results/full-corrected-v4/summary.json))

| Metric | Exact Value | Explanation |
| :--- | :--- | :--- |
| **Starts Examined** | `175,168` | All valid, non-check White-to-move legal starting configurations |
| **Universal Success Rate** | `100.0%` (`175,168 / 175,168`) | Every start forces checkmate within the 50-move limit |
| **Sum of Worst-Case Permitted Lines** | `3,178,180` | Exact sum of worst-case line lengths $\sum L(s)$ |
| **Domain Denominator** | `175,168` | Legal start cohort size |
| **Maximum Permitted Line Length** | `37` White moves (73 plies) | Occurs on starts such as `8/8/8/8/8/R7/2k5/K7 w - - 0 1` |
| **Mean Worst-Case Line Length** | `18.143611` White moves | Exact: `18.143610705151627` |
| **Reachable States in Shared Graph** | `383,280` nodes | Full DAG constructed by `corrected_krk_v3` |
| **Twofold Repetition Flagged Starts** | `240` | Positions where a second occurrence of board+turn is reachable in the tree |

> [!IMPORTANT]
> **Clarification of the Mean Metric (18.1436):**  
> The figure `18.1436` is the mathematical mean across all 175,168 legal starting states of the **worst-case line length** $L(s)$ among all permitted White paths against an optimal delaying Black defender. It is **not** an average game length under human or random play, which would be significantly shorter because sub-optimal Black moves accelerate White's cage tightening.

### Table 2: Paired-State Comparison Coverage ([comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json))

| Dimension | Evaluated Quantity | Discrepancies / Mismatches | Equivalence Status |
| :--- | :--- | :--- | :--- |
| **Author Graph Nodes Covered** | `242,840` / `242,840` | 0 | **100.0% Complete Coverage** |
| **Paired States Expanded** | `313,336` | — | Co-traversal fully expanded |
| **Candidate Variants (White)** | Evaluated at all states | 0 missing, 0 extra | **100.0% Exact Match** |
| **Legal Black Replies** | `1,401,040` transitions | 0 | **100.0% Exact Match** |
| **Destination Board Placements & Turns** | `1,401,040` transitions | 0 | **100.0% Exact Match** |
| **Successor Behavioral Memories** | `1,401,040` transitions | 0 | **100.0% Exact Match** |
| **Terminal Checkmate Outcomes** | `584` mating transitions | 0 mismatches, 0 stalemates | **100.0% Exact Match** |
| **Root Worst-Case Length $L(s)$** | `175,168` roots | 0 | **100.0% Exact Match** |
| **Rule Attribution (Normalized)** | `359,096` transitions | 23,056 mismatches (6.42%) | **93.58% Normalized Match** |

---

## 3. Completeness Assessment: Why Full Coverage is Proven

A critical verification standard is whether the comparison establishes full coverage of the game tree rather than merely verifying root iteration.

The boolean flag `is_complete_run` in the comparator checks only that all 175,168 roots were visited. Full behavioral equivalence across the entire universal domain is rigorously established by the complete set of co-traversal invariants:
1. **100% Author Node Reachability:** Every single one of the 242,840 nodes in the author's production graph was visited and paired (`unique_author_nodes_covered == 242840`). There are zero unreached, dead, or orphaned subgraphs in the author's reference automaton.
2. **Exhaustive Variant Matching:** At every expanded state, the comparator matched all candidate variants `(move_uci, successor_memory_relation)`. Zero candidates were missing from the independent selector, and zero extra candidates were generated (`missing == 0`, `extra == 0`).
3. **Exhaustive Black Reply Verification:** For every White move, all 1,401,040 Black reply edges in the author graph were validated against `python-chess` legal replies with zero discrepancies.
4. **Strict Destination & Memory Invariance:** All 1,401,040 transitions were checked for destination FEN, active turn (`'w'`), node bounds, and semantic memory equivalence with zero mismatches.
5. **Exact Terminal Validation:** Every mate move strictly matched author reply map `{"-": -1}`.
6. **Universal Root $L(s)$ Agreement:** All 175,168 roots had matching worst-case line lengths.

---

## 4. Technical Analysis of Selecting-Rule Discrepancy

While physical moves, board states, Black replies, and successor memories are 100% equivalent across all 1,401,040 transitions, rule attribution diverged on 23,056 transitions.

### 4.1 Raw Formatting vs. Normalized Rule Discrepancy
- **Raw Formatting Differences:**  
  The author emits descriptive prose clauses (`"Move rook: reach edge rank"`, `"Tighten cage: advance rook"`), whereas the independent selector emits numeric codes (`"1.2"`, `"2.R1"`). All 359,096 transitions differ in raw strings. This is a surface syntax choice.
- **Normalized Selecting-Rule Discrepancy:**  
  Under token normalization, 336,040 transitions match, but **23,056 transitions mismatch**. This cannot be dismissed as string formatting; it is a concrete selecting-rule discrepancy between Rule 2.R2 / 2.F2 (*"Tightening square attacked"*) and Rule 2.R3 / 2.F3 (*"Evade rook"*).

### 4.2 Exact Instruction Text vs. Implementation Logic
In [instructions.md](file:///work/instructions.md):
> `- **2.R2 Tightening square attacked.** * If moving the rook one square along its file towards Black's king would tighten the rank cage, but Black's king attacks that square, move the rook along its rank to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1.`
> `- **2.R3 Evade rook.** * If Black's king attacks the rook (it does not matter whether our own king guards it or not), move the rook along its rank to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1.`

In author source [half.rs](file:///work/author-comparison/source/src/krk/half.rs) (lines 581–603):
```rust
let advance = square_at(file_of(rook_in_frame), rank_of(rook_in_frame) + 1);
let advance_tightens = on_board(file_of(rook_in_frame), rank_of(rook_in_frame) + 1)
    && rank_of(rook_in_frame) + 1 < rank_of(black_in_frame)
    && advance != king_in_frame
    && advance != black_in_frame;
if advance_tightens && adjacent(advance, black_in_frame) {
    return actions(..., cage_rule(axis, 2), Some(axis));
}
if adjacent(rook_in_frame, black_in_frame) {
    return actions(..., cage_rule(axis, 3), Some(axis));
}
```
In the author's logic, `advance_tightens` strictly checks:
```rust
rank_of(rook_in_frame) + 1 < rank_of(black_in_frame)
```
When cage depth is at minimum ($\le 2$), advancing the rook one square along its file moves it onto the Black king's rank (or collides with Black). That does not tighten the rank cage. Thus `advance_tightens` evaluates to **FALSE**, causing execution to fall through Rule 2.R2 to Rule 2.R3 (*"Evade rook"*).

In contrast, [krk_v3.py](file:///work/krk_v3.py) (lines 387–401) tested whether `tighten_sq` is attacked by Black, but omitted verifying whether `tighten_rank < bk_rank`. In positions where Black attacks both the advance square and the rook, `krk_v3.py` selected Rule 2.R2, while the author selected Rule 2.R3.

### 4.3 Concrete FEN Demonstration
In Move 3w of the universal longest game ([longest-game.pgn](file:///work/longest-game.pgn)):
- **FEN:** `8/8/8/8/1k6/8/R7/K7 w - - 4 3`
- White Ka1, Ra2; Black Kb4. Rank cage is on rank 2; Black king is on rank 4.
- Advance square is a3. Black's king on b4 attacks a3 and attacks the rook on a2.
- `krk_v3.py` triggers **Rule 2.R2** $\rightarrow$ plays `3. Rh2`.
- Author's `half.rs` evaluates `advance_tightens` and triggers **Rule 2.R3** $\rightarrow$ plays `3. Rh2`.

Both systems execute the identical move (`Rh2`), reach the identical board `8/8/8/8/8/2k5/7R/K7 w - - 6 4`, face identical replies, and transition to identical successor memories. However, complete rule-attribution equivalence is not claimed.

---

## 5. Systematic Reconciliation of Initial Findings and Wording Points

The 10 findings from [reading.md](file:///work/reading.md) and 3 wording points from [independent-measurement-assessment.md](file:///work/independent-measurement-assessment.md) are reconciled with complete full-domain evidence below:

### Table 3: Disposition of Initial Findings (1–10)

| Finding | Initial Reading Allegation | Reconciled Status | Concrete Full-Domain Evidence |
| :--- | :--- | :--- | :--- |
| **Finding 1** | Rule 1.1 move causes immediate stalemate | **Hypothetical state not shown reachable** | Across all 175,168 starts, Rule 1.1 never causes stalemate (0 occurrences). |
| **Finding 2** | Rule 2.R6 king approach causes immediate stalemate | **Hypothetical state not shown reachable** | In all reachable Phase 2 states, 2.R6 never stalemates Black (0 occurrences). |
| **Finding 3** | Rule 2.F6 king approach causes immediate stalemate | **Hypothetical state not shown reachable** | Evaluated across all file-cage positions; 0 stalemates observed. |
| **Finding 4** | Rule 0.2 missing body condition | **Ordinary text ambiguity / contextually resolved** | Rule 0.2 functions as a fallthrough in Phase 0 when Rule 0.1 does not apply. |
| **Finding 5** | King approach square undefined when depth > 2 | **Hypothetical state not shown reachable** | When depth > 2, 2.R6 does not fire; rook tightens cage first. King approaches only at depth 2. |
| **Finding 6** | Exit state definition incompatible with terminal states | **Unresolved readability / unstated chess convention** | Game terminates immediately upon checkmate before exit condition is evaluated. |
| **Finding 7** | Phase 1 exit state fails to allow game termination | **Unresolved readability / unstated chess convention** | Phase 1 establishes half cage, never terminates game directly; always transitions to Phase 2. |
| **Finding 8** | Rook path obstruction by White king in 2.R2/2.R3 | **Hypothetical state not shown reachable** | In all reachable states, White king never obstructs the rook's evasion/tightening path. |
| **Finding 9** | Multiple candidate moves under Rule 1.1 and 1.2 | **Explicit permitted choices** | Text permits multiple legal candidate moves; prompt requires exploring all branches. |
| **Finding 10** | Phase 1 transition dead-end if half-cage dissolved | **Hypothetical state not shown reachable** | Black cannot dissolve half cage; Phase 2 is reached from 100% of starts. |

### Table 4: Disposition of Main Wording Points (1–3)

| Wording Point | Original Concern | Reconciled Status | Full-Domain Evidence |
| :--- | :--- | :--- | :--- |
| **Wording Point 1** | Rule 2.R1 / 2.F1 "Tighten as much as possible" | **Confirmed literal reading / readability observation** | Advancing rook to maximal unattacked square yields unique candidate moves matching `(*)` mark. |
| **Wording Point 2** | Applicability vs definition of King Approach Square | **Hypothetical state not shown reachable** | Lookup is restricted to depth 2, producing zero instruction gaps across all starts. |
| **Wording Point 3** | Continuation clause vs terminal checkmate states | **Unresolved readability observation** | Standard chess convention that checkmate ends the game overrides text continuation clauses. |

### Separation of Reviewer Coding/Measurement Errors from Method Gaps:
1. **Rule 1.1 Self-Guarding Defect (Reviewer Implementation Bug):**  
   In `krk.py` and `krk_v2.py`, `board.is_attacked_by(chess.WHITE, to_sq)` counted the moving rook's attack on its own destination. This caused 20,452 `loss_of_rook` failures. Corrected in `krk_v3.py` to `chess.square_distance(wk, to_sq) <= 1`. This was purely a reviewer coding error.
2. **Direction Tie-Break (Reviewer Incompleteness):**  
   `krk.py` arbitrarily chose `direction = 'rank'` when both cages existed. Corrected in `krk_v2.py` and `krk_v3.py` to expose both choices.
3. **Repetition Counting (Reviewer Harness Bug):**  
   Initial measurement harness v1 counted board occurrences without turn and counted the root node in history before search, inflating repetitions. Corrected in harness v2–v4.
4. **Selecting-Rule Discrepancy (Reviewer Selector Incompleteness):**  
   `krk_v3.py` omitted the `advance_tightens` depth check, leading to 23,056 normalized rule mismatches against the author's reference graph.

---

## 6. Concrete Unadopted Editorial Suggestions

The following concrete editorial improvements quote the exact instruction text from [instructions.md](file:///work/instructions.md) and provide precise textual revisions. No new playing rules or method modifications are proposed.

### 6.1 Rule 2.R2 / 2.F2: Clarifying Cage-Tightening Feasibility
- **Current Text ([instructions.md](file:///work/instructions.md), lines 102–104):**
  > `- **2.R2 Tightening square attacked.** * If moving the rook one square along its file towards Black's king would tighten the rank cage, but Black's king attacks that square, move the rook along its rank to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1.`
- **Unadopted Editorial Suggestion:**
  > `- **2.R2 Tightening square attacked.** * If the rank cage depth is at least two and moving the rook one square along its file towards Black's king (to a square not on Black's rank) would tighten the rank cage, but Black's king attacks that square, move the rook along its rank to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1. (Note: If cage depth is one, advancing is impossible; proceed to 2.R3).`

### 6.2 Rule 1.1: Clarifying King-Guard Requirement
- **Current Text ([instructions.md](file:///work/instructions.md), lines 64–67):**
  > `- **1.1 Establish a half-cage.** If the rook can move to a square Black's king does not attack, or that our king guards, such that it establishes a half-cage, make that move.`
- **Unadopted Editorial Suggestion:**
  > `- **1.1 Establish a half-cage.** If the rook can move to a square that Black's king does not attack, or that our king defends (adjacent to our king), such that it establishes a half-cage, make that move.`

### 6.3 Phase 2 Entry: Direction Discretion
- **Current Text ([instructions.md](file:///work/instructions.md), lines 87–91):**
  > `If both a rank cage and a file cage exist, direction is uncommitted: on the first move where the player chooses a rule that requires a direction, that move commits direction to rank or file, and it remains committed until phase two exits.`
- **Unadopted Editorial Suggestion:**
  > `If both a rank cage and a file cage exist, direction is uncommitted: the player may select any legal move permitted under either rank play (2.R*) or file play (2.F*). The chosen move commits the cage direction to rank or file respectively, and it remains committed until phase two exits.`

### 6.4 Terminal Checkmate Precedence
- **Current Text ([instructions.md](file:///work/instructions.md), lines 30–33):**
  > `Then after any Black move, continue with rule ...`
- **Unadopted Editorial Suggestion:**
  > `Then after any Black move, continue with rule ... (Note: If any White move delivers checkmate, the game ends immediately and no continuation is played).`

---

## 7. Factual Corrections from Earlier Review Stages

To maintain absolute fidelity across the review record, the following factual overstatements from earlier preliminary artifacts are formally corrected:
1. **Live Workspace Networking:**  
   The live Gemini review workspace retains provider-level networking (though filesystem/PID isolated, and URL/MCP requests are denied by harness constraints). Only the coordinator's frozen-program executions via `bwrap` are completely network-disabled (`--unshare-net`). Section 2 of [access-assessment.md](file:///work/access-assessment.md) incorrectly described the live workspace as network-disabled.
2. **Single Replay vs. Universal Proof:**  
   Executing an individual replay script (such as [replay_assessment.py](file:///work/replay_assessment.py) or [check_longest_pgn.py](file:///work/check_longest_pgn.py)) verifies only that specific game witness line. Universality is established solely by the exhaustive, closed graph reachability analysis across all 175,168 roots.
3. **Method Non-Determinism:**  
   The KRK Half-Board Method permits choices (such as multiple legal White King moves under Rule 2.R6, or choosing between rank and file cages when entering Phase 2 uncommitted). It must not be characterized as strictly deterministic.
4. **Usability Evidence:**  
   No human usability experiment has been conducted. It cannot be claimed that no player could be misled. Practical human usability remains untested.
5. **Twofold Repetition Interpretation:**  
   The 240 starts flagged with twofold repetition in the independent measurement database mean that a second occurrence of a `(board, turn)` state is reachable somewhere within the permitted DAG; it does not imply that twofold repetition occurs on every path or on the worst-case longest line.
6. **Phase 0 Transitions:**  
   Initial starts beginning in Phase 0 do not all transition into Phase 2; starts can transition into Phase 1 or directly to terminal outcomes based on starting geometry.
7. **Resource and Timing Metrics:**  
   All reported execution timings and memory consumption figures are taken directly from coordinator process logs using Linux `ru_maxrss / 1024.0` in MiB (Harness v4 full run: 217.92s, peak RSS 882.57 MiB; Comparator v2 full run: 296.31s, peak RSS 540.12 MiB), replacing preliminary prose estimates.

---

## 8. Verification Scope, Limitations & Final Certification Boundary

1. **Development Review Evidence:**  
   This evaluation provides development review evidence for candidate commit `8cd7d8c8a512ec7efbe200151825634d2599ccd5` and runtime `f22ca3c8c77ccf8d`. It does not constitute a formal certification of publication readiness.
2. **Separation of Independent Derivation and Comparison:**  
   Independent derivation code ([krk_v3.py](file:///work/krk_v3.py)) and measurement results ([summary.json](file:///work/independent-results/full-corrected-v4/summary.json)) were completed and frozen before any inspection of author source code or graphs. The comparator ([comparison_v2.py](file:///work/comparison_v2.py)) operates strictly as an external, read-only evaluator of both artifacts.
3. **Artifacts Produced in this Final Checkpoint:**
   - [comparison.md](file:///work/comparison.md): Exhaustive code-aware comparison report.
   - [final-review.md](file:///work/final-review.md): This comprehensive final review.
   - [access-final.md](file:///work/access-final.md): Final access and cryptographic manifest addendum.
   - [longest-game.pgn](file:///work/longest-game.pgn): Legal, rule-annotated PGN of the universal longest game (37 White moves, 73 plies).
   - [check_longest_pgn.py](file:///work/check_longest_pgn.py): Conversion and validation script for the longest game PGN.

The evaluation is formally complete.
