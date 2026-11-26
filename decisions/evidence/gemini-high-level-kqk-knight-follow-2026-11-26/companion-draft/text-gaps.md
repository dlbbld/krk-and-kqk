# Text Gaps and Instruction Audit (`method.md` and `companion/`)

This report addresses Task 4 by auditing the authoritative sections of **[method.md](file:///work/method.md)** (*"Definitions"*, *"How to follow the instructions"*, and *"Playing instructions"*, lines 31–221) against the non-authoritative sections (*"Plan of play"*, **Note** paragraphs, *"Explanations"*, *"Details and examples"*) and **[companion/companion.md](file:///work/companion/companion.md)** (including all 17 PGNs in `companion/games/` and 26 SVGs in `companion/images/`).

---

## 1. Needed Help

**Summary finding:** The authoritative *"Definitions"*, *"How to follow the instructions"*, and *"Playing instructions"* in **[method.md](file:///work/method.md#L31-L221)** were sufficient on their own to determine the implementation of **[kqk_method.py](file:///work/kqk_method.py)** everywhere. No ambiguity in the authoritative rules required consulting the explanations, worked examples, or companion to decide which moves a rule permits or how phase/rule continuations proceed.

Below we record the boundary cases and structural points that were audited in the authoritative text and cross-checked against the explanations and companion:

1. **Uniqueness of the quarter cage corner and *"keeping a valid quarter cage with the same quarter cage corner"* (`2.1`, `2.2`, `3.4`):**
   - **Authoritative text ([method.md](file:///work/method.md#L48-L52), [method.md](file:///work/method.md#L170-L177), [method.md](file:///work/method.md#L194-L198)):**
     > *"Consider the rectangular blocks of board squares whose opposite corners are the queen's square and a board corner, including both. We call such a block a quarter cage when Black's king occupies a square of the block that is not on the queen's rank or file and our king is outside the whole block. The block's board corner is the quarter cage's corner."*
   - **Boundary audit:** Because Black's king is strictly between the queen's rank/file and the corner's rank/file, at most one board corner $C \in \{\text{a1}, \text{h1}, \text{a8}, \text{h8}\}$ can form a quarter cage in any legal position. Thus *"keeping a valid quarter cage with the same quarter cage corner"* is a purely geometric comparison between the unique valid quarter cage corner before White's move and the unique valid quarter cage corner after White's move; the player does not need to store the corner in separate memory across turns.
   - **Representative position:** `8/8/8/2k5/8/1Q6/3K4/8 w - - 0 1` (White `Kd2, Qb3`; Black `kc5`, in Phase 3: the valid quarter cage corner is `h8`; `3.4` permits `Qa4`, keeping corner `h8`, and excludes `Qd3`, which would change the corner to `a8`, matching [method.md](file:///work/method.md#L432-L435)).

2. **Phase transitions when a later phase's goal is already met before entry or after Black's reply (`proceed to phase two` / `proceed to phase three`):**
   - **Authoritative text ([method.md](file:///work/method.md#L104-L107), [method.md](file:///work/method.md#L151-L158), [method.md](file:///work/method.md#L170-L177)):**
     > *"Start with the first phase. Enter it only if its entry condition holds; otherwise proceed to the next phase. Whenever you proceed to a phase, including when a rule tells you to do so, check its entry condition. If it does not hold, proceed to the next phase and apply the same check."*
   - **Boundary audit:**
     - **Goal met at initial entry:** If a starting position already has a valid quarter cage (e.g., `8/6k1/8/8/8/8/8/K2Q4 w - - 0 1`), Phase 0 and Phase 1 entry conditions fail and play enters Phase 2 (`2.1`). If it already has a valid quarter cage with the queen at knight distance (`8/8/1k6/8/Q7/3K4/8/8 w - - 0 1`), Phase 2 entry (*"and the queen is not at knight distance"*) also fails and play enters Phase 3 (`3.1`). If it already has a target cage (`k3K3/3Q4/8/8/8/8/8/8 w - - 0 1`), Phases 0–3 fail and play enters Phase 4 (`4.1`). If both a target cage and Phase 0 corner mate hold at the start (`k7/3Q4/2K5/8/8/8/8/8 w - - 0 1`), Phase 0 comes first and `0.1` mates immediately.
     - **Goal of Phase 2 or Phase 3 met immediately after Phase 1 (`1.1` or `1.2`) + Black's reply:** After `1.1` (or `1.2` when a valid quarter cage is present after Black's move), the instruction says *"proceed to phase two."* If Black's reply already leaves the queen at knight distance (e.g., `8/8/8/8/8/7Q/2k5/K7 w - - 0 1` after `1. Qh1 Kd3 2. Qg2 Ke3` in `longest.pgn`), Phase 2's entry condition fails and play proceeds directly to Phase 3. If `1.1` and Black's reply already form a target cage (e.g., `2k5/8/2K5/8/8/8/3Q4/8 w - - 0 1` after `1. Qd7+ Kb8` in `guarded-build.pgn`), both Phase 2 and Phase 3 entry conditions (*"there is no target cage"*) fail and play proceeds directly to Phase 4.
     - **Goal of Phase 3 met during Phase 2 (`2.1`):** If `2.1` moves the queen to knight distance on a queen cage lock square, establishing a target cage (e.g., `8/6k1/8/8/8/8/8/K2Q4 w - - 0 1` after `1. Qf3 Kh8 2. Qg4 Kh7 3. Qg5 Kh8` in `adjacent-line.pgn`), `2.1` says *"Then after any Black move, proceed to phase three."* Because the target cage is present after Black's reply, Phase 3's entry condition (*"there is no target cage"*) fails and play enters Phase 4.

3. **Target reached vs. approached and already occupying a target (`3.4` and `4.1`):**
   - **Authoritative text ([method.md](file:///work/method.md#L194-L198), [method.md](file:///work/method.md#L209-L220)):**
     > *"- **3.4 Follow.** If you can move the queen to a square at knight distance, keeping a valid quarter cage with the same quarter cage corner, play it (also if the queen is already at knight distance) - Then if after White's move there is a target cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1."*
     > *"- **4.1 Reach the support mating square.** * If our king is not on the support mating square, move it one square... Then after any Black move, continue with 4.1."*
     > *"- **4.2 Mate.** * Move the queen to the mating square. This is mate."*
   - **Boundary audit:**
     - **Already at knight distance in `3.4`:** The parenthetical *"(also if the queen is already at knight distance)"* explicitly settles that `3.4` moves the queen from one knight-distance square to another when available (e.g., `4K3/8/1k6/8/2Q5/8/8/8 w - - 0 1`, `1. Qd5`).
     - **Already occupying the support mating square when reaching `4.1`:** Because `4.1` is guarded by *"If our king is not on the support mating square"*, a position that enters Phase 4 (or continues with `4.1`) with White's king already on the support mating square (e.g., `1k6/3Q4/2K5/8/8/8/8/8 w - - 0 1` after `1. Qd7+ Kb8` in `guarded-build.pgn`) skips `4.1` and executes `4.2` (`2. Qb7#`) on that turn.
     - **Stepping onto the support mating square in `4.1`:** When `4.1` moves White's king onto the support mating square (e.g., `k7/3Q4/3K4/8/8/8/8/8 w - - 0 1`, `1. Kc6`), the turn ends, Black replies (`1... Kb8`), White's continuation resumes at `4.1`, finds `K` on `c6`, and advances to `4.2` (`2. Qb7#`).

---

## 2. Contradictions

**Summary finding:** No contradictions were found between the authoritative instructions (*"Definitions"*, *"How to follow the instructions"*, *"Playing instructions"*) and the explanations, worked examples, or companion PGNs/diagrams. All 18 worked examples in [method.md](file:///work/method.md#L241-L493) and all 17 PGN games and 26 SVG diagrams in `companion/` conform to the authoritative rules.

*(Note: As recorded in **[companion-review.md](file:///work/companion-review.md)** Section 1.3 and Section 3.1, the caption for entry case `0.1` in [companion.md](file:///work/companion/companion.md#L196) — *"Phase zero is checked at the start only; when the same position arises later in a game, phase four's 4.2 plays the same move"* — is accurate for the specific target-cage position shown in that diagram (`k7/3Q4/2K5/8/8/8/8/8 w - - 0 1`), where `Qd7` is on the lock square and `Kc6` is on the support mating square, but would be false if over-generalized by a reader to non-target-cage Phase-0-eligible positions arising in Phase 3 such as `k7/8/2KQ4/8/8/8/8/8 w - - 0 1` under `CONT_3.1`, where `3.1` plays `Qd7` rather than `Qb7#`.)*

---

## 3. Open Gaps

**Summary finding from instruction analysis, worked examples, companion replay, and bounded state-space runs:**
- No open gaps (positions where the complete material leaves the permitted moves or continuation undetermined) have been found in the method text, companion games, or bounded samples (`0` instruction gaps, `0` one-move `*` violations, `0` nonterminal checkmates, and `0` phase exit-state/continuation mismatches).
- *(This section will be updated if the full exhaustive 144,508-start run uncovers any unreachable/corner-case state witness.)*

---

## 4. Undefined or Inconsistent Terms

1. **`"edge rank"` and `"edge file"` (used in rules `3.2` and `3.3`, [method.md](file:///work/method.md#L188-L193)):**
   - In *Definitions -> Edges* ([method.md](file:///work/method.md#L89-L90)), the document defines **King-free edge line** (*"One of the four outer lines - rank 1, rank 8, the a-file or the h-file - with neither king standing on it. Each line includes its two corner squares"*), but does not separately define **Edge rank** (rank 1 or rank 8) or **Edge file** (the a-file or the h-file) as standalone bold headings. Their meaning is unambiguous from standard chess usage and from line 89.
2. **`"in a corner"` / `"board corner"` (used in Phase 0 entry, `0.1`, `1.2`, `3.1`, [method.md](file:///work/method.md#L139-L185)):**
   - *Definitions -> Distances and squares* ([method.md](file:///work/method.md#L41)) defines **Free corner** (*"An unoccupied board corner"*), taking `"board corner"` / `"in a corner"` (`a1, h1, a8, h8`) as self-evident.
3. **`"towards the support mating square"` (used in rule `4.1`, [method.md](file:///work/method.md#L212-L217)):**
   - Rule `4.1` uses *"step along that line towards it"*, *"step diagonally towards the support mating square"*, and *"take a straight step towards the support mating square along a rank or file"* without a formal definition in *Definitions*. In ordinary chessboard coordinates, a diagonal step towards $(f_s, r_s)$ from $(f_K, r_K)$ with $f_K \ne f_s$ and $r_K \ne r_s$ is the unique diagonal step $(f_K + \operatorname{sgn}(f_s - f_K), r_K + \operatorname{sgn}(r_s - r_K))$, and a straight step towards $(f_s, r_s)$ along a rank or file is $(f_K + \operatorname{sgn}(f_s - f_K), r_K)$ or $(f_K, r_K + \operatorname{sgn}(r_s - r_K))$.
4. **Informal shorthand in `companion.md` vs. defined terms in `method.md`:**
   - `companion.md` uses **"valid cage"** or **"cage"** as shorthand for **"valid quarter cage"** / **"quarter cage"**, **"cage lock square"** for **"queen cage lock square"**, and **"king support mating square"** ([companion.md](file:///work/companion/companion.md#L20)) for **"support mating square"**.

---

## Separate Wording Proposals

1. **Define edge rank and edge file explicitly under *Definitions -> Edges* ([method.md](file:///work/method.md#L89)):**
   > **Edge rank and edge file.** The edge ranks are rank 1 and rank 8; the edge files are the a-file and the h-file. Together they are the four edge lines. Each includes its two corner squares.
2. **Clarify the mid-game note in entry case `0.1` ([companion.md](file:///work/companion/companion.md#L196)):**
   > *"Phase zero is checked at the start only; when this target-cage position arises later in a game, phase four's 4.2 plays the same move."*
