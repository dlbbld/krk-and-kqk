# First Reading: KQK Half-Board (`instructions.md`)

## 1. Priorities and Control Flow

- **Phase entry:** Play begins by checking the entry condition of **Phase zero**. A phase's entry condition is checked only when starting the method at move 1 or when an executed rule explicitly instructs to `proceed to` that phase (specifically, `B1` and `B2` proceeding to **Phase two**, and `S1`–`S3` proceeding to **Phase three**).
- **Rule continuation:** When a rule specifies `continue with <Rule>` (e.g., `Z4`, `Z5`, `Z6`, `B1`, `FR1`, `FR6`, `FF1`, `FF6`), White's next turn starts directly at that named rule without rechecking any phase entry condition.
- **Zero-move transitions:** Two places transition immediately on the same turn without making a board move:
  1. **Phase two (`S1`, `S2`, `S3`):** chooses `rank` or `file` play and immediately proceeds to **Phase three** (`FR1` or `FF1`).
  2. **Rule `Z5`:** if our king is already on the support mating square when entering `Z5`, control continues immediately with `Z6` on the same turn without making a move.
- **Within-phase priority:** Starting from the first rule of an entered phase (or from the named continuation rule), rules in that phase are evaluated in written order. The first rule that supplies at least one candidate move is used; if it supplies multiple candidates, any of them may be chosen.

## 2. Remembered State

Across moves, the instructions require preserving:

1. **Continuation pointer:** Which rule (or phase transition) applies after Black's reply (`Z4`, `Z5`, `Z6`, `B1`, post-`B2` cage check, `Phase two`, `FR1`, `FR6`, `FF1`, or `FF6`).
2. **Play direction (`rank` or `file`):** Chosen in Phase two (`S1`–`S3`) and maintained throughout Phase three.
3. **Phase zero corner state (when Phase zero is entered):**
   - **Original corner:** The corner (`a8`, `h8`, `a1`, or `h1`) occupied by Black's king when Phase zero started (*"In phase zero, remember the corner where Black started that phase"*).
   - **Blocked cage lock square (for `Z3` $\to$ `Z4`):** When `Z2`'s target cage lock square is occupied by our king, `Z3` moves the queen from either knight-distance square to the same diagonal square (e.g., both `Qc7` and `Qb6` move to `c6` for corner `a8`). Rule `Z4` then requires knowing which `Z2` destination was blocked (*"with Black's original corner a8, move Qc6 to b5 if Z2 was blocked on d7, or to d7 if Z2 was blocked on b5"*). Once the queen reaches a cage lock square via `Z2` or `Z4`, the queen remains on that cage lock square during `Z5`, which identifies the corresponding row (and support mating square) in the corner table.

## 3. Delegated Mating Tasks

