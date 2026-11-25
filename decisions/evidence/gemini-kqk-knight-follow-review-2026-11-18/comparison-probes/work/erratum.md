# Erratum to Frozen Initial Reading (`reading.md`)

`reading.md` is kept unchanged as frozen prior to implementation. Bounded executable checks using `/work/knight_follow.py` and `python-chess` 1.11.2 identified two concrete chess/context errors in examples cited in `reading.md`, recorded here with executable evidence.

## 1. Illegal-Check Squares Cited in Finding F5 (`reading.md`, line 324)

- **Original text in `reading.md` (Finding F5):**
  > "Taken literally on an arbitrary position with Black's king in corner `a8`, the queen can reach **two** lock squares (`Qd7` and `Qb5` from e.g. `d5`, `f5`, `d3`, `c6`) or **zero** lock squares (e.g., from `h4`, `e3`, `c3`)."
- **Error:** With Black's king on `a8` and White to move, placing White's queen on **`d5`** or **`c6`** is an **illegal chess position**, because both `d5` and `c6` lie on the `a8-h1` diagonal and leave Black's king in check on White's turn.
- **Corrected legal examples:** **`f5`** (`k7/8/8/5Q2/8/8/8/7K w - - 0 1`) and **`d3`** (`k7/8/8/8/8/3Q4/8/7K w - - 0 1`) are legal positions where direct evaluation of Rule `3.1` (`--memory rule:3.1`) yields **two** legal moves (`Qb5`, `Qd7`), triggering `UNIQUENESS_CLAIM_VIOLATION`. Similarly, **`h4`** (`k7/8/8/8/7Q/8/8/7K w - - 0 1`), **`e3`**, and **`c3`** are legal positions where direct evaluation of Rule `3.1` yields **zero** legal moves (`UNIQUENESS_CLAIM_VIOLATION` + `INSTRUCTION_GAP`).
- **Scope clarification:** Starting from `--memory phase:1`, all five of those legal `BK = a8` positions enter **Phase 2** (`2.1`), not Phase 3 (`3.1`). Whether any position with 0 or 2 lock-square moves at Rule `3.1` is *reachable* from `phase:1` across the full starting domain remains untested in this bounded stage.
- **Executable evidence:**
  ```bash
  python3 -c 'import chess; print(chess.Board("k7/8/8/3Q4/8/8/8/7K w - - 0 1").is_valid(), chess.Board("k7/8/2Q5/8/8/8/8/7K w - - 0 1").is_valid())'
  # -> False False
  python3 /work/knight_follow.py "k7/8/8/5Q2/8/8/8/7K w - - 0 1" --memory rule:3.1
  # -> Selecting rule: 3.1 (*) | Status: mismatches_present | Candidates (2): Qb5, Qd7 | [UNIQUENESS_CLAIM_VIOLATION]
  python3 /work/knight_follow.py "k7/8/8/8/7Q/8/8/7K w - - 0 1" --memory rule:3.1
  # -> Selecting rule: 3.1 (*) | Status: instruction_gap | Candidates (0) | [UNIQUENESS_CLAIM_VIOLATION], [INSTRUCTION_GAP]
  ```

## 2. Phase Context of Example `BK = b7, Q = d4, WK = h1` in Finding F16 (`reading.md`, line 426)

- **Original text in `reading.md` (Finding F16, item 3):**
  > "`3.4` (e.g., `BK = b7, Q = d4, WK = h1` ties `Qd6` and `Qc5`)"
- **Clarification:** Starting from `--memory phase:1`, `8/1k6/8/8/3Q4/8/8/7K w - - 0 1` enters **Phase 2** (`2.1`), where `Qc5` and `Qd6` tie at minimum cage size 12. It exercises the `3.4` tie (`Qc5`, `Qd6`) when reached in **Phase 3** (`--memory rule:3.1` or `--memory phase:3`, as occurs in Game 3 move 2 of `/work/games.md` after `1. [2.1] Qd4 Kb7`!).
- **Executable evidence:**
  ```bash
  python3 /work/knight_follow.py "8/1k6/8/8/3Q4/8/8/7K w - - 0 1" --memory phase:1
  # -> Entered phase: 2 | Selecting rule: 2.1 | Candidates (2): Qc5, Qd6
  python3 /work/knight_follow.py "8/1k6/8/8/3Q4/8/8/7K w - - 0 1" --memory rule:3.1
  # -> Entered phase: 3 | Selecting rule: 3.4 | Candidates (2): Qc5, Qd6
  ```

## 3. Bounded-Check Outcome on Other `reading.md` Findings

- Across all 5 complete replayed games in `/work/games.md` (50 total White moves covering all 12 rules) and the 20 bounded single-position checks run in this stage, **no** `INSTRUCTION_GAP`, `UNIQUENESS_CLAIM_VIOLATION`, or `DEEP_RED_*` mismatch occurred along any path starting from `phase:1`.
- This bounded check does **not** prove absence of gaps, `(*)` violations, or DEEP RED mismatches over the full legal KQK starting domain; those remain open findings to test in a later exhaustive measurement stage.
