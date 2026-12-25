"""EXPERIMENT. Turn the output of the command `game` into a complete PGN.

    kbbk_bishop_start_experiment game corner "FEN" | python pgn.py > game.pgn

python-chess checks that every move is legal and that the game ends in mate. A
line that shows how a start fails ends with "! reason" instead; if a position is
said to be back or drawn, python-chess checks that too.
"""
import sys

import chess
import chess.pgn



def drawn(board):
    """Every move of White stalemates Black or lets Black take a bishop."""
    for move in list(board.legal_moves):
        board.push(move)
        holds = board.is_stalemate() or any(map(board.is_capture, board.legal_moves))
        board.pop()
        if not holds:
            return False
    return True


rows = [line.rstrip("\n") for line in sys.stdin]
board = chess.Board(rows[0][2:])
assert board.is_valid(), board.status()
fails = rows.pop()[2:].capitalize() if rows[-1].startswith("! ") else None
game = chess.pgn.Game()
game.setup(board)
game.headers["Event"] = "KBBK bishop-only start (experiment)" + (", a start that fails" if fails else "")
game.headers["White"] = "King and two bishops"
game.headers["Black"] = "Lone king"
node = game
for row in rows[1:]:
    text, _, rule = row.partition("\t")
    move = chess.Move.from_uci(text)
    assert move in node.board().legal_moves, (node.board().fen(), text)
    node = node.add_variation(move)
    node.comment = rule
if fails:
    assert "is back" not in fails or node.board().is_repetition(2)
    assert "is drawn" not in fails or drawn(node.board())
    node.comment = ". ".join(filter(None, [node.comment, fails]))
else:
    assert node.board().is_checkmate(), node.board().fen()
    game.headers["Result"] = "1-0"
print(game.accept(chess.pgn.StringExporter(columns=88)))
