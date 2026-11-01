import hashlib
import json
from pathlib import Path
import shutil
import sys

import chess
import chess.pgn

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'tools'))
import method_tools as mt
mt.executable = lambda method: root / 'target/wsl-tests/release/kqk_daniel'
source, binary = mt.artifact_identity('queen-push')
path = root / 'target/knight-push-example-2026-10-28.pgn'
with path.open(encoding='utf-8') as stream:
    game = chess.pgn.read_game(stream)
assert game is not None and not game.errors and game.headers['Source'] == source
fen = game.headers['FEN']
current = mt.records(mt.checked_run(mt.command('queen-push', 'game'), fen + '\n'), [fen])[0][1]
moves = list(game.mainline_moves())
assert [m.uci() for m in moves] == current and (len(moves) + 1) // 2 == 30
board = game.board()
for move in moves:
    assert move in board.legal_moves
    board.push(move)
    assert not board.is_repetition(3) and not board.is_fifty_moves()
assert board.is_checkmate()
destination = root / 'decisions/evidence/knight-push-overall-review-2026-10-28'
assert (destination / 'manifest.json').exists()
shutil.copyfile(path, destination / 'longest-30.pgn')
shutil.copyfile(Path(__file__), destination / 'drivers' / Path(__file__).name)
manifest = json.loads((destination / 'manifest.json').read_text())
manifest['longest_witness'] = {'file': 'longest-30.pgn', 'white_moves': 30,
    'runtime_source_identity': source, 'binary_sha256': binary,
    'matches_current_producer_longest_line': True, 'legal_mate_without_threefold_or_fifty_move_draw': True,
    'scope': 'One retained current-rule witness, not a teaching example or new independent AI game'}
manifest['retained_file_sha256_raw'] = {
    p.relative_to(destination).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
    for p in sorted(destination.rglob('*')) if p.is_file() and p != destination / 'manifest.json'}
(destination / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
print(json.dumps(manifest['longest_witness'], indent=2))
