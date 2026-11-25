# Focused Controls & Method Analysis: Tied Directions and State Taxonomies

**Document Version:** 1.0  
**Date:** 2026-11-17  
**Artifact Context:** Complements `/work/krk_v2.py`, `/work/check_games.py`, and `/work/replay_output.txt`.

---

## 1. Reviewer Implementation Correction: Phase 2 Tied Direction Exposure

### The Implementation Flaw in `krk.py`
In the initial implementation `/work/krk.py` (lines 800–802), when entering Phase 2 with both a rank cage and a file cage existing and `state.direction` unset, the code evaluated:
```python
elif r_exists and f_exists:
    # Default preference or tied direction choice
    direction = 'rank'
```
This hardcoded default arbitrarily suppressed the file-play branch, returning only candidate moves for Rank Play and setting successor memory to `direction = 'rank'`.

### The Governing Instructions and Requirements
1. **Instruction Text:**
   > *"Before your first move in this phase, select the playing direction:
   > - If only a rank cage exists, the playing direction is rank play.
   > - Otherwise, if only a file cage exists, it is file play.
   > - Otherwise, both half cages exist: choose either direction.
   > Keep the chosen playing direction for the rest of the game."* (lines 180–186)
2. **Prompt Requirement:**
   > *"Return every candidate the instructions allow at that point, including tied choices. Select rules exactly as the instructions describe; this prompt does not define rule selection. Preserve any phase, direction, continuation or other remembered fact the instructions require."* (`prompt.md`, lines 21–24)

### The Correction in `krk_v2.py`
To satisfy both requirements without altering the author's playing method:
- The original `/work/krk.py` is retained unchanged as a frozen artifact.
- `/work/krk_v2.py` introduces `select_all_candidates(board, state) -> List[CandidateChoice]`.
- When both cages exist and `direction` is unset, `select_all_candidates` evaluates both branches:
  1. The Rank Play branch: selects candidate moves from rank instructions, binding each to a successor state with `direction = 'rank'`.
  2. The File Play branch: selects candidate moves from file instructions, binding each to a successor state with `direction = 'file'`.
- Both sets of choices are returned concurrently to the caller, exposing the full set of permitted choices and their corresponding successor memories.
- **Classification:** This is strictly a **reviewer implementation correction** to ensure complete candidate exposure; it adds no playing instruction, heuristic, or method modification.

---

## 2. Focused Control Proof

The executable test in `/work/check_games.py` verified this behavior on a concrete control position:

- **Control Position FEN:** `8/8/8/4k3/8/3R4/8/2K5 w - - 0 1`
  - Pieces: White king on `c1`, White rook on `d3`, Black king on `e5`.
  - White king rank 1 < rook rank 3 < Black king rank 5: **Rank cage exists (depth = 6)**.
  - White king file c < rook file d < Black king file e: **File cage exists (depth = 5)**.
  - State: `KRKState(phase=2, direction=None)`.

### Execution Output from `krk_v2.py`:
```
Total Candidate Choices Returned: 2
  Choice 1: Move Ra3 (d3a3) | Rule: 2.R2 | Successor State: KRKState(phase=2, direction='rank', continuation_rule='2.R1')
  Choice 2: Move Kc2 (c1c2) | Rule: 2.F6 | Successor State: KRKState(phase=2, direction='file', continuation_rule='2.F1')
```

### Analysis of the Two Permitted Branches:
1. **Branch A (Rank Play Chosen):**
   - Condition: Depth is 6. Moving rook one square along its file towards Black king (`d3` to `d4`) would tighten the rank cage, but `d4` is attacked by Black king on `e5`.
   - Selecting Rule: `2.R2` (*"Tightening square attacked"*).
   - Candidate Move: Move rook along its rank to edge file farthest from Black king's file (`e`), which is file `a` -> **`1. Ra3`**.
   - Successor State: `direction = 'rank'`.
