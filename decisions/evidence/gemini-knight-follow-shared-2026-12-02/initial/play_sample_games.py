"""Small helper to play and format sample games using selector.py and python-chess."""

from pathlib import Path
import chess
import selector


def black_center_seeking(board: chess.Board) -> chess.Move:
    """Choose Black's legal reply maximizing Chebyshev distance from the nearest
    board corner, then minimizing Manhattan distance to the board center (3.5, 3.5),
    then maximizing Manhattan distance from White's king, with UCI tie-break.
    """
    wk = board.king(chess.WHITE)
    wk_f, wk_r = chess.square_file(wk), chess.square_rank(wk)

    def score(mv: chess.Move):
        sq = mv.to_square
        f, r = chess.square_file(sq), chess.square_rank(sq)
        nearest_corner_cheb = min(
            max(abs(f - cf), abs(r - cr)) for cf in (0, 7) for cr in (0, 7)
        )
        neg_center_dist = -(abs(f - 3.5) + abs(r - 3.5))
        wk_dist = abs(f - wk_f) + abs(r - wk_r)
        return (nearest_corner_cheb, neg_center_dist, wk_dist, mv.uci())

    return max(board.legal_moves, key=score)


def black_corner_seeking(board: chess.Board) -> chess.Move:
    """Choose Black's legal reply minimizing Chebyshev distance to the nearest
    board corner (to test stalemate-prone corner play and 3.1 Corner finish),
    with deterministic UCI tie-break.
    """
    def score(mv: chess.Move):
        sq = mv.to_square
        f, r = chess.square_file(sq), chess.square_rank(sq)
        nearest_corner_cheb = min(
            max(abs(f - cf), abs(r - cr)) for cf in (0, 7) for cr in (0, 7)
        )
        return (nearest_corner_cheb, mv.uci())

    return min(board.legal_moves, key=score)


def black_eastward_edge(board: chess.Board) -> chess.Move:
    """Choose Black's legal reply maximizing destination file index (with UCI
    tie-break), fleeing away from the a8 corner along rank 8.
    """
    return max(board.legal_moves, key=lambda m: (chess.square_file(m.to_square), m.uci()))


def white_first(options: list[dict]) -> dict:
    """Pick the first permitted candidate sorted by UCI."""
    return sorted(options, key=lambda e: e["move"])[0]


def white_last(options: list[dict]) -> dict:
    """Pick the last permitted candidate sorted by UCI."""
    return sorted(options, key=lambda e: e["move"])[-1]


def white_max_dest(options: list[dict]) -> dict:
    """Pick the permitted candidate with the lexicographically largest destination square."""
    return max(options, key=lambda e: (e["move"][2:], e["move"]))


