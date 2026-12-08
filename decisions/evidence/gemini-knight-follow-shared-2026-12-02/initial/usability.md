# Human Usability and Player-Burden Analysis (`KQK knight follow`)

> **Epistemic disclaimer:** AI play and programmatic execution of `selector.py` do **not** establish human usability, learnability, or error-free over-the-board play. Every statement below about human cognitive load, mental effort, plausible mistakes, and simpler wording or rule equivalents is explicitly marked **`[Prediction]`** as an unverified empirical hypothesis about human players.

---

## Cross-Phase Dispatch and State Tracking

- **Checks, calculations, and remembered facts demanded of a human player:**
  - **[Prediction]** Before Move 1, a human player must remember to start at Phase zero and cascade forward through phase entry conditions until one holds.
  - **[Prediction]** Between every White move and Black's reply, the player must retain not merely a phase number (`0`–`4`), but whether the next turn **proceeds to a phase** (requiring an entry-condition check that may skip one or more phases) or **continues with a specific rule** (bypassing the phase's entry condition).
- **Difficulty of keeping them in mind:**
  - **[Prediction]** Remembering which phase (`1`, `2`, `3`, or `4`) one is in is low-to-moderate load because the phases correspond to visible board milestones (valid cage -> knight distance -> target cage -> king walk), whereas distinguishing `"proceed to phase P"` from `"continue with P.1"` adds moderate procedural overhead when phases are skipped (`1.1 -> Phase 3/4` or `2.1/2.2 -> Phase 4`).
- **Plausible human mistakes:**
  - **[Prediction]** After `1.3` or `3.2`/`3.3`, a player who forgets `"without rechecking the phase's entry condition"` or re-runs earlier phases from scratch might accidentally re-enter an earlier phase or forget whether `3.4` already achieved the target cage before Black replied.
  - **[Prediction]** A player reading Phase two's Exit state (`"In that case, skip phase three and proceed to phase four"`) may treat Exit states as extra rules to check after every move, increasing mental bookkeeping even though the entry-condition cascade already handles it.
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Replacing the dual dispatch mechanism (`"proceed to phase P"` vs `"continue with P.1"`) inside Phases one–four with uniform board-driven phase entry—since Phase one's entry (`no valid quarter cage`), Phase three's entry (`no target cage`), and Phase four (`target cage exists`) already partition cage states cleanly, with only the Phase-two/Phase-three boundary (`2.1` after Black steps away from knight distance) needing a one-bit memory ("already reached knight distance once")—would reduce procedural state-tracking errors while permitting the exact same moves.

---

## Phase Zero: Corner Mate (`0.1`)

- **Checks, calculations, and remembered facts demanded of a human player:**
  - **[Prediction]** On Move 1 only, the player must check three conditions: (1) Black's king stands in a corner (`a1`, `h1`, `a8`, `h8`); (2) White's king stands adjacent (orthogonally or diagonally) to the unique square diagonally next to that corner (`b2`, `g2`, `b7`, `g7`); and (3) White's queen has an unobstructed line of sight to that square. No cross-turn memory is required because `0.1` ends the game immediately.
- **Difficulty of keeping them in mind:**
  - **[Prediction]** Very easy: KQK players already recognize supported `Qb7#`/`Qg7#`/`Qb2#`/`Qg2#` mate-in-one patterns visually in under a second.
- **Plausible human mistakes:**
  - **[Prediction]** Overlooking that White's own king stands on the ray blocking the queen from reaching `b7`/`g7`/`b2`/`g2`, or playing another immediate mate-in-one (such as back-rank `Qa8#`/`Qh1#`) that a human sees instantly even though Phase zero only checks diagonal corner mate.
- **Simpler equivalent wording or rule:**
  - **[Prediction]** `"Enter if: Black's king is in a corner and our queen can legally move to the diagonally adjacent square (`b2`, `g2`, `b7`, or `g7`) while our king stands next to that square"` states the concrete four squares directly, reducing mental coordinate translation for beginners.

---

## Phase One: Build a Valid Quarter Cage (`1.1`–`1.4`)

