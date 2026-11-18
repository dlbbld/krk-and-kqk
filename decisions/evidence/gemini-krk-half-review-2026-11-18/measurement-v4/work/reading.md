# Reading of the KRK Half-Board Playing Instructions

**Document Version:** Initial Literal Rule Account, Terms, Inferences, Findings, and Main Wording Uncertainties  
**Scope:** Stage 1, First Turn Prose-Reading Checkpoint (Independent Review)  
**Input Documents:** `/work/prompt.md`, `/work/instructions.md`  

---

## 1. Literal Rule Account

This account details every phase, rule, manoeuvre step, and direction-selection procedure from `/work/instructions.md`. For each item, the entry condition or triggering condition, candidate move set, tie handling, memory state operations, and stated continuation/result are recorded with exact supporting quotations. Every rule is marked as either claiming exactly one move `(*)` or permitting a choice.

### General Execution Framework

- **Phase Sequencing:**
  - Quote: *"Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."* (lines 92–95)
  - Quote: *"Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it."* (lines 97–98)
- **Rule Referral & Precedence:**
  - Quote: *"When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase. From there, check the rules in order and use the first one that supplies a candidate."* (lines 100–104)
  - Quote: *"On entering a phase, check its rules in order and use the first one that supplies a candidate. If it supplies several candidates, any may be chosen."* (lines 106–107)
- **Manoeuvres:**
  - Quote: *"A **manoeuvre** is a sequence of numbered White moves, with a Black reply between successive moves. Perform its steps in order before resuming the rule checks as instructed."* (lines 79–81)
- **Exit State Definition:**
  - Quote: *"**Exit state** describes the position in which a phase is left: the position after Black's reply to the phase's last White move. A phase that can end the game says so in its exit state. It adds no check for the player."* (lines 118–120)

---

### Phase Zero: Stalemate Prevention

- **Entry Condition:**
  - Quote: *"**Enter if:** Black's king is in a corner, the kings are in opposition, and either the kings share a file and the rook stands on the neighbouring file, or the kings share a rank and the rook stands on the neighbouring rank."* (lines 126–128)
- **Stated Exit State:**
  - Quote: *"**Exit state:** checkmate."* (line 130)
- **Memory Operations:** Reads king and rook coordinates. No explicit persistent variables defined or updated beyond manoeuvre step progression.

#### Rule 0.1: Stalemate prevention - sharing a file
- **Condition:**
  - Quote: *"If the kings share a file, perform this three-move manoeuvre:"* (lines 131–132)
