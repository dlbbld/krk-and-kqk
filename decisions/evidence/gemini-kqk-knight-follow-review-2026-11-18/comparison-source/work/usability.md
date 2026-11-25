# Human Usability Assessment (Predictions Only)

> **Important methodological disclaimer:** No human players were tested in this review. AI execution and bounded game replays do **not** establish human usability. Every assessment of cognitive load, memorability, error likelihood, and wording simplicity below is explicitly marked as a **Prediction**.

---

## 0. Global Control-Flow and Memory Demands

- **Checks & calculations demanded:**
  - Identify whether a *quarter cage* exists (imagine the rectangular box between White's queen and a board corner; verify Black's king is inside it and off the queen's rank/file, and White's king is strictly outside the whole box — including its edges!).
  - Check whether the quarter cage is *valid* (queen not a knight's move from the box's corner) vs. *invalid* (2×3 or 3×2 box).
  - Track the phase-entry vs. rule-referral distinction: "proceed to phase P" requires checking entry conditions forward (`P -> P+1 -> ...`), whereas "continue with R" skips Phase `P`'s entry condition and checks rules sequentially from `R`.
- **Remembered facts demanded across moves:**
  - **Only one piece of explicit state** is strictly required across turns: the current continuation pointer (`proceed to phase P` or `continue with rule R`), because the current quarter cage, corner, and target cage can always be re-read from the board (and Phases go forward only).
  - Additionally, the player must memorize the 8-row **finishing table** (or its geometric pattern: lock squares are 1 rank/file in and 3 files/ranks from the corner, i.e., `d7`/`b5` for `a8`; support mating square is a knight's move from the corner on the *outside* of the one-line cage, i.e., `b6` for `d7`, `c7` for `b5`; mating square is diagonally adjacent to the corner, `b7`).
- **Predicted difficulty *(Prediction)*:**
  - **Prediction:** Tracking the phase number (1 → 2 → 3 → 4) is easy because phases never move backwards. However, remembering the exact distinction between "proceed to phase P" vs. "continue with R" and checking entry conditions before entering vs. skipping them is moderately unnatural for a casual human chess player.
  - **Prediction:** Memorizing the geometric pattern of lock/support/mating squares is much easier than memorizing 8 coordinate rows (`a8/d7/b6/b7`, etc.), especially once a human sees it as a 4-way board symmetry around the nearest corner.
- **Plausible human mistakes *(Prediction)*:**
  - **Prediction:** Forgetting that White's king standing *on the boundary* of the rectangle (same rank or file as the queen, between the queen and the corner's edge) invalidates the quarter cage ("outside the whole block").
  - **Prediction:** Treating a 2×2 box (`Qb7#` corner mate) or a 1-wide strip as invalid/valid incorrectly, or forgetting that an invalid cage is specifically the 2×3 / 3×2 stalemate-trap shape.

---

## 1. Phase One: Build a Quarter Cage (`1.1`, `1.2`, `1.3`)

- **Entry check:** Is there no quarter cage, or an invalid quarter cage?
- **Checks & calculations demanded:**
  - **1.1:** Search over all legal queen moves to squares either guarded by White's king or not attacked by Black's king, checking if the destination forms a *valid* quarter cage (Black's king strictly inside off Q's rank/file, White's king outside the whole box, Q not a knight's move from that corner). After playing it, check if it is checkmate; otherwise proceed to Phase 2 after Black's reply.
  - **1.2:** Check whether Q is neither in a corner nor on a *king-free edge line* (requiring scanning all 4 outer lines to see which have neither king, remembering corners belong to both incident outer lines). Move Q to any unattacked square on any king-free edge line (including corners). After Black's reply, re-check if a valid quarter cage now exists (`proceed to phase 2` vs. `continue with 1.1`).
  - **1.3:** Move Q to any unoccupied board corner not attacked by Black's king. Continue with `1.1`.
- **Remembered facts:**
  - Currently in Phase 1; after `1.2`, remember to re-check for a valid quarter cage after Black's reply; after `1.3`, go back to `1.1`.
- **Predicted difficulty *(Prediction)*:**
  - **Prediction:** *Moderate to high* in awkward positions where `1.1` fails (e.g., when White's king blocks the queen's rank/file/diagonal as in Game 1). Proving that *no* `1.1` move exists before dropping to `1.2` requires mentally scanning up to 27 queen destinations across 4 potential corners.
  - **Prediction:** Once `1.1` does apply (the common case), humans will find *some* valid quarter cage quickly since any one suffices.
