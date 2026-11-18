#!/usr/bin/env python3
"""Generate games.md from five bounded, rule-labelled games of krk_quarter_board.py."""

from __future__ import annotations

import chess
import krk_quarter_board as kqb

GAMES = [
    (
        "Game 1: All Five Phases (1 -> 2 -> 3 -> 4.R -> 5.R) with Rook-Harassment Defence",
        "8/8/5k2/8/3K4/8/8/R7 w - - 0 1",
        "Lexicographically first UCI move among all permitted White candidates (`white_first_lex`).",
        "Rook-harassment defence (`black_harass_rook_or_corner`): captures an undefended rook immediately if legal; otherwise chooses the legal Black king move minimizing Chebyshev distance to the rook, breaking ties by minimizing distance to the nearest corner, then distance to White's king, then reverse UCI order.",
        "Exercises every phase in sequence (Phase 1 `1.4` and `1.3` -> Phase 2 `2.2` -> Phase 3 `3.1`, `3.4`, `3.3` -> Phase 4.R `4.R4`, `4.R1`, `4.R2` -> Phase 5.R `5.R1`), including multiple tied candidate sets.",
        kqb.white_first_lex,
        kqb.black_harass_rook_or_corner,
    ),
    (
        "Game 2: Long Defence (23 White Moves) with 3.2 Manoeuvre, 4.R3 Backward Step, and 5.R2 Wait-and-Mate",
        "8/8/3k4/8/8/5K2/8/R7 w - - 0 1",
        "Lexicographically last UCI move among all permitted White candidates (`white_last_lex`).",
        "Rook-harassment defence (`black_harass_rook_or_corner`): captures undefended rook if legal; otherwise minimizes distance to rook, then nearest corner, then White king.",
        "Exercises long resistance (23 White moves), `1.4` -> `1.2` skipping Phase 2, repeated `3.3` + `3.2` two-move shrink manoeuvres, `4.R3` opposition backward step, `4.R4` diagonal and rank-approach branches, `4.R1` shrinks, `4.R2`, and `5.R2` wait-and-mate.",
        kqb.white_last_lex,
        kqb.black_harass_rook_or_corner,
    ),
    (
        "Game 3: Edge/Corner Shared-Line Start (2.3 Tied Choice -> 2.2 -> 4.F -> 5.F, 14 White Moves)",
        "k7/2KR4/8/8/8/8/8/8 w - - 0 1",
        "Lexicographically last UCI move among all permitted White candidates (`white_last_lex`), deliberately selecting `d7d8` over `d7d6` on move 1 to test the long-branch consequence of a permitted `2.3` tie (choosing `d7d6` instead mates in 3 moves).",
        "Central/delay defence (`black_stay_central_or_delay`): captures undefended rook if legal; otherwise maximizes distance from the nearest board edge, then distance from the nearest corner, then distance from White's king.",
        "Exercises direct Phase 2 entry (connected, no quarter cage), Rule `2.3` tied perpendicular step (`d7d8` vs `d7d6`), the post-Black conditional returning to `2.1`, Rule `2.2` jumping directly to Phase 4.F (one-file quarter cage), full `4.F1`/`4.F4`/`4.F2` play, and `5.F2` wait-and-mate.",
        kqb.white_last_lex,
        kqb.black_stay_central_or_delay,
    ),
    (
        "Game 4: Stalemate-Risk Invalid 2x2 Quarter Cage Start (2.2 -> 4.F2 -> 5.F1)",
        "8/8/8/8/8/2K5/1R6/k7 w - - 0 1",
        "Lexicographically first UCI move among all permitted White candidates (`white_first_lex`), choosing `b2b3` from four tied `2.2` moves (`b2b3`, `b2b4`, `b2c2`, `b2d2`).",
        "Rook-harassment defence (`black_harass_rook_or_corner`).",
        "Exercises a corner stalemate-risk setup: Black's king on `a1` sits inside an *invalid* 2x2 quarter cage (`a1..b2`, guarded by `Kc3`), which would be stalemate if Black were to move. Phase 2 entry fires specifically on `'there is an invalid quarter cage'`, `2.2` resolves it into a valid one-file cage, and `4.F2` -> `5.F1` finishes directly.",
        kqb.white_first_lex,
        kqb.black_harass_rook_or_corner,
    ),
    (
        "Game 5: Corner Opposition Stalemate Prevention (1.1 -> Corner Mating Task A with Edge Flip)",
        "k7/8/K7/8/8/8/8/1R6 w - - 0 1",
        "All moves are marked `(*)` and yield unique candidates (`white_first_lex`).",
        "Central/delay defence (`black_stay_central_or_delay`); in fact Black has exactly one legal reply after moves 1 and 2 (`a8b8`, then `b8a8`), matching the Note in `instructions.md`.",
        "Exercises Rule `1.1` stalemate prevention, the three-move Corner Mating Task A manoeuvre (`Corner.A.1` -> `Corner.A.2` -> `Corner.A.3`), and the step-2 board-edge reversal clause (`'If that would leave the board, move it one square the other way instead'`, moving `c1 -> c2`).",
        kqb.white_first_lex,
        kqb.black_stay_central_or_delay,
    ),
]


