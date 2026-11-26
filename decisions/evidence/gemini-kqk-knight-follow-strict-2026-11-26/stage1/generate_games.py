"""Programmatic generator and verifier for games.md using selector.py and python-chess."""

from typing import Callable, List, Tuple
import chess
from selector import (
    CORNERS,
    CORNER_NAMES,
    MethodState,
    SelectionResult,
    get_target_cage_corners,
    get_valid_quarter_cage_corners,
    select_moves,
)


def black_policy_resist_corner(board: chess.Board) -> Tuple[chess.Move, str]:
    """Chooses a legal Black reply programmatically:
    Prefers moves that maximize Chebyshev distance from the nearest board corner
    (to prolong defence), breaking ties by maximizing mobility on the next turn,
    then lexicographically by UCI string for determinism.
    """
    legal = list(board.legal_moves)
    if not legal:
        raise RuntimeError(f"No legal Black moves in {board.fen()}")

    def score(m: chess.Move) -> Tuple[int, int, str]:
        dest = m.to_square
        min_corner_dist = min(chess.square_distance(dest, c) for c in CORNERS)
        b2 = board.copy(stack=False)
        b2.push(m)
        # Count pseudo-mobility of Black king from dest if it were Black's turn
        b2.turn = chess.BLACK
        next_mob = len(list(b2.legal_moves))
        return (min_corner_dist, next_mob, m.uci())

    best = max(legal, key=score)
    return best, "max-corner-distance / max-next-mobility tie-break"


def black_policy_enter_corner(board: chess.Board) -> Tuple[chess.Move, str]:
    """Prefers legal Black replies that step into a board corner if possible
    (exercising corner stalemate avoidance, Phase 2 in-corner 2.2, or Rule 3.1),
    otherwise falls back to resisting corners.
    """
    legal = list(board.legal_moves)
    for m in legal:
        if m.to_square in CORNERS:
            return m, "step-into-corner (tests corner handling / 3.1 / stalemate risk)"
    return black_policy_resist_corner(board)


def white_policy_first(res: SelectionResult) -> Tuple[int, str]:
    return 0, "first candidate in selector order"


def white_policy_prefer_non_lock_or_last(res: SelectionResult) -> Tuple[int, str]:
    """When multiple candidates exist, picks the last candidate in selector order
    to exercise alternative tied choices.
    """
    return len(res.candidates) - 1, "last candidate among tied choices"


