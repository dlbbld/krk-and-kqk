# Instruction-Only Review — Part Two (Phases 3–4, Phase Transitions, Player Obligations, Overall Findings)

## 1. Phase Three: Reach the Final Cage (`### Phase three: reach the final cage`)

- **Entry Condition**: *"there is no final cage."*
- **Exit State**: *"the final cage."* (Descriptive state after Black's reply or at mate; adds no player check.)
- **Rule Priority**: Rules `3.1` through `3.6` are checked strictly in numerical order upon entering Phase 3 or whenever a rule states *"continue with 3.1"*. The first rule that supplies at least one legal candidate move is selected.

### Rule 3.1 — Corner finish (`*`)
- **Condition**: *"If Black is in a corner"* (`a1`, `a8`, `h1`, or `h8`).
- **Candidate Set & Tie Handling**: *"move the queen to a cage lock square of that corner"*. Marked `*` (claims to allow *"exactly one move"* in positions reached by the method, supplemented by the note: *"In positions reached here, the queen can reach exactly one of the two cage lock squares, and this move creates the final cage"*). Under `prompt.md`, `*` is a testable claim, not a filter: if both cage lock squares of Black's corner are legally reachable by the queen, both moves must be returned and flagged as a multiple-move finding; if neither is reachable, it is an applicability/gap issue.
- **State / Memory**: Reads board state only. Sets continuation to `continue with 4.1` after Black's reply.
- **Continuation**: *"Then after any Black move, continue with 4.1."*
- **Boundary Cases, Gaps, and Uncertainties**:
  - **No explicit cage-validity or king-outside requirement in the rule text**: Unlike `3.4` and `3.5`, `3.1` does not state *"keeping a valid quarter cage with the same corner"*. It assumes that moving the queen to a reachable cage lock square of Black's corner automatically creates a final cage. If White's king stands inside the resulting $2\times 4$ or $4\times 2$ block (e.g., in an arbitrary starting position entering Phase 3 directly with Black in a corner), the move reaches the cage lock square without creating a valid quarter cage or final cage, yet `3.1` still transitions to `4.1`.
  - **Both cage lock squares reachable (`*` violation)**: From certain squares (e.g., `d5` for corner `a8`, where `d7` is reachable along the d-file and `b5` along rank 5, or `e4` where `d5` is not a lock square but `d4` reaches `d7` by file and `b4` reaches `b5` by file and `d7` by diagonal), the queen can legally reach both cage lock squares (`d7` and `b5`), yielding two candidates under a `*` rule.
  - **No termination check (DEEP RED risk)**: States *"Then after any Black move, continue with 4.1"* without a mate/stalemate exception.

### Rule 3.2 — Invert from edge rank (`*`)
- **Condition**: *"If the queen stands on an edge rank and Black's king is at knight distance"* (queen on rank 1 or rank 8, and $\{|\Delta f|, |\Delta r|\} = \{1, 2\}$ from Black's king).Checked when `3.1` supplies no candidate.
- **Candidate Set & Tie Handling**: *"move the queen along its file to knight distance from Black's king"*. Marked `*`. Geometrically, for a queen on rank 1 or 8 at knight distance from Black's king, there is at most one *other* square along the same file at knight distance from Black's king (reflecting across Black's king along that file, provided $|\Delta r| = 1$ or $2$ keeps the reflected square on the board).
- **State / Memory**: Reads board state. Sets continuation to `continue with 3.1` after Black's reply.
- **Continuation**: *"Then after any Black move, continue with 3.1."*
- **Boundary Cases, Gaps, and Uncertainties**:
  - **"to knight distance" vs. "to another square at knight distance"**: Unlike `3.5` (*"to another square at knight distance"*), `3.2` says *"move the queen along its file to knight distance"*; since chess moves must change the square, the current square is excluded by ordinary chess mechanics.
  - **Omission of cage preservation**: `3.2` does not state *"keeping a valid quarter cage"* (because inverting across Black's king along the file switches the quarter cage's corner to the opposite end of that file or edge). If White's king lies inside the new quadrant or if the inverted square places the queen a knight's move from the new corner, no valid quarter cage exists after `3.2`.
  - **Omission of final-cage transition check**: Unlike `3.4` and `3.5`, `3.2` does not check *"if after White's move there is a final cage, after any Black move, continue with 4.1"*. If an inversion under `3.2` lands directly on a cage lock square forming a final cage, the method still continues with `3.1` in Phase 3 instead of transitioning to `4.1`.
  - **Queen in a board corner**: A board corner lies on both an edge rank and an edge file; by rule order, `3.2` has priority over `3.3`.

### Rule 3.3 — Invert from edge file (`*`)
- **Condition**: *"If the queen stands on an edge file and Black's king is at knight distance"* (queen on a-file or h-file, at knight distance from Black's king). Checked when `3.1` and `3.2` supply no candidate.
- **Candidate Set & Tie Handling**: *"move the queen along its rank to knight distance from Black's king"*. Marked `*`.
- **State / Memory**: Reads board state. Sets continuation to `continue with 3.1` after Black's reply.
- **Continuation**: *"Then after any Black move, continue with 3.1."*
- **Boundary Cases, Gaps, and Uncertainties**:
  - Mirrors `3.2`: omits any requirement that the resulting position form a valid quarter cage, omits the final-cage check to jump to `4.1`, and contains no termination guard if Black has no legal move.

### Rule 3.4 — Restore knight distance
- **Condition**: *"If the queen is not at knight distance and you can move it to a square at knight distance, keeping a valid quarter cage with the same corner"*. Checked when `3.1`–`3.3` supply no candidate.
- **Candidate Set & Tie Handling**: Unmarked (choice allowed). Any legal queen move to a square at knight distance from Black's king that preserves a valid quarter cage with the same corner as before the move. All tied moves are permitted.
- **State / Memory**: Reads the current valid quarter cage's corner before the move; sets continuation to `continue with 4.1` (if a final cage exists after White's move) or `continue with 3.1` (otherwise) after Black's reply.
- **Continuation**: *"Then if after White's move there is a final cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1."*
- **Boundary Cases, Gaps, and Uncertainties**:
  - **Presupposition of a pre-existing valid quarter cage**: *"keeping a valid quarter cage with the same corner"* requires a valid quarter cage to exist before White's move. If Phase 3 was entered directly from a starting position with no valid quarter cage ( wait: Phase 1 enters if there is no quarter cage or an invalid quarter cage, so Phase 3 is only entered at game start when a valid quarter cage already exists), *or* if a prior `3.2`/`3.3` move destroyed the valid quarter cage because White's king stood in the inverted quadrant, `3.4` cannot be satisfied.
  - **Timing of "if after White's move there is a final cage"**: Grammatically checks for the final cage immediately after White's move (before Black's reply), then waits for Black's move before continuing with `4.1`. Because Black's king cannot cross the queen's rank or file or move White's pieces, any legal Black move preserves the final cage.

### Rule 3.5 — Follow (`*`)
- **Condition**: *"If the queen is at knight distance and you can move it to another square at knight distance, keeping a valid quarter cage with the same corner"*. Checked when `3.1`–`3.4` supply no candidate.
- **Candidate Set & Tie Handling**: Marked `*` (claims at most one such move exists when reached). Any legal queen move to a different square at knight distance from Black's king that keeps a valid quarter cage with the same corner.
- **State / Memory**: Reads the pre-move valid quarter cage's corner; sets continuation to `continue with 4.1` (if White's move creates a final cage) or `continue with 3.1` after Black's reply.
- **Continuation**: *"Then if after White's move there is a final cage, after any Black move, continue with 4.1. Otherwise, after any Black move, continue with 3.1."*
- **Boundary Cases, Gaps, and Uncertainties**:
  - **Multiple candidates under `*`**: If two different knight-distance squares are reachable by the queen while keeping a valid quarter cage with the same corner, both are literal candidates and violate the `*` uniqueness claim.

### Rule 3.6 — Waiting move
- **Condition**: Unconditional fallback when `3.1`–`3.5` supply no candidate.
- **Candidate Set & Tie Handling**: Unmarked (choice allowed). *"Move our king to any square outside the valid quarter cage"*. All legal king moves that do not enter the current valid quarter cage are permitted.
- **State / Memory**: Reads the current valid quarter cage's block of squares; sets continuation to `continue with 3.1` after Black's reply.
- **Continuation**: *"Then after any Black move, continue with 3.1."*
- **Boundary Cases, Gaps, and Uncertainties**:
  - **Presupposition of "the valid quarter cage"**: Refers to *"the valid quarter cage"*, which is undefined if a prior `3.2` or `3.3` inversion failed to form a valid quarter cage (e.g., because White's king was inside the inverted block).
  - **Already in a final cage inside Phase 3**: If a move in `3.2` or `3.3` created a final cage (since neither transitions to `4.1`), or if `3.6` is reached when a final cage already exists, `3.6` makes a king move and continues with `3.1` rather than exiting Phase 3.

---

## 2. Phase Four: Mate (`### Phase four: mate`)

- **Entry Condition**: *"the final cage is present."*
- **Exit State**: *"checkmate."*
- **Phase-level Directive**: *"Use the support mating square and mating square of the final cage."*
- **Rule Priority**: Checked from `4.1` either upon entering Phase 4 at game start (if a final cage is already present and Phases 1–3 are skipped) or via `"continue with 4.1"` from `3.1`, `3.4`, or `3.5`.

### Rule 4.1 — Reach the support mating square (`*`)
- **Condition**: *"If our king is not on the support mating square"*.
- **Candidate Set & Tie Handling**: Marked `*` (claims a unique move). *"move it one square, staying outside the valid quarter cage."*
  - **Branch 1 (shared rank or file)**: *"If our king shares the support mating square's rank or file, step along that line towards it."*
  - **Branch 2 (not sharing rank or file)**: *"Otherwise, step diagonally towards the support mating square. If that step would enter the valid quarter cage, take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage."*
- **State / Memory**: Reads the final cage's support mating square (from the table row matching the final cage's corner and cage lock square) and the valid quarter cage's squares; sets continuation to `continue with 4.1` after Black's reply.
- **Continuation**: *"Then after any Black move, continue with 4.1."*
- **Boundary Cases, Gaps, and Uncertainties**:
  - **Undefined lookup if `4.1` is reached without a final cage**: Because `3.1` jumps directly to `4.1` (*"continue with 4.1"*) without checking Phase 4's entry condition, if `3.1` did not actually form a final cage (for instance, if White's king was inside the $2\times 4$ / $4\times 2$ block), *"the support mating square and mating square of the final cage"* and *"the valid quarter cage"* are undefined.
  - **Definitions link between "final cage" and "support mating square"**: Line 60 defines *"Support mating square"* as *"The square in the table row of the one-line quarter cage's cage lock square"*, whereas line 190 says *"Use the support mating square and mating square of the final cage."* Because every cage lock square in the table is on the second rank or file from its corner, every final cage is a $2\times 4$ or $4\times 2$ one-line quarter cage whose queen occupies that unique cage lock square, uniquely identifying one of the 8 table rows.
  - **Branch 1 has no fallback**: If our king shares the support mating square's rank or file, Branch 1 unconditionally commands stepping along that line towards it, without a fallback if that square were inside the valid quarter cage or occupied by the queen. (For all 8 final cages in the table, every square outside the $2\times 4$ / $4\times 2$ cage that shares a rank or file with the support mating square has its step towards the support mating square also outside the cage and distinct from the queen's square.)
  - **Branch 2 fallback tie handling (`*`)**: When the diagonal step towards the support mating square would enter the valid quarter cage, Branch 2 says *"take a straight step towards the support mating square along a rank or file, staying outside the valid quarter cage."* In principle, there are two orthogonal steps towards a target square not on the same rank or file (one along the rank, one along the file). For the $2\times 4$ and $4\times 2$ final cages in the table, the only square outside the cage whose diagonal step towards the support mating square enters the cage is the square diagonally adjacent to the queen on the edge line (e.g., `e8` when corner is `a8`, queen on `d7`, support `b6`, diagonal step `d7`), from which one orthogonal step (`d8`) enters the cage and only the other (`e7`) stays outside. If both orthogonal steps ever stayed outside the cage (e.g., if `4.1` were applied to a smaller cage), `*` would be violated.
  - **No termination check (DEEP RED risk)**: If Black were stalemated after a `4.1` king step, *"Then after any Black move, continue with 4.1"* could not be fulfilled (though in a valid final cage with the queen on its lock square and White's king outside the cage, Black's king is confined to two edge squares not adjacent to any square outside the cage).

