#!/usr/bin/env bash
# Replay and verify every rule-labelled game in /work/games.md against
# ordinary chess legality (`python-chess`) and the frozen `/work/selector.py`.
set -euo pipefail
cd /work

exec python3 - "${1:-/work/games.md}" <<'PY'
import re
import sys
from pathlib import Path
import chess
from selector import MethodMemory, select_candidates


def parse_memory_label(label: str) -> MethodMemory:
    parts = [p.strip() for p in label.split(",")]
    pointer = None
    direction = None
    for part in parts:
        if part.startswith("pointer="):
            pointer = part.split("=", 1)[1]
        elif part.startswith("direction="):
            val = part.split("=", 1)[1]
            direction = None if val == "None" else val
        else:
            raise ValueError(f"Unrecognized memory field {part!r} in {label!r}")
    if pointer is None:
        raise ValueError(f"Missing pointer= in memory label {label!r}")
    return MethodMemory(pointer=pointer, direction=direction)


def parse_move_cell(cell: str):
    m = re.fullmatch(r"`([^`]+)`\s*\(`([a-h][1-8][a-h][1-8][qrbn]?)`\)", cell.strip())
    if not m:
        raise ValueError(f"Cannot parse move cell: {cell!r}")
    return m.group(1), m.group(2)


def verify_games_markdown(md_path: Path) -> int:
    text = md_path.read_text(encoding="utf-8")
    sections = re.split(r"^## (Game \d+:[^\n]+)$", text, flags=re.MULTILINE)
    if len(sections) < 3:
        print(f"ERROR: No '## Game N:' sections found in {md_path}", file=sys.stderr)
        return 1

    total_games = 0
    total_white_moves = 0
    had_error = False

    for idx in range(1, len(sections), 2):
        title = sections[idx].strip()
        body = sections[idx + 1]
        total_games += 1

        m_start = re.search(r"^- \*\*Starting FEN:\*\* `([^`]+)`", body, flags=re.MULTILINE)
        m_final = re.search(r"^- \*\*Final FEN:\*\* `([^`]+)`", body, flags=re.MULTILINE)
        m_out = re.search(r"^- \*\*Outcome:\*\* `([^`]+)`", body, flags=re.MULTILINE)
        if not m_start:
            print(f"[FAIL] {title}: missing Starting FEN", file=sys.stderr)
            had_error = True
            continue

        start_fen = m_start.group(1)
        expected_final_fen = m_final.group(1) if m_final else None
        expected_outcome = m_out.group(1) if m_out else None

        rows = []
        for line in body.splitlines():
            line_s = line.strip()
            if not line_s.startswith("|"):
                continue
            cols = [c.strip() for c in line_s.strip("|").split("|")]
            if len(cols) != 8 or cols[0] in ("Move", ":---:"):
                continue
            rows.append(cols)

        if not rows:
            print(f"[FAIL] {title}: no move rows parsed", file=sys.stderr)
            had_error = True
            continue

        board = chess.Board(start_fen)
        mem = MethodMemory()
        game_ok = True

        for r_idx, cols in enumerate(rows, start=1):
            (
                move_num_s,
                fen_before_c,
                mem_before_c,
                white_move_c,
                rule_c,
                allowed_c,
                mem_after_c,
                black_reply_c,
            ) = cols

            move_num = int(move_num_s)
            if move_num != r_idx:
                print(f"[FAIL] {title} move {r_idx}: expected move number {r_idx}, got {move_num}")
                game_ok = False
                break

            rep_fen_before = fen_before_c.strip("`")
            rep_mem_before_s = mem_before_c.strip("`")
            rep_rule = rule_c.strip("`")
            rep_allowed_s = allowed_c.strip("`")
            rep_mem_after_s = mem_after_c.strip("`")

            if board.fen() != rep_fen_before:
                print(
                    f"[FAIL] {title} move {move_num}: pre-move FEN mismatch:\n"
                    f"  actual:   {board.fen()}\n"
                    f"  reported: {rep_fen_before}"
                )
                game_ok = False
                break

            if mem.short_label() != rep_mem_before_s:
                print(
                    f"[FAIL] {title} move {move_num}: pre-move memory mismatch:\n"
                    f"  actual:   {mem.short_label()}\n"
                    f"  reported: {rep_mem_before_s}"
                )
                game_ok = False
                break

            res = select_candidates(board, mem)
            if res.gap is not None:
                print(
                    f"[GAP] {title} stopped at move {move_num}: "
                    f"rule={res.gap.rule} reason={res.gap.reason!r} fen={board.fen()!r}"
                )
                game_ok = False
                break

            if res.multiplicity_violations:
                print(
                    f"[FAIL] {title} move {move_num}: (*)-multiplicity violation: "
                    f"{res.multiplicity_violations}"
                )
                game_ok = False
                break

            actual_allowed_s = "; ".join(f"{c.san} ({c.uci}, {c.rule})" for c in res.candidates)
            if actual_allowed_s != rep_allowed_s:
                print(
                    f"[FAIL] {title} move {move_num}: allowed candidates mismatch:\n"
                    f"  actual:   {actual_allowed_s}\n"
                    f"  reported: {rep_allowed_s}"
                )
                game_ok = False
                break

            w_san, w_uci = parse_move_cell(white_move_c)
            matching = [
                c for c in res.candidates
                if c.uci == w_uci
                and c.san == w_san
                and c.rule == rep_rule
                and c.next_memory.short_label() == rep_mem_after_s
            ]
            if len(matching) != 1:
                print(
                    f"[FAIL] {title} move {move_num}: White move ({w_san}/{w_uci}, "
                    f"rule={rep_rule}, mem_after={rep_mem_after_s}) did not uniquely match "
                    f"selector candidates: {actual_allowed_s}"
                )
                game_ok = False
                break

            chosen = matching[0]
            if chosen.compliance_flags:
                print(
                    f"[FAIL] {title} move {move_num}: compliance flags raised: "
                    f"{chosen.compliance_flags}"
                )
                game_ok = False
                break

            if chosen.move not in board.legal_moves:
                print(f"[FAIL] {title} move {move_num}: illegal White move {w_uci}")
                game_ok = False
                break

            board.push(chosen.move)
            mem = chosen.next_memory
            total_white_moves += 1

            if black_reply_c.startswith("—"):
                if r_idx != len(rows):
                    print(f"[FAIL] {title} move {move_num}: terminal marker before final row")
                    game_ok = False
                    break
            else:
                if board.is_game_over(claim_draw=False):
                    print(
                        f"[FAIL] {title} move {move_num}: game already ended before Black reply {black_reply_c}"
                    )
                    game_ok = False
                    break
                b_san, b_uci = parse_move_cell(black_reply_c)
                b_move = chess.Move.from_uci(b_uci)
                if b_move not in board.legal_moves:
                    print(f"[FAIL] {title} move {move_num}...: illegal Black reply {b_uci}")
                    game_ok = False
                    break
                actual_b_san = board.san(b_move)
                if actual_b_san != b_san:
                    print(
                        f"[FAIL] {title} move {move_num}...: Black SAN mismatch: "
                        f"actual {actual_b_san!r} vs reported {b_san!r}"
                    )
                    game_ok = False
                    break
                board.push(b_move)

        if game_ok:
            if not board.is_game_over(claim_draw=False):
                post_res = select_candidates(board, mem)
                if post_res.gap is not None:
                    print(
                        f"[GAP] {title} stopped after move {len(rows)} at instruction gap: "
                        f"rule={post_res.gap.rule} reason={post_res.gap.reason!r} fen={board.fen()!r}"
                    )
                else:
                    print(
                        f"[FAIL] {title}: game incomplete after move {len(rows)} "
                        f"(next selector candidates: {[c.uci for c in post_res.candidates]})"
                    )
                game_ok = False
            if expected_final_fen is not None and board.fen() != expected_final_fen:
                print(
                    f"[FAIL] {title}: final FEN mismatch:\n"
                    f"  actual:   {board.fen()}\n"
                    f"  reported: {expected_final_fen}"
                )
                game_ok = False
            if expected_outcome == "1-0" and not board.is_checkmate():
                print(f"[FAIL] {title}: expected checkmate (1-0), got {board.result()}")
                game_ok = False

        if game_ok:
            print(
                f"[OK] {title} — {len(rows)} White moves verified "
                f"(result={board.result()}, checkmate={board.is_checkmate()})"
            )
        else:
            had_error = True

    if had_error:
        print("SUMMARY: FAILED", file=sys.stderr)
        return 2

    print(
        f"SUMMARY: OK — verified {total_games} games ({total_white_moves} White moves) "
        f"in {md_path} against python-chess and frozen selector.py."
    )
    return 0


raise SystemExit(verify_games_markdown(Path(sys.argv[1])))
PY
