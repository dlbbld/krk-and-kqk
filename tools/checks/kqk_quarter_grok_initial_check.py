"""Scoped checks of Grok's frozen initial KQK quarter-board implementation.

Reproduce its selfcheck, independently replay the sample games, and compare
custom chess mechanics with python-chess on deterministic legal samples.
This is not an exhaustive method measurement or author-controller comparison.
"""
import argparse
from contextlib import redirect_stdout
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import random
import sys

import chess

SOURCE = 'ce97ad5b379cf8304b9d819f7480d4a0fcae35be77f9ce3d0ef244b3c632ca50'


def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SOURCE
    spec = importlib.util.spec_from_file_location('frozen_grok_quarter', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def square(point):
    return chess.square(*point)


def crosscheck_position(module, pos):
    board = chess.Board(pos.fen())
    assert board.is_valid()
    custom = module.legal_white_moves(pos)
    assert {m.uci for m in custom} == {m.uci() for m in board.legal_moves}
    replies_checked = captures_checked = 0
    for move in custom:
        after = module.apply_move(pos, move)
        child = board.copy(stack=False)
        child.push_uci(move.uci)
        assert child.board_fen() == chess.Board(after.fen()).board_fen()
        expected = {m.uci() for m in child.legal_moves}
        actual = {module.name(pos.black) + module.name(d)
                  for d in module.black_destinations(after)}
        assert expected == actual
        assert child.is_check() == module.black_in_check(after)
        assert child.is_checkmate() == module.is_checkmate(after)
        assert child.is_stalemate() == module.is_stalemate(after)
        for dest in module.black_destinations(after):
            reply = chess.Move(square(pos.black), square(dest))
            final = child.copy(stack=False)
            final.push(reply)
            ours = module.apply_black(after, dest)
            if ours is None:
                assert not final.pieces(chess.QUEEN, chess.WHITE)
                captures_checked += 1
            else:
                assert final.board_fen() == chess.Board(ours.fen()).board_fen()
            replies_checked += 1
    return len(custom), replies_checked, captures_checked


def replay_game(game):
    assert game['result'] == 'checkmate' and game['white_moves'] <= 50
    plies = game['plies']
    white_moves = 0
    for i, ply in enumerate(plies):
        board = chess.Board(ply['fen'])
        assert board.is_valid()
        move = chess.Move.from_uci(ply['uci'])
        assert move in board.legal_moves
        assert ply['uci'] in ply['all']
        board.push(move)
        white_moves += 1
        if i == len(plies) - 1:
            assert board.is_checkmate()
        else:
            wanted = chess.Board(plies[i + 1]['fen']).board_fen()
            matching = []
            for reply in board.legal_moves:
                after = board.copy(stack=False)
                after.push(reply)
                if after.board_fen() == wanted:
                    matching.append(reply)
            assert len(matching) == 1
    assert white_moves == game['white_moves']
    return white_moves


def check(folder):
    module = load(folder / 'kqk.py')
    original = module.play_game
    games = []
    def observed(*args, **kwargs):
        result = original(*args, **kwargs)
        games.append(result)
        return result
    module.play_game = observed
    output = io.StringIO()
    try:
        with redirect_stdout(output):
            code = module.selfcheck()
    finally:
        module.play_game = original
    assert code == 0 and len(games) == 112
    lengths = [replay_game(game) for game in games]
    assert max(lengths) == 21
    rng = random.Random(20261021)
    checked = white_moves = black_replies = captures = 0
    while checked < 256:
        squares = rng.sample(range(64), 3)
        coords = [(chess.square_file(s), chess.square_rank(s)) for s in squares]
        pos = module.Position(*coords)
        if not chess.Board(pos.fen()).is_valid():
            continue
        nwhite, nblack, ncaptures = crosscheck_position(module, pos)
        white_moves += nwhite
        black_replies += nblack
        captures += ncaptures
        decision = module.select(pos)
        assert decision.candidates
        assert all(chess.Move.from_uci(c.uci) in chess.Board(pos.fen()).legal_moves
                   for c in decision.candidates)
        checked += 1
    return {'selector_sha256_raw': SOURCE, 'python_chess_version': chess.__version__,
            'selfcheck_exit_code': code, 'selfcheck_stdout': output.getvalue(),
            'sample_games_replayed_legally': len(games), 'sample_maximum_white_moves': max(lengths),
            'sample_white_moves_replayed': sum(lengths),
            'mechanics_sample_legal_positions': checked,
            'white_moves_compared': white_moves, 'black_replies_compared': black_replies,
            'queen_capture_replies_compared': captures,
            'terminal_mate_stalemate_and_check_results_match_on_samples': True,
            'exhaustive_method_measurement': False, 'author_code_compared': False,
            'sample_game_scope': 'One lexicographic White choice and fixed/random Black policies; not every branch.',
            'draw_scope': 'No independent complete draw-history check; the sample player counts only White-turn repetition.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = check(args.input)
    result['checker_sha256_lf'] = hashlib.sha256(
        Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2) + '\n').encode())
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