def play_verified_game(
    title: str,
    purpose: str,
    start_fen: str,
    white_chooser: Callable[[SelectionResult], Tuple[int, str]],
    black_chooser: Callable[[chess.Board], Tuple[chess.Move, str]],
    white_policy_desc: str,
    black_policy_desc: str,
) -> str:
    board = chess.Board(start_fen)
    if board.turn != chess.WHITE:
        raise ValueError(f"Starting FEN must have White to move: {start_fen}")
    if not board.is_valid():
        raise ValueError(f"Starting FEN is not a valid legal chess position: {start_fen}")
    if board.is_check():
        raise ValueError(f"Starting FEN already has White in check: {start_fen}")

    state = MethodState("phase", "0", None)
    lines: List[str] = []
    lines.append(f"## {title}")
    lines.append("")
    lines.append(f"- **Purpose & features exercised:** {purpose}")
    lines.append(f"- **Starting FEN:** `{start_fen}` (`board.is_valid() == True`)")
    lines.append(f"- **White tie-breaking policy:** {white_policy_desc}")
    lines.append(f"- **Black reply policy:** {black_policy_desc}")
    lines.append("")
    lines.append(
        "| Move # | FEN before White move | Remembered state before move | Resolved entry & selecting rule | All legal method candidates | Chosen White move | Remembered state set | Black reply (all legal replies) |"
    )
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")

    move_num = 1
    pgn_moves: List[str] = []
    rules_used: List[str] = []

    while not board.is_game_over():
        if move_num > 50:
            raise RuntimeError(f"Game exceeded 50 White moves in {title}")

        fen_before = board.fen()
        state_before_str = state.describe()
        res = select_moves(board, state)
        if not res.candidates:
            raise RuntimeError(f"Selector returned no candidates at {fen_before}")

        idx, _ = white_chooser(res)
        chosen = res.candidates[idx]
        w_move = chosen.move

        # Strict legality check via board.legal_moves before pushing
        if w_move not in board.legal_moves:
            raise RuntimeError(f"Illegal White move selected: {w_move.uci()} at {fen_before}")

        all_cands_str = ", ".join(f"`{c.move.uci()}`" for c in res.candidates)
        if len(res.candidates) > 1:
            all_cands_str += f" ({len(res.candidates)} tied)"
        else:
            all_cands_str += " (unique)"

        w_san = board.san(w_move)
        board.push(w_move)
        state = chosen.next_state
        rules_used.append(res.rule)

        v_cages = [CORNER_NAMES[c] for c in get_valid_quarter_cage_corners(board)]
        t_cages = [CORNER_NAMES[c] for c in get_target_cage_corners(board)]
        cage_note = f"valid_cage={v_cages or 'none'}, target_cage={t_cages or 'none'}"

        if board.is_game_over():
            outcome_str = "Checkmate" if board.is_checkmate() else f"Game over ({board.result()})"
            pgn_moves.append(f"{move_num}. {w_san}")
            lines.append(
                f"| {move_num} | `{fen_before}` | `{state_before_str}` | `{res.resolved_entry}` -> **{res.rule}** | {all_cands_str} | `{w_move.uci()}` ({w_san}) | `{state.describe()}` ({cage_note}) | *({outcome_str})* |"
            )
            break

        legal_black = list(board.legal_moves)
        b_move, _ = black_chooser(board)
        if b_move not in board.legal_moves:
            raise RuntimeError(f"Illegal Black move selected: {b_move.uci()} at {board.fen()}")
        all_black_str = ", ".join(f"`{m.uci()}`" for m in legal_black)
        b_san = board.san(b_move)
        board.push(b_move)
        pgn_moves.append(f"{move_num}. {w_san} {b_san}")

        lines.append(
            f"| {move_num} | `{fen_before}` | `{state_before_str}` | `{res.resolved_entry}` -> **{res.rule}** | {all_cands_str} | `{w_move.uci()}` ({w_san}) | `{state.describe()}` ({cage_note}) | `{b_move.uci()}` ({b_san}) from [{all_black_str}] |"
        )
        move_num += 1

    if not board.is_checkmate():
        raise RuntimeError(f"Game did not end in checkmate: {board.fen()}")

    lines.append("")
    lines.append(f"- **Total White moves to checkmate:** {move_num}")
    lines.append(f"- **Rules exercised:** {', '.join(dict.fromkeys(rules_used))}")
    lines.append(f"- **Final FEN:** `{board.fen()}` (`is_checkmate() == True`)")
    lines.append(f"- **Move list (SAN):** {' '.join(pgn_moves)}")
    lines.append("")
    return "\n".join(lines)


def white_policy_min_queen_step(res: SelectionResult) -> Tuple[int, str]:
    """Among tied candidates, picks the move with the shortest Chebyshev step distance
    (a natural human heuristic), tie-breaking by first candidate in selector order.
    """
    best_idx = 0
    best_key = (999, 999)
    for i, c in enumerate(res.candidates):
        d = chess.square_distance(c.move.from_square, c.move.to_square)
        key = (d, i)
        if key < best_key:
            best_key = key
            best_idx = i
    return best_idx, "shortest-step candidate among tied choices"


