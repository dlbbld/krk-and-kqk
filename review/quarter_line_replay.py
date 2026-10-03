"""Independently replay every maximum-length start, 400 spread starts, and Quick.

Uses python-chess for every ply. Ordinary lengths come from the independent
queue solver, and Quick length/choices from independent bounded KRK move search.
"""
from functools import lru_cache
import hashlib
from pathlib import Path
import subprocess
import sys
from collections import Counter
import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import krk_graph as G
from quarter_instruction_check import reference


@lru_cache(None)
def quick_moves(k, r, b, n):
    allowed = []
    for nk, nr in G.white_moves(k, r, b):
        replies = G.black_replies(nk, nr, b)
        if not replies:
            won = G.rook_hits(nr, b, nk)
        else:
            won = n > 1 and all(nr2 is not None and quick_moves(k2, nr2, d, n-1)
                               for k2, nr2, d in replies)
        if won:
            allowed.append((nk, nr))
    return tuple(allowed)


def shortest(k, r, b):
    for n in (1, 2, 3):
        choices = quick_moves(k, r, b, n)
        if choices:
            return n, choices
    raise AssertionError((k, r, b, "Q1 has no three-move mate"))


def q1_roots():
    result = set()
    for cx, cy in [(0, 0), (7, 0), (0, 7), (7, 7)]:
        sx, sy = (1 if cx == 0 else -1), (1 if cy == 0 else -1)
        for (bx, by), kings in [((0, 0), [(0, 2), (1, 2), (2, 2), (2, 1), (2, 0)]),
                               ((1, 0), [(1, 2), (2, 2)]), ((0, 1), [(2, 1), (2, 2)])]:
            b = cx + bx*sx + 8*(cy+by*sy)
            for kx, ky in kings:
                k = cx+kx*sx+8*(cy+ky*sy)
                for r in range(64):
                    if G.legal_root(k, r, b):
                        result.add((k, r, b))
    return result


def main():
    audit = ROOT / "target/release/quarter_instruction_audit"
    engine = ROOT / "target/release/krk_multi"
    rows = subprocess.run([str(audit), "--winning"], check=True, capture_output=True, text=True)
    wins = [tuple(map(int, row.split())) for row in rows.stdout.splitlines()]
    longest = max(row[3] for row in wins)
    sample = {row for row in wins if row[3] == longest}
    sample.update(wins[i] for i in range(0, len(wins), max(1, len(wins)//400)))
    expected = {G.fen_of(k, r, b): (v, False) for k, r, b, v in sample}
    quick = q1_roots()
    assert len(quick) == 1824
    for k, r, b in sorted(quick):
        expected[G.fen_of(k, r, b)] = (shortest(k, r, b)[0], True)
    run = subprocess.run([str(engine), "quarter-free-worst"], input="\n".join(expected)+"\n",
                         text=True, capture_output=True, check=True)
    assert not run.stderr, run.stderr
    seen = set()
    counts = Counter()
    example_fen = "8/8/8/8/3R4/8/1K6/4k3 w - - 0 1"
    example = None
    for row in run.stdout.splitlines():
        fen, text = map(str.strip, row.split("|"))
        assert fen in expected and fen not in seen
        seen.add(fen)
        length, is_quick = expected[fen]
        board = chess.Board(fen)
        corner_task = is_quick
        assert board.is_valid() and board.turn == chess.WHITE
        if fen == example_fen:
            assert length == longest and not is_quick
            example = chess.pgn.Game.from_board(board)
            example.headers.update({
                "Event": "Quarter-board longest permitted line: 33 White moves",
                "Date": "2026.10.03",
                "Site": "krk_multi quarter-free-worst; independently replayed",
                "White": "A longest permitted instruction choice at each turn",
                "Black": "A longest legal defence at each turn",
                "Result": "1-0",
                "Annotator": "Quarter instructions SHA256 " + hashlib.sha256((ROOT / "src/quarter/instructions.rs").read_bytes().replace(b"\r\n", b"\n")).hexdigest() + "; replay verified in python-chess",
            })
            node = example
        plies = text.split()
        assert len(plies) == 2*length-1, (fen, length, len(plies))
        for uci in plies:
            move = chess.Move.from_uci(uci)
            assert move in board.legal_moves, (fen, uci, board.fen())
            if board.turn == chess.WHITE:
                k, r, b = board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK)
                pair = (move.to_square if move.from_square == k else k,
                        move.to_square if move.from_square == r else r)
                if not corner_task:
                    rule, allowed = reference(k, r, b)
                    if rule in ("CC", "BC"):
                        corner_task = True
                allowed = shortest(k, r, b)[1] if corner_task else allowed
                assert pair in allowed, (fen, uci, "not an allowed move")
            if fen == example_fen:
                node = node.add_variation(move)
                if board.turn == chess.WHITE:
                    node.comment = "Corner mating task" if corner_task else reference(k, r, b)[0]
            board.push(move)
        assert board.is_checkmate() and board.halfmove_clock < 100
        counts["Quick" if is_quick else "ordinary"] += 1
    assert seen == set(expected)
    assert example is not None
    (ROOT / "review/quarter-q123-longest-example.pgn").write_text(str(example)+"\n")
    print(f"PASS python-chess complete longest-line replay: {dict(counts)}; all {sum(v == longest for v, q in expected.values() if not q)} maximum-length roots; longest {longest}")


if __name__ == "__main__":
    main()
