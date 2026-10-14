"""Test the queen-first two-line proposal, including a blanket R3 prohibition.

Queen one-line moves may be unguarded if unattacked. Prefer the new final cage.
Compare forbidding R3 throughout with retaining it only when no queen advance
is available. Other guarded R1 shrinks and the R3--R2 manoeuvre remain explicit.
This checks reaching a usable one-line cage, not the complete mating method.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

import chess

from kqk_quarter_connection_check import board_at, cage, connected, outcome, solve
from kqk_quarter_final_cage_check import dimensions, size, resulting

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ('tools/checks/kqk_quarter_two_line_check.py',
          'tools/checks/kqk_quarter_connection_check.py',
          'tools/checks/kqk_quarter_final_cage_check.py',
          'docs/methods/krk-quarter-board-method.md',
          'docs/methods/kqk-cage-knight-method.md')


def geometry(king, queen, black):
    """Inclusive quarter-board rectangle, with protection checked separately."""
    if queen % 8 == black % 8 or queen // 8 == black // 8:
        return False
    left, right = (0, queen % 8) if black % 8 < queen % 8 else (queen % 8, 7)
    bottom, top = (0, queen // 8) if black // 8 < queen // 8 else (queen // 8, 7)
    return not (left <= king % 8 <= right and bottom <= king // 8 <= top)


def interior(queen, black):
    width, height = dimensions(queen, black)
    return width * height


def policy(state, forbid_r3):
    king, queen, black, restore = state
    p = king, queen, black
    legal = [m for m in board_at(*p).legal_moves
             if outcome(*resulting(p, m))[0] != 'stalemate']
    targets = (queen + (8 if black // 8 > queen // 8 else -8),
               queen + (1 if black % 8 > queen % 8 else -1))
    if restore:
        return 'R2', [m for m in legal if m.from_square == queen
                      and cage(king, m.to_square, black) and interior(m.to_square, black) > 2]
    queens = [m for m in legal if m.from_square == queen
              and geometry(king, m.to_square, black)
              and (chess.square_distance(m.to_square, black) > 1 or connected(king, m.to_square))
              and (queen % 8 - black % 8) * (m.to_square % 8 - black % 8) > 0
              and (queen // 8 - black // 8) * (m.to_square // 8 - black // 8) > 0
              and interior(m.to_square, black) > 2]
    lines = [m for m in queens if min(dimensions(m.to_square, black)) == 1]
    final = [m for m in lines if interior(m.to_square, black) == 3]
    if final:
        return 'Final', final
    if lines:
        return 'OneLine', lines
    shrinks = [m for m in queens if connected(king, m.to_square)
               and size(m.to_square, black) < size(queen, black)]
    if shrinks:
        minimum = min(size(m.to_square, black) for m in shrinks)
        return 'R1', [m for m in shrinks if size(m.to_square, black) == minimum]
    if not forbid_r3:
        arrivals = [m for m in legal if m.from_square == king and m.to_square in targets]
        if arrivals:
            return 'R3', arrivals
    return 'R5', [m for m in legal if m.from_square == king and connected(m.to_square, queen)
                  and (not forbid_r3 or m.to_square not in targets)
                  and (m.to_square % 8 == king % 8 or m.to_square // 8 == king // 8)]


def initial_states():
    for king in chess.SQUARES:
        for queen in chess.SQUARES:
            if not connected(king, queen):
                continue
            for black in chess.SQUARES:
                if (black in (king, queen) or chess.square_distance(king, black) <= 1
                        or not cage(king, queen, black) or min(dimensions(queen, black)) != 2):
                    continue
                if board_at(king, queen, black).is_valid():
                    yield king, queen, black, False


def build(roots, forbid_r3):
    nodes, todo = {}, list(roots)
    while todo:
        state = todo.pop()
        if state in nodes:
            continue
        king, queen, black, _ = state
        rule, moves = policy(state, forbid_r3)
        edges = []
        for move in moves:
            nk, nq, _ = resulting((king, queen, black), move)
            result, replies = outcome(nk, nq, black)
            if result in ('capture', 'stalemate'):
                edges.append((move.uci(), '-', result))
            elif result == 'mate':
                edges.append((move.uci(), '-', None))
            else:
                for reply in replies:
                    if rule == 'R3':
                        child = nk, nq, reply, True
                    else:
                        assert geometry(nk, nq, reply)
                        assert interior(nq, reply) > 2 and min(dimensions(nq, reply)) <= 2
                        child = None if min(dimensions(nq, reply)) == 1 else (nk, nq, reply, False)
                    edges.append((move.uci(), chess.square_name(black) + chess.square_name(reply), child))
                    if child is not None:
                        todo.append(child)
        nodes[state] = rule, edges or [('-', '-', 'gap')]
    return nodes


def examples():
    board = board_at(chess.E5, chess.E6, chess.F8)
    start = board.fen()
    board.push_san('Kf6')
    assert board.is_stalemate()
    board = board_at(chess.E5, chess.E6, chess.F8)
    for san in ('Qd7', 'Kg8', 'Qe7'):
        board.push_san(san)
    assert interior(chess.E7, chess.G8) == 3
    board.turn = chess.WHITE
    assert board.is_valid()
    cycle = [(chess.C3, chess.C4, chess.B7, False),
             (chess.D3, chess.C4, chess.B6, False)]
    for state, white, reply, child in ((cycle[0], 'c3d3', 'b7b6', cycle[1]),
                                      (cycle[1], 'd3c3', 'b6b7', cycle[0])):
        rule, moves = policy(state, True)
        assert rule == 'R5' and chess.Move.from_uci(white) in moves
        b = board_at(*state[:3])
        for uci in (white, reply):
            m = chess.Move.from_uci(uci)
            assert m in b.legal_moves
            b.push(m)
        assert (b.king(True), next(iter(b.pieces(chess.QUEEN, True))), b.king(False), False) == child
    return {
        'daniel': {'fen': start, 'king_step_Kf6': 'stalemate',
                   'queen_line': '1. Qd7 Kg8 2. Qe7', 'result': 'new final cage'},
        'blanket_ban_repetition': {
            'fen': board_at(*cycle[0][:3]).fen(),
            'line': '1. Kd3 Kb6 2. Kc3 Kb7', 'result': 'returns to the starting position',
            'R3_if_retained': [m.uci() for m in policy(cycle[0], False)[1]],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-quarter-two-line.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for relative in INPUTS:
        data = (ROOT / relative).read_bytes().replace(b'\r\n', b'\n')
        retained = subprocess.check_output(['git', 'show', f'{commit}:{relative}'], cwd=ROOT)
        assert data == retained.replace(b'\r\n', b'\n'), relative
        hashes[relative] = hashlib.sha256(data).hexdigest()
    roots = list(initial_states())
    assert len(roots) == 1352
    variants = {}
    for name, forbid_r3 in [('blanket_R3_ban', True), ('queen_first_R3_if_needed', False)]:
        nodes = build(roots, forbid_r3)
        values = solve(nodes)
        success = [p for p in roots if p in values]
        variants[name] = {
            'states': len(nodes), 'roots': len(roots), 'universally_successful_roots': len(success),
            'unresolved_or_failed_roots': len(roots) - len(success),
            'maximum_white_moves_successful_roots': max((values[p] for p in success), default=0),
            'rule_state_counts': dict(Counter(rule for rule, _ in nodes.values())),
            'failure_edges': dict(Counter(child for _, edges in nodes.values()
                                          for _, _, child in edges if isinstance(child, str))),
        }
    result = {
        'scope': 'Guarded two-line cages through a usable one-line cage or mate; not a complete method.',
        'code_and_checker_commit': commit, 'checker_and_input_sha256_lf': hashes,
        'python_chess_version': chess.__version__, 'global_stalemate_filter': True,
        'minimum_interior_size': 3, 'prefer_direct_final': True,
        'unguarded_queen_permitted_when_creating_one_line_if_unattacked': True,
        'ordinary_guarded_R1_retained': True, 'R4': False,
        'variants': variants, 'examples': examples(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
