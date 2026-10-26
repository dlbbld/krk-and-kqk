"""Check the external half-board corner procedure from every phase-zero start.

The model uses the written rectangle, table, priorities and continuations;
python-chess supplies legality. Pair every move and reply with the production
graph using separate memories. This is regression checking, not a blind review.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, artifact_identity, command
from acyclic_board_history import repetition_groups
from explicit_continuations_check import rule_bullets

DOCUMENT = 'docs/methods/kqk-half-board-method.md'
GAMES = 'docs/methods/examples/kqk-half-final-cage.pgn'


def wording():
    half = rule_bullets((ROOT / DOCUMENT).read_text(encoding='utf-8'))
    knight = rule_bullets((ROOT / 'docs/methods/kqk-knight-approach-method.md').read_text(encoding='utf-8'))
    assert half['ZB6'].replace('with ZB6.', 'with M1.') == knight['M1']
    assert half['ZB7'] == knight['M2']
    assert half['ZB1'] == half['ZB3']
    # ZB5 plays the same queen move without a condition.
    assert half['ZB5'] == ('Move the queen to a cage lock square for Black\'s starting corner, '
                           'creating the final cage - Then after any Black move, continue with ZB6.')
    words = (ROOT / DOCUMENT).read_text(encoding='utf-8').split('## How to play')[0]
    rows = set()
    for line in words.splitlines():
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if len(cells) == 4 and all(len(cell) == 2 and cell[0] in 'abcdefgh'
                                  and cell[1] in '12345678' for cell in cells):
            rows.add(tuple(map(chess.parse_square, cells)))
    expected = {(corner, lock, support, mating)
                for corner in (chess.A1, chess.H1, chess.A8, chess.H8)
                for lock, (support, mating) in squares(corner)[1].items()}
    assert rows == expected
    return dict(mating_rules_identical_to_knight_approach=True,
                initial_and_queen_step_rules_identical=True,
                king_step_rule_unconditional=True, finishing_table_rows=8)


def history(nodes, edges):
    ids = {node: i for i, node in enumerate(nodes)}
    children = [set() for _ in nodes]
    white, black = defaultdict(dict), defaultdict(dict)
    for parent, choices in edges.items():
        index = ids[parent]
        for move, replies in choices.items():
            targets = {ids[child] for _, child, _ in replies if child is not None}
            children[index].update(targets)
            after = chess.Board(nodes[parent][0] + ' w - - 0 1')
            after.push_uci(move)
            black[after.board_fen()].setdefault(index, set()).update(targets)
        white[nodes[parent][0]][index] = children[index]
    order = [ids[node] for node in sorted(nodes, key=lambda i: -nodes[i][1])]
    result = {turn: repetition_groups(children, groups, order)
              for turn, groups in (('white', white), ('black', black))}
    assert all(row['groups_with_a_third_visit_on_one_path'] == 0 for row in result.values())
    return result


def squares(corner):
    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    df, dr = (1 if cf == 0 else -1), (1 if cr == 0 else -1)
    at = lambda x, y: chess.square(cf + df*x, cr + dr*y)
    return at(2, 2), {at(3, 1): (at(1, 2), at(1, 1)),
                      at(1, 3): (at(2, 1), at(1, 1))}


def outside(square, queen, corner):
    qf, qr = chess.square_file(queen), chess.square_rank(queen)
    cf, cr = chess.square_file(corner), chess.square_rank(corner)
    return not (min(cf, qf) <= chess.square_file(square) <= max(cf, qf)
                and min(cr, qr) <= chess.square_rank(square) <= max(cr, qr))


def final(board, corner):
    king, black = board.king(chess.WHITE), board.king(chess.BLACK)
    queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
    return (queen in squares(corner)[1] and outside(king, queen, corner)
            and not outside(black, queen, corner)
            and chess.square_file(black) != chess.square_file(queen)
            and chess.square_rank(black) != chess.square_rank(queen))


def entry(board):
    king, black = board.king(chess.WHITE), board.king(chess.BLACK)
    queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
    opposition = ((chess.square_file(king) == chess.square_file(black)
                   or chess.square_rank(king) == chess.square_rank(black))
                  and chess.square_distance(king, black) == 2)
    knight = sorted((abs(chess.square_file(queen)-chess.square_file(black)),
                     abs(chess.square_rank(queen)-chess.square_rank(black)))) == [1, 2]
    return black in (chess.A1, chess.H1, chess.A8, chess.H8) and (opposition or knight)


def candidates(board, stage, corner):
    king, black = board.king(chess.WHITE), board.king(chess.BLACK)
    queen = next(iter(board.pieces(chess.QUEEN, chess.WHITE)))
    diagonal, table = squares(corner)
    legal = list(board.legal_moves)
    if stage == 'start':
        opposition = ((chess.square_file(king) == chess.square_file(black)
                       or chess.square_rank(king) == chess.square_rank(black))
                      and chess.square_distance(king, black) == 2)
        if opposition:
            mates = []
            for move in legal:
                after = board.copy(); after.push(move)
                if after.is_checkmate():
                    mates.append((move, 'ZA1', 'done'))
            return mates
    if stage in ('start', 'prepare', 'king-step'):
        choices = []
        for lock in table:
            move = chess.Move(queen, lock)
            if move in legal:
                after = board.copy(); after.push(move)
                if final(after, corner):
                    assert not after.is_check(), 'The cage-lock move must establish a quiet final cage'
                    rule = {'start': 'ZB1', 'prepare': 'ZB3', 'king-step': 'ZB5'}[stage]
                    choices.append((move, rule, 'mate'))
        if stage == 'king-step':
            # ZB5 has no condition: its move must exist.
            assert len(choices) == 1, (board.fen(), choices)
        if choices:
            return choices
        if stage == 'start':
            move = chess.Move(queen, diagonal)
            assert move in legal
            return [(move, 'ZB2', 'prepare')]
        choices = []
        for move in legal:
            if move.from_square != king:
                continue
            to = move.to_square
            along_file = (chess.square_file(to) == chess.square_file(king)
                          and abs(chess.square_rank(to)-chess.square_rank(queen))
                          < abs(chess.square_rank(king)-chess.square_rank(queen)))
            along_rank = (chess.square_rank(to) == chess.square_rank(king)
                          and abs(chess.square_file(to)-chess.square_file(queen))
                          < abs(chess.square_file(king)-chess.square_file(queen)))
            if along_file or along_rank:
                choices.append((move, 'ZB4', 'king-step'))
        assert len(choices) == 1, (board.fen(), choices)
        return choices
    assert stage == 'mate' and final(board, corner)
    support, mating = table[queen]
    if king == support:
        return [(chess.Move(queen, mating), 'ZB7', 'done')]
    choices = [m for m in legal if m.from_square == king and outside(m.to_square, queen, corner)]
    distance = min(chess.square_distance(m.to_square, support) for m in choices)
    return [(m, 'ZB6', 'mate') for m in choices if chess.square_distance(m.to_square, support) == distance]


def check():
    source, binary = artifact_identity('queen-half')
    nodes, edges, roots = {}, defaultdict(lambda: defaultdict(list)), {}
    all_roots = all_root_sum = all_root_maximum = 0
    include = False
    with subprocess.Popen(command('queen-half', 'graph'), stdout=subprocess.PIPE, text=True) as process:
        assert process.stdout.readline().strip() == 'source\t' + source
        assert process.stdout.readline().strip() == 'method\tKQK half-board'
        for line in process.stdout:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                index = int(f[1]); board = chess.Board(f[5])
                all_roots += int(f[2])
                if f[2] == '1':
                    assert f[3] == '0' and f[4] != '-'
                    all_root_sum += int(f[4])
                    all_root_maximum = max(all_root_maximum, int(f[4]))
                include = any(tag in f[6] for tag in ('phase: Start', 'PrepareCorner',
                                                      'AfterKingStep', 'Finish'))
                if include:
                    assert f[3] == '0' and f[4] != '-'
                    nodes[index] = (board.board_fen(), int(f[4]))
                    if f[2] == '1':
                        assert entry(board)
                        roots[index] = board.king(chess.BLACK)
            elif include:
                assert f[0] == 'edge'
                edges[int(f[1])][f[3]].append((f[4], None if f[5] == '-' else int(f[5]), f[6].split()[0]))
        assert process.wait() == 0
    assert all_roots == 144508 and len(roots) == 832
    stack = [(node, 'start', corner) for node, corner in roots.items()]
    seen, matched, counts = set(), set(), Counter()
    while stack:
        node, stage, corner = key = stack.pop()
        if key in seen:
            continue
        seen.add(key); matched.add(node)
        board = chess.Board(nodes[node][0] + ' w - - 0 1')
        expected = {m.uci(): (m, rule, nxt) for m, rule, nxt in candidates(board, stage, corner)}
        assert expected and expected.keys() == edges[node].keys(), (board.fen(), stage, expected, edges[node])
        for white, (move, rule, nxt) in expected.items():
            actual = edges[node][white]
            assert {label for _, _, label in actual} == {rule}
            counts[rule] += 1
            after = board.copy(); after.push(move)
            replies = list(after.legal_moves)
            if not replies:
                assert rule in ('ZA1', 'ZB7') and nxt == 'done' and after.is_checkmate()
                assert [(b, child) for b, child, _ in actual] == [('-', None)]
                continue
            assert nxt != 'done'
            assert len(actual) == len(replies) and {b for b, _, _ in actual} == {m.uci() for m in replies}
            for black, child, _ in actual:
                assert child in nodes
                reply = chess.Move.from_uci(black)
                assert not after.is_capture(reply)
                successor = after.copy(); successor.push(reply)
                assert successor.board_fen() == nodes[child][0]
                if rule in ('ZB1', 'ZB3', 'ZB5'):
                    assert final(successor, corner)
                assert nodes[child][1] < nodes[node][1]
                stack.append((child, nxt, corner))
    assert matched == nodes.keys()
    return dict(source=source, binary_sha256=binary, roots=len(roots),
                all_legal_starts=all_roots, all_start_maximum=all_root_maximum,
                all_start_sum=all_root_sum,
                states=len(nodes), paired_states=len(seen), discrepancies=0,
                choices_by_rule=dict(counts), maximum=max(nodes[i][1] for i in roots),
                sum_root_lengths=sum(nodes[i][1] for i in roots),
                board_history=history(nodes, edges),
                no_unauthorized_terminal_moves=True, final_cages_established_on_white_move=True)


def check_games():
    games = leaves = 0
    def walk(node, board, stage, corner):
        nonlocal leaves
        if not node.variations:
            assert board.is_checkmate()
            leaves += 1
        for child in node.variations:
            move = child.move
            assert move in board.legal_moves
            if board.turn:
                choices = {m: (r, n) for m, r, n in candidates(board, stage, corner)}
                assert move in choices
                rule, next_stage = choices[move]
                assert child.comment == rule
            else:
                next_stage = stage
            after = board.copy(); after.push(move)
            walk(child, after, next_stage, corner)
    with (ROOT / GAMES).open(encoding='utf-8') as stream:
        while game := chess.pgn.read_game(stream):
            assert not game.errors
            games += 1
            board = game.board()
            walk(game, board, 'start', board.king(chess.BLACK))
    assert (games, leaves) == (2, 4)
    return dict(games=games, lines_replayed=leaves, rule_labels_match=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    files = (*SOURCE_FILES, DOCUMENT, GAMES, 'tools/method_tools.py',
             'docs/methods/kqk-knight-approach-method.md',
             'tools/checks/kqk_half_external_corner_finish_check.py',
             'tools/checks/acyclic_board_history.py',
             'tools/checks/explicit_continuations_check.py')
    hashes = {}
    for path in files:
        data = (ROOT / path).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{path}']).replace(b'\r\n', b'\n'), path
        hashes[path] = hashlib.sha256(data).hexdigest()
    result = dict(commit=commit, dependency_sha256_lf=hashes,
                  python_chess_version=chess.__version__, wording=wording(),
                  comparison=check(), games=check_games())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result['comparison'], indent=2))
    print(result['games'])


if __name__ == '__main__':
    main()
