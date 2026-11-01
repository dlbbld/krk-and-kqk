# First Reading Account: KRK Half-Board

**Date:** 2026-11-01  
**Inputs Read:** `prompt.md`, `instructions.md`  
**Workspace:** `/work`  
**Stage:** Deliverable 1 — First-Reading Stage (Initial Account frozen before code execution)

---

## 1. Rule Account

The method defines two sequential phases. Phases proceed forward only; once left or skipped, a phase is never re-entered. Rule selection within an entered phase scans rules in prescribed numerical order, selecting the first rule that supplies a candidate move. An asterisk `(*)` marks rules claimed by the author to permit exactly one move in positions reached by following the method.

### 1.1 Phase One: Build a Half Cage

- **Entry condition:**
  - *Quote:* `"Enter if: there is no half cage."` (line 107)
  - *Condition:* Checked at the start of the method. Evaluates whether neither a rank cage nor a file cage exists on the board. If a half cage already exists, Phase 1 is skipped entirely.
- **Exit state:**
  - *Quote:* `"Exit state: a half cage."` (line 109)
  - *Meaning:* Descriptive of the position after Black's reply to the phase's final White move (or at mate). Adds no runtime check for the player.
- **Memory reads/sets:**
  - Does not read or set persistent directional memory. Phase 1 operates solely on immediate board geometry.

#### Rule 1.0: Stalemate trap `(*)`
- **Condition:**
  - *Quote:* `"If Black's king is in a corner, the kings are in opposition along a bordering edge rank or file, and the rook stands on the neighbouring parallel rank or file,"` (lines 110–112)
- **Candidate set and ties:**
  - *Quote:* `"move the rook straight away from the kings' shared edge line to the opposite empty edge line"` (lines 112–113)
  - *Move choice:* Exactly one move `(*)`. The rook moves along its file (if shared edge is a rank) or rank (if shared edge is a file) to the opposite outer edge line (which is empty of kings).
- **Memory:** None read or set.
- **Continuation:**
  - *Quote:* `"- Then after any Black move, continue with 1.1."` (lines 113–114)
  - *Note:* Directs execution to rule 1.1 without rechecking Phase 1 entry condition.

#### Rule 1.1: Half cage now (Choice)
- **Condition:**
  - *Quote:* `"If the rook can make a half cage by moving to a square that the black king does not attack or that our king guards,"` (lines 115–116)
- **Candidate set and ties:**
  - *Quote:*
    > `"Compare depths separately for rank cages and file cages. Keep every move tied for the smallest depth in its direction.`  
    > `- If only rank cages can be made, make the smallest rank cage.`  
    > `- If only file cages can be made, make the smallest file cage.`  
    > `- If both rank cages and file cages can be made, make either the smallest rank cage or the smallest file cage, even when their depths differ."` (lines 119–125)
  - *Move choice:* Allows a choice. The candidate set consists of every legal rook move to an unattacked or guarded square that creates a minimal-depth rank cage (if any) and every such move that creates a minimal-depth file cage (if any). When both exist, all tied minimal candidates in both directions are permitted candidates.
- **Memory:** None set.
- **Continuation:**
  - *Quote:* `"Then after any Black move, proceed to phase two."` (line 127)
  - *Note:* Tells player to proceed to Phase 2; Phase 2 entry condition ("there is a half cage") is evaluated after Black's reply.

#### Rule 1.2: Enter an empty edge line (Choice)
- **Condition:**
  - *Quote:* `"If the rook is not on an empty edge line and can move to an empty edge line where the black king does not attack it,"` (lines 128–129)
- **Candidate set and ties:**
  - *Quote:* `"move it to any such square, including a corner of that line, whether the other edge line through the corner is empty or occupied by either king"` (lines 129–131)
  - *Move choice:* Allows a choice. Any legal unattacked move of the rook to any square on any empty edge line.
- **Memory:** None.
- **Continuation:**
  - *Quote:* `"- Then after any Black move, continue with 1.1."` (lines 131–132)

#### Rule 1.3: Go to a corner (Choice)
- **Condition:**
  - *Quote:* `"If the rook is not in a corner, move it to a corner where the black king does not attack it"` (lines 133–134)
- **Candidate set and ties:**
  - *Quote:* `"move it to a corner where the black king does not attack it"` (line 134)
  - *Move choice:* Allows a choice if multiple unattacked corners are reachable in one move.
