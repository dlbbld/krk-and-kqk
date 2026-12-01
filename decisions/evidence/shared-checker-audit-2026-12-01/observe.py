"""Reproduce the December 1 checker audit on the reviewed checkout, using the shipped toy selectors."""
from pathlib import Path
import io
import json
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
TOOLS = ROOT / "tools"
TESTS = ROOT / "tests"
sys.path[:0] = [str(TOOLS), str(TESTS)]

import chess
import review_checker as checker
import review_paired_compare as paired
import test_review_checker as toys


def measure(folder, name, selector_source, fen):
    case = folder / name
    case.mkdir()
    selector_path = case / "selector.py"
    selector_path.write_text(selector_source)
    starts = case / "starts"
    starts.write_text(fen + "\n")
    output = case / "out"
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(TOOLS), str(TESTS)]))
    process = subprocess.run(
        [sys.executable, str(TOOLS / "review_checker.py"), "--selector", str(selector_path),
         "--piece", "R", "--starts", str(starts), "--output", str(output)],
        env=env, capture_output=True, text=True, timeout=25,
    )
    result = {"exit": process.returncode}
    if process.stderr:
        result["error"] = process.stderr.splitlines()[-1]
    if (output / "summary.json").exists():
        report = json.loads((output / "summary.json").read_text())
        for key in ("starts that mate under every option and reply", "maximum",
                    "starts affected, by failure", "starts affected, by audit finding", "board history"):
            result[key] = report[key]
    return result


def compare(selector, graph):
    states = io.StringIO()
    result = paired.compare(selector, chess.ROOK, graph, states)
    return {
        "equivalent": result["complete equivalence on every paired state"],
        "paired": result["paired states"],
        "uncovered": result["author nodes not reached by pairing"],
        "records": len(states.getvalue().splitlines()),
        "differences": {k: v for k, v in result["differences"].items() if v},
    }


def two_continuations(board, memory):
    if memory == "start":
        return [toys.option("f1f2", "T.wait", token=i) for i in (1, 3)]
    return toys.shuttle(4).decide(board, memory)


def run(folder):
    results = {}
    results["threefold"] = measure(folder, "repetition", """
from test_review_checker import shuttle
s = shuttle(4)
start_memory, decide, after_reply = s.start_memory, s.decide, s.after_reply
""", toys.SHUTTLE)

    results["growing memory"] = measure(folder, "growing", """
from test_review_checker import shuttle
s = shuttle(10**12)
start_memory, after_reply = s.start_memory, s.after_reply
def decide(board, memory):
    if memory == 105:
        raise RuntimeError("audit guard reached 105 completed White turns")
    return s.decide(board, memory)
""", toys.SHUTTLE)

    results["capture and gap"] = measure(folder, "capture", """
from test_review_checker import option
def start_memory(board): return 0
def after_reply(board, token): return 1
def decide(board, memory):
    if memory == 0:
        return [option("a4e4")]
    return {"gap": "G", "reason": "no instruction"}
""", "8/8/8/4k3/R7/8/8/K7 w - - 0 1")

    results["stalemate requiring reply"] = measure(folder, "stalemate", """
from test_review_checker import option
def start_memory(board): return None
def decide(board, memory): return [option("a1g1")]
def after_reply(board, token): return token
""", toys.CORNER)

    results["dataclass"] = measure(folder, "dataclass", """
from __future__ import annotations
from dataclasses import dataclass
from test_review_checker import option
@dataclass(frozen=True)
class Memory:
    phase: str = "start"
def start_memory(board): return Memory()
def decide(board, memory): return [option("a1a8", expect="mate")]
def after_reply(board, token): return token
""", toys.CORNER)

    selector = toys.shuttle(2)
    graph = toys.author_graph(selector, toys.SHUTTLE, folder)
    no_roots = folder / "no-roots.tsv"
    rows = [line.split("\t") for line in graph.read_text().splitlines()]
    for row in rows:
        if row[0] == "node":
            row[2] = "0"
    no_roots.write_text("".join("\t".join(row) + "\n" for row in rows))
    results["no roots"] = compare(selector, no_roots)
    results["gap trace"] = compare(toys.toy(lambda b, m: {"gap": "G", "reason": "gap"}), graph)

    def wrongly_expects_mate(board, memory):
        return [dict(opt, expect="mate") for opt in selector.decide(board, memory)]

    results["mate with legal reply"] = compare(toys.toy(wrongly_expects_mate, start=0), graph)
    labelled = folder / "explicit-step.tsv"
    labelled.write_text(graph.read_text().replace("T.wait toy", "T.wait(1) toy"))
    results["explicit first step omitted"] = compare(selector, labelled)
    other = toys.toy(two_continuations, start="start")
    results["identical two continuations"] = compare(other, toys.author_graph(other, toys.SHUTTLE, folder))

    def mate_requiring_reply(board, memory):
        rook, = board.pieces(chess.ROOK, chess.WHITE)
        return [toys.option(chess.Move(rook, chess.A8).uci())]

    walk = checker.Walk(toys.toy(mate_requiring_reply), chess.ROOK)
    walk.run([(chess.H6, chess.square(0, rank), chess.H8) for rank in range(6)])
    _, masks = walk.lengths()
    kind = "game ends where a reply is required"
    results["six continuation findings"] = {
        "affected": sum(bool(masks[root] & walk.bit[kind]) for root in walk.roots),
        "witnesses": len(walk.witness[kind]),
    }
    return results


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(run(Path(tmp)), indent=2))
