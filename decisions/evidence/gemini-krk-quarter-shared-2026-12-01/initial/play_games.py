"""Small Stage-One helper to play and format 5 sample games using selector.py."""

from __future__ import annotations

from pathlib import Path
import chess
import selector


def black_resistant_reply(board: chess.Board) -> chess.Move:
    """Choose Black's reply deterministically using local board-coordinate heuristics
    (no game-tree search, engine, or tablebase):
    1. Capture an unguarded White rook if legal.
    2. Avoid stepping into a board corner when another move exists.
    3. Stay closer to White's rook's rank/file (resisting cage shrinking)
       and closer to the board centre (3.5, 3.5), breaking ties by UCI string.
    """
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    wr = rooks[0] if rooks else None
    rf = chess.square_file(wr) if wr is not None else 3.5
    rr = chess.square_rank(wr) if wr is not None else 3.5

    def score(move: chess.Move) -> tuple:
        to_sq = move.to_square
        captures_rook = 1 if (wr is not None and to_sq == wr) else 0
        not_corner = 0 if to_sq in selector.CORNERS else 1
        f, r = chess.square_file(to_sq), chess.square_rank(to_sq)
        center_dist = abs(f - 3.5) + abs(r - 3.5)
        rook_line_dist = min(abs(f - rf), abs(r - rr))
        return (
            captures_rook,
            not_corner,
            -rook_line_dist,
            -center_dist,
            move.uci(),
        )

    return max(board.legal_moves, key=score)


SAMPLE_SPECS = [
    {
        "title": "Game 1: Long Central Defence from Opposite Corners (Phases 1 -> 3 -> 4.F -> 5.F2)",
        "start_fen": "7R/8/8/4k3/8/8/8/K7 w - - 0 1",
        "purpose": (
            "Starts with White's king and rook on opposite corners (`a1`, `h8`) and Black's king centralized on `e5`. "
            "Exercises `1.4` -> `1.2` (skipping Phase 2), long Phase 3 defence (`3.3` tied choices, `3.1`, `3.2` two-move "
            "shrink manoeuvre, `3.4` waiting move), Phase 4 file play (`4.F3` backward step, `4.F1`, `4.F4`, `4.F2`), "
            "and `5.F2` wait-and-mate."
        ),
        "white_choice_policy": "First permitted candidate (`options[0]`).",
        "white_choice_index": 0,
    },
    {
        "title": "Game 2: Full Sequential Traversal Through Every Phase 1 -> 2 -> 3 -> 4 -> 5 (Tied Choices)",
        "start_fen": "4k3/8/8/4K3/8/8/8/4R3 w - - 0 1",
        "purpose": (
            "Starts on shared file `e` (`WK=e5, WR=e1, BK=e8`). Exercises `1.3` (connecting without a cage), "
            "`2.3` (stepping off the shared file with tied diagonal options), `2.2` (building a valid quarter cage), "
            "Phase 3 (`3.4`, `3.1`, `3.3`), Phase 4 (`4.F4`, `4.F2`), and `5.F1` immediate corner mate."
        ),
        "white_choice_policy": "Last permitted candidate (`options[-1]`) to exercise alternate tied choices.",
        "white_choice_index": -1,
    },
    {
        "title": "Game 3: Edge King-Walk and One-Rank Cage Play (`4.R4` All Three Bullets, `4.R1`, `4.R2`, `5.R1`)",
        "start_fen": "3k1K2/4R3/8/8/8/8/8/8 w - - 0 1",
        "purpose": (
            "Starts in a one-rank quarter cage (`a7..e8`, corner `a8`) with White's king on the back rank (`f8`). "
            "Exercises all three bullets of `4.R4` (`f8f7` onto rook's rank, `f7e6` diagonally outside the cage, "
            "and rank-6 steps toward `b6`), `4.R1` rook shrinking to `c7`, `4.R2` target-cage lock, and `5.R1` rank mate."
        ),
        "white_choice_policy": "First permitted candidate (`options[0]`).",
        "white_choice_index": 0,
    },
    {
        "title": "Game 4: Stalemate-Risk Corner Geometry (Avoiding the 2x2 `b7` Stalemate Trap)",
        "start_fen": "k7/8/2K5/8/8/8/8/1R6 w - - 0 1",
        "purpose": (
            "Starts with `BK=a8, WK=c6, WR=b1`, where moving the rook to `b7` (guarded by `c6`) would immediately "
            "stalemate Black in a `2x2` quarter cage (`a7..b8`). Exercises `1.2` excluding `b1b7` via the *Valid quarter cage* "
            "definition (`!= 2x2`) while offering tied valid-cage moves (`b1b6`, `b1b5`), followed by `4.F1`, `4.F2`, and `5.F1`."
        ),
        "white_choice_policy": "Last permitted candidate (`options[-1]`, choosing `b1b5` from the tied `1.2` set).",
        "white_choice_index": -1,
    },
    {
        "title": "Game 5: Rare Corner Start Mate with Off-Board Waiting-Move Reversal (`1.1` Three-Move Manoeuvre)",
        "start_fen": "k7/8/K7/8/8/8/8/1R6 w - - 0 1",
        "purpose": (
            "Starts with `BK=a8` in the corner, `WK=a6` in opposition on file `a`, and disconnected `WR=b1`. "
            "Exercises `1.1` delegating to *Rare corner start mate* (branch A, 3-move manoeuvre), including step 2's "
            "board-edge reversal (*'If that would leave the board, move it one square the other way instead'*: `c1c2`) "
            "and step 3's rank mate (`c2c8#`)."
        ),
        "white_choice_policy": "Unique move (`*`) at every step.",
        "white_choice_index": 0,
    },
]


