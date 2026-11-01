"""Coordinator ordinary-chess replay; no author selector or method code imported."""
import argparse
import hashlib
import json
from pathlib import Path
import chess

parser = argparse.ArgumentParser()
parser.add_argument('games', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()
assert not args.output.exists()
results = []
for game in json.loads(args.games.read_text()):
    problems = []
    board = chess.Board(game['start_fen'])
    if not board.is_valid() or board.turn != chess.WHITE:
        problems.append('illegal White-to-move start')
    white = 0
    for row in game['moves']:
        if board.fen() != row['fen_before_white']: problems.append('pre-White FEN mismatch')
        move = chess.Move.from_uci(row['white_move'])
        if move not in board.legal_moves:
            problems.append('illegal White move '+move.uci()); break
        board.push(move); white += 1
        if board.fen() != row['fen_after_white']: problems.append('post-White FEN mismatch')
        if row.get('black_reply'):
            reply = chess.Move.from_uci(row['black_reply'])
            if reply not in board.legal_moves:
                problems.append('illegal Black reply '+reply.uci()); break
            if board.is_capture(reply): problems.append('Black captures mating piece')
            board.push(reply)
            if board.fen() != row['fen_after_black']: problems.append('post-Black FEN mismatch')
        if board.is_repetition(3) or board.is_fifty_moves(): problems.append('draw claim on the played path')
    if not board.is_checkmate(): problems.append('does not end in checkmate')
    if white != game['white_moves_count']: problems.append('White-move count mismatch')
    results.append(dict(game=game['game_id'], white_moves=white, checkmate=board.is_checkmate(), problems=problems))
result = dict(coordinator_validation=True, method_faithfulness_checked=False,
              purpose='Ordinary chess/FEN/count checks only, after first-stage freeze',
              chess_version=chess.__version__,
              games_sha256_raw=hashlib.sha256(args.games.read_bytes()).hexdigest(),
              checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
              games=results, passed=all(not row['problems'] for row in results))
args.output.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
raise SystemExit(0 if result['passed'] else 1)
