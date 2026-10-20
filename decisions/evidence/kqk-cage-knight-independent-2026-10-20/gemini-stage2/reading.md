# First Reading: KQK cage-knight

## 1. Priorities and Remembered State

### Phase Entry vs. Named-Rule Continuation
The instructions establish a two-level control flow across Phases zero through four:

1. **Initial entry and `proceed to phase ...` transitions:**
   - Play starts at **Phase zero** (`Z1`). If `Z1` does not fire, play proceeds to **Phase one**.
   - Whenever starting the method or instructed to *proceed to a phase* (`proceed to phase one`, `proceed to phase two`, `proceed to phase three`, `proceed to phase four`), the player checks that phase's **`Enter if:`** condition:
     - **Phase one:** `there is no valid cage`
     - **Phase two:** `there is no final cage and our queen is not at knight distance`
     - **Phase three:** `there is no final cage`
     - **Phase four:** `the final cage is present`
   - If the entry condition holds, the phase is entered at its first rule (`C1`, `K1`, `F1`, or `M1`). If the entry condition is false, the phase is skipped and the next phase's entry condition is checked in sequence.
2. **Named-rule continuations (`continue with ...`):**
   - When a rule specifies `continue with C1`, `continue with K1`, `continue with F1`, or `continue with M1`, the next White turn resumes directly at that named rule **without rechecking the phase's entry condition**.
   - Every named continuation target (`C1`, `K1`, `F1`, `M1`) is the first rule of its respective phase.

### Rule Priority Within a Phase
Within the active phase, rules are tested strictly in written order (`Z1`; `C1 -> C2 -> C3`; `K1 -> K2 -> K3`; `F1 -> F2 -> F3 -> F4`; `M1 -> M2`). The first rule that supplies at least one legal candidate move is selected, and any of its candidates may be played.

### Delegated Mating Tasks
Two rules explicitly delegate a mating action:
- **`Z1 Corner opposition`:** *"If Black is in a corner and our king stands on a bordering edge with one square between the kings, play the mate in one."* We interpret this directly from `Z1`'s precondition: when Black occupies a corner (`a1`, `h1`, `a8`, `h8`) and White's king stands two squares away along one of the two board edges meeting at that corner (e.g., `c8` or `a6` for `a8`), White selects any legal move that delivers immediate checkmate (`board.is_checkmate()`). Because only three pieces are on the board and the kings occupy the edge, at least one legal queen mate-in-one move always exists in every legal position satisfying `Z1`.
- **`M2 Mate`:** *"Move the queen to the mating square. This is mate."* In Phase four, `M2` is reached only when `M1`'s guard (`If our king is not on the support mating square`) is false—meaning our king already stands on the support mating square while the queen stands on the cage lock square and Black's king is on the corner or its neighbouring edge square. Moving the queen from the cage lock square to the table's mating square (`b7`, `g7`, `b2`, or `g2`) always delivers checkmate.

### What State Must Be Remembered Across Turns
- **Active continuation / transition mode:** The player must remember the continuation prescribed by the rule used on White's previous move (`PROCEED_P2`, `AFTER_C2`, `CONT_C1`, `PROCEED_P3`, `CONT_K1`, `PROCEED_P4`, `CONT_F1`, or `CONT_M1`). In particular:
  - Remembering that play is in **Phase three** (`PROCEED_P3` / `CONT_F1`) rather than **Phase two** is essential: after White places the queen at knight distance (`K1`, `F2`, or `F3`), Black's reply normally steps *away* from knight distance. A stateless player who re-evaluated phase entry from the top on every turn would see `no final cage and our queen is not at knight distance` and re-enter Phase two instead of remaining in Phase three.
  - Conversely, after `K2` (when no final cage was created), remembering `continue with K1` keeps the player in Phase two without rechecking Phase two's entry condition even if Black's reply steps *into* knight distance.
  - After `C2`, the player must remember to check after Black's reply whether a cage now exists (`proceed to phase two if there is a cage; otherwise continue with C1`).
