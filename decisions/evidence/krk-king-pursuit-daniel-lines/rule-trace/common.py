"""Shared helpers: import the repo checker, cache solve(), label rules, SAN of method moves."""
import pickle, sys, time
from pathlib import Path
import chess

REPO = Path("/Users/claudecode/krk-and-kqk")
sys.path.insert(0, str(REPO / "tools" / "checks"))
import krk_king_pursuit_all_starts as kp  # noqa: E402

HERE = Path(__file__).resolve().parent
CACHE = HERE / "solve_cache.pkl"


def solved():
    if CACHE.exists():
        with CACHE.open("rb") as f:
            return pickle.load(f)
    t = time.time()
    starts, length, used = kp.solve()
    print(f"solve() took {time.time()-t:.1f}s", file=sys.stderr)
    with CACHE.open("wb") as f:
        pickle.dump((starts, length, used), f)
    return starts, length, used


def push_name(push):
    if push is None:
        return "None (phase one)"
    right, up, kind = push
    corner = ("h" if right == 1 else "a") + ("8" if up == 1 else "1")
    return f"{kind} push, push corner {corner} {push}"


def written_rule(label, king, rook, black, push):
    """Map the checker label to the written rule number."""
    if label == "mate":
        return "2.1 Mate" if push else "1.1 Mate"
    if label == "push: rook":
        r_across = kp.view(rook, push)[0]
        b_across = kp.view(black, push)[0]
        return "2.4 Rook to the line beside Black" if r_across != b_across - 1 else "2.5 Wait"
    return {
        "2 opposition": "1.2 Start the push (first bullet)",
        "2 already in opposition": "1.2 Start the push (second bullet: already in opposition), then phase two",
        "3 king off the edge": "1.3a King off the edge",
        "3 out of the corner": "1.3b King off the edge (out of the corner)",
        "3 rook beside Black": "1.3c King off the edge (rook beside Black's king)",
        "3 rook far away": "1.3d King off the edge (rook far from Black's king)",
        "4 walk": "1.4 Walk to Black",
        "5 rook behind": "1.5 Rook behind the king",
        "6 line behind": "1.6 Prepare the rook move",
        "push: corner": "2.2 Corner",
        "push: opposition": "2.3 Opposition",
    }[label]


def rule_info(board, push):
    """(checker label, written rule, [(san, push_after)]) for White to move."""
    king, rook, black, _ = kp.state_of(board, push)
    label, permitted = kp.rule_moves(king, rook, black, push)
    if label == "2 already in opposition":
        # 1.2 second bullet: phase two chooses; the written label of that choice
        sub = {written_rule("push: rook", king, rook, black, w) for k, r, w in permitted}
        wr = "1.2 Start the push (already in opposition), then " + "/".join(sorted(sub))
    else:
        wr = written_rule(label, king, rook, black, push)
    out = []
    for k, r, w in permitted:
        move = chess.Move(king, k) if k != king else chess.Move(rook, r)
        out.append((board.san(move), w))
    return label, wr, out


def move_after(board, move, push):
    king, rook, black, _ = kp.state_of(board, push)
    return (move.to_square, rook) if move.from_square == king else (king, move.to_square)
