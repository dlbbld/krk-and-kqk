# Human Usability Assessment: KRK Half-Board Method

**Document Version:** 1.0 (First-Stage Independent Implementation Checkpoint)  
**Date:** 2026-11-17  
**Scope:** Cognitive demands, memory burdens, error modes, and proposed simplifications across all phases.  
**Epistemic Status:** All evaluations, ratings, and cognitive assessments in this document are explicitly marked as **PREDICTIONS**. Algorithmic execution and AI simulation do not establish or measure human usability, which requires empirical human subject testing.

---

## 1. Overview of Cognitive Architecture

The KRK half-board method requires a human player to operate as a strict state machine with prioritized rule matching, geometric square lookups, and persistent method memory. The cognitive workflow differs fundamentally from traditional human endgame heuristics (e.g. the "box" method or "knight's distance" king trailing).

---

## 2. Phase Zero: Stalemate Prevention

### Checks, Calculations, and Memory Demands
- **Entry Verification:**
  - Check 1: Is Black's king on one of the four corner squares (`a1`, `a8`, `h1`, `h8`)?
  - Check 2: Are the kings in direct opposition (sharing a rank or file with exactly one empty square between them)?
  - Check 3: Is White's rook standing on the immediately neighbouring rank or file?
- **Manoeuvre Execution Memory:**
  - The player must remember which of the three steps is currently active.
  - In Step 1: Calculate direction away from the kings' line along the rook's current line.
  - In Step 2: Step the rook away from Black's king along the rook's other line, incorporating an edge boundary check (*"If that would leave the board, move it one square the other way instead"*).
  - In Step 3: Move the rook onto Black king's rank/file for checkmate.

### Cognitive Load Assessment
- **Prediction:** Low to Moderate.
- **Justification:** Corner detection and opposition recognition are standard tactical patterns for chess players. However, remembering whether Step 1 moves along the rank or the file requires mental translation of the rule text, especially under time pressure.