- **No remembered direction:** None of the rules require remembering a prior movement direction across turns (`F1` uses the nearest board edge from the queen's current square; `F2` moves orthogonally inward from the board edge the queen currently occupies; `M1` minimizes king distance to the support mating square determined by the current final cage).

---

## 2. Specific Situations Considered

- **Arrival on a target:**
  - Arriving on a valid cage in `C1` triggers `proceed to phase two` after Black's reply; if that move simultaneously achieved knight distance or the final cage, Phase two's (and Phase three's) entry checks automatically skip forward to Phase three or Phase four.
  - Arriving at knight distance in `K1` triggers `proceed to phase three` after Black's reply; if the arrival square is also a cage lock square forming the final cage (e.g., `Qd7` with Black on `b8`), Phase three's entry condition (`there is no final cage`) is false after Black's reply (`...Ka8`), skipping straight to Phase four.
  - Arriving on the final cage in `K2` or `F3` is caught by `Then if there is a final cage, after any Black move, proceed to phase four`, and in `K3` and `F1` directly transitions to Phase four.
  - Arriving on the support mating square in `M1` transitions via `continue with M1`; on the next White turn, `M1`'s condition (`If our king is not on the support mating square`) fails, advancing to `M2`.
- **Already occupying a target:**
  - At move 1 or upon `proceed to phase ...`, the phase entry conditions skip any phase whose target state is already present on the board.
  - Within individual rules: `C2` checks `If the queen is neither in a corner nor on an empty edge line`; `K2` checks `If neither queen wall is next to Black's king`; `M1` checks `If our king is not on the support mating square`.
  - When the queen already occupies a knight-distance square—either in `F3` (`to another square at knight distance`) or in `K1` when reached via `continue with K1` after Black's reply to `K2` steps into knight distance—standard chess legality requires moving to a different square (`to_sq != from_sq`), so the queen moves one step diagonally to the *other* knight-distance square in the same quadrant relative to Black's king.
- **Tied choices:**
  - The instructions explicitly permit any candidate from the first applicable rule (`If it supplies several candidates, any may be chosen`).
  - Ties arise regularly in `Z1` (multiple mates in one), `C1`, `C2`, `C3`, `K1` and `F3` (up to two knight-distance squares in the cage quadrant), `K2` (multiple squares placing a rank or file wall next to Black), `F4` (multiple king moves outside the cage), and `M1` (multiple king moves outside the cage tied for minimal Chebyshev distance to the support mating square). In `K3`, `F1`, `F2`, and `M2`, the candidate move is unique whenever the rule is reached.
- **A goal reached by Black's reply:**
  - **After `C2`:** Moving the queen to an empty edge line can give check when Black's king stands on that same rank or file (so no cage exists on White's move), and Black's reply stepping off the line creates the cage. `C2` explicitly checks for this after Black's move (`Then after any Black move, proceed to phase two if there is a cage; otherwise continue with C1`).
  - **After `K2`:** After White moves a queen wall next to Black (`|df| = 1` or `|dr| = 1`), Black can step to a square at knight distance from the queen. Because `K2` specifies `continue with K1` (which does not recheck Phase two's entry condition), White executes `K1` on the next turn, moving the queen diagonally to the other knight-distance square in the quadrant and then proceeding to Phase three.

---

## 3. Wording Points

The rules and definitions were largely clear and unambiguous. Below are the three wording points we examined most closely during implementation, distinguishing an actual interpretive question we had to resolve from points that were clear in context and are listed for completeness.

### 1. Definition and Timing of `"final cage"` in Phase Transitions (Resolved During Implementation)
- **Quotes:**
  - `"**Final cage.** A valid cage confining Black to exactly two neighbouring edge squares: a corner and the square next to it. With our pieces in place, Black can only move from one to the other."` (lines 34–36)
  - `"Use the row matching the final cage's corner and queen square. Black's king continues alternating between the corner and its neighbouring edge square; the three finishing squares stay the same."` (lines 51–53)
  - `"Then if there is a final cage, after any Black move, proceed to phase four. Otherwise, after any Black move, continue with K1 [or F1]."` (`K2`, lines 124–125; `F3`, lines 143–144)
- **Status:** An uncertainty we actually had to resolve when coding `has_final_cage`.
- **Chosen reading:** A valid cage is a final cage if and only if its `(corner, queen_square)` pair is one of the 8 `(Corner, Cage lock square)` pairs in the table **and** Black's king occupies one of the two confined squares (the corner or its adjacent edge square in the cage). In `K2` and `F3`, whenever the queen moves to a cage lock square without crossing Black's rank or file, Black's king is already on one of those two squares before Black's move (because in `K2` any square that could guard the cage lock square against Black's king on the third square lies inside the current cage, where our king cannot stand; and in `F3` the third square is at Chebyshev distance 1 rather than knight distance from the cage lock square). In `C1`, White can play a guarded check on a cage lock square when Black is on the third square (e.g., `WK=e1, Q->d2+, BK=c1` for corner `a1`), and Black's forced reply (`...Kb1`) puts Black on the two confined squares before `C1` checks Phase two/three/four entry conditions (`after any Black move, proceed to phase two`).
- **Practical consequence of another reading:** If `"final cage"` were tested by matching only `(corner, queen_square)` against the 8 table rows *without* requiring that Black is confined to the two edge squares (or that the queen is safe), an initial position with an unguarded queen on `d2` and Black's king on `c1` (adjacent to `d2`, with `a1..d2` forming a valid cage of size 8) would be classified as already having a final cage on move 1, entering Phase four (`M1`) and allowing Black to capture the queen (`...Kxd2`) instead of entering Phase one (`C1`) to move the queen to safety.

### 2. `"queen wall"` / `"wall next to Black"` in `K2` (Clear in Context; Listed for Completeness)
- **Quote:** `"If neither queen wall is next to Black's king, move the queen to a guarded square or a square not attacked by the black king, without crossing Black's rank or file, to a valid cage with a wall next to Black"` (`K2`, lines 121–124).
- **Status:** Clear in context, though `"queen wall"` and `"wall"` are not defined in `## The words`.
- **Chosen reading:** The two "queen walls" are the queen's rank and the queen's file. A queen wall is "next to Black's king" when $|f_Q - f_{BK}| = 1$ or $|r_Q - r_{BK}| = 1$. Thus `"neither queen wall is next to Black's king"` means $|f_Q - f_{BK}| > 1$ and $|r_Q - r_{BK}| > 1$, and `"with a wall next to Black"` means the destination square $Q'$ satisfies $|f_{Q'} - f_{BK}| = 1$ or $|r_{Q'} - r_{BK}| = 1$.
- **Practical consequence of another reading:** If `"a wall next to Black"` in the second clause were read to include the board-edge boundaries of the cage rather than a queen wall, then whenever Black's king stood on or adjacent to a board edge, any queen move maintaining a valid cage would qualify for `K2` without bringing the queen's rank or file next to Black, failing to shrink the cage so `K1` or `K3` can fire on the next turn.

### 3. `"can reach knight distance"` in `K1` When Reached via `continue with K1` (Clear from General Continuation Rule; Listed for Completeness)
- **Quotes:**
  - `"When an instruction names a rule, continue at that rule, in the same or another phase, without rechecking the phase's entry condition."` (lines 77–79)
  - `"**K1 Bring the queen to knight distance.** If the queen, without crossing Black's rank or file, can reach knight distance while keeping a valid cage, play it - Then after any Black move, proceed to phase three."` (lines 118–120)
  - `"Otherwise, after any Black move, continue with K1."` (`K2`, line 125)
- **Status:** Clear when following the explicit instruction not to recheck phase entry conditions on named-rule continuations.
- **Chosen reading:** If White plays `K2` and Black's reply steps onto a square that is already at knight distance from the queen, White continues at `K1` without rechecking Phase two's entry condition (`our queen is not at knight distance`). In `K1`, `"can reach knight distance"` is satisfied by any legal queen move (`to_sq != from_sq`) to a square at knight distance from Black's king (namely, the other knight-distance square in the same quadrant, one diagonal step away) that keeps a valid cage.
- **Practical consequence of another reading:** If a player treated `"can reach knight distance"` as inapplicable when the queen already stands at knight distance (without advancing to Phase three), `K1` would be skipped, `K2` would be skipped because a queen wall is already at distance 1 from Black's king, and `K3` would have no move unless a final cage were immediately reachable, leaving White with no move in Phase two.

---

## 4. Checks, Calculations, and Memory Demanded of a Player

*(Note: Algorithmic verification of the rules does not establish human usability.)*

### Memory Demanded
- **Between turns:** Minimal—the player only needs to remember the current phase/continuation target (`C1` vs. `AFTER_C2` vs. `K1` vs. `F1` vs. `M1`, or `PROCEED_P2`/`P3`/`P4`).
- **Fixed reference data:** In Phase four, the player uses either the geometric definitions of the three finishing squares (cage lock square, inward knight-distance support square off the queen's rank/file, and diagonal mating square) or the 8-row lookup table.

### Checks and Calculations on Each Turn
- **Bounding-box and cage-size calculation:** For a candidate queen square $Q'$ and corner $C$, the player must check that:
  1. Black's king lies strictly inside the quadrant from $Q'$ toward $C$ ($f_{BK} \ne f_{Q'}$ and $r_{BK} \ne r_{Q'}$);
  2. White's king lies strictly outside the closed rectangle $B(Q', C)$; and
  3. The rectangle area $(|f_{Q'} - f_C| + 1) \times (|r_{Q'} - r_C| + 1)$ exceeds 6.
- **Quadrant / non-crossing check (`K1`, `K2`, `F3`):** Verifying that the queen's destination square stays on the same side of both Black's rank and Black's file.
- **Distance and safety checks:**
  - Checking king (Chebyshev) distance $\max(|df|, |dr|) > 1$ from Black's king (or $= 1$ from White's king when a guarded square is allowed in `C1` and `K2`).
  - Checking knight distance $\{|df|, |dr|\} = \{1, 2\}$ (`K1`, `F2`, `F3`).
  - Identifying empty board-edge lines occupied by neither king (`C2`).
  - Comparing distances from the queen to the four board edges (`F1`).
  - Comparing Chebyshev distances from candidate White king squares (outside the cage) to the support mating square (`M1`).
