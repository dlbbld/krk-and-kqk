"""Scoped receiver checks of Gemini's separate L1 revision.

Keep the initial source pinned and unchanged. Compare executable syntax and
replay the witness under all eight board symmetries. No author code, census,
random games or exhaustive measurement is used here.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import chess

INITIAL = '1cf3cb3e1bd33d5cbd72c21c31d69a8a35d067dd43d015353341ca094920b69c'
REVISED = '0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3'


def load(path, name, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def normalized(path, revised=False):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    if revised:
        helpers = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                   and node.name == 'without_going_past_black']
        assert len(helpers) == 1
        tree.body.remove(helpers[0])
        rule = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                    and node.name == 'evaluate_rule')
        calls = [node for node in ast.walk(rule) if isinstance(node, ast.Name)
                 and node.id == 'without_going_past_black']
        assert len(calls) == 1
        calls[0].id = 'without_crossing_black'
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                node.body.pop(0)
    return ast.dump(tree, include_attributes=False)


def check(root):
    initial = root / 'gemini-stage1/kqk.py'
    revised = root / 'gemini-revision02/kqk.py'
    old = load(initial, 'initial_gemini_quarter', INITIAL)
    new = load(revised, 'revised_gemini_quarter', REVISED)
    assert normalized(initial) == normalized(revised, revised=True)
    transforms = (lambda f, r: (f, r), lambda f, r: (7-f, r),
                  lambda f, r: (f, 7-r), lambda f, r: (7-f, 7-r),
                  lambda f, r: (r, f), lambda f, r: (7-r, f),
                  lambda f, r: (r, 7-f), lambda f, r: (7-r, 7-f))
    witnesses = []
    for transform in transforms:
        def sq(original):
            return chess.square(*transform(chess.square_file(original), chess.square_rank(original)))
        board = chess.Board(None)
        for original, symbol in [(chess.C6, 'K'), (chess.F7, 'Q'), (chess.D8, 'k')]:
            board.set_piece_at(sq(original), chess.Piece.from_symbol(symbol))
        assert board.is_valid()
        before = board.fen()
        mate = chess.Move(sq(chess.F7), sq(chess.D7))
        old_rule, old_candidates, _ = old.select_candidates(board.copy(), {'mode': 'start'})
        rule, candidates, _ = new.select_candidates(board.copy(), {'mode': 'start'})
        assert old_rule == 'L3' and mate not in old_candidates
        assert rule == 'L1' and candidates == [mate]
        assert new.evaluate_rule('L1', board, {}) == [mate]
        assert new.without_going_past_black(sq(chess.F7), sq(chess.D7), sq(chess.D8))
        assert not new.without_crossing_black(sq(chess.F7), sq(chess.D7), sq(chess.D8))
        assert not new.without_going_past_black(sq(chess.F7), sq(chess.C7), sq(chess.D8))
        assert new.without_going_past_black(sq(chess.F7), sq(chess.E7), sq(chess.D8))
        board.push(mate)
        assert board.is_checkmate() and not list(board.legal_moves)
        assert board.is_attacked_by(chess.WHITE, sq(chess.E8))
        # The response still wrongly attributes control of c8 to Kc6 as well.
        assert new.king_distance(sq(chess.C6), sq(chess.C8)) == 2
        assert sq(chess.C8) in board.attacks(sq(chess.D7))
        witnesses.append({'fen': before, 'original_rule': old_rule,
                          'revised_rule': rule, 'mate': mate.uci()})
    four_square = []
    for corner, lock, support, mate_square in new.FINAL_TABLE:
        board = chess.Board(None)
        for square, symbol in [(corner, 'k'), (lock, 'Q'), (support, 'K')]:
            board.set_piece_at(square, chess.Piece.from_symbol(symbol))
        rule, candidates, _ = new.select_candidates(board, {'mode': 'start'})
        mate = chess.Move(lock, mate_square)
        assert board.is_valid() and rule == 'A1' and mate in candidates
        board.push(mate)
        assert board.is_checkmate()
        four_square.append({'corner': chess.square_name(corner), 'mate': mate.uci()})
    return {'initial_source_sha256_raw': INITIAL, 'revised_source_sha256_raw': REVISED,
            'executable_ast_unchanged_except_L1_helper_and_call': True,
            'L1_symmetry_checks': witnesses, 'four_square_mates': four_square,
            'prose_qualification': 'Kc6 does not attack c8; Qd7 does. Mate remains correct.',
            'author_controller_compared': False, 'exhaustive_measurement': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    result = check(repo / 'decisions/evidence/kqk-quarter-independent-2026-10-21')
    result['checker_commit'] = subprocess.check_output(
        ['git', 'log', '-1', '--format=%H', '--', str(Path(__file__).relative_to(repo))],
        cwd=repo, text=True).strip()
    result['checker_sha256_raw'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result['python_chess'] = chess.__version__
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
    print('Eight L1 reflections and eight four-square mates pass; executable change confined to L1.')


if __name__ == '__main__':
    main()
