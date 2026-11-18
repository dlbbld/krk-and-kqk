#!/usr/bin/env python3
"""Replay and verify the independent longest-line witness and cross-check per-start records.

Uses the exact frozen selector `/work/krk_quarter_board.py` and ordinary `python-chess`.
Reads `/work/independent-results/full-independent/work/measurement-summary.json` and
`/work/independent-results/full-independent/work/per-start-records.jsonl.gz` without
modifying any frozen or result files. Saves structured verification output to
`/work/replay-independent.json`.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
import gzip
import hashlib
import json
import os
from typing import Any

import chess

import krk_quarter_board as kqb

SUMMARY_PATH = "/work/independent-results/full-independent/work/measurement-summary.json"
PER_START_GZ_PATH = "/work/independent-results/full-independent/work/per-start-records.jsonl.gz"
OUTPUT_JSON_PATH = "/work/replay-independent.json"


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


def replay_longest_witness(summary: dict[str, Any]) -> dict[str, Any]:
    witness = summary["witnesses"]["longest_mating_line"]
    start_fen = witness["start_fen"]
    recorded_L = witness["white_moves"]
    steps = witness["steps"]

    board = chess.Board(start_fen)
    assert board.is_valid() and board.turn == chess.WHITE
    assert board.halfmove_clock == 0 and not board.castling_rights and board.ep_square is None

    state = kqb.initial_state()
    white_board_occ: Counter[tuple] = Counter()
    black_board_occ: Counter[tuple] = Counter()
    verified_steps: list[dict[str, Any]] = []
    errors: list[str] = []

    if len(steps) != recorded_L:
        errors.append(f"Step count {len(steps)} != recorded white_moves {recorded_L}")

    for idx, rec in enumerate(steps, start=1):
        if rec["move_number"] != idx:
            errors.append(f"Move {idx}: recorded move_number={rec['move_number']}")
        actual_fen = board.fen()
        if actual_fen != rec["fen_before_white"]:
            errors.append(f"Move {idx}: FEN mismatch actual={actual_fen} vs rec={rec['fen_before_white']}")

        # Track actual board-history repetition on White's turn
        wk, wr, bk = kqb.get_krk_pieces(board)
        w_key = (wk, wr, bk, "W")
        white_board_occ[w_key] += 1
        if white_board_occ[w_key] >= 3:
            errors.append(f"Move {idx}: claimable threefold repetition on White turn ({actual_fen})")
        if board.halfmove_clock >= 100:
            errors.append(f"Move {idx}: halfmove_clock={board.halfmove_clock} >= 100 on White turn")

        st_summary = canonical_state(state).summary()
        if st_summary != rec["method_state"]:
            errors.append(f"Move {idx}: method_state mismatch actual='{st_summary}' vs rec='{rec['method_state']}'")

        step_res = kqb.evaluate_white_turn(board, state)
        if step_res.instruction_gap is not None:
            errors.append(f"Move {idx}: unexpected instruction_gap {step_res.instruction_gap}")
        if step_res.star_violation:
            errors.append(f"Move {idx}: unexpected star_violation")
        if step_res.selecting_rule != rec["selecting_rule"]:
            errors.append(f"Move {idx}: rule mismatch actual={step_res.selecting_rule} vs rec={rec['selecting_rule']}")
        if step_res.single_move_claimed != rec["single_move_claimed"]:
            errors.append(f"Move {idx}: single_move_claimed mismatch")
        act_summary = canonical_state(step_res.active_state).summary()
        if act_summary != rec["active_state"]:
            errors.append(f"Move {idx}: active_state mismatch actual='{act_summary}' vs rec='{rec['active_state']}'")

        w_uci = rec["white_move"]
        w_move = chess.Move.from_uci(w_uci)
        if w_move not in board.legal_moves:
            errors.append(f"Move {idx}: White move {w_uci} is illegal")

        matching_cands = [
            c for c in step_res.candidates
            if c.move == w_move and c.continuation.description == rec["continuation"]
        ]
        if not matching_cands:
            errors.append(
                f"Move {idx}: White move {w_uci} with continuation '{rec['continuation']}' not in permitted candidates "
                f"{[(c.move.uci(), c.continuation.description) for c in step_res.candidates]}"
            )
            break
        chosen = matching_cands[0]
        if chosen.white_move_mismatches:
            errors.append(f"Move {idx}: unexpected white_move_mismatches={chosen.white_move_mismatches}")

        w_san = board.san(w_move)
        board.push(w_move)

        step_info: dict[str, Any] = {
            "move_number": idx,
            "fen_before_white": actual_fen,
            "method_state": st_summary,
            "active_state": act_summary,
            "selecting_rule": step_res.selecting_rule,
            "single_move_claimed": step_res.single_move_claimed,
            "all_permitted_white_moves": [c.move.uci() for c in step_res.candidates],
            "white_move_uci": w_uci,
            "white_move_san": w_san,
            "continuation": chosen.continuation.description,
            "white_board_occ_count": white_board_occ[w_key],
            "halfmove_clock_after_white": board.halfmove_clock,
        }

        b_uci = rec["black_move"]
        if idx == len(steps):
            if b_uci is not None:
                errors.append(f"Move {idx}: expected black_move=None on final move, got {b_uci}")
            if chosen.continuation.kind != "expect_mate":
                errors.append(f"Move {idx}: final checkmate not authorized by continuation kind={chosen.continuation.kind}")
            if not board.is_checkmate():
                errors.append(f"Move {idx}: final position {board.fen()} is NOT checkmate!")
            step_info["black_move_uci"] = None
            step_info["black_move_san"] = None
            step_info["final_fen"] = board.fen()
            step_info["is_checkmate"] = board.is_checkmate()
            step_info["checkmate_authorized"] = chosen.continuation.kind == "expect_mate"
        else:
            if b_uci is None:
                errors.append(f"Move {idx}: missing black_move before final move")
                break
            if board.is_game_over():
                errors.append(f"Move {idx}: premature game over after White move {w_uci}: {board.fen()}")
                break
            if board.halfmove_clock >= 100:
                errors.append(f"Move {idx}: halfmove_clock={board.halfmove_clock} >= 100 on Black turn")

            bwk, bwr, bbk = kqb.get_krk_pieces(board)
            b_key = (bwk, bwr, bbk, "B")
            black_board_occ[b_key] += 1
            if black_board_occ[b_key] >= 3:
                errors.append(f"Move {idx}: claimable threefold repetition on Black turn ({board.fen()})")

            b_move = chess.Move.from_uci(b_uci)
            if b_move not in board.legal_moves:
                errors.append(f"Move {idx}: Black reply {b_uci} is illegal in {board.fen()}")
                break
            b_san = board.san(b_move)
            board.push(b_move)

            next_state, post_mm = kqb.advance_after_black_reply(board, step_res.active_state, chosen.continuation)
            if post_mm:
                errors.append(f"Move {idx}: unexpected post_black_mismatches={post_mm}")
            state = next_state

            step_info["black_move_uci"] = b_uci
            step_info["black_move_san"] = b_san
            step_info["black_board_occ_count"] = black_board_occ[b_key]
            step_info["state_after_black"] = canonical_state(state).summary()

        verified_steps.append(step_info)

    return {
        "start_fen": start_fen,
        "final_fen": board.fen(),
        "recorded_white_moves": recorded_L,
        "replayed_white_moves": len(verified_steps),
        "final_is_checkmate": board.is_checkmate(),
        "final_halfmove_clock": board.halfmove_clock,
        "max_white_turn_board_occurrences": max(white_board_occ.values()) if white_board_occ else 0,
        "max_black_turn_board_occurrences": max(black_board_occ.values()) if black_board_occ else 0,
        "tied_choice_moves_on_line": [
            {"move_number": s["move_number"], "rule": s["selecting_rule"], "chosen": s["white_move_uci"], "all_permitted": s["all_permitted_white_moves"]}
            for s in verified_steps if len(s["all_permitted_white_moves"]) > 1
        ],
        "errors": errors,
        "verified_ok": len(errors) == 0 and board.is_checkmate() and len(verified_steps) == recorded_L,
        "steps": verified_steps,
    }


def audit_per_start_jsonl(summary: dict[str, Any]) -> dict[str, Any]:
    """Stream-verify committed per-start-records.jsonl.gz against measurement-summary.json."""
    total_rows = 0
    unique_fens: set[str] = set()
    ok_count = 0
    auth_count = 0
    fail_rows = 0
    audit_rows = 0
    sum_L = 0
    min_L: int | None = None
    max_L = -1
    L_hist: Counter[int] = Counter()
    max_L_fens: list[str] = []

    with gzip.open(PER_START_GZ_PATH, "rt", encoding="utf-8") as gz:
        for line in gz:
            rec = json.loads(line)
            total_rows += 1
            fen = rec["fen"]
            unique_fens.add(fen)
            if rec["succeeds_all_branches"]:
                ok_count += 1
                lv = rec["L"]
                assert isinstance(lv, int)
                sum_L += lv
                L_hist[lv] += 1
                if min_L is None or lv < min_L:
                    min_L = lv
                if lv > max_L:
                    max_L = lv
                    max_L_fens = [fen]
                elif lv == max_L and len(max_L_fens) < 10:
                    max_L_fens.append(fen)
            if rec["all_mates_authorized"]:
                auth_count += 1
            if rec["failures"]:
                fail_rows += 1
            if rec["audits"] or rec["audit_rules"]:
                audit_rows += 1

    mean_frac = Fraction(sum_L, ok_count) if ok_count else None
    co = summary["chess_outcomes"]
    matches_summary = (
        total_rows == summary["domain"]["legal_starts_examined"]
        and len(unique_fens) == total_rows
        and ok_count == co["starts_mating_under_every_choice_and_reply"]
        and auth_count == co["starts_mating_with_all_checkmates_authorized_by_rule"]
        and sum_L == co["succeeding_cohort_sum_L_exact"]
        and max_L == co["all_start_max_L"]
        and fail_rows == summary["failures"]["starts_with_any_failure"]
        and audit_rows == 0
        and f"{mean_frac.numerator}/{mean_frac.denominator}" == co["all_start_mean_L_rational"]
    )
    return {
        "per_start_jsonl_gz_sha256": sha256_file(PER_START_GZ_PATH),
        "total_rows": total_rows,
        "unique_fens": len(unique_fens),
        "succeeds_all_branches_count": ok_count,
        "all_mates_authorized_count": auth_count,
        "rows_with_any_failure": fail_rows,
        "rows_with_any_audit": audit_rows,
        "sum_L_exact": sum_L,
        "min_L": min_L,
        "max_L": max_L,
        "count_starts_at_max_L": L_hist[max_L],
        "sample_max_L_fens": max_L_fens,
        "mean_L_rational": f"{mean_frac.numerator}/{mean_frac.denominator}" if mean_frac else None,
        "mean_L_decimal": f"{float(mean_frac):.10f}" if mean_frac else None,
        "L_histogram": {str(k): L_hist[k] for k in sorted(L_hist)},
        "matches_measurement_summary": matches_summary,
    }


def main() -> None:
    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        summary = json.load(f)

    replay = replay_longest_witness(summary)
    per_start_audit = audit_per_start_jsonl(summary)

    report = {
        "verified_utc": datetime.now(timezone.utc).isoformat(),
        "hashes_sha256": {
            "instructions.md": sha256_file("/work/instructions.md"),
            "krk_quarter_board.py": sha256_file("/work/krk_quarter_board.py"),
            "measure_krk.py": sha256_file("/work/measure_krk.py"),
            "measurement-summary.json": sha256_file(SUMMARY_PATH),
            "per-start-records.jsonl.gz": per_start_audit["per_start_jsonl_gz_sha256"],
            "replay-independent.py": sha256_file(os.path.abspath(__file__)),
        },
        "witness_replay": replay,
        "per_start_records_crosscheck": per_start_audit,
    }

    with open(OUTPUT_JSON_PATH, "w", encoding="utf-8") as out:
        json.dump(report, out, indent=2)

    print(json.dumps({
        "witness_verified_ok": replay["verified_ok"],
        "replayed_white_moves": replay["replayed_white_moves"],
        "final_is_checkmate": replay["final_is_checkmate"],
        "final_halfmove_clock": replay["final_halfmove_clock"],
        "max_white_occ": replay["max_white_turn_board_occurrences"],
        "max_black_occ": replay["max_black_turn_board_occurrences"],
        "tied_choices_count": len(replay["tied_choice_moves_on_line"]),
        "errors": replay["errors"],
        "per_start_matches_summary": per_start_audit["matches_measurement_summary"],
        "min_L": per_start_audit["min_L"],
        "max_L": per_start_audit["max_L"],
        "count_starts_at_max_L": per_start_audit["count_starts_at_max_L"],
    }, indent=2))


if __name__ == "__main__":
    main()
