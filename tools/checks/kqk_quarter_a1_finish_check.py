"""Check whether A1's four-square result is exactly its mating outcome.

Use the retained, independently replayed graph; do not change any move rule.
Separately test every guarded four-square cage with independent chess mechanics.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import source_digest


def cage_size(queen, black):
    qf, qr = chess.square_file(queen), chess.square_rank(queen)
    bf, br = chess.square_file(black), chess.square_rank(black)
    assert qf != bf and qr != br
    cf, cr = (0 if bf < qf else 7), (0 if br < qr else 7)
    return (abs(qf - cf) + 1) * (abs(qr - cr) + 1)


def guarded_four_square_cages():
    checked = 0
    for black in (chess.A1, chess.A8, chess.H1, chess.H8):
        bf, br = chess.square_file(black), chess.square_rank(black)
        qf, qr = (1 if bf == 0 else 6), (1 if br == 0 else 6)
        queen = chess.square(qf, qr)
        for king in chess.SQUARES:
            kf, kr = chess.square_file(king), chess.square_rank(king)
            inside = min(bf, qf) <= kf <= max(bf, qf) and min(br, qr) <= kr <= max(br, qr)
            if inside or chess.square_distance(king, queen) != 1:
                continue
            board = chess.Board.empty()
            board.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
            board.set_piece_at(queen, chess.Piece(chess.QUEEN, chess.WHITE))
            board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
            board.turn = chess.BLACK
            assert board.is_valid() and board.is_checkmate(), board.fen()
            checked += 1
    assert checked == 20
    return checked


def check(graph):
    receipt_path = ROOT / "decisions/evidence/kqk-quarter-l1-final-cage/graph-check.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["passed"] and receipt["runtime_source_identity"] == source_digest()
    graph_hash = hashlib.sha256(graph.read_bytes()).hexdigest()
    assert graph_hash == receipt["graph_sha256"]
    histogram, seen, mates = Counter(), set(), 0
    fen = board = None
    for line in graph.open(encoding="utf-8"):
        fields = line.rstrip("\n").split("\t")
        if fields[0] == "node":
            fen, board = fields[5], None
        elif fields[0] == "edge" and fields[6].split()[0] == "A1":
            choice = (fields[1], fields[2])
            if choice in seen:
                continue
            seen.add(choice)
            if board is None:
                board = chess.Board(fen)
            queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
            move = chess.Move.from_uci(fields[3])
            assert move.from_square == queen
            size = cage_size(move.to_square, board.king(chess.BLACK))
            terminal = fields[4] == "-"
            # The retained full-graph replay verified that every terminal
            # choice is actual checkmate, with no missing Black reply.
            assert terminal == (size == 4), (fen, move.uci(), size, terminal)
            histogram[size] += 1
            mates += terminal
    assert seen and mates == receipt["terminal_choices_by_rule"]["A1"]
    return dict(passed=True, runtime_source_identity=source_digest(),
                source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                      cwd=ROOT, text=True).strip(),
                a1_choices=len(seen), a1_mating_choices=mates,
                four_square_choices=histogram[4], mismatches=0,
                resulting_cage_sizes=dict(sorted(histogram.items())),
                guarded_four_square_placements=guarded_four_square_cages(),
                graph_sha256=graph_hash,
                receipt_sha256_lf=hashlib.sha256(receipt_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check(args.graph)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
