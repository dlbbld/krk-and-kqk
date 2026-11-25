"""Independent step-by-step replay of the longest mating line witness.

Replays `witnesses["longest_mating_line"]` from
`/work/independent-results/full-independent/work/measurement-summary.json` using
the unchanged frozen selector `/work/knight_follow.py` and ordinary
`python-chess` legality/terminal/draw mechanics.

Saves structured verification results to `/work/replay-independent.json`.

Usage:
    python3 /work/replay-independent.py
"""

from __future__ import annotations

from collections import Counter
import datetime
import hashlib
import json
from pathlib import Path
from typing import Any

import chess

import knight_follow as kf

SUMMARY_PATH = Path("/work/independent-results/full-independent/work/measurement-summary.json")
OUTPUT_JSON = Path("/work/replay-independent.json")

HASH_TARGETS: tuple[str, ...] = (
    "/work/instructions.md",
    "/work/reading.md",
    "/work/knight_follow.py",
    "/work/measurement.py",
    str(SUMMARY_PATH),
)


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def board_history_key(board: chess.Board) -> tuple[str, bool]:
    """Exact board-state key (piece placement + turn) for FIDE repetition checks."""
    return (board.board_fen(), board.turn)


def replay_longest_witness() -> dict[str, Any]:
    checked_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    hashes = {p: sha256_file(p) for p in HASH_TARGETS}
    hashes[str(Path(__file__).resolve())] = sha256_file(__file__)

    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    witness = summary["witnesses"]["longest_mating_line"]
    steps = witness["steps"]

    # Confirm summary hashes match current files on disk.
    for p, expected_hash in summary["sha256_hashes"].items():
        assert hashes[p] == expected_hash, f"Hash mismatch for {p}: {hashes[p]} != {expected_hash}"

    board = chess.Board(witness["start_fen"])
    assert board.is_valid(), f"Illegal start FEN: {witness['start_fen']}"
    assert board.turn == chess.WHITE
    assert board.halfmove_clock == 0
    assert board.castling_rights == 0
    assert board.ep_square is None
    kf.extract_kqk_pieces(board)

    mem = kf.initial_memory()
    assert mem.label() == witness["start_memory"]

    occ_counts: Counter[tuple[str, bool]] = Counter()
    occ_counts[board_history_key(board)] += 1
    max_occ = 1
    twofold_positions: list[dict[str, Any]] = []

    pending_cand: kf.MoveCandidate | None = None
    reconstructed_pgn_tokens: list[str] = []
    verified_steps: list[dict[str, Any]] = []
    white_moves = 0
    black_moves = 0
    rules_used: Counter[str] = Counter()
    tied_white_plies = 0

    for idx, step in enumerate(steps):
        ply_num = idx + 1
        assert board.fen() == step["fen_before"], (
            f"Ply {ply_num} FEN mismatch: got {board.fen()}, recorded {step['fen_before']}"
        )
        assert mem.label() == step["memory"], (
            f"Ply {ply_num} memory mismatch: got {mem.label()}, recorded {step['memory']}"
        )

        move = chess.Move.from_uci(step["move_uci"])
        assert move in board.legal_moves, f"Ply {ply_num} illegal move {step['move_uci']}"
        san = board.san(move)
        assert san == step["move_san"], f"Ply {ply_num} SAN mismatch: {san} != {step['move_san']}"

        if board.turn == chess.WHITE:
            assert step["turn"] == "W"
            res = kf.select_moves(board, mem)
            assert res.status == "ok", f"Ply {ply_num} selector status={res.status}, issues={res.issues}"
            assert not res.issues, f"Ply {ply_num} selector issues={res.issues}"
            assert res.selecting_rule == step["rule"], (
                f"Ply {ply_num} rule mismatch: {res.selecting_rule} != {step['rule']}"
            )
            matched = [c for c in res.candidates if c.move == move]
            assert len(matched) == 1, (
                f"Ply {ply_num} move {step['move_uci']} not permitted by rule {res.selecting_rule}: "
                f"{[c.uci for c in res.candidates]}"
            )
            cand = matched[0]
            all_cands_san = [c.san for c in res.candidates]
            if len(res.candidates) > 1:
                tied_white_plies += 1
            rules_used[res.selecting_rule] += 1
            white_moves += 1

            reconstructed_pgn_tokens.append(f"{board.fullmove_number}. {san} {{{res.selecting_rule}}}")
            board.push(move)

            is_mate = board.is_checkmate()
            is_stale = board.is_stalemate()
            assert not is_stale, f"Ply {ply_num} produced stalemate!"
            if is_mate:
                assert cand.successor_memory == kf.MethodMemory("finished", "mate")
                assert step["terminal_kind"] == "mate"
            else:
                assert not board.is_game_over(), f"Ply {ply_num} ended unexpectedly: {board.outcome()}"
                assert step["terminal_kind"] is None

            bkey = board_history_key(board)
            occ_counts[bkey] += 1
            occ_now = occ_counts[bkey]
            if occ_now > max_occ:
                max_occ = occ_now
            if occ_now >= 2:
                twofold_positions.append(
                    {"ply": ply_num, "turn_after": "B", "occurrences": occ_now, "fen": board.fen()}
                )
            assert not board.is_repetition(3), f"Ply {ply_num} hit 3-fold repetition!"
            assert not board.can_claim_threefold_repetition(), f"Ply {ply_num} can claim 3-fold!"
            if not is_mate:
                assert not board.can_claim_fifty_moves(), f"Ply {ply_num} hit 50-move draw!"

            pending_cand = cand
            next_mem = cand.successor_memory

            verified_steps.append(
                {
                    "ply": ply_num,
                    "move_number": white_moves,
                    "turn": "W",
                    "fen_before": step["fen_before"],
                    "memory_before": mem.label(),
                    "entered_phase": res.entered_phase,
                    "selecting_rule": res.selecting_rule,
                    "rule_marked_unique": res.rule_marked_unique,
                    "permitted_candidates_san": all_cands_san,
                    "chosen_san": san,
                    "chosen_uci": step["move_uci"],
                    "memory_after": next_mem.label(),
                    "fen_after": board.fen(),
                    "halfmove_after": board.halfmove_clock,
                    "board_occurrences_after": occ_now,
                    "is_checkmate_after": is_mate,
                }
            )
            mem = next_mem
        else:
            assert step["turn"] == "B"
            assert pending_cand is not None
            legal_black_san = [
                board.san(m) for m in sorted(board.legal_moves, key=lambda m: m.uci())
            ]
            black_moves += 1
            reconstructed_pgn_tokens.append(san)
            board.push(move)

            assert len(board.pieces(chess.QUEEN, chess.WHITE)) == 1, f"Ply {ply_num} lost queen!"
            assert not board.is_game_over(), f"Ply {ply_num} game over after Black move!"

            bkey = board_history_key(board)
            occ_counts[bkey] += 1
            occ_now = occ_counts[bkey]
            if occ_now > max_occ:
                max_occ = occ_now
            if occ_now >= 2:
                twofold_positions.append(
                    {"ply": ply_num, "turn_after": "W", "occurrences": occ_now, "fen": board.fen()}
                )
            assert not board.is_repetition(3), f"Ply {ply_num} hit 3-fold repetition!"
            assert not board.can_claim_threefold_repetition(), f"Ply {ply_num} can claim 3-fold!"
            assert not board.can_claim_fifty_moves(), f"Ply {ply_num} hit 50-move draw!"

            next_mem = kf.next_memory_after_black(board, pending_cand)
            verified_steps.append(
                {
                    "ply": ply_num,
                    "move_number": white_moves,
                    "turn": "B",
                    "fen_before": step["fen_before"],
                    "memory_before": mem.label(),
                    "legal_black_replies_san": legal_black_san,
                    "chosen_san": san,
                    "chosen_uci": step["move_uci"],
                    "memory_after": next_mem.label(),
                    "fen_after": board.fen(),
                    "halfmove_after": board.halfmove_clock,
                    "board_occurrences_after": occ_now,
                }
            )
            mem = next_mem
            pending_cand = None

    reconstructed_pgn = " ".join(reconstructed_pgn_tokens)
    assert reconstructed_pgn == witness["pgn_with_rules"], "Reconstructed PGN mismatch!"
    assert board.fen() == witness["end_fen"], "End FEN mismatch!"
    assert board.is_checkmate() is True
    assert board.is_stalemate() is False
    assert white_moves == witness["L_white_moves"] == 32
    assert len(steps) == witness["plies"] == 63
    assert black_moves == 31
    assert board.halfmove_clock == witness["end_halfmove_clock"] == 63
    assert mem == kf.MethodMemory("finished", "mate")
    assert max_occ < 3

    return {
        "verified_utc": checked_utc,
        "verified_ok": True,
        "scope_note": (
            "This independent replay verifies only this concrete 32-White-move witness line "
            "(every White choice, Black reply, method memory, halfmove clock, repetition status, "
            "and terminal checkmate). Universal mating and audit results over all 144,508 legal "
            "starts rest on the complete graph measurement in measurement-summary.json."
        ),
        "sha256_hashes": hashes,
        "start_fen": witness["start_fen"],
        "end_fen": board.fen(),
        "white_moves": white_moves,
        "black_moves": black_moves,
        "total_plies": len(steps),
        "final_halfmove_clock": board.halfmove_clock,
        "final_memory": mem.label(),
        "final_is_checkmate": board.is_checkmate(),
        "final_is_stalemate": board.is_stalemate(),
        "max_board_occurrences_on_line": max_occ,
        "twofold_board_occurrences_on_line": twofold_positions,
        "any_threefold_repetition": False,
        "any_fifty_move_claimable": False,
        "tied_white_plies": tied_white_plies,
        "rules_used_counts": dict(sorted(rules_used.items())),
        "pgn_with_rules_verified": reconstructed_pgn,
        "steps": verified_steps,
    }


def main() -> None:
    result = replay_longest_witness()
    OUTPUT_JSON.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        f"[REPLAY OK] start={result['start_fen']} -> end={result['end_fen']} "
        f"| white_moves={result['white_moves']} plies={result['total_plies']} "
        f"| mate={result['final_is_checkmate']} max_occ={result['max_board_occurrences_on_line']} "
        f"| tied_white_plies={result['tied_white_plies']} rules={result['rules_used_counts']}"
    )
    print(f"[WROTE] {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
