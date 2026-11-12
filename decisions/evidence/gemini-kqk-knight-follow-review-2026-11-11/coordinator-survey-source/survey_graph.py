"""Coordinator traversal of a frozen reviewer selector and ordinary chess moves."""
import argparse
from collections import Counter, defaultdict
from dataclasses import asdict
import hashlib
import json
from pathlib import Path

import chess
import chess.pgn

from core import MethodState
from legal_starts import placements
from method_bridge import choose, advance, local_audit, after_reply_audit
from review_paths import analyze, backwards

KING = chess.Piece(chess.KING, chess.WHITE)
QUEEN = chess.Piece(chess.QUEEN, chess.WHITE)
BLACK = chess.Piece(chess.KING, chess.BLACK)


def board_key(board):
    queen_bits = board.queens & board.occupied_co[chess.WHITE]
    queen = chess.lsb(queen_bits) if queen_bits else None
    return (board.turn, board.king(chess.WHITE), queen, board.king(chess.BLACK))


def position(key):
    side, wk, wq, bk = key
    board = chess.Board.empty()
    board.turn = side
    board.set_piece_at(wk, KING)
    board.set_piece_at(bk, BLACK)
    if wq is not None:
        board.set_piece_at(wq, QUEEN)
    return board


def write_json(handle, row):
    handle.write(json.dumps(row, separators=(",", ":")) + "\n")


class Survey:
    def __init__(self):
        self.white_nodes = {}
        self.positions = []
        self.memories = []
        self.children = []
        self.edges = []
        self.mate = []
        self.live = []
        self.first = []
        self.todo = []
        self.issue_nodes = defaultdict(set)
        self.issues = []
        self.white_choices = 0
        self.black_replies = 0
        self.rule_counts = Counter()

    def new(self, key, memory, parent, live=True, mate=False):
        index = len(self.positions)
        self.positions.append(key)
        self.memories.append(memory)
        self.children.append([])
        self.edges.append([])
        self.mate.append(mate)
        self.live.append(live)
        self.first.append(parent)
        return index

    def white(self, key, memory, parent=None):
        state = (key, memory)
        if state not in self.white_nodes:
            self.white_nodes[state] = self.new(key, memory, parent)
            self.todo.append(self.white_nodes[state])
        return self.white_nodes[state]

    def attach(self, parent, child, move, rule=None):
        self.children[parent].append(child)
        self.edges[parent].append((move, rule))

    def issue(self, node, kind, rule, detail, quotation=None, line=()):
        self.issue_nodes[kind].add(node)
        self.issues.append({
            "node": node, "kind": kind, "rule": rule, "detail": detail,
            "quotation": quotation, "line": line,
        })

    def expand(self, node, stream):
        board = position(self.positions[node])
        memory = self.memories[node]
        selection = choose(board, memory)
        candidates = []
        for kind, rule, detail, quotation in local_audit(board, memory, selection):
            self.issue(node, kind, rule, detail, quotation)
        if not selection.candidates:
            self.issue(node, "no_candidate", selection.rule_id, "No move was supplied")
        for candidate in selection.candidates:
            rule = candidate.rule_id
            uci = candidate.move.uci()
            self.white_choices += 1
            self.rule_counts[rule] += 1
            if candidate.move not in board.legal_moves:
                self.issue(node, "illegal_candidate", rule, "Candidate is illegal", line=(uci,))
                sink = self.new(("illegal", node, uci), None, (node, uci, rule), live=False)
                self.attach(node, sink, uci, rule)
                candidates.append({"move": uci, "rule": rule, "illegal": True, "replies": []})
                continue
            after = board.copy(stack=False)
            after.push(candidate.move)
            replies = list(after.legal_moves)
            mate = after.is_checkmate()
            black = self.new(board_key(after), None, (node, uci, rule), live=bool(replies), mate=mate)
            self.attach(node, black, uci, rule)
            if not replies and not mate:
                self.issue(node, "stalemate", rule, "Black has no move and is not in check", line=(uci,))
            for kind, detail, quotation in after_reply_audit(board, memory, candidate, after, None, None):
                self.issue(node, kind, rule, detail, quotation, (uci,))
            reply_rows = []
            for reply in replies:
                self.black_replies += 1
                reply_uci = reply.uci()
                successor = after.copy(stack=False)
                successor.push(reply)
                key = board_key(successor)
                if key[2] is None:
                    self.issue(node, "queen_capture", rule, "Black captured the queen", line=(uci, reply_uci))
                    successor_memory = None
                    child = self.new(key, None, (black, reply_uci, None), live=False)
                else:
                    successor_memory = advance(after, candidate, reply, successor)
                    child = self.white(key, successor_memory, (black, reply_uci, None))
                for kind, detail, quotation in after_reply_audit(board, memory, candidate, after, successor, successor_memory):
                    self.issue(node, kind, rule, detail, quotation, (uci, reply_uci))
                self.attach(black, child, reply_uci)
                reply_rows.append([reply_uci, child if key[2] is not None else None])
            candidates.append({"move": uci, "rule": rule, "black": black,
                               "terminal": "mate" if mate else "stalemate" if not replies else None,
                               "replies": reply_rows})
        write_json(stream, {"node": node, "board": self.positions[node],
                            "fen": board.fen(), "memory": asdict(memory), "phase": selection.phase,
                            "candidates": candidates})

    def prefix(self, node):
        line = []
        while (previous := self.first[node]) is not None:
            node, move, rule = previous
            line.append((move, rule))
        return position(self.positions[node]).fen(), list(reversed(line))

    def longest(self, root, lengths):
        node = root
        path = []
        while self.children[node]:
            choice = max(range(len(self.children[node])), key=lambda i: lengths[self.children[node][i]])
            path.append(self.edges[node][choice])
            node = self.children[node][choice]
        return path


