"""Coordinator cross-check of Gemini's frozen instruction-only selector. No project move logic."""
from collections import defaultdict, deque
from pathlib import Path
import argparse
import json
import time

import chess
import selector as method


def board_of(squares, turn):
    board = chess.Board(None)
    for square, piece in zip(squares, (chess.Piece(chess.KING, chess.WHITE),
                                     chess.Piece(chess.QUEEN, chess.WHITE),
                                     chess.Piece(chess.KING, chess.BLACK))):
        board.set_piece_at(square, piece)
    board.turn = turn
    return board


def legal_starts(limit):
    count = 0
    for wk in chess.SQUARES:
        for queen in chess.SQUARES:
            if queen == wk:
                continue
            for bk in chess.SQUARES:
                if bk == wk or bk == queen or chess.square_distance(wk, bk) < 2:
                    continue
                pos = wk, queen, bk
                if board_of(pos, chess.WHITE).is_valid():
                    yield pos
                    count += 1
                    if count == limit:
                        return


def add(node, numbers, nodes, children, flags, white_moves):
    index = numbers.get(node)
    if index is None:
        index = len(nodes)
        numbers[node] = index
        nodes.append(node)
        children.append([])
        flags.append(set())
        white_moves.append([])
    return index


def audit_zero_star_candidates(board, memory, selection, flags):
    phase, start, _ = method.resolve_entry(board, memory)
    phase_rules = method.RULE_ORDER_BY_PHASE[phase]
    for rule in phase_rules[phase_rules.index(start):phase_rules.index(selection.rule)]:
        queen = method.get_queen_square(board)
        qf, qr = chess.square_file(queen), chess.square_rank(queen)
        if rule == "3.1" and board.king(chess.BLACK) in method.CORNERS:
            flags.add("zero-star:" + rule)
        if rule == "3.2" and qr in (0, 7) and method.is_queen_at_knight_distance(board):
            flags.add("zero-star:" + rule)
        if rule == "3.3" and qf in (0, 7) and method.is_queen_at_knight_distance(board):
            flags.add("zero-star:" + rule)
        if rule == "4.1":
            corners = method.get_target_cage_corners(board)
            if len(corners) == 1 and board.king(chess.WHITE) != method.SUPPORT_MATING_SQUARE[corners[0]]:
                flags.add("zero-star:" + rule)


def audit_exit(board, next_state, rule, knight_before_reply, flags):
    valid_cage = method.get_valid_quarter_cage_corners(board)
    target_cage = method.get_target_cage_corners(board)
    knight_after_reply = method.is_queen_at_knight_distance(board)
    left_phase_one = rule == "1.1" or (rule == "1.2" and valid_cage)
    left_phase_two = rule == "2.1" or (rule == "2.2" and knight_after_reply)
    left_phase_three = rule in ("3.1", "3.4") and next_state.mode == "rule" and next_state.target == "4.1"
    if left_phase_one and not valid_cage:
        flags.add("exit-state:" + rule)
    if left_phase_two and not (valid_cage and (knight_before_reply or knight_after_reply)):
        flags.add("exit-state:" + rule)
    if left_phase_three and not target_cage:
        flags.add("exit-state:" + rule)


def graph(limit, progress):
    numbers, nodes, children, flags, white_moves = {}, [], [], [], []
    roots = [add((True, pos, method.MethodState()), numbers, nodes, children, flags, white_moves)
             for pos in legal_starts(limit)]
    terminal_mates = set()
    for index, (white, pos, memory) in enumerate(nodes):
        board = board_of(pos, white)
        if white:
            try:
                result = method.select_moves(board, memory)
            except method.InstructionGapError as error:
                flags[index].add("gap:" + error.rule)
                continue
            options = result.candidates
            if not options:
                flags[index].add("gap:" + result.rule)
            if result.single_move_violation:
                flags[index].add("one-move:" + result.rule)
            if result.continuation_mismatches:
                flags[index].add("continuation:" + result.rule)
            audit_zero_star_candidates(board, memory, result, flags[index])
            for choice in options:
                move = choice.move
                if move not in board.legal_moves:
                    flags[index].add("illegal:" + choice.rule)
                    continue
                board.push(move)
                child_pos = (board.king(chess.WHITE), method.get_queen_square(board), board.king(chess.BLACK))
                next_memory = choice.rule, choice.next_state
                child = add((False, child_pos, next_memory), numbers, nodes, children, flags, white_moves)
                white_moves[index].append((move.uci(), choice.rule))
                children[index].append((child, move.uci()))
                board.pop()
        else:
            rule, next_state = memory
            terminal_rule = next_state.mode == "terminal"
            queen_at_knight_distance_before_reply = method.is_queen_at_knight_distance(board)
            replies = list(board.legal_moves)
            if not replies:
                if board.is_check():
                    terminal_mates.add(index)
                    if not terminal_rule:
                        flags[index].add("checkmate-under-continuation:" + rule)
                else:
                    flags[index].add("stalemate:" + rule)
            elif terminal_rule:
                flags[index].add("terminal-with-replies:" + rule)
            else:
                for reply in replies:
                    board.push(reply)
                    if board.queens & board.occupied_co[chess.WHITE]:
                        child_pos = (board.king(chess.WHITE), method.get_queen_square(board), board.king(chess.BLACK))
                        state = next_state
                        audit_exit(board, next_state, rule, queen_at_knight_distance_before_reply, flags[index])
                        child = add((True, child_pos, state), numbers, nodes, children, flags, white_moves)
                        children[index].append((child, reply.uci()))
                    else:
                        flags[index].add("queen-captured:" + rule)
                    board.pop()
        if index % 25000 == 0:
            progress.write_text(json.dumps({"states_processed": index + 1, "states_found": len(nodes)}) + "\n")
    return roots, nodes, children, flags, white_moves, terminal_mates


