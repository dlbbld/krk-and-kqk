"""Check the explicit empty-edge-line B2 against retained before/after graphs."""
import argparse
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import source_digest


def empty_edge(square, king, black):
    """Membership in any of the four outer lines occupied by neither king."""
    for coordinate in (chess.square_rank, chess.square_file):
        if coordinate(square) in (0, 7):
            if coordinate(king) != coordinate(square) != coordinate(black):
                return True
    return False


def compare(before, after, old_source):
    digest = hashlib.sha256()
    nodes = edges = roots = corners = b2_states = b2_choices = root_sum = maximum = 0
    board = None
    selected = set()

    def finish():
        nonlocal b2_states, b2_choices
        if not selected:
            return
        king, black = board.king(chess.WHITE), board.king(chess.BLACK)
        rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
        assert not empty_edge(rook, king, black), board.fen()
        expected = {move.uci() for move in board.legal_moves
                    if move.from_square == rook and empty_edge(move.to_square, king, black)
                    and chess.square_distance(move.to_square, black) > 1}
        assert selected == expected and expected, (board.fen(), selected, expected)
        b2_states += 1
        b2_choices += len(selected)

    with before.open(encoding="utf-8") as a, after.open(encoding="utf-8") as b:
        for old, new in zip_longest(a, b):
            assert old is not None and new is not None, "Graph lengths differ"
            if old.startswith("source\t"):
                assert old.strip().split("\t")[1] == old_source
                assert new.strip().split("\t")[1] == source_digest()
                continue
            normalized = old.replace("B2 Enter an edge line", "B2 Enter an empty edge line")
            assert normalized == new, (old, new)
            digest.update(new.encode("utf-8"))
            fields = new.rstrip("\n").split("\t")
            if fields[0] == "node":
                finish()
                selected = set()
                assert int(fields[1]) == nodes and fields[3] == "0" and fields[4] != "-"
                nodes += 1
                if fields[2] == "1":
                    roots += 1
                    root_sum += int(fields[4])
                    maximum = max(maximum, int(fields[4]))
                board = chess.Board(fields[5])
                rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
                if rook in (chess.A1, chess.H1, chess.A8, chess.H8):
                    corners += 1
                    assert empty_edge(rook, board.king(chess.WHITE), board.king(chess.BLACK))
            elif fields[0] == "edge":
                edges += 1
                if fields[6].startswith("B2 "):
                    selected.add(fields[3])
            else:
                assert fields[0] == "method", fields
        finish()
    assert roots == 175168 and b2_states > 0
    return {"nodes": nodes, "reply_edges": edges, "roots": roots,
            "b2_states": b2_states, "b2_white_choices": b2_choices,
            "corner_states_on_an_empty_edge_line": corners,
            "normalized_payload_sha256_lf": digest.hexdigest(),
            "maximum_white_moves": maximum, "sum_root_lengths": root_sum}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--before-source", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = {"before_source": args.before_source, "after_source": source_digest(),
              "checker_sha256_lf": hashlib.sha256(
                  Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()}
    for method, suffix in (("half", ""), ("half-optimized", "-optimized")):
        result[method] = compare(args.directory / f"before{suffix}.tsv",
                                 args.directory / f"after{suffix}.tsv", args.before_source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