def write_pgn(path, start_fen, line):
    board = chess.Board(start_fen)
    game = chess.pgn.Game()
    game.setup(board)
    game.headers["Result"] = "1-0"
    node = game
    for uci, label in line:
        move = chess.Move.from_uci(uci)
        assert move in board.legal_moves
        board.push(move)
        node = node.add_variation(move)
        if label:
            node.comment = f"Rule {label}"
    assert board.is_checkmate()
    with path.open("x", encoding="utf-8") as handle:
        handle.write(str(game) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    limits = parser.add_mutually_exclusive_group()
    limits.add_argument("--limit", type=int)
    limits.add_argument("--fen", action="append")
    args = parser.parse_args()
    args.output.mkdir(exist_ok=False)
    survey = Survey()
    root_squares = bytearray()
    roots = []
    if args.fen:
        supplied = [chess.Board(fen) for fen in args.fen]
        assert all(board.is_valid() and board.turn and board.halfmove_clock == 0
                   and len(board.piece_map()) == 3 and board_key(board)[2] is not None
                   for board in supplied), "Expected legal KQK starts"
        domain = [board_key(board)[1:] for board in supplied]
        assert len(set(domain)) == len(domain), "Duplicate supplied FEN"
    else:
        domain = placements()
    for wk, wq, bk in domain:
        if args.limit is not None and len(roots) >= args.limit:
            break
        root_squares.extend((wk, wq, bk))
        roots.append(survey.white((True, wk, wq, bk), MethodState.initial()))
    with (args.output / "independent-graph.jsonl").open("x", encoding="utf-8") as stream:
        for offset, node in enumerate(survey.todo):
            survey.expand(node, stream)
            if offset and offset % 10000 == 0:
                print(f"Expanded {offset} White nodes of {len(survey.todo)} discovered")
    result = analyze(survey.children, survey.positions, [key[0] is True for key in survey.positions],
                     survey.mate, survey.live)
    affected = {kind: backwards(result.parents, seeds) for kind, seeds in survey.issue_nodes.items()}
    successful = 0
    total_length = 0
    longest_root = None
    with (args.output / "per-root.jsonl").open("x", encoding="utf-8") as stream:
        for root in roots:
            success = result.success(root)
            length = result.lengths[root] if success else None
            if success:
                successful += 1
                total_length += length
                if longest_root is None or length > result.lengths[longest_root]:
                    longest_root = root
            write_json(stream, {
                "node": root, "squares": survey.positions[root][1:],
                "all_branches_mate": success, "longest_white_moves": length,
                "possible_threefold": root in result.repeats,
                "maximum_ply_at_live_state": result.clock_distance[root],
                "issues": sorted(kind for kind, nodes in affected.items() if root in nodes),
            })
    if longest_root is not None:
        write_pgn(args.output / "longest-success.pgn", position(survey.positions[longest_root]).fen(),
                  survey.longest(longest_root, result.lengths))
    with (args.output / "findings.jsonl").open("x", encoding="utf-8") as stream:
        for finding in survey.issues:
            node = finding["node"]
            start, line = survey.prefix(node)
            write_json(stream, {
                **finding, "root_fen": start, "prefix": line,
                "fen": position(survey.positions[node]).fen(),
                "memory": asdict(survey.memories[node]),
            })
    repeated = sum(root in result.repeats for root in roots)
    fifty = sum(result.clock_distance[root] is not None and result.clock_distance[root] >= 100 for root in roots)
    complete = args.limit is None and not args.fen
    longest = None if longest_root is None else result.lengths[longest_root]
    report = {
        "full_domain": complete, "starts": len(roots),
        "root_square_bytes_sha256": hashlib.sha256(root_squares).hexdigest(),
        "all_branches_mate": successful,
        "successful_cohort_longest": longest, "successful_cohort_exact_sum": total_length,
        "all_start_max": longest if complete and successful == len(roots) else None,
        "all_start_mean": total_length / len(roots) if complete and successful == len(roots) else None,
        "possible_threefold_roots": repeated, "possible_fifty_move_roots_in_acyclic_play": fifty,
        "reaches_cycle_roots": sum(root in result.reaches_cycle for root in roots),
        "repetition_witness_nodes": result.repetition_witness,
        "eligible_board_repetition_groups": result.repetition_eligible_boards,
        "maximum_ply_at_any_live_state_for_acyclic_roots": max(
            (result.clock_distance[root] for root in roots if result.clock_distance[root] is not None), default=None),
        "white_nodes": len(survey.white_nodes), "turn_by_turn_nodes": len(survey.positions),
        "white_choices": survey.white_choices, "black_replies": survey.black_replies,
        "rule_candidate_counts": dict(survey.rule_counts),
        "local_issues": dict(Counter(finding["kind"] for finding in survey.issues)),
        "roots_affected_by_issue": {kind: sum(root in nodes for root in roots) for kind, nodes in affected.items()},
    }
    with (args.output / "summary.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