- **Checks, calculations, and remembered facts demanded of a human player:**
  - **[Prediction]** To check Phase one's entry condition and `1.1`, the player must visualize the closed rectangle from any candidate queen square $q'$ to the unique corner $C$ on Black's king's side of $q'$, verify that Black's king is strictly off $q'$'s rank and file, verify that White's king is **strictly outside** the entire rectangle (including its boundary rank and file through $q'$ and the board edges), verify that $q'$ is not one of the three forbidden stalemate/check squares near $C$ (e.g., `b7`, `b6`, `c7` for `a8`), and verify that $q'$ is either next to White's king or not next to Black's king.
  - **[Prediction]** In `1.2`, if no `1.1` move exists and the queen is on the interior $6\times 6$, the player must find an unattacked perimeter move, check after Black's reply whether a valid quarter cage now exists, and remember to go to Phase two if so or back to `1.1` if not.
  - **[Prediction]** In `1.3` and `1.4`, the player must move to an unattacked unoccupied corner and remember to resume at `1.1` after Black's reply.
- **Difficulty of keeping them in mind:**
  - **[Prediction]** Moderate-to-high in `1.1` (the highest geometric calculation burden in the method): testing all candidate queen moves across four rays and checking whether White's king lies on the boundary of the resulting rectangle $B(q', C)$ is error-prone when White's king stands between Black's king and a board edge.