- **Memory:** None.
- **Continuation:**
  - *Quote:* `"- Then after any Black move, continue with 1.1."` (lines 134–135)

#### Rule 1.4: Go to another corner (Choice / `*`)
- **Condition:**
  - Fallback within Phase 1 when rook is already in a corner.
- **Candidate set and ties:**
  - *Quote:* `"Move the rook to another corner where the black king does not attack it"` (lines 136–137)
  - *Move choice:* Any other reachable unattacked corner.
- **Memory:** None.
- **Continuation:**
  - *Quote:* `"- Then after any Black move, continue with 1.1."` (line 137)

---

### 1.2 Phase Two: Shrink the Half Cage and Mate

- **Entry condition:**
  - *Quote:* `"Enter if: there is a half cage."` (line 141)
  - *Condition:* Checked upon initial start if Phase 1 was skipped, or when directed to proceed from Phase 1.
- **Exit state:**
  - *Quote:* `"Exit state: mate."` (line 143)
- **Direction Selection and Memory:**
  - *Quote:*
    > `"Before your first move in this phase, select the playing direction:`  
    > `- If only a rank cage exists, choose rank play.`  
    > `- If only a file cage exists, choose file play.`  
    > `- If both half cages exist, choose either direction.`  
    > `Keep the chosen rank or file play. On the same turn, follow the rank or file instructions below and make a move."` (lines 147–154)
  - *Memory:* Reads existing cages, selects and sets persistent state `direction = "rank" | "file"`. This state is retained permanently for all subsequent moves in Phase 2.

#### Rank Instructions

##### Rule 2.R1: Tighten the half cage `(*)`
- **Condition:**
  - *Quote:* `"If you can tighten the rank cage by moving the rook to a square the black king does not attack,"` (lines 157–158)
- **Candidate set and ties:**
  - *Quote:* `"do so as far as possible"` (line 158)
  - *Move choice:* Exactly one move `(*)`. Moving along the rook's file towards Black as far as possible without being attacked, reducing depth to the maximum extent.
- **Memory:** Retains `direction = "rank"`.
- **Continuation:** `"- Then after any Black move, continue with 2.R1."` (lines 158–159)

##### Rule 2.R2: Tightening square attacked `(*)`
- **Condition:**
  - *Quote:* `"If moving the rook one square along its file towards Black would tighten the half cage, but that square is attacked,"` (lines 160–162)
- **Candidate set and ties:**
  - *Quote:* `"move the rook along its rank to the edge file farthest from the black king's file"` (lines 162–163)
  - *Move choice:* Exactly one move `(*)`. The edge file ($a$ or $h$) farthest from Black's file is unique on an 8-file board.
- **Memory:** Retains `direction = "rank"`.
- **Continuation:** `"- Then after any Black move, continue with 2.R1."` (line 163)

##### Rule 2.R3: Evade rook `(*)`
- **Condition:**
  - *Quote:* `"If the black king attacks the rook (it does not matter whether our own king guards it or not),"` (lines 164–165)
- **Candidate set and ties:**
  - *Quote:* `"move the rook along its rank to the edge file **farthest from the black king's file**"` (lines 165–166)
  - *Move choice:* Exactly one move `(*)`. Unique destination on edge file $a$ or $h$.
- **Memory:** Retains `direction = "rank"`.
- **Continuation:** `"- Then after any Black move, continue with 2.R1."` (lines 166–167)

##### Rule 2.R4: Check `(*)`
- **Condition:**
  - *Quote:* `"If the kings stand in opposition,"` (line 168)
  - *Note:* In rank play, opposition is defined as kings sharing a file with one square between them.
- **Candidate set and ties:**
  - *Quote:* `"move the rook along its file onto the black king's rank to check."` (lines 168–169)
  - *Move choice:* Exactly one move `(*)`.
- **Memory:** Retains `direction = "rank"`.
- **Continuation:**
  - *Quote:* `"A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1."` (lines 169–171)
  - *Note:* If rank 1 or 8, checkmate is reached and play terminates. Otherwise, continues with 2.R1.

##### Rule 2.R5: King approach `(*)`
- **Condition:**
  - *Quote:* `"Determine the king approach square anew from Black's current position. If our king is not on it,"` (lines 172–173)
