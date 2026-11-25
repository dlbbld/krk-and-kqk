"""Replay and verify complete KQK Knight Follow games against `knight_follow.py`.

Usage:
    python3 /work/check_games.py              # verify all 5 games
    python3 /work/check_games.py --markdown   # emit formatted games.md tables
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Callable

import chess

import knight_follow as kf


def _corner_dist(sq: chess.Square) -> int:
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return min(max(abs(f - cf), abs(r - cr)) for cf in (0, 7) for cr in (0, 7))


def _center_dist(sq: chess.Square) -> float:
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return abs(f - 3.5) + abs(r - 3.5)


def black_stay_central(board: chess.Board) -> chess.Move:
    """Maximize Chebyshev distance from nearest corner, then minimize Manhattan
    distance to board center (3.5, 3.5), tie-breaking by UCI ascending."""
    moves = sorted(board.legal_moves, key=lambda m: m.uci())
    return max(
        moves,
        key=lambda m: (_corner_dist(m.to_square), -_center_dist(m.to_square), m.uci()),
    )


def black_max_corner_dist(board: chess.Board) -> chess.Move:
    """Maximize Chebyshev distance from nearest corner, tie-breaking by UCI ascending."""
    moves = sorted(board.legal_moves, key=lambda m: m.uci())
    return max(moves, key=lambda m: (_corner_dist(m.to_square), m.uci()))


def black_seek_corner(board: chess.Board) -> chess.Move:
    """Minimize Chebyshev distance to nearest corner, tie-breaking by UCI ascending."""
    moves = sorted(board.legal_moves, key=lambda m: m.uci())
    return min(moves, key=lambda m: (_corner_dist(m.to_square), m.uci()))


@dataclass(frozen=True)
class GameSpec:
    game_id: int
    title: str
    start_fen: str
    white_policy_desc: str
    white_picker: Callable[[kf.SelectionResult], kf.MoveCandidate]
    black_policy_desc: str
    black_picker: Callable[[chess.Board], chess.Move]
    features: str


def _pick_first(res: kf.SelectionResult) -> kf.MoveCandidate:
    return res.candidates[0]


GAMES: tuple[GameSpec, ...] = (
    GameSpec(
        game_id=1,
        title="Full Four-Phase Walkthrough With Rule 1.2, Rule 3.6 King Waiting Move, and Tied Choices",
        start_fen="8/8/8/k1K3Q1/8/8/8/8 w - - 0 1",
        white_policy_desc="First legal candidate in alphabetical UCI order whenever a rule yields tied choices.",
        white_picker=_pick_first,
        black_policy_desc=(
            "Stay central: maximize Chebyshev distance from nearest corner, then minimize "
            "Manhattan distance to center (3.5, 3.5), tie-breaking by UCI ascending."
        ),
        black_picker=black_stay_central,
        features="Rules 1.2 (7 ties), 1.1 (2 ties), 2.1 (check), 3.6 (5 ties; WK blocks 3.5), 3.4, 4.1, 4.2.",
    ),
    GameSpec(
        game_id=2,
        title="Corner Stalemate-Risk Avoidance (Invalid Cage c7), Rule 1.3 Corner Reach, and 16-Move Cross-Board Chase",
        start_fen="k7/8/1K6/8/8/8/8/2Q5 w - - 0 1",
        white_policy_desc="First legal candidate in alphabetical UCI order whenever a rule yields tied choices.",
        white_picker=_pick_first,
        black_policy_desc=(
            "Long corner-avoiding resistance: maximize Chebyshev distance from nearest corner, "
            "tie-breaking by UCI ascending."
        ),
        black_picker=black_max_corner_dist,
        features=(
            "Invalid-cage stalemate risk (Qc7 excluded), Rules 1.3 (2 ties), 1.1 (2 ties), "
            "2.1 (king-guarded shrink), long 3.5/3.4 chase from a8 to h8, 4.1, 4.2 (16 White moves)."
        ),
    ),
    GameSpec(
        game_id=3,
        title="Tied Phase 2 Shrink, Tied Rule 3.4 Restore, Rule 3.1 Corner Finish, and Long Phase 4 King March",
        start_fen="8/8/2k5/8/8/4Q3/8/7K w - - 0 1",
        white_policy_desc="First legal candidate in alphabetical UCI order whenever a rule yields tied choices.",
        white_picker=_pick_first,
        black_policy_desc=(
            "Corner-seeking test: minimize Chebyshev distance to nearest corner, "
            "tie-breaking by UCI ascending (drives Black into a8 to exercise Rule 3.1)."
        ),
        black_picker=black_seek_corner,
        features="Phase 1 skipped, Rules 2.1 (tied area 20: Qd4/Qe5), 3.4 (tied Qc5/Qd6), 3.1 (*), 6-move 4.1 walk, 4.2.",
    ),
    GameSpec(
        game_id=4,
        title="Edge-Rank Inversion (Rule 3.2) and Rule 4.1 Diagonal-Enters-Cage Fallback (e8 -> Ke7)",
        start_fen="2Q1K3/k7/8/8/8/8/8/8 w - - 0 1",
        white_policy_desc="First legal candidate (every move in this game is uniquely forced).",
        white_picker=_pick_first,
        black_policy_desc=(
            "Maximize Chebyshev distance from nearest corner, tie-breaking by UCI ascending."
        ),
        black_picker=black_max_corner_dist,
        features=(
            "Phases 1 & 2 skipped (Qb8 attacked by BK, unguarded), Rule 3.2 (*) edge-rank inversion "
            "(a1 -> a8), Rule 3.5 (*), Rule 4.1 (*) fallback straight step Ke7 when diagonal d7 enters cage, 4.2 (*)."
        ),
    ),
    GameSpec(
        game_id=5,
        title="Edge-File Inversion (Rule 3.3) Skipping Attacked Phase 2 Shrink",
        start_fen="2k5/Q7/8/8/8/8/8/4K3 w - - 0 1",
        white_policy_desc="First legal candidate (every move in this game is uniquely forced).",
        white_picker=_pick_first,
        black_policy_desc=(
            "Maximize Chebyshev distance from nearest corner, tie-breaking by UCI ascending."
        ),
        black_picker=black_max_corner_dist,
        features=(
            "Phases 1 & 2 skipped (Qb7 attacked by BK, unguarded), Rule 3.3 (*) edge-file inversion "
            "(h8 -> a8), Rule 3.4 reaching target cage, 5-move 4.1 walk, 4.2 (*)."
        ),
    ),
)


@dataclass(frozen=True)
class PlyRecord:
    move_num: int
    fen_before: str
    memory_before: kf.MethodMemory
    entered_phase: int
    selecting_rule: str
    rule_marked_unique: bool
    white_san: str
    white_uci: str
    all_candidates_san: tuple[str, ...]
    distinct_successor_memories: tuple[kf.MethodMemory, ...]
    black_san: str | None
    black_uci: str | None
    memory_after: kf.MethodMemory


def replay_game(spec: GameSpec, max_white_moves: int = 50) -> tuple[list[PlyRecord], str]:
    """Replay `spec` strictly using `knight_follow.py` and verify every invariant."""
    board = chess.Board(spec.start_fen)
    mem = kf.initial_memory()
    records: list[PlyRecord] = []

    for move_num in range(1, max_white_moves + 1):
        fen_before = board.fen()
        res = kf.select_moves(board, mem)
        if res.status != "ok" or res.issues:
            raise AssertionError(
                f"Game {spec.game_id} move {move_num} had status={res.status}, issues={res.issues}"
            )
        assert res.entered_phase is not None and res.selecting_rule is not None
        cand = spec.white_picker(res)
        assert cand in res.candidates

        board.push(cand.move)
        if board.is_checkmate():
            assert cand.successor_memory == kf.MethodMemory("finished", "mate"), (
                f"Game {spec.game_id} move {move_num} checkmated without authorized finished state!"
            )
            records.append(
                PlyRecord(
                    move_num=move_num,
                    fen_before=fen_before,
                    memory_before=mem,
                    entered_phase=res.entered_phase,
                    selecting_rule=res.selecting_rule,
                    rule_marked_unique=res.rule_marked_unique,
                    white_san=cand.san,
                    white_uci=cand.uci,
                    all_candidates_san=tuple(c.san for c in res.candidates),
                    distinct_successor_memories=res.distinct_successor_memories,
                    black_san=None,
                    black_uci=None,
                    memory_after=cand.successor_memory,
                )
            )
            return records, board.fen()

        if board.is_game_over():
            raise AssertionError(
                f"Game {spec.game_id} move {move_num} ended without checkmate: {board.outcome()}"
            )

        bmove = spec.black_picker(board)
        assert bmove in board.legal_moves
        bsan = board.san(bmove)
        board.push(bmove)
        next_mem = kf.next_memory_after_black(board, cand)
        assert next_mem in cand.distinct_post_black_memories
        assert next_mem.kind in ("phase", "rule")

        records.append(
            PlyRecord(
                move_num=move_num,
                fen_before=fen_before,
                memory_before=mem,
                entered_phase=res.entered_phase,
                selecting_rule=res.selecting_rule,
                rule_marked_unique=res.rule_marked_unique,
                white_san=cand.san,
                white_uci=cand.uci,
                all_candidates_san=tuple(c.san for c in res.candidates),
                distinct_successor_memories=res.distinct_successor_memories,
                black_san=bsan,
                black_uci=bmove.uci(),
                memory_after=next_mem,
            )
        )
        mem = next_mem

    raise AssertionError(f"Game {spec.game_id} exceeded {max_white_moves} White moves!")


def format_markdown(all_replays: list[tuple[GameSpec, list[PlyRecord], str]]) -> str:
    lines: list[str] = [
        "# Complete Replayed Games (KQK Knight Follow)",
        "",
        "All five games below were generated and verified by `/work/check_games.py` calling the literal selector `/work/knight_follow.py`.",
        "",
        "## Command to Verify All Games",
        "",
        "```bash",
        "python3 /work/check_games.py",
        "```",
        "",
        "Single-position CLI command for `/work/knight_follow.py`:",
        "",
        "```bash",
        'python3 /work/knight_follow.py "<FEN>" --memory phase:1',
        "```",
        "",
        "## Rule Coverage Across the Five Games",
        "",
    ]
    covered: set[str] = set()
    lines.append("| Game | Start FEN | White Moves | Rules Exercised | Issues / Mismatches |")
    lines.append("| --- | --- | --- | --- | --- |")
    for spec, recs, _ in all_replays:
        rset = sorted({r.selecting_rule for r in recs})
        covered.update(rset)
        lines.append(
            f"| {spec.game_id} | `{spec.start_fen}` | {len(recs)} | {', '.join(rset)} | None (0 gaps, 0 mismatches) |"
        )
    lines.append("")
    lines.append(
        f"**All {len(covered)} playing rules covered:** {', '.join(sorted(covered))} "
        "(including `4.1`'s diagonal-enters-cage straight fallback in Game 4)."
    )
    lines.append("")

    for spec, recs, final_fen in all_replays:
        lines.append("---")
        lines.append("")
        lines.append(f"## Game {spec.game_id}: {spec.title}")
        lines.append("")
        lines.append(f"- **Starting FEN:** `{spec.start_fen}`")
        lines.append(f"- **Features exercised:** {spec.features}")
        lines.append(f"- **White tie-breaking choice:** {spec.white_policy_desc}")
        lines.append(f"- **Black reply policy:** {spec.black_policy_desc}")
        lines.append(f"- **Result:** Checkmate in **{len(recs)} White moves** (`{final_fen}`).")
        lines.append("")
        lines.append(
            "| Move | FEN before White's move | Remembered state (in) | Rule | White move | All permitted candidates | Black reply | Next remembered state |"
        )
        lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for r in recs:
            rule_lbl = f"{r.selecting_rule} (*)" if r.rule_marked_unique else r.selecting_rule
            cands_lbl = ", ".join(r.all_candidates_san)
            brep = r.black_san if r.black_san is not None else "—"
            lines.append(
                f"| {r.move_num} | `{r.fen_before}` | {r.memory_before.label()} | "
                f"{rule_lbl} | **{r.white_san}** (`{r.white_uci}`) | {cands_lbl} | "
                f"{brep} | {r.memory_after.label()} |"
            )
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify replayed KQK Knight Follow games.")
    parser.add_argument(
        "--markdown",
        action="store_true",
        help="Print Markdown suitable for games.md instead of brief verification output.",
    )
    parser.add_argument(
        "--write-md",
        metavar="PATH",
        help="Write formatted Markdown directly to PATH after verifying all games.",
    )
    args = parser.parse_args()

    all_replays: list[tuple[GameSpec, list[PlyRecord], str]] = []
    all_rules: set[str] = set()
    for spec in GAMES:
        recs, final_fen = replay_game(spec)
        all_replays.append((spec, recs, final_fen))
        all_rules.update(r.selecting_rule for r in recs)

    if args.write_md:
        with open(args.write_md, "w", encoding="utf-8") as fh:
            fh.write(format_markdown(all_replays))

    if args.markdown:
        print(format_markdown(all_replays))
    else:
        for spec, recs, final_fen in all_replays:
            rseq = [r.selecting_rule for r in recs]
            print(
                f"Game {spec.game_id}: OK | {len(recs)} White moves | "
                f"rules={sorted(set(rseq))} | mate={final_fen}"
            )
        print(f"Verified {len(all_replays)}/5 games. Rules covered ({len(all_rules)}/12): {sorted(all_rules)}")


if __name__ == "__main__":
    main()