### Rule 4.2 — Mate (`*`)
- **Condition**: Reached when `4.1` does not apply (i.e., when our king stands on the support mating square).
- **Candidate Set & Tie Handling**: Marked `*`. *"Move the queen to the mating square. This is mate."*
- **State / Memory**: Reads the final cage's mating square from the table; terminal rule (no further continuation).
- **Continuation**: *"This is mate."* (Terminates play.)
- **Boundary Cases, Gaps, and Uncertainties**:
  - **Terminal assertion ("This is mate")**: Explicitly authorizes game termination by checkmate. If `4.2` were ever reached in a position where moving the queen to the mating square was illegal or did not deliver checkmate (e.g., if `3.1` transitioned to `4.1` without a valid final cage), the stated result (`Exit state: checkmate` / `This is mate`) would fail (DEEP RED mismatch).

---

## 3. Audit of Phase Transitions

| Source | Trigger / Condition | Transition Type | Target | Entry Condition Checked? | Potential Gaps / Mismatches |
| --- | --- | --- | --- | --- | --- |
| Start of play | Initial position | Phase entry check | Phase 1 $\to$ 2 $\to$ 3 $\to$ 4 | Yes (in forward order until one holds) | If a starting position already has a valid quarter cage that cannot be shrunk and is not a final cage, Phases 1–2 are skipped and play starts at `3.1`. If it already has a final cage, play starts at `4.1`. |
| Rule `1.1` | Valid quarter cage built | Mate check, else `proceed to` | Finished (if mate) or Phase 2 | Yes (Phase 2 entry checked after Black's reply; if false, cascades to Phase 3 / Phase 4) | If `1.1` causes stalemate (no legal Black move, not mate), *"after any Black move"* fails (DEEP RED). |
| Rule `1.2` | Queen moved to empty edge line | Conditional `proceed to` / `continue with` after Black's move | Phase 2 (if valid quarter cage exists after Black's move) or `1.1` | Yes for Phase 2; No for `1.1` | No mate/termination clause before *"Then after Black's move"* (DEEP RED if `1.2` gives mate or stalemate). |
| Rule `1.3` | Queen moved to free corner | `continue with` after Black's move | Rule `1.1` | No | No mate/termination clause before *"Then after any Black move"* (DEEP RED if `1.3` gives mate or stalemate). |
| Rule `2.1` | Cage shrunk to minimum size | Mate check, else `proceed to` | Finished (if mate) or Phase 3 | Yes (Phase 3 entry checked after Black's reply; if a final cage already exists, skips Phase 3 and enters Phase 4) | Single-step shrink only; no mate/stalemate issue if mate occurs (handled), but stalemate would violate *"after any Black move"*. |
| Rule `3.1` | Black in corner; queen moves to lock square | `continue with` after Black's move | Rule `4.1` (cross-phase jump) | **No** (bypasses Phase 4 entry check) | Jumps directly to `4.1` even if White's king is inside the $2\times 4$ / $4\times 2$ block (so no final cage exists). No mate/stalemate guard. |
| Rules `3.2`, `3.3` | Edge rank/file inversion | `continue with` after Black's move | Rule `3.1` | No | Does not check whether the inversion created a final cage (stays in Phase 3 instead of jumping to `4.1`) or broke the valid quarter cage. |
| Rules `3.4`, `3.5` | Knight-distance restore / follow | Conditional `continue with` after Black's move | Rule `4.1` (if final cage after White's move) or Rule `3.1` | **No** | Cross-phase jump to `4.1` bypasses Phase 4 entry check (though conditioned on a final cage existing after White's move). |
| Rule `3.6` | King waiting move outside cage | `continue with` after Black's move | Rule `3.1` | No | Never exits Phase 3 directly. |
| Rule `4.1` | King step towards support square | `continue with` after Black's move | Rule `4.1` | No | Loops at `4.1` until White's king occupies the support mating square, then falls through to `4.2`. |
| Rule `4.2` | Queen to mating square | Terminal | Game over (`This is mate`) | N/A | Assumes the move is legal and delivers checkmate. |

---

## 4. Audit of Player Obligations (Phases 3–4 and Method-Wide)

1. **State Tracking Across Turns**:
   - The player must remember the exact continuation mode dictated by the previous White move:
     - `proceed to phase 2` (from `1.1`, or from `1.2` if a valid quarter cage exists after Black's move);
     - `proceed to phase 3` (from `2.1`);
     - `continue with 1.1` (from `1.2` when no valid quarter cage exists after Black's move, or from `1.3`);
     - `continue with 3.1` (from `3.2`, `3.3`, `3.6`, or from `3.4`/`3.5` when no final cage was formed);
     - `continue with 4.1` (from `3.1`, from `3.4`/`3.5` when a final cage was formed, or from `4.1`).
2. **Phase 3 Calculations**:
   - Check whether Black's king occupies a corner (`3.1`) and identify the two cage lock squares for that corner from the 8-row table.
   - Check whether the queen is on an edge rank (`3.2`) or edge file (`3.3`) at knight distance ($\{|\Delta f|, |\Delta r|\} = \{1, 2\}$) from Black's king, and locate the reflected knight-distance square along the same file or rank.
   - Determine the current valid quarter cage's corner and block boundaries, then test all legal queen moves to knight-distance squares to see which ones keep Black's king strictly inside the new block (not on the queen's new rank/file), keep White's king outside the new block, and do not place the queen a knight's move from that corner (`3.4`, `3.5`), plus check whether the new queen square is one of that corner's two cage lock squares (to decide between continuing at `4.1` vs `3.1`).
   - When `3.1`–`3.5` yield no candidate, identify all legal White king moves to squares outside the current valid quarter cage (`3.6`).
3. **Phase 4 Calculations**:
   - Look up the final cage's `(Corner, Cage lock square)` row in the table to obtain the `Support mating square` and `Mating square`.
   - Compare White's king square to the `Support mating square`: if equal, play the queen to the `Mating square` (`4.2`); if sharing rank or file, step the king 1 square along that line towards the support mating square (`4.1` Branch 1); otherwise test whether the diagonal step towards the support mating square enters the valid quarter cage, and if so, take an orthogonal step towards the support mating square that stays outside the valid quarter cage (`4.1` Branch 2).

---

## 5. Overall Findings Summary Across the Prose

1. **Missing Termination Authorizations (Potential DEEP RED Mismatches)**:
   - Only `1.1`, `2.1`, and `4.2` authorize game termination (`1.1` and `2.1` via *"if this move produces mate, we are finished"*; `4.2` via *"This is mate"*). Rules `1.2`, `1.3`, `3.1`–`3.6`, and `4.1` unconditionally specify *"Then after Black's move..."* or *"Then after any Black move..."*. Any position in which a literal candidate from `1.2`, `1.3`, `3.1`–`3.6`, or `4.1` delivers checkmate or stalemate (or where `1.1`/`2.1` delivers stalemate) violates the rule's stated continuation.
2. **Omission of Valid-Quarter-Cage Requirement in `3.1`, `3.2`, and `3.3`**:
   - Rule `3.1` moves the queen to a cage lock square of Black's corner and jumps to `4.1` without requiring that White's king be outside the resulting $2\times 4$ or $4\times 2$ block (so a final cage might not be created).
   - Rules `3.2` and `3.3` invert the queen along an edge file or rank without requiring that the resulting position be a valid quarter cage (e.g., White's king could stand inside the inverted quadrant, leaving subsequent rules `3.4`–`3.6` with no valid quarter cage).
3. **Omission of Final-Cage Transition Check in `3.2` and `3.3`**:
   - Unlike `3.4` and `3.5`, Rules `3.2` and `3.3` always continue with `3.1` even if the inversion move itself lands on a cage lock square and forms a final cage.
4. **Testable Uniqueness (`*`) Claims**:
   - Seven rules (`3.1`, `3.2`, `3.3`, `3.5`, `4.1`, `4.2` — six rules; `3.4` and `3.6` are unmarked) carry the `*` mark claiming they allow *"exactly one move"* in positions reached by the method. In particular, `3.1` can supply two moves if both cage lock squares of Black's corner are legally reachable by the queen, and `3.5` can supply multiple moves if two knight-distance squares preserve a valid quarter cage with the same corner.
5. **Definitional & Structural Rough Edges**:
   - **$2\times 2$ valid quarter cage**: Simultaneously satisfies both *"One-rank quarter cage"* and *"One-file quarter cage"*, making *"the one-line quarter cage's cage lock square"* two-valued for a $2\times 2$ cage (though a *"Final cage"* is always $2\times 4$ or $4\times 2$ and unambiguous).
   - **Asymmetric king-guard rule in `1.2`**: Rules `1.1` and `2.1` allow queen moves to *"a square guarded by our king or a square not attacked by the black king/Black"*, whereas `1.2` allows only *"a square not attacked by the black king"*.
   - **Dangling notation in `How to play`**: Line 84 defines **`R`** and **`F`** rule labels for rank and file play, which never appear in any rule.
   - **Single-step Phase 2**: The plan says *"shrink it as much as possible"*, while Phase 2 executes only a single shrinking move (`2.1`) before proceeding forward-only to Phase 3.