### Plausible Human Mistakes
- **Prediction:**
  1. *Premature Checking:* A human player instinctively wants to deliver check on Move 1, confusing Step 1 (preparing a waiting move away from kings) with an immediate check, which could stalemate or allow Black's king to escape.
  2. *Step 2 Direction Error:* Moving the rook in the wrong direction along the file (towards Black's king rather than away), accidentally walking into capture.
  3. *Manoeuvre Step Desynchronization:* Forgetting whether the last move played was Step 1 or Step 2 following an opponent's reply.

### Simpler Equivalent Wording or Rule Proposal
- **Proposal (Prediction):**
  > *"When Black's king is cornered and our kings face each other on an edge with our rook blocking the adjacent line, make a rook waiting move along that blocking line away from the kings. After Black's king is forced onto the edge square, step the rook one square back to maintain the guard, and then drop the rook onto the corner line for mate."*

---

## 3. Phase One: Build a Half Cage

### Checks, Calculations, and Memory Demands
- **Entry Verification:**
  - Check whether Black's king and White's king are on opposite sides of the rook's rank (rank cage) OR the rook's file (file cage). The player must verify that *neither* condition holds before entering Phase 1.
- **Rule Hierarchy (1.1 -> 1.2 -> 1.3 -> 1.4):**
  - In 1.1: Calculate all legal rook moves to unattacked or guarded squares; mentally simulate the resulting board for each candidate; compute the resulting cage depth (ranks or files on Black king's side); find the minimum depth for rank cages and file cages; evaluate tied candidates.
  - In 1.2: Scan the board for "king-free edge lines" (ranks 1/8, files a/h with neither king standing on them); calculate rook moves to those lines.
  - In 1.3 / 1.4: Scan available unattacked corners.

### Cognitive Load Assessment
- **Prediction:** Moderate to High.
- **Justification:** While the concept of a "half cage" is intuitive once understood, evaluating Rule 1.1 requires scanning up to 14 possible rook destination squares, checking whether each square is guarded or attacked, and mentally measuring resulting cage depths to find the minimal one. Comparing rank depth versus file depth is mentally taxing for novice players.

### Plausible Human Mistakes
- **Prediction:**
  1. *Suboptimal Depth Selection:* Overlooking a rook move that creates a smaller cage depth (e.g. playing a move that creates depth 5 when depth 3 was available).
  2. *Blundering the Rook:* Miscalculating whether a destination square is attacked by Black's king, especially when relying on the disjunctive clause *"or that our king guards"*.
  3. *False Cage Perception:* Believing a cage exists when White's king and Black's king are on the same side of the rook's line, or when one king stands directly on the rook's line.

### Simpler Equivalent Wording or Rule Proposal
- **Proposal (Prediction):**
  > *"If our rook does not already separate the two kings, move the rook to any safe, guarded square on a rank or file between our king and Black's king that cuts Black off as closely as possible."*

---

## 4. Phase Two: Shrink the Half Cage and Mate

### Checks, Calculations, and Memory Demands
- **Direction Selection & Retention:**
  - Before move 1 in Phase 2: determine whether only a rank cage, only a file cage, or both exist.
  - **Permanent Memory:** The player must permanently remember the selected `playing_direction` (`rank` or `file`) for the rest of the game, even over dozens of moves.
- **Strict 7-Rule Evaluation Sequence:**
  The player must mentally evaluate up to 7 complex rules in exact sequential priority on every White turn:
  1. *2.R1 (Tighten):* Can the rook move along its file to a safe square closer to Black's king?
  2. *2.R2 (Tightening Square Attacked):* Would advancing the rook one square tighten the cage, but Black's king attacks that specific square? If so, identify the farthest edge file (`a` or `h`) and move there.
  3. *2.R3 (Evade Rook):* Does Black's king attack the rook? If so, move along the rank to the farthest edge file.
  4. *2.R4 (Check in Opposition):* Are the kings in direct opposition? If so, check along the file. Check on rank 1 or 8 is mate.
  5. *2.R5 (Check with Mate Trap):* Check 4 simultaneous geometric conditions:
     - Is depth > 2?
     - Are kings exactly 2 ranks apart with rook on the intermediate rank?
     - Is White king on file `c` with Black king on `a`/`b`, OR White king on `f` with Black king on `g`/`h`?
     - If so, check on Black king's rank. Then, inspect Black's reply: if cage remains, continue 2.R1; if cage destroyed (Black plays `...Ka5`), execute the two-move mating manoeuvre (`Rg6`, then `Ra6#`).
  6. *2.R6 (King Approach):* Dynamically calculate the **king approach square**:
     - Step 1: Identify Black king's file, and the rank immediately next to rook on White's side.
     - Step 2: Shift 1 file towards `h` (if Black on files `a`–`d`) or towards `a` (if Black on `e`–`h`).
     - Determine the king step reducing coordinate differences.
  7. *2.R7 (Rook Waiting Move):* Move rook to the farthest edge file, or inward if already on it.

### Cognitive Load Assessment
- **Prediction:** Very High to Overwhelming.
- **Justification:**
  - Evaluating Rule 2.R5 requires checking multiple arithmetic coordinate conditions that are unnatural for human chess vision (counting rank separation, specific file assignments `c`/`f` vs `a`/`b` or `g`/`h`).
  - Evaluating Rule 2.R6 requires performing multi-step algebraic geometry on every move where the king approaches.
  - Maintaining a strict priority ladder of 7 rules without skipping ahead or defaulting to intuitive chess moves imposes severe cognitive overhead under clock pressure.

### Plausible Human Mistakes
- **Prediction:**
  1. *Skipping Priority Rules:* Playing an intuitive king move (2.R6) when the rook could have tightened the cage (2.R1), or playing a waiting move (2.R7) when kings were in opposition (2.R4).
  2. *King Approach Square Miscalculation:* In 2.R6, shifting the target square in the wrong direction (e.g. shifting towards file `a` instead of `h` when Black king is on file `d`), leading to king wanderings or accidental stalemates.
  3. *Mate Trap Confusion (2.R5):* Failing to identify that Black's king escaped to `Ka5`, or playing an intuitive king move after `Ka5` instead of the prescribed waiting move `Rg6`.
  4. *Edge File Misidentification:* In 2.R2, 2.R3, and 2.R7, moving the rook to the *nearer* edge file rather than the *farthest*, allowing Black's king to immediately attack the rook again.
  5. *Direction Amnesia:* Forgetting whether the game was designated as Rank Play or File Play after a long sequence of moves.

### Simpler Equivalent Wording or Rule Proposal
- **Proposal (Prediction):**
  > *Traditional Box / Opposition Method:*
  > 1. *"If the rook can safely advance towards Black's king to shrink the box, advance it as far as safely possible."*
  > 2. *"If the rook is attacked or its advance square is guarded, swing the rook to the opposite end of its cutting line."*
  > 3. *"Bring White's king towards Black's king in an L-shape (knight's distance), keeping Black's king in front of our rook."*
  > 4. *"When Black is forced to face our king in direct opposition, give check with the rook to push Black's king back a rank."*
  > 5. *"Repeat until Black is on the board edge, then check on the edge line for mate."*

  *Comparison (Prediction):* This classical 5-step heuristic requires zero coordinate calculations, no hardcoded file letters (`c`, `f`), and no separate mate traps, while remaining 100% winning and vastly easier for humans to execute reliably.