SAMPLE_SPECS = [
    {
        "title": "Game 1 — Corner detour (`1.3`), full Phase 1 -> 2 -> 3 -> 4 progression, and central defence",
        "purpose": (
            "Starts with the queen on the edge (`c1`) blocked from rank 7 by White's king (`c6`) "
            "while Black's king (`c8`) shares the c-file. Exercises `1.3 Go to a corner` (tied choice "
            "`c1a1` / `c1h1`), `1.1`, `2.1`, three `3.4 Follow` moves (arriving at a target cage with "
            "White's king already occupying the support mating square `c6`), and immediate `4.1 Mate`."
        ),
        "start_fen": "2k5/8/2K5/8/8/8/8/2Q5 w - - 0 1",
        "white_policy_desc": "Deterministic last-UCI tie-break (`white_last`).",
        "black_policy_desc": "Center-seeking heuristic (`black_center_seeking`): maximizes Chebyshev distance from the nearest corner, then minimizes Manhattan distance to `(3.5, 3.5)`, then maximizes Manhattan distance from White's king.",
        "white_fn": white_last,
        "black_fn": black_center_seeking,
    },
    {
        "title": "Game 2 — Interior blocked start (`1.2`), knight distance reached on Black's reply, and edge-file inversion (`3.3`)",
        "purpose": (
            "Starts with the queen off the edge (`d2`) unable to build a valid quarter cage in one move. "
            "Exercises `1.2 Reach the edge` (7 tied candidates), `1.1`, skipping Phase two when Black's "
            "reply `Ke8-f8` places Black's king at knight distance from `Qh7`, `3.3 Invert from edge file` "
            "(inverting the quarter cage corner from `a8` to `h8`), `3.4`, `4.2`, and `4.1`."
        ),
        "start_fen": "3k4/8/3K4/8/8/8/3Q4/8 w - - 0 1",
        "white_policy_desc": "Deterministic largest-destination-square tie-break (`white_max_dest`, selecting `d2h6` then `h6h7`).",
        "black_policy_desc": "Eastward retreat heuristic (`black_eastward_edge`): maximizes destination file index to flee away from `a8` along rank 8.",
        "white_fn": white_max_dest,
        "black_fn": black_eastward_edge,
    },
    {
        "title": "Game 3 — Stalemate-risk corner position (`BK = a8`), `2.2` target-cage build, and walking around the queen (`4.3`)",
        "purpose": (
            "Starts with Black's king already in corner `a8` (where naive knight-distance moves `Qb6` or `Qc7` "
            "would stalemate, so `2.1` supplies no valid-cage moves). Exercises `2.2` (4 tied candidates, "
            "selecting `d3d7`, which builds the target cage directly in `2.2` and forces `Ka8-b8` to knight "
            "distance so Phase three is skipped), `4.3 Walk around the queen` (`e8e7`), `4.4`, `4.2`, and `4.1`."
        ),
        "start_fen": "k3K3/8/8/8/8/3Q4/8/8 w - - 0 1",
        "white_policy_desc": "Deterministic last-UCI tie-break (`white_last`).",
        "black_policy_desc": "Corner-seeking heuristic (`black_corner_seeking`): minimizes Chebyshev distance to the nearest corner (returning to `a8` whenever legal to test stalemate avoidance).",
        "white_fn": white_last,
        "black_fn": black_corner_seeking,
    },
    {
        "title": "Game 4 — King-move fallback (`3.5`), corner finish (`3.1`), and corner stalemate check",
        "purpose": (
            "Starts in Phase three (`8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1`) where White's king on `c5` "
            "occupies the only alternative knight-distance square keeping corner `a8`, forcing "
            "`3.5 Keep the queen in place` (5 tied king moves outside the valid quarter cage), "
            "followed immediately by `3.1 Corner finish` when Black steps into `a8`, then `4.4`, `4.2`, and `4.1`."
        ),
        "start_fen": "8/1k6/3Q4/2K5/8/8/8/8 w - - 0 1",
        "white_policy_desc": "Deterministic first-UCI tie-break (`white_first`, selecting `c5b4` among 5 tied king moves in `3.5`).",
        "black_policy_desc": "Corner-seeking heuristic (`black_corner_seeking`): steps into `a8` on move 1 to test `3.1 Corner finish` and corner stalemate safety.",
        "white_fn": white_first,
        "black_fn": black_corner_seeking,
    },
    {
        "title": "Game 5 — Long stubborn central defence from spread geometry (`WK = h8`, `WQ = h1`, `BK = d4`)",
        "purpose": (
            "Starts with White's king and queen in corners `h8` and `h1` and Black's king centralized on `d4`. "
            "Exercises `1.1` (10 tied cage-building moves), `2.1` (2 tied knight-distance moves), ten consecutive "
            "`3.4 Follow` moves as Black resists being driven into `h1`, and a five-step king march (`4.4`, `4.2`) "
            "ending in `4.1` checkmate on move 18."
        ),
        "start_fen": "7K/8/8/8/3k4/8/8/7Q w - - 0 1",
        "white_policy_desc": "Deterministic first-UCI tie-break (`white_first`).",
        "black_policy_desc": "Center-seeking heuristic (`black_center_seeking`): resists approaching any corner for as many moves as possible.",
        "white_fn": white_first,
        "black_fn": black_center_seeking,
    },
]


def run_game(spec: dict) -> dict:
    board = chess.Board(spec["start_fen"])
    mem = selector.start_memory(board)
    steps = []
    status = "unfinished"

    for move_no in range(1, 52):
        fen_before = board.fen()
        mem_before = mem
        raw = selector.decide(board, mem)

        if isinstance(raw, dict) and "gap" in raw:
            steps.append(
                {
                    "move_no": move_no,
                    "fen_before": fen_before,
                    "memory": mem_before,
                    "gap": raw,
                }
            )
            status = f"GAP at move {move_no}: {raw}"
            break

        notes = []
        if isinstance(raw, dict) and "options" in raw:
            options = raw["options"]
            notes = raw.get("notes", [])
        else:
            options = raw

        chosen = spec["white_fn"](options)
        all_moves = sorted(e["move"] for e in options)
        w_move = chess.Move.from_uci(chosen["move"])
        w_san = board.san(w_move)
        board.push(w_move)

        if board.is_game_over(claim_draw=False):
            outcome = board.outcome(claim_draw=False)
            steps.append(
                {
                    "move_no": move_no,
                    "fen_before": fen_before,
                    "memory": mem_before,
                    "white_uci": chosen["move"],
                    "white_san": w_san,
                    "rule": chosen["rule"],
                    "one_move": chosen["one_move"],
                    "expect": chosen["expect"],
                    "candidates": all_moves,
                    "notes": notes,
                    "black_uci": None,
                    "black_san": None,
                }
            )
            status = f"{outcome.termination.name} in {move_no} White moves"
            break

        b_move = spec["black_fn"](board)
        b_san = board.san(b_move)
        board.push(b_move)
        mem = selector.after_reply(board, chosen["token"])

        steps.append(
            {
                "move_no": move_no,
                "fen_before": fen_before,
                "memory": mem_before,
                "white_uci": chosen["move"],
                "white_san": w_san,
                "rule": chosen["rule"],
                "one_move": chosen["one_move"],
                "expect": chosen["expect"],
                "candidates": all_moves,
                "notes": notes,
                "black_uci": b_move.uci(),
                "black_san": b_san,
            }
        )
        if board.is_game_over(claim_draw=False):
            outcome = board.outcome(claim_draw=False)
            status = f"{outcome.termination.name} after Black reply {move_no}"
            break

    return {"spec": spec, "steps": steps, "status": status, "final_fen": board.fen()}


