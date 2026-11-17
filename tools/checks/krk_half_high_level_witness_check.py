"""Replay a Gemini high-level report's witnesses with its retained selector.

This coordinator check does not supply the author implementation to the reviewer.
The workspace must contain the frozen krk_method.py and ordinary chess library.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def replay(work, report):
    sys.path.insert(0, str(work.resolve()))
    import chess
    from krk_method import MethodState, get_permitted_moves

    fen = None
    results = []
    for line in report.read_text(encoding='utf-8').splitlines():
        if line.startswith('- **Starting FEN '):
            fen = re.findall(r'`([^`]+)`', line)[-1]
        if not line.startswith('- **Replayable line from start:**'):
            continue
        assert fen is not None
        board = chess.Board(fen)
        assert board.is_valid() and board.turn == chess.WHITE
        state = MethodState('START', None)
        white_moves = 0
        for token in re.findall(r'`([^`]+)`', line)[-1].split():
            if re.fullmatch(r'\d+\.', token):
                continue
            uci, *label = token.split(':')
            move = chess.Move.from_uci(uci)
            assert move in board.legal_moves, (fen, token)
            if board.turn == chess.WHITE:
                matches = [sm for sm in get_permitted_moves(board, state).moves
                           if sm.move == move and label and sm.rule == label[0]]
                assert matches, (fen, token, state)
                assert len({sm.next_state for sm in matches}) == 1
                state = matches[0].next_state
                white_moves += 1
            board.push(move)
            assert not board.is_repetition(3) and not board.is_fifty_moves()
        results.append(dict(fen=fen, white_moves=white_moves,
                            mate=board.is_checkmate(), twofold=board.is_repetition(2),
                            halfmove_clock=board.halfmove_clock))
    assert results, 'No witnesses found'
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = dict(kind='Coordinator replay of independent reviewer witnesses',
                  checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                  selector_sha256=hashlib.sha256((args.work / 'krk_method.py').read_bytes()).hexdigest(),
                  report_sha256=hashlib.sha256(args.report.read_bytes()).hexdigest(),
                  witnesses=replay(args.work, args.report))
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result['witnesses']))


if __name__ == '__main__':
    main()
