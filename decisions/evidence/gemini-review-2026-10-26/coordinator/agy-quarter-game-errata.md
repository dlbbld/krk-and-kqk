Continue the same isolated KQK quarter-board written-first review, Gemini 4 Argon HIGH.
Your received first-stage artifacts are preserved separately. No author code or results
have been supplied. This additional input is ordinary chess-legality feedback from a
coordinator replay using python-chess, without importing your selector.

Four selected games replay from valid positions to checkmate. The selected ZA1 game
`game1_zero_a.json` starts from `k1K5/8/8/3Q4/8/8/8/8 w - - 0 1`, which is not legal:
the queen on d5 already attacks Black's king on a8. chess.Board.is_valid() is false,
status 1024 (opposite king in check). It cannot count as a legal complete example.
Two other raw trials, not selected in the final five-game presentation, also have this
initial-position error: `game4_full_phases.json` at
`8/8/3k4/3Q4/2K5/8/8/8 w - - 0 1`, and `game5_corner_escape_long.json` at
`7Q/6k1/8/8/8/8/8/K7 w - - 0 1`.
The coordinator independently confirms your rejection of the original R1 counterexample
`k7/8/2Q5/8/8/8/8/7K w - - 2 2`: that position is invalid for the same reason.

Preserve every existing file, especially reading.md, kqk.py, games.md and all raw trials.
Do not edit or repair the playing method or selector. Save first-stage-errata.md naming
these example errors, and games-supplement.md identifying the four valid selected games
and optionally one newly chosen LEGAL ZA1 example. Save any new game under a new filename,
use your unchanged selector, verify chess.Board.is_valid() before starting and replay
every move legally. Record FEN, memory, rule, all candidates, moves and replies as before.
Three to five valid complete examples suffice. Do not use an engine or author material.

Save access-supplement.md identifying this coordinator mechanics feedback and the repeated
CLI stream-interruption statuses. Preserve initial findings and qualify them by addendum;
do not silently rewrite first-stage history. No exhaustive measurement or harness
preparation yet. Stop after this small supplement. Do not switch models or delegate.