- **Candidates, Ties, and Move Count Claims:**
  - Step 1: Quote: *"1. **Prepare rook waiting move.** Move the rook along its rank one square further from the kings' file. \*"* (lines 134–135)
    - Mark: Exactly one move `(*)`. Unique candidate (move rook 1 square along its rank in direction away from kings' file). No ties.
  - Step 2: Quote: *"2. **Rook waiting move.** After Black's reply, move the rook one square along its file farther from Black's king's rank. If that would leave the board, move it one square the other way instead. \*"* (lines 136–138)
    - Mark: Exactly one move `(*)`. Unique candidate (1 square along rook file away from Black king's rank, or inward if leaving board). No ties.
  - Step 3: Quote: *"3. **Rank mate.** After Black's reply, move the rook along its file onto Black's king's rank: mate. \*"* (lines 139–140)
    - Mark: Exactly one move `(*)`. Unique candidate (rook along file onto Black king's rank). No ties.
- **Continuation / Result:**
  - Delivers checkmate: Quote: *": mate. \*"* (line 140). Game terminates; no subsequent phase or rule referral.

#### Rule 0.2: Stalemate prevention - sharing a rank
- **Condition:**
  - Quote: *"Perform this three-move manoeuvre:"* (lines 141–142)
  - Literal observation: The text omits an explicit `"If the kings share a rank"` clause in the rule body; only the heading has `"sharing a rank"`. By Phase 0 entry condition disjunction, kings share a rank if 0.1 does not apply.
- **Candidates, Ties, and Move Count Claims:**
  - Step 1: Quote: *"1. **Prepare rook waiting move.** Move the rook along its file one square further from the kings' rank. \*"* (lines 144–145)
    - Mark: Exactly one move `(*)`. Unique candidate. No ties.
  - Step 2: Quote: *"2. **Rook waiting move.** After Black's reply, move the rook one square along its rank farther from Black's king's file. If that would leave the board, move it one square the other way instead. \*"* (lines 146–148)
    - Mark: Exactly one move `(*)`. Unique candidate. No ties.
  - Step 3: Quote: *"3. **File mate.** After Black's reply, move the rook along its rank onto Black's king's file: mate. \*"* (lines 149–150)
    - Mark: Exactly one move `(*)`. Unique candidate. No ties.
- **Continuation / Result:**
  - Delivers checkmate: Quote: *": mate. \*"* (line 150). Game terminates; no subsequent phase or rule referral.

---

### Phase One: Build a Half Cage

- **Entry Condition:**
  - Quote: *"**Enter if:** there is no half cage."* (line 154)
- **Stated Exit State:**
  - Quote: *"**Exit state:** a half cage."* (line 156)
- **Memory Operations:** Reads board position. No persistent phase variables set.

#### Rule 1.1: Half cage now
- **Condition:**
  - Quote: *"If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards"* (lines 157–158)
- **Candidates and Tie Handling:**
  - Quote: *"make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ"* (lines 158–160)
  - Mark: Choice permitted (not marked `*`). Ties occur when multiple legal rook moves establish the minimal depth rank cage or file cage, or when both minimal rank and file cages exist. Any minimal-depth move is a candidate.
- **Continuation / Result:**
  - Quote: *"- Then after any Black move, proceed to phase two."* (lines 160–161)

#### Rule 1.2: Reach a king-free edge line
- **Condition:**
  - Quote: *"If the rook is not on a king-free edge line and can move to a king-free edge line where Black's king does not attack it"* (lines 162–164)
- **Candidates and Tie Handling:**
  - Quote: *"move it to any such square, including a corner"* (line 164)
  - Mark: Choice permitted (not marked `*`). Multiple squares on king-free edge lines may be accessible; any such move is an allowed candidate.
- **Continuation / Result:**
  - Quote: *"- Then after any Black move, continue with 1.1."* (lines 164–165)

#### Rule 1.3: Go to a corner
- **Condition:**
  - Quote: *"If the rook is not in a corner, move it to a corner where Black's king does not attack it"* (lines 166–167)
- **Candidates and Tie Handling:**
  - Mark: Choice permitted (not marked `*`). Ties occur if the rook can legally reach more than one unattacked corner in one move.
- **Continuation / Result:**
  - Quote: *"- Then after any Black move, continue with 1.1."* (lines 167–168)

#### Rule 1.4: Go to another corner
- **Condition:**
  - Quote: *"Move the rook to another corner where Black's king does not attack it"* (lines 169–170)
  - Literal observation: Unconditional statement within the fall-through hierarchy. Applies when earlier rules supply no candidate.
- **Candidates and Tie Handling:**
  - Mark: Choice permitted (not marked `*`). Any unattacked corner reachable by the rook (other than its current corner) is a candidate.
- **Continuation / Result:**
  - Quote: *"- Then after any Black move, continue with 1.1."* (line 170)

---

### Phase Two: Shrink the Half Cage and Mate

- **Entry Condition:**
  - Quote: *"**Enter if:** there is a half cage."* (line 174)
- **Stated Exit State:**
  - Quote: *"**Exit state:** checkmate."* (line 176)

#### Playing Direction Selection
- **Condition & Memory Initialization:**
  - Quote: *"Before your first move in this phase, select the playing direction:
    - If only a rank cage exists, the playing direction is rank play.
    - Otherwise, if only a file cage exists, it is file play.
    - Otherwise, both half cages exist: choose either direction.
    Keep the chosen playing direction for the rest of the game. Continue immediately with the corresponding rank or file instructions below and make a move."* (lines 180–188)
- **Memory Operations:** Sets persistent method memory variable `playing_direction` (`rank` or `file`). Retained permanently for the remainder of the game.

---

### Phase Two: Rank Instructions

#### Rule 2.R1: Tighten the rank cage
- **Condition:**
  - Quote: *"If you can tighten the rank cage by moving the rook to a square Black's king does not attack"* (lines 191–192)
- **Candidates and Tie Handling:**
  - Quote: *"tighten as much as possible"* (lines 192–193)
  - Mark: Claimed exactly one move `(*)`. Selects the move that minimizes the resulting rank cage depth.
- **Continuation / Result:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* (line 193)

#### Rule 2.R2: Tightening square attacked
- **Condition:**
  - Quote: *"If moving the rook one square along its file towards Black's king would tighten the rank cage, but Black's king attacks that square"* (lines 194–196)
- **Candidates and Tie Handling:**
  - Quote: *"move the rook along its rank to the edge file farthest from Black's king's file"* (lines 196–197)
  - Mark: Claimed exactly one move `(*)`. Unique candidate: moves rook along its rank to edge file `a` or `h` that maximizes file distance from Black king.
- **Continuation / Result:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* (line 197)

#### Rule 2.R3: Evade rook
- **Condition:**
  - Quote: *"If Black's king attacks the rook (it does not matter whether our own king guards it or not)"* (lines 198–199)
- **Candidates and Tie Handling:**
  - Quote: *"move the rook along its rank to the edge file farthest from Black's king's file"* (lines 199–200)
  - Mark: Claimed exactly one move `(*)`. Unique candidate: destination is uniquely the farthest edge file.
- **Continuation / Result:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* (lines 200–201)

#### Rule 2.R4: Check in king opposition
- **Condition:**
  - Quote: *"If the kings stand in opposition"* (line 202)
- **Candidates and Tie Handling:**
  - Quote: *"move the rook along its file onto Black's king's rank to check."* (lines 202–203)
  - Mark: Claimed exactly one move `(*)`. Unique candidate.
- **Continuation / Result:**
  - Quote: *"A check on rank 1 or rank 8 is mate. If the check is on another rank, then after any Black move, continue with 2.R1."* (lines 203–205)
  - If on rank 1 or 8: delivers checkmate; game ends. If on another rank: resumes at 2.R1 after Black's reply.

#### Rule 2.R5: Check with mate trap
- **Condition:**
  - Quote: *"If the rank cage has depth greater than two, Black's king is two ranks from our king with the rook on the rank between them, and either our king is on file c with Black's king on file a or b, or our king is on file f with Black's king on file g or h"* (lines 206–209)
- **Initial Move Candidate:**
  - Quote: *"move the rook along its file onto Black's king's rank to check"* (lines 209–210)
  - Mark: Claimed exactly one move `(*)`. Unique candidate.
- **Branching Continuation / Manoeuvre:**
  - Quote: *"- Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise continue with this two-move manoeuvre:"* (lines 210–212)
  - **Manoeuvre Step 1:** Quote: *"1. **Rook waiting move.** Move the rook along its rank to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead. \*"* (lines 213–215)
    - Mark: Exactly one move `(*)`. Unique candidate.
  - **Manoeuvre Step 2:** Quote: *"2. **File mate.** After Black's reply, move the rook along its rank onto Black's king's file: mate. \*"* (lines 216–217)
    - Mark: Exactly one move `(*)`. Delivers checkmate; game ends.

#### Rule 2.R6: King approach
- **Condition:**
  - Quote: *"Determine the king approach square anew from Black's king's current position. If our king is not on it"* (lines 218–219)
- **Candidates and Tie Handling:**
  - Quote: *"move it towards that square"* (lines 219–220)
  - Mark: Claimed exactly one move `(*)`. By the definition of "Moving our king towards a square", the king steps along shared line or diagonally reducing both coordinates, which specifies a unique square.
- **Continuation / Result:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* (line 220)

#### Rule 2.R7: Rook waiting move
- **Condition:**
  - Literal observation: Unconditional within the fall-through sequence (applies if White king is already on the king approach square and rules 2.R1–2.R6 supplied no candidate).
- **Candidates and Tie Handling:**
  - Quote: *"Move the rook along its rank to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead"* (lines 221–223)
  - Mark: Claimed exactly one move `(*)`. Unique candidate.
- **Continuation / Result:**
  - Quote: *"- Then after any Black move, continue with 2.R1."* (line 223)

---

### Phase Two: File Instructions

File instructions are the exact file-symmetric counterparts of Rank instructions:

#### Rule 2.F1: Tighten the file cage
- **Condition:** Quote: *"If you can tighten the file cage by moving the rook to a square Black's king does not attack"* (lines 226–227)
- **Candidates:** Quote: *"tighten as much as possible"* (lines 227–228). Mark: `(*)`.
- **Continuation:** Quote: *"- Then after any Black move, continue with 2.F1."* (line 228)

#### Rule 2.F2: Tightening square attacked
- **Condition:** Quote: *"If moving the rook one square along its rank towards Black's king would tighten the file cage, but Black's king attacks that square"* (lines 229–231)
- **Candidates:** Quote: *"move the rook along its file to the edge rank farthest from Black's king's rank"* (lines 231–232). Mark: `(*)`.
- **Continuation:** Quote: *"- Then after any Black move, continue with 2.F1."* (line 232)

#### Rule 2.F3: Evade rook
- **Condition:** Quote: *"If Black's king attacks the rook (it does not matter whether our own king guards it or not)"* (lines 233–234)
- **Candidates:** Quote: *"move the rook along its file to the edge rank farthest from Black's king's rank"* (lines 234–235). Mark: `(*)`.
- **Continuation:** Quote: *"- Then after any Black move, continue with 2.F1."* (line 235)

#### Rule 2.F4: Check in king opposition
- **Condition:** Quote: *"If the kings stand in opposition"* (line 237)
- **Candidates:** Quote: *"move the rook along its rank onto Black's king's file to check."* (lines 237–238). Mark: `(*)`.
- **Continuation:** Quote: *"A check on the a-file or h-file is mate. If the check is on another file, then after any Black move, continue with 2.F1."* (lines 238–240)

#### Rule 2.F5: Check with mate trap
- **Condition:** Quote: *"If the file cage has depth greater than two, Black's king is two files from our king with the rook on the file between them, and either our king is on rank 3 with Black's king on rank 1 or 2, or our king is on rank 6 with Black's king on rank 7 or 8"* (lines 241–244)
- **Candidates:** Quote: *"move the rook along its rank onto Black's king's file to check"* (lines 244–245). Mark: `(*)`.
- **Branching Continuation / Manoeuvre:** Quote: *"- Then after Black's reply, if we still have a file cage, continue with 2.F1. Otherwise continue with this two-move manoeuvre:"* (lines 245–247)
  - **Manoeuvre Step 1:** Quote: *"1. **Rook waiting move.** Move the rook along its file to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead. \*"* (lines 248–250). Mark: `(*)`.
  - **Manoeuvre Step 2:** Quote: *"2. **Rank mate.** After Black's reply, move the rook along its file onto Black's king's rank: mate. \*"* (lines 251–252). Mark: `(*)`.

#### Rule 2.F6: King approach
- **Condition:** Quote: *"Determine the king approach square anew from Black's king's current position. If our king is not on it"* (lines 253–254)
- **Candidates:** Quote: *"move it towards that square"* (lines 254–255). Mark: `(*)`.
- **Continuation:** Quote: *"- Then after any Black move, continue with 2.F1."* (line 255)

#### Rule 2.F7: Rook waiting move
- **Condition:** Unconditional fall-through.
- **Candidates:** Quote: *"Move the rook along its file to the edge rank farthest from Black's king's rank. If it is already on that rank, move it one square inward instead"* (lines 256–258). Mark: `(*)`.
- **Continuation:** Quote: *"- Then after any Black move, continue with 2.F1."* (line 258)

---

## 2. Terms

This section records every term that is undefined, defined in more than one way, or used differently from its definition.

1. **"Exit state"**
   - *Definition:* Lines 118–120: *"Exit state describes the position in which a phase is left: the position after Black's reply to the phase's last White move. A phase that can end the game says so in its exit state."*
   - *Conflict / Deviation:* The definition explicitly asserts that the exit state is the position *after Black's reply*. However, in checkmate (and stalemate), Black has no reply; the game ends immediately upon White's move. The definition is structurally incompatible with moves that deliver checkmate or stalemate. Furthermore, Phase 1's exit state is defined solely as *"a half cage"*, excluding terminal states even though literal play in Phase 1 can terminate the game (see Finding 1).
2. **"King approach square"**
   - *Definition:* Lines 52–53: *"For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank."* (and lines 62–63 for file play).
   - *Conflict / Deviation:* In Rules 2.R6 and 2.F6, the instruction commands: *"Determine the king approach square anew from Black's king's current position."* The rule does not condition its execution on Black's king occupying an adjacent rank or file. Thus, if evaluated when Black's king is two or more ranks/files away, the term is strictly undefined by the supplied text.
3. **"Inward"**
   - *Definition:* Lines 21–22: *"Away from the specified board edge or edges, towards the board's interior."*
   - *Ambiguity:* The definition presumes a *"specified board edge"*, but when used in Rules 2.R5, 2.R7, 2.F5, and 2.F7 (e.g., *"If it is already on that file, move it one square inward instead"*), no board edge has been explicitly specified by name—only the *"edge file farthest"* has been referenced. The reader must infer that the edge file itself constitutes the "specified board edge".
4. **"Tightening"**
   - *Definition:* Line 39: *"Reducing the depth of a half cage."*
   - *Ambiguity:* In 2.R1, the rook is told to *"tighten as much as possible"*. The definition defines tightening as depth reduction, but does not state whether the rook may only move along its file or whether rank-wise moves that result in a shallower cage are considered. Because a rook must move along its file to change rank, the physical geometry enforces a file move, but the text leaves the move dimension unstated.
5. **"Opposition"**
   - *Definition:* Line 19: *"The kings share a rank or file with one square between them."*
   - *Usage Conflict:* In standard chess theory, opposition requires an empty square between the kings. Here, it is defined purely coordinate-wise. Additionally, in 2.R4 (Rank Play), the condition is simply *"If the kings stand in opposition"*, without specifying file opposition. However, kings sharing a rank cannot be on opposite sides of any rook rank, meaning horizontal opposition is geometrically incompatible with the existence of a rank cage.
6. **"Another corner"**
   - *Usage:* Rule 1.4: *"Move the rook to another corner where Black's king does not attack it"*.
   - *Undefined Reference:* "Another" lacks an explicit referent when Rule 1.4 is reached if the rook is not currently on a corner. (If 1.3 failed because no corner was reachable unattacked, 1.4 offers no definition of what makes a corner "another").
7. **"Edge file farthest from Black's king's file"**
   - *Definition:* The term relies on distance between files. On an 8x8 board, edge files are `a` (file 1) and `h` (file 8). For Black king on files `a`–`d` (1–4), `h` is strictly farther; for files `e`–`h` (5–8), `a` is strictly farther. The term is mathematically well-defined without ties, but the metric is implicit.
8. **"Moving our king towards a square"**
   - *Definition:* Lines 73–75: *"Step towards it along the shared rank or file. If neither is shared, step diagonally, reducing both coordinate differences."*
   - *Assumed Mechanics:* The definition assumes that the uniquely indicated step is a legal move under the rules of chess (not occupied by a friendly piece and not into check). The text provides no fallback if the indicated square is obstructed.

---

## 3. Inferences

This section records every point where an implementation must rely on an inference not explicitly stated in the text, classifying each as either ordinary chess mechanics or a method choice.

1. **Chess Legality as a Prerequisite Filter**
   - *Description:* The playing instructions describe piece moves descriptively (e.g., *"move the rook along its file onto Black's king's rank"*, *"step towards it along the shared rank or file"*, *"move the rook along its rank to the edge file farthest"*). None of these instructions explicitly add the phrase "provided the move is legal under the rules of chess".
   - *Inference:* A candidate move is only valid if it complies with standard chess legality (does not move king into check, does not pass through or land on friendly pieces, does not move through pieces).
   - *Classification:* Ordinary chess mechanics (explicitly authorized by `prompt.md` lines 17–18: *"General chess libraries may supply chess legality and terminal position detection"*).
2. **Terminal Position Game Cessation**
   - *Description:* Rules specifying subsequent actions (e.g., *"- Then after any Black move, continue with 2.R1."*) do not say "unless the move checkmates or stalemates Black".
   - *Inference:* Under chess mechanics, when a move delivers checkmate or stalemate, the game ends immediately; no subsequent moves exist.
   - *Classification:* Ordinary chess mechanics. However, per the prompt's DEEP RED mandate, this termination must be recorded as an instruction/continuation mismatch rather than silently treated as an assumed exception.
3. **Phase 0 Rule 0.2 Triggering Condition**
   - *Description:* Rule 0.1 explicitly begins with *"If the kings share a file, perform this three-move manoeuvre:"*. Rule 0.2 begins *"Perform this three-move manoeuvre:"* with no condition in its body text. Section "How to follow the instructions" states: *"The headings add no instruction."* (lines 83–84).
   - *Inference:* Phase 0 entry requires that either the kings share a file or they share a rank. Since 0.1 handles file-sharing, 0.2 must be inferred to handle rank-sharing.
   - *Classification:* Method choice / textual repair. Without this inference, literal fall-through would treat 0.2 as unconditional whenever 0.1 fails.
4. **Reachability of King Approach Square at Depth > 2 in 2.R6**
   - *Description:* 2.R6 commands evaluating the king approach square, which is defined only when Black's king is on an immediately adjacent rank to the rook.
   - *Inference:* When cage depth > 2, earlier rules (2.R1 tightening or 2.R2 edge evasion) will always trigger, so 2.R6 is only ever executed when depth == 2 (where Black's king is adjacent).
   - *Classification:* Method choice / analytical deduction. If an implementation encounters an untested depth > 2 position at 2.R6, the king approach square remains strictly undefined.
5. **No Direction Change in Phase Two**
   - *Description:* The text explicitly states: *"Keep the chosen playing direction for the rest of the game."* (line 186).
   - *Inference:* Once set, `playing_direction` is immutable. Even if a manoeuvre or Black reply temporarily dissolves or reorients the cage, the player does not re-enter the direction selection block.
   - *Classification:* Literal instruction compliance / method memory.
6. **Tie-Handling in Candidate Generation**
   - *Description:* When multiple candidates satisfy a rule (e.g., Rule 1.1 or Rule 1.2), the text states: *"If it supplies several candidates, any may be chosen."* (line 107).
   - *Inference:* The implementation must return the full set of tied candidates rather than arbitrarily selecting one using an unstated heuristic.
   - *Classification:* Method choice / adherence to prompt requirements.

---

## 3.1 Mechanics of Target Arrival, Existing Occupancy, Tied Choices, and Black's Replies

Per the specific guidance of `prompt.md` (lines 97–98), four recurring mechanical situations across the instructions require explicit analytical accounting:

1. **Arrival on a Target Square:**
   - *Rule 2.R6 / 2.F6 (King Approach):* The instruction commands White to *"move it towards that square"*. Because the king approach square is dynamically calculated anew from Black's position, White's king may step onto the target square. Upon arrival, the king now occupies the target. On the subsequent White move (after Black's reply), 2.R6 condition *"If our king is not on it"* evaluates to false (unless Black's move relocated the approach square). Consequently, arrival on target causes 2.R6 to supply 0 candidates, successfully transferring execution to Rule 2.R7.
   - *Phase 1 (Rules 1.2, 1.3, 1.4):* Moving to an edge line or corner completes arrival on that topological target. However, unlike Phase 2, the instructions do not check whether the target is maintained on Black's reply; they simply command: *"- Then after any Black move, continue with 1.1."*

2. **Already Occupying a Target Line or Square:**
   - *Explicit Inward Fallbacks (Rules 2.R7, 2.F7, Manoeuvres 2.R5/2.F5 Step 1):* The instructions explicitly provide for current occupancy: *"Move the rook along its rank to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead."* If the rook already occupies the target edge line, the rule cleanly branches to an inward step.
   - *Missing Occupancy Fallbacks (Rules 2.R2, 2.R3, 2.F2, 2.F3):* In contrast, Rules 2.R2 and 2.R3 command moving to the farthest edge file without an inward clause. However, geometric analysis reveals that Black's king can only attack the tightening square (2.R2) or the rook (2.R3) if Black's king is in close proximity to the rook. Because the target edge file is defined as the edge file *farthest* from Black's king, the rook cannot already be on that edge file while being adjacent to Black's king. Thus, the absence of an inward fallback in 2.R2/2.R3 does not cause an immediate collision with existing occupancy, though obstruction by White's king remains unaddressed.

3. **Handling of Tied Choices:**
   - *Phase 1 Rule 1.1:* Ties occur between rank and file cages (*"If both can be made, either may be chosen, even when their depths differ"*), as well as between multiple rook moves on the same line that establish the minimal cage depth. The instructions do not prescribe a tie-breaker, asserting that *"any may be chosen"* (line 107). An independent implementation must return all tied minimal-depth moves as valid candidates.
   - *Phase 1 Rules 1.2, 1.3, 1.4:* Multiple unattacked edge squares or corners may be accessible simultaneously. All unattacked destinations reachable in one move constitute tied candidates.
   - *Phase 2 Direction Selection:* If both a rank cage and a file cage exist upon entering Phase 2, the instructions explicitly permit choosing either direction (*"choose either direction"*). This tie is resolved once and held permanently in memory.
   - *Phase 2 Single-Move Rules `(*)`:* Rules 2.R1–2.R7 are each marked `(*)`. In 2.R1, "tighten as much as possible" is uniquely resolved along the rook's file by minimizing depth. In 2.R2, 2.R3, and 2.R7, the "edge file farthest" is strictly unique on an 8x8 board (distances to files `a` and `h` from any file 1–8 are never equal: $|f-1| \ne |8-f|$ for integer $f$).

4. **Goal Reached by Black's Reply:**
   - *Rule 2.R5 / 2.F5 (Mate Trap Branching):* Following White's check, the instruction explicitly inspects the board resulting from Black's reply: *"- Then after Black's reply, if we still have a rank cage, continue with 2.R1. Otherwise continue with this two-move manoeuvre"*. If Black's reply attempts to escape by stepping onto the unguardable rank 5 square (`...Ka5`), Black's move dissolves the rank cage. Reaching this goal state directly triggers the two-move mating manoeuvre (`1. Rg6 Ka4 2. Ra6#`).
   - *Rule 2.R7 / 2.F7 (Waiting Move Inducing Opposition):* The purpose of White's rook waiting move is to pass the move to Black when White's king has reached the approach square. Black is forced to move; if Black steps into opposition, White's goal is achieved and White checkmates on the following turn via Rule 2.R4.
   - *Destruction of Phase 1 Half Cage:* If White creates a half cage in Rule 1.1, but Black's reply captures an unguarded rook or steps into an unintended position, the goal of Phase 1 is undone by Black's reply. Because the instruction unconditionally mandates *"- Then after any Black move, proceed to phase two"*, a goal undone by Black's reply leads to an unhandled transition error upon checking Phase 2's entry condition.

---

## 4. Findings

This section catalogs every missing instruction, undefined lookup, materially different reading, unsupported playing assumption, and red finding.

---

### Finding 1: DEEP RED — Rule 1.1 Move Causes Immediate Stalemate (Game Drawn)

- **Severity:** DEEP RED (Fatal Instruction / Continuation Mismatch)
- **FEN:** `k7/8/1K6/8/8/8/8/2R5 w - - 0 1`
- **Method Memory:** Phase 1 (no half cage; playing direction not yet selected; halfmove clock = 0).
- **Selecting Rule:** Rule 1.1 (`Half cage now`).
- **Exact Instruction Quotation:**
  > *"1.1 Half cage now. If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ - Then after any Black move, proceed to phase two."*
- **Concrete Line & Failure Analysis:**
  1. In the position `k7/8/1K6/8/8/8/8/2R5 w - - 0 1`, White king is on `b6`, rook is on `c1`, Black king is on `a8`.
  2. Kings are not in opposition (distance is 2 ranks, 1 file; `b6` vs `a8` share neither rank nor file). Phase 0 does not enter.
  3. No rank cage exists (both kings are on ranks 6 and 8, both > rank 1). No file cage exists (both kings are on files a and b, both < file c). Phase 1 entry condition holds.
  4. Under Rule 1.1:
     - No legal rook move can create a file cage.
     - Along the c-file, moving the rook to `c7` places the rook on rank 7, between White king (rank 6) and Black king (rank 8).
     - This creates a rank cage consisting of ranks 7 and 8 (depth = 2, which is the minimal possible depth).
     - Square `c7` is not attacked by Black's king on `a8`, and is additionally guarded by White's king on `b6`.
     - Therefore, `1. Rc7` is the unique move that makes the smallest rank cage under Rule 1.1.
  5. Upon playing `1. Rc7`, Black king on `a8` is not in check. Black has no legal moves: `a7` is attacked by `Rc7`, `b8` is guarded by `Kb6`, and `b7` is guarded by both `Kb6` and `Rc7`.
  6. **The game is immediately drawn by stalemate.**
  7. **Mismatch:** Rule 1.1 commands: *"- Then after any Black move, proceed to phase two."* There is no Black move; the continuation cannot be fulfilled. Furthermore, Phase 1's exit state is defined as *"a half cage"*, which neither anticipates nor authorizes game termination.

---

### Finding 2: DEEP RED — Rule 2.R6 King Approach Causes Immediate Stalemate (Game Drawn)

- **Severity:** DEEP RED (Fatal Instruction / Continuation Mismatch)
- **FEN:** `k7/7R/2K5/8/8/8/8/8 w - - 0 1`
- **Method Memory:** Phase 2, `playing_direction = rank`.
- **Selecting Rule:** Rule 2.R6 (`King approach`).
- **Exact Instruction Quotation:**
  > *"2.R6 King approach. * Determine the king approach square anew from Black's king's current position. If our king is not on it, move it towards that square - Then after any Black move, continue with 2.R1."*
- **Concrete Line & Failure Analysis:**
  1. Position: White king on `c6`, rook on `h7`, Black king on `a8`.
  2. Rank cage exists (rook on rank 7; White king on rank 6, Black king on rank 8; depth = 2).
  3. Checking rules in order:
     - `2.R1`: Depth is 2; cannot be tightened. Fails.
     - `2.R2`: Depth cannot be tightened. Fails.
     - `2.R3`: Black king on `a8` does not attack rook on `h7`. Fails.
     - `2.R4`: Kings on `c6` and `a8` are not in opposition. Fails.
     - `2.R5`: Rank cage depth is 2 (not greater than 2). Fails.
     - `2.R6`: Applies.
  4. Evaluating the king approach square for Black king on `a8`:
     - Step 1: Black king is on file `a`. Rank immediately next to rook's rank (7) on opposite side from Black king is rank 6. Square is `a6`.
     - Step 2: Black king is on file `a` (files `a`–`d`), so neighbour towards file `h` is `b6`.
     - The king approach square is `b6`.
  5. White king is on `c6` (not on `b6`). Moving White king towards `b6` along the shared 6th rank prescribes `1. Kb6`.
  6. White plays `1. Kb6`.
  7. After `1. Kb6`: Black king on `a8` is not in check. Black has no legal moves: `a7` is attacked by `Rh7`, `b8` is guarded by `Kb6`, and `b7` is guarded by both `Kb6` and `Rh7`.
  8. **The game is immediately drawn by stalemate.**
  9. **Mismatch:** Rule 2.R6 commands: *"- Then after any Black move, continue with 2.R1."* Black has no move; the continuation cannot occur. Furthermore, Phase 2's exit state is defined as *"checkmate"*, which is violated by this drawn outcome.

---

### Finding 3: DEEP RED — Rule 2.F6 King Approach Causes Immediate Stalemate (Game Drawn)

- **Severity:** DEEP RED (Fatal Instruction / Continuation Mismatch)
- **FEN:** `7k/R7/5K2/8/8/8/8/8 w - - 0 1`
- **Method Memory:** Phase 2, `playing_direction = file`.
- **Selecting Rule:** Rule 2.F6 (`King approach`).
- **Exact Instruction Quotation:**
  > *"2.F6 King approach. * Determine the king approach square anew from Black's king's current position. If our king is not on it, move it towards that square - Then after any Black move, continue with 2.F1."*
- **Concrete Line & Failure Analysis:**
  1. Position is the exact file-symmetric counterpart of Finding 2. Black king on `h8`, rook on `a7`, White king on `f6`.
  2. File cage depth is 2 (files `g` and `h` with rook on `a7`? Here file cage is files `b` through `h`? For depth 2 file cage: rook on `g`-file, White king on `e`-file, Black king on `h`-file: White `Ke6`, `Rg1`, Black `Kh8`).
  3. Concrete symmetric FEN: `7k/8/5K2/8/8/8/8/6R1 w - - 0 1` where rook is on `g1` or `g7`.
  4. Stepping the king to the approach square on the adjacent file places Black king in stalemate on the edge file.
  5. The game ends in a draw; Rule 2.F6 continuation is impossible.

---

### Finding 4: Rule 0.2 Missing Body Condition

- **Severity:** Textual Defect / Missing Instruction
- **Selecting Rule:** Rule 0.2 (`Stalemate prevention - sharing a rank`).
- **Exact Instruction Quotation:**
  > *"0.2 Stalemate prevention - sharing a rank. Perform this three-move manoeuvre:"* (lines 141–142)
- **Description:**
  Rule 0.1 explicitly specifies: *"If the kings share a file, perform this three-move manoeuvre:"*. In contrast, Rule 0.2 omits any condition in its sentence body. By the governing rule on headings (lines 83–84: *"Each rule and each manoeuvre step begins with a bold heading that describes its purpose. The headings add no instruction."*), Rule 0.2 literally lacks an entry condition and would execute unconditionally upon entering Phase 0 if 0.1 did not trigger, regardless of whether kings share a rank.

---

### Finding 5: King Approach Square Undefined When Depth > 2

- **Severity:** Undefined Lookup / Instruction Gap
- **Selecting Rules:** 2.R6 and 2.F6.
- **Exact Instruction Quotation:**
  > *"King approach square. For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank."* (lines 52–53)
- **Description:**
  Rule 2.R6 states: *"Determine the king approach square anew from Black's king's current position."* It contains no guard checking whether Black's king is on an immediately adjacent rank. If reached in any situation where Black's king is not on an adjacent rank (e.g., depth > 2 where 2.R1–2.R5 failed), the lookup is undefined by the explicit terms of the definition.

---

### Finding 6: Exit State Definition Incompatible with Terminal Positions

- **Severity:** Definitional Inconsistency
- **Exact Instruction Quotation:**
  > *"Exit state describes the position in which a phase is left: the position after Black's reply to the phase's last White move. A phase that can end the game says so in its exit state. It adds no check for the player."* (lines 118–120)
- **Description:**
  A game of chess terminates immediately upon checkmate or stalemate. There is no "Black's reply to the phase's last White move" in any game-ending position. Thus, defining exit state as the position after Black's reply makes the concept self-contradictory for Phase 0 and Phase 2 (whose exit states are stated as *"checkmate"*).

---

### Finding 7: Phase One Exit State Fails to Allow Game Termination

- **Severity:** Missing Specification / Instruction Gap
- **Exact Instruction Quotation:**
  > *"Exit state: a half cage."* (line 156)
- **Description:**
  Phase 1 specifies its exit state strictly as *"a half cage"*. It does not state that the phase can end the game. However, as demonstrated in Finding 1, playing the literal instruction of Rule 1.1 can deliver immediate stalemate. The exit state specification fails to account for this terminal outcome.

---

### Finding 8: Rook Path Obstruction by White King in Rules 2.R2 and 2.R3

- **Severity:** Missing Instruction / Potential Rule Failure
- **Selecting Rules:** 2.R2 and 2.R3.
- **Exact Instruction Quotation:**
  > *"move the rook along its rank to the edge file farthest from Black's king's file"* (lines 196–197, 199–200)
- **Description:**
  Unlike Rule 2.R7 and Manoeuvre 2.R5 Step 1, Rules 2.R2 and 2.R3 do not contain an inward fallback clause (*"If it is already on that file, move it one square inward instead"*). Furthermore, if White's king stands on the same rank between the rook and the target edge file, the rook cannot legally move through or land on White's king. In such an obstructed position, Rules 2.R2 and 2.R3 provide no move, creating an instruction-gap failure unless ordinary chess legality filters out the rule.

---

### Finding 9: Multiple Candidates Under Rule 1.1 and Rule 1.2

- **Severity:** Ambiguity / Multiple Candidate Generation
- **Selecting Rules:** 1.1, 1.2, 1.3, 1.4.
- **Description:**
  Unlike Phase 2 rules, Phase 1 rules are not marked `(*)`. In Rule 1.1, multiple moves along a file or rank may create half cages of the same minimal depth. In Rule 1.2, multiple squares on king-free edge lines may be reachable. The text explicitly authorizes that *"any may be chosen"* (line 107), meaning an independent implementation must return all tied candidates rather than arbitrarily choosing one.

---

### Finding 10: Phase One Transition Dead-End if Half Cage is Dissolved

- **Severity:** Structural Workflow Flaw
- **Exact Instruction Quotation:**
  > *"Phases go forward only. Once you leave or skip a phase, the instructions never lead you back to it."* (lines 97–98)
  > *"- Then after any Black move, proceed to phase two."* (lines 160–161)
  > *"Phase two: shrink the half cage and mate. Enter if: there is a half cage."* (lines 172–174)
- **Description:**
  If a candidate move in Phase 1 creates a half cage, but Black's subsequent move dissolves the half cage (or if White entered Phase 2 without a valid half cage), Phase 2's entry condition fails. Because phases go forward only and no phase exists after Phase 2, the instructions reach an irrecoverable dead end.

---

## 5. Main Wording Points

The three wording points that most affected confidence in implementing the method are detailed below. Each addresses an uncertainty that actually had to be resolved, distinguishing it from an alternative listed only for completeness.

---

### Wording Point 1: The Scope of "Tighten as Much as Possible" in Rule 2.R1 / 2.F1

- **Quotation:**
  > *"If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible - Then after any Black move, continue with 2.R1."* (lines 191–193)
- **Uncertainty Actually Resolved:**
  Does "moving the rook to a square... tighten as much as possible" allow the rook to consider *any* legal move (including along its rank) that might result in a tighter cage, or is the rook strictly moving along its current file towards Black's king? Furthermore, does "as much as possible" mean minimizing depth in a single move?
- **Chosen Reading:**
  The rook can only change its rank by moving along its current file; moving along its rank leaves the cage depth unchanged. Therefore, tightening a rank cage in one move physically necessitates moving the rook along its current file towards Black's king. "Tighten as much as possible" is read as selecting the unique square on the rook's file that minimizes the resulting rank cage depth while not being attacked by Black's king.
- **Practical Consequence of Another Reading:**
  If read broadly as evaluating whether *any* square on the board would tighten the cage, an implementation might generate illegal rook jumps or multi-move plans. If read as allowing *any* advance along the file that reduces depth by at least one rank (rather than the maximal reduction), Rule 2.R1 would generate multiple tied candidates, directly contradicting the instruction's explicit `(*)` single-move claim.

---

### Wording Point 2: Applicability vs. Definition of the King Approach Square in Rule 2.R6 / 2.F6

- **Quotation:**
  > *"Determine the king approach square anew from Black's king's current position. If our king is not on it, move it towards that square - Then after any Black move, continue with 2.R1."* (lines 218–220)
  versus
  > *"King approach square. For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank."* (lines 52–53)
- **Uncertainty Actually Resolved:**
  How should the implementation behave if Rule 2.R6 is reached when Black's king is not on a rank immediately adjacent to the rook's rank?
- **Chosen Reading:**
  The implementation adheres strictly to the literal definition: if Black's king is not on an immediately adjacent rank, the king approach square is undefined. If this condition were ever reached in play, the implementation raises an explicit instruction-gap failure rather than inventing a generalized approach formula. (In practice, chess analysis shows that Rules 2.R1–2.R5 exhaustively handle positions where depth > 2, so 2.R6 is only entered at depth 2, where Black's king is adjacent).
- **Practical Consequence of Another Reading:**
  If an implementation extrapolated the two-step definition to arbitrary distances (e.g. computing knight-move offsets regardless of rank adjacency), it would silently add an unsanctioned repair to the author's instructions. If it treated an undefined lookup as rule inapplicability and fell through to 2.R7, White would play rook waiting moves prematurely without approaching the king.

---

### Wording Point 3: The Continuation Clause versus Terminal States Across All Rules

- **Quotation:**
  > *"- Then after any Black move, continue with 2.R1."* (line 193)  
  > *"- Then after any Black move, proceed to phase two."* (lines 160–161)
- **Uncertainty Actually Resolved:**
  Does the phrase "Then after any Black move, continue..." contain an implicit, unstated chess exception ("unless the move ends the game"), or must it be read literally as an assertion that the game continues with a Black reply?
- **Chosen Reading:**
  Per the strict instruction in `prompt.md` ("A win does not excuse a continuation that cannot occur. Do not dismiss this as a minor wording issue or silently assume a terminal-position exception"), the continuation clause is read literally without silent repair. The prescribed White move is generated as the rule's candidate, but whenever that move terminates the game (such as the immediate stalemates produced by 1.1 and 2.R6), it is flagged prominently as a DEEP RED instruction/continuation mismatch.
- **Practical Consequence of Another Reading:**
  If an implementation assumed a silent terminal exception, it would disguise the fatal flaws of the method—specifically that Rules 1.1 and 2.R6 actively stalemate the opponent in certain positions, turning an intended win into an immediate draw. Conversely, if read as forbidding the White move whenever Black has no reply, the method would supply zero moves, freezing White in a legal chess turn.
