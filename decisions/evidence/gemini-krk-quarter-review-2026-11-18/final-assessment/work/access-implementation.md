# Access and Implementation Log (First Stage, Part 2)

> Supplements the frozen [access.md](file:///work/access.md) without modifying it. Frozen input and checkpoint files (`/work/prompt.md`, `/work/instructions.md`, `/work/reading.md`, `/work/access.md`) remain unchanged.

## Runtime, Tools, and Libraries Used

- **Date / Timestamp (UTC metadata):** `2026-11-18T12:58:15Z` onward
- **Observable Model / Effort:** Unchanged from [access.md](file:///work/access.md) (Gemini 4 Argon, High effort; no model switching).
- **Python Version:** `Python 3.14.4`
- **Chess Library:** `python-chess 1.11.2` (used strictly for board representation, legal move generation, and checkmate/stalemate/insufficient-material detection; never used for move search, heuristics, or tablebase lookup).
- **Tools Used in This Stage:** `write_file`, `edit_file`, `run_command` (all sandboxed, no network access, no browsing, no delegation).
- **Clarifications / Additional Method Material Received:** None.

## Files Created

1. [krk_quarter_board.py](file:///work/krk_quarter_board.py) — Literal, standalone implementation of `/work/instructions.md` returning all permitted candidates, preserving phase/rule/Phase-4 lock-square/manoeuvre memory, checking `(*)` single-move claims, raising labelled `INSTRUCTION_GAP(...)` results without fallback, and flagging `DEEP_RED` continuation/exit-state mismatches.
2. [generate_games.py](file:///work/generate_games.py) — Deterministic generator script producing `/work/games.md` directly from `/work/krk_quarter_board.py`.
3. [games.md](file:///work/games.md) — Five complete rule-labelled games with FEN, move, all permitted candidates, selecting rule, remembered state, and documented Black defence policies.
4. [reading-addendum.md](file:///work/reading-addendum.md) — Bounded empirical observations from targeted probes and the five games, keeping chess outcomes and instruction compliance strictly separate.
5. [usability.md](file:///work/usability.md) — Phase-by-phase human usability predictions, plausible mistakes, and untested wording proposals (explicitly distinguishing predictions from observed computation and noting no human testing occurred).
6. [access-implementation.md](file:///work/access-implementation.md) — This file (including run commands and version/edit notes).

## Short Commands for Running the Implementation

Evaluate all permitted White candidates and rule selection for any legal KRK position (White to move):

```bash
python3 /work/krk_quarter_board.py step "8/8/5k2/8/3K4/8/8/R7 w - - 0 1"
```

Play a single rule-labelled game from any starting FEN (tie-break `--white first|last`; deterministic Black defence `--black central|harass`):

```bash
python3 /work/krk_quarter_board.py play "8/8/5k2/8/3K4/8/8/R7 w - - 0 1" --white first --black harass
```

Regenerate `/work/games.md` from the five selected starting positions:

```bash
python3 /work/generate_games.py
```

## Code Revision Notes (Implementation Mistakes vs. Reading Changes)

- **Reading changes:** None. The implementation adheres strictly to the literal reading recorded in [reading.md](file:///work/reading.md).
- **Ordinary implementation fix (1 edit to `krk_quarter_board.py`):** Added `board.is_valid()` and KRK-material validation at entry to `evaluate_white_turn` after a hand-crafted test FEN with adjacent kings (`8/8/8/4k3/3K4/8/8/R7 w - - 0 1`) yielded an empty `board.legal_moves` list and falsely appeared as an `INSTRUCTION_GAP(1.4)` instead of rejecting the illegal input position. No playing rule or reading was altered.

## Bounded Checks Performed (No Exhaustive Search)

- ~55 hand-selected individual-position probes targeting `1.1`–`1.4`, `2.1`–`2.3`, `3.1`–`3.4`, `4.R1`–`4.R4`, `4.F1`–`4.F4`, `5.R1`–`5.R2`, `5.F1`–`5.F2`, and `Corner.A`/`Corner.B` edge cases (stalemate/checkmate traps, diagonal connections in Phase 2, symmetric 4×4 cages in `3.1`, direct Phase 4 starts, board-edge direction flips in Corner Task).
- 5 complete sample games generated into [games.md](file:///work/games.md) plus a verification run of the alternate `2.3` branch (`d7d6`) on Game 3's starting position.
- **No exhaustive enumeration of starting positions or full game-tree search was run in this stage.**
