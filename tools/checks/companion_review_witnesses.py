"""Check the positional errata to the three frozen November 30 Gemini reviews."""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import chess
import chess.pgn


CANDIDATE = "d3de1c1993860e82c3d9f09019481f18ebd8e2f2"
DATA = Path(__file__).resolve().parents[2] / "decisions/evidence/gemini-high-level-2026-11-30"


def packet_game(method, name):
    with ZipFile(DATA / method / "packet.zip") as archive:
        text = archive.read(f"companion/games/{name}.pgn").decode()
    game = chess.pgn.read_game(io.StringIO(text))
    assert game is not None and not game.errors
    return game


def in_opposition(white, black):
    files = abs(chess.square_file(white) - chess.square_file(black))
    ranks = abs(chess.square_rank(white) - chess.square_rank(black))
    return (files, ranks) in ((0, 2), (2, 0))


def quarter_captions():
    game = packet_game("krk-quarter", "krk-quarter-illustrated-longest")
    board = game.board()
    rows = []
    for node in game.mainline():
        if board.turn == chess.WHITE and "into opposition on e7" in node.comment:
            wk, bk = board.king(chess.WHITE), board.king(chess.BLACK)
            enters = in_opposition(node.move.to_square, bk)
            assert enters != in_opposition(wk, bk)
            rows.append(dict(turn=board.fullmove_number, fen=board.fen(),
                             move=board.san(node.move), enters_opposition=enters,
                             destination_is_e7=node.move.to_square == chess.E7))
        board.push(node.move)
    assert [r["turn"] for r in rows if not r["enters_opposition"]] == [4, 10, 16, 22, 28]
    assert [r["turn"] for r in rows if r["destination_is_e7"]] == [31]
    return rows


def half_waiting_positions():
    positions = {}
    for axis in ("rank", "file"):
        game = packet_game("krk-half", "krk-half-illustrated-complete-" + axis)
        board = game.board()
        for move in game.mainline_moves():
            if board.fullmove_number == 14 and board.turn == chess.WHITE:
                positions[axis] = [board.fen(), board.san(move)]
                break
            board.push(move)
    assert positions["rank"][1] == "Rb7" and positions["file"][1] == "Rg2"
    return positions


def queen_histories(graph):
    # Accept the exact independently exported author graph used for this comparison.
    reference = json.loads((DATA / "author-provenance.json").read_text())
    assert reference["candidate"] == CANDIDATE
    expected_hash = reference["methods"]["kqk-knight-follow"]["graph_sha256"]
    with graph.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == expected_hash
    board = chess.Board("8/8/8/8/8/2K3Q1/k7/8 w - - 0 1")
    assert board.is_valid()
    start = board.board_fen()
    board.push_san("Qb8")
    board.push_san("Ka1")
    target = board.board_fen()
    nodes = {}
    with graph.open() as stream:
        for line in stream:
            if line.startswith("node\t"):
                _, ident, root, _, _, fen, state = line.rstrip().split("\t")
                if fen.split()[0] in (start, target):
                    nodes[ident] = (fen.split()[0], root, state)
    arrival = None
    next_moves = {}
    with graph.open() as stream:
        for line in stream:
            if not line.startswith("edge\t"):
                continue
            _, parent, _, white, black, child, rule = line.rstrip().split("\t")
            if parent not in nodes:
                continue
            if nodes[parent][:2] == (start, "1") and (white, black) == ("g3b8", "a2a1"):
                assert nodes[child][0] == target and rule.split()[0] == "1.1"
                arrival = child
            if nodes[parent][0] == target:
                next_moves.setdefault(parent, set()).add((white, rule.split()[0]))
    root, = [ident for ident, n in nodes.items() if n[:2] == (target, "1")]
    assert next_moves[root] == {("b8b2", "0.1")}
    assert arrival and {r for _, r in next_moves[arrival]} == {"2.2"}
    counts = Counter()
    with ZipFile(DATA / "kqk-knight-follow/review.zip") as archive:
        for line in io.TextIOWrapper(archive.open("reached.tsv"), encoding="utf-8"):
            _, pairs = line.strip().split("\t")
            rules = sorted({p.split(":")[1] for p in pairs.split()})
            if "0.1" in rules:
                counts[" and ".join(rules)] += 1
    assert counts == {"0.1": 72, "0.1 and 2.2": 96, "0.1 and 4.1": 8, "0.1 and 4.2": 16}
    return dict(start=start, line="1. Qb8 Ka1", reached=target, initial=sorted(next_moves[root]),
                after_line=sorted(next_moves[arrival]), by_rule=dict(sorted(counts.items())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queen-graph", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(dict(candidate=CANDIDATE, half_waiting=half_waiting_positions(),
                          quarter_longest=quarter_captions(), queen_histories=queen_histories(args.queen_graph)), indent=2))
