"""Find one reachable line of the original selector where the king is already
on the final king target and a later finishing rule moves it off.

Uses krk_quarter.py only. Does not change that selector and does not measure
the restoration version. Stops at the first White-to-move node where the
fixed king target is occupied, the rook is on its fixed target, and the
selecting rule is FR3, FR4, FF3, or FF4.
"""

from __future__ import annotations

import json
import sys
import time
from collections import deque

import chess

import krk_quarter as k
from measure_krk import iter_legal_starts, pack_state, place_id, placement_board, unpack_state, unpid

OUT = r"C:\temp\grok-krk-quarter\fr_arrival_result.json"
LOG = r"C:\temp\grok-krk-quarter\fr_arrival_progress.log"
LEAVE_RULES = {"FR3", "FF3", "FR4", "FF4"}


def log(msg: str) -> None:
    line = time.strftime("%H:%M:%S") + " " + msg
    with open(LOG, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def fen_of(pid: int, clock: int = 0) -> str:
    wk, wr, bk = unpid(pid)
    return placement_board(wk, wr, bk, clock).fen()


def main() -> int:
    t0 = time.perf_counter()
    queue: deque[tuple] = deque()
    parent: dict[tuple, tuple | None] = {}
    seen: set[tuple] = set()
    skipped_q = 0
    for wk, wr, bk in iter_legal_starts():
        if k.q1_applies(wk, bk) or k.q2_applies(wk, bk) or k.q3_applies(wk, bk):
            skipped_q += 1
            continue
        pid = place_id(wk, wr, bk)
        key = (pid, pack_state(k.initial_state()))
        if key in seen:
            continue
        seen.add(key)
        parent[key] = None
        queue.append(key)
    log(f"roots {len(queue)} skipped_q {skipped_q}")
    board = chess.Board(None)
    expanded = 0
    last = t0
    witness = None
    while queue and witness is None:
        key = queue.popleft()
        pid, packed = key
        wk, wr, bk = unpid(pid)
        board.clear()
        board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
        board.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
        board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
        board.turn = chess.WHITE
        board.castling_rights = 0
        board.ep_square = None
        board.halfmove_clock = 0
        state = k.normalize_state(unpack_state(packed))
        try:
            result = k.resolve(board, state)
        except Exception as exc:  # keep the search going; the node is recorded
            log(f"resolve error {fen_of(pid)} {exc}")
            continue
        expanded += 1
        now = time.perf_counter()
        if expanded % 5000 == 0 or now - last >= 30:
            log(
                f"expanded {expanded} queued {len(queue)} seen {len(seen)} "
                f"{expanded / max(now - t0, 1e-9):.1f} nodes/s"
            )
            last = now
        targets = (result.get("state_in") or {}).get("targets")
        rule = result.get("rule")
        if (
            targets
            and k.name_of(wk) == targets.get("king")
            and k.name_of(wr) == targets.get("rook")
            and rule in LEAVE_RULES
        ):
            witness = (key, result)
            break
        for cand in result.get("candidates") or []:
            if cand.get("checkmate"):
                continue
            nxt = cand.get("state") or {}
            if nxt.get("mode") in ("mate", "done", "no_continuation"):
                continue
            move = chess.Move.from_uci(cand["uci"])
            board.push(move)
            try:
                replies = list(board.legal_moves)
                if not replies:
                    continue
                for reply in replies:
                    board.push(reply)
                    try:
                        try:
                            child_wk, child_wr, child_bk = k.pieces(board)
                        except ValueError:
                            continue
                        child_pid = place_id(child_wk, child_wr, child_bk)
                        child_key = (child_pid, pack_state(nxt))
                        if child_key in seen:
                            continue
                        seen.add(child_key)
                        parent[child_key] = (key, cand["uci"], reply.uci(), cand["rule"])
                        queue.append(child_key)
                    finally:
                        board.pop()
            finally:
                board.pop()
    seconds = round(time.perf_counter() - t0, 3)
    if witness is None:
        payload = {
            "found": False,
            "expanded": expanded,
            "seen": len(seen),
            "skipped_q_roots": skipped_q,
            "seconds": seconds,
            "selector": "krk_quarter.py",
        }
        with open(OUT, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)
        log(f"no witness expanded {expanded} in {seconds}s")
        print(json.dumps(payload), flush=True)
        return 0
    key, result = witness
    chain = []
    cursor: tuple | None = key
    while cursor is not None:
        info = parent[cursor]
        chain.append((cursor, info))
        cursor = None if info is None else info[0]
    chain.reverse()
    steps = []
    for cursor, info in chain[1:]:
        _parent_key, white_uci, black_uci, rule_name = info
        steps.append({"uci": white_uci, "black_uci": black_uci, "rule": rule_name})
    start_pid = chain[0][0][0]
    payload = {
        "found": True,
        "selector": "krk_quarter.py",
        "start_fen": fen_of(start_pid),
        "witness_fen": result.get("fen"),
        "witness_rule": result.get("rule"),
        "witness_targets": (result.get("state_in") or {}).get("targets"),
        "witness_state": result.get("state_in"),
        "witness_candidates": [
            {"uci": c["uci"], "rule": c["rule"], "state_rule": (c.get("state") or {}).get("rule")}
            for c in result.get("candidates") or []
        ],
        "trace": result.get("trace"),
        "steps": steps,
        "expanded": expanded,
        "seen": len(seen),
        "skipped_q_roots": skipped_q,
        "seconds": seconds,
    }
    with open(OUT, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
    log(f"witness {payload['witness_rule']} {payload['witness_fen']} steps {len(steps)} in {seconds}s")
    print(
        json.dumps(
            {
                "found": True,
                "start_fen": payload["start_fen"],
                "witness_fen": payload["witness_fen"],
                "rule": payload["witness_rule"],
                "steps": len(steps),
                "seconds": seconds,
            }
        ),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
