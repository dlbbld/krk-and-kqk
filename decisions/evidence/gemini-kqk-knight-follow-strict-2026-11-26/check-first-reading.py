"""Check concrete claims from the frozen initial reading."""
import chess
import selector

def replay(fen, moves):
    board = chess.Board(fen)
    assert board.is_valid()
    state = selector.MethodState()
    for white_san, expected_rule, black_san in moves:
        white = board.parse_san(white_san)
        assert white in board.legal_moves
        result = selector.select_moves(board, state)
        (choice,) = [c for c in result.candidates if c.move == white and c.rule == expected_rule]
        board.push(choice.move)
        if black_san:
            reply = board.parse_san(black_san)
            assert reply in board.legal_moves
            board.push(reply)
        state = choice.next_state
    return board, state

board, state = replay("1k6/8/8/1K6/4Q3/8/8/8 w - - 0 1", [
    ("Qe6", "1.1", "Ka8"), ("Qd7", "2.2", "Kb8"),
    ("Kc6", "4.1", "Ka8"), ("Qb7#", "4.2", None),
])
assert board.is_checkmate()
print("A1: direct 2.2 transition through Black's knight-distance reply to Phase 4 verified.")

assert not chess.Board("1k6/8/1K1Q4/8/8/8/8/8 w - - 0 1").is_valid()
board, state = replay("1k6/5Q2/1K6/8/8/8/8/8 w - - 0 1", [
    ("Qd7", "2.1", "Ka8"),
])
assert board.fen().split()[0] == "k7/3Q4/1K6/8/8/8/8/8"
mate = chess.Move.from_uci("d7b7")
assert mate in board.legal_moves
test = board.copy()
test.push(mate)
assert test.is_checkmate()
result = selector.select_moves(board, state)
assert result.rule == "4.1" and [c.move.uci() for c in result.candidates] == ["b6c6"]
print("A3: the draft predecessor is invalid. From Kb6/Qf7/Kb8 the legal 1.Qd7 Ka8 line produces the claimed position, and 4.1 requires Kc6 there.")

from pathlib import Path

for raw in Path("/work/full/reached.tsv").open():
    fen, pairs = raw.rstrip("\n").split("\t")
    if ":2.2" not in pairs:
        continue
    pos = chess.Board(fen)
    queen, king = selector.get_queen_square(pos), pos.king(chess.BLACK)
    qf, qr, bf, br = chess.square_file(queen), chess.square_rank(queen), chess.square_file(king), chess.square_rank(king)
    if abs(qf - bf) != 1 and abs(qr - br) != 1:
        continue
    choices = selector.select_moves(pos)
    if choices.rule != "2.2":
        continue
    same_line = [
        pos.san(c.move) for c in choices.candidates
        if (abs(qf - bf) == 1 and chess.square_file(c.move.to_square) == qf)
        or (abs(qr - br) == 1 and chess.square_rank(c.move.to_square) == qr)
    ]
    if same_line:
        print("Rule 2.2 already on an adjacent line:", fen, "same-line option(s)", ", ".join(same_line))
        break
else:
    raise AssertionError("No same-adjacent-line initial example found")
