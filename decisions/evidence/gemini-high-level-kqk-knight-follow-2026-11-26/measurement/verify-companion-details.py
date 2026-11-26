from pathlib import Path
import chess
import chess.pgn
import kqk_method as method

def choices(board, memory=method.STATE_START):
    return method.select_white_moves(board, memory).choices

def choose(board, san, rule, memory=method.STATE_START):
    move = board.parse_san(san)
    return next(c for c in choices(board, memory) if c.move == move and c.rule == rule)

b = chess.Board("8/8/k7/8/8/8/8/3Q1K2 w - - 0 1")
r = choose(b, "Qb3", "2.2")
b.push(r.move)
print("Corrected 2.2 example with White Kf1. Black replies:", [b.san(m) for m in b.legal_moves])
after = {}
for move in list(b.legal_moves):
    san = b.san(move)
    b.push(move)
    new_memory = method.next_remembered_state_after_black_move(b, r)
    after[san] = (new_memory, {c.rule for c in choices(b, new_memory)})
    b.pop()
print(after)
assert after["Ka5"][0] == method.STATE_PROCEED_3 and after["Ka7"][0] == method.STATE_CONT_2_1

b = chess.Board("8/8/8/4Q3/8/8/k7/2K5 w - - 0 1")
r = choose(b, "Qb5", "1.1")
b.push(r.move)
b.push_san("Ka1")
memory = method.next_remembered_state_after_black_move(b, r)
print("Reached Phase 0-eligible later board:", b.fen(),
      "later", [(b.san(c.move), c.rule) for c in choices(b, memory)],
      "startup", [(b.san(c.move), c.rule) for c in choices(b)])
assert all(c.rule == "2.2" for c in choices(b, memory)) and choose(b, "Qb2#", "0.1")

true_branch_pgns = []
for path in sorted(Path("/work/companion/games").glob("*.pgn")):
    with path.open() as f:
        game = chess.pgn.read_game(f)
    b = game.board()
    memory = method.STATE_START
    for move in game.mainline_moves():
        if b.turn:
            cand = [c for c in choices(b, memory) if c.move == move]
            assert len(cand) == 1
            entry = cand[0]
            b.push(move)
        else:
            old_san = b.san(move)
            b.push(move)
            memory = method.next_remembered_state_after_black_move(b, entry)
            if entry.rule == "2.2" and memory == method.STATE_PROCEED_3:
                true_branch_pgns.append((path.name, b.fullmove_number - 1, old_san))
assert not true_branch_pgns, true_branch_pgns
print("The direct advance after 2.2 is absent from all 17 supplied PGNs.")

for line in Path("/work/reached.tsv").read_text().splitlines():
    fen, tokens = line.split("\t")
    if ":3.2" not in tokens:
        continue
    b = chess.Board(fen)
    w, q, k = method.extract_pieces(b)
    old_c = method.get_valid_quarter_cage_corner(w, q, k)
    alt = method.evaluate_rule(b, w, q, k, list(b.legal_moves), "3.4")[1]
    if alt:
        result = method.select_white_moves(b, method.STATE_CONT_3_1)
        if result.rule == "3.2":
            print("3.2 priority example:", fen, "corner", chess.square_name(old_c),
                  "actual", [b.san(c.move) for c in result.choices],
                  "later-rule candidates", [b.san(c.move) for c in alt])
            break

b = chess.Board("8/4K3/k7/8/8/8/8/3Q4 w - - 0 1")
memory = method.STATE_START
line = [
    ("Qb3", "2.2", "Ka5"), ("Qc4", "3.4", "Kb6"), ("Qd5", "3.4", "Kc7"),
    ("Ke6", "3.5", "Kb8"), ("Qd7", "3.4", "Ka8"), ("Kd6", "4.1", "Kb8"),
    ("Kc6", "4.1", "Ka8"), ("Qb7#", "4.2", None),
]
for white_san, rule, black_san in line:
    selection = choose(b, white_san, rule, memory)
    b.push(selection.move)
    if black_san is not None:
        b.push_san(black_san)
        memory = method.next_remembered_state_after_black_move(b, selection)
assert b.is_checkmate()
print("Replayed Gemini's revised eight-move 2.2 teaching line with White starting on e7.")
