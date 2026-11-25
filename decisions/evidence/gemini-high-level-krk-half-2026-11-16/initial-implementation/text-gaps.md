# Review of Instruction Sufficiency and Text Gaps (`text-gaps.md`)

> **Checkpoint Status (Pre-Exhaustive Enumeration):**
> This report records incremental findings prior to launching the full exhaustive enumeration (`python3 /work/run_enumeration.py --full`). It distinguishes:
> - **Initial reading observations** from our fresh independent reading of `/work/method.md` and `/work/companion/`,
> - **Verified results** from replaying all 34 worked examples and 8 inline prose examples in `/work/method.md`, all 9 annotated games in `/work/companion/games/`, all 42 SVG diagrams in `/work/companion/images/`, and bounded smoke checks (`--smoke-limit 200`), and
> - **Items pending full exhaustive enumeration** across all legal KRK starting positions (to be finalized after the operational checkpoint).

---

## 1. Needed Help

The definitions and playing instructions in `/work/method.md` ("Definitions", lines 28–89; "How to follow the instructions", lines 90–134; and "Playing instructions", lines 135–268) were sufficient on their own to determine the implementation of every rule. No rule required importing logic from the Explanations or the companion to decide which moves are permitted.

Below we record three points where the terse wording of the playing instructions was cross-checked against the Explanations during initial reading, with both quotations and illustrative positions:

### 1.1 Meaning of *"make a half cage"* in Rule `1.1`
- **Status:** Initial reading observation; verified geometric invariant + confirmed by Explanations.
- **Playing instructions quotation (`/work/method.md`, lines 168–172):**
  > - **1.1 Half cage now.** If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ - Then after any Black move, proceed to phase two.
- **Explanations quotation (`/work/method.md`, lines 475–479):**
  > 1.1 describes what the eligible rook moves can make. It does not classify half cages already on the board: 1.1 starts without a half cage. One rook move changes only its rank or its file, so it cannot create both half cages from that start, and at most one move makes the smallest half cage in each direction.
