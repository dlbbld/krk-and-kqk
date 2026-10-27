"""Independent derivation of the number of starts (no python-chess).

A start: White king, White rook, Black king on distinct squares, kings not
adjacent, White to move, so Black's king must not be attacked by the rook
(rook on Black's rank or file with no piece - only the White king can
block - strictly between).  Castling/en passant impossible; clock zero.
"""
def adj(a, b):
    return max(abs(a % 8 - b % 8), abs(a // 8 - b // 8)) <= 1


def rook_attacks(r, t, block):
    rf, rr, tf, tr = r % 8, r // 8, t % 8, t // 8
    if rf != tf and rr != tr:
        return False
    df = (tf > rf) - (tf < rf)
    dr = (tr > rr) - (tr < rr)
    f, k = rf + df, rr + dr
    while (f, k) != (tf, tr):
        if f + 8 * k == block:
            return False
        f, k = f + df, k + dr
    return True


n = 0
by_kings = 0
for wk in range(64):
    for bk in range(64):
        if wk == bk or adj(wk, bk):
            continue
        by_kings += 1
        for r in range(64):
            if r in (wk, bk):
                continue
            if rook_attacks(r, bk, wk):
                continue
            n += 1
print('king placements (distinct, non-adjacent):', by_kings)
print('legal starts (White to move):', n)
