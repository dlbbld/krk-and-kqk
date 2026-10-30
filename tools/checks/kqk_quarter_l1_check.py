"""Verify current quarter-board play, L1's result and the approved example.

Replay the entire production graph with independent chess mechanics, check
repetition on both turns, and audit every reached L1 move and its Black replies.
The document model is a separate rule derivation, run alongside this checker.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess
import chess.pgn

from pathlib import Path as _LabelPath
import sys as _label_sys
_label_sys.path.insert(0, str(_LabelPath(__file__).resolve().parents[1]))
from rule_labels import legacy, legacy_document, legacy_text

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_graph import verify
from method_tools import artifact_identity, command
import kqk_quarter_document_model as model
from kqk_quarter_full_check import repetition_check, universal_bounds


def inspect_graph(path):
    rows, edges, roots = {}, defaultdict(list), []
    with path.open(encoding="utf-8") as stream:
        for raw in stream:
            p = raw.rstrip("\n").split("\t")
            if p[0] == "node":
                index = int(p[1])
                board = chess.Board(p[5])
                k, q, b = (board.king(chess.WHITE),
                           next(iter(board.pieces(chess.QUEEN, chess.WHITE))),
                           board.king(chess.BLACK))
                rows[index] = ((k, q, b, index, b), int(p[4]), p[5])
                if p[2] == "1":
                    roots.append(index)
            elif p[0] == "edge":
                edges[int(p[1])].append((p[3], None if p[4] == "-" else p[4],
                                       None if p[5] == "-" else int(p[5]), legacy("kqk-quarter", p[6].split()[0])))
    nodes, l1, terminal_rules = {}, set(), Counter()
    for index, (state, _, _) in rows.items():
        k, q, b = state[:3]
        rule = edges[index][0][3]
        # Adapt labels only for the older repetition helper: its B3 includes
        # B4's identical continuation, and its M2 is the king-approach rule.
        repetition_rule = {"B4": "B3", "M1": "M2", "M2": "M1"}.get(rule, rule)
        nodes[state] = (repetition_rule, [(wm, bm, None if child is None else rows[child][0])
                                        for wm, bm, child, _ in edges[index]])
        for wm, bm, child, label in edges[index]:
            if bm is None:
                terminal_rules[label] += 1
            if label == "L1":
                move = chess.Move.from_uci(wm)
                assert move.from_square == q
                assert bm is not None and child is not None, (state, wm)
                assert model.cage(k, move.to_square, b, True), (state, wm)
                assert model.final_cage(*rows[child][0][:3]), (state, wm, bm)
                l1.add((index, wm))
    assert l1
    values, _ = universal_bounds(nodes)
    assert len(values) == len(rows)
    assert all(values[state] == expected for state, expected, _ in rows.values())
    repetition = repetition_check(nodes, values)
    assert not repetition["threefold_paths_found"]
    with path.open(encoding="utf-8") as stream:
        starts, mates, maximum = verify(stream, "queen-quarter")
    print("Independent legality, replies and mating values verified.", flush=True)
    assert starts == mates == len(roots) == 144508 and maximum <= 50
    root_sum = sum(rows[index][1] for index in roots)
    return dict(legal_starts=starts, universally_mating_starts=mates, states=len(rows),
                maximum_white_moves=maximum, sum_longest=root_sum,
                mean_longest=root_sum / starts, l1_choices_creating_nonterminal_final_cages=len(l1),
                terminal_choices_by_rule=dict(terminal_rules), repetition=repetition), rows, edges, roots


def inspect_example(rows, edges, roots):
    path = ROOT / "docs/methods/examples/kqk-quarter-final-cage-before-mate.pgn"
    with path.open(encoding="utf-8") as stream:
        game = chess.pgn.read_game(stream)
    assert game is not None and not game.errors
    board, plies = game.board(), list(game.mainline())
    index = next(i for i in roots if chess.Board(rows[i][2]).board_fen() == board.board_fen())
    labels = []
    for n in range(0, len(plies), 2):
        white = plies[n]
        label = white.comment.strip()
        labels.append(label)
        assert white.move in board.legal_moves
        board.push(white.move)
        black = plies[n + 1].move if n + 1 < len(plies) else None
        matching = [e for e in edges[index] if e[0] == white.move.uci()
                    and e[1] == (None if black is None else black.uci())
                    and e[3] == legacy("kqk-quarter", label)]
        assert len(matching) == 1, (index, white.move, black, label)
        if black is None:
            assert board.is_checkmate() and matching[0][2] is None
        else:
            assert black in board.legal_moves
            board.push(black)
            index = matching[0][2]
    assert labels == ["4.3", "4.2", "4.1", "5.2"]
    return dict(white_moves=len(labels), selecting_rules=labels, result="checkmate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    identity, binary_hash = artifact_identity("queen-quarter")
    graph = ROOT / "target/kqk-quarter-l1-final-cage.tsv"
    with graph.open("w", encoding="utf-8", newline="\n") as stream:
        subprocess.run(command("queen-quarter", "graph"), stdout=stream, check=True)
    result, rows, edges, roots = inspect_graph(graph)
    result["example"] = inspect_example(rows, edges, roots)
    sources = [Path(__file__), ROOT / "tools/method_graph.py", ROOT / "tools/method_tools.py",
               ROOT / "tools/checks/kqk_quarter_full_check.py",
               ROOT / "tools/checks/kqk_quarter_document_model.py",
               ROOT / "docs/methods/kqk-quarter-board-method.md",
               ROOT / "docs/methods/examples/kqk-quarter-final-cage-before-mate.pgn"]
    result.update(runtime_source_identity=identity, binary_sha256=binary_hash,
                  source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                        cwd=ROOT, text=True).strip(),
                  input_sha256_lf={str(p.relative_to(ROOT)): hashlib.sha256(
                      p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in sources},
                  graph_sha256=hashlib.sha256(graph.read_bytes()).hexdigest(), passed=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
