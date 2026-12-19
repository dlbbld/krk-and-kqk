"""Walk every White-to-move node of Daniel's PGN tree and report the method's rule and moves."""
import json, sys
import chess, chess.pgn
import common
from common import kp

PGN = "/private/tmp/claude-506/s/995144866266/scratchpad/daniel/lines.pgn"
_, length, _ = common.solved()


def move_value(board, push, k, r, w):
    """Longest remaining method game (White moves) if White plays this permitted move now."""
    king, rook, black, _ = kp.state_of(board, push)
    replies = kp.moves(king, rook, black)[(k, r)]
    if replies == []:
        return 1
    return 1 + max(length[(k, r, b, w)] for b in replies)


def path_text(board_start, moves):
    b = board_start.copy()
    parts = []
    for m in moves:
        if b.turn == chess.WHITE:
            parts.append(f"{b.fullmove_number}.{b.san(m)}")
        else:
            if not parts:
                parts.append(f"{b.fullmove_number}...{b.san(m)}")
            else:
                parts.append(b.san(m))
        b.push(m)
    return " ".join(parts)


rows = []


def walk(node, board, push, history, start):
    for child in node.variations:
        move = child.move
        if board.turn == chess.WHITE:
            label, wr, permitted = common.rule_info(board, push)
            san = board.san(move)
            king, rook, black, _ = kp.state_of(board, push)
            after = common.move_after(board, move, push)
            ways = [w for k, r, w in kp.rule_moves(king, rook, black, push)[1] if (k, r) == after]
            values = {s: move_value(board, push, *[(k, r, w) for k, r, w in kp.rule_moves(king, rook, black, push)[1]
                                                    if board.san(chess.Move(king, k) if k != king else chess.Move(rook, r)) == s][0])
                      for s, _ in permitted}
            row = {
                "path": path_text(start, history) + (" | " if history else "") + f"{board.fullmove_number}.{san}",
                "fen": board.fen(),
                "push_before": common.push_name(push),
                "label": label, "rule": wr,
                "permitted": [s for s, _ in permitted],
                "longest_after_each_permitted": values,
                "remaining_longest_here": length.get((king, rook, black, push)),
                "daniel_move": san, "daniel_permitted": bool(ways),
            }
            if ways:
                new_push = ways[0]
                row["push_after"] = common.push_name(new_push)
                if len(set(ways)) > 1:
                    row["note"] = f"several pushes match: {ways}"
            else:
                new_push = None
                row["push_after"] = "restart: phase one (push None) from the next White move"
                row["note"] = "not permitted; method state restarted in phase one"
            rows.append(row)
        else:
            new_push = push
        b2 = board.copy()
        b2.push(move)
        walk(child, b2, new_push, history + [move], start)


with open(PGN) as f:
    game = chess.pgn.read_game(f)
assert not game.errors, game.errors
walk(game, game.board(), None, [], game.board())
json.dump(rows, open(common.HERE / "tree.json", "w"), indent=1)
for r in rows:
    flag = "OK " if r["daniel_permitted"] else "NO "
    print(f"{flag}{r['path']}\n    rule {r['rule']} [{r['label']}]; permitted {r['permitted']} "
          f"values {r['longest_after_each_permitted']}; push {r['push_before']} -> {r['push_after']}")
