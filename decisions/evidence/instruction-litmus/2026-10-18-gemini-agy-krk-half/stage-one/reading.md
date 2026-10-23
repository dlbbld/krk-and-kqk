# First Reading: KRK Half-Board (`instructions.md`)

## 1. Priorities and Remembered State

### Phase Structure and Rule Priority
At the start of play, phases are checked in order (`Phase zero` $\to$ `Phase one` $\to$ `Phase two` $\to$ `Phase three`), entering a phase if its entry condition holds and otherwise skipping it. Within the active phase, rules are tested strictly top-to-bottom, and the **first rule that supplies at least one candidate** selects the move(s). If it supplies multiple candidates, any of them may be chosen.

- **Phase zero (`Q1`, `Q2`)**: Handles the special corner-mate configuration where the black king is in a corner, our king shares its rank (`Q1`) or file (`Q2`) with one square between them, and our rook stands on the neighbouring rank (`Q1`) or file (`Q2`). It prescribes a fixed 3-move rook sequence (`Q1.1` $\to$ `Q1.2` $\to$ `Q1.3`, or `Q2.1` $\to$ `Q2.2` $\to$ `Q2.3`) while keeping our king stationary.
- **Phase one (`B1`–`B4`, entered if there is no cage)**: Builds a cage using only rook moves:
  1. `B1` (*Cage now*): Make the smallest rank cage or the smallest file cage; then proceed to Phase two after Black's reply.
  2. `B2` (*Enter an edge line*): If the rook is neither on an empty edge rank/file nor in a corner, move it to an unattacked square on an empty edge rank or file; then continue with `B1`.
  3. `B3` (*Go to a corner*): If the rook is not in a corner, move it to an unattacked corner; then continue with `B1`.
  4. `B4` (*Go to another corner*): Move the rook to another unattacked corner; then continue with `B1`.
- **Phase two (`S1`–`S3`, entered if there is a cage)**: Selects **rank play** (`S1` if only a rank cage exists) or **file play** (`S2` if only a file cage exists, `S3` free choice if both exist) and immediately proceeds to Phase three **without making a move**.
- **Phase three (`FR1`–`FR6` for rank play, `FF1`–`FF6` for file play)**:
  1. `FR1`/`FF1` (*Tighten cage*): Move the rook to tighten the active cage as far as possible on an unattacked square; continue with `FR1`/`FF1`.
  2. `FR2`/`FF2` (*Tighten cage square attacked*): If moving the rook one square to tighten the cage wouldTighten the cage but put the rook on a square attacked by the black king, move the rook to the end of its rank/file farther from the black king; continue with `FR1`/`FF1`.
  3. `FR3`/`FF3` (*Evade rook*): If the black king attacks the rook (regardless of whether our king guards it), move the rook to the end of its rank/file farther from the black king; continue with `FR1`/`FF1`.
  4. `FR4`/`FF4` (*Check*): If the kings stand in opposition (sharing a file in rank play, or a rank in file play, with one square between them), move the rook along its file/rank onto the black king's rank/file to check. On rank 1/8 (`FR4`) or file a/h (`FF4`), this is mate; otherwise, after Black's reply, **continue with `FR3`/`FF3`**.
  5. `FR5`/`FF5` (*King approach*): If our king is not on the king target square, move it one step towards that square; continue with `FR1`/`FF1`.
  6. `FR6`/`FF6` (*Wait*): Move the rook along its rank/file to the edge file/rank furthest from the black king, or one square inward if already on that edge; continue with `FR1`/`FF1`.

### Remembered State Across Moves
The instructions require a player to remember:
1. **Active phase and continuation pointer**:
   - In Phase zero: whether `Q1` or `Q2` is active and which step (`2` or `3`) comes next. (After move 1 of `Q1`/`Q2`, the board geometry alone could look like a general Phase 2/3 position, so the sequence step must be remembered.)
   - In Phase one: after `B1`, transition to Phase two; after `B2`–`B4`, continue at `B1`.
   - In Phase three: whether to resume at the top of the list (`FR1`/`FF1`) or at `FR3`/`FF3` (after a non-mating check in `FR4`/`FF4`).
2. **Chosen play direction (`rank` vs. `file`)**:
   - Phase three explicitly instructs: *"Keep the chosen rank or file play."* Even if subsequent king and rook moves accidentally create both a rank cage and a file cage simultaneously, the player does not re-run Phase two or switch between rank and file instructions.

