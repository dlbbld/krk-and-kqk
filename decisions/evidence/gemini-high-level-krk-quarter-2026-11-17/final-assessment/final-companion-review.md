# Final Companion Review (`final-companion-review.md`)

## 1. Overview and Audit Scope

This report delivers the comprehensive review of `/work/companion/companion.md`, the 10 annotated games in `/work/companion/games/`, and the 47 SVG diagrams in `/work/companion/images/`, fulfilling **Task 3** of `/work/prompt.md`.

All preliminary observations from [`companion-review.md`](file:///work/companion-review.md) have been reassessed. Overstatements regarding diagram captions have been corrected to reflect their actual illustrative context. All proposed example positions and games have been strictly verified using our independent implementation ([`krk_method.py`](file:///work/krk_method.py)), and human-usability statements are explicitly identified as predictions.

---

## Part 1: Correctness

### 1.1 Scope of Verification
- **Checked completely:**
  1. **All 10 PGN games (`companion/games/*.pgn`)**: Replayed move-by-move from start `[FEN]` to checkmate. Verified White move legality, rule selection (`[%rule ...]`), phase numbers (`[%phase ...]`), alternative move sets, Black reply legality, forced-reply assertions, move counts, and checkmate detection.
  2. **All 47 SVG diagrams (`companion/images/*.svg`)**: Verified XML markup, piece positions, White move arrows, Black reply arrows (`data-uci`), cage shading, and target rings.
  3. **Companion text and captions (`companion/companion.md`)**: Checked piece coordinates, square names, cage areas (width $\times$ height), lock squares, and rule descriptions.
- **Checked against exhaustive results:**
  - The companion's claim in **The longest defence: 36 White moves** (`companion.md`, line 498) that 36 White moves is the maximum game permitted by the method has been verified against the exhaustive enumeration of all 175,168 legal starts. Exactly 36 is the global maximum.
- **Could not check:**
  - Human cognitive performance in unassisted over-the-board play.
  - External SVG rendering engines beyond standard XML geometry.

### 1.2 Replay Verification Summary Table

All 10 companion PGN games replay legally to checkmate with **100% agreement** on every White move, phase number, and rule selection:

| Game File | Event / Description | Moves | Terminating Rule | Checkmate Verified |
|---|---|---|---|---|
| `krk-quarter-illustrated-rank.pgn` | Game 1: Rank target cage | 19 | `5.R2(2)` (`19. Rf1#`) | Yes |
| `krk-quarter-illustrated-file.pgn` | Game 2: File target cage | 17 | `5.F2(2)` (`17. Ra6#`) | Yes |
| `krk-quarter-illustrated-c1.pgn` | Corner entry: 3-move manoeuvre | 3 | `1.1(3)` (`3. Ra3#`) | Yes |
| `krk-quarter-illustrated-c1-mate.pgn` | Corner entry: Direct rank mate | 1 | `1.1(1)` (`1. Rd1#`) | Yes |
| `krk-quarter-illustrated-b1.pgn` | Invalid $2 \times 2$ cage entry | 3 | `2.1(3)` (`3. Rc1#`) | Yes |
| `krk-quarter-illustrated-b3.pgn` | Invalid 1-line cage entry | 14 | `5.F2(2)` (`14. Ra6#`) | Yes |
| `krk-quarter-illustrated-b4.pgn` | Built cage already locked | 6 | `5.R1` (`6. Rc1#`) | Yes |
| `krk-quarter-illustrated-mr1.pgn` | Target cage entry: Rank mate | 1 | `5.R1` (`1. Rc1#`) | Yes |
| `krk-quarter-illustrated-mf1.pgn` | Target cage entry: File mate | 1 | `5.F1` (`1. Ra3#`) | Yes |
| `krk-quarter-illustrated-longest.pgn` | Longest defence | 36 | `5.R2(2)` (`36. Rf8#`) | Yes |

---

### 1.3 Recalibrated Findings on Captions and Diagram Conventions

1. **Target Ring Graphical Convention (`companion.md`, line 20 vs. Game 1 moves 3, 5, 10, 17)**:
   - *Preliminary Finding*: Noted that green target rings were missing on diagrams illustrating Rule `3.2`.
   - *Recalibration*: In Rule `3.2`, White's king moves directly onto the target square, marked by an orange move arrow. The omission of a green ring under the arrowhead is a graphical design choice to avoid clutter, not an error. Green rings are used when a target square is being approached or avoided from a distance (`3.3`, `4.R4`, `4.F4`).
   - *Status*: **Graphical convention** (clarification proposed).

2. **Overview 1 Caption on Guarded Rook (`companion.md`, line 18)**:
   - *Preliminary Finding*: Characterized line 18 (*"The guarded rook and the board edges define a rectangular cage"*) as a contradiction of `method.md`'s geometric definition.
   - *Recalibration*: Line 18 describes the position pictured in `overview-1.svg` (where the rook is guarded by White's king). It is an informal caption, not a mathematical definition overriding `method.md`.
   - *Status*: **Optional wording improvement** to prevent human reader misunderstanding.

3. **$2 \times 2$ Cage Shading in `b1-01.svg`**:
   - *Preliminary Finding*: Questioned the pale green shading on `a1–b2` in `b1-01.svg`.
   - *Recalibration*: The shading illustrates the invalid $2 \times 2$ block discussed in the accompanying text (*"The quarter cage of two times two squares is invalid..."*), helping the reader see why Phase 2 cannot proceed and must branch to `2.1`.
   - *Status*: **Illustrative diagram context**.

4. **Multi-Move Rule Labelling Discrepancy**:
   - In `companion.md` lines 510–511 (Rule Map table), the 3-move Corner mating task's first step (*"Prepare rook waiting move"*) and the 1-move alternative (*"Rank mate"*) are both labelled `1.1(1)`.
   - *Status*: **Verified editorial error** in the companion's table.

---

## Part 2: Coverage

### 2.1 What the Companion Covers
- All 5 phases are illustrated across complete games.
- Both target cage orientations are shown: Rank target cage (Game 1, `f2`/`g3`) and File target cage (Game 2, `b6`/`c7`).
- All 5 entry cases from the method document (c1, c1-mate, b1, b3, b4) and both target-cage direct entries (mr1, mf1) are provided with diagrams and PGN games.
- The global maximum game length (36 White moves) is demonstrated in `krk-quarter-illustrated-longest.pgn`.

### 2.2 What the Companion Omits or Illustrates Briefly
1. **Tied Choices**:
   - Over **60.6% of starting positions (106,256 starts)** have tied move choices at move 1.
   - The companion games follow almost exclusively single-move paths; tied choices under Rules `1.2`, `1.4`, `2.2`, `2.3`, and `3.4` are only briefly mentioned in comments without full branching illustrations.
2. **Divergent Black Replies**:
   - When White plays `3.2(1)` stepping onto a shrink target, Black often has multiple legal replies leading to different cage shrinking geometries. The companion games show only one Black reply per move.
3. **Corner Stalemate Avoidance in Phase 4/5**:
   - The companion does not highlight the crucial geometry preventing Black's king from being stalemated in the corner during Phase 4 and 5.
4. **Multiple Longest Starts**:
   - The companion implies that `7R/8/8/8/8/4k3/8/1K6 w - - 0 1` is *the* longest defence, omitting that **1,096 distinct starting positions** achieve the exact same 36-move maximum.

---

### 2.3 Proposed Concrete Example Positions (Verified by Independent Selector)

Every proposed position below has been tested and verified with [`krk_method.py`](file:///work/krk_method.py):

#### Example 1: Tied Choices under Rule 3.4
- **Starting FEN**: `8/8/8/8/8/2k5/1R6/K7 w - - 0 1`
  - White king `a1`, rook `b2`, Black king `c3`.
  - Resolved state: `MemoryState(kind='RULE', target='3.1')`.
  - **Verified Choices**:
    1. `a1b1` (Kb1) — Rule `3.4`, Phase 3.
    2. `a1a2` (Ka2) — Rule `3.4`, Phase 3.
  - Maximum length: $L(s) = 30$ White moves to checkmate under both choices.

#### Example 2: Tied Choices under Rule 1.2 (Building Quarter Cage)
- **Starting FEN**: `8/8/8/8/8/3k4/2R5/K7 w - - 0 1`
  - White king `a1`, rook `c2`, Black king `d3`.
  - Resolved state: `MemoryState(kind='RULE', target='1.1')`.
  - **Verified Choices**:
    1. `c2a2` (Ra2) — Rule `1.2`, Phase 1.
    2. `c2b2` (Rb2) — Rule `1.2`, Phase 1.
  - Maximum length: $L(s) = 33$ White moves to checkmate under both choices.

#### Example 3: Tied Choices under Rule 1.4 (Pre-Connection Rook Moves)
- **Starting FEN**: `8/8/8/8/8/2R5/8/K2k4 w - - 0 1`
  - White king `a1`, rook `c3`, Black king `d1`.
  - Resolved state: `MemoryState(kind='RULE', target='1.1')`.
  - **Verified Choices**:
    1. `c3a3` (Ra3) — Rule `1.4`, Phase 1.
    2. `c3b3` (Rb3) — Rule `1.4`, Phase 1.
  - Maximum length: $L(s) = 35$ White moves to checkmate under both choices.

#### Example 4: Tied Choices under Rule 2.2 (Phase 2 Cage Building)
- **Starting FEN**: `8/8/8/8/3k4/8/1K6/R7 w - - 0 1`
  - White king `b2`, rook `a1`, Black king `d4`.
  - Resolved state: `MemoryState(kind='RULE', target='2.1')`.
  - **Verified Choices**:
    1. `a1a3` (Ra3) — Rule `2.2`, Phase 2.
    2. `a1c1` (Rc1) — Rule `2.2`, Phase 2.
  - Maximum length: $L(s) = 29$ White moves to checkmate under both choices.

#### Example 5: Alternative 36-Move Longest Defence Starting Position
- **Starting FEN**: `8/8/8/8/8/3R4/8/1K2k3 w - - 0 1`
  - White king `b1`, rook `d3`, Black king `e1`.
  - Enters Phase 1, plays `1. Ra3 Kd2 2. Ra1 Kc3 3. Ra2 Kb3...`, terminating in checkmate on move 36 with `36. Rh6#` (Phase 5, Rule `5.F2(2)`).
  - Demonstrates that the 36-move maximum is also achieved when starting from a completely different quadrant and ending with a File target cage mate (`Rh6#`) rather than a Rank target cage mate (`Rf8#`).

---

## Part 3: Explanation and Pedagogical Assessment

*(Statements regarding human reader cognition are presented as predictions; computer execution is invariant to presentation style.)*

### 3.1 Captions That May Mislead Human Readers
1. **Rule 3.3 ("Stepping Aside")**:
   - *Caption text* (Game 1 move 2, line 68; Game 2 move 2, line 248): *"Step our king aside to a square that guards the rook, staying next to that same target."*
   - *Prediction*: A human reader might believe White can step to *any* adjacent square that guards the rook and touches the target. In reality, Rule `3.3` specifies an exact alternation between the rook's line and Black's king's line.
   - *Proposed wording*: *"Step our king along its rank or file between the rook's line and Black's king's line as prescribed by 3.3, keeping the rook guarded and staying next to the target."*

2. **Rule 3.1 ("Smallest Available Shrink")**:
   - *Caption text* (Game 1 move 8, line 112): *"This is the smallest available shrink: the rectangular block falls from 20 to 15 squares, including its boundaries."*
   - *Prediction*: A human reader could mistakenly consider a move that creates a $2 \times 2$ block or puts the rook on Black's line as a "smaller block". Rule `3.1` strictly requires a *valid* quarter cage.
   - *Proposed wording*: *"Move the rook to the guarded square that creates the smallest valid quarter cage with the same corner: the block falls from 20 to 15 squares."*

3. **Phase 4 Lock Squares Determination**:
   - *Caption text* (Game 1 move 13, line 160): Mentions lock squares `f2` and `g3` without explaining that they were fixed at Phase 4 entry.
   - *Prediction*: A reader might attempt to recalculate lock squares as the pieces move, which would disrupt Phase 4.
   - *Proposed wording*: *"Upon entering phase four, the rook lock square (f2) and king lock square (g3) are fixed for the remainder of the phase."*