- **Plausible human mistakes *(Prediction)*:**
  - **Prediction:** Moving to an *invalid* quarter cage (`c7` or `b6` against `a8`) in `1.1`, risking accidental stalemate (as seen in Game 2's starting position `k7/8/1K6/8/8/8/8/2Q5`).
  - **Prediction:** Missing a single subtle `1.1` diagonal move (e.g., a queen move to a square guarded by White's king!) and prematurely jumping to `1.2` or `1.3`.
  - **Prediction:** In `1.2`/`1.3`, accidentally using a square *guarded by White's king* that is *attacked by Black's king* (allowed in `1.1` and `2.1`, but literally disallowed in `1.2` and `1.3`).
  - **Prediction:** Misidentifying a corner as unavailable on a king-free edge line because a king stands elsewhere on the *other* edge line through that corner (the exact confusion addressed by the Note on lines 93–94).

---

## 2. Phase Two: Shrink the Quarter Cage as Much as Possible (`2.1`)

- **Entry check:** Is there a valid quarter cage AND can a legal queen move (to a square guarded by WK or not attacked by BK) make a *strictly smaller* valid quarter cage with the *same* corner?
- **Checks & calculations demanded:**
  - **2.1:** Identify the current quarter cage's corner and size (`width × height`). Evaluate candidate queen moves along rank, file, and both diagonals that keep the same corner, keep Black's king off Q's rank/file, keep WK outside, avoid knight's-move-from-corner invalid cages, and are guarded by WK or unattacked by BK. Multiply `width × height` for each candidate to find the global **minimum square count**. Check if the move produces checkmate; otherwise proceed to Phase 3 after Black's reply.
- **Remembered facts:**
  - The pre-move quarter cage corner and size (within the single turn's calculation); transition to Phase 3 after Black's reply (never repeat Phase 2).
- **Predicted difficulty *(Prediction)*:**
  - **Prediction:** *Highest single-move calculation burden of the entire method.* Comparing rectangular areas across rank, file, and diagonal shrinks (e.g., `3×6 = 18` vs. `4×5 = 20` vs. `5×3 = 15`, or spotting a tie like `4×5 = 20` vs. `5×4 = 20` in Game 3) requires mental multiplication across multiple lines in one turn.
- **Plausible human mistakes *(Prediction)*:**
  - **Prediction:** Eyeballing "visually smaller" or greedily pushing as far along one rank/file as possible, missing a diagonal move that yields a strictly smaller area (e.g., `4×3 = 12` diagonally vs. `3×6 = 18` along a rank).
  - **Prediction:** Forgetting to check whether a smaller cage is *invalid* (`2×3` / `3×2`), or forgetting to check a *king-guarded* square adjacent to Black's king (such as `Qb7+` in Game 2 move 3, or `Qb7#` in `k7/3Q4/1K6/8/8/8/8/8`).
  - **Prediction:** Trying to shrink *again* on the next turn instead of proceeding directly to Phase 3 (violating one-shot Phase 2).
  - **Prediction:** Skipping Phase 2 when starting in a target cage like `k7/3Q4/1K6/8/8/8/8/8`, not noticing that `Qb7#` is a smaller valid quarter cage (size `2×2 = 4 < 8`).

---

## 3. Phase Three: Reach the Target Cage (`3.1`–`3.6`)

- **Entry check:** Is there no target cage?
- **Checks & calculations demanded (checked in strict priority `3.1 → 3.6`):**
  - **3.1 (*):** Is Black's king in a board corner? If so, move Q to a queen cage lock square of that corner (`d7`/`b5` for `a8`, etc.) and jump to `4.1` after Black's reply.
  - **3.2 (*):** Is Q on an edge rank (rank 1 or 8) AND at knight distance from Black's king? If so, slide Q along its file to the symmetric knight-distance square on the other side of Black's king, then return to `3.1`.
  - **3.3 (*):** Is Q on an edge file (`a` or `h`) AND at knight distance from Black's king? If so, slide Q along its rank to knight distance from Black's king, then return to `3.1`.
  - **3.4:** Is Q *not* at knight distance AND can Q move to a knight-distance square keeping a valid quarter cage with the *same* corner? If so, play it; check *immediately after White's move* whether a target cage now exists (`continue with 4.1` vs. `continue with 3.1`).
  - **3.5 (*):** Is Q *at* knight distance AND can Q move to *another* knight-distance square keeping a valid quarter cage with the *same* corner? If so, play it; check *immediately after White's move* whether a target cage exists (`4.1` vs. `3.1`).
  - **3.6:** Otherwise, move White's king to any legal square outside the valid quarter cage, then return to `3.1`.
- **Remembered facts:**
  - Currently in Phase 3 (`3.1`), the 8 queen cage lock squares (or the `(3,1)`/`(1,3)` pattern from the corner), and after `3.4`/`3.5` whether the target cage was reached (to transition to `4.1` instead of `3.1`).
- **Predicted difficulty *(Prediction)*:**
  - **Prediction:** *Moderate overall, but easy once internalized.* Visually spotting knight distance ("L-shape" from Black's king) is fast for chess players, and `3.5` (*Follow*) is almost automatic ("mirror Black's king step diagonally/orthogonally to stay a knight's move away inside the same corner cage").
  - **Prediction:** The main friction in Phase 3 is remembering the **6-rule priority order** — especially checking `3.1` (corner finish) and `3.2`/`3.3` (edge inversions) *before* `3.4`/`3.5`, and remembering to pause on `3.6` when White's own king happens to occupy the follow square (as in Game 1 move 4, where `Kc5` blocks `Qc5`).
- **Plausible human mistakes *(Prediction)*:**
  - **Prediction:** In `3.4` or `3.5`, forgetting the "valid" check and stepping onto an invalid quarter cage square (`b6` or `c7` against `a8`), causing accidental stalemate if Black is in the corner.
  - **Prediction:** Overlooking `3.2` or `3.3` (edge inversion) when Q reaches rank 1/8 or file `a`/`h`, instead trying to play `3.5` (which fails) and needlessly dropping to `3.6` king waiting moves, or forgetting that `3.2`/`3.3` *changes* the quarter cage corner on the next turn.
  - **Prediction:** Missing that `3.4`/`3.5` already landed on a lock square (`d7`/`b5`), continuing with `3.1` instead of transitioning to `4.1` (though if they re-check `3.1`–`3.5`, they would risk moving the queen *off* the lock square!).
  - **Prediction:** In `3.6`, stepping White's king onto the boundary of the valid quarter cage (same rank or file as the queen), breaking the quarter cage.

---

## 4. Phase Four: Mate (`4.1`, `4.2`)

- **Entry check:** Is the target cage present? (Skipped when entered via `continue with 4.1` from `3.1`, `3.4`, `3.5`.)
- **Checks & calculations demanded:**
  - Identify the target cage's **support mating square** (from the table row matching the queen's lock square) and **mating square** (diagonally adjacent to the corner).
  - **4.1 (*):** If White's king is not on the support mating square:
    - If sharing the support square's rank or file, step 1 square along that line towards it.
    - Otherwise, step diagonally towards it; if that diagonal square is inside the valid quarter cage, instead take a straight step towards it staying outside the cage.
    - Repeat `4.1` after Black's reply.
  - **4.2 (*):** When White's king is on the support mating square, move the queen to the mating square (`Mate`).
- **Remembered facts:**
  - Currently in Phase 4 (`4.1`), plus the support mating square and mating square for the current target cage.
- **Predicted difficulty *(Prediction)*:**
  - **Prediction:** *Very low.* Once the target cage is set up, the queen never moves until the final mate, Black's king is confined to two corner/edge squares, and the king-march rule (`4.1`) is visually intuitive ("walk diagonally toward the support square, sidestepping around the queen's box if you bump into it, then mate on `b7`/`g7`/`b2`/`g2`").
- **Plausible human mistakes *(Prediction)*:**
  - **Prediction:** Picking the **wrong** support mating square for the corner (e.g., walking to `c7` instead of `b6` when the queen is on `d7`, or vice versa — confusing the two rows of the same corner in the table!). Walking to `c7` enters the `a8..d7` target cage!
  - **Prediction:** Forgetting to wait until the king *arrives* on the support mating square before playing `Qb7` (playing `Qb7+` one move early without king support, allowing `Kxb7`!).
  - **Prediction:** Missing the rare `4.1` detour when White's king stands at `e8` (for `(a8, d7)`, as in Game 4 move 3) or `a4` (for `(a8, b5)`), where the direct diagonal step hits the queen's own square (`d7`/`b5`) inside the cage.

---

## 5. Simpler Equivalent Wording and Rule Proposals *(Predictions; kept here rather than in `reading.md`)*

Every proposal below is a **Prediction** about human clarity and has **not** been tested with human players or exhaustively proved equivalent across all starting positions:

1. **Define the finishing squares geometrically instead of (or alongside) an 8-row coordinate table *(Prediction)*:**
   - *Proposal:* Define a **target cage** directly as "a 2×4 or 4×2 valid quarter cage", its **mating square** as the square diagonally next to the corner, and its **support mating square** as the square adjacent to the mating square on the *outside* of the target cage (a knight's move from the corner, away from the queen's edge).
   - *Why predicted simpler:* Eliminates four intermediate definitions (`one-rank`, `one-file`, `one-line`, `queen cage lock square of a one-line quarter cage`) and removes the 2×2 ambiguity noted in `reading.md` Finding F4.
2. **Define "edge rank" and "edge file" explicitly, and unify "attacked by Black's king" with "guarded by our king" *(Prediction)*:**
   - *Proposal:* Add one-line definitions for **edge rank** (rank 1 or rank 8), **edge file** (a-file or h-file), and **square attacked by Black's king** (a square next to Black's king, including diagonally).
   - *Why predicted simpler:* Removes minor terminology gaps without changing any rule behavior.
3. **Clarify the "guarded by our king" omission in Rules `1.2` and `1.3` *(Prediction)*:**
   - *Proposal:* Either explain in a Note why `1.2` and `1.3` require "not attacked by Black's king" (omitting "guarded by our king"), or harmonize them if the omission is unintentional (must be verified exhaustively before changing rules).
4. **Make Phase 1/2/3/4 termination and zero-candidate guarantees explicit *(Prediction)*:**
   - *Proposal:* Explicitly clarify whether any rule other than `1.1`, `2.1`, and `4.2` can ever deliver checkmate or stalemate, and replace the implicit Phase 1 Exit state vs. `1.2`/`1.3` asymmetry with explicit phrasing.
5. **Simplify Phase 2's area calculation visually *(Prediction)*:**
   - *Proposal:* In a Note, explain that a quarter cage's size is `(files from queen to corner) × (ranks from queen to corner)` and that you only need to compare the tightest legal square on each of the queen's 3–4 inward lines (rank, file, inward diagonal) rather than checking every intermediate square along a line.
   - *Why predicted simpler:* Cuts the number of squares a human mentally evaluates in Phase 2 from up to ~20 down to at most 3 candidate squares!

---

## 6. The Few Wording Points That Actually Affected Implementation Confidence

During literal implementation (`knight_follow.py`) and bounded verification (`check_games.py`, `erratum.md`), **only two** wording points genuinely forced an explicit design decision (matching `reading.md` Section 5, Points 1 and 2); a third point was clear in the text once line 12–13 ("Text introduced by **Note** provides explanation outside the playing instructions") was applied:

1. **Condition-holding rule with zero legal moves (lines 115–124):**
   - *Tension:* "use the first one that supplies a candidate" vs. "The instructions guarantee that a rule whose condition holds supplies at least one move."
   - *Decision taken in `knight_follow.py`:* Halt with a labelled `INSTRUCTION_GAP` whenever a non-existence `If` condition (`1.2`, `3.1`, `3.2`, `3.3`, `4.1`) or unconditional rule (`1.3`, `2.1`, `3.6`, `4.2`) yields 0 legal moves, rather than falling through to a later rule.
2. **Rules requiring a Black reply (`1.2`, `1.3`, `3.1`–`3.6`, `4.1`) without a checkmate/stalemate termination clause (lines 130–133, 141, 146–213):**
   - *Tension:* Only `1.1` (mate), `2.1` (mate), and `4.2` (mate) authorize stopping; stalemate is never mentioned anywhere, and Phase 1's Exit state mentions checkmate while `1.2` and `1.3` do not.
   - *Decision taken in `knight_follow.py`:* Never add an implicit terminal-position exception; inspect every literal candidate and flag `DEEP_RED_TERMINAL_MISMATCH` if White's move ends the game where a Black reply is required.
3. **Rule `3.1`'s literal wording vs. its Note (lines 12–13, 173–176) *(clear in text, verified in code)*:**
   - Line 173 omits "creates a target cage" and puts that claim only in the Note (lines 175–176). Implementing line 173 literally confirmed that direct `rule:3.1` evaluation on arbitrary legal `BK = a8` positions (`f5`, `d3`, `h4`) triggers `UNIQUENESS_CLAIM_VIOLATION` / `INSTRUCTION_GAP`, whereas all paths starting from `phase:1` in our bounded checks avoided those states (leaving full-domain reachability for the measurement stage).