- **Analysis and Position:**
  - At the initial entry to Phase 1 (`Enter if: there is no half cage`), no half cage exists on the board. When `1.2`, `1.3`, or `1.4` is played and control resumes at `1.1` (*"continue with 1.1"*, without rechecking Phase 1's entry condition), the rook stands on an outer edge line (`rank 1`, `rank 8`, `a-file`, or `h-file`) or a corner. Because no squares exist outside an outer edge line, a rook on an outer edge line can never separate the two kings, so no half cage can exist at the start of any turn that resumes at `1.1`. Thus *"make a half cage by moving to a square..."* simply means that in the position resulting from the rook move, a rank cage or file cage exists.
  - **Position:** `8/8/k7/8/2K5/8/8/3R4 w - - 0 1` (White king `c4`, White rook `d1`, Black king `a6`). Under `1.1`, `Rd5` makes the smallest rank cage (depth 4) and `Rb1` makes the smallest file cage (depth 2); both moves are permitted.

### 1.2 Meaning of *"but that square is attacked"* in Rules `2.R2` and `2.F2`
- **Status:** Initial reading observation; unambiguous in KRK and confirmed by Explanations.
- **Playing instructions quotation (`/work/method.md`, lines 202–208 and 236–242):**
  > - **2.R1 Tighten the rank cage.** \* If you can tighten the rank cage by moving the rook to a square Black's king does not attack, tighten as much as possible - Then after any Black move, continue with 2.R1.
  > - **2.R2 Tightening square attacked.** \* If moving the rook one square along its file towards Black's king would tighten the rank cage, but that square is attacked, move the rook along its rank to the edge file farthest from Black's king's file - Then after any Black move, continue with 2.R1.
- **Explanations quotation (`/work/method.md`, lines 598–600):**
  > The rook's one-square advance would tighten the rank cage, but Black's king attacks the destination.
- **Analysis and Position:**
  - While `2.R1` and `2.F1` write *"a square Black's king does not attack"*, `2.R2` and `2.F2` shorten this to *"but that square is attacked"*. Since Black's only piece in KRK is Black's king, "attacked" can only mean attacked by Black's king.
  - **Position:** `8/8/8/8/2k5/8/1R6/K7 w - - 0 1` (White king `a1`, White rook `b2`, Black king `c4`, following rank instructions). Moving one square along the b-file towards Black's king (`Rb3`) would tighten the rank cage from depth 7 to depth 6, but `b3` is attacked by Black's king on `c4`; `2.R2` selects `Rh2`.

### 1.3 Meaning of *"move it one square inward instead"* in Rules `2.R5(1)`, `2.R7`, `2.F5(1)`, and `2.F7`
- **Status:** Initial reading observation; settled by the definition of **Inward** and confirmed by Explanations.
- **Definitions and Playing instructions quotation (`/work/method.md`, lines 34–35 and 231–233):**
  > **Inward.** Away from the specified board edge or edges, towards the board's interior.
  > - **2.R7 Rook waiting move.** \* Move the rook along its rank to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead - Then after any Black move, continue with 2.R1.
- **Explanations quotation (`/work/method.md`, lines 768–775):**
  > Our king is on the target and the rook is already at the farthest permitted end. Its present square is not a move: use the next square in.
  > Following **rank instructions**. White king D1, White rook A2, Black king E3.
  > `[FEN "8/8/8/8/8/4k3/R7/3K4 w - - 0 1"]`.
  > White plays **Rb2**.
- **Analysis and Position:**
  - In `2.R5(1)` and `2.R7`, the specified board edge is *"that file"* (the edge file farthest from Black's king's file, `a` or `h`), and the rook moves along its rank one square away from that edge file (`a -> b` or `h -> g`). Symmetrically, in `2.F5(1)` and `2.F7`, the specified board edge is *"that rank"* (`1` or `8`), and the rook moves along its file one square away from that edge rank (`1 -> 2` or `8 -> 7`).

---

## 2. Contradictions

### 2.1 Agreement Between Instructions, Explanations, Worked Examples, and Companion Games
- **Verified result (pre-exhaustive checkpoint):** Across all 34 worked examples and 8 inline prose examples in `/work/method.md`, all 9 annotated games in `/work/companion/games/*.pgn`, and all 42 SVG diagrams in `/work/companion/images/*.svg`, there are **zero contradictions** regarding which moves the method permits, which rule selects each move, or which phase is active.

### 2.2 Internal Contradiction in Phase 1 Exit State and Rule Continuation Text (`1.1` and `1.3`) When Move 1 Is Immediate Checkmate
- **Status:** Verified finding on concrete legal starting positions (complete count across all starts pending post-checkpoint exhaustive enumeration).
- **Quotations (`/work/method.md`, lines 131–133, 165–179):**
  > **Exit state** describes the position in which a phase is left: the position after Black's reply to the phase's last White move. A phase that can end the game says so in its exit state. It adds no check for the player.
  >
  > ### Phase one: build a half cage
  > **Enter if:** there is no half cage.
  > **Exit state:** a half cage.
  > - **1.1 Half cage now.** If the rook can make a half cage by moving to a square that Black's king does not attack or that our king guards, make the smallest rank cage or the smallest file cage such a move can make. If both can be made, either may be chosen, even when their depths differ - Then after any Black move, proceed to phase two.
  > ...
  > - **1.3 Go to a corner.** If the rook is not in a corner, move it to a corner where Black's king does not attack it - Then after any Black move, continue with 1.1.
- **Contradiction and Verified Witness Positions:**
  1. **Phase 1 exit state claim vs. Phase 1 checkmates:** Line 132 states *"A phase that can end the game says so in its exit state"*, and Phase 1's exit state (line 167) is only `a half cage` (unlike Phase 0 and Phase 2, whose exit states are `checkmate`). Furthermore, the text of `1.1` and `1.3` unconditionally prescribes a Black reply and a continuation (*"Then after any Black move, proceed to phase two"* / *"Then after any Black move, continue with 1.1"*).
  2. **Witness 1 (Rule `1.1` delivering immediate checkmate):**
     - **FEN:** `7k/8/6K1/8/8/8/7R/8 w - - 0 1` (White king `g6`, White rook `h2`, Black king `h8`).
     - **Trace:** Phase 0 entry condition is false (`Kg6` and `kh8` are not in opposition). Phase 1 entry condition holds (no half cage exists). Under rule `1.1`, `Rh7#` moves the rook to `h7` (attacked by `kh8` but guarded by `Kg6`), creating a rank cage of depth 2 (`ranks 7–8`) and simultaneously delivering **checkmate** (`1. Rh7#`) in Phase 1 with no Black reply possible. (Symmetric equivalents also occur when `1.1` creates a depth-2 file cage that delivers checkmate, e.g., `7k/5K2/8/8/8/8/8/1R5 w - - 0 1` -> `1. Rg1#`.)
  3. **Witness 2 (Rule `1.3` delivering immediate checkmate without even building a half cage):**
     - **FEN:** `7k/8/6K1/8/8/8/8/6R1 w - - 0 1` (White king `g6`, White rook `g1`, Black king `h8`).
     - **Trace:** Phase 0 entry condition is false (`Kg6` and `kh8` are not in opposition). Phase 1 entry condition holds (no half cage exists). Rule `1.1` supplies no move because `Kg6` blocks `Rg7` (the only separating rank) and no file lies between `g` and `h`. Rule `1.2` does not apply because `Rg1` already stands on rank 1 (a king-free edge line). Rule `1.3` (*"If the rook is not in a corner, move it to a corner where Black's king does not attack it"*) permits `Ra1` and `Rh1#`. Selecting `1. Rh1#` ends the game by **checkmate** on move 1 inside Phase 1 under rule `1.3`.

---

## 3. Open Gaps

- **Pre-enumeration status:** Across all 34 worked examples, 8 inline prose examples, 9 companion games, and the 200-position bounded smoke check, **no open instruction gaps** (positions where the complete material leaves the permitted moves undetermined) have been found.
- **Structural invariant noted for exhaustive verification (`2.R6` and `2.F6`):**
  - The definition of **King approach square** (`/work/method.md`, lines 65–66 and 75–76) states: *"For rank play, this square is defined only when Black's king is on a rank immediately next to the rook's rank"* (and analogously for file play).
  - Rules `2.R6` and `2.F6` instruct: *"Determine the king approach square anew from Black's king's current position. If our king is not on it, move it towards that square"*.
  - In any position with an active rank cage (or file cage), White's king and Black's king are on opposite sides of the rook's rank (or file), so White's king never stands between the rook and Black's king's rank (or file). Consequently, if Black's king were two or more ranks (or files) away from the rook, advancing the rook one square towards Black's king would always be a legal move that tightens the half cage, causing either `2.R1`/`2.F1` (if unattacked) or `2.R2`/`2.F2` (if attacked) to trigger before `2.R6`/`2.F6` can be reached. Whether `2.R6` or `2.F6` is ever reached when the king approach square is undefined will be exhaustively verified across all reachable states in the full run.

---

## 4. Undefined or Inconsistent Terms

1. **"fence" / "rook fence" / "rank fence" / "file fence" (Companion vs. Method Document):**
   - `/work/companion/companion.md` and the PGN comments in `/work/companion/games/*.pgn` use the term **"fence"** throughout (e.g., *"Build a fence"*, *"only rank fence between the kings"*, *"while the rook holds its fence"*, *"Move along the fence"*).
   - The word *"fence"* never appears in `/work/method.md`, which defines only **rank cage**, **file cage**, and **half cage** (`/work/method.md`, lines 39–48). `/work/companion/companion.md` (line 11) bridges the two terms parenthetically: *"A rook fence (the rook's rank or file, which bounds the half cage) separates the kings."*
2. **"target" / "target rank" / "target file" / "approach or waiting target" (Explanations & Companion vs. Definitions & Playing Instructions):**
   - "Definitions" (`/work/method.md`, line 65) and "Playing instructions" (`2.R6` line 228, `2.F6` line 262) define and use the term **king approach square**.
   - "Explanations" (`/work/method.md`, lines 692–785 and 902–985) and `/work/companion/companion.md` (line 20) refer to this square as the **"target"**, **"rank-play target"**, **"file-play target"**, **"target rank"**, **"target file"**, or **"approach or waiting target"**, none of which is defined in "Definitions".
3. **"axis" / "playing axis" (Explanations & PGN Headers vs. Playing Instructions):**
   - "Playing instructions" (`/work/method.md`, lines 191–198) uses the term **playing direction** (*"rank play"* or *"file play"*).
   - "Explanations" (`/work/method.md`, lines 330, 394–400, 419, 472) and the companion PGN headers (`[StartingAxis "..."]`) call this the **"axis"** or **"playing axis"**.
4. **Step-Suffixed Rule Numbers `0.1(1)`–`0.1(3)`, `0.2(1)`–`0.2(3)`, `2.R5(1)`–`2.R5(2)`, `2.F5(1)`–`2.F5(2)` (Companion vs. Method Document):**
   - "How to follow the instructions" (`/work/method.md`, lines 99–103) states that `0.1`, `0.2`, `2.R5`, and `2.F5` are the rule numbers and that their numbered list items `1.`, `2.`, `3.` are *"the moves of a manoeuvre within their rule"*.
   - `/work/companion/companion.md` and `/work/companion/games/*.pgn` print parenthesized step suffixes (`0.1(1)`, `0.1(2)`, `0.1(3)`, `2.R5(1)`, `2.R5(2)`, etc.) in headings, `[%rule ...]` tags, and the Rule map table.

---

## Separate Short Wording Proposals for the Instructions

1. **Phase 1 Exit State and Rules `1.1` / `1.3` (`/work/method.md`, lines 167–179):**
   - Change **Exit state** of Phase 1 from `a half cage.` to:
     `a half cage, or checkmate.`
   - In `1.1` and `1.3`, qualify the continuation clause:
     `Then, if the move is not mate, after any Black move, proceed to phase two [or: continue with 1.1].`
2. **Rules `2.R2` and `2.F2` (`/work/method.md`, lines 206 and 240):**
   - Replace *"but that square is attacked"* with *"but Black's king attacks that square"* to match the explicit wording of `2.R1` and `2.F1`.
