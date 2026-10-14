"""Check queen quarter-board phase one, C2--C4, without C1 or phase zero.

C2/C3 use every legal queen move. C4 retains the written orthogonal dogleg,
with an unattacked first destination. Exclude stalemate before rule priority.
This standalone research model changes no playing-method implementation.
"""

import argparse
from collections import Counter, defaultdict, deque
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

import chess

ROOT = Path(__file__).resolve().parents[2]
INPUTS = (
    'tools/checks/kqk_quarter_connection_check.py',
    'docs/methods/krk-quarter-board-method.md',
    'src/krk/quarter.rs', 'src/kqk/position.rs',
)


def board_at(king, queen, black, turn=chess.WHITE):
    board = chess.Board(None)
    for square, piece, color in ((king, chess.KING, chess.WHITE),
                                  (queen, chess.QUEEN, chess.WHITE),
                                  (black, chess.KING, chess.BLACK)):
        board.set_piece_at(square, chess.Piece(piece, color))
    board.turn = turn
    return board


def connected(king, queen):
    return chess.square_distance(king, queen) == 1


def cage(king, queen, black):
    """Rook quarter-board rectangle, including the queen's boundary lines.

    This is not the cage-knight method's strict interior or size threshold.
    The queen must be guarded, and our king outside the inclusive rectangle.
    """
    if not connected(king, queen):
        return False
    qx, qy, bx, by = queen % 8, queen // 8, black % 8, black // 8
    if qx == bx or qy == by:
        return False
    left, right = (0, qx) if bx < qx else (qx, 7)
    bottom, top = (0, qy) if by < qy else (qy, 7)
    return not (left <= king % 8 <= right and bottom <= king // 8 <= top)


@lru_cache(None)
def outcome(king, queen, black):
    board = board_at(king, queen, black, chess.BLACK)
    replies = tuple(board.legal_moves)
    result = ('capture' if any(m.to_square == queen for m in replies) else
              'continue' if replies else 'mate' if board.is_check() else 'stalemate')
    return result, tuple(m.to_square for m in replies)


def policy(king, queen, black, literal_c4_condition=False):
    board = board_at(king, queen, black)
    legal = [m for m in board.legal_moves if m.from_square == queen]
    raw_guarded = [m for m in legal if connected(king, m.to_square)]
    guarded = [m for m in raw_guarded
               if outcome(king, m.to_square, black)[0] != 'stalemate']
    cages = [m for m in guarded if cage(king, m.to_square, black)]
    if cages:
        return 'C2', cages, len(raw_guarded), len(guarded)
    if guarded:
        return 'C3', guarded, len(raw_guarded), len(guarded)
    if literal_c4_condition and raw_guarded:
        return 'C4', [], len(raw_guarded), len(guarded)
    preparations = []
    for move in legal:
        via = move.to_square
        if (chess.square_distance(via, black) <= 1
                or outcome(king, via, black)[0] == 'stalemate'):
            continue
        # These are geometric/legal route witnesses before Black's reply.
        # The second move is not promised or played without rechecking C2/C3.
        second = board_at(king, via, black)
        for target_move in second.legal_moves:
            target = target_move.to_square
            if target_move.from_square != via or not connected(king, target):
                continue
            if ((via % 8 == queen % 8 and target // 8 == via // 8 and target % 8 != via % 8)
                    or (via // 8 == queen // 8 and target % 8 == via % 8 and target // 8 != via // 8)):
                preparations.append(move)
                break
    return 'C4', preparations, len(raw_guarded), len(guarded)


def transitions(position, rule, moves):
    king, queen, black = position
    edges = []
    for move in moves:
        result, replies = outcome(king, move.to_square, black)
        if result in ('capture', 'stalemate'):
            edges.append((move.uci(), '-', result))
        elif result == 'mate':
            edges.append((move.uci(), '-', None))
        else:
            for reply in replies:
                child = (king, move.to_square, reply)
                if rule == 'C2':
                    assert cage(*child), ('C2 cage lost after Black reply', position, move, reply)
                edges.append((move.uci(), chess.square_name(black) + chess.square_name(reply),
                              None if connected(king, move.to_square) else child))
    return edges or [('-', '-', 'gap')]


def solve(nodes):
    """Universal termination, retaining every White choice and every Black reply."""
    parents, remaining, values, worst = defaultdict(list), {}, {}, defaultdict(int)
    ready = deque()
    for position, (_, edges) in nodes.items():
        children = {child for _, _, child in edges if child is not None}
        remaining[position] = len(children)
        for child in children:
            if isinstance(child, tuple):
                assert child in nodes, child
                parents[child].append(position)
        if not children:
            values[position] = 1
            ready.append(position)
    while ready:
        child = ready.popleft()
        for parent in parents[child]:
            worst[parent] = max(worst[parent], values[child])
            remaining[parent] -= 1
            if remaining[parent] == 0:
                values[parent] = worst[parent] + 1
                ready.append(parent)
    return values


def witness(nodes, values, start):
    seen, line, current = {}, [], start
    while current is not None:
        if current in seen:
            return {'line': line, 'cycle_returns_to_step': seen[current]}
        seen[current] = len(line)
        rule, edges = nodes[current]
        if current in values:
            edge = max(edges, key=lambda e: values.get(e[2], 0))
        else:
            edge = next(e for e in edges if e[2] is not None and e[2] not in values)
        move, reply, child = edge
        line.append({'fen': board_at(*current).fen(), 'rule': rule,
                     'queen_move': move, 'black_reply': reply})
        if isinstance(child, str):
            return {'line': line, 'failure': child}
        current = child
    return {'line': line, 'result': 'connected or checkmate'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-quarter-connection.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for relative in INPUTS:
        retained = subprocess.check_output(['git', 'show', f'{commit}:{relative}'], cwd=ROOT)
        actual = (ROOT / relative).read_bytes().replace(b'\r\n', b'\n')
        assert retained.replace(b'\r\n', b'\n') == actual, relative
        hashes[relative] = hashlib.sha256(actual).hexdigest()
    nodes, literal_gaps, rule_counts, examples = {}, set(), Counter(), {}
    starts = skipped = raw_guarded_but_all_stalemate = 0
    choices, replies, terminal_mates = Counter(), Counter(), Counter()
    for king in chess.SQUARES:
        for queen in chess.SQUARES:
            if king == queen:
                continue
            for black in chess.SQUARES:
                if black in (king, queen) or chess.square_distance(king, black) <= 1:
                    continue
                board = board_at(king, queen, black)
                if not board.is_valid():
                    continue
                starts += 1
                if connected(king, queen):
                    skipped += 1
                    continue
                position = king, queen, black
                rule, moves, raw, filtered = policy(*position)
                raw_guarded_but_all_stalemate += bool(raw and not filtered)
                if raw and not filtered:
                    literal_gaps.add(position)
                edges = transitions(position, rule, moves)
                nodes[position] = rule, edges
                rule_counts[rule] += 1
                choices[rule] += len(moves)
                replies[rule] += sum(reply != '-' for _, reply, _ in edges)
                terminal_mates[rule] += sum(outcome(king, m.to_square, black)[0] == 'mate'
                                            for m in moves)
                examples.setdefault(rule, {'fen': board.fen(),
                                           'queen_moves': [m.uci() for m in moves]})
        if king % 8 == 7:
            print(f'Enumerated kings through {chess.square_name(king)}: {starts} legal starts', flush=True)
    assert starts == 144508
    values = solve(nodes)
    failed = [p for p in nodes if p not in values]
    maximum = max(values.values(), default=0)
    literal_nodes = {p: ('C4', [('-', '-', 'gap')]) if p in literal_gaps else row
                     for p, row in nodes.items()}
    literal_values = solve(literal_nodes)
    literal_failed = [p for p in literal_nodes if p not in literal_values]
    c4_next_rules = Counter()
    for rule, edges in nodes.values():
        if rule == 'C4':
            for _, _, child in edges:
                c4_next_rules[nodes[child][0] if isinstance(child, tuple) else
                              child if isinstance(child, str) else 'connected or mate'] += 1
    result = {
        'scope': 'Phase one only: connected king and queen or checkmate; later phases untested.',
        'code_and_checker_commit': commit,
        'checker_and_input_sha256_lf': hashes,
        'python_chess_version': chess.__version__,
        'phase_zero': False, 'C1': False, 'global_stalemate_candidate_exclusion': True,
        'C2_C3_movement': 'full queen movement, including diagonals',
        'C4_movement': 'file then rank or rank then file; first square unattacked',
        'C4_entry': 'no legal nonstalemating direct queen connection',
        'legal_starts': starts, 'already_connected_skipping_phase': skipped,
        'unconnected_starts': len(nodes), 'selected_rule_counts': dict(rule_counts),
        'permitted_white_choices': dict(choices), 'legal_black_reply_edges': dict(replies),
        'immediate_checkmating_choices': dict(terminal_mates),
        'raw_guarded_available_but_all_stalemating': raw_guarded_but_all_stalemate,
        'universally_successful_unconnected_starts': len(values),
        'unresolved_or_failed_unconnected_starts': len(failed),
        'maximum_white_moves_successful_starts': maximum,
        'white_move_bound_distribution': dict(sorted(Counter(values.values()).items())),
        'failure_edges': dict(Counter(child for _, edges in nodes.values()
                                     for _, _, child in edges if isinstance(child, str))),
        'C4_next_rule_reply_edges': dict(c4_next_rules), 'rule_examples': examples,
        'literal_C4_entry_condition_variant': {
            'entry': 'no legal direct queen connection, even one producing stalemate',
            'immediate_move_gaps': len(literal_gaps),
            'universally_successful_unconnected_starts': len(literal_values),
            'unresolved_or_failed_unconnected_starts': len(literal_failed),
            'failure_example': witness(literal_nodes, literal_values, literal_failed[0])
                               if literal_failed else None,
        },
        'longest_or_failure_example': witness(nodes, values, failed[0] if failed else
                                              next(p for p in nodes if values[p] == maximum)),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
