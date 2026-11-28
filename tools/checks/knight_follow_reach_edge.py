"""Compare the adopted Knight Follow graph and the pinned 1.2 Reach the edge trial."""
import argparse
from collections import Counter
import json
from pathlib import Path

import chess


def coordinates(square):
    return chess.square_file(square), chess.square_rank(square)


def on_edge(square):
    return any(n in (0, 7) for n in coordinates(square))


def valid_cage(king, queen, black):
    q, k, b = map(coordinates, (queen, king, black))
    if q[0] == b[0] or q[1] == b[1]:
        return False
    corner = tuple(0 if b[i] < q[i] else 7 for i in range(2))
    if all(min(c, a) <= v <= max(c, a) for c, a, v in zip(corner, q, k)):
        return False
    return sorted(abs(c - a) for c, a in zip(corner, q)) not in ([1, 1], [1, 2])


def phase_one(fen):
    board = chess.Board(fen)
    queen, = board.pieces(chess.QUEEN, chess.WHITE)
    king, black = board.king(chess.WHITE), board.king(chess.BLACK)
    assert not valid_cage(king, queen, black)
    moves = list(board.generate_legal_moves(from_mask=chess.BB_SQUARES[queen]))
    unattacked = [m for m in moves if chess.square_distance(m.to_square, black) > 1]
    direct = {m.uci() for m in moves if valid_cage(king, m.to_square, black)
              and (m in unattacked or chess.square_distance(m.to_square, king) == 1)}
    if direct:
        return "1.1", direct
    if not on_edge(queen):
        return "1.2", {m.uci() for m in unattacked if on_edge(m.to_square)}
    return "1.3", {m.uci() for m in unattacked if chess.BB_SQUARES[m.to_square] & chess.BB_CORNERS}


def measure(path, identity, check_moves):
    roots, building = {}, {}
    corner_start_nodes = set()
    terminal = Counter()
    corner_replies = Counter()
    boards = {}
    with path.open(encoding="utf-8") as stream:
        assert next(stream).strip() == "source\t" + identity
        assert next(stream).strip() == "method\tKQK knight follow method"
        for line in stream:
            f = line.rstrip().split("\t")
            if f[0] == "node":
                _, node, root, failed, depth, fen, _ = f
                assert failed == "0" and depth != "-"
                boards[node] = fen
                if root == "1":
                    roots[fen] = int(depth)
                    ranks = fen.split()[0].split("/")
                    if any(r.startswith("Q") or r.endswith("Q") for r in (ranks[0], ranks[-1])):
                        corner_start_nodes.add(node)
            elif f[0] == "edge" and f[6].startswith("1."):
                assert f[1] == node
                rule = f[6].split()[0]
                row = building.setdefault(node, (fen, int(depth), rule, set(), set()))
                assert rule == row[2]
                row[3].add(f[3])
                if f[5] == "-":
                    board = chess.Board(fen)
                    board.push_uci(f[3])
                    assert f[4] == "-" and board.is_checkmate()
                    terminal[rule] += 1
                else:
                    row[4].add(f[5])
                    if rule == "1.3":
                        corner_replies[f[5]] += 1
    assert len(roots) == 144508
    lengths, origins = {}, Counter()
    exits = set()
    for node, (fen, depth, rule, moves, successors) in sorted(building.items(), key=lambda item: item[1][1]):
        assert all(building[n][1] < depth for n in successors if n in building)
        lengths[node] = 1 + max((lengths.get(n, 0) for n in successors), default=0)
        if check_moves:
            assert phase_one(fen) == (rule, moves), fen
        exits.update(n for n in successors if n not in building)
        if rule == "1.3":
            queen, = chess.Board(fen).pieces(chess.QUEEN, chess.WHITE)
            origins["corner" if chess.BB_SQUARES[queen] & chess.BB_CORNERS else "other"] += 1
    for node in exits:
        board = chess.Board(boards[node])
        queen, = board.pieces(chess.QUEEN, chess.WHITE)
        assert valid_cage(board.king(chess.WHITE), queen, board.king(chess.BLACK))
    # Check which rule supplies the very next move, independently of the
    # three-move phase bound. Every 1.1 choice there must build the cage.
    assert not terminal["1.3"]
    for node in corner_replies:
        fen, _, rule, moves, successors = building[node]
        assert rule == "1.1" and phase_one(fen) == (rule, moves)
        assert successors.isdisjoint(building)
    corner_starts = Counter(building[node][2] for node in corner_start_nodes)
    assert set(corner_starts) == {"1.1", "1.3"}
    maximum = max(roots.values())
    return roots, {
        "legal_starts": len(roots), "maximum": maximum,
        "starts_at_maximum": sum(v == maximum for v in roots.values()),
        "sum": sum(roots.values()), "mean": sum(roots.values()) / len(roots),
        "maximum_phase_one_moves": max(lengths.values()), "phase_one_states": len(building),
        "rule_1_3_states_by_queen_origin": origins, "phase_one_mating_edges": terminal,
        "nonterminal_phase_one_exit_states_checked": len(exits),
        "rule_1_3_move_reply_pairs_all_followed_by_1_1": sum(corner_replies.values()),
        "corner_start_phase_one_first_rules": corner_starts,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("trial", type=Path)
    args = parser.parse_args()
    old, baseline = measure(args.baseline, "e12c53eb938e0188", False)
    new, trial = measure(args.trial, "e7638758ba9a61e1", True)
    assert old.keys() == new.keys()
    print(json.dumps({"baseline": baseline, "trial": trial, "per_start_delta":
          dict(sorted(Counter(new[fen] - d for fen, d in old.items()).items()))}, indent=2))
