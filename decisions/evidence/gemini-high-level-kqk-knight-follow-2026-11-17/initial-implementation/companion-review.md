# Illustrated Companion Review: KQK Knight Follow

This document reviews `/work/companion/companion.md`, its 10 annotated PGN games in `companion/games/`, and its 34 SVG diagrams in `companion/images/` against the formal method specified in `/work/method.md`.

---

## 1. Correctness

### 1.1 Game Replay and Rule Attribution
All 10 annotated PGN games in `companion/games/` were replayed move-by-move against the independent implementation:
1. `kqk-knight-follow-illustrated-follow.pgn` (12 White moves) - **100% matched.**
2. `kqk-knight-follow-illustrated-interior.pgn` (11 White moves) - **100% matched.**
3. `kqk-knight-follow-illustrated-edge-rank.pgn` (7 White moves) - **100% matched.**
4. `kqk-knight-follow-illustrated-edge-file.pgn` (7 White moves) - **100% matched.**
5. `kqk-knight-follow-illustrated-edge-file-follow.pgn` (7 White moves) - **100% matched.**
6. `kqk-knight-follow-illustrated-edge-line-cage.pgn` (12 White moves) - **100% matched.**
7. `kqk-knight-follow-illustrated-tied-shrink.pgn` (12 White moves) - **100% matched.**
8. `kqk-knight-follow-illustrated-shrink-first.pgn` (1 White move) - **100% matched.**
9. `kqk-knight-follow-illustrated-king-detour.pgn` (5 White moves) - **100% matched.**
10. `kqk-knight-follow-illustrated-longest.pgn` (32 White moves) - **100% matched.**

For every White move:
- The method permits the exact move played under the active remembered state.
- The rule label annotated in the PGN (`[%rule X.Y]`) exactly matches the rule selected by the method's priority ordering.
- Every Black reply is a legal chess move.
- Every game terminates in checkmate as claimed.

### 1.2 Verification of Commentary and Textual Claims
- **Cage Size Calculations:**
  - Game 1, Move 2: "e3 gives the smallest valid quarter cage available with the same corner a8, 30 squares instead of 48." (Verified: initial block $[0..7] \times [2..7] = 8 \times 6 = 48$; after Qe3, $[0..4] \times [2..7] = 5 \times 6 = 30$).
  - Game 1, Move 6: "After this move the valid quarter cage has 15 squares instead of 18." (Verified: from $6 \times 3 = 18$ to $5 \times 3 = 15$).
  - Game 2, Move 4: "c3 gives the smallest valid quarter cage available with the same corner h1, 18 squares instead of 24." (Verified: from $8 \times 3 = 24$ to $6 \times 3 = 18$).
  - Game 2, Move 7: "keeps its corner h1 and its 12 squares: three files and four ranks instead of four files and three ranks." (Verified: from $4 \times 3 = 12$ to $3 \times 4 = 12$).
  - Tied Shrink, Move 1: "Two moves make the smallest valid quarter cage available with the same corner, 42 squares each: Qb3 leaves ranks 3 to 8, and Qc2 leaves files c to h and ranks 2 to 8." (Verified: both yield exactly 42 squares).
- **Alternative Permitted Moves:**
  All commentary claims of alternative permitted moves (e.g. Game 1 Move 1: "Qf3 and Qg3 are also permitted"; Game 2 Move 5: "Kc4, Kc5, Kd5, Ke4 and Ke5 are permitted"; Longest Defence Move 2: "Qb1+, Qb7, Qc1, Qc6 and Qh2 are also permitted") were systematically verified against the implementation's permitted move generator. Every single alternative move listed is indeed legal and permitted by the corresponding rule.

### 1.3 Inspection of SVG Diagrams
All 34 SVG diagram files in `companion/images/` were inspected and parsed:
- **Board Placement:** The piece coordinates for White King, White Queen, and Black King match the positions in the corresponding games without exception.
- **Arrows:** White move arrows (`class="arrow"`, stroke `#bc6525`) and Black reply arrows (`class="black-reply"`, stroke `#326aa8`) correctly reflect the moves.
- **Pale Shading (`#c0d7d2` / `#e3eeeb`):** In all 34 diagrams, the shaded squares exactly match the rectangular block of the valid quarter cage.
- **Mating Diagrams:** In `follow-12.svg` and `interior-11.svg`, the mated Black king's square is highlighted in light orange (`#f8b878`) while the remaining cage squares retain cage shading, exactly matching the documented convention in `companion.md` line 20.
- **Support Mating Square Ring:** Green circles (`stroke="#256d68"`) correctly mark support mating squares `b6` and `f2` in all Phase 4 approach diagrams (`follow-08` through `follow-11`, `interior-09`, `interior-10`, `king-detour-01`).

