# Instruction Sufficiency and Text-Gaps Report (`text-gaps.md`)

## 1. Needed Help

**Finding**: The definitions and playing instructions alone (`"Definitions"`, `"How to follow the instructions"`, and `"Playing instructions"` in [method.md](file:///work/method.md#L31-L330)) were **enough everywhere** to settle our implementation. At no point was it necessary to consult `"Explanations"` in `method.md` or `companion/companion.md` / `companion/games/` to decide what a rule means or which moves it permits.

Specifically, we verified across all 175,168 legal starting positions and all 176,672 reachable `(board, remembered_state)` states that even potential surface questions in the instructions resolve identically without external help:
- **Rule `3.4 King waiting move` ([method.md](file:///work/method.md#L203-L205))**: *"If the kings are in opposition, move our king out of opposition to the square next to the rook. Otherwise, move our king into opposition."* Whether *"next to the rook"* is read as Chebyshev distance 1 (matching *"Square guarded by our king. A square next to our king, including diagonally"*, line 40) or orthogonal adjacency (distance 1 along rank or file), geometric analysis and exhaustive verification confirm that in every reachable position where `3.4` applies with the kings in opposition, there is only **one** legal king move to a square within Chebyshev distance 1 of the rook, and that square is also orthogonally adjacent to the rook and out of opposition (for example, in `8/8/8/4K3/3R4/4k3/8/8 w - - 0 1`, `Kd5` is the unique legal king move within Chebyshev distance 1 of `d4`, because `e4` is attacked by `Ke3` and `d4` is occupied by the rook).
- **Rule `3.1` and `3.2` one-line check timing ([method.md](file:///work/method.md#L185-L187), [L196-L198](file:///work/method.md#L196-L198))**: *"Immediately after moving the rook, check whether there is a one-line quarter cage. If so, proceed to phase four after Black's reply."* Checking whether a one-line quarter cage exists immediately after the rook move (before Black's reply) vs after Black's reply is invariant across 100% of reachable positions because Black's king cannot cross the rook's rank or file on its legal reply.

---

## 2. Contradictions

Below is every contradiction found between the playing instructions ([method.md](file:///work/method.md#L31-L330)), the explanations ([method.md](file:///work/method.md#L331-L384)), and the companion ([companion.md](file:///work/companion/companion.md), `companion/games/*.pgn`, `companion/images/*.svg`), with quotations and concrete positions. In all cases our implementation followed the playing instructions.

### 2.1 Companion PGN Comments for Rule `3.4` (`"into opposition on e7"`) vs Playing Instructions Rule `3.4`
- **Playing Instructions ([method.md](file:///work/method.md#L203-L205))**:
  > `- **3.4 King waiting move.** * If the kings are in opposition, move our king out of opposition to the square next to the rook. Otherwise, move our king into opposition. Then after any Black move, continue with 3.1.`
- **Companion PGN ([krk-quarter-illustrated-longest.pgn](file:///work/companion/games/krk-quarter-illustrated-longest.pgn#L20-L75), moves 4, 7, 10, 13, 16, 19, 22, 25, and 28)**:
  > `3... Kb3 4. Ka1`
  > `{ [%rule 3.4] [%phase 3] Black attacks the king shrink target next to our king. The kings are not in opposition: step our king into opposition on e7. }`
  *(The identical claim `"step our king into opposition on e7"` is repeated on `7. Ka3`, `10. Kb2`, `13. Kb4`, `16. Kc3`, `19. Kc5`, `22. Kd4`, `25. Kd6`, and `28. Ke5`.)*
- **Concrete Position**: `8/8/8/8/8/1k6/R7/1K6 w - - 0 1` (position before move `4. Ka1` of `krk-quarter-illustrated-longest.pgn`: White `Kb1, Ra2`; Black `Kb3`).
- **Nature of Contradiction**: Under Rule `3.4`, the unique legal move that puts White's king into opposition with Black's king on `b3` is `4. Ka1` (stepping onto `a1`, not `e7`). The PGN comment contradicts both the position and the move played by naming `e7` on nine different moves where the opposition square is `a1`, `a3`, `b2`, `b4`, `c3`, `c5`, `d4`, `d6`, and `e5`.

### 2.2 Companion Diagram Key (`"A green ring marks the king shrink target when the rule uses it"`) vs Playing Instructions Phase 3 and Companion SVG Diagrams
- **Playing Instructions ([method.md](file:///work/method.md#L180-L205))**:
  > `Before checking rules 3.2 and 3.3, determine the king shrink targets from the rook's current square.`
  > `- **3.2 Shrink with king and rook.** If our king can move to a king shrink target, perform this two-move manoeuvre:`
  > `  1. **King to shrink target.** Move our king to the king shrink target. *`
  > `- **3.3 Approach.** If our king is at king distance two from both king shrink targets, move our king along its rank onto the rook's file, or along its file onto the rook's rank.`
  > `- **3.4 King waiting move.** * If the kings are in opposition, move our king out of opposition to the square next to the rook. Otherwise, move our king into opposition.`
- **Companion Text ([companion.md](file:///work/companion/companion.md#L20))**:
  > `A green ring marks the king shrink target when the rule uses it.`
- **Companion SVG Diagrams**:
  - [krk-quarter-illustrated-complete-rank-07.svg](file:///work/companion/images/krk-quarter-illustrated-complete-rank-07.svg) (Game 1, move `7. Ke4`, Rule `3.2`), [complete-rank-09.svg](file:///work/companion/images/krk-quarter-illustrated-complete-rank-09.svg) (Game 1, move `9. Ke3`, Rule `3.2`), [complete-rank-06.svg](file:///work/companion/images/krk-quarter-illustrated-complete-rank-06.svg) (Game 1, move `6. Kd5`, Rule `3.3`), and the corresponding Game 2 diagrams (`complete-file-06.svg`, `-07.svg`, `-09.svg`) contain **no** green ring (`<circle ... stroke="#256d68" />`).
  - [krk-quarter-illustrated-complete-rank-04.svg](file:///work/companion/images/krk-quarter-illustrated-complete-rank-04.svg) (Game 1, move `4. Kc5`, Rule `3.4`) and [complete-file-04.svg](file:///work/companion/images/krk-quarter-illustrated-complete-file-04.svg) (Game 2, move `4. Ke3`, Rule `3.4`) **do** contain a green ring on `d4`.
- **Concrete Position**: `8/8/8/3K4/3R4/8/8/4k3 w - - 0 1` (Game 1, move 7: White `Kd5, Rd4`; Black `Ke1`, where Rule `3.2` moves `7. Ke4` onto the king shrink target `e4`, yet `complete-rank-07.svg` has no green ring) vs `8/8/8/3K4/2R5/3k4/8/8 w - - 0 1` (Game 1, move 4: White `Kd5, Rc4`; Black `Kd3`, where Rule `3.4` moves `4. Kc5`, yet `complete-rank-04.svg` draws a green ring on `d4`).
- **Nature of Contradiction**: In `method.md`, rules `3.2` and `3.3` are the rules that use the king shrink targets, while rule `3.4` does not mention king shrink targets. In the companion SVGs, the green ring is omitted on all `3.2` and `3.3` diagrams and drawn only on the `3.4` diagrams.

### 2.3 Companion Captions for Rule `4.R4` / `4.F4` vs Playing Instructions Rule `4.R4` / `4.F4`
- **Playing Instructions ([method.md](file:///work/method.md#L232-L239))**:
  > `- **4.R4 Approach the king cage lock square.** *`
  > `  - If our king is on the king cage lock square's rank, move our king one square along that rank towards the king cage lock square.`
  > `  - Otherwise, if our king is on the rook's rank, move our king diagonally to the square that guards the rook and is outside the valid quarter cage.`
  > `  - Otherwise, move our king one square along its file onto the rook's rank.`
- **Companion Text ([companion.md](file:///work/companion/companion.md#L162), [L182](file:///work/companion/companion.md#L182))**:
  > Move 13 (`13. Ke3`, Rule `4.R4`): `Approach the fixed king cage lock square g3. From d3, step along the rank to e3, onto the rook's file. Keep guarding the rook.`
  > Move 15 (`15. Kf3`, Rule `4.R4`): `The king cage lock square is g3. From e3, step along the rank to f3, onto the rook's file, keeping the rook guarded.`
  *(Symmetrically in Game 2 moves 13 and 15, [companion.md](file:///work/companion/companion.md#L350), [L370](file:///work/companion/companion.md#L370): `"From c4, step along the file to c5, onto the rook's rank"` and `"From c5, step along the file to c6, onto the rook's rank"` under `4.F4`.)*
- **Concrete Position**: `8/8/8/8/8/3K4/4R3/6k1 w - - 0 1` (Game 1, move 13: White `Kd3, Re2`; Black `Kg1`; lock squares `f2, g3`) and `8/8/8/8/8/4K3/4R3/5k2 w - - 0 1` (`krk-quarter-illustrated-rank.pgn`, move 15: White `Ke3, Re2`; Black `Kf1`; lock squares `f2, g3`).
- **Nature of Contradiction**: When our king is on rank 3 (the rank of the king cage lock square `g3`), the first bullet of `4.R4` applies (*"move our king one square along that rank towards the king cage lock square"*), which does not move `"onto the rook's file"` as a rule condition — indeed, in `krk-quarter-illustrated-rank.pgn` move 15 (`8/8/8/8/8/4K3/4R3/5k2 w - - 0 1`), our king on `e3` is **already** on the rook's file (`Re2`), and `4.R4` moves `15. Kf3` **off** the rook's file towards `g3`! The companion captions on Game 1 moves 13 & 15 (and Game 2 moves 13 & 15) state the criterion from the third bullet of `4.F4` / `4.R4` instead of the first bullet.

### 2.4 Companion Overview Statement on Keeping the Rook Guarded vs Playing Instructions Note and Rule `2.1`
- **Playing Instructions ([method.md](file:///work/method.md#L28-L29), [L162-L163](file:///work/method.md#L162-L163), [L294-L303](file:///work/method.md#L294-L303))**:
  > `**Note:** Once our king and rook are connected, they stay connected, except during the rare corner start mate and on the mating move of phase five.`
  > `- **2.1 Rare corner start.** If Black's king is in a corner and the kings are in opposition, perform the rare corner start mate.`
- **Companion Text ([companion.md](file:///work/companion/companion.md#L11))**:
  > `First connect the king and rook: our king guards the rook. This guard is the central feature of the cage play. Keep the rook guarded while building and reducing the cage and preparing the final mate.`
- **Concrete Position**: `8/8/8/8/8/K7/1R6/k7 w - - 0 1` (`krk-quarter-illustrated-b1.pgn`: White `Ka3, Rb2`; Black `Ka1`, in Phase 2 where the pieces are already connected, and `2.1` plays `1. Rc2 Kb1 2. Rc3 Ka1 3. Rc1#`; on move `2. Rc3`, the rook moves to `c3`, which is at distance 2 from `Ka3` and therefore **not** guarded by our king while preparing the final mate).

---

## 3. Open Gaps

**Finding**: **None (`0`)**. The complete material leaves **no** position or permitted move undetermined. Across all 175,168 legal starting positions and all 176,672 reachable states, the playing instructions supply a well-defined, non-empty set of legal moves at every turn and force checkmate within at most 36 White moves under every choice and legal Black reply.

---

## 4. Undefined or Inconsistent Terms

1. **`"next to"` vs `"next to ..., including diagonally"` vs `"diagonally next to"`**
   - In `Definitions` ([method.md](file:///work/method.md#L40-L44)), the text defines:
     - *"Square guarded by our king. A square next to our king, including diagonally."*
     - *"Square attacked by Black's king. A square next to Black's king, including diagonally."*
   - In `Playing instructions`, Rule `2.3` ([method.md](file:///work/method.md#L167-L168)) writes *"a square diagonally next to our king"*, whereas Rule `3.4` ([method.md](file:///work/method.md#L203-L204)) writes *"move our king out of opposition to the square next to the rook"* without specifying whether *"next to"* includes diagonal adjacency (i.e. *"a square guarded by our king"* / Chebyshev distance 1) or means orthogonal adjacency (sharing a rank or file at distance 1). Although both readings select the exact same unique square whenever `3.4` is reached, *"next to"* is used both with and without modifiers.

2. **`"a king shrink target"` vs `"the king shrink target"` in Rule `3.2` ([method.md](file:///work/method.md#L73-L75), [L188-L191](file:///work/method.md#L188-L191))**
   - `Definitions` defines **two** king shrink targets for any valid quarter cage (*"They are the two squares next to the rook towards the quarter cage's corner: one on the rook's file and one on the rook's rank"*).
   - Rule `3.2` says: *"If our king can move to **a** king shrink target, perform this two-move manoeuvre: 1. King to shrink target. Move our king to **the** king shrink target. \*"*. Because our king is outside the quarter cage, it can be adjacent to at most one of the two shrink targets, so the target is unique in practice, but switching from indefinite *"a king shrink target"* to definite *"the king shrink target"* without *"that"* leaves the antecedent implicit.

3. **`"One-rank quarter cage"` / `"One-file quarter cage"` for a two-rank / two-file block ([method.md](file:///work/method.md#L65-L69))**
   - A *quarter cage* is defined to **include** the rook's rank and file (*"whose opposite corners are the rook's square and a board corner, including both"*, lines 50–51). Consequently, a *one-rank quarter cage* is defined as *"A valid quarter cage whose squares are contained on exactly two ranks"* (and a *one-file quarter cage* on *"exactly two files"*). While formally defined in `Definitions`, the term `"one-rank"` refers to the single rank left to Black's king (excluding the rook's boundary rank), whereas `"quarter cage"` and `"quarter cage size"` include the rook's boundary rank.

4. **Terminology differences between `method.md` and `companion.md`**
   - **`"valid quarter cage"` vs `"valid cage"` / `"guarded cage"`**: `method.md` defines and uses *"quarter cage"* and *"valid quarter cage"*, whereas `companion.md` shortens these to *"cage"* / *"valid cage"* and in line 456 uses the undefined term *"guarded cage"* (*"1.2: build a guarded cage directly"*).
   - **`"shared line"`**: Used in the bold heading of Rule `2.3` (*"2.3 Step the rook off the shared line"*, [method.md](file:///work/method.md#L167), where line 99 states that headings add no instruction) and throughout `companion.md` (lines 18, 24, 48, 52, 236, 240), but never defined in `Definitions`.
   - **Manoeuvre rule numbering (`3.2` vs `3.2(2)`, `5.R2` vs `5.R2(2)`, `1.1` vs `1.1(1..3)`, `2.1` vs `2.1(1..3)`)**: `method.md` (lines 101–104) defines `1.1`, `2.1`, `3.2`, `5.R2`, and `5.F2` as the rule numbers and `1., 2., 3.` as manoeuvre step numbers, whereas `companion.md` and `companion/games/*.pgn` format step numbers as part of the rule identifier (`1.1(1)`, `3.2(2)`, `5.R2(2)`, etc.).

---

## Separate Wording Proposals for the Instructions

1. **In `Definitions — Distances and squares` ([method.md](file:///work/method.md#L40-L47))**:
   - Define `"Guarded by our king"` symmetrically for pieces and squares, or use it in Rule `3.4`:
     > **3.4 King waiting move.** \* If the kings are in opposition, move our king out of opposition to the square guarding the rook. Otherwise, move our king into opposition. Then after any Black move, continue with 3.1.
2. **In Rule `3.2` step 1 ([method.md](file:///work/method.md#L188-L191))**:
   - Replace `"the king shrink target"` with `"that king shrink target"`:
     > 1. **King to shrink target.** Move our king to that king shrink target. \*