- **Candidate set and ties:**
  - *Quote:* `"move it towards that square"` (line 173)
  - *Move choice:* Exactly one move `(*)`. Follows definition "Moving our king towards a square": along shared line, or diagonally reducing both coordinate differences.
- **Memory:** Retains `direction = "rank"`.
- **Continuation:** `"- Then after any Black move, continue with 2.R1."` (lines 173–174)

##### Rule 2.R6: Wait `(*)`
- **Condition:**
  - Fallback within rank instructions (White king is already on the approach square, kings not in opposition, cage cannot be tightened).
- **Candidate set and ties:**
  - *Quote:* `"Move the rook along its rank to the edge file farthest from the black king's file. If it is already on that file, move it one square inward instead"` (lines 175–177)
  - *Move choice:* Exactly one move `(*)`.
- **Memory:** Retains `direction = "rank"`.
- **Continuation:** `"- Then after any Black move, continue with 2.R1."` (line 177)

---

#### File Instructions

Rules `2.F1` through `2.F6` mirror `2.R1` through `2.R6` with coordinates transposed:
- **2.F1 Tighten the half cage `(*)`:** Move rook along rank towards Black as far as possible to tighten file cage. Continues with 2.F1.
- **2.F2 Tightening square attacked `(*)`:** If stepping one square along rank towards Black would tighten but is attacked, move rook along file to edge rank farthest from Black's rank. Continues with 2.F1.
- **2.F3 Evade rook `(*)`:** If Black attacks rook, move rook along file to edge rank farthest from Black's rank. Continues with 2.F1.
- **2.F4 Check `(*)`:** If kings in opposition (sharing a rank), move rook along rank onto Black king's file to check. Check on $a$ or $h$ file is mate; otherwise continues with 2.F1.
- **2.F5 King approach `(*)`:** Move White king towards king approach square. Continues with 2.F1.
- **2.F6 Wait `(*)`:** Move rook along file to edge rank farthest from Black's rank, or one square inward if already there. Continues with 2.F1.

---

## 2. Terms

1. **`Opposition`:**
   - *Definition (General):* `"The kings share a rank or file with one square between them."` (line 12)
   - *Specialized Definition:* `"In rank play the kings share a file; in file play they share a rank."` (line 14)
   - *Anomaly:* In Phase 1 (rule 1.0), the term is used before rank/file play is chosen, with the text specifying `"the kings are in opposition along a bordering edge rank or file"`. In Phase 2, direct orthogonal opposition on the perpendicular axis does not count as opposition for checking rules.
