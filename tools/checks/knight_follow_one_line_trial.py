"""Compare five exported graphs for the November 22 one-line finish experiment.

Pass the directory containing baseline/graph.tsv and one graph per patch stem.
Reconstruct the source identity from the retained commit and patches before
reading the graphs. Print the paired results as JSON.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
import hashlib
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import zipfile

import chess.pgn

from acyclic_board_history import graph_history
from kqk_knight_max_shrink_trial import digest


ROOT = Path(__file__).resolve().parents[2]
BASE = "9abb940a82886a6fd81568a3a7d391333102a658"
EVIDENCE = ROOT / "decisions/evidence/kqk-knight-follow-one-line-trial"


def identity(name, evidence=EVIDENCE):
    archive = subprocess.check_output(
        ["git", "archive", "--format=zip", BASE, "src"], cwd=ROOT
    )
    with TemporaryDirectory() as directory:
        tree = Path(directory)
        with zipfile.ZipFile(io.BytesIO(archive)) as files:
            files.extractall(tree)
        if name != "baseline":
            subprocess.run(["git", "init", "-q"], cwd=tree, check=True)
            subprocess.run(["git", "apply", str(evidence / (name + ".patch"))],
                           cwd=tree, check=True)
        return digest({p.relative_to(tree).as_posix(): p.read_bytes().replace(b"\r\n", b"\n")
                       for p in (tree / "src").rglob("*.rs")})


def compare(graph, expected_id, game, baseline):
    roots, values, edges = {}, [], defaultdict(list)
    selected = {}
    with graph.open(encoding="utf-8") as stream:
        assert stream.readline().rstrip() == "source\t" + expected_id
        assert stream.readline().rstrip() == "method\tKQK knight follow method"
        for line in stream:
            fields = line.rstrip().split("\t")
            if fields[0] == "node":
                index = int(fields[1])
                assert index == len(values) and fields[3] == "0"
                values.append(int(fields[4]))
                if fields[2] == "1":
                    roots[fields[5]] = index
            elif fields[0] == "edge":
                child = None if fields[5] == "-" else int(fields[5])
                parent = int(fields[1])
                edges[parent].append((fields[3], fields[4], child))
                rule = fields[6].split()[0]
                assert selected.setdefault(parent, rule) == rule
    assert len(roots) == 144508
    for i, value in enumerate(values):
        assert value == 1 + max(0 if t is None else values[t] for _, _, t in edges[i])
    bounds = {fen: values[i] for fen, i in roots.items()}
    reference = baseline if baseline is not None else bounds
    assert bounds.keys() == reference.keys()
    gains = Counter(reference[f] - v for f, v in bounds.items())
    start = roots[game.board().fen()]

    @cache
    def best_allowed_white(i):
        by_move = defaultdict(list)
        for white, _, target in edges[i]:
            by_move[white].append(0 if target is None else best_allowed_white(target))
        return 1 + min(max(replies) for replies in by_move.values())

    board = game.board()
    line, current = [], start
    while current is not None:
        w, b, current = max(edges[current], key=lambda e: 0 if e[2] is None else values[e[2]])
        for uci in (w, b):
            if uci != "-":
                move = chess.Move.from_uci(uci)
                assert board.is_legal(move)
                line.append(move)
                board.push(move)
    assert board.is_checkmate()

    @cache
    def king_steps_before_lock(i):
        if selected[i] in ("4.1", "4.2"):
            return 0
        assert selected[i] in ("L1", "L2", "L3", "L4")
        return int(selected[i] in ("L3", "L4")) + max(
            king_steps_before_lock(t) for _, _, t in edges[i]
        )

    line_positions = [i for i, rule in selected.items() if rule.startswith("L")]
    most_king_steps = max(map(king_steps_before_lock, line_positions), default=None)

    def check_pgn(node, index, path):
        for white in node.variations:
            w = white.move.uci()
            for reply in white.variations or [None]:
                b = reply.move.uci() if reply else "-"
                targets = [t for wm, bm, t in edges[index] if (wm, bm) == (w, b)] if index is not None else []
                matches = path and bool(targets)
                if reply:
                    yield from check_pgn(reply, targets[0] if matches else None, matches)
                else:
                    end = white.board()
                    assert end.is_checkmate()
                    yield {"last_white_move": end.fullmove_number, "allowed": matches}

    history = graph_history(graph)
    assert history["passed"]
    with graph.open("rb") as stream:
        graph_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    return bounds, dict(source=expected_id, graph_sha256=graph_hash,
                        roots=len(bounds), sum_white_moves=sum(bounds.values()),
                        maximum=max(bounds.values()), mean=sum(bounds.values()) / len(bounds),
                        gain_histogram=dict(sorted(gains.items())), history=history,
                        max_king_steps_from_line_entry_before_lock=most_king_steps,
                        example_max=values[start], example_best_allowed_white=best_allowed_white(start),
                        example_longest_line=game.board().variation_san(line),
                        supplied_lines=list(check_pgn(game, start, True)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    with (EVIDENCE / "daniel-example.pgn").open(encoding="utf-8") as stream:
        game = chess.pgn.read_game(stream)
    assert game is not None and not game.errors
    baseline = None
    results = {}
    for name in ["baseline", "line-knight", "line-approach", "late-knight", "late-approach"]:
        bounds, results[name] = compare(args.directory / name / "graph.tsv", identity(name), game, baseline)
        if name == "baseline":
            baseline = bounds
    print(json.dumps(dict(base=BASE, variants=results), indent=2))


if __name__ == "__main__":
    main()