def main() -> None:
    games_specs = [
        (
            "Game 1: Phase 1 Corner Setup and Edge-Rank Inversion (`1.3 -> 1.1 -> 3.2 -> 3.4 -> 4.1 -> 4.2`)",
            "Starts with no valid quarter cage and the queen on a king-free edge line where no immediate 1.1 cage-building move exists (`k7/2K5/7Q/8/8/8/8/8 w - - 0 1`), forcing `1.3` (reach a free corner), then `1.1` (build valid quarter cage `[a1, b8]`), cascading past Phase 2 into Phase 3 when Black steps to knight distance (`2... Ka6`), then `3.2` (invert from edge rank `Qb8-b4`, flipping the quarter cage corner from `a1` to `a8`), `3.4` (follow to lock square `b5`), and Phase 4 (`4.1` -> `4.2`).",
            "k7/2K5/7Q/8/8/8/8/8 w - - 0 1",
            white_policy_first,
            black_policy_resist_corner,
            "First candidate returned by `selector.py` (`index 0`).",
            "Programmatic maximum-resistance policy: chooses the legal Black king move maximizing Chebyshev distance from the nearest corner, tie-breaking by next-turn mobility and UCI order.",
        ),
        (
            "Game 2: Phase 1 King-Free Edge Line (`1.2 -> 1.1`), Phase 2 (`2.2` Creating Target Cage), and Phase 4 (`4.1 -> 4.2`)",
            "Starts with both kings on the a-file (`k7/8/K7/Q7/8/8/8/8 w - - 0 1`, so `Ka6` shields `Ka8` from `Qa5` and the a-file is not king-free). Exercises `1.2` (move queen to a king-free edge line), `1.1` (build valid quarter cage), `2.2` (move to an adjacent rank when Black is in the corner `a8`, directly creating target cage `[a8, d7]` and cascading to Phase 4 after `3... Kb8`), `4.1` (king march to support mating square), and `4.2` (mate).",
            "k7/8/K7/Q7/8/8/8/8 w - - 0 1",
            white_policy_prefer_non_lock_or_last,
            black_policy_enter_corner,
            "Last candidate among tied choices (`index -1`), exercising alternative tied branches.",
            "Programmatic corner-entry / resistance policy: enters a board corner whenever legal (testing stalemate avoidance and in-corner handling), otherwise maximizes distance from corners.",
        ),
        (
            "Game 3: Long Central Defence (`1.1 -> 2.1 -> 3.4` 7-Move Knight-Distance Chase `-> 4.1 -> 4.2`)",
            "Starts with Black's king near the centre (`8/8/8/4k3/8/8/1K6/Q7 w - - 0 1`) and White's king far away on `b2`, exercising `1.1` (initial valid quarter cage), `2.1` (establish knight distance), a 7-move `3.4` knight-distance follow driving Black's king from the centre to the `h8` corner target cage (`Qg5`), and a 4-move `4.1` king march (`b2 -> c3 -> d4 -> e5 -> f6`) to `4.2` (`Qg7#`).",
            "8/8/8/4k3/8/8/1K6/Q7 w - - 0 1",
            white_policy_first,
            black_policy_resist_corner,
            "First candidate returned by `selector.py` (`index 0`).",
            "Programmatic maximum-resistance policy (maximizes distance from corners, tie-breaking by next-turn mobility).",
        ),
        (
            "Game 4: Stalemate-Risk Corner Play with Phase 3 King Waiting Move (`3.5`) and Corner Finish (`3.1`)",
            "Starts in a tight corner configuration (`8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1`) where the queen is already at knight distance (`d6` vs `Kb7`) and the only other knight-distance square (`c5`) is occupied by White's king. Exercises `3.5` (king waiting move outside the valid quarter cage), `3.1` (corner finish when Black steps into `a8`), `4.1`, and `4.2`.",
            "8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1",
            white_policy_first,
            black_policy_enter_corner,
            "First candidate returned by `selector.py` (`index 0`).",
            "Programmatic corner-entry policy (steps into corner `a8` when legal to test `3.5 -> 3.1` transition).",
        ),
        (
            "Game 5: Phase 2 In-Corner Recovery via `2.2` Followed by `2.1` (`1.1 -> 2.2 -> 2.1 -> 4.1 -> 4.2`)",
            "Starts from `1k6/8/8/1K6/4Q3/8/8/8 w - - 0 1` where White chooses the shortest-step `1.1` candidate (`1. Qe6`) and Black immediately steps into the corner `a8` (`1... Ka8`). On Move 2 White enters Phase 2 with Black's king in the corner (so `2.1` has 0 moves because knight distance from the corner is excluded from valid quarter cages), forcing `2.2` (`2. Qe7`, moving to an adjacent rank), followed after `2... Kb8` by `2.1` (`3. Qd7`, creating the target cage), skipping Phase 3, and finishing in Phase 4 (`4.1 -> 4.2`).",
            "1k6/8/8/1K6/4Q3/8/8/8 w - - 0 1",
            white_policy_min_queen_step,
            black_policy_enter_corner,
            "Shortest-step candidate among tied choices (`Qe4-e6` on Move 1, `Qe6-e7` on Move 2).",
            "Programmatic corner-entry policy (steps into `a8` on Move 1 to force Phase 2 in-corner `2.2` handling).",
        ),
    ]

    doc: List[str] = [
        "# Verified Complete Example Games (`games.md`)",
        "",
        "All games below were generated and replayed programmatically by `/work/generate_games.py` using `/work/selector.py` and `/work/chess` (`python-chess`).",
        "- Every starting position is verified with `board.is_valid() == True` and `board.turn == chess.WHITE`.",
        "- Every White move is chosen programmatically from `select_moves(board, state).candidates` and verified with `move in board.legal_moves` before `board.push(move)`.",
        "- Every Black reply is chosen programmatically from `list(board.legal_moves)` by an explicit deterministic policy and verified with `move in board.legal_moves` before `board.push(move)`.",
        "",
    ]

    for spec in games_specs:
        doc.append(play_verified_game(*spec))

    with open("/work/games.md", "w", encoding="utf-8") as f:
        f.write("\n".join(doc))
    print("Successfully generated and verified /work/games.md")


if __name__ == "__main__":
    main()
