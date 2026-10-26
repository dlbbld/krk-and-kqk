"""Independent derivation of the number of legal starting positions.

Method A: this file's own ray code (no import of src/), counting placements of
White king, White queen and Black king on distinct squares with the kings not
adjacent and Black's king not attacked by the queen (our king may block).
Method B: the frozen mechanics (src/kqk_mechanics.is_legal_white_to_move), as
used by the adapter.
Method C: arithmetic from Method A's per-part counts: all placements minus
adjacent-king placements minus placements with Black in check (non-adjacent kings).
Half-move clock 0, no castling, no en passant, White to move.
"""
import sys


def count_independent():
    total = adjacent = check = 0
    for wk in range(64):
        for bk in range(64):
            if wk == bk:
                continue
            kings_adjacent = max(abs(wk % 8 - bk % 8), abs(wk // 8 - bk // 8)) == 1
            for wq in range(64):
                if wq in (wk, bk):
                    continue
                total += 1
                if kings_adjacent:
                    adjacent += 1
                    continue
                df, dr = bk % 8 - wq % 8, bk // 8 - wq // 8
                if df == 0 or dr == 0 or abs(df) == abs(dr):
                    sf, sr = (df > 0) - (df < 0), (dr > 0) - (dr < 0)
                    f, r, blocked = wq % 8 + sf, wq // 8 + sr, False
                    while (f, r) != (bk % 8, bk // 8):
                        if f + 8 * r == wk:
                            blocked = True
                            break
                        f, r = f + sf, r + sr
                    if not blocked:
                        check += 1
    return total, adjacent, check, total - adjacent - check


def count_frozen_mechanics():
    from kqk_adapter import KQKAdapter
    return len(KQKAdapter.all_start_positions())


if __name__ == "__main__":
    total, adj, chk, legal = count_independent()
    b = count_frozen_mechanics()
    print(f"Method A: placements {total} (= 64*63*62 = {64*63*62}); adjacent kings {adj}; "
          f"Black in check {chk}; legal {legal}")
    print(f"Method B (frozen mechanics): legal {b}")
    print(f"Method C: {total} - {adj} - {chk} = {total - adj - chk}")
    ok = legal == b == total - adj - chk and total == 64 * 63 * 62
    print("AGREE" if ok else "DISAGREE")
    sys.exit(0 if ok else 1)
