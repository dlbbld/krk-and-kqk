"""Compare queen preparation graphs, allowing only the requested rule labels."""
import argparse
from collections import Counter
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import re
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import source_digest

CORNERS = {chess.A1, chess.A8, chess.H1, chess.H8}


def verify_documents():
    texts = [(ROOT / "docs/methods" / name).read_text(encoding="utf-8")
             for name in ("krk-half-board-method.md", "kqk-half-board-method.md",
                          "kqk-quarter-board-method.md")]
    definitions = [re.search(r"\*\*Empty edge line\.\*\* .*?(?=\n\n)", text, re.S).group()
                   for text in texts]
    assert definitions[0] == definitions[1] == definitions[2]
    blocks = []
    for text in texts:
        start = text.index("- **B2 Enter an empty edge line.**")
        end = re.search(r"^#{3,4} Phase two:", text[start:], re.M).start() + start
        blocks.append(text[start:end])
    assert blocks[1] == blocks[2], "Queen B2/B3/B4 wording differs"
    rook_b2, queen_b2 = [" ".join(block.split("- Then", 1)[0].split())
                         for block in blocks[:2]]
    assert rook_b2.replace("rook", "queen") == queen_b2
    for rule in ("B3", "B4"):
        parts = []
        for block in blocks[:2]:
            part = block[block.index(f"- **{rule} "):]
            if rule == "B3":
                part = part[:part.index("- **B4 ")]
            parts.append(" ".join(part.split()))
        assert parts[0].replace("rook", "queen") == parts[1], rule
    return {"identical_edge_definitions": True, "identical_queen_preparation": True,
            "rook_queen_move_wording_matches": True}


def empty_edge(square, king, black):
    return any(coordinate(square) in (0, 7)
               and coordinate(king) != coordinate(square)
               and coordinate(black) != coordinate(square)
               for coordinate in (chess.square_rank, chess.square_file))


def compare(before, after, before_source, quarter):
    digest = hashlib.sha256()
    nodes = roots = edges = root_sum = maximum = 0
    rule_states, rule_choices = Counter(), Counter()
    board, selected, label = None, set(), None

    def finish():
        if not selected:
            return
        king, black = board.king(chess.WHITE), board.king(chess.BLACK)
        queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
        if label == "B2":
            assert not empty_edge(queen, king, black)
            target = lambda square: empty_edge(square, king, black)
        else:
            assert (queen in CORNERS) == (label == "B4")
            target = lambda square: square in CORNERS
        expected = {move.uci() for move in board.legal_moves
                    if move.from_square == queen and target(move.to_square)
                    and chess.square_distance(move.to_square, black) > 1}
        assert selected == expected and expected, (board.fen(), label, selected, expected)
        rule_states[label] += 1
        rule_choices[label] += len(selected)

    with before.open(encoding="utf-8") as a, after.open(encoding="utf-8") as b:
        for old, new in zip_longest(a, b):
            assert old is not None and new is not None, "Graph lengths differ"
            if old.startswith("source\t"):
                assert old.strip().split("\t")[1] == before_source
                assert new.strip().split("\t")[1] == source_digest()
                continue
            normalized = old.replace("B2 Enter an edge line", "B2 Enter an empty edge line")
            if quarter and old.startswith("edge\t") and board is not None:
                queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
                if queen in CORNERS:
                    normalized = normalized.replace("\tB3 Go to a corner", "\tB4 Go to another corner")
            assert normalized == new, (old, new)
            digest.update(new.encode("utf-8"))
            fields = new.rstrip("\n").split("\t")
            if fields[0] == "node":
                finish()
                selected, label = set(), None
                assert int(fields[1]) == nodes and fields[3] == "0" and fields[4] != "-"
                nodes += 1
                board = chess.Board(fields[5])
                if fields[2] == "1":
                    roots += 1
                    root_sum += int(fields[4])
                    maximum = max(maximum, int(fields[4]))
            elif fields[0] == "edge":
                edges += 1
                rule = fields[6].split()[0]
                if rule in ("B2", "B3", "B4"):
                    assert label in (None, rule)
                    label = rule
                    selected.add(fields[3])
            else:
                assert fields[0] == "method", fields
        finish()
    assert roots == 144508 and set(rule_states) == {"B2", "B3", "B4"}
    return {"states": nodes, "reply_edges": edges, "roots": roots,
            "maximum_white_moves": maximum, "sum_root_lengths": root_sum,
            "preparation_rule_states": dict(rule_states),
            "preparation_white_choices": dict(rule_choices),
            "normalized_payload_sha256_lf": digest.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--before-source", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = {"before_source": args.before_source, "after_source": source_digest(),
              "checker_sha256_lf": hashlib.sha256(
                  Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()}
    result["wording"] = verify_documents()
    for method in ("half", "quarter"):
        result[method] = compare(args.directory / f"before-{method}.tsv",
                                 args.directory / f"after-{method}.tsv",
                                 args.before_source, method == "quarter")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
