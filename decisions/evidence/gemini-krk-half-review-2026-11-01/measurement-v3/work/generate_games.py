"""Game generator using frozen selector.py to produce games for games.md and games.json."""

import json
import sys
import chess

from selector import (
    initialize_state,
    select_candidates,
    advance_after_move,
    MethodState,
    Candidate,
    InstructionGapError,
)

def black_defensive_reply(board: chess.Board, strategy: str = "resilient") -> chess.Move:
    """Select a deterministic legal move for Black according to an explicit heuristic."""
    legal_moves = list(board.legal_moves)
    if not legal_moves:
        raise ValueError("No legal moves for Black")

    # 1. Capture White rook if legal
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if rooks:
        r_sq = next(iter(rooks))
        for m in legal_moves:
            if m.to_square == r_sq:
                return m

    if strategy == "corner_test":
        # Prefer moves towards the nearest corner to test corner traps/stalemate
        def corner_dist(m: chess.Move):
            dest = m.to_square
            f, r = chess.square_file(dest), chess.square_rank(dest)
            # Distance to nearest corner
            d_corners = [abs(f - cf) + abs(r - cr) for cf, cr in [(0,0), (0,7), (7,0), (7,7)]]
            return min(d_corners)
        return min(legal_moves, key=lambda m: (corner_dist(m), m.uci()))

    elif strategy == "center_defense":
        # Prefer moves towards the center of the board (files d/e, ranks 4/5)
        def center_dist(m: chess.Move):
            dest = m.to_square
            f, r = chess.square_file(dest), chess.square_rank(dest)
            return abs(f - 3.5) + abs(r - 3.5)
        # Maximize mobility as secondary
        return min(legal_moves, key=lambda m: (center_dist(m), m.uci()))

    else:  # "resilient" default
        # Maximize distance from board edge, then maximize legal moves after step
        def edge_dist(m: chess.Move):
            dest = m.to_square
            f, r = chess.square_file(dest), chess.square_rank(dest)
            return min(f, 7 - f, r, 7 - r)
        # We want largest edge_dist, so negative
        return max(legal_moves, key=lambda m: (edge_dist(m), -ord(m.uci()[0]), m.uci()))


