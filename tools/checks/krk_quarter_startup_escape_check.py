"""Two targeted counterexamples to the 2026-10-30 startup-only escape proposal.

Retained base plus this committed checker reconstructs the experiment. Remove
only the C1/B1 task entries in memory. Initial Black kings are not in corners,
so any proposed corner-only phase zero is skipped. No production file is edited.
Run with Python and python-chess; this is not a full-domain measurement.
"""
import hashlib
import inspect
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
BASE = '00fc69e'
sys.path.insert(0, str(ROOT / 'tools/checks'))
import krk_quarter_instruction_model as model
from krk_instruction_chess import apply, uci


def main():
    for name in ('krk_quarter_instruction_model.py', 'krk_instruction_chess.py'):
        path = 'tools/checks/' + name
        original = subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=ROOT)
        assert original.replace(b'\r\n', b'\n') == (ROOT / path).read_bytes().replace(b'\r\n', b'\n'), (
            path, 'This checker is pinned; reconstruct its retained base instead of relaxing the pin.')
    patches = []
    for function, rule in [('phase_one', 'C1'), ('phase_two', 'B1')]:
        source = inspect.getsource(getattr(model, function))
        block = (f"    if q_rule(pos) == 'corner opposition':  # {rule}\n"
                 f"        return start_task(pos, '{rule}')\n")
        assert source.count(block) == 1
        patched = source.replace(block, '')
        patches.append(patched)
        exec(patched, model.__dict__)
    print('Experiment: retained model with only its two task-entry blocks removed.')
    print('Patched-function SHA-256 (LF):', hashlib.sha256(''.join(patches).encode()).hexdigest())
    cases = [
        ('phase-one arrival', '8/8/8/2R5/8/K7/8/1k6 w - - 0 1',
         ['c5b5', 'b1a1', 'b5b2']),
        ('phase-two arrival', '8/8/8/8/8/8/k7/2KR4 w - - 0 1',
         ['d1d2', 'a2a1']),
    ]
    for name, fen, line in cases:
        board = chess.Board(fen)
        assert board.is_valid()
        at = lambda s: (chess.square_file(s), chess.square_rank(s))
        pos = (at(board.king(chess.WHITE)),
               at(next(iter(board.pieces(chess.ROOK, chess.WHITE)))), at(board.king(chess.BLACK)))
        assert pos[2] not in model.CORNERS  # proposed startup trap cannot apply
        memory, sans = ('start',), []
        for token in line:
            move = chess.Move.from_uci(token)
            assert move in board.legal_moves
            sans.append(board.san(move))
            if board.turn == chess.WHITE:
                choices = [c for c in model.candidates(pos, memory) if uci(c[0]) == token]
                assert choices, (name, token)
                action, label, memory = choices[0]
                print(name, 'White:', sans[-1], 'legacy rule:', label)
                pos = apply(pos, action)
            else:
                pos = (pos[0], pos[1], at(move.to_square))
            board.push(move)
        if name == 'phase-one arrival':
            assert board.is_stalemate()
            outcome = 'stalemate'
        else:
            assert not board.is_game_over() and not model.candidates(pos, memory)
            outcome = 'no permitted continuation'
        print(name + ':', ' '.join(sans), '->', outcome)
    print('Startup-only proposal is insufficient. No adopted changes or full-domain search.')


if __name__ == '__main__':
    main()
