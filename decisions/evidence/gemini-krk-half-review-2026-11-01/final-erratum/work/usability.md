# KRK Half-Board Method: Usability Audit & Predictions (`usability.md`)

**Date:** 2026-11-01  
**Workspace:** `/work`  
**Basis:** Literal instructions (`instructions.md`), frozen first-reading account (`reading.md`), independent implementation (`selector.py`), and sample games (`games.json`).

> [!IMPORTANT]
> **Status of Statements:** All statements regarding human cognitive workload, error probabilities, mental arithmetic difficulty, and usability in this document are **analytical predictions** rather than experimentally observed human usability findings. AI play or automated execution does not demonstrate human usability.

---

## 1. Phase-by-Phase Usability Audit

### 1.1 Phase One: Build a Half Cage

#### Checks and Calculations Demanded:
- **Phase Entry Check:** The player must check whether `"there is no half cage"`. This requires inspecting whether the Black king and White king stand on opposite sides of the rook's rank (rank cage) or rook's file (file cage).
  - *Predicted Human Difficulty:* Low to moderate. Visualizing orthogonal cutoff lines is standard chess knowledge.
- **Rule 1.0 (Stalemate Trap):** Requires checking three simultaneous geometric conditions:
  1. Black king is in a corner square ($a1, h1, a8, h8$).
  2. The kings are in opposition along a bordering edge line meeting at that corner.
  3. The rook stands on the neighbouring parallel line.
  - *Predicted Human Difficulty:* High. Corner patterns are rare, and verifying whether kings share a bordering edge while the rook is on the parallel rank/file requires precise spatial verification.
- **Rule 1.1 (Half Cage Now):** The player must identify every legal rook move that forms a cage, check whether the target square is safe (unattacked by Black king or guarded by White king), compute the resulting depth in ranks and files, and determine the minimum depth for each axis.
  - *Predicted Human Difficulty:* High. Scanning multiple legal rook moves across both axes, calculating resulting depths, and finding the minimum requires substantial forward calculation and branching comparison.
- **Rules 1.2–1.4 (Edge and Corner Maneuvers):** Requires checking whether an edge line has neither king on it (`empty edge line`) and moving the rook to an unattacked square or corner.
  - *Predicted Human Difficulty:* Low. Scanning empty outer lines is visually intuitive.

#### Target Arrival and Already-on-Target Cases:
- In Phase 1, White's king never moves; all moves are rook moves.
- If the rook is already on an empty edge line, Rule 1.2 is bypassed.
- If the rook is already in a corner, Rule 1.3 is bypassed to Rule 1.4.

#### Continuations and Phase Transitions:
- Rules 1.0, 1.2, 1.3, and 1.4 continue at Rule 1.1 (`"- Then after any Black move, continue with 1.1"`), skipping 1.0.
- Rule 1.1 tells the player to `"proceed to phase two"` after Black's reply. The player must re-verify the Phase 2 entry condition (`"there is a half cage"`) after Black moves.

#### Plausible Human Mistakes (Predictions):
1. *Suboptimal Depth Selection in 1.1:* A human player may make an obvious rook move that creates a cage but fails to minimize depth (e.g. creating a depth-6 cage instead of a depth-4 cage).
2. *Premature Phase Transition:* A human player might forget to evaluate Black's intermediate reply and attempt to begin Phase 2 immediately after playing 1.1.
3. *Overlooking Guarded Squares:* A human might discard a valid rook square because Black attacks it, overlooking that White's king guards it.

---

### 1.2 Phase Two: Shrink the Half Cage and Mate

#### Direction Selection and Memory Burden:
- **Direction Choice:** On the first turn in Phase 2, the player checks existing cages. If only rank exists $\rightarrow$ rank play; if only file exists $\rightarrow$ file play; if both exist $\rightarrow$ player chooses either.
- **Memory Retention:** The player must remember the chosen direction (`"rank"` or `"file"`) throughout all subsequent turns.
  - *Predicted Human Cognitive Load:* Moderate. Humans must suppress the natural instinct to switch to the perpendicular axis when a shorter cage or tactical opportunity appears on the other axis.

#### Checks and Calculations by Rule:
1. **Rule 2.R1 / 2.F1 (Tighten):**
   - Check if moving rook along its file (or rank) towards Black reduces depth to an unattacked square.
   - *Predicted Human Difficulty:* Low. Stepping the rook forward along an open line is straightforward.
2. **Rule 2.R2 / 2.F2 (Tightening Square Attacked):**
   - Requires mental projection: player must imagine stepping the rook one square towards Black, check if that hypothetical square would tighten the cage, and check if it is attacked. If so, move rook along its current rank to the edge file farthest from Black's file.
   - *Predicted Human Difficulty:* Moderate. Calculating the farthest edge file ($a$ vs $h$) is simple ($|f_b - 1|$ vs $|f_b - 8|$), but projecting the hypothetical step creates a minor mental simulation burden.
3. **Rule 2.R3 / 2.F3 (Evade Rook):**
   - Check if Black king attacks rook on its current square. Move along rank/file to farthest edge line.
   - *Predicted Human Difficulty:* Very low. Immediate tactical threat response.