def format_memory(mem) -> str:
    if isinstance(mem, tuple) and len(mem) == 4 and mem[0] == "phase4_rule":
        _, rule_id, rl, kl = mem
        return f"('phase4_rule', {rule_id!r}, {rl} [{chess.square_name(rl)}], {kl} [{chess.square_name(kl)}])"
    return repr(mem)


def run_game(spec: dict) -> dict:
    board = chess.Board(spec["start_fen"])
    mem = selector.start_memory(board)
    idx = spec["white_choice_index"]
    rows = []
    move_no = 1
    status = "unfinished"

    while move_no <= 50:
        fen_before = board.fen()
        mem_before = mem
        res = selector.decide(board, mem)

        if isinstance(res, dict) and "gap" in res:
            rows.append({
                "move_no": move_no,
                "fen": fen_before,
                "memory": format_memory(mem_before),
                "white_move": f"GAP ({res['gap']}: {res['reason']})",
                "rule": str(res["gap"]),
                "permitted": "-",
                "black_move": "-",
            })
            status = f"gap: {res}"
            break

        notes = res["notes"] if isinstance(res, dict) else []
        options = res["options"] if isinstance(res, dict) else res
        if not options:
            status = f"no_move (notes={notes})"
            break

        chosen = options[idx]
        all_uci = [o["move"] for o in options]
        permitted_str = ", ".join(f"`{u}`" for u in all_uci)
        rule_label = (
            f"`{chosen['rule']}`"
            if chosen["step"] is None
            else f"`{chosen['rule']}` (step {chosen['step']})"
        )

        w_move = chess.Move.from_uci(chosen["move"])
        w_san = board.san(w_move)
        board.push(w_move)

        if board.is_game_over():
            outcome = (
                "checkmate"
                if board.is_checkmate()
                else ("stalemate" if board.is_stalemate() else "draw")
            )
            rows.append({
                "move_no": move_no,
                "fen": fen_before,
                "memory": f"`{format_memory(mem_before)}`",
                "white_move": f"`{chosen['move']}` ({w_san})",
                "rule": f"{rule_label} (`expect={chosen['expect']}`)",
                "permitted": permitted_str,
                "black_move": f"— ({outcome})",
            })
            status = f"{outcome} in {move_no} White moves (`expect={chosen['expect']}`)"
            break

        b_move = black_resistant_reply(board)
        b_san = board.san(b_move)
        board.push(b_move)
        mem = selector.after_reply(board, chosen["token"])

        rows.append({
            "move_no": move_no,
            "fen": fen_before,
            "memory": f"`{format_memory(mem_before)}`",
            "white_move": f"`{chosen['move']}` ({w_san})",
            "rule": f"{rule_label} (`expect={chosen['expect']}`)",
            "permitted": permitted_str,
            "black_move": f"`{b_move.uci()}` ({b_san})",
        })
        move_no += 1

    return {"spec": spec, "rows": rows, "status": status, "final_fen": board.fen()}


def build_markdown() -> str:
    parts = [
        "# Sample Complete Games (`games.md`)\n\n",
        "These five complete games were generated with `selector.py` and `python-chess` legal mechanics via `play_games.py` (no search tree, engine, or tablebase).\n\n",
        "## How Black's Replies and White's Tied Choices Were Chosen\n\n",
        "- **Black's reply policy (`black_resistant_reply` in `play_games.py`):** Deterministic, zero-lookahead coordinate heuristic over `board.legal_moves`: (1) capture an unguarded White rook if ever legal; (2) avoid stepping into a board corner (`a1, a8, h1, h8`) when a non-corner move exists; (3) minimize distance `min(|f - rf|, |r - rr|)` to White's rook's file/rank (resisting cage shrinking); (4) minimize Manhattan distance to the board centre `(3.5, 3.5)`; (5) break any remaining tie alphabetically by UCI.\n",
        "- **White's tied-choice policy:** Each move row lists every candidate permitted by `selector.decide(board, memory)` in the *Permitted* column; Games 1, 3, and 5 pick `options[0]`, while Games 2 and 4 pick `options[-1]` to exercise alternate tied branches.\n",
    ]

    for g in [run_game(s) for s in SAMPLE_SPECS]:
        spec = g["spec"]
        parts.append(f"\n---\n\n## {spec['title']}\n\n")
        parts.append(f"- **Starting FEN:** `{spec['start_fen']}`\n")
        parts.append(f"- **Purpose:** {spec['purpose']}\n")
        parts.append(f"- **White tie policy:** {spec['white_choice_policy']}\n")
        parts.append(f"- **Outcome:** {g['status']} — Final FEN: `{g['final_fen']}`\n\n")
        parts.append("| # | FEN before White move | Remembered state (`memory`) | Permitted | White move | Selecting rule | Black reply |\n")
        parts.append("|---:|---|---|---|---|---|---|\n")
        for r in g["rows"]:
            parts.append(
                f"| {r['move_no']} | `{r['fen']}` | {r['memory']} | {r['permitted']} | {r['white_move']} | {r['rule']} | {r['black_move']} |\n"
            )

    return "".join(parts)


if __name__ == "__main__":
    md = build_markdown()
    out = Path("/work/games.md")
    out.write_text(md, encoding="utf-8")
    print("Saved /work/games.md, bytes:", out.stat().st_size)
    for s in SAMPLE_SPECS:
        g = run_game(s)
        print(f" - {s['title']}: {g['status']}")
