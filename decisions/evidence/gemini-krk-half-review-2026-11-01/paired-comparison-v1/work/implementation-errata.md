# Implementation Errata

**Date:** 2026-11-01  
**Workspace:** `/work`  
**Purpose:** Formal record of contradiction between initial reading claim and ordinary chess legality discovered during implementation. `reading.md` remains unchanged and frozen.

---

## Erratum 1: Chess Legality of Black King Reply After White King Approach to Corner (Finding 1 Correction)

### 1. FEN Under Consideration
`k7/7R/2K5/8/8/8/8/8 w - - 0 1`
- White King: `c6`
- White Rook: `h7`
- Black King: `a8`
- White to move; Method state: `phase=2`, `direction="rank"`, `next_rule="2.R1"`.

---

### 2. Original Claim in `reading.md`
In `reading.md`, Section 4 ("Findings"), under **RED FINDING 1: DEEP RED — Instruction/Continuation Mismatch & Stalemate Trap in Phase 2**:
> *"Position after White move: White King on b6, White Rook on h7, Black King on a8.*  
> *It is Black's turn to move. Black King has three neighboring squares:*  
> *- a7: controlled by Rook on h7.*  
> *- b7: controlled by Rook on h7 and King on b6.*  
> *- b8: controlled by King on b6.*  
> *Black has ZERO legal moves. Black is NOT in check.*  
> *Actual Outcome: Stalemate (draw).*  
> *Instruction/Continuation Mismatch: Rule 2.R5 mandates: '- Then after any Black move, continue with 2.R1.' Black has no legal move. Play cannot continue. The phase exit state 'mate' is violated."*

---

### 3. Exact Instructions Quotation
Rule `2.R5 King approach`:
> `"Determine the king approach square anew from Black's current position. If our king is not on it, move it towards that square - Then after any Black move, continue with 2.R1."` (`instructions.md`, lines 172–174)

---

### 4. Actual Move, Reply, and Line Under Ordinary Chess Legality
1. **White Move:** White evaluates Rule `2.R5`.
   - The king approach square for Black King on `a8` is `b6` (rank 6, file $b$).
   - White King on `c6` steps along rank 6 towards `b6`: **`1. Kb6`**.
2. **Actual Black Reply:**
   - In ordinary chess rules, a king attacks only adjacent squares (distance 1).
   - From `b6` (rank 6, file $b$), White King controls `a5`, `b5`, `c5`, `a6`, `c6`, `a7`, `b7`, and `c7`.
   - Square **`b8`** is on rank 8, file $b$. The distance between `b6` and `b8` is 2 squares along the file.
   - White Rook on `h7` controls rank 7 (`a7` through `g7`). It does not control `b8`.
   - Therefore, square **`b8` is completely unattacked and legally available** to the Black King.
   - Black King on `a8` plays the forced, legal reply: **`1... Kb8`**.
3. **Subsequent Play:**
   - Board FEN after `1... Kb8`: `1k6/7R/1K6/8/8/8/8/8 w - - 2 2`.
   - Black King is on `b8`; White King is on `b6`. Both kings share the $b$-file with one square between them (`b7`).
   - The kings stand in direct **opposition** in rank play.
   - White evaluates Phase 2 rules from `2.R1`:
     - `2.R1` through `2.R3` do not apply.
     - Rule `2.R4 Check` applies: *"If the kings stand in opposition, move the rook along its file onto the black king's rank to check. A check on rank 1 or rank 8 is mate."*
   - White plays **`2. Rh8#`** (`h7h8`).
   - **Outcome:** Valid checkmate. White wins on move 2.

---

### 5. Nature of the Discrepancy
- **Classification:** **Ordinary Chess Mistake (Reviewer Calculation Error in Initial Reading).**
- **Explanation:** During the initial visual reading without board mechanics or terminal computation, the reviewer mistakenly assumed that White King stepping to `b6` covered `b8` along with `b7`. In reality, standard chess king geometry restricts attacks to distance 1, leaving `b8` entirely open. Black is NOT stalemated; Black is legally forced onto `b8`, walking into direct opposition across the $b$-file, which triggers rule `2.R4` and delivers checkmate.
- **Instruction Compliance:** The method's instructions in `2.R5` and `2.R4` perform correctly in this line, achieving checkmate without an instruction continuation violation.

---

### 6. Residual Instruction Gaps Retained
While the stalemate claim was an ordinary chess mistake, the following textual findings from `reading.md` remain valid instruction gaps and are strictly preserved:
1. **Missing Rules `2.R0` and `2.F0`:** Explicitly promised in line 64–65 (`"The existing preliminary and optional rules retain zero: 1.0, 2.R0 and 2.F0"`), but absent from the rule definitions.
2. **King Approach Square Undefinedness at Depth > 1:** Text definition explicitly restricts definition to when Black is on the adjacent rank/file.