4. **Rule 2.R4 / 2.F4 (Opposition Check):**
   - Check if kings stand in orthogonal opposition (sharing a file in rank play, or a rank in file play, with one square between them).
   - Move rook along file/rank to Black king's line to deliver check.
   - *Predicted Human Difficulty:* Low. Orthogonal opposition is a basic endgame pattern.
5. **Rule 2.R5 / 2.F5 (King Approach):**
   - Compute King approach square:
     - Rank component: rook's rank $\pm 1$ on White king's side.
     - File component: Black's file $\pm 1$ (knight's move: towards $h$ if Black on $a$–$d$, towards $a$ if Black on $e$–$h$).
   - Step White king towards target square along shared line or diagonally.
   - *Predicted Human Difficulty:* High. This is the most complex calculation in Phase 2. A human must calculate a knight's move offset conditioned on board quadrant boundaries and execute diagonal coordinate reduction.
6. **Rule 2.R6 / 2.F6 (Wait):**
   - If White king is already on the approach square and kings are not in opposition, move rook along rank/file to farthest edge; if already there, move one square inward.
   - *Predicted Human Difficulty:* Low.

#### Target Arrival and Already-on-Target Cases:
- If White's king is already on the approach square, Rule 2.R5 supplies no move and execution cleanly falls through to Rule 2.R6.
- If the rook is already on the farthest edge line, Rule 2.R6 cleanly executes the inward step.

#### Plausible Human Mistakes (Predictions):
1. *Knight's Move Partition Errors:* A human may confuse the boundary rules for the approach square, especially when Black is on central files $d$ or $e$ (e.g. stepping towards the nearest edge rather than towards $h$ for file $d$).
2. *Axis Bleed / Axis Switching:* A player engaged in rank play might instinctively deliver check along a rank or try to tighten along a file when Black king moves laterally.
3. *Corner Stalemate Hesitation:* When Black king is in a corner (e.g., $a8$), a human player might hesitate to play $Kb6$ out of fear of stalemate, incorrectly calculating that $b8$ is covered.
4. *Opposition Definition Confusion:* In rank play, opposition requires sharing a *file*. A human might mistake sharing a *rank* for opposition in rank play.

---

## 2. Real Wording Uncertainties and Difficulties

Based on our frozen account and implementation experience, the following real wording issues significantly affect confidence in the method:

### 1. Promised but Missing Rules `2.R0` and `2.F0`
- **Textual Evidence:** Line 64–65 explicitly states:
  `"The existing preliminary and optional rules retain zero: **1.0**, **2.R0** and **2.F0**."`
- **Issue:** `2.R0` and `2.F0` are completely absent from Phase 2. A human reader expects preliminary stalemate trap rules for Phase 2 analogous to `1.0`, leading to confusion over whether the text is incomplete or truncated.

### 2. Ambiguity in Rule 1.1 Candidate Tie Selection
- **Textual Evidence:** Lines 124–125 state:
  `"If both rank cages and file cages can be made, make either the smallest rank cage or the smallest file cage, even when their depths differ."`
- **Issue:** The phrase `"make either ... or ..."` does not specify whether the player is free to choose any move from either set, or must apply an unstated tie-breaker. While our implementation returns the complete union, human readers routinely struggle with whether `"either ... or"` implies an arbitrary personal preference or a strict algorithmic choice.

### 3. Conditional Definition of King Approach Square
- **Textual Evidence:** Lines 45–46 state:
  `"defined only when Black is on the rank immediately next to the rook's rank."`
- **Issue:** Because the definition is explicitly restricted, human readers wondering what happens if `2.R5` is consulted when Black is not adjacent to the rook find no definition or fallback.

---

## 3. Clearer Equivalent Wording Proposals

The following proposals suggest clearer wording without altering the playing rules, method logic, or candidate sets.

### Proposal 1: Clarifying Rule 1.1 Candidate Selection
* **Current Wording:**
  > `"If both rank cages and file cages can be made, make either the smallest rank cage or the smallest file cage, even when their depths differ."`
* **Proposed Equivalent Wording:**
  > *"If both rank cages and file cages can be made, any move that achieves the smallest depth for a rank cage or the smallest depth for a file cage is permitted, regardless of which cage has the smaller depth."*
* **Benefit:** Clarifies that moves from both minimal sets are equally valid candidates without implying a hidden tie-break.

### Proposal 2: Clarifying Rule 2.R5 King Approach Target Calculation
* **Current Wording:**
  > `"It lies on the rank immediately next to the rook's rank on our king's side, a knight's move from the black king, towards file h if Black is on files a-d, or towards file a if Black is on files e-h."`
* **Proposed Equivalent Wording:**
  > *"The target square is on the rank next to the rook on our king's side. Its file is one file to the right (towards file h) if Black is on the left half of the board (files a–d), or one file to the left (towards file a) if Black is on the right half of the board (files e–h)."*
* **Benefit:** Replaces the compound concept of a knight's move offset with an explicit $\pm 1$ file adjustment based on board halves.

### Proposal 3: Cleaning Up the Rule Numbering Preamble
* **Current Wording:**
  > `"The existing preliminary and optional rules retain zero: **1.0**, **2.R0** and **2.F0**."`
* **Proposed Equivalent Wording:**
  > *"Preliminary rules retain zero: **1.0** is the preliminary stalemate trap for phase one. Phase two contains no preliminary zero rules."*
* **Benefit:** Eliminates false expectations of missing rules `2.R0` and `2.F0`.