def format_games_md() -> str:
    lines: list[str] = [
        "# Complete Rule-Labelled Sample Games",
        "",
        "Generated directly by running `/work/krk_quarter_board.py` via `/work/generate_games.py`.",
        "No chess engine or tablebase is used for either side; White follows the literal rules of `/work/instructions.md` (with all permitted tied candidates listed on every move), and Black follows the deterministic geometric defence policy stated for each game.",
        "",
        "### Summary Table",
        "",
        "| Game | Start FEN | White Moves | Chess Outcome | Instruction Mismatches / Gaps / `(*)` Violations |",
        "|---|---|---:|---|---|",
    ]

    results = []
    for title, fen, w_desc, b_desc, purpose, w_sel, b_sel in GAMES:
        res = kqb.play_game(fen, w_sel, b_sel, max_white_moves=60)
        results.append((title, fen, w_desc, b_desc, purpose, res))
        mm_count = sum(len(r.white_mismatches) + len(r.post_black_mismatches) for r in res["records"])
        gap_count = sum(1 for r in res["records"] if r.instruction_gap)
        sv_count = sum(1 for r in res["records"] if r.star_violation)
        lines.append(
            f"| {title.split(':')[0]} | `{fen}` | {res['white_moves']} | `{res['outcome']}` | "
            f"mismatches={mm_count}, gaps={gap_count}, star_violations={sv_count} |"
        )

    lines.append("")

    for title, fen, w_desc, b_desc, purpose, res in results:
        lines.extend([
            "---",
            "",
            f"## {title}",
            "",
            f"- **Starting FEN:** `{fen}`",
            f"- **Purpose:** {purpose}",
            f"- **White tie-breaking policy:** {w_desc}",
            f"- **Black reply policy:** {b_desc}",
            f"- **Result:** `{res['outcome']}` in **{res['white_moves']} White moves** (final FEN: `{res['final_fen']}`).",
            "",
            "| # | FEN before White move | Rule | White move (all permitted) | Remembered state (entry → active → after Black) | Black reply |",
            "|---:|---|---|---|---|---|",
        ])
        for r in res["records"]:
            star = " `(*)`" if r.single_move_claimed else ""
            all_c = ", ".join(f"`{m}`" for m in r.all_white_candidates)
            w_str = f"**`{r.chosen_white_move}`**" if r.chosen_white_move else "*(gap)*"
            if len(r.all_white_candidates) > 1:
                w_str += f" (tied: {all_c})"
            b_str = f"`{r.black_move}`" if r.black_move else "— (mate)"
            state_str = f"`{r.state_before_white}` → `{r.active_state}`"
            if r.state_after_black:
                state_str += f" → `{r.state_after_black}`"
            lines.append(
                f"| {r.move_number} | `{r.fen_before_white}` | `{r.selecting_rule}`{star} | {w_str} | {state_str} | {b_str} |"
            )
        lines.append("")

    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    md = format_games_md()
    with open("/work/games.md", "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Wrote /work/games.md ({len(md)} bytes)")