### 1.4 Scope of Checking
- **Completely Checked:** Replay of all 10 PGNs; permitted moves and rule attribution at every turn; text claims regarding squares, cage sizes, and alternative moves; SVG XML structure, piece placement, arrows, circles, and shaded squares.
- **Partially Checked / Minor Notes:** Human visual rendering was checked via XML element geometry rather than raster rendering.

---

## 2. Coverage

### 2.1 Rule and Situation Coverage
The companion explicitly illustrates all 12 rules:
- **Phase 1 (Build):** 1.1 (Game 1 move 1), 1.2 (Game 2 move 1, Edge line cage move 1), 1.3 (Game 2 move 2, Longest move 1).
- **Phase 2 (Shrink):** 2.1 (Game 1 move 2, Game 2 move 4, Tied shrink move 1, Shrink first move 1).
- **Phase 3 (Follow / Target):** 3.1 (Game 2 move 8, Tied shrink move 5), 3.2 (Edge rank move 1), 3.3 (Edge file move 1), 3.4 (Game 1 move 5, Edge file follow move 2), 3.5 (Game 1 move 3), 3.6 (Game 2 move 5, Longest move 3).
- **Phase 4 (Mate):** 4.1 (Game 1 move 8, King detour move 1), 4.2 (Game 1 move 12, Game 2 move 11).

### 2.2 Gaps and Recommended Additional Examples
While rule coverage is complete across the 12 rules, the following situations are shown briefly or omitted:
1. **Invalid Quarter Cage Detection (Stalemate Traps):**
   - The companion discusses the $2 \times 3$ and $3 \times 2$ stalemate blocks in text tables, but no walkthrough shows White choosing between an invalid 6-square cage and a valid cage.
   - *Proposed Example:* Start `White Ke4, Qf3, Black Ka1` (White to move). Rule 3.4 permits restoring knight distance. Moving to `c2` or `b3` creates an invalid cage (stalemate), so only valid cage-preserving moves are permitted.
2. **Phase 1 Rule 1.2 Black Reply Branching:**
   - `edge-line-cage.pgn` shows Black playing `1... Kb4` (which establishes a valid cage and enters Phase 2). It notes in text that `1... Kd2` would leave no cage and continue with 1.1, but does not provide the game branch.
3. **White King Waiting Moves Under 3.6 Moving Away from Black:**
   - In Game 2 move 5, White plays `Ke4`, which steps towards Black. The method also permits `Kc4` and `Kc5` (stepping farther from Black). A game showing such a retreat would reassure human players that distance comparisons are unnecessary.

---

## 3. Explanation and Human Guidance

### 3.1 Potential Reader Misconceptions
1. **"Waiting target" caption wording:**
   - In `companion.md` line 20: *"A green ring marks the approach or waiting target only when that rule uses it."*
   - Rule 3.6 (King waiting move) does not specify or use a single target square (any square outside the cage is permitted). Readers looking for a green ring on Rule 3.6 diagrams may be confused by this phrasing.
   - *Proposed Wording:* *"A green ring marks the support mating square during the king's approach in Phase 4."*
2. **"One-rank" and "One-file" cage naming:**
   - As noted in `text-gaps.md`, calling a 2-rank block a "one-rank cage" can confuse readers unless they realize the name refers to the space left for the Black king.
   - *Proposed Wording:* Explicitly mention in the companion caption: *"A one-rank cage occupies two ranks (the queen's rank and Black's edge rank), confining Black to a single rank."*
3. **Target Cage Priority Over Phase 2:**
   - Readers seeing a target cage on the board might jump directly to Phase 4. `shrink-first.pgn` is an excellent counter-example showing Phase 2 priority (`Qb7#`). Highlighting this in the overview table would strengthen clarity.

*(Note: Observations regarding human interpretation are predictions based on text structure; algorithmic play follows the rules without cognitive bias).*
