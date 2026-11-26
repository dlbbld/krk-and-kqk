# Text Gaps and Instruction Audit (`method.md` and `companion/`)

This report addresses Task 4 by auditing the authoritative sections of **[method.md](file:///work/method.md)** (*"Definitions"*, *"How to follow the instructions"*, and *"Playing instructions"*, lines 31–221) against the non-authoritative sections (*"Plan of play"*, **Note** paragraphs, *"Explanations"*, *"Details and examples"*), **[companion/companion.md](file:///work/companion/companion.md)** (including all 17 PGNs and 26 SVGs), and the completed exhaustive measurement over all `144,508` legal starting positions and `285,848` reachable states (**[measurement.md](file:///work/measurement.md)**).

---

## 1. Needed Help

**Summary finding:** The authoritative *"Definitions"*, *"How to follow the instructions"*, and *"Playing instructions"* in **[method.md](file:///work/method.md#L31-L221)** were sufficient on their own to settle the implementation of **[kqk_method.py](file:///work/kqk_method.py)** everywhere. No passage in the definitions or playing instructions required disambiguation from the explanations, worked examples, or companion to decide what a rule means or which moves it permits.

Below we summarize the key boundary mechanisms verified directly from the authoritative wording:

1. **Inclusive quarter cage boundaries and uniqueness of the quarter cage corner (`1.1`, `2.1`, `2.2`, `3.4`, `3.5`, `4.1`):**
   - **Authoritative text ([method.md](file:///work/method.md#L48-L52)):**
     > *"Consider the rectangular blocks of board squares whose opposite corners are the queen's square and a board corner, including both. We call such a block a quarter cage when Black's king occupies a square of the block that is not on the queen's rank or file and our king is outside the whole block. The block's board corner is the quarter cage's corner."*
   - Because the block includes both the queen's rank/file and the corner's rank/file, White's king must stand strictly outside those boundary lines (`not in_rect_block(wk, wq, corner)`), and Black's king must stand strictly inside the queen's rank and file walls toward the corner. Consequently, at most one board corner $C \in \{\text{a1}, \text{h1}, \text{a8}, \text{h8}\}$ can be a quarter cage corner on any board, making *"the valid quarter cage"* and *"keeping a valid quarter cage with the same quarter cage corner"* uniquely defined from the board position alone.

2. **Phase entry and forward phase skipping when a later phase's goal is already met (`proceed to phase two` / `proceed to phase three`):**
   - **Authoritative text ([method.md](file:///work/method.md#L104-L107)):**
     > *"Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."*
   - Whether at move 1 (`START`), after `1.1` / `1.2` (`proceed to phase two`), or after `2.1` / `2.2` (`proceed to phase three`), checking the target phase's entry condition and advancing forward if it does not hold handles every case where a move (or Black's reply) simultaneously satisfies a later phase's goal (for example, `1.1` + Black's reply landing at knight distance and skipping Phase 2 into Phase 3, or `1.1` / `2.1` + Black's reply forming a target cage and skipping directly into Phase 4).

3. **Rule continuation without rechecking phase entry (`continue with X.Y`) and target occupancy in Phase 4 (`4.1` -> `4.2`):**
   - **Authoritative text ([method.md](file:///work/method.md#L112-L116), [method.md](file:///work/method.md#L209-L220)):**
     > *"When an instruction refers you to a rule, resume checking at the rule you are referred to, without rechecking the phase's entry condition. This applies both within the current phase and when a rule in the current phase refers you to a rule in a later phase. From there, check the rules in order and use the first one that supplies a candidate."*
   - When Phase 4 is entered or resumed at `4.1` with White's king already occupying the support mating square (either upon entering Phase 4, as in `1. Qd7+ Kb8 2. Qb7#` from `2k5/8/2K5/8/8/8/3Q4/8 w - - 0 1`, or on the turn after `4.1` stepped onto the support mating square), `4.1`'s condition (*"If our king is not on the support mating square"*) is false and evaluation advances immediately to `4.2` (*"Move the queen to the mating square. This is mate"*).

---

## 2. Contradictions

**Summary finding:** **None.** Across all sections of `method.md` (definitions, how to follow the instructions, playing instructions, notes, explanations, and all 18 worked examples) and all files in `companion/` (`companion.md`, 17 PGNs, 26 SVGs), there are zero contradictions.

---

## 3. Open Gaps

**Summary finding:** **None.** Exhaustive enumeration over all `144,508` legal KQK starting positions and all `285,848` reachable `(board, remembered_state)` states (**[measurement.md](file:///work/measurement.md)**, **[measurement-result/summary.json](file:///work/measurement-result/summary.json)**) confirms that:
- Every reachable state has a well-defined permitted move set (`0` instruction-gap results).
- Every rule marked `*` (`0.1`, `3.1`, `3.2`, `3.3`, `4.1`, `4.2`) supplies **exactly one** legal move in every reachable state where its condition holds (`0` one-move violations).
- No nonterminal rule (`1.1` through `4.1`) ever delivers checkmate or leaves Black without a legal move (`0` nonterminal checkmates, `0` stalemates), and every terminal rule (`0.1`, `4.2`) always delivers immediate checkmate.
- Every phase transition satisfies the phase's stated **Exit state** (`0` `DEEP RED — INSTRUCTION/CONTINUATION MISMATCH` findings).

---

## 4. Undefined or Inconsistent Terms

1. **`"edge rank"` and `"edge file"` ([method.md](file:///work/method.md#L188-L193), rules `3.2` and `3.3`):**
   - *Definitions -> Edges* ([method.md](file:///work/method.md#L89-L90)) defines **King-free edge line** (*"One of the four outer lines - rank 1, rank 8, the a-file or the h-file - with neither king standing on it. Each line includes its two corner squares"*), which names the four outer lines, while rules `3.2` and `3.3` use *"an edge rank"* (rank 1 or rank 8) and *"an edge file"* (the a-file or the h-file) without separate bold definitions.
2. **`"board corner"` / `"in a corner"` ([method.md](file:///work/method.md#L41), [method.md](file:///work/method.md#L49), [method.md](file:///work/method.md#L139), [method.md](file:///work/method.md#L154), [method.md](file:///work/method.md#L184)):**
   - *Definitions* defines **Free corner** (*"An unoccupied board corner"*), treating `"board corner"` / `"in a corner"` (`a1, h1, a8, h8`) as standard chess terminology.
3. **`"towards the support mating square"` ([method.md](file:///work/method.md#L212-L217), rule `4.1`):**
   - Used in its standard chessboard coordinate sense: a king step that reduces the rank difference, file difference, or both (diagonally) to the support mating square.
4. **Abbreviated terminology in `companion.md` vs. `method.md`:**
   - `companion.md` uses shorthand **"valid cage"** / **"cage"** for **"valid quarter cage"** / **"quarter cage"**, **"cage lock square"** for **"queen cage lock square"**, and **"king support mating square"** ([companion.md](file:///work/companion/companion.md#L20)) for **"support mating square"**.

---

## Separate Wording Proposals

1. **Explicitly define edge rank and edge file in *Definitions -> Edges* ([method.md](file:///work/method.md#L89)):**
   > **Edge rank and edge file.** The edge ranks are rank 1 and rank 8; the edge files are the a-file and the h-file. Together they are the four outer edge lines, each including its two corner squares.
2. **Make Card 3 of the overview table in `companion.md` ([companion.md](file:///work/companion/companion.md#L18)) explicitly note Black's reply (matching Card 2):**
   > *"After following, inversion and a return to knight distance, Qd7 reaches the cage lock square against Kb8, and Black replies ...Ka8. King support and mate follow."*