def format_games_markdown(results: list[dict]) -> str:
    lines = [
        "# Sample Complete Games (`KQK knight follow`)",
        "",
        "All five games below were played and labelled mechanically using `selector.py` (`start_memory`, `decide`, `after_reply`) and `python-chess` legal move generation in `/work/play_sample_games.py`. No chess engine, tablebase, or game-tree search was used.",
        "",
        "## How Black's Replies (and White's Tied Choices) Were Chosen",
        "",
        "- **Center-seeking defence (`black_center_seeking`, Games 1 and 5):** Among Black's legal moves, chooses the destination square maximizing Chebyshev distance to the nearest board corner; ties are broken by minimizing Manhattan distance to the board center `(3.5, 3.5)`, then maximizing Manhattan distance from White's king, then lexicographical UCI.",
        "- **Eastward edge retreat (`black_eastward_edge`, Game 2):** Among Black's legal moves, maximizes the destination file index (with UCI tie-break) to flee away from `a8` along rank 8, testing a goal (knight distance) reached on Black's reply and edge-file inversion (`3.3`).",
        "- **Corner-seeking defence (`black_corner_seeking`, Games 3 and 4):** Among Black's legal moves, minimizes Chebyshev distance to the nearest board corner (with UCI tie-break), stepping into corners whenever legal to stress-test stalemate avoidance and `3.1 Corner finish`.",
        "- **White tie-breaking among permitted moves:** Deterministic UCI selection (`white_first`, `white_last`, or `white_max_dest` as noted per game) applied to the full candidate list returned by `selector.decide(board, memory)`. Every tied candidate count and candidate list is recorded below.",
        "",
    ]

    for res in results:
        sp = res["spec"]
        lines.append(f"---")
        lines.append("")
        lines.append(f"## {sp['title']}")
        lines.append("")
        lines.append(f"- **Purpose:** {sp['purpose']}")
        lines.append(f"- **Starting FEN:** `{sp['start_fen']}`")
        lines.append(f"- **White tie-break policy:** {sp['white_policy_desc']}")
        lines.append(f"- **Black reply policy:** {sp['black_policy_desc']}")
        lines.append(f"- **Outcome:** {res['status']} (final FEN: `{res['final_fen']}`)")
        lines.append("")
        lines.append("| Move | FEN before White move | Remembered state (`memory`) | Rule | White move (UCI / SAN) | Permitted candidates | Black reply (UCI / SAN) |")
        lines.append("| ---: | --- | --- | --- | --- | --- | --- |")
        for st in res["steps"]:
            if "gap" in st:
                lines.append(
                    f"| {st['move_no']} | `{st['fen_before']}` | `{st['memory']!r}` | GAP `{st['gap']['gap']}` | — | `{st['gap']['reason']}` | — |"
                )
                continue
            cand_count = len(st["candidates"])
            if cand_count <= 6:
                cand_str = f"{cand_count}: `" + "`, `".join(st["candidates"]) + "`"
            else:
                shown = "`, `".join(st["candidates"][:5])
                cand_str = f"{cand_count} (`{shown}`, ...)"
            b_str = f"`{st['black_uci']}` ({st['black_san']})" if st["black_uci"] else "*(checkmate)*"
            star = " (`*`)" if st["one_move"] else ""
            lines.append(
                f"| {st['move_no']} | `{st['fen_before']}` | `{st['memory']!r}` | `{st['rule']}`{star} | `{st['white_uci']}` ({st['white_san']}) | {cand_str} | {b_str} |"
            )
        lines.append("")

    return "\n".join(lines)


if __name__ == "__main__":
    all_results = [run_game(sp) for sp in SAMPLE_SPECS]
    md = format_games_markdown(all_results)
    Path("/work/games.md").write_text(md, encoding="utf-8")
    for idx, res in enumerate(all_results, 1):
        rules_used = [s.get("rule", "GAP") for s in res["steps"]]
        print(f"Game {idx}: {res['status']} | rules={rules_used}")
