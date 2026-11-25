#!/usr/bin/env python3
"""Generate and verify /work/longest-game.pgn from the frozen independent longest witness.

This script derives longest-game.pgn strictly from the frozen independent measurement
witness recorded in:
  /work/independent-results/full-independent/work/measurement-summary.json

It NEVER selects a new line or consults author outputs. Both generation and `--check`
verification independently replay the PGN through the unchanged frozen selector
(/work/krk_quarter_board.py) and python-chess, checking:
  - exact match to the frozen independent longest witness and its per-start record,
  - chess legality of every White and Black move,
  - membership of every White move in the frozen selector's permitted candidate set,
  - exact match of each White move's PGN comment to the frozen selector's selecting rule,
  - exact method-memory transitions, single-move (*) compliance, zero DEEP RED mismatches,
  - zero threefold repetitions on either turn and halfmove clock < 100,
  - exact White move count (36), ply count (71), Result header ("1-0"), and checkmate
    explicitly authorized by the final rule (5.F2.2).
"""

from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import io
import json
import os
import sys

import chess
import chess.pgn

import krk_quarter_board as kqb

DEFAULT_SUMMARY = "/work/independent-results/full-independent/work/measurement-summary.json"
DEFAULT_PER_START = "/work/independent-results/full-independent/work/per-start-records.jsonl.gz"
DEFAULT_PGN = "/work/longest-game.pgn"


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def canonical_state(st: kqb.MethodState) -> kqb.MethodState:
    if st.left_phase is None:
        return st
    return kqb.MethodState(
        mode=st.mode,
        phase=st.phase,
        rule=st.rule,
        manoeuvre=st.manoeuvre,
        manoeuvre_step=st.manoeuvre_step,
        phase4_branch=st.phase4_branch,
        rook_lock_sq=st.rook_lock_sq,
        king_lock_sq=st.king_lock_sq,
        left_phase=None,
    )


def load_frozen_witness(summary_path: str) -> tuple[dict, dict]:
    with open(summary_path, "r", encoding="utf-8") as f:
        summary = json.load(f)
    witness = summary["witnesses"]["longest_mating_line"]
    return summary, witness


