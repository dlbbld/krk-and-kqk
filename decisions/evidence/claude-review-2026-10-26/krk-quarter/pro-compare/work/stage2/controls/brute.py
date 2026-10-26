"""Brute-force path enumerator (controls only): walks every individual game
path with its full board history, no memoisation, and counts occurrences of
each position (board + side to move) along the path.  Used to cross-check
the graph analysis of exhaust_core on small control graphs.
"""
import chess


def enumerate_paths(ad, fen, max_ply=200):
    """Return dict with per-start results computed path by path."""
    res = dict(paths=0, terminals={}, max_white=0, rep2_W=False, rep2_B=False,
               rep3_W=False, rep3_B=False, first3_sides=set(), cutoff=False,
               all_mate=True, fifty=False, gaps=0, errors=0)
    board = chess.Board(fen)
    start_key = board.board_fen() + ' w'

    def rec(board, state, counts, wmoves, ply, first3):
        if ply > max_ply:
            res['cutoff'] = True
            res['all_mate'] = False
            finish('cutoff', wmoves, counts, first3)
            return
        # White to move
        if ad.material_lost(board):
            finish('material_lost', wmoves, counts, first3)
            return
        try:
            cands = list(ad.candidates(board, state))
        except ad.gap_exceptions:
            res['gaps'] += 1
            finish('gap', wmoves, counts, first3)
            return
        except Exception:
            res['errors'] += 1
            finish('error', wmoves, counts, first3)
            return
        if not cands:
            finish('empty', wmoves, counts, first3)
            return
        for c in cands:
            if c.move not in board.legal_moves:
                finish('illegal', wmoves, counts, first3)
                continue
            b2 = board.copy(stack=False)
            b2.push(c.move)
            k = b2.board_fen() + ' b'
            counts[k] = counts.get(k, 0) + 1
            f3 = first3 or ('B' if counts[k] == 3 else None)
            if b2.is_checkmate():
                finish('mate', wmoves + 1, counts, f3)
            elif b2.is_stalemate():
                finish('stalemate', wmoves + 1, counts, f3)
            else:
                for m in b2.legal_moves:
                    b3 = b2.copy(stack=False)
                    b3.push(m)
                    k3 = b3.board_fen() + ' w'
                    counts[k3] = counts.get(k3, 0) + 1
                    g3 = f3 or ('W' if counts[k3] == 3 else None)
                    if ad.material_lost(b3):
                        finish('material_lost', wmoves + 1, counts, g3)
                    else:
                        st2 = ad.after_black(b3, c)
                        rec(b3, st2, counts, wmoves + 1, ply + 2, g3)
                    counts[k3] -= 1
            counts[k] -= 1

    def finish(kind, wmoves, counts, first3):
        res['paths'] += 1
        res['terminals'][kind] = res['terminals'].get(kind, 0) + 1
        if kind != 'mate':
            res['all_mate'] = False
        res['max_white'] = max(res['max_white'], wmoves)
        if wmoves > 50:
            res['fifty'] = True
        for k, n in counts.items():
            side = k[-1].upper()
            if n >= 2:
                res['rep2_' + side] = True
            if n >= 3:
                res['rep3_' + side] = True
        if first3:
            res['first3_sides'].add(first3)

    rec(board, ad.initial_state(), {start_key: 1}, 0, 0, None)
    res['first3_sides'] = sorted(res['first3_sides'])
    return res
