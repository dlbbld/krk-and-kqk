"""Preliminary tree-size probe. Not the measurement harness.

Counts legal KQK starts and samples how fast a full candidate tree grows.
"""

from __future__ import annotations

import time
from collections import Counter

import chess

from kqk_half_board import Memory, select_moves


def king_dist(a: int, b: int) -> int:
    return max(abs(a % 8 - b % 8), abs(a // 8 - b // 8))


def queen_attacks(wq: int, bk: int, wk: int) -> bool:
    wf, wr = wq % 8, wq // 8
    bf, br = bk % 8, bk // 8
    df, dr = bf - wf, br - wr
    if df == 0 and dr == 0:
        return False
    if df != 0 and dr != 0 and abs(df) != abs(dr):
        return False
    step_f = 0 if df == 0 else (1 if df > 0 else -1)
    step_r = 0 if dr == 0 else (1 if dr > 0 else -1)
    file_i, rank_i = wf + step_f, wr + step_r
    while (file_i, rank_i) != (bf, br):
        if file_i + rank_i * 8 == wk:
            return False
        file_i += step_f
        rank_i += step_r
    return True


def geometric_legal(wk: int, wq: int, bk: int) -> bool:
    return king_dist(wk, bk) >= 2 and not queen_attacks(wq, bk, wk)


def empty_board(wk: int, wq: int, bk: int) -> chess.Board:
    board = chess.Board(None)
    board.set_piece_at(wk, chess.Piece.from_symbol("K"))
    board.set_piece_at(wq, chess.Piece.from_symbol("Q"))
    board.set_piece_at(bk, chess.Piece.from_symbol("k"))
    board.turn = chess.WHITE
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1
    return board


def main() -> None:
    started = time.strftime("%Y-%m-%d %H:%M:%S")
    print("probe start", started, flush=True)
    geo = 0
    valid = 0
    both = 0
    mismatch = 0
    positions: list[tuple[int, int, int]] = []
    for wk in range(64):
        for bk in range(64):
            if bk == wk:
                continue
            for wq in range(64):
                if wq in (wk, bk):
                    continue
                g = geometric_legal(wk, wq, bk)
                board = empty_board(wk, wq, bk)
                v = board.is_valid()
                if g:
                    geo += 1
                if v:
                    valid += 1
                    positions.append((wk, wq, bk))
                if g and v:
                    both += 1
                if g != v:
                    mismatch += 1
                    if mismatch <= 5:
                        print("mismatch", board.fen(), board.status(), "geo", g, "valid", v, flush=True)
    print(
        f"placements {64*63*62} geometric {geo} is_valid {valid} both {both} mismatch {mismatch}",
        flush=True,
    )

    counts: Counter[int] = Counter()
    rules: Counter[str] = Counter()
    widest: tuple[int, str] = (0, "")
    cache: dict[tuple, list] = {}

    def candidates(wk: int, wq: int, bk: int, memory: Memory):
        key = (wk, wq, bk, memory.next_rule, memory.direction, memory.corner)
        hit = cache.get(key)
        if hit is None:
            board = empty_board(wk, wq, bk)
            hit = select_moves(board, memory)
            cache[key] = hit
        return hit

    for wk, wq, bk in positions:
        found = candidates(wk, wq, bk, Memory())
        counts[len(found)] += 1
        if found:
            rules[found[0].rule.split("->")[0]] += 1
        if len(found) > widest[0]:
            widest = (len(found), empty_board(wk, wq, bk).fen())
    print("candidate histogram", dict(sorted(counts.items())), flush=True)
    print("widest", widest, flush=True)
    print("rule families", rules.most_common(), flush=True)

    # Expand a few trees until a node budget, counting white decisions.
    samples = []
    # widest, a corner, and five spread across the list
    samples.append(widest[1])
    samples.append("k7/2Q5/8/8/8/8/4K3/8 w - - 0 1")
    step = max(1, len(positions) // 5)
    for index in range(0, len(positions), step):
        wk, wq, bk = positions[index]
        samples.append(empty_board(wk, wq, bk).fen())

    for fen in samples:
        nodes = 0
        budget = 100_000
        max_white = 0
        truncated = False
        board = chess.Board(fen)

        def walk(memory: Memory, white_moves: int) -> None:
            nonlocal nodes, max_white, truncated
            if truncated or nodes >= budget:
                truncated = True
                return
            nodes += 1
            if white_moves > max_white:
                max_white = white_moves
            wk = board.king(chess.WHITE)
            wq = board.pieces(chess.QUEEN, chess.WHITE)
            bk = board.king(chess.BLACK)
            assert wk is not None and bk is not None and len(wq) == 1
            found = candidates(wk, next(iter(wq)), bk, memory)
            if not found:
                return
            for cand in found:
                move = chess.Move.from_uci(cand.uci)
                board.push(move)
                if board.is_checkmate():
                    board.pop()
                    continue
                replies = list(board.legal_moves)
                if not replies:
                    board.pop()
                    continue
                for reply in replies:
                    board.push(reply)
                    if board.pieces(chess.QUEEN, chess.WHITE):
                        walk(cand.state, white_moves + 1)
                    board.pop()
                    if truncated:
                        break
                board.pop()
                if truncated:
                    break

        t0 = time.perf_counter()
        walk(Memory(), 0)
        dt = time.perf_counter() - t0
        print(
            f"sample nodes {nodes} max_white_depth {max_white} truncated {truncated} "
            f"seconds {dt:.2f} fen {fen}",
            flush=True,
        )

    print("cache entries", len(cache), flush=True)
    print("probe end", time.strftime("%Y-%m-%d %H:%M:%S"), flush=True)


if __name__ == "__main__":
    main()
