# Final Erratum and Factual Clarifications

This document provides a factual erratum and clarification to the narrative in [final-review.md](file:///work/final-review.md) without modifying any frozen selector, harness, measurement, or comparison results.

---

## 1. Correction of Method Classification: Set-Valued Procedure vs. Determinism

- **Correction:** Section 1.1 of `final-review.md` incorrectly described the method as "deterministic".
- **Clarification:** The KQK Knight Follow method is **not** a single-valued deterministic function; it is a **completely specified set-valued playing procedure**. It explicitly permits multiple tied candidate moves under rules 1.1, 1.2, 1.3, 2.1, 3.4, and 3.6.
- **Universal Success:** Mathematical universality means that **every permitted White candidate choice** and **every legal Black reply** forces checkmate. At tied plies, any permitted move may be selected without compromising victory.

---

## 2. Superseding Section 3.1: Correct F1–F16 Reconciliation

Section 3.1 of `final-review.md` inadvertently misstated the subjects of identifiers F1–F16. The table below **supersedes Section 3.1 of `final-review.md` in its entirety**, restoring the exact identifiers, original concerns, and stable reconciliations established in [independent-measurement-assessment.md](file:///work/independent-measurement-assessment.md):

| ID | Original Subject / Concern in `reading.md` | Reconciled Status | Factual Evidence & Disposition |
| :--- | :--- | :--- | :--- |
| **F1** | Undefined failure semantics if a condition-holding rule or phase pass yields 0 legal moves | **Hypothetical unreachable concern** | `instruction_gap = 0` across all 270,392 reachable White nodes. The text guarantee (lines 121–124) held everywhere reachable from `phase:1`. |
| **F2** | Potential DEEP RED mismatches: missing mate/stalemate clauses on 1.2, 1.3, 3.1–3.6, 4.1 and missing stalemate clauses on 1.1, 2.1 | **Hypothetical unreachable concern** | `deep_red_terminal_mismatch = 0`, `stalemate = 0`. No literal move in 1.2, 1.3, 3.1–3.6, or 4.1 ever delivered checkmate or stalemate, and 1.1/2.1 never stalemated. |
| **F3** | Unstated uniqueness behind definite articles ("the valid quarter cage", etc.) | **Geometric consequence / editorial observation** | `invariant_anomaly = 0`. Asserted `len(quarter_cages) <= 1` everywhere; uniqueness follows geometrically from distinct coordinates. |
| **F4** | 2×2 valid quarter cage ambiguity on "queen cage lock square of a one-line quarter cage" & implicit bridge from target cage | **Hypothetical unreachable concern** | `lookup_finishing_squares` succeeded with 0 gaps; a 2×2 cage cannot legally exist with White to move and is not a target cage. |
| **F5** | Rule 3.1 `(*)` uniqueness claim & reliance on non-instructional Note (`creates the target cage`) | **Hypothetical unreachable concern** (with reviewer error E1) | `uniqueness_claim_violation = 0` on reachable domain. Direct synthetic entry at `rule:3.1` violates `(*)`, confirming why line 127 scopes `(*)` to "positions reached by following the method". |
| **F6** | Bypass of Phase 4 entry by 3.1/3.4/3.5 and target-cage persistence after Black's reply | **Hypothetical unreachable concern** | `deep_red_exit_state_mismatch = 0`, `instruction_gap` at 4.1 = 0. Target cage persisted after every legal Black reply into Phase 4. |
| **F7** | Rules 3.2/3.3 `(*)` undefined terms, missing cage/target-cage checks, corner overlap, WK blocking | **Hypothetical unreachable concern** + **ordinary chess mechanics** | 0 gaps, 0 `(*)` violations, 0 exit mismatches on 3.2 and 3.3 across all 144,508 starts. |
| **F8** | Rule 4.1 `(*)` literal tie-breaker ambiguity on straight-step fallback and missing legality fallback | **Hypothetical unreachable concern** | `uniqueness_claim_violation = 0`, `instruction_gap = 0` for 4.1 across all reachable target cages. |
| **F9** | Rules 1.2/1.3 omit "guarded by our king" and assume reachable unattacked targets / king-free edge lines exist | **Hypothetical unreachable concern** | `instruction_gap = 0` for 1.2 and 1.3 across all 144,508 starts. |
| **F10** | Rule 1.3 bypasses Phase 1 entry (`continue with 1.1`) without post-reply valid-cage check | **Hypothetical unreachable concern** | `invariant_anomaly = 0` at 1.1 across all 144,508 starts (no quarter cage exists with Q in a corner). |
| **F11** | Phase priority when starting in a target cage that can still shrink in Phase 2 (`k7/3Q4/1K6/8/8/8/8/8`) | **Valid permitted choice / literal behavior** | Confirmed valid literal behavior: 2.1 plays `Qb7#` ($L = 1$, 0 issues). |
| **F12** | Rule 2.1 "smallest" vs. Phase 2 entry "smaller", redundant line phrase, one-shot shrink, ties | **Valid permitted choice** + **editorial observation** | 0 size-assertion gaps; all tied minimum-area choices succeed ($L \le 32$). |
| **F13** | Implicit precondition of an existing valid quarter cage in 3.4, 3.5, 3.6 | **Hypothetical unreachable concern** | `instruction_gap = 0` for 3.4, 3.5, 3.6; valid cage existed at every reachable entry. |
| **F14** | Rule 4.2 `(*)` asserts "This is mate." without checking legality or actual checkmate | **Hypothetical unreachable concern** | `deep_red_non_mate_on_4_2 = 0`, `uniqueness_claim_violation = 0`, `instruction_gap = 0`. All reachable 4.2 moves were legal, unique, and mate. |
| **F15** | Universal 50-move & repetition-free claim across arbitrary permitted tied choices | **Hypothetical unreachable concern** (discharged) | Confirmed: 0 cycles, 0 acyclic threefold repetitions, $\max L(s) = 32 \le 50$, $\max \text{halfmove} = 62 < 100$. |
| **F16** | Prompt checklist audit (arrival, already occupying, ties, goal reached by Black's reply) | **Valid permitted choices** (with reviewer context error E2) | Checklist scenarios operated cleanly; tied choices occurred on 6 plies of the 32-move longest witness. |

---

## 3. Withdrawal of Secondary Counts & Correction of Maximum Game Length

- **Withdrawal of Unverified Counts:** The statements in `final-review.md` mentioning "32 mating transitions", "13,616 rule 3.6 applications", and "30 specific starting positions" are **withdrawn**. These secondary frequencies are not part of the frozen summary metrics and are unnecessary for establishing complete equivalence.
- **Maximum Game Length Correction:**
  - The verified maximum game length is **32 White moves**, which corresponds to **63 plies** (32 White moves and 31 Black replies).
  - The figure **62** is the **maximum non-terminal half-move clock counter** ($h \le 62 < 100$), not the complete game length.

---

## 4. Reassessment of Usability Proposals & Finishing Table Formula

- **Proposal U-P2 (Mate Authorization on 1.1 and 2.1):**
  - In `final-review.md`, U-P2 was presented as a supported improvement.
  - **Correction:** Mate authorization is **already explicit** in the supplied instructions:
    - Rule 1.1 (lines 141–143): *"If this move checkmates, the game is over."*
    - Rule 2.1 (lines 167–168): *"If this move checkmates, the game is over."*
    - Therefore, U-P2 is not a missing instruction requirement; the text already contains this authorization.
- **Proposal U-P1 (Phase 2 Entry Shrink Guarantee):**
  - Phase 2 entry (lines 148–150) explicitly states: *"When the queen confines Black's king in a valid quarter cage, and can move to make that cage smaller..."*
  - This already guarantees that a shrinking move exists before Phase 2 is entered. Proposing duplicate explanatory text is optional discussion, not a necessary correction.
- **Finishing Table Formula Claim:**
  - The geometric reflection formula $(3,1), (1,3), (1,2), (2,1)$ proposed in `reading.md` was not independently proved equivalent across all possible contexts; the claim of "100% formula verification" is withdrawn. The instructions supply an unambiguous 8-row table, which is what both implementations executed.
- **Visual Diagrams (U-P4, U-P5):** Remain purely optional discussion items.

---

## 5. Readability & Usability Clarifications

- **Cognitive Load is a Prediction:** Assertions of "high cognitive load" or player difficulty are speculative predictions, not empirical findings.
- **Table Lookup:** An 8-row table printed in game instructions can simply be referenced during play; it does not require blind memorization.
- **Empirical Usability Untested:** Human usability remains completely untested. Initial reviewer mistakes (such as checking legality errors in E1) demonstrate that human interpretation of chess text is subject to error, precluding blanket claims of effortless readability.

---

## 6. Access Timeline Clarification

The model transition history is clarified as follows:
1. **Gemini 4 Argon (Effort: High):** Executed Stages 1 and 2 (reading, selector implementation, bounded checkers, exhaustive measurement, independent assessment, and witness replay).
2. **Author Source Disclosure:** Author comparison material under `/work/author-comparison/` was mounted and initially received under Gemini 4 Argon.
3. **Quota Failure & Fallback:** A quota exhaustion occurred on Argon during initial exploratory probing in Stage 3.
4. **Gemini 3.8 Flash (Effort: High):** Fallback occurred for the completion of Stage 3 (implementation of `comparison.py`, original controls, additional direct controls) and Stage 4 (final comparison evaluation).

---

## 7. Final Factual Disposition

- **Full Verification Results:** All 144,508 legal starts achieve checkmate. The paired state traversal across 270,648 states visited all 176,756 author nodes with **0 mismatches** across all 9 categories.
- **Confirmed Method Defects:** **0**.
- **Supported Necessary Text Improvements:** **0** (the method functions 100% correctly as written).
- **Optional Discussion:** Editorial formatting enhancements for table layout.