def find_per_start_record(per_start_path: str, start_fen: str) -> dict | None:
    if not per_start_path or not os.path.exists(per_start_path):
        return None
    opener = gzip.open if per_start_path.endswith(".gz") else open
    with opener(per_start_path, "rt", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("fen") == start_fen:
                return rec
    return None


def generate_pgn(summary_path: str, per_start_path: str, pgn_path: str) -> dict:
    summary, witness = load_frozen_witness(summary_path)
    start_fen = witness["start_fen"]
    steps = witness["steps"]
    expected_white_moves = int(witness["white_moves"])

    if summary["chess_outcomes"]["all_start_max_L"] != expected_white_moves:
        raise ValueError(
            f"Summary all_start_max_L={summary['chess_outcomes']['all_start_max_L']} "
            f"!= witness white_moves={expected_white_moves}"
        )

    per_start_rec = find_per_start_record(per_start_path, start_fen)
    if per_start_rec is None:
        raise ValueError(f"Start FEN {start_fen} not found in {per_start_path}")
    if (
        per_start_rec.get("L") != expected_white_moves
        or not per_start_rec.get("succeeds_all_branches")
        or not per_start_rec.get("all_mates_authorized")
    ):
        raise ValueError(f"Per-start record mismatch for {start_fen}: {per_start_rec}")

    board = chess.Board(start_fen)
    state = kqb.initial_state()

    game = chess.pgn.Game()
    game.headers["Event"] = "KRK Quarter-Board Independent Longest Witness"
    game.headers["Site"] = "Independent Frozen Selector Exhaustive Measurement"
    game.headers["Date"] = "2026.11.18"
    game.headers["Round"] = "-"
    game.headers["White"] = "KRK Quarter-Board (frozen krk_quarter_board.py)"
    game.headers["Black"] = "Longest Legal Defence"
    game.headers["Result"] = "1-0"
    game.headers["SetUp"] = "1"
    game.headers["FEN"] = start_fen
    game.headers["PlyCount"] = str(2 * expected_white_moves - 1)

    node: chess.pgn.GameNode = game
    white_moves_played = 0

    for idx, st in enumerate(steps, start=1):
        if st["move_number"] != idx:
            raise ValueError(f"Step {idx}: move_number={st['move_number']}")
        if board.fen() != st["fen_before_white"]:
            raise ValueError(
                f"Step {idx}: FEN mismatch {board.fen()} != {st['fen_before_white']}"
            )
        if canonical_state(state).summary() != st["method_state"]:
            raise ValueError(
                f"Step {idx}: state mismatch {canonical_state(state).summary()} != {st['method_state']}"
            )

        res = kqb.evaluate_white_turn(board, state)
        if res.instruction_gap is not None:
            raise ValueError(f"Step {idx}: unexpected instruction gap {res.instruction_gap}")
        if res.star_violation:
            raise ValueError(f"Step {idx}: unexpected (*) violation")
        if res.selecting_rule != st["selecting_rule"]:
            raise ValueError(
                f"Step {idx}: selecting_rule mismatch {res.selecting_rule} != {st['selecting_rule']}"
            )

        w_uci = st["white_move"]
        w_move = chess.Move.from_uci(w_uci)
        if w_move not in board.legal_moves:
            raise ValueError(f"Step {idx}: illegal White move {w_uci}")

        matching_cands = [
            c for c in res.candidates
            if c.move == w_move and c.continuation.description == st["continuation"]
        ]
        if len(matching_cands) != 1:
            raise ValueError(
                f"Step {idx}: expected 1 matching candidate for {w_uci}/{st['continuation']}, "
                f"got {len(matching_cands)}"
            )
        chosen = matching_cands[0]
        if chosen.white_move_mismatches:
            raise ValueError(f"Step {idx}: unexpected white_move_mismatches={chosen.white_move_mismatches}")

        board.push(w_move)
        white_moves_played += 1
        node = node.add_variation(w_move, comment=res.selecting_rule)

        b_uci = st["black_move"]
        if b_uci is None:
            if not board.is_checkmate():
                raise ValueError(f"Step {idx}: final position is not checkmate: {board.fen()}")
            if chosen.continuation.kind != "expect_mate":
                raise ValueError(
                    f"Step {idx}: final checkmate not authorized by continuation {chosen.continuation.kind}"
                )
            if idx != expected_white_moves:
                raise ValueError(f"Step {idx}: terminated early before move {expected_white_moves}")
        else:
            if board.is_game_over():
                raise ValueError(f"Step {idx}: unexpected early game over at {board.fen()}")
            b_move = chess.Move.from_uci(b_uci)
            if b_move not in board.legal_moves:
                raise ValueError(f"Step {idx}: illegal Black move {b_uci}")
            board.push(b_move)
            node = node.add_variation(b_move)
            next_state, post_mm = kqb.advance_after_black_reply(
                board, res.active_state, chosen.continuation
            )
            if post_mm:
                raise ValueError(f"Step {idx}: unexpected post_black_mismatches={post_mm}")
            state = next_state

    if white_moves_played != expected_white_moves:
        raise ValueError(f"Played {white_moves_played} White moves != {expected_white_moves}")

    exporter = chess.pgn.StringExporter(headers=True, variations=False, comments=True, columns=80)
    pgn_text = game.accept(exporter).strip() + "\n"
    with open(pgn_path, "w", encoding="utf-8") as f:
        f.write(pgn_text)

    return verify_pgn(pgn_path, summary_path, per_start_path)


def verify_pgn(pgn_path: str, summary_path: str, per_start_path: str) -> dict:
    summary, witness = load_frozen_witness(summary_path)
    expected_fen = witness["start_fen"]
    expected_steps = witness["steps"]
    expected_white_moves = int(witness["white_moves"])

    with open(pgn_path, "r", encoding="utf-8") as f:
        pgn_text = f.read()

    game = chess.pgn.read_game(io.StringIO(pgn_text))
    if game is None:
        raise ValueError(f"Could not parse PGN from {pgn_path}")
    if game.errors:
        raise ValueError(f"PGN parser errors: {game.errors}")

    errors: list[str] = []
    if game.headers.get("SetUp") != "1":
        errors.append(f"Missing/wrong SetUp header: {game.headers.get('SetUp')!r}")
    if game.headers.get("FEN") != expected_fen:
        errors.append(f"FEN header {game.headers.get('FEN')!r} != {expected_fen!r}")
    if game.headers.get("Result") != "1-0":
        errors.append(f"Result header {game.headers.get('Result')!r} != '1-0'")

    board = game.board()
    if board.fen() != expected_fen:
        errors.append(f"Initial board FEN {board.fen()!r} != {expected_fen!r}")

    state = kqb.initial_state()
    white_board_counts: Counter[tuple] = Counter()
    black_board_counts: Counter[tuple] = Counter()

    white_move_count = 0
    black_move_count = 0
    tied_white_moves = 0
    final_checkmate_authorized = False
    final_selecting_rule: str | None = None

    node: chess.pgn.GameNode = game
    step_idx = 0
    last_active_state: kqb.MethodState | None = None
    last_chosen: kqb.Candidate | None = None

    while node.variations:
        next_node = node.variations[0]
        move = next_node.move
        if move not in board.legal_moves:
            errors.append(f"Illegal move {move.uci()} at FEN {board.fen()}")
            break

        if board.turn == chess.WHITE:
            step_idx += 1
            white_move_count += 1
            wk, wr, bk = kqb.get_krk_pieces(board)
            white_board_counts[(wk, wr, bk)] += 1

            res = kqb.evaluate_white_turn(board, state)
            if res.instruction_gap is not None:
                errors.append(f"Move {step_idx}: selector gap {res.instruction_gap}")
            if res.star_violation:
                errors.append(f"Move {step_idx}: (*) violation")
            if res.diagnostics:
                errors.append(f"Move {step_idx}: unexpected diagnostics {res.diagnostics}")

            comment = next_node.comment.strip()
            if comment != res.selecting_rule:
                errors.append(
                    f"Move {step_idx}: PGN rule comment {comment!r} != selector rule {res.selecting_rule!r}"
                )

            cands = [c for c in res.candidates if c.move == move]
            if not cands:
                errors.append(
                    f"Move {step_idx}: {move.uci()} not in selector candidates "
                    f"{[c.move.uci() for c in res.candidates]}"
                )
                break
            if len(res.candidates) > 1:
                tied_white_moves += 1

            if step_idx <= len(expected_steps):
                exp = expected_steps[step_idx - 1]
                if move.uci() != exp["white_move"]:
                    errors.append(
                        f"Move {step_idx}: PGN White move {move.uci()} != witness {exp['white_move']}"
                    )
                if comment != exp["selecting_rule"]:
                    errors.append(
                        f"Move {step_idx}: PGN comment {comment!r} != witness {exp['selecting_rule']!r}"
                    )

            chosen = cands[0]
            if chosen.white_move_mismatches:
                errors.append(f"Move {step_idx}: white_move_mismatches={chosen.white_move_mismatches}")

            board.push(move)
            final_selecting_rule = res.selecting_rule
            final_checkmate_authorized = chosen.continuation.kind == "expect_mate"

            if board.is_checkmate():
                if not final_checkmate_authorized:
                    errors.append(
                        f"Move {step_idx}: unauthorized checkmate under rule {res.selecting_rule}"
                    )
                if next_node.variations:
                    errors.append(f"Move {step_idx}: extra moves after checkmate")
            else:
                if board.is_game_over():
                    errors.append(f"Move {step_idx}: non-mate game over at {board.fen()}")
                if not next_node.variations:
                    errors.append(f"Move {step_idx}: game ended without mate at {board.fen()}")

            last_active_state = res.active_state
            last_chosen = chosen
        else:
            black_move_count += 1
            wk, wr, bk = kqb.get_krk_pieces(board)
            black_board_counts[(wk, wr, bk)] += 1

            if step_idx <= len(expected_steps):
                exp = expected_steps[step_idx - 1]
                if move.uci() != exp["black_move"]:
                    errors.append(
                        f"Move {step_idx}: PGN Black move {move.uci()} != witness {exp['black_move']}"
                    )

            board.push(move)
            if len(board.pieces(chess.ROOK, chess.WHITE)) != 1:
                errors.append(f"Move {step_idx}: White rook captured after Black move {move.uci()}")
            assert last_active_state is not None and last_chosen is not None
            next_state, post_mm = kqb.advance_after_black_reply(
                board, last_active_state, last_chosen.continuation
            )
            if post_mm:
                errors.append(f"Move {step_idx}: post_black_mismatches={post_mm}")
            state = next_state

        node = next_node

    if white_move_count != expected_white_moves:
        errors.append(f"White move count {white_move_count} != expected {expected_white_moves}")
    if black_move_count != expected_white_moves - 1:
        errors.append(f"Black move count {black_move_count} != expected {expected_white_moves - 1}")
    total_plies = white_move_count + black_move_count
    if game.headers.get("PlyCount") != str(total_plies):
        errors.append(f"PlyCount header {game.headers.get('PlyCount')!r} != {str(total_plies)!r}")
    if not board.is_checkmate():
        errors.append(f"Final position is not checkmate: {board.fen()}")
    if not final_checkmate_authorized:
        errors.append("Final checkmate was not authorized by the selecting rule")
    if board.halfmove_clock >= 100:
        errors.append(f"Halfmove clock reached 50-move limit: {board.halfmove_clock}")
    max_w_occ = max(white_board_counts.values()) if white_board_counts else 0
    max_b_occ = max(black_board_counts.values()) if black_board_counts else 0
    if max_w_occ >= 3 or max_b_occ >= 3:
        errors.append(f"Threefold repetition detected: white={max_w_occ}, black={max_b_occ}")

    per_start_rec = find_per_start_record(per_start_path, expected_fen)
    per_start_matches = (
        per_start_rec is not None
        and per_start_rec.get("L") == white_move_count
        and bool(per_start_rec.get("succeeds_all_branches"))
        and bool(per_start_rec.get("all_mates_authorized"))
    )
    if not per_start_matches:
        errors.append(f"Per-start record mismatch for {expected_fen}: {per_start_rec}")

    report = {
        "verified_ok": len(errors) == 0,
        "errors": errors,
        "pgn_path": pgn_path,
        "pgn_sha256": sha256_file(pgn_path),
        "source_summary_path": summary_path,
        "source_summary_sha256": sha256_file(summary_path),
        "frozen_selector_sha256": sha256_file(kqb.__file__),
        "start_fen": expected_fen,
        "final_fen": board.fen(),
        "white_moves": white_move_count,
        "black_moves": black_move_count,
        "total_plies": total_plies,
        "final_halfmove_clock": board.halfmove_clock,
        "final_is_checkmate": board.is_checkmate(),
        "final_selecting_rule": final_selecting_rule,
        "final_checkmate_authorized": final_checkmate_authorized,
        "tied_white_moves_on_line": tied_white_moves,
        "max_white_turn_board_occurrences": max_w_occ,
        "max_black_turn_board_occurrences": max_b_occ,
        "matches_frozen_independent_witness": len(errors) == 0,
        "per_start_record_matches": per_start_matches,
        "global_max_L_from_summary": summary["chess_outcomes"]["all_start_max_L"],
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate and verify longest-game.pgn from the frozen independent longest witness."
    )
    parser.add_argument("--summary", default=DEFAULT_SUMMARY, help="Frozen independent measurement-summary.json")
    parser.add_argument("--per-start", default=DEFAULT_PER_START, help="Frozen independent per-start-records.jsonl.gz")
    parser.add_argument("--output", default=DEFAULT_PGN, help="Output PGN path (default: /work/longest-game.pgn)")
    parser.add_argument("--check", action="store_true", help="Only verify existing PGN without rewriting it")
    args = parser.parse_args()

    if args.check:
        report = verify_pgn(args.output, args.summary, args.per_start)
    else:
        report = generate_pgn(args.summary, args.per_start, args.output)

    print(json.dumps(report, indent=2))
    return 0 if report["verified_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
