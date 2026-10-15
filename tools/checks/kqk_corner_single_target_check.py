"""Check a fixed knight-distance king target and fixed queen mate.

Bounded finishing research only. King choices minimize Chebyshev distance among
legal destinations outside the queen's rectangle. Compare every tied choice
with true shortest legal routes; retain a counterexample without the rectangle
condition. No production method, general stalemate filter or engine is used.
"""
import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, source_digest

SELF = 'tools/checks/kqk_corner_single_target_check.py'


def board_at(k, q, b):
    board = chess.Board(None)
    for s, p in ((k, chess.Piece(chess.KING, True)), (q, chess.Piece(chess.QUEEN, True)),
                 (b, chess.Piece(chess.KING, False))):
        board.set_piece_at(s, p)
    return board


def outside(k, q, corner):
    xs = range(q % 8 + 1) if corner % 8 == 0 else range(q % 8, 8)
    ys = range(q // 8 + 1) if corner // 8 == 0 else range(q // 8, 8)
    return not (k % 8 in xs and k // 8 in ys)


def shortest_values(children, terminals):
    parents, values = defaultdict(list), {s: 1 for s in terminals}
    for s, cs in children.items():
        for child in cs:
            parents[child].append(s)
    ready = deque(terminals)
    while ready:
        child = ready.popleft()
        for parent in parents[child]:
            if parent not in values:
                values[parent] = 1 + values[child]
                ready.append(parent)
    return values


def longest_values(children, terminals):
    parents, values = defaultdict(list), {s: 1 for s in terminals}
    remaining = {s: len(cs) for s, cs in children.items()}
    worst = Counter()
    for s, cs in children.items():
        for child in cs:
            parents[child].append(s)
    ready = deque(terminals)
    while ready:
        child = ready.popleft()
        for parent in parents[child]:
            remaining[parent] -= 1
            worst[parent] = max(worst[parent], values[child])
            if not remaining[parent]:
                values[parent] = 1 + worst[parent]
                ready.append(parent)
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-corner-single-target.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for p in (*SOURCE_FILES, SELF, 'tools/method_tools.py'):
        data = (ROOT / p).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{p}'], cwd=ROOT).replace(b'\r\n', b'\n')
        if p not in SOURCE_FILES:
            hashes[p] = hashlib.sha256(data).hexdigest()
    assert source_digest() == '97db85163ea3b397', 'Pinned to the retained half-board research baseline.'
    configurations = {}
    for corner in (chess.A1, chess.H1, chess.A8, chess.H8):
        x, y = corner % 8, corner // 8
        dx, dy = (1 if x == 0 else -1), (1 if y == 0 else -1)
        for rank in (True, False):
            q = chess.square(x + dx * (3 if rank else 1), y + dy * (1 if rank else 3))
            target = chess.square(x + dx * (1 if rank else 2), y + dy * (2 if rank else 1))
            other = chess.square(x + (dx if rank else 0), y + (0 if rank else dy))
            mate = chess.square(x + dx, y + dy)
            wall = chess.square(x + dx * (3 if rank else 0), y + dy * (0 if rank else 3))
            configurations[q] = corner, other, target, mate, wall
    states, walls, terminals = set(), set(), set()
    for q, (corner, other, target, mate, wall) in configurations.items():
        for b in (corner, other):
            for k in chess.SQUARES:
                if outside(k, q, corner):
                    states.add((k, q, b))
            walls.add((wall, q, b))
    full, greedy, equal_steps, farther_steps = {}, {}, 0, 0
    for state in states | walls:
        k, q, b = state
        corner, other, target, mate, _ = configurations[q]
        board = board_at(*state)
        assert board.is_valid()
        if k == target:
            move = chess.Move(q, mate)
            assert move in board.legal_moves
            board.push(move)
            assert board.is_checkmate()
            terminals.add(state)
            full[state], greedy[state] = set(), set()
            continue
        options = {}
        for move in board.legal_moves:
            if move.from_square != k or not outside(move.to_square, q, corner):
                continue
            after = board.copy(stack=False)
            after.push(move)
            replies = list(after.legal_moves)
            assert not after.is_check() and len(replies) == 1
            assert replies[0].to_square == (other if b == corner else corner)
            options[(move.to_square, q, replies[0].to_square)] = chess.square_distance(move.to_square, target)
        assert options
        minimum = min(options.values())
        full[state] = set(options)
        greedy[state] = {s for s, d in options.items() if d == minimum}
        if state in states:
            equal_steps += sum(minimum == chess.square_distance(k, target) for _ in greedy[state])
        else:
            farther_steps += sum(minimum > chess.square_distance(k, target) for _ in greedy[state])
    longest = longest_values(greedy, terminals)
    shortest = shortest_values(full, terminals)
    assert set(longest) == set(shortest) == states | walls
    example = board_at(chess.A1, chess.D7, chess.A8)
    for uci in ('a1b2', 'a8b8', 'b2b3', 'b8a8', 'b3b4', 'a8b8', 'b4b5', 'b8a8', 'b5b6', 'a8b8', 'd7b7'):
        move = chess.Move.from_uci(uci)
        assert move in example.legal_moves
        example.push(move)
    assert example.is_checkmate()
    bad = board_at(chess.D6, chess.D7, chess.A8)
    cycle = []
    for uci in ('d6c7', 'a8a7', 'c7c6', 'a7a6', 'c6c5', 'a6a5', 'c5c6', 'a5a6'):
        move = chess.Move.from_uci(uci)
        assert move in bad.legal_moves
        if bad.turn:
            minimum = min(chess.square_distance(m.to_square, chess.B6) for m in bad.legal_moves if m.from_square == bad.king(True))
            assert chess.square_distance(move.to_square, chess.B6) == minimum
        cycle.append(bad.san(move))
        bad.push(move)
    assert bad.board_fen() == board_at(chess.C6, chess.D7, chess.A6).board_fen()
    result = dict(code_and_checker_commit=commit, context_runtime_source_identity=source_digest(),
                  execution='Windows Python; python-chess, no production controller',
                  checker_and_dependency_sha256_lf=hashes, python_chess_version=chess.__version__,
                  ordinary_final_cage_states=len(states), wall_entry_states=len(walls),
                  all_tied_nearest_choices_mate=True,
                  maximum_finish_white_moves=max(longest[s] for s in states),
                  maximum_wall_entry_white_moves=max(longest[s] for s in walls),
                  greedy_not_shortest_states=sum(longest[s] > shortest[s] for s in states),
                  maximum_extra_king_moves=max(longest[s] - shortest[s] for s in states),
                  ordinary_equal_distance_choice_edges=equal_steps, wall_farther_choice_edges=farther_steps,
                  daniels_example=dict(fen=board_at(chess.A1,chess.D7,chess.A8).fen(),
                                       king_target='b6', mate='Qb7#', white_moves=longest[(chess.A1,chess.D7,chess.A8)]),
                  not_always_shortest_example=dict(fen=board_at(chess.H8,chess.D7,chess.A8).fen(),
                                                   greedy_max_white_moves=longest[(chess.H8,chess.D7,chess.A8)],
                                                   shortest_white_moves=shortest[(chess.H8,chess.D7,chess.A8)]),
                  without_rectangle_condition=dict(fen=board_at(chess.D6,chess.D7,chess.A8).fen(),
                                                   line=cycle, repeats_after_black_moves=[2,4]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