2. **Branch B (File Play Chosen):**
   - Condition: Depth is 5. Advance square `e3` is not attacked, but moving rook to `e3` places rook on Black king's file, destroying the file cage. `2.F1` and `2.F2` fail. Kings are not in opposition (`2.F4` fails). Black king is not adjacent to rook's file (`2.F5` fails).
   - Selecting Rule: `2.F6` (*"King approach"*).
   - Candidate Move: King approach square for Black king on `e5` is `c2`. White king on `c1` steps towards `c2` along the shared c-file -> **`1. Kc2`**.
   - Successor State: `direction = 'file'`.

**Control Conclusion:** Both branches are fully and independently exposed with their correct selecting rules and successor memory states.

---

## 3. Taxonomy of Method Phenomena: Uncertainties vs. Explicit Choices vs. Unreachable States

To maintain analytical rigor and avoid conflating distinct types of issues, method phenomena are categorized into three distinct classes:

### Category 1: Textually Explicit Choices (Author-Sanctioned Branching)
These are situations where the text explicitly anticipates multiple possibilities and sanctions choosing among them. They are not defects or ambiguities:
1. **Phase 1 Rule 1.1 Cage Selection:** *"If both can be made, either may be chosen, even when their depths differ"*. The text explicitly permits choosing between minimal rank and file cages, or among tied moves on the same line.
2. **Phase 2 Direction Selection:** *"both half cages exist: choose either direction. Keep the chosen playing direction for the rest of the game."* The author explicitly grants the player freedom of choice.
3. **General Rule Tie-Handling:** *"If it supplies several candidates, any may be chosen."* (line 107).

### Category 2: Hypothetical Unreachable States (Analytical Invariants)
These are textual conditions that appear undefined in isolation, but which structural chess invariants prevent from occurring during normal play:
1. **King Approach Square at Depth > 2 in Rules 2.R6 / 2.F6:**
   - *Textual Appearance:* The definition states: *"For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank."* Rule 2.R6 commands calculating this square without checking adjacency.
   - *Operational Invariant:* Whenever cage depth > 2, either Rule 2.R1 applies (rook tightens towards Black king) or Rule 2.R2 applies (rook evades to the edge file). The rook continues to tighten the cage on successive moves until depth reaches 2. Therefore, during regular method execution, 2.R6 is only ever reached when depth == 2, where Black king is guaranteed to be adjacent. The undefined lookup is an analytical edge case, not an active in-game failure.
2. **Already Occupying the Farthest Edge File in Rules 2.R2 / 2.R3:**
   - *Textual Appearance:* Unlike 2.R7, Rules 2.R2 and 2.R3 contain no inward fallback (*"If it is already on that file, move it one square inward instead"*).
   - *Operational Invariant:* For Black king to attack the tightening square (2.R2) or the rook (2.R3), Black king must be near the rook. Since the destination is the edge file *farthest* from Black king, the rook cannot already be standing on the farthest edge file while simultaneously being adjacent to Black king.

### Category 3: Actual Uncertainties and Genuine Gaps (Retained Defects)
These are true structural, syntactical, or physical defects in the instructions that leave White without a prescribed legal move or create logical contradictions. As mandated by `prompt.md`, none of these have been silently repaired:
1. **Rule 0.2 Missing Sentence Condition:** Rule 0.1 explicitly begins *"If the kings share a file..."*. Rule 0.2 omits any condition in its sentence body (*"Perform this three-move manoeuvre:"*). Because headings add no instruction (lines 83–84), a literal interpreter encounters an unconditioned rule.
2. **Path Obstruction by Friendly King in 2.R2 / 2.R3:** If White's king stands on the rank/file between the rook and the farthest edge line, the rook's path is physically blocked. Rules 2.R2 and 2.R3 supply no alternative or fallback move, creating an instruction-gap failure.
3. **Exit State Definition vs. Game Termination:** Lines 118–120 define exit state as *"the position after Black's reply to the phase's last White move"*. For checkmate, no Black reply exists, making the exit state concept self-contradictory.
4. **Dissolution of Half Cage in Phase 1:** If a candidate move in Phase 1 creates a half cage, but Black's reply captures an unguarded rook or dissolves the cage, White must proceed to Phase 2 (*"- Then after any Black move, proceed to phase two"*). However, Phase 2 entry condition (*"Enter if: there is a half cage"*) fails, and because phases go forward only, the method reaches an irrecoverable dead end.