- **Plausible human mistakes:**
  - **[Prediction]** Treating White's king on the queen's new rank or file segment (e.g. `WK = c6` with `WQ -> d3` and `C = a8`) as "outside" the cage when it actually lies inside the closed block `{a..d} x {3..8}` (which could allow Black's king to escape across the blocked line later).
  - **[Prediction]** Forgetting the three forbidden near-corner squares (`b7`, `b6`, `c7` for `a8`), especially `b6`/`c7`, and stalemating a cornered Black king on Move 1.
  - **[Prediction]** In `1.2`, moving the queen to an edge square next to Black's king because White's king guards it (conflating `1.2`'s `"that Black's king does not attack"` with `1.1`'s `"guarded by our king or ... not attacked by Black's king"`).
  - **[Prediction]** Falsely thinking `1.1` has no moves when only a long diagonal queen move across the board (such as `Qb7-g2` or `Qa7-g1`) separates the two kings, causing an unnecessary detour into `1.2` or `1.3`.
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Restating `"our king is outside the whole block"` operationally as: `"Draw the queen's rank and file as walls separating Black's king's quadrant (including its corner) from the rest of the board; our king must stand strictly on the other side of at least one of those two walls (never inside Black's quadrant and never on the wall segments bordering that quadrant)"` matches how human players visualize queen cutoffs much more directly than opposite-corner closed rectangles.
  - **[Prediction]** Explicitly naming the three excluded squares per corner as `"the $2\times 2$, $2\times 3$, and $3\times 2$ corner boxes"` (moving part of the Note into the main intuition) helps players remember why `b7`, `b6`, `c7` (and symmetric equivalents) are invalid.

---

## Phase Two: Establish Knight Distance (`2.1`–`2.2`)

- **Checks, calculations, and remembered facts demanded of a human player:**
  - **[Prediction]** On entry, the player must check both that the current valid quarter cage is not already a target cage (memorizing or looking up the 8 lock squares: `d7/b5`, `e7/g5`, `d2/b4`, `e2/g4`) and that the queen is not already a knight's move from Black's king.
  - **[Prediction]** In `2.1`, the player must identify the current cage corner $C$, locate the (at most two) squares a knight's move from Black's king on the $q'$-side that keep $C$ as the corner, and verify that moving the queen there is legal, avoids the 3 forbidden near-corner squares, and keeps White's king outside the new rectangle.
  - **[Prediction]** In `2.2`, when `2.1` has no move (e.g., Black's king is in the corner `a8`, or the knight-distance squares are unreachable or pull White's king into the block), the player must find a queen move onto a rank or file adjacent to Black's king that is safe (king-guarded or unattacked) and preserves a valid cage with the **same** corner $C$, then after Black's reply check whether the queen is now at knight distance (`proceed to phase three` vs `continue with 2.1`).
- **Difficulty of keeping them in mind:**
  - **[Prediction]** Moderate: `2.1` is intuitive ("jump to knight's-move opposition on the open side of Black's king"), whereas `2.2` requires combining four constraints simultaneously (adjacent rank/file to Black's king, queen safety, valid cage size, and White's king remaining outside with the **same** corner).
- **Plausible human mistakes:**
  - **[Prediction]** Moving the queen to a knight-distance square on the *wrong* side of Black's king, accidentally flipping the quarter cage corner or allowing White's king inside the new cage.
  - **[Prediction]** When Black's king is in `a8`, forgetting why `2.1` is unavailable and playing `Qc7` or `Qb6` by habit ("knight opposition!"), causing immediate stalemate.
  - **[Prediction]** After `2.2` plays `Qd7` against `Ka8` and Black replies `Kb8`, forgetting to check Phase three's entry condition (`there is no target cage`) and continuing to chase Black's king with `3.4` (`Qd7-c6`!) instead of entering Phase four—destroying the already-built target cage!
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Defining the 8 lock squares geometrically rather than only by an 8-row coordinate table—`"A queen cage lock square is a knight's move from the mating square away from the corner (`d7`/`b5` for `a8`, i.e., creating a $4\times 2$ or $2\times 4$ corner box)"`—makes target-cage recognition instant on any corner without coordinate memorization (`d7/b5/e7/g5/d2/b4/e2/g4`).
  - **[Prediction]** In `2.2`, adding `"After any Black move, if there is a target cage, proceed to phase four; otherwise if the queen is at knight distance, proceed to phase three; otherwise continue with 2.1"` aligns `2.2` visibly with Phase two's Exit state without requiring the player to trace forced-reply geometry.

---

## Phase Three: Follow at Knight Distance (`3.1`–`3.5`)

- **Checks, calculations, and remembered facts demanded of a human player:**
  - **[Prediction]** On every turn of Phase three, the player must check five rules strictly in order:
    1. `3.1`: Is Black's king in a corner? If so, move the queen to the reachable lock square of that corner ($4\times 2$ or $2\times 4$ box) and remember to go to `4.1`.
    2. `3.2` / `3.3`: Is the queen on rank `1`/`8` (`3.2`) or file `a`/`h` (`3.3`) **and** currently at knight distance from Black's king? If so, hop straight across Black's king along that same file (`3.2`) or rank (`3.3`) to the symmetric knight-distance square (which inverts the target corner!) and continue with `3.1`.
    3. `3.4`: Otherwise, move the queen to a knight-distance square keeping a valid quarter cage with the **same** corner; **immediately after moving the queen** (before Black replies!), check whether the cage is now a target cage ($4\times 2$ or $2\times 4$ box) and remember whether to go to `4.1` or `3.1` after Black's reply.
    4. `3.5`: If no `3.4` move exists (because White's king blocks/occupies the target square or would fall inside the shrunk cage), move White's king to any legal square outside the current valid quarter cage and continue with `3.1`.
- **Difficulty of keeping them in mind:**
  - **[Prediction]** Moderate overall, with one high-friction surprise: once in steady knight-follow rhythm (`3.4`), copying Black's king move at knight distance is famously easy for humans, **except** when the queen starts on an edge (`3.2`/`3.3`) or when White's own king gets in the way (`3.5`), or when Black steps into the corner (`3.1`).
- **Plausible human mistakes:**
  - **[Prediction]** **The classic KQK knight-follow stalemate blunder:** When Black's king steps into `a8` from `b7` (with `WQ = d6`), a human on autopilot in `3.4` copies Black's diagonal step (`Qd6-c7??` instead of `3.1`'s `Qd6-d7!`), giving immediate stalemate. Having `3.1` first prevents this *only* if the player remembers to check `3.1` before `3.4` on every move.
  - **[Prediction]** Missing `3.2`/`3.3` when Phase three is entered directly on Move 1 with the queen on an edge rank/file at knight distance, and playing a `3.4` move that keeps the old corner instead of inverting.
  - **[Prediction]** After `3.2` or `3.3` inverts the cage corner (say from `a8` to `a1`), mentally retaining the old corner `a8` on the next turn instead of switching to the new corner `a1`.
  - **[Prediction]** In `3.4`, forgetting to check immediately whether the queen just landed on a lock square (`d7`/`b5` etc.) and continuing at `3.1`/`3.4` on the next move (`Qd7-c6`), accidentally breaking out of the finished target cage!
  - **[Prediction]** In `3.5`, stepping White's king onto the queen's rank or file segment bordering the cage (thinking "on the fence is outside"), which actually steps *inside* the closed rectangle $B(Q, C)$.
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Checking `"If there is already a target cage, continue with 4.1"` at the **top of `3.1`** (or re-checking Phase three's entry condition `"Enter if: there is no target cage"` on every turn of Phase three!) eliminates the memory burden in `3.4` of having to check for a target cage *immediately after moving the queen* and hold two different continuation targets (`3.1` vs `4.1`) in working memory while waiting for Black's reply—because Black's reply can never create or destroy a target cage!

---

## Phase Four: Mate (`4.1`–`4.4`)

- **Checks, calculations, and remembered facts demanded of a human player:**
  - **[Prediction]** At each turn, the player must identify the target cage's corner $C$, its support mating square $S$ (two diagonal steps from $C$: `c6`, `f6`, `c3`, `f3`), and its mating square $M$ (diagonally next to $C$: `b7`, `g7`, `b2`, `g2`).
  - **[Prediction]** Check in strict order:
    1. `4.1`: Is our king on $S$? Move the queen to $M$ (mate).
    2. `4.2`: Is our king on the same rank or file as $S$? Step one square straight towards $S$.
    3. `4.3`: Is our king on the board edge **and** diagonally next to our queen (e.g., `Ke8` with `Qd7`, or `Ka4` with `Qb5`)? Step one square orthogonally inward off that edge (`Ke8-e7` or `Ka4-b4`).
    4. `4.4`: Otherwise, step one square diagonally closer to both $S$'s rank and $S$'s file.
- **Difficulty of keeping them in mind:**
  - **[Prediction]** Very low: walking the king to `c6`/`f6`/`c3`/`f3` while Black's king oscillates harmlessly between two squares (`a8 <-> b8` or `a8 <-> a7`) and then playing `Qb7#`/`Qg7#`/`Qb2#`/`Qg2#` is effortless for human players.
- **Plausible human mistakes:**
  - **[Prediction]** Walking the king along a shortest king path that steps *into* the cage or onto `d8`/`c7` instead of towards `c6` (for example `Ke8-d8` instead of `Ke8-e7`, blocking the queen's rank/file or letting Black's king escape)—though `4.2`–`4.4` themselves prevent this if followed literally, a human might treat Phase four casually as "just bring the king close and mate" and play an alternative king route (`Kf7-e7-d6` vs `Kf7-e6-d6`).
  - **[Prediction]** When our king reaches `c6` with Black's king on `b8` (`WQ = d7`), playing `Qd7-b8`? (impossible) or `Qd7-a7#` (which is also mate when `BK = a8`, say `Qd7-a8`? illegal, `Qd7-b7#` vs `Qb5-a7` when `BK = a8` and `WK = b6`), deviating from the prescribed `b7` mating square if relying on intuition rather than `4.1`.
- **Simpler equivalent wording or rule:**
  - **[Prediction]** Explaining `4.3` functionally—`"Walk our king one square closer to the support mating square (straight along its rank/file if aligned, otherwise diagonally towards it; if our queen occupies that diagonal square—which happens only when our king is on the edge next to the queen—step one square orthogonally off the edge to go around her)"`—makes `4.2`–`4.4` rememberable as a single intuitive rule ("walk straight/diagonally to `c6`, stepping inward off the edge if the queen is in the way") rather than three separate numbered sub-rules.