def solve(nodes, children, flags, terminal):
    parents = [[] for _ in nodes]
    outdegree = [len(c) for c in children]
    for parent, edges in enumerate(children):
        for child, _ in edges:
            parents[child].append(parent)
    pending = deque(i for i, degree in enumerate(outdegree) if degree == 0)
    lengths = [None] * len(nodes)
    ordered = []
    all_flags = [set(x) for x in flags]
    while pending:
        node = pending.popleft()
        ordered.append(node)
        if node in terminal:
            lengths[node] = 0
        else:
            values = [lengths[child] for child, _ in children[node]]
            if values and all(value is not None for value in values):
                if not any(flag.startswith(("illegal:", "queen-captured:", "gap:"))
                           for flag in flags[node]):
                    lengths[node] = max(values) + int(nodes[node][0])
        for parent in parents[node]:
            all_flags[parent].update(all_flags[node])
            outdegree[parent] -= 1
            if outdegree[parent] == 0:
                pending.append(parent)
    for node, degree in enumerate(outdegree):
        if degree:
            all_flags[node].add("can-reach-cycle")
    return lengths, all_flags, ordered[::-1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    directory = args.output
    directory.mkdir()
    t0 = time.monotonic()
    roots, nodes, children, flags, moves, terminal = graph(args.limit, directory / "progress.json")
    lengths, all_flags, order = solve(nodes, children, flags, terminal)
    per_board = defaultdict(set)
    for index, (white, pos, _) in enumerate(nodes):
        if white:
            per_board[pos].update(moves[index])
    with (directory / "per-start.tsv").open("w") as output:
        for root in roots:
            value = "-" if lengths[root] is None or lengths[root] > 50 else lengths[root]
            fen = board_of(nodes[root][1], chess.WHITE).fen()
            start_moves = " ".join(sorted({move for move, _ in moves[root]}))
            print(fen, value, start_moves, sep="\t", file=output)
    with (directory / "reached.tsv").open("w") as output:
        for pos, pairs in per_board.items():
            fen = board_of(pos, chess.WHITE).fen()
            print(fen, " ".join(f"{move}:{rule}" for move, rule in sorted(pairs)), sep="\t", file=output)
    failures, audit, examples = defaultdict(int), defaultdict(int), {}
    for root in roots:
        for key in all_flags[root]:
            audit[key] += 1
        value = lengths[root]
        if value is None:
            failures["failure_or_cycle"] += 1
        if value is not None and value > 50:
            failures["50-move"] += 1
    for index, local_flags in enumerate(flags):
        for key in local_flags:
            white, pos, memory = nodes[index]
            examples.setdefault(key, {"fen": board_of(pos, white).fen(), "memory": memory})
    summary = {
        "starts": len(roots), "states": len(nodes), "white_boards": len(per_board),
        "acyclic": len(order) == len(nodes), "terminal_mates": len(terminal),
        "pre_repetition_length_maximum": max((lengths[i] for i in roots if lengths[i] is not None), default=None),
        "pre_repetition_length_sum": sum(lengths[i] or 0 for i in roots),
        "failures_before_repetition_check": failures, "audit_flags_by_root": audit,
        "local_audit_examples": examples, "seconds": time.monotonic() - t0,
    }
    if summary["acyclic"]:
        from acyclic_board_history import repetition_groups
        adjacency = [[child for child, _ in row] for row in children]
        white_groups, black_groups = defaultdict(dict), defaultdict(dict)
        for i, (white, pos, _) in enumerate(nodes):
            (white_groups if white else black_groups)[pos][i] = adjacency[i]
        summary["same_board_repetition"] = {
            "white": repetition_groups(adjacency, white_groups, order),
            "black": repetition_groups(adjacency, black_groups, order),
        }
    (directory / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
