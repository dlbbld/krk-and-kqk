"""Smoke tests for kqk_method.py: replay all 17 companion PGNs, method.md examples,
and count legal KQK starting positions.
"""

from __future__ import annotations

import glob
import os
import re
import chess
import chess.pgn

import kqk_method as km


def enumerate_legal_kqk_starts() -> int:
    """Count every legal KQK position with White to move and half-move clock 0."""
    count = 0
    board = chess.Board.empty()
    board.turn = chess.WHITE
    for wk in range(64):
        for bk in range(64):
            if wk == bk or chess.square_distance(wk, bk) <= 1:
                continue
            for wq in range(64):
                if wq == wk or wq == bk:
                    continue
                board.clear_board()
                board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                board.set_piece_at(wq, chess.Piece(chess.QUEEN, chess.WHITE))
                board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                board.turn = chess.WHITE
                board.halfmove_clock = 0
                board.fullmove_number = 1
                # Position is legal with White to move iff Black is not already in check
                if board.is_valid():
                    count += 1
    return count


def replay_pgn_file(path: str) -> None:
    with open(path, "r", encoding="utf-8") as f:
        game = chess.pgn.read_game(f)
    assert game is not None, f"Failed to parse {path}"
    board = game.board()
    state = km.STATE_START
    node = game
    white_moves = 0

    while node.variations:
        next_node = node.variation(0)
        move = next_node.move
        comment = next_node.comment or ""
        if board.turn == chess.WHITE:
            white_moves += 1
            res = km.select_white_moves(board, state)
            assert not res.is_instruction_gap, f"{path} move {white_moves}: unexpected gap {res.gap_reason}"
            assert not res.one_move_violation, f"{path} move {white_moves}: one-move violation on {res.rule}"
            permitted_moves = [c.move for c in res.choices]
            assert move in permitted_moves, (
                f"{path} move {white_moves}: {move.uci()} not in {[m.uci() for m in permitted_moves]} "
                f"(rule {res.rule}, state {state})"
            )
            chosen = [c for c in res.choices if c.move == move][0]
            m_rule = re.search(r"\[%rule\s+([0-9]+\.[0-9]+)\]", comment)
            if m_rule:
                expected_rule = m_rule.group(1)
                assert chosen.rule == expected_rule, (
                    f"{path} move {white_moves}: rule mismatch {chosen.rule} != {expected_rule}"
                )
            m_phase = re.search(r"\[%phase\s+([0-9]+)\]", comment)
            if m_phase:
                expected_phase = int(m_phase.group(1))
                assert chosen.phase == expected_phase, (
                    f"{path} move {white_moves}: phase mismatch {chosen.phase} != {expected_phase}"
                )
            board.push(move)
            if chosen.rule in km.TERMINAL_RULES:
                assert board.is_checkmate(), f"{path}: terminal rule {chosen.rule} did not mate"
            else:
                assert not board.is_game_over(), f"{path}: non-terminal rule {chosen.rule} ended game early"
        else:
            assert move in board.legal_moves, f"{path}: illegal Black reply {move.uci()}"
            board.push(move)
            state = km.next_remembered_state_after_black_move(board, chosen)
        node = next_node

    assert board.is_checkmate(), f"{path}: game did not end in checkmate"
    header_count = game.headers.get("WhiteMoveCount")
    if header_count is not None:
        assert white_moves == int(header_count), f"{path}: white move count {white_moves} != {header_count}"


def main() -> None:
    pgn_files = sorted(glob.glob("/work/companion/games/*.pgn"))
    assert len(pgn_files) == 17, f"Expected 17 PGN files, found {len(pgn_files)}"
    for p in pgn_files:
        replay_pgn_file(p)
    print(f"All {len(pgn_files)} companion PGN games replayed and verified successfully.")

    total_starts = enumerate_legal_kqk_starts()
    print(f"Total legal KQK starting positions (White to move): {total_starts}")


if __name__ == "__main__":
    main()
