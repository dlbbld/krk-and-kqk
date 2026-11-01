# Final Diagnostic Review: KRK Half-Board Endgame Method

**Review Profile:** Isolated Gemini 3.8 Flash HIGH Review (Code-Aware Final Diagnostic Assessment)  
**Date:** 2026-11-01  
**Pinned Candidate Git Commit:** `6255fe187a0732a7cf51142f736231f7d09d9383`  
**Pinned Author Runtime Source:** `c3c95484962c1848`  
**Scope:** Core KRK Half-Board Playing Rules Only (Phase 1: Rules 1.0–1.4; Phase 2: Rules 2.R1–2.R6 and 2.F1–2.F6; optional optimization switches `2.R0`/`2.F0` excluded)  
**Methodological Stages:** The review began as an isolated blind reading based solely on [`instructions.md`](file:///work/instructions.md) without author code, author results, or external hints. This final turn operates in the code-aware assessment stage, inspecting candidate documentation ([`candidate-full-method.md`](file:///work/candidate-full-method.md)), production source (`src/krk/half.rs`), and the coordinator's technical instrumentation evidence under [`/work/coordinator-comparison-evidence/`](file:///work/coordinator-comparison-evidence/).

---

## 1. Review-Instrumentation Limitations (Preserving the Prototype)

The first-stage comparison prototype ([`comparison.py`](file:///work/comparison.py)) was developed under bounded preparation constraints. As established by coordinator audit, the prototype has several technical limitations that precluded it from delivering a complete-equivalence verdict:

1. **State Reconstruction from Author Memory:** The prototype initialized independent states from author memory strings rather than maintaining an uncoupled product graph.
2. **Move Coalescing Context Loss:** Merging identical physical UCI moves dropped distinct selecting rules or alternative successor memories.
3. **API Board Inversion:** `advance_after_move` was invoked with the board state *after* White's move rather than the board *before* White's move as specified by [`API.md`](file:///work/API.md).
4. **Successor Board Validation:** FEN verification of the actual resulting board after Black's reply was omitted.
5. **Memory Tolerance:** Unknown or missing target memory strings were permitted to match.
6. **False Mate Acceptance:** A null target after a non-terminal Black reply was treated as mate.
7. **Black State Enumeration:** Paired Black states were not tracked or counted.
8. **Subprocess Resilience:** Subprocess exit codes from the author graph generator were unchecked.
9. **Absent Per-Root $L(s)$ Verification:** Per-root longest-line comparison against independent measurement was advertised in documentation but omitted from execution.

The prototype's full mode was therefore never executed. These limitations are strictly technical instrumentation defects of the initial harness. They have been preserved in [`comparison.py`](file:///work/comparison.py) as historical artifacts, while the coordinator's separate instrumentation ([`coordinator-paired-comparison.py`](file:///work/coordinator-comparison-evidence/coordinator-paired-comparison.py)) resolved all 9 defects via a rigorous, dual-controller product graph traversal.

---

## 2. Machine Evidence and Equivalence Verdicts

The final diagnostic verdicts are based strictly on machine counts, exact counters, and checker validation from the isolated coordinator runs:

```
========================================================================================
KRK HALF-BOARD FULL PRODUCT GRAPH TRAVERSAL: SUMMARY OF MACHINE EVIDENCE
========================================================================================
Metric / Counter                          Revised Selector (v2)    Original Selector (v1)
----------------------------------------------------------------------------------------
Roots Evaluated (All Legal Starts)        175,168 (100.0%)         175,168 (100.0%)
Author Reference States Covered           260,160 / 260,160 (100%) 246,428 / 260,160 (94.7%)
Paired White States Examined              312,272                  298,540
White Candidate Set Comparisons           312,272                  298,540
Root Initial Memory Comparisons           175,168                  175,168
Raw Author Candidates                     358,032                  342,752
Raw Independent Candidates                358,032                  344,104
Selecting Rule Comparisons                358,032                  323,896
Paired Black States Examined              358,032                  323,896
Black Reply Comparisons                   1,398,952                1,251,864
Successor Memory Comparisons              1,398,952                1,251,864
Terminal Black Pairs (Legal Mates)        456                      456
Root Longest Line $L(s)$ Comparisons      175,168 (Exact Match)    0 (Unavailable/Undefined)
Unpaired Author Contexts                  0                        18,856
Unpaired Independent Contexts             0                        20,208
Mismatches: Missing White Candidate       0                        18,856
Mismatches: Extra White Candidate         0                        20,208
Mismatches: Selecting Rule / Label        0                        0
Mismatches: Missing / Extra Black Reply   0                        0
Mismatches: Successor Memory Mismatch     0                        0
Mismatches: Independent Rook Loss         0                        20,208
Mismatches: Invalid Memory Transition     0                        20,208
----------------------------------------------------------------------------------------
FINAL EQUIVALENCE VERDICT                 COMPLETE EQUIVALENCE     DIVERGENCE CONFIRMED
========================================================================================
```

### 2.1 Revised Selector ([`selector_revised.py`](file:///work/selector_revised.py)): COMPLETE EQUIVALENCE
- **Coverage:** Reaches all $175,168$ legal White-to-move starting roots and traverses all $260,160$ author graph states without omission or truncation.
- **Agreement:** 100% agreement across all $312,272$ White candidate sets, $358,032$ selecting rules and full text labels, $1,398,952$ legal Black replies, and $1,398,952$ canonical successor memories.
- **Root Longest Lines:** Every single root's longest mating line $L(s)$ matches between the author graph node values and the independently frozen measurement (sum: $3,851,008$, maximum: $47$, mean: $21.984654731$).
- **Verdict:** **COMPLETE EQUIVALENCE** is established for the core KRK half-board method.

### 2.2 Original Selector ([`selector.py`](file:///work/selector.py)): DIVERGENCE CONFIRMED
- **Coverage:** Fails complete traversal ($246,428 / 260,160$ author states covered; traversal halted along divergent branches).
- **Mismatches:** Produces $20,208$ rook blunders under Rule 1.1 where White moves the rook adjacent to Black's king without king protection, permitting immediate rook capture (`independent_rook_loss: 20208`) and invalid memory crashes (`independent_memory_invalid: 20208`).
- **Verdict:** **EQUIVALENCE REFUSED / DIVERGENCE CONFIRMED**. Original figures cannot be substituted with revised metrics.

---

## 3. Separation of Review Dimensions

To ensure analytical clarity, the review separates four distinct dimensions:

### 3.1 Chess Outcome vs. Algorithmic Equivalence
All successful paths in both implementations conclude in legal checkmate under ordinary FIDE chess rules. However, checkmate success alone does not imply instruction equivalence: a general chess engine or tablebase also achieves mate, but does not execute the method. Complete equivalence requires that every move choice, rule attribution, and continuation state match the author's reference graph.

### 3.2 Literal Instruction Compliance vs. Implementation Error
The written instructions in [`instructions.md`](file:///work/instructions.md) state for Rule 1.1:
> *"If the rook can make a half cage by moving to a square that the black king does not attack or that our king guards, consider these moves..."*

The author's Rust code in `src/core.rs` implements this as:
```rust
pub fn rook_safe(sq: u8, black: u8, king: u8) -> bool {
    !adjacent(sq, black) || adjacent(sq, king)
}
```
The failure of [`selector.py`](file:///work/selector.py) was not an instruction flaw, but a coding defect in Python: `board.is_attacked_by(chess.WHITE, dest)` was evaluated while the White rook was still on the board, causing the rook to be counted as guarding its own destination. When corrected in [`selector_revised.py`](file:///work/selector_revised.py) to require `dest in board.attacks(chess.WHITE, wk)`, 100% complete equivalence was obtained.

### 3.3 Representation Differences & Normalization
The coordinator instrumentation applies normalization only to two structural representation differences:
1. **Phase 1 Initial Memory:** Independent selector tracks `next_rule="1.0"`, normalized with author's `Phase::Build` (`build0`), and `next_rule="1.1"`, normalized with author's `Phase::BuildFromB1` (`build1`).
2. **Phase 2 Entry & Sole Direction:** When entering Phase 2 at root from a single-cage position, the author CLI pre-selects `Some(Axis)` via `sole_axis()`, while the independent selector initializes with `direction=None` and specializes to that sole axis on ply 1. Both normalize to `reduce:rank` or `reduce:file`.
3. **No Memory Erased:** No other memory attributes are discarded. All raw alternative memories and choice contexts remain segregated throughout traversal.

### 3.4 Player Burden vs. Analytical Usability
Human execution burden must distinguish actual player obligations from explanatory invariants:
- **Player Obligations:**
  - Checking cage presence (White king and Black king on opposite sides of rook line).
  - Tracking phase (Phase 1 vs Phase 2).
  - Remembering chosen axis in Phase 2 (`rank` or `file`).
  - Calculating candidate moves in strict priority order (1.0–1.4 or 2.R1–2.R6).
- **Explanatory Invariants (Not Player Burden):**
  - Text such as *"The king stays outside the half cage as a consequence"* ([`candidate-full-method.md`](file:///work/candidate-full-method.md)#L341-348) explains geometric properties; it does not impose a runtime filter on the player.
  - Text stating *"When 2.R6 is reached, our king is already on the target"* is a consequence of 2.R5 failing to apply, not an independent check.
  - Usability assessments in [`usability.md`](file:///work/usability.md) represent cognitive modeling, not empirical human trial evidence.

---

## 4. Comprehensive Triage of Historical Findings (G1–G6, T1–T3)

| Finding ID | Initial Hypothesis | Code-Aware Evidence & Triage | Final Disposition |
|---|---|---|---|
| **G1** | Alleged corner stalemate in tight corner positions (Start 4: `1k6/7R/2K5/8/8/8/8/8 w - - 0 1`). | Kb6 does not attack b8; Black king has legal flight `b8`. Furthermore, Rule 2.R6 prescribes rook wait `h7g7`, not king move `c6b6`. | **RETRACTED (Erroneous Chess Calculation)** |
| **G2** | Alleged missing Rule `2.R0`/`2.F0` from core instructions. | Core excerpt excludes optional switches by design. [`candidate-full-method.md`](file:///work/candidate-full-method.md)#L208 confirms 2.R0/2.F0 are optional optimization extensions ("FR0/FF0"). | **RESOLVED (Core Excerpt Scope Boundary)** |
| **G3** | Conditionally defined king approach square (defined only when Black is on adjacent rank). | Invariant audit confirms: Black is *always* on the adjacent rank whenever 2.R5/2.F5 is reached (higher rules 2.R1/2.R2 catch depth > 1). Square is never undefined in play. | **RESOLVED (Structural Invariant, Not Gap)** |
| **G4** | Observation that Phase 1 involves only rook moves. | White king does not move in Phase 1 (1.0–1.4). Verified across all $175,168$ starts. This is a design characteristic, not a stalling bug or failure witness. | **OBSERVATION CONFIRMED (Design Feature)** |
| **G5** | Alleged risk of rook capture after opposition check (Rule 2.R4). | Opposition check places rook on Black's rank while kings oppose across rook file. Black king is separated from rook. Machine traversal confirms **0 captures** across $1,398,952$ replies. | **DISMISSED (Unreachable Failure Mode)** |
| **G6** | High player cognitive burden and calculation complexity. | Audit confirms player must evaluate geometric distances, knight's move offsets, and maintain axis memory. However, explanatory invariants are not player burdens. Usability predictions are analytical, not empirical. | **CLARIFIED (Analytical Usability Finding)** |
| **T1** | Generic harness defects in measurement preparation (v1–v3). | Identified clock ply discrepancies (`2*L-1`), lack of opt-in full traversal, and re-rooted cache transposition leaks. Fully fixed in `harness_revised.py` and `coordinator-paired-comparison.py`. | **RESOLVED (Harness Instrumentation)** |
| **T2** | King-guard coding defect in `selector.py`. | In `selector.py`, `board.is_attacked_by(WHITE, dest)` erroneously counted the pre-move rook as defending its destination, causing $20,208$ rook losses. Corrected in `selector_revised.py`. | **DEFECT ISOLATED & REVISED** |
| **T3** | Metadata, provenance, and hash inconsistencies. | Corrected `reading.md` hash in `revised-ready.json` and documented full errata in `revision-report-errata.md` and `revision-report-access-addendum.md`. | **DOCUMENTED IN ERRATA** |

---

## 5. Specific Analysis of the Divergence in Selector v1

For completeness and historical traceability, the single divergence between the original selector and author reference code is documented under the required diagnostic format:

> [!CAUTION]
> ### HISTORICAL DEFECT SPECIFICATION: DEEP RED DIVERGENCE (SELECTOR V1 ONLY)
> - **Rule Quotation ([`instructions.md`](file:///work/instructions.md)#L115-116):**
>   > *"1.1 Half cage now. If the rook can make a half cage by moving to a square that the black king does not attack or that our king guards, consider these moves..."*
> - **Exemplar FEN:** `8/8/8/8/k7/8/8/KR6 w - - 0 1` (White Ka1, Rb1; Black Ka4).
> - **Method Memory:** `Phase 1, Rule 1.0 (build0)`.
> - **Witness Divergence Line:**
>   - *Author Reference Move:* `b1b2` (Rule 1.1, rank cage depth 3; destination `b2` is safe from Black Ka4).
>   - *Selector v1 Move:* `b1b3` (Rule 1.1, rank cage depth 2; destination `b3` is attacked by Black Ka4 and unprotected by White Ka1).
>   - *Subsequent Reply:* Black plays `a4b3`, capturing the White rook.
>   - *Termination:* Insufficient mating material; traversal crashes on subsequent ply with `InstructionGapError("Phase 2 Entry")`.
> - **Total Domain Impact in Selector v1:** $20,208$ starts diverge with `independent_rook_loss`.
> - **Selector v2 Resolution:** Selector v2 requires `dest in board.attacks(chess.WHITE, wk)`, eliminating all $20,208$ blunders and achieving $0$ mismatches across the domain.

---

## 6. Audit of Coordinator Technical Instrumentation

The coordinator's comparison script ([`coordinator-paired-comparison.py`](file:///work/coordinator-comparison-evidence/coordinator-paired-comparison.py)) was thoroughly reviewed for potential checker gaps:
1. **Verification Controls:** The suite contains 19 independent verification controls testing positive agreement, negative fault injection, memory corruptions, and board mismatch detection. All 19 passed cleanly ([`controls.json`](file:///work/coordinator-comparison-evidence/paired-controls/work/paired-controls-results/controls.json)).
2. **Subprocess and Graph Integrity:** Verifies graph SHA-256 digest `cc005457d7ece170341b38d4865eb40d22153c530f8ed2a429eabc3332264d58`, verifies author build-id `c3c95484962c1848`, and asserts clean process exit code 0.
3. **Queue Exhaustion:** Traversal confirms `queue_exhausted: true` and `all_author_states_covered: true` for the revised selector.
4. **Conclusion:** No checker gaps were discovered in the coordinator's technical instrumentation. The complete-equivalence verdict for [`selector_revised.py`](file:///work/selector_revised.py) is sound and fully supported by machine evidence.

---

## 7. Operational Boundaries & Next Steps

1. **Diagnostic Scope:** This review represents an initial technical diagnosis of the core KRK half-board algorithm.
2. **No Public Release / Readiness Claim:** No claim of production deployment readiness or general public usability is made.
3. **Further Review:** Further independent multi-reviewer audits covering optional optimizations (`2.R0`/`2.F0`), extended piece configurations, and empirical human usability testing remain recommended.
