#!/usr/bin/env python3
"""Q1's third move: which edge line is mate?  (review01 finding 2)

Independent check of the ambiguity the review found.  The 48 roots of Q1's shape
are built here from the geometry of the shape itself and the eight symmetries -
not read from `krk_multi`, not using this repository's frame transforms, cage
recognition or move generation.  Legality and mate are python-chess's.

For each root it plays Q1's series, asserts Black is forced at each of the first
two replies, and then compares the two readings of "move the rook onto the black
king's line, at the edge":

  * the line the kings do NOT share  - the intended one; must be mate;
  * the line the kings DO share      - the other reading.

    .venv/bin/python review-process/q1_edge_line_check.py
"""
import sys

import chess


def frames():
    for flip_file in (False, True):
        for flip_rank in (False, True):
            for swap in (False, True):
                yield flip_file, flip_rank, swap


def xf(f, r, ff, fr, sw):
    if sw:
        f, r = r, f
    if ff:
        f = 7 - f
    if fr:
        r = 7 - r
    return chess.square(f, r)


def roots():
    """The shape: the black king in a corner, our king two squares from it along
    the corner's line, the rook on the line beside that one, level with our king
    or further from the corner.  Canonically: bk a1, wk a3, rook b3..b8."""
    out = set()
    for ff, fr, sw in frames():
        for rank in range(2, 8):
            out.add((xf(0, 2, ff, fr, sw), xf(1, rank, ff, fr, sw), xf(0, 0, ff, fr, sw)))
    return sorted(out)


def board_of(wk, wr, bk):
    b = chess.Board(None)
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = chess.WHITE
    return b


def series(wk, wr, bk):
    """Q1's three destinations, and the other reading of the third."""
    kf, bf = chess.square_file(wk), chess.square_file(bk)
    br = chess.square_rank(bk)
    rf, rr = chess.square_file(wr), chess.square_rank(wr)
    if kf == bf:                       # the kings share a FILE; the rook travels its rank
        away = 1 if rf > bf else -1
        first, second = chess.square(bf + 3 * away, rr), chess.square(bf + 2 * away, rr)
        mate = chess.square(bf + 2 * away, br)          # the black king's RANK
        other = chess.square(bf, rr)                    # the black king's FILE
    else:                              # the kings share a RANK; the rook travels its file
        away = 1 if rr > br else -1
        first, second = chess.square(rf, br + 3 * away), chess.square(rf, br + 2 * away)
        mate = chess.square(bf, br + 2 * away)          # the black king's FILE
        other = chess.square(rf, br)                    # the black king's RANK
    return first, second, mate, other


def main():
    rs = roots()
    if len(rs) != 48:
        sys.exit(f"expected 48 roots of the shape, built {len(rs)}")
    mates = forced = legal_not_mate = illegal = 0
    for wk, wr, bk in rs:
        b = board_of(wk, wr, bk)
        if not b.is_valid():
            sys.exit(f"not a legal position: {b.fen()}")
        first, second, mate_to, other_to = series(wk, wr, bk)
        for dest in (first, second):
            mv = chess.Move(next(iter(b.pieces(chess.ROOK, chess.WHITE))), dest)
            if mv not in b.legal_moves:
                sys.exit(f"the series move {mv} is not legal at {b.fen()}")
            b.push(mv)
            replies = list(b.legal_moves)
            if len(replies) != 1:
                sys.exit(f"Black has {len(replies)} replies at {b.fen()}, not one")
            forced += 1
            b.push(replies[0])
        rook = next(iter(b.pieces(chess.ROOK, chess.WHITE)))
        intended = chess.Move(rook, mate_to)
        if intended not in b.legal_moves:
            sys.exit(f"the mating move {intended} is not legal at {b.fen()}")
        t = b.copy()
        t.push(intended)
        if not t.is_checkmate():
            sys.exit(f"the intended third move is not mate at {b.fen()}")
        mates += 1
        alt = chess.Move(rook, other_to)
        if alt not in b.legal_moves:
            illegal += 1
        else:
            t2 = b.copy()
            t2.push(alt)
            if t2.is_checkmate():
                sys.exit(f"the other edge line also mates at {b.fen()} - the ambiguity would be harmless")
            legal_not_mate += 1
    print(f"roots of the shape                                     {len(rs)}")
    print(f"forced Black replies (two per root)                    {forced}")
    print(f"the intended third move mates                          {mates}")
    print(f"the other edge line is legal but NOT mate              {legal_not_mate}")
    print(f"the other edge line is illegal                         {illegal}")
    if (mates, legal_not_mate + illegal) != (48, 48):
        sys.exit("unexpected totals")
    print("review01 finding 2 reproduced: the last step must name the line the kings do not share")


if __name__ == "__main__":
    main()
