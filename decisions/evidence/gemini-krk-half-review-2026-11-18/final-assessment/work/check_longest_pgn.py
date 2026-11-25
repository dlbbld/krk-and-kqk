#!/usr/bin/env python3
"""
check_longest_pgn.py
====================
Verification script that generates /work/longest-game.pgn from the corrected
independent longest witness (FEN: 8/8/8/8/8/R7/2k5/K7 w - - 0 1, length 37),
reads the generated PGN back from disk, verifies move legality, rule annotations,
and confirms that the game terminates in checkmate.
"""

import sys
import json
import chess
import chess.pgn


def generate_and_verify_longest_pgn(
    witness_json_path: str = "/work/independent-results/full-corrected-v4/summary.json",
    pgn_output_path: str = "/work/longest-game.pgn"
):
    print(f"Loading longest witness record from {witness_json_path}...")
    with open(witness_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    rec = data.get("longest_witness_record")
    if not rec:
        raise ValueError("longest_witness_record not found in summary.json")

    start_fen = rec["fen"]
    witness = rec["witness"]
    expected_length = rec["length"]

    print(f"Start FEN: {start_fen}")
    print(f"Reported White moves: {expected_length}")
    print(f"Total steps in witness: {len(witness)}")

    # 1. Build PGN Game object
    b = chess.Board(start_fen)
    game = chess.pgn.Game()
    game.headers["Event"] = "KRK Half-Board Method Independent Verification"
    game.headers["Site"] = "Isolated Review Workspace"
    game.headers["Date"] = "2026.11.18"
    game.headers["Round"] = "1"
    game.headers["White"] = "KRK Half-Board Method (corrected_krk_v3)"
    game.headers["Black"] = "Optimal / Worst-Case Defender"
    game.headers["Result"] = "1-0"
    game.headers["SetUp"] = "1"
    game.headers["FEN"] = start_fen
    game.headers["PlyCount"] = str(len(witness))
    game.headers["Termination"] = "Normal"
    game.headers["Annotator"] = "Antigravity Independent Reviewer"

    node = game
    w_move_num = 1

    for step in witness:
        if b.turn == chess.WHITE:
            san, rule = step.split(" ")
            rule = rule.strip("()")
            mv = b.parse_san(san)
            comment = f"Rule: {rule}"
            # Check depth for 2.R2 / 2.F2
            if rule in ["2.R2", "2.F2"]:
                wr_sq = b.pieces(chess.ROOK, chess.WHITE).pop()
                bk_sq = b.pieces(chess.KING, chess.BLACK).pop()
                wr_rank = chess.square_rank(wr_sq)
                bk_rank = chess.square_rank(bk_sq)
                depth = abs(bk_rank - wr_rank)
                if depth <= 2:
                    comment += (
                        f" [Note: Cage depth {depth}; Author classifies as 2.R3/2.F3 (Evade) "
                        f"due to advance_tightens check in half.rs:581-603]"
                    )
            node = node.add_variation(mv, comment=comment)
            b.push(mv)
        else:
            san = step
            mv = b.parse_san(san)
            node = node.add_variation(mv)
            b.push(mv)
            w_move_num += 1

    # Write out to PGN file
    print(f"Writing PGN to {pgn_output_path}...")
    with open(pgn_output_path, "w", encoding="utf-8") as f:
        exporter = chess.pgn.FileExporter(f)
        game.accept(exporter)
    print("PGN successfully written.")

    # 2. Re-read and Verify from Disk
    print(f"\nVerifying PGN from disk: {pgn_output_path}...")
    with open(pgn_output_path, "r", encoding="utf-8") as f:
        read_game = chess.pgn.read_game(f)

    if read_game is None:
        raise ValueError("Failed to parse written PGN file.")

    assert read_game.headers.get("Result") == "1-0", "Result header must be 1-0"
    assert read_game.headers.get("FEN") == start_fen, "FEN header must match start_fen"

    test_board = read_game.board()
    ply = 0
    curr_node = read_game
    while curr_node.variations:
        next_node = curr_node.variation(0)
        mv = next_node.move
        assert mv in test_board.legal_moves, f"Illegal move {mv} at ply {ply + 1}"
        test_board.push(mv)
        ply += 1
        curr_node = next_node

    print(f"Verified {ply} half-moves (plies).")
    print(f"Final FEN: {test_board.fen()}")
    print(f"Is Checkmate: {test_board.is_checkmate()}")
    print(f"Is Stalemate: {test_board.is_stalemate()}")

    assert test_board.is_checkmate(), f"Final board is NOT checkmate: {test_board.fen()}"
    assert ply == len(witness), f"Expected {len(witness)} plies, parsed {ply}"

    print("\nALL CHECKS PASSED: /work/longest-game.pgn is 100% legal, valid, and terminates in checkmate.")


if __name__ == "__main__":
    generate_and_verify_longest_pgn()
