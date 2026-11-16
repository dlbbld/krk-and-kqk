#!/usr/bin/env python3
""" Standalone example program playing KQK endgames via core and selector."""

from pathlib import Path
from typing import Optional

import chess
import chess.pgn

import core
import selector

INITIAL_POSITIONS: tuple[tuple[str, str], ...] = (
    ("Phase 1 entry (no quarter cage)", "8/4K3/6k1/8/3Q4/8/8/8 w - - 0 1"),
    ("Phase 1 entry (invalid quarter cage)", "7k/5Q2/8/8/8/8/2K5/8 w - - 0 1"),
    ("Phase 2 entry (shrinkable valid cage)", "8/5k2/8/8/8/2Q5/1K6/8 w - - 0 1"),
    ("Phase 3 entry (minimal non-final cage)", "6k1/8/5Q2/8/8/8/1K6/8 w - - 0 1"),
    ("Phase 4 entry (final cage ready)", "1k6/3Q4/8/8/8/8/5K2/8 w - - 0 1"),
)


def format_state(state: Optional[core.MethodState]) -> str:
    if state is None:
        return "None"
    mode = state.mode.value if hasattr(state.mode, "value") else str(state.mode)
    return (
        f"{mode}(phase={state.target_phase}, "
        f"rule={state.target_rule}, last={state.last_rule_id})"
    )


def choose_white_candidate(
    board: chess.Board, selection: core.SelectionResult
) -> Optional[core.CandidateMove]:
    legal = [c for c in selection.candidates if c.move in board.legal_moves]
    if not legal:
        return None
    return sorted(legal, key=lambda c: c.uci)[0]


def choose_black_reply(board: chess.Board) -> Optional[chess.Move]:
    legal = sorted(board.legal_moves, key=lambda m: m.uci())
    return legal[0] if legal else None


def play_example_game(
    index: int, label: str, initial_fen: str, max_turns: int = 100
) -> tuple[chess.pgn.Game, list[str]]:
    board = chess.Board(initial_fen)
    if not board.is_valid():
        raise ValueError(f"Illegal initial position for {label}: {initial_fen}")

    state = core.MethodState.initial()
    pgn_game = chess.pgn.Game()
    pgn_game.setup(board)
    pgn_game.headers["Event"] = f"KQK Knight Follow - {label}"
    pgn_game.headers["Site"] = "local"
    pgn_game.headers["Date"] = "2026.11.12"
    pgn_game.headers["Round"] = str(index)
    pgn_game.headers["White"] = "KQK Selector"
    pgn_game.headers["Black"] = "Deterministic UCI-Min"
    pgn_game.headers["SetUp"] = "1"
    pgn_game.headers["FEN"] = initial_fen
    node: chess.pgn.GameNode = pgn_game

    md_lines = [
        f"## Game {index}: {label}",
        "",
        f"- **Initial FEN:** `{initial_fen}`",
        "",
        "| Turn | FEN (before White) | State (in) | Rule | White Candidates | White Move | Black Reply | State (out) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    stop_reason = "max_turns_reached"
    for turn in range(1, max_turns + 1):
        outcome = board.outcome(claim_draw=True)
        if outcome is not None:
            stop_reason = f"chess_outcome ({outcome.termination.name}: {outcome.result()})"
            break
        if state.mode == core.ResumeMode.FINISHED:
            stop_reason = "method_finished"
            break

        fen_before = board.fen()
        state_in_str = format_state(state)
        selection = selector.select_move(board, state)
        legal_candidates = [
            c for c in selection.candidates if c.move in board.legal_moves
        ]
        candidates_str = (
            ", ".join(f"{c.san} ({c.uci})" for c in legal_candidates)
            if legal_candidates
            else "none"
        )
        rule_str = selection.rule_id or f"phase-{selection.phase}-none"

        chosen = choose_white_candidate(board, selection)
        if chosen is None:
            md_lines.append(
                f"| {turn} | `{fen_before}` | `{state_in_str}` | `{rule_str}` | "
                f"{candidates_str} | - | - | `{state_in_str}` |"
            )
            stop_reason = "method_cannot_move"
            break

        white_san = board.san(chosen.move)
        white_str = f"{white_san} ({chosen.uci})"
        board.push(chosen.move)
        node = node.add_variation(chosen.move, comment=f"rule {chosen.rule_id}")

        post_white_outcome = board.outcome(claim_draw=True)
        if post_white_outcome is not None:
            state = core.MethodState(
                mode=core.ResumeMode.FINISHED,
                target_phase=None,
                target_rule=None,
                last_rule_id=chosen.rule_id,
            )
            state_out_str = format_state(state)
            md_lines.append(
                f"| {turn} | `{fen_before}` | `{state_in_str}` | `{chosen.rule_id}` | "
                f"{candidates_str} | {white_str} | - | `{state_out_str}` |"
            )
            stop_reason = (
                f"chess_outcome ({post_white_outcome.termination.name}: "
                f"{post_white_outcome.result()})"
            )
            break

        black_move = choose_black_reply(board)
        if black_move is None:
            stop_reason = "no_legal_black_reply"
            break

        black_san = board.san(black_move)
        black_str = f"{black_san} ({black_move.uci()})"
        post_white_board = board.copy()
        board.push(black_move)
        node = node.add_variation(black_move)

        _, state = selector.advance_state_after_black_reply(
            chosen, black_move, post_white_board=post_white_board
        )
        state_out_str = format_state(state)
        md_lines.append(
            f"| {turn} | `{fen_before}` | `{state_in_str}` | `{chosen.rule_id}` | "
            f"{candidates_str} | {white_str} | {black_str} | `{state_out_str}` |"
        )

        post_black_outcome = board.outcome(claim_draw=True)
        if post_black_outcome is not None:
            stop_reason = (
                f"chess_outcome ({post_black_outcome.termination.name}: "
                f"{post_black_outcome.result()})"
            )
            break

    final_outcome = board.outcome(claim_draw=True)
    result_str = final_outcome.result() if final_outcome is not None else "*"
    pgn_game.headers["Result"] = result_str

    md_lines.extend(
        [
            "",
            f"- **Final FEN:** `{board.fen()}`",
            f"- **Result:** `{result_str}` ({stop_reason})",
            "",
        ]
    )
    return pgn_game, md_lines


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    pgn_blocks: list[str] = []
    md_sections: list[str] = [
        "# KQK Knight Follow Move Log",
        "",
        "Generated by `games.py` using `selector.select_move` and `selector.advance_state_after_black_reply`.",
        "",
    ]

    for idx, (label, fen) in enumerate(INITIAL_POSITIONS, start=1):
        pgn_game, game_md = play_example_game(idx, label, fen)
        exporter = chess.pgn.StringExporter(
            headers=True, variations=True, comments=True
        )
        pgn_blocks.append(pgn_game.accept(exporter).strip())
        md_sections.extend(game_md)

    (base_dir / "games.pgn").write_text("\n\n".join(pgn_blocks) + "\n", encoding="utf-8")
    (base_dir / "games.md").write_text("\n".join(md_sections), encoding="utf-8")


if __name__ == "__main__":
    main()
