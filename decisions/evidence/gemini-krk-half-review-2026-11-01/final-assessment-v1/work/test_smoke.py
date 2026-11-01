"""Five smoke test positions for KRK Half-Board selector."""

import chess
from selector import (
    initialize_state,
    select_candidates,
    advance_after_move,
    MethodState,
)

positions = [
    {
        "id": 1,
        "name": "Phase 1: Rule 1.0 Stalemate trap",
        "fen": "8/8/8/8/8/8/3R4/k1K5 w - - 0 1",
        "state": None,
    },
    {
        "id": 2,
        "name": "Phase 1: Rule 1.1 Half cage now (smallest depth)",
        "fen": "8/8/8/4k3/8/8/8/R3K3 w - - 0 1",
        "state": None,
    },
    {
        "id": 3,
        "name": "Phase 2: Rule 2.R1 Tighten half cage",
        "fen": "4k3/8/8/R7/4K3/8/8/8 w - - 0 1",
        "state": MethodState(phase=2, direction="rank", next_rule="2.R1"),
    },
    {
        "id": 4,
        "name": "Phase 2: Rule 2.R4 Opposition checkmate on rank 8",
        "fen": "4k3/R7/4K3/8/8/8/8/8 w - - 0 1",
        "state": MethodState(phase=2, direction="rank", next_rule="2.R1"),
    },
    {
        "id": 5,
        "name": "Phase 2: Rule 2.R5 Corner King approach and checkmate follow-up",
        "fen": "k7/7R/2K5/8/8/8/8/8 w - - 0 1",
        "state": MethodState(phase=2, direction="rank", next_rule="2.R1"),
    },
]

print(f"Running smoke checks on {len(positions)} positions:\n")

for p in positions:
    board = chess.Board(p["fen"])
    st = p["state"] if p["state"] is not None else initialize_state(board)
    print(f"=== Position {p['id']}: {p['name']} ===")
    print(f"FEN: {p['fen']}")
    print(f"Initial State: {st}")
    cands = select_candidates(board, st)
    print(f"Candidates returned: {len(cands)}")
    for c in cands:
        board_copy = board.copy()
        board_copy.push(c.move)
        print(f"  Move: {c.move.uci()} | Rule: {c.rule} | Terminal: {c.is_terminal}")
        print(f"  Resulting FEN: {board_copy.fen()}")
        print(f"  Next State: {c.next_state}")
        if board_copy.is_stalemate():
            print(f"  [RESULT] STALEMATE (draw)")
        elif board_copy.is_checkmate():
            print(f"  [RESULT] CHECKMATE (White wins)")
        elif p["id"] == 5:
            # For position 5, demonstrate the legal continuation
            legal_replies = list(board_copy.legal_moves)
            print(f"  Black legal replies: {[m.uci() for m in legal_replies]}")
            if legal_replies:
                b_reply = legal_replies[0]
                board_copy.push(b_reply)
                next_st = advance_after_move(board, c, b_reply)
                print(f"  After Black reply {b_reply.uci()}: FEN = {board_copy.fen()}")
                follow_up = select_candidates(board_copy, next_st)
                print(f"  White follow-up candidates: {follow_up}")
                if follow_up and follow_up[0].is_terminal:
                    board_copy.push(follow_up[0].move)
                    print(f"  Follow-up {follow_up[0].move.uci()} delivers CHECKMATE: {board_copy.is_checkmate()}")
    print()
