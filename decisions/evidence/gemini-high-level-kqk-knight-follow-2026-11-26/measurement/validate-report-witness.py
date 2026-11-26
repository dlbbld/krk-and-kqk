import chess
import kqk_method as m
from pathlib import Path

def verify(fen, est):
    board = chess.Board(fen)
    memory = m.STATE_START
    for index, (san_white, rule, san_black) in enumerate(est, 1):
        result = m.select_white_moves(board, memory)
        white_options = {board.san(c.move): c for c in result.choices}
        assert san_white in white_options, (index, san_white, white_options.keys())
        choice = white_options[san_white]
        if choice.rule != rule:
            print("Incorrect rule label:", index, san_white, "actual", choice.rule, "stated", rule)
            return
        board.push(choice.move)
        if index == 1:
            print("First Black replies:", [board.san(move) for move in board.legal_moves])
        if san_black is None:
            assert board.is_checkmate()
        else:
            board.push_san(san_black)
            memory = m.next_remembered_state_after_black_move(board, choice)
    print(f"Verified {len(est)} White moves and all listed replies.")

verify("8/8/k7/8/8/8/8/2KQ4 w - - 0 1", [
    ("Qb3", "2.2", "Ka5"), ("Qc4", "3.4", "Kb6"), ("Qd5", "3.4", "Ka7"),
    ("Qb5", "3.4", "Ka8"), ("Kc2", "4.1", "Ka7"), ("Kc3", "4.1", "Ka8"),
    ("Kc4", "4.1", "Ka7"), ("Kc5", "4.1", "Ka8"), ("Kc6", "4.1", "Ka7"),
    ("Qb7#", "4.2", None),
])
case = chess.Board("8/8/8/8/2K5/8/5k2/3Q4 w - - 0 1")
w, q, b = m.extract_pieces(case)
print("Qe4 legal:", any(case.san(mv) == "Qe4" for mv in case.legal_moves))
print("Fallback 3.4 candidates in same position if assessed:",
      [case.san(c.move) for c in m.evaluate_rule(case, w, q, b, list(case.legal_moves), "3.4")[1]])
case = chess.Board("k7/8/2KQ4/8/8/8/8/8 w - - 0 1")
print("Corner case is valid chess:", case.is_valid(),
      "Qb7 legal:", any(case.san(mv).startswith("Qb7") for mv in case.legal_moves))
fens = []
for line in Path("/work/reached.tsv").read_text().splitlines():
    fen, tokens = line.split("\t")
    rules = {token.split(":")[1] for token in tokens.split()}
    if {"0.1", "3.1"} <= rules:
        fens.append(fen)
print(f"Reachable White boards with both rule 0.1 (initial memory) and rule 3.1 (later memory): {len(fens)}")
print("First five:", fens[:5])