def play_game(game_id: int, name: str, start_fen: str, black_strategy: str = "resilient", preferred_direction: str = "rank", max_plies: int = 100):
    board = chess.Board(start_fen)
    state = initialize_state(board)
    if state.phase == 2 and state.direction is None and preferred_direction is not None:
        pass  # will be selected by select_candidates

    history = []
    print(f"=== Playing Game {game_id}: {name} ===")
    print(f"Start FEN: {start_fen}")
    print(f"Initial State: {state}")

    ply = 0
    terminated = False
    termination_reason = ""
    error_info = None

    while ply < max_plies:
        if board.is_checkmate():
            terminated = True
            termination_reason = "CHECKMATE"
            break
        if board.is_stalemate():
            terminated = True
            termination_reason = "STALEMATE"
            break

        # White to move
        fen_before = board.fen()
        state_before = state

        try:
            candidates = select_candidates(board, state)
        except InstructionGapError as e:
            error_info = {
                "rule": e.rule,
                "message": e.message,
                "fen": e.fen,
            }
            termination_reason = f"INSTRUCTION_GAP: {e.rule} - {e.message}"
            print(f"Instruction gap encountered: {termination_reason}")
            break

        if not candidates:
            termination_reason = "NO_CANDIDATE"
            break

        # If multiple candidates, pick candidate matching preferred direction or first
        chosen_candidate = candidates[0]
        if len(candidates) > 1 and state.direction is None:
            for c in candidates:
                if c.next_state.direction == preferred_direction:
                    chosen_candidate = c
                    break

        white_move = chosen_candidate.move
        rule = chosen_candidate.rule
        is_term = chosen_candidate.is_terminal
        state_after_white = chosen_candidate.next_state

        board.push(white_move)
        fen_after_white = board.fen()
        ply += 1

        print(f"Ply {ply}: White plays {white_move.uci()} [{rule}] -> FEN: {fen_after_white} (terminal={is_term})")

        black_reply_uci = None
        state_after_black = state_after_white

        if board.is_checkmate():
            terminated = True
            termination_reason = "CHECKMATE"
            history.append({
                "ply_white": ply,
                "fen_before_white": fen_before,
                "white_move": white_move.uci(),
                "rule": rule,
                "state_before": {
                    "phase": state_before.phase,
                    "direction": state_before.direction,
                    "next_rule": state_before.next_rule,
                    "proceed_to_phase": state_before.proceed_to_phase,
                },
                "state_after_white": {
                    "phase": state_after_white.phase,
                    "direction": state_after_white.direction,
                    "next_rule": state_after_white.next_rule,
                    "proceed_to_phase": state_after_white.proceed_to_phase,
                },
                "fen_after_white": fen_after_white,
                "black_reply": None,
                "state_after_black": None,
                "fen_after_black": None,
                "terminal": True,
            })
            break

        if board.is_stalemate():
            terminated = True
            termination_reason = "STALEMATE"
            history.append({
                "ply_white": ply,
                "fen_before_white": fen_before,
                "white_move": white_move.uci(),
                "rule": rule,
                "state_before": {
                    "phase": state_before.phase,
                    "direction": state_before.direction,
                    "next_rule": state_before.next_rule,
                    "proceed_to_phase": state_before.proceed_to_phase,
                },
                "state_after_white": {
                    "phase": state_after_white.phase,
                    "direction": state_after_white.direction,
                    "next_rule": state_after_white.next_rule,
                    "proceed_to_phase": state_after_white.proceed_to_phase,
                },
                "fen_after_white": fen_after_white,
                "black_reply": None,
                "state_after_black": None,
                "fen_after_black": None,
                "terminal": True,
            })
            break

        # Black to move
        black_move = black_defensive_reply(board, black_strategy)
        black_reply_uci = black_move.uci()
        board.push(black_move)
        fen_after_black = board.fen()
        ply += 1
        print(f"Ply {ply}: Black replies {black_reply_uci} -> FEN: {fen_after_black}")

        state = advance_after_move(board, chosen_candidate, black_move)

        history.append({
            "ply_white": ply - 1,
            "fen_before_white": fen_before,
            "white_move": white_move.uci(),
            "rule": rule,
            "state_before": {
                "phase": state_before.phase,
                "direction": state_before.direction,
                "next_rule": state_before.next_rule,
                "proceed_to_phase": state_before.proceed_to_phase,
            },
            "state_after_white": {
                "phase": state_after_white.phase,
                "direction": state_after_white.direction,
                "next_rule": state_after_white.next_rule,
                "proceed_to_phase": state_after_white.proceed_to_phase,
            },
            "fen_after_white": fen_after_white,
            "black_reply": black_reply_uci,
            "state_after_black": {
                "phase": state.phase,
                "direction": state.direction,
                "next_rule": state.next_rule,
                "proceed_to_phase": state.proceed_to_phase,
            },
            "fen_after_black": fen_after_black,
            "terminal": is_term,
        })

    print(f"Game finished: {termination_reason} in {len(history)} White moves (total {ply} plies)\n")

    return {
        "game_id": game_id,
        "name": name,
        "start_fen": start_fen,
        "black_strategy": black_strategy,
        "preferred_direction": preferred_direction,
        "terminated": terminated,
        "termination_reason": termination_reason,
        "white_moves_count": len(history),
        "total_plies": ply,
        "moves": history,
        "error": error_info,
    }


if __name__ == "__main__":
    game_configs = [
        {
            "id": 1,
            "name": "Phase 1 Transition and Rank Cage Shrinkage to Mate",
            "start_fen": "8/8/8/4k3/8/8/8/R3K3 w - - 0 1",
            "strategy": "center_defense",
            "direction": "rank",
        },
        {
            "id": 2,
            "name": "Phase 1 Rule 1.0 Stalemate Trap to Mate",
            "start_fen": "8/8/8/8/8/8/3R4/k1K5 w - - 0 1",
            "strategy": "resilient",
            "direction": "rank",
        },
        {
            "id": 3,
            "name": "Dual Cage Starting Choice with File Play Selection",
            "start_fen": "6k1/8/4R3/8/8/8/2K5/8 w - - 0 1",
            "strategy": "center_defense",
            "direction": "file",
        },
        {
            "id": 4,
            "name": "Corner Defense, Rule 2.R5/2.R6 Waiting and Mate",
            "start_fen": "1k6/7R/2K5/8/8/8/8/8 w - - 0 1",
            "strategy": "corner_test",
            "direction": "rank",
        },
        {
            "id": 5,
            "name": "Pure File Play Shrinkage and Edge Mate",
            "start_fen": "8/8/8/8/k5K1/8/8/2R5 w - - 0 1",
            "strategy": "resilient",
            "direction": "file",
        },
    ]

    all_games = []
    for g in game_configs:
        res = play_game(
            g["id"],
            g["name"],
            g["start_fen"],
            g["strategy"],
            g["direction"],
        )
        all_games.append(res)

    with open("/work/games.json", "w") as f:
        json.dump(all_games, f, indent=2)

    print("Saved games.json successfully.")