---

## 2. Competing Readings, Unresolved Wording, and Delegated Mating Tasks

### A. "The black king cannot capture the rook" (Cage Definition, Lines 29–30) vs. "Does not attack"
Lines 29–30 state:
> *With White to move, nothing more is needed. With Black to move, that is after our move, it is a cage only if the black king cannot capture the rook.*

By contrast, `B2`, `B3`, `B4`, `FR1`, and `FF1` specify *"where the black king does not attack it"*, and `FR3`/`FF3` specify *"The black king attacks the rook (it does not matter whether our own king guards it or not)"*.
- **Competing Reading C1 (`unattacked`, implemented as default)**: *"Cannot capture the rook"* in line 30 means the black king is not adjacent to the rook (`king_distance(wr, bk) > 1`), matching the convention throughout the rest of the text that king protection is ignored when placing or evading the rook.
- **Competing Reading C2 (`legal_capture`, supported via `--cage-reading legal_capture`)**: *"Cannot capture the rook"* literally means Black has no legal capture of the rook (so a square adjacent to the black king but defended by White's king counts as making a cage in `B1`).
  - **Finding under Reading C2**: In the legal position `k7/2K1R3/8/8/8/8/8/8 w - - 0 1` (`bk=a8, wk=c7, wr=e7`), neither `Q1` nor `Q2` applies (the kings are on `a8` and `c7`, sharing neither rank nor file), and no cage exists initially. Under Reading C2, moving the rook to `b7` (`1. Rb7`) places it on the b-file between `a8` and `c7` where Black cannot legally capture it because `wk` on `c7` defends `b7`—which **stalemates** Black immediately! Under Reading C1 (`unattacked`), `b7` is attacked by `a8`, so `B1` does not allow `1. Rb7`, and `B2` cleanly moves the rook to an empty edge line (`e1` or `h7`).

### B. `B1 Cage now`: "make the smallest rank cage or the smallest file cage; which of the two is free" (Lines 105–106)
- **Competing Reading B1-1 (`either_type_smallest`, implemented as default)**: The two options are (1) the smallest achievable rank cage and (2) the smallest achievable file cage; *"which of the two is free"* means that if both a rank cage and a file cage can be formed on this move, choosing either option is free even if their depths differ.
- **Competing Reading B1-2 (`global_smallest`, supported via `--b1-reading global_smallest`)**: Compare the depth of the smallest achievable rank cage against the depth of the smallest achievable file cage, and only allow both when their depths are tied.

### C. "Keep our king on its side of the rook's rank or file, outside the cage" (Lines 10–11)
- **Competing Reading K1 (Active cage line, implemented)**: *"the rook's rank or file, outside the cage"* refers to the rook's rank in rank play and the rook's file in file play (the line bounding the active cage).
- **Competing Reading K2 (Both rook lines simultaneously)**: Prohibiting our king from stepping onto or across *both* the rook's rank and the rook's file would prevent our king from crossing the rook's file during rank play (or the rook's rank during file play) when approaching the king target square in `FR5`/`FF5`.

