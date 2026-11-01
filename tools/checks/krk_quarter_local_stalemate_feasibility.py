"""Three targeted feasibility cases; no full-domain measurement or adoption."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import krk_quarter_instruction_model as model


def cage_allowing_two_by_two(pos):
    king, rook, black = pos
    if black[0] == rook[0] or black[1] == rook[1]:
        return None
    corner = (0 if black[0] < rook[0] else 7, 0 if black[1] < rook[1] else 7)
    files = range(min(rook[0], corner[0]), max(rook[0], corner[0]) + 1)
    ranks = range(min(rook[1], corner[1]), max(rook[1], corner[1]) + 1)
    if king[0] in files and king[1] in ranks:
        return None
    return corner, len(files) * len(ranks), files, ranks


def check():
    board = chess.Board('8/8/8/8/8/K7/1R6/k7 w - - 0 1')
    pos = ((0, 2), (1, 1), (0, 0))
    assert board.is_valid() and model.connected(pos)
    original = model.cage
    model.cage = cage_allowing_two_by_two
    try:
        assert model.one_line(pos) == 'both'
        phase_four = []
        for axis in ('R', 'F'):
            for move, rule, _ in model.phase_four(pos, axis, (0, 0)):
                uci = model.uci(move)
                after = board.copy()
                assert chess.Move.from_uci(uci) in after.legal_moves
                after.push_uci(uci)
                assert after.is_stalemate()
                phase_four.append({'orientation': axis, 'rule': rule, 'move': uci, 'stalemate': True})
        assert phase_four
        connection_board = chess.Board('8/8/8/1R6/8/K7/8/k7 w - - 0 1')
        assert connection_board.is_valid()
        guarded = []
        for move in connection_board.legal_moves:
            if move.from_square == chess.B5 and chess.square_distance(chess.A3, move.to_square) == 1:
                after = connection_board.copy()
                after.push(move)
                assert after.is_stalemate()
                guarded.append(move.uci())
        assert guarded
        c4 = chess.Move.from_uci('b5b3')
        assert c4 in connection_board.legal_moves
        assert abs(chess.square_file(c4.to_square) - chess.square_file(chess.A3)) == 1
        assert chess.square_distance(c4.to_square, chess.A1) > 1
        after = connection_board.copy()
        after.push(c4)
        assert after.is_stalemate()
        user_pos = ((0, 2), (1, 2), (0, 0))
        b3 = [model.uci(move) for move in model.king_moves(user_pos)
              if model.guarded(user_pos[1], move[2]) and model.cage(model.apply(user_pos, move))]
        assert set(b3) == {'a3a4', 'a3b4'}
        return {'scope': 'Targeted counterexamples only; no all-start claim',
                'already_present_two_by_two': {'fen': board.fen(), 'phase': 4, 'choices': phase_four},
                'connection_preparation': {'fen': connection_board.fen(),
                    'all_guarded_rook_moves_are_stalemate': guarded,
                    'c2_c3_reject_all_candidates': True, 'c4_legal_stalemate': c4.uci()},
                'user_connected_example': {'fen': '8/8/8/8/8/KR6/8/k7 w - - 0 1',
                    'b3_king_moves_preserving_connection_and_making_cage': b3},
                'proposal_sufficient': False, 'adopted_changes': False}
    finally:
        model.cage = original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    dependencies = ('tools/checks/krk_quarter_local_stalemate_feasibility.py',
                    'tools/checks/krk_quarter_instruction_model.py', 'tools/checks/krk_instruction_chess.py',
                    'docs/methods/krk-quarter-board-method.md', 'src/krk/quarter.rs')
    hashes = {}
    for name in dependencies:
        data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT).replace(b'\r\n', b'\n')
        hashes[name] = hashlib.sha256(data).hexdigest()
    result = dict(checker_commit=commit, dependency_sha256_lf=hashes, **check())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps({k:v for k,v in result.items() if k != 'dependency_sha256_lf'}, indent=2))


if __name__ == '__main__':
    main()