- **`Z1 Corner opposition mate` (*"If the kings stand in opposition, play any move that checkmates."*):** Interpreted literally as selecting any legal White move that delivers immediate checkmate (`board.is_checkmate()` after the move) when Phase zero has been entered and the kings share a rank or file with one square between them. (Geometrically, with Black's king in a corner and White's king in opposition, White's queen always has at least one unimpeded mate in 1.)
- **`Z6 Corner mate` (*"Move the queen to the mating square."*):** Interpreted directly from the **Corner finish** table: move the queen from the cage lock square to the mating square (`b7` for `a8`, `g7` for `h8`, `b2` for `a1`, `g2` for `h1`), supported by our king on the support mating square.
- **`FR5` / `FF5` (`Standard check`):** The rule prescribes the exact move—moving the queen one square along its file onto Black's rank (`FR5`) or along its rank onto Black's file (`FF5`) when the kings stand in opposition—and notes that when this check occurs on rank 1/8 (`FR5`) or the a-/h-file (`FF5`), it is checkmate.

## 4. Target Arrival, Already Occupying a Target, Tied Choices, and Goals Reached by Black's Reply

- **Arrival on a target:**
  - In `Z5`, reaching the target (`support mating square`) on the current king move determines the next continuation: if the king's move lands on the support mating square, continue with `Z6` after Black's move; otherwise continue with `Z5`.
  - In `Z2` and `Z4`, the queen arrives on the cage lock square in one move and continues with `Z5` after Black's reply.
  - In `FR6` / `FF6`, even if our king steps onto the current king approach square, Black's subsequent move will shift Black's king; therefore `FR6` / `FF6` always continues with `FR1` / `FF1` after Black's reply rather than branching on arrival.
- **Already occupying a target:**
  - **`Z2` / `Z3`:** If our king already occupies `Z2`'s destination cage lock square, `Z2`'s condition (*"If the cage lock square is unoccupied"*) is false and `Z3` (*"Our king occupies Z2's destination"*) applies.
  - **`Z5`:** Explicitly handles initial occupancy: *"If our king is already on the support mating square when entering this rule, continue with Z6 without making a move."*
  - **`B2` / `B3` / `B4`:** If the queen already occupies an empty edge line, `B2` is skipped and `B3` moves the queen to a corner; if the queen already occupies a corner, `B2` and `B3` are skipped and `B4` moves the queen to another corner.
  - **`FR6` / `FF6`:** If our king already occupies the king approach square when `FR6`/`FF6` is reached, its condition (*"If our king is not on the king approach square"*) is false and evaluation falls through to `FR7` / `FF7` (`Wait`).
  - **`FR7` / `FF7`:** Explicitly handles occupancy of the far edge line: *"If already there, move it one square inward instead."* (By contrast, in `FR2` / `FF2`, the queen is within one file/rank of Black's king because the square one step toward Black is attacked by Black's king, so the queen can never already occupy the far end of its rank/file.)
- **Tied choices:**
  - Multiple candidate moves can arise and are all permitted in:
    - `Z1` (multiple checkmates in 1);
    - `Z5` (multiple king steps outside the corner rectangle that tie for the smallest king distance to the support mating square);
    - `B1` (multiple queen moves—along a line or diagonal—that achieve the minimum rank-cage depth or minimum file-cage depth, as well as the choice between the smallest rank cage and smallest file cage when both can be made);
    - `B2` (multiple unattacked squares on empty edge ranks/files);
    - `B3` and `B4` (multiple unattacked corners reachable by the queen);
    - `S3` (choosing either `rank` or `file` play when both cages exist, yielding the corresponding `FR*` and `FF*` candidates);
    - `FR1` and `FF1` (orthogonal and diagonal queen moves to unattacked, non-excluded squares on the rank/file that minimizes cage depth).
- **Goal reached by Black's reply:**
  - After `B2`, Black's reply could theoretically leave the board with or without a cage; `B2` explicitly checks after Black's move: *"proceed to phase two if there is a cage; otherwise continue with B1."*
  - In Phase three, after our king approaches in `FR6`/`FF6` or the queen waits in `FR7`/`FF7`, Black's reply may:
    1. retreat deeper into the cage (so `FR1`/`FF1` tightens the cage on the next turn),
    2. step into opposition with our king (so on the next turn `FR1` and `FR2` do not apply and `FR4` or `FR5` checks Black), or
    3. step to a square for which our king already stands on the new king approach square (so on the next turn `FR1`–`FR6` fall through to `FR7` `Wait`).

## 5. Checks, Calculations, and Memory Demanded of a Player

To execute the method over the board, a player must perform the following checks, calculations, and memory tasks (note that computer implementation of these rules does not establish human usability):

- **Memory load:**
  - Track the current phase and next rule pointer (`Z4`, `Z5`, `Z6`, `B1`, `FR1`, `FR6`, `FF1`, `FF6`), the active direction in Phase three (`rank` or `file`), and in Phase zero the starting corner plus which lock square was blocked if `Z3` was taken.
  - Know the **Corner finish** table (or derive the cage lock square, support mating square, and mating square by reflection/rotation from the `a8` pairs `(d7, b6, b7)` and `(b5, c7, b7)`).
- **Per-turn board checks and calculations:**
  - **Corner and knight-distance filtering (`Phase zero`, `B1`, `FR1`, `FF1`):** Check whether Black's king is in a corner (or, in `B1`, within king distance 1 of a corner) and exclude queen destinations at knight distance $(1, 2)$ from that corner.
  - **Square safety (`B1`–`B4`, `FR1`–`FR2`, `FF1`–`FF2`):** Check which squares Black's king attacks (king distance 1) and, in `B1`, which attacked squares our king guards.
  - **Cage existence and depth minimization (`B1`, `Phase two`, `FR1`, `FF1`):** Determine whether the queen's destination rank or file strictly separates the two kings, compute the resulting depth (number of ranks/files on Black's side not counting the queen's line), and scan all legal queen moves (along rank, file, and both diagonals) to find the minimum achievable depth.
  - **Special check geometry (`FR4`, `FF4`):** When the kings are in rank-play (same file) or file-play (same rank) opposition, check whether Black's king is on a board edge square adjacent to a corner while the queen lies on that corner's long diagonal.
  - **King approach square (`FR6`, `FF6`):** Locate the square on the rank/file next to the queen on our king's side that is a knight's move from Black's king toward the wider half of the board (toward file `h` if Black is on `a–d`, else file `a`; toward rank `8` if Black is on `1–4`, else rank `1`), and step our king orthogonally or diagonally toward it.

## 6. Wording Points Evaluated

Only one point required resolving a genuine structural question during implementation; two additional points are recorded for completeness where the wording proved unambiguous once geometric invariants were checked.

### 1. `B1 Cage now`: Choosing between rank and file cages and moves that form both (Resolved during implementation)

- **Quoted phrase:**
  > *"If Black's king is one square from a corner, along a rank, file or diagonal, exclude queen destinations at knight distance from that corner before choosing the smallest cage. Among the remaining moves:*
  > *- If only rank cages can be made, make the smallest rank cage.*
  > *- If only file cages can be made, make the smallest file cage.*
  > *- If both rank and file cages can be made, make either the smallest rank cage or the smallest file cage."*
- **Chosen reading:** From the remaining legal, safe, non-excluded queen moves, form the set of moves that create a rank cage (scored by rank-cage depth) and the set of moves that create a file cage (scored by file-cage depth), allowing a move that creates both a rank cage and a file cage to appear in both sets. When both sets are non-empty, return the union of the moves that achieve the minimum rank-cage depth and the moves that achieve the minimum file-cage depth, without requiring the minimum rank-cage depth and minimum file-cage depth to be equal.
- **Practical consequence of another reading:** If *"before choosing the smallest cage"* were read as requiring a cross-direction comparison $\min(d_{\text{rank}}, d_{\text{file}})$ when both rank and file cages can be made, all moves in the direction with the larger minimum depth would be disallowed whenever the minimum rank-cage depth and minimum file-cage depth differ. Alternatively, if moves that simultaneously create both a rank cage and a file cage were excluded from *"the smallest rank cage"* or *"the smallest file cage"*, diagonal or central queen moves that form both cages at once would be filtered out. The third bullet explicitly says *"make either the smallest rank cage or the smallest file cage"*, and **The words** states *"Both cages can exist in the same position"*, supporting the union reading.

### 2. `FR1` / `FF1`: *"an unattacked square"* vs. guarded squares (Clear; listed for completeness)

- **Quoted phrase:**
  > *"Move the queen to an unattacked square to tighten the rank cage as far as possible."* (`FR1`, and identically for the file cage in `FF1`)
- **Chosen reading:** A candidate destination square in `FR1`/`FF1` must not be attacked by Black's king ($\text{king\_distance}(\text{dest}, \text{BK}) > 1$).
- **Practical consequence of another reading:** In `B1`, the instructions allow moving the queen *"to a square that the black king does not attack or that our king guards"*, whereas `FR1`/`FF1` say *"to an unattacked square"*. If `FR1`/`FF1` were read as also permitting squares attacked by Black's king but guarded by our king, the set of candidates is identical in practice: in `FR1`/`FF1` a cage already exists, so our king stands strictly on one side of the queen's current line while any move that tightens the cage moves the queen strictly further toward Black's side, at king distance at least 2 from our king. Thus our king can never guard a cage-tightening square.

### 3. `King approach square`: Combining *"on the rank next to the queen on our king's side"* with *"a knight's move from Black"* (Clear; listed for completeness)

- **Quoted phrase:**
  > *"In rank play, on the rank next to the queen on our king's side, a knight's move from Black, towards file h if Black is on files a--d, or towards file a if Black is on files e--h."* (and the symmetric file-play definition)
- **Chosen reading:** In rank play, the square has rank $r_Q + \text{sign}(r_{WK} - r_Q)$ and file $f_{BK} + 1$ (for $f_{BK} \in \text{a–d}$) or $f_{BK} - 1$ (for $f_{BK} \in \text{e–h}$); symmetrically in file play.
- **Practical consequence of another reading:** If `FR6`/`FF6` could ever be reached when Black's king was two or more ranks/files away from the queen ($|r_{BK} - r_Q| \ge 2$), no square on the rank next to the queen on our king's side would be at a knight's move from Black's king (since the rank difference would be $\ge 3$), and an implementation requiring both conditions separately would find no approach square. However, whenever $|r_{BK} - r_Q| \ge 2$, either `FR1` or `FR2` always applies (and after `FR4`/`FR5`, Black's king must retreat to the rank adjacent to the queen's new rank). Hence $|r_{BK} - r_Q| = 1$ always holds when `FR6` is reached, so the rank next to the queen on our king's side is always two ranks from Black's king and the two clauses always specify the exact same square.
