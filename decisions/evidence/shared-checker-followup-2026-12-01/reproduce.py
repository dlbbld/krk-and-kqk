"""Reproduce the follow-up against the exact candidate. Pass its checkout as argv[1]."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import chess

CANDIDATE = "9985510764eefad40732144ffc4c446e53760473"
root = Path(sys.argv[1]).resolve()
observed = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
if observed != CANDIDATE:
    sys.exit(f"Use the audited checkout {CANDIDATE}, found {observed}")
sys.path.insert(0, str(root / "tests"))
sys.path.insert(0, str(root / "decisions/evidence/shared-review-checker-2026-12-01/adapters"))
from test_review_checker import CORNER, SHUTTLE, checker, option, paired, toy, walk
import grok_krk_half as half


def terminal(folder, move):
    path = folder / "graph.tsv"
    board = chess.Board(CORNER)
    board.push_uci(move)
    mate = board.is_checkmate()
    assert mate or board.is_stalemate()
    # Author exporter uses a terminal edge for both. A failed node has no length.
    path.write_text(f"node\t0\t1\t{int(not mate)}\t{'1' if mate else '-'}\t{CORNER}\tinitial\n"
                    f"edge\t0\t0\t{move}\t-\t-\tT toy\n")
    start = checker.squares(chess.Board(CORNER), chess.ROOK)
    report = paired.compare(toy(lambda b, m: [option(move, expect="mate")]),
                            chess.ROOK, path, starts=[start])
    return {"is_mate": mate, "equivalent": report["complete equivalence on every paired state"],
            "differences": sum(report["differences"].values())}


def cycle(board, memory):
    if memory == "gap":
        return {"gap": "G", "reason": "missing instruction"}
    if board.king(chess.BLACK) == chess.H8:
        return [option("f1f2"), option("f1f3", token="gap")]
    return [option("f2f1")]


def affected(boards):
    graph = checker.Walk(toy(cycle), chess.ROOK)
    graph.run([checker.squares(board, chess.ROOK) for board in boards])
    _, mask = graph.lengths()
    return {board.board_fen(): bool(mask[index] & graph.bit["instruction gap"])
            for board, index in zip(boards, graph.roots)}


def black_repeat(board, memory):
    # The forced prefix is adapted from the frozen Gemini harness's control 4c.
    # Off the witness line, start the frozen half-board method from that position.
    sequence = {(0, chess.B8): "d7h7", (1, chess.A8): "h7e7", (2, chess.B8): "e7h7",
                (3, chess.C8): "h7f7", (4, chess.B8): "f7h7"}
    if isinstance(memory, int):
        move = sequence.get((memory, board.king(chess.BLACK)))
        if move:
            return [option(move, token=memory + 1)]
        memory = ("half", half.start_memory(board))
    actions = half.decide(board, memory[1])
    return [dict(action, token=("half", action["token"])) for action in actions]


with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    a = chess.Board(SHUTTLE)
    b = a.copy()
    b.push_uci("f1f2")
    b.push_uci("h8g8")
    empty = folder / "empty.fen"
    empty.write_text("")
    out = folder / "result"
    selector = root / "decisions/evidence/shared-review-checker-2026-12-01/adapters/grok_krk_half.py"
    process = subprocess.run([sys.executable, str(root / "tools/review_checker.py"),
                              "--piece", "R", "--starts", str(empty), "--selector", str(selector),
                              "--output", str(out)], stdout=subprocess.DEVNULL)
    summary = json.loads((out / "summary.json").read_text())
    graph, length, flags = walk(toy(black_repeat, start=0), "1k6/3R4/1K6/8/8/8/8/8 w - - 0 1")
    history = graph.history()
    print(json.dumps({
        "stated mate at stalemate": terminal(folder, "a1g1"),
        "stated mate at checkmate": terminal(folder, "a1a8"),
        "gap by start in order A,B": affected([a, b]),
        "gap by start in order B,A": affected([b, a]),
        "empty start file": {"exit": process.returncode, "starts": summary["starts"],
                             "exploration complete": summary["exploration complete"]},
        "Black-only repetition": {"length": length, "findings": sorted(flags),
                                  "White occurrences": history["white to move"]["most occurrences on one line"],
                                  "Black occurrences": history["black to move"]["most occurrences on one line"]}
    }, indent=2))