2. **`Bordering edge`:**
   - *Definition:* `"An edge rank or file meeting at Black's corner."` (line 16)
   - *Anomaly:* The term assumes Black is in a corner. If Black is not in a corner, "Black's corner" is undefined. (In the rules, it is only invoked in 1.0 where Black's corner presence is a prerequisite).
3. **`King approach square`:**
   - *Definition:*
     > `"For rank play: defined only when Black is on the rank immediately next to the rook's rank. It lies on the rank immediately next to the rook's rank on our king's side, a knight's move from the black king, towards file h if Black is on files a-d, or towards file a if Black is on files e-h."` (lines 45–49)
   - *Anomaly / Limitation:* It is explicitly `"defined only when Black is on the rank immediately next to the rook's rank"`. If queried when Black is at depth > 1, the square is formally undefined by the text.
4. **`Empty edge line`:**
   - *Definition:* `"One of the four outer lines - rank 1, rank 8, the a-file or the h-file - with neither king standing on it."` (lines 40–41)
   - *Anomaly:* Note that the presence of the *rook* on the line does not prevent it from being an empty edge line under this definition.
5. **`2.R0` and `2.F0`:**
   - *Citation:* `"The existing preliminary and optional rules retain zero: **1.0**, **2.R0** and **2.F0**."` (lines 64–65)
   - *Anomaly:* Undefined and missing. The text explicitly names them as retaining zero, but neither rule appears anywhere in the instructions.

---

## 3. Inferences

Every inference relied upon or observed during analysis is categorized below:

1. **Chess Legality & Blocking (Ordinary Chess Mechanics):**
   - The instructions state: `"We play White's king and rook against Black's king, with White to move, in any legal position."`
   - Rook moves cannot leap over kings; White king cannot move into check or onto squares adjacent to Black king. These are ordinary chess mechanics supplied by standard rules / `python-chess`.
2. **Candidate Generation & Tie Union (Method Choice per Prompt):**
   - In rule 1.1: `"If both rank cages and file cages can be made, make either the smallest rank cage or the smallest file cage, even when their depths differ."`
   - *Inference / Decision:* Per prompt line 21 ("Return every candidate the instructions allow at that point, including tied choices"), our candidate set returns the union of all tied moves producing the minimum rank cage depth and all tied moves producing the minimum file cage depth.
3. **Missing Rules 2.R0 and 2.F0 (Strict Method Choice):**
   - *Inference / Decision:* We strictly do NOT invent 2.R0 or 2.F0. Following prompt lines 33–40, inventing a fallback is prohibited. The absence of these rules is left unresolved and recorded as an instruction gap.
4. **Exit States as Descriptive (Textual Reading):**
   - *Quote:* `"Exit state describes the position when a phase is left: after Black's reply to the phase's last White move, or at mate. It adds no check for the player."`
   - *Inference / Decision:* No runtime assertion or filtering is performed on exit states during play; they are non-prescriptive descriptions.

---

## 4. Findings

### RED FINDING 1: DEEP RED — Instruction/Continuation Mismatch & Stalemate Trap in Phase 2
- **Severity:** DEEP RED (Fatal Playing Blunder & Instruction/Continuation Mismatch)
- **Selecting Rule:** `2.R5 King approach` (and subsequently `2.R6 Wait`)
- **Quotation:**
  - `2.R5`: `"Determine the king approach square anew from Black's current position. If our king is not on it, move it towards that square - Then after any Black move, continue with 2.R1."` (lines 172–174)
  - Exit State: `"Exit state: mate."` (line 143)
- **FEN Example:** `k7/7R/2K5/8/8/8/8/8 w - - 0 1`
  - Position: Black King on `a8`, White King on `c6`, White Rook on `h7`.
  - Direction: `rank` play.
  - Depth: 1 (Rook on rank 7, Black on rank 8).
- **Concrete Line & Failure Mechanism:**
  1. Black King is on `a8`. Rook is on `h7`. White King is on `c6`. White to move.
  2. Evaluate Phase 2 rules in order:
     - `2.R1`: Cannot tighten (depth is already 1).
     - `2.R2`: Moving rook one square towards Black along file puts rook on `h8`, destroying cage; condition fails.
     - `2.R3`: Black king does not attack rook.
     - `2.R4`: Kings do not share a file (`a` vs `c`); opposition does not hold.
     - `2.R5`: King approach square for Black on `a8` (`files a-d` $\rightarrow$ towards file $h$ $\rightarrow$ file $b$; rank immediately next to rook on White's side $\rightarrow$ rank 6): square is **`b6`**.
     - White king on `c6` is not on `b6`. Shared line is rank 6. Rule prescribes: step towards `b6` along rank 6 $\rightarrow$ **`2. Kb6`**.
  3. White plays `2. Kb6`.
  4. Position after White move: White King on `b6`, White Rook on `h7`, Black King on `a8`.
  5. It is Black's turn to move. Black King has three neighboring squares:
     - `a7`: controlled by Rook on `h7`.
     - `b7`: controlled by Rook on `h7` and King on `b6`.
     - `b8`: controlled by King on `b6`.
  6. **Black has ZERO legal moves.** Black is NOT in check.
  7. **Actual Outcome:** Stalemate (draw).
  8. **Instruction/Continuation Mismatch:** Rule 2.R5 mandates: `"- Then after any Black move, continue with 2.R1."` Black has no legal move. Play cannot continue. The phase exit state `"mate"` is violated.

### FINDING 2: Explicit Reference to Non-Existent Rules 2.R0 and 2.F0
- **Quotation:** `"The existing preliminary and optional rules retain zero: **1.0**, **2.R0** and **2.F0**."` (lines 64–65)
- **Finding:** While Phase 1 defines `1.0 Stalemate trap`, Phase 2 contains neither `2.R0` nor `2.F0`. The author anticipated stalemate traps in Phase 2, referenced the numbering of the protective rules, but failed to include their definitions in the text.

### FINDING 3: King Approach Square Undefinedness at Depth > 1
- **Quotation:** `"For rank play: defined only when Black is on the rank immediately next to the rook's rank."` (lines 45–46)
- **Finding:** The definition is explicitly conditional. If 2.R5 or 2.F5 were ever evaluated when Black is separated from the rook by two or more ranks/files, the approach square would be completely undefined. While cage shrinkage normally keeps Black adjacent before king approach, the text lacks a fallback definition.

### FINDING 4: White King Inaction in Phase One
- **Finding:** In Phase 1 (rules 1.0 through 1.4), every single prescribed move is a rook move. The White king is never instructed to move during Phase 1.

### FINDING 5: Rule 2.R4 Check Legality and Black King Capture Risk
- **Quotation:** `"If the kings stand in opposition, move the rook along its file onto the black king's rank to check. A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1."` (lines 168–171)
- **Finding:** The rule directs checking without explicitly requiring that the checking square be safe from capture by Black king or guarded by White king. In standard play, the rook is far away or White king guards, but the rule lacks a safety clause.

---

## 5. Main Wording Points

The three wording points that most affected confidence in implementing the method are:

### Point 1: Tie-handling between Rank and File Cages in Rule 1.1
- **Quote:** `"If both rank cages and file cages can be made, make either the smallest rank cage or the smallest file cage, even when their depths differ."` (lines 124–125)
- **Chosen Reading:** All moves achieving the minimum depth for rank cages AND all moves achieving the minimum depth for file cages are valid candidates. We return their complete union.
- **Practical Consequence of Another Reading:** If interpreted as "compare the smallest rank cage depth to the smallest file cage depth and choose only the smaller of the two", the wording "even when their depths differ" would be contradicted. If interpreted as requiring a deterministic tie-breaker, independent implementations would diverge arbitrarily without textual justification.

### Point 2: Knight's Move Direction Boundary for Central Files
- **Quote:** `"towards file h if Black is on files a-d, or towards file a if Black is on files e-h"` (lines 48–49)
- **Chosen Reading:** Files $a$–$d$ (indices 1–4) shift by $+1$ file; files $e$–$h$ (indices 5–8) shift by $-1$ file. Together with the 2-rank separation, this uniquely defines the knight's move target.
- **Practical Consequence of Another Reading:** Because the 8 files partition symmetrically ($4$ on each side), the boundary between file $d$ and file $e$ is unambiguous. Any other interpretation (e.g. searching towards the edge or allowing $d$ to step towards $a$) would produce non-knight moves or invalid coordinates.

### Point 3: Promised but Missing Rules 2.R0 and 2.F0
- **Quote:** `"The existing preliminary and optional rules retain zero: **1.0**, **2.R0** and **2.F0**."` (lines 64–65)
- **Chosen Reading:** Strictly implement only the rules present in the text (`2.R1`–`2.R6` and `2.F1`–`2.F6`). Do not synthesize or infer `2.R0` or `2.F0`.
- **Practical Consequence of Another Reading:** Inferring a "stalemate trap" rule for Phase 2 analogous to 1.0 would prevent the catastrophic corner stalemate described in Finding 1. However, doing so would fabricate method instructions, concealing a critical flaw in the author's specification.

---

## 6. Implementation Plan for Subsequent Turns

1. **Independent Python Engine (`selector.py`):**
   - Board geometry and legal chess move generation built strictly upon standard `python-chess` mechanics.
   - Clean encapsulation of method state: phase tracking (`Phase.ONE`, `Phase.TWO`), remembered direction (`rank` vs `file`), and rule transition logic.
   - Exact implementation of Phase 1 rules (1.0, 1.1, 1.2, 1.3, 1.4) and Phase 2 rules (2.R1–2.R6, 2.F1–2.F6).
   - Labelled candidate output: every move returned is explicitly tagged with its selecting rule ID (e.g., `("1.1", Move.from_uci("h1b1"))`).
   - Hard error handling: raises labelled `InstructionGapError` if any undefined term, missing rule (e.g., 2.R0/2.F0), or deadlock is encountered.
2. **Game Generation (`games.md`):**
   - 3 to 5 full games generated without external engines, exercising phase transitions, edge/corner play, tied candidate handling, and long defense.
   - Detailed move-by-move log recording pre-move FEN, White move, selecting rule, remembered state, and Black's selected replies.
3. **Usability Analysis (`usability.md`):**
   - Detailed predictions of human mental workload, calculation burden, common human errors, and proposed wording clarifications per phase.