### D. King Target Square: "a knight's move from the black king" (Lines 41–46)
In rank play, the target square is defined as *"on the rank immediately next to the rook's rank on our king's side, a knight's move from the black king, towards file h if Black is on files a–d, or towards file a if Black is on files e–h"*.
- Geometrically, a square on `wr_rank ± 1` is at rank distance 2 from `bk_rank` (and thus a knight's move `(±1, ±2)` from the black king) **if and only if** the black king stands on the rank immediately adjacent to the rook's rank (`|bk_rank - wr_rank| == 1`).
- Because `FR1` (*Tighten cage*) and `FR2` (*Tighten cage square attacked*) take priority over `FR5` (*King approach*), whenever execution reaches `FR5` in rank play, `|bk_rank - wr_rank|` is guaranteed to be `1` (otherwise moving the rook one square closer to `bk_rank` would either tighten the cage in `FR1` or be blocked only by Black's king attack in `FR2`). Thus `bk_file ± 1` on `wr_rank ± 1` is always literally a knight's move from the black king when `FR5` is evaluated.

### E. Explicitly Delegated Mating Tasks (`Q1.3`, `Q2.3`, `FR4`, `FF4`)
The rules do not delegate "find a mate in $N$" to player search; instead, four rules explicitly state that a prescribed geometric rook move delivers mate:
1. `Q1.3`: *"Move the rook along its rank onto the black king's file. That is mate."*
2. `Q2.3`: *"Move the rook along its file onto the black king's rank. That is mate."*
3. `FR4`: *"If the kings stand in opposition, move the rook along its file onto the black king's rank to check. A check on rank 1 or rank 8 is mate."*
4. `FF4`: *"If the kings stand in opposition, move the rook along its rank onto the black king's file to check. A check on the a-file or h-file is mate."*

Each is interpreted literally as moving the rook along its current line to the coordinate of the black king.

---

## 3. Dynamics: Target Arrival, Already Occupying It, Tied Choices, and Goals Reached by Black's Reply

- **Arrival on a target & already occupying it**:
  - The king target square is not fixed in space; it moves whenever the black king changes file (in rank play) or rank (in file play).
  - When our king arrives on the target square on White's move (`FR5`/`FF5`), Black must then reply. Black's reply shifts the black king by one square, which simultaneously changes the king target square for the next turn.
  - Conversely, our king can **already occupy** the king target square at the start of White's turn (either from the initial position or because Black's reply moved the black king to a knight's-move offset from our king). When this occurs, `FR5`/`FF5` (*"If our king is not on the king target square..."*) is false and skipped, falling through to the rook waiting move `FR6`/`FF6`.
- **Tied choices**:
  - `B1`: Up to two candidates (the smallest rank cage and the smallest file cage).
  - `B2`: Multiple unattacked squares on one or more empty edge ranks/files can be legal simultaneously.
  - `B3` / `B4`: Up to two unattacked corners can be reachable in one rook move.
  - `S3`: Both rank play and file play are permitted when both cages exist initially, producing candidate moves from both `FR` and `FF` branches.
  - `FR1`–`FR6` and `FF1`–`FF6`: Once rank or file play is fixed, each rule in Phase 3 is deterministic and yields a unique candidate move.
- **Goals reached by Black's reply**:
  - **Opposition (`FR4`/`FF4`)**: After White approaches with the king (`FR5`/`FF5`) or plays a rook waiting/evasion move (`FR6`/`FF6`, `FR2`/`FF2`, `FR3`/`FF3`), Black's king often steps onto the same file (in rank play) or rank (in file play) as White's king. On the next turn, `FR4`/`FF4` intercepts before `FR5`/`FF5` and immediately checks to shrink the cage or mate.
  - **Target square occupancy (`FR6`/`FF6`)**: Black's king move may place the black king a knight's move away from where White's king already stands, causing White's king to already occupy the updated target square on the next turn and triggering `FR6`/`FF6`.
  - **Cage tightening availability (`FR1`/`FF1`)**: If Black's king retreats away from the rook's line or steps away from the square on the rook's file/rank next to the rook, `FR1`/`FF1` immediately tightens the cage on the next turn before any king approach is considered.

---

## 4. Checks, Calculations, and Memory Demanded of a Player

On each turn, a player following these instructions must:
1. **Maintain state in memory**: Remember whether they are in a Phase 0 corner-mate sequence (`Q1`/`Q2`, step 2 or 3), Phase 1 (`B1`), Phase 2, or Phase 3 with a committed play direction (`rank` or `file`) and whether the previous move was a non-mating check (`FR3`/`FF3` entry) or another Phase 3 rule (`FR1`/`FF1` entry).
2. **Evaluate board geometry**:
   - Determine whether the rook's rank or file strictly separates the two kings, and count the remaining ranks/files on the black king's side (cage depth).
   - Check whether outer lines (rank 1, rank 8, a-file, h-file) contain either king (`B2`).
   - Check whether the black king attacks the rook (`FR3`/`FF3`) or attacks the one-step cage-tightening square (`FR2`/`FF2`).
   - Check whether the two kings share a file (`FR4`) or rank (`FF4`) with one square between them.
   - Compute the dynamic king target square (one rank/file off the rook's line on our king's side, and one file/rank toward the center-opposite edge from the black king's coordinate) and take the single orthogonal or diagonal step toward it (`FR5`/`FF5`).
   - Determine which half of the board (`a–d` vs. `e–h`, or `1–4` vs. `5–8`) the black king occupies to pick the far end of the rank/file (`FR2`, `FR3`, `FR6`, `FF2`, `FF3`, `FF6`).

*Note: Automated or AI execution of these rules verifies only their formal behaviour and does not establish human usability.*
