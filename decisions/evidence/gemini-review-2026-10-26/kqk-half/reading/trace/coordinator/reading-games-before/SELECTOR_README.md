# KQK Half-Board Independent Selector — API and Run Guide

## Overview

[selector.py](file:///work/selector.py) is an independent literal implementation of the KQK half-board playing instructions in [instructions.md](file:///work/instructions.md), using the read-only local `python-chess` 1.11.2 library in `/work/chess` strictly for board representation, legal move generation, check queries, and terminal state detection.

## Python API

```python
import chess
import selector

board = chess.Board("k7/8/1Q6/1K6/8/8/8/8 w - - 0 1")
memory = selector.MethodMemory()  #Initial state: phase=None, transition="start"

result = selector.select_candidates(board, memory)
```

### Data Structures

- **`selector.MethodMemory`**:
  - `phase`: `None` (at game start) or `"ZA"`, `"ZB"`, `"Phase1"`, `"Phase2"`
  - `transition`: `"start"`, `"proceed_phase2"`, `"after_B2"`, `"continue_rule"`, or `"terminal"`
  - `next_rule`: rule ID when `transition == "continue_rule"` (`"ZB3"`, `"ZB5"`, `"B1"`, `"FR1"`, `"FF1"`, etc.)
  - `starting_corner`: `"a8"`, `"h8"`, `"a1"`, or `"h1"` (remembered throughout Phase Zero B)
  - `play_direction`: `"rank"` or `"file"` (remembered throughout Phase Two)
- **`selector.SelectionResult`**:
  - `resolved_phase`: phase active on this White turn
  - `candidates`: list of `CandidateMove` objects for **every** permitted move (including all tied moves and both direction choices when entering Phase Two with both a rank cage and a file cage)
  - `rule_traces`: ordered list of `RuleTrace` diagnostics for each rule checked on this turn, distinguishing `status == "false_condition"` from `status == "true_condition_no_legal_move"` and `status == "supplied_candidates"`
  - `instruction_gap`, `gap_label`, `gap_details`: labelled gap failure if no rule supplies a legal move (no silent fallback)
  - `single_move_violation`: `True` if a rule marked `(*)` supplies more than one candidate move
  - `continuation_mismatch_detected`: `True` if a rule whose continuation requires a Black reply immediately ends the game without explicit termination authorization
- **`CandidateMove.memory_after_black_reply(board_after_black)`**:
  - Returns the `MethodMemory` for White's next turn after Black plays a legal reply resulting in `board_after_black` (resolving `B2`'s conditional `"after Black's move, if there is a half cage, proceed to phase two. Otherwise, continue with B1"` at the exact post-Black-move time specified by the text).

## CLI Commands

### 1. Inspect a Single Position (JSON Output)

Initial position (start of method):
```bash
python3 /work/selector.py inspect \
  --fen "k7/8/1Q6/1K6/8/8/8/8 w - - 0 1" \
  --include-black-replies
```

Continuing from a remembered state (e.g., Phase Zero B at `ZB3` with `starting_corner=a8`):
```bash
python3 /work/selector.py inspect \
  --fen "8/k7/2Q5/1K6/8/8/8/8 w - - 2 2" \
  --phase ZB \
  --transition continue_rule \
  --next-rule ZB3 \
  --starting-corner a8 \
  --include-black-replies
```

### 2. Run a Single Game Trace (JSON Output)

```bash
python3 /work/selector.py game \
  --fen "k7/8/1Q6/1K6/8/8/8/8 w - - 0 1" \
  --candidate-index 0 \
  --black-policy last
```
