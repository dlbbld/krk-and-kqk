# Final Text Gaps and Method Review: KQK Knight Follow

**Date:** 2026-11-17  
**Model:** Gemini 3.8 Flash (High) (explicit high effort)  
**Method Document:** `/work/method.md`  
**Selector Implementation:** [`kqk_knight_follow.py`](file:///work/kqk_knight_follow.py)  
**Measurement Results:** `/work/independent-results`  

---

## 1. Executive Reassessment and Category Distinctions

Following exhaustive enumeration of all $144,508$ legal starting positions with $100.0\%$ checkmate success, zero instruction gaps, and zero rule failures, preliminary observations from initial reading reports must be reassessed against the strict factual evidence.

We rigorously distinguish:
1. **Verified Errors:** Structural, logical, or mathematical flaws in the rules that cause failure or contradiction. (Result: **Zero verified errors** in the method logic).
2. **Unresolved Questions:** Points where the formal definitions permit multiple interpretations or choices without explicit tie-breaking, but where all interpretations succeed.
3. **Optional Wording Improvements:** Suggested text enhancements that reduce predicted cognitive burden for human readers, distinguished from formal gaps.
4. **Coverage Suggestions:** Additional illustrative examples that reinforce subtle boundary mechanics.

---

## 2. Reassessment of Preliminary Findings & Factual Corrections

### Correction 1: Deferred Timing in Rule 1.2 is Explicit in Text, Not a Gap
- **Preliminary Report Overstatement:** In `text-gaps.md` Finding 1.2, the deferred evaluation of the quarter cage following Black's reply was labelled a "problem in playing instructions alone" that required help from worked examples.
- **Factual Correction:** The playing instruction text of Rule 1.2 (`method.md` lines 164–165) explicitly and unambiguously states:
  > "Then after Black's move, if there is a valid quarter cage, proceed to phase two. Otherwise, continue with 1.1."
  The timing ("after Black's move") is **explicit in the rule text itself**. The worked example in `method.md` lines 240–243 merely reinforces this explicit rule; it does not supply missing logic. Calling this a gap was a factual overstatement.

### Correction 2: Phase 2 Priority Over Phase 3 is Fully Settled by Rule Order
- **Preliminary Report Overstatement:** In `text-gaps.md` Finding 2.1, the relationship between Phase 2 (shrink) and Phase 3 (target cage) was labelled a "contradiction" between the informal overview and the playing instructions.
- **Factual Correction:** In "How to follow the instructions" (`method.md` lines 120–123), the text establishes strict phase priority:
  > "Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."
  Because Phase 2 precedes Phase 3, its entry condition is evaluated first. In positions where a target cage is already present and a shrink move delivers mate (e.g., `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1`), Phase 2's Rule 2.1 plays `d7b7#` immediately. The informal 3-point plan in Section 1 was merely an informal high-level summary; the playing instructions themselves contain no contradiction.

---

## 3. Verified Errors, Unresolved Questions, and Wording Suggestions

### 3.1 Verified Errors
**None.** Exhaustive mechanical verification confirms that the method is mathematically sound, complete, and terminating across 100% of the $144,508$ starting positions. No White move is illegal, no Black reply leads to stalemate or Queen loss, and no game exceeds 32 White moves.

### 3.2 Unresolved Questions
1. **Tie-Breaking Among Equal Smallest Quarter Cages in Rule 2.1:**
   - **Instruction Text:**
     > "Move the queen along its rank, file or diagonal to a square guarded by our king or a square not attacked by Black's king to make the smallest valid quarter cage available with the same quarter cage corner..." (`method.md` lines 177–180)
   - **Unresolved Aspect:** When multiple Queen moves yield the same minimal cage area (same number of squares), the rule provides no tie-breaking preference.
   - **Verification & Status:** As demonstrated in Companion Game 7 (`Tied Shrink`, starting position `8/8/8/8/3k4/8/8/KQ6 w - - 0 1`), White has two tied moves: `b1b3` and `b1c2`, both yielding 42-square cages. Exhaustive measurement verifies that **every tied branch succeeds in checkmate** ($L = 21$ for both). While algorithmically harmless, human players might hesitate over which branch to choose.

### 3.3 Optional Wording Improvements (Predicted Reader Burden)
1. **Rule 4.1 Straight Step Selection When Diagonal Enters the Cage:**
   - **Text:**
     > "Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage." (`method.md` lines 224–226)
   - **Reader Experience:** An algorithmic player checks both straight steps and finds that exactly one stays outside the cage. However, a human reader encountering "along a rank or file" might initially wonder whether both straight steps could stay outside and require a tie-breaker.
   - **Suggested Text Enhancement:**
     > *"Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take the straight step along a rank or file towards the support mating square that stays outside the valid quarter cage (exactly one of the two straight steps stays outside)."*
2. **Rule 1.1 Unconditional Continuation to Phase 2:**
   - **Text:**
     > "Then if this move produces mate, we are finished. Otherwise, after any Black move, proceed to phase two." (`method.md` lines 158–160)
   - **Explanation:** Human readers might wonder why Rule 1.1 does not re-check for a valid cage after Black's move (unlike Rule 1.2). As proved in Theorem 1 of `reading.md`, Black is inside the quarter cage and cannot cross the Queen's guarded line, making the existence of the cage invariant under Black's reply. Adding an explanatory note in the rationale would reassure learners.

---

## 4. Rigorous Verification of Suggested Example Positions

In accordance with coordinator guidelines, every example position proposed in our review was explicitly tested using [`kqk_knight_follow.py`](file:///work/kqk_knight_follow.py):

### Example A: Tied Shrink in Phase 2 (Rule 2.1)
- **Position (FEN):** `8/8/8/8/3k4/8/8/KQ6 w - - 0 1` (White Ka1, Qb1, Black Kd4)
- **Legal Starting Position:** Verified (kings distance $dx=3, dy=3 > 1$; Black king not attacked).
- **Active Rule Selected:** Rule 2.1.
- **Permitted Moves:** `b1b3` (leaving $[0..7] \times [2..7]$, area 42) and `b1c2` (leaving $[2..7] \times [1..7]$, area 42).
- **Continuation:** Both moves proceed to Phase 3, achieving checkmate in $L = 21$ White moves.

### Example B: King Straight Step Avoiding Cage (Rule 4.1)
- **Position (FEN):** `k3K3/3Q4/8/8/8/8/8/8 w - - 0 1` (White Ke8, Qd7, Black Ka8)
- **Remembered State:** `CONTINUE_4_1` (Target cage: corner `a8`, queen `d7`, support square `b6`).
- **Diagonal Step Check:** `e8d7` enters Queen's square/cage boundary.
- **Straight Step Candidates:** `e8d8` (enters cage rank 8), `e8e7` (stays outside cage on file e).
- **Active Rule Selected:** Rule 4.1.
- **Permitted Move:** Exactly one move: `e8e7`.
- **Continuation:** White king proceeds `e7 $\to$ d6 $\to$ c6 $\to$ b6` followed by `d7b7#`, delivering checkmate in $L = 5$ White moves.

### Example C: Edge Line Queen Move (Rule 1.2)
- **Position (FEN):** `8/3Q4/8/8/8/2k5/8/1K6 w - - 0 1` (White Kb1, Qd7, Black Kc3)
- **Legal Starting Position:** Verified.
- **Active Rule Selected:** Rule 1.2.
- **Permitted Moves:** `d7e8`, `d7d8`, `d7c8`, `d7h7`, `d7a7`, `d7a4`, `d7h3` (all king-free edge lines).
- **Continuation:** If White plays `d7h3` and Black plays `c3b4`, the resulting board forms a valid quarter cage (corner `a1`, Queen `h3`), transitioning to `PROCEED_PHASE_2` and mating in $L = 32$ moves.

---

## 5. Scope and Limitations of the Review

1. **Automated Mechanical Exhaustive Scope:**
   Every permitted White move and every legal Black reply across all $144,508$ starting positions was mechanically verified against the formal forward state machine.
2. **Limitations Regarding Human Usability:**
   Human practical usability, memorability, cognitive load, and over-the-board execution under clock pressure remain untested. All assessments of "reader burden" in this report are predictive text-structure analyses, not empirical human psychological findings.
