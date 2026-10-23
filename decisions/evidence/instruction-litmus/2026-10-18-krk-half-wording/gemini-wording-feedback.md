# Wording Follow-Up (`wording-feedback.md`)

**Additional Input Recorded**: `C:\temp\agy\wording-followup-2026-10-18.md` (received 2026-10-18 after Stage 1 and Stage 2 artifacts were frozen; all earlier files remain unchanged).

---

## 1. Phrases Most Affecting Implementation Confidence

Only **two** phrases in `instructions.md` led to competing implementations in `krk_half.py`: the first was a genuine interpretive uncertainty, and the second was a precautionary parameterization recorded for completeness.

### Phrase 1 (Genuine Uncertainty Evidenced in Initial Artifacts)
- **Quote**:
  > *"With Black to move, that is after our move, it is a cage only if the black king cannot capture the rook."* (`instructions.md`, lines 29–30)
- **Chosen reading (`unattacked`)**: After White's move, a position counts as a cage only if the black king does not attack the rook (`king_distance(wr, bk) > 1`), regardless of whether White's king defends the rook.
- **Material alternative (`legal_capture`)**: After White's move, a position counts as a cage if Black has no legal capture $K \times R$, so a square adjacent to Black's king but defended by White's king qualifies as making a cage in `B1`.
- **How moves, checks, and remembered state differ**:
  - **Checks**: `unattacked` checks only Chebyshev distance (`max(|df|, |dr|) > 1`) between Black's king and the rook's destination; `legal_capture` checks whether $K \times R$ is a legal chess move (which is false when White's king defends the rook).
  - **Moves**: In Phase 1 positions where the only reachable cage square is adjacent to Black's king and guarded by White's king (e.g. `1k6/8/1K6/R7/8/8/8/8 w - - 0 1` $\to$ `1. Ra7`, or `k7/8/1K6/8/8/8/8/R7 w - - 0 1` $\to$ `1. Ra7+`), `legal_capture` plays `1. Ra7` immediately under `B1`, whereas `unattacked` rejects `Ra7` in `B1` and instead uses `B2`/`B3`/`B4` to move the rook to an empty edge line or another corner first.
  - **Remembered state**: Under `legal_capture`, those positions transition after Move 1 to `PHASE2` (and then Phase 3), whereas under `unattacked` they remain in Phase 1 (`next_rule = "B1"`) for an extra turn.

### Phrase 2 (Precautionary Alternative Recorded for Completeness)
- **Quote**:
  > *"If the rook can make a cage, move it to make the smallest rank cage or the smallest file cage; which of the two is free"* (`instructions.md`, lines 105–106, rule `B1`)
- **Chosen reading (`either_type_smallest`)**: Find the minimum-depth rank cage reachable along the rook's file and, independently, the minimum-depth file cage reachable along the rook's rank; if both exist, either move may be chosen even when their depths differ.
- **Material alternative (`global_smallest`)**: Compare the depth of the smallest achievable rank cage against the depth of the smallest achievable file cage, and allow only whichever has the smaller depth (returning both only on a depth tie).
- **How moves, checks, and remembered state differ**:
  - **Checks & moves**: When a rook in Phase 1 can form both a rank cage and a file cage of unequal minimum depths, `either_type_smallest` returns both candidates without cross-comparing rank depth against file depth, whereas `global_smallest` filters out the deeper option.
  - **Remembered state**: Both set `next_state = PHASE2` after `B1`, but because a single rook move from a no-cage position can create only one cage type, the pruned candidate in `global_smallest` eliminates one of the two downstream play modes (`rank` via `S1` vs. `file` via `S2`).

---

## 2. Focused Questions

### 1. Choice of `unattacked` vs. `legal_capture` and Chronology of the `Rb7` Example
- **Wording that led to the choice**:
  The tension came from comparing line 30 (`"only if the black king cannot capture the rook"`, used by `B1` via `"If the rook can make a cage"`) against the explicit phrasing everywhere else in the instructions: `B2`, `B3`, `B4`, `FR1`, and `FF1` all say *"where the black king does not attack it"* / *"a square the black king does not attack"*, and `FR3`/`FF3` state *"The black king attacks the rook (it does not matter whether our own king guards it or not)"*. Because `FR3`/`FF3` explicitly disregard king defense and immediately force a king-defended rook to flee on the next turn anyway, `unattacked` was selected as the coherent default.
- **Chronology of the `Rb7` stalemate example (what the records establish)**:
  - The frozen deliverable `reading.md` presents the wording contrast and the `bk=a8, wk=c7, wr=e7` (`1. Rb7`) example together in Section 2.A without internal timestamps.
  - However, the Stage 1 session transcript (`.system_generated/logs/transcript.jsonl`, Step 5 chain-of-thought) records the exact sequence:
    1. We first identified the wording discrepancy between `"cannot capture the rook"` (line 30) and `"does not attack"` / `"it does not matter whether our own king guards it or not"` (`B2`–`B4`, `FR1`–`FR3`, `FF1`–`FF3`).
    2. While testing mentally how the two readings would diverge in `B1`, we constructed `bk=a8, wk=c7, wr=d7` (later written as `wr=e7` in `reading.md`) and made an ordinary chess visualization error—overlooking that `wk` on `c7` stands on rank 7 between `d7`/`e7` and `b7` and therefore blocks `Rd7-b7` / `Re7-b7` (while any rook starting on `b1`–`b6` already forms a file cage before Move 1).
    3. That mistaken mental counterexample did influence our confidence in making `unattacked` the default in `krk_half.py`, alongside the observation in the same reasoning step that a defended rook placed adjacent to Black's king in `B1` would immediately be treated as attacked by `FR3`/`FF3` in Phase 3.
- **What uncertainty remains after correcting that example**:
  With the `Rb7` stalemate mistake corrected (and Stage 2 showing that both `unattacked` and `legal_capture` succeed on all `175,168` starts), the remaining uncertainty is purely **lexical**: whether `"cannot capture the rook"` in line 30 was intended literally as legal non-capture ($K \times R$ illegal, permitting king-defended cage creation in `B1`) or as informal shorthand for `"does not attack the rook"`.

### 2. Which Choice Was Difficult to Settle vs. Recorded for Completeness
- **Genuinely difficult to settle**: The **cage condition (`unattacked` vs. `legal_capture`)**, because *"cannot capture"* and *"does not attack"* have distinct, standard chess meanings and both appear in the document.
- **Recorded for completeness**: The **`B1` minimum-selection reading (`either_type_smallest` vs. `global_smallest`)**. The repeated superlative (*"the smallest rank cage or the smallest file cage; which of the two is free"*) and the parallel with `S3` (*"choose rank or file play"*) made `either_type_smallest` clear on first reading; `global_smallest` was parameterized as a precautionary alternative.

### 3. Understanding "Tighten the Cage" and "As Far as Possible" in `FR1`/`FF1`
- **How it was understood**: *"Tighten the [rank/file] cage"* was implemented as moving the rook to produce a cage of the same type with strictly smaller depth (`new_depth < curr_depth`), and *"as far as possible"* as selecting the eligible move that minimizes `new_depth`.
- **Immediate vs. inference, and the text that established it**:
  It required a **short inference** connecting two separate parts of the text:
  1. Lines 25–26 in *"The words"*: *"A **cage** is a rank cage or a file cage. Its **depth** is the rank-cage depth or file-cage depth, respectively. **Smaller** means a smaller depth."*
  2. Line 132 (*"Phase three: shrink the cage and mate"*) together with lines 145–149 (`FR1`/`FR2`: *"tighten the rank cage ... do so as far as possible"*, *"move one square to tighten the cage"*) and lines 167–172 (`FF1`/`FF2`).
  Notably, *"The words"* formally defines **depth** and **smaller** (which is used in `B1`), but never defines **shrink** or **tighten**, and `FR1`/`FF1` never use the words *depth* or *smaller*.
- **Would defining "tighten" once in terms of depth help?**:
  **Yes.** Because *"The words"* explicitly defines **depth** and **smaller** in lines 25–26, adding a few words there to tie **tighten** to reducing depth bridges the vocabulary of *"The words"* to Phase 3 without adding a new concept.

---

## 3. Smallest Wording Clarifications Preserving Selected Meaning

1. **Line 30 (`"cannot capture"` $\to$ `"does not attack"`)**:
   - Current: *"With Black to move, that is after our move, it is a cage only if the black king cannot capture the rook."*
   - Clarification (for `unattacked`): *"With Black to move, that is after our move, it is a cage only if the black king does not attack the rook."*
   - *(Or, if `legal_capture` was intended: "...only if the black king cannot legally capture the rook.")*

2. **Line 26 (Link `"tighten"` to `"depth"` in *"The words"*)**:
   - Current: *"**Smaller** means a smaller depth."*
   - Clarification: *"**Smaller** means a smaller depth; **tightening** a cage reduces its depth."*
