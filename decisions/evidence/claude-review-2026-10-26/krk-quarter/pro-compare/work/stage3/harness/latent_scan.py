"""Latent-difference scan on CONSTRUCTED memories (not the reachable domain).

S1  every legal White-to-move board: my selector with memory next=('enter', 1)
    (phase-entry dispatch from phase one, i.e. without phase zero) vs the
    author's ordinary Play (no flags; position dispatch). Same rule label
    mapping as compare_paired.py.
S2  every legal board where the author's ordinary dispatch selects R2 step 1:
    for each step-1 move and each legal Black reply, my R2 step 2
    (State(next=('r2step2',), corner=<corner of the cage before step 1>))
    vs the author's Play with r2_rook_pending.

Neither selector is modified. Results describe code behaviour on constructed
states; whether such a state is reachable is decided by the paired run only.
Usage: python3 latent_scan.py --oracle BIN --out OUT.json
"""
import argparse
import collections
import hashlib
import importlib.util
import json
import os
import sys

import chess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_paired as cp  # noqa: E402  (same Oracle, label mapping, selector load)

km = cp.km


def mine_out(board, st):
    try:
        cs = km.candidates(board, st)
        return cs[0].rule, sorted(c.move.uci() for c in cs), None
    except km.InstructionGap as e:
        return 'GAP:' + e.rule, [], str(e)


def author_out(orc, pid, board):
    wk, rk, bk = km.men(board)
    rule, mv, npid = orc.white(pid, wk, rk, bk)
    ms = sorted((chess.Move(wk, nk) if nk != wk else chess.Move(rk, nr)).uci() for nk, nr in mv)
    return rule, ms, npid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--oracle', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    me = os.path.abspath(__file__)
    orc = cp.Oracle(a.oracle)
    res = {'harness_sha256': hashlib.sha256(open(me, 'rb').read()).hexdigest(),
           'compare_paired_sha256': cp.sha256(cp.__file__),
           'selector_sha256': cp.sha256(cp.SELECTOR), 'author_build_id': orc.build_id()}
    boards = []
    for k in range(64):
        for r in range(64):
            for b in range(64):
                if len({k, r, b}) < 3:
                    continue
                bd = chess.Board(None)
                bd.set_piece_at(k, chess.Piece(chess.KING, chess.WHITE))
                bd.set_piece_at(r, chess.Piece(chess.ROOK, chess.WHITE))
                bd.set_piece_at(b, chess.Piece(chess.KING, chess.BLACK))
                if bd.is_valid():
                    boards.append(bd)
    # ordinary author Play: Play::new at a board that is not a phase-zero picture
    ordinary = None
    for bd in boards:
        wk, rk, bk = km.men(bd)
        pid = orc.new(wk, rk, bk)
        if cp.author_class(cp.author_flags(orc.debug[pid])) == 'ORD':
            ordinary = pid
            break
    res['author_ordinary_play'] = orc.debug[ordinary]

    # ---- S1
    diff = collections.Counter()
    ex = collections.defaultdict(list)
    r2_boards = []
    for bd in boards:
        mr, mm, gap = mine_out(bd, km.State(next=('enter', 1)))
        ar, am, npid = author_out(orc, ordinary, bd)
        if ar == 'R2':
            r2_boards.append((bd, npid))
        mapped = cp.MINE_TO_AUTHOR_RULE.get(mr, mr)
        if mapped != ar or mm != am:
            key = f'{mr} | {ar}'
            diff[key] += 1
            if len(ex[key]) < 5:
                ex[key].append({'fen': bd.fen(), 'mine_rule': mr, 'mine': mm, 'mine_gap': gap,
                                'author_rule': ar, 'author': am})
    res['S1'] = {'boards': len(boards), 'differing_boards': sum(diff.values()),
                 'by_rule_pair': dict(diff), 'examples': ex}
    print('S1', json.dumps(res['S1']['by_rule_pair']), flush=True)

    # ---- S2
    diff2 = collections.Counter()
    ex2 = collections.defaultdict(list)
    n2 = 0
    for bd, r2pid in r2_boards:
        cg = km.the_cage(bd)
        wk, rk, bk = km.men(bd)
        _, mv, _ = orc.white(ordinary, wk, rk, bk)
        for nk, nr in mv:
            b1 = bd.copy(stack=False)
            b1.push(chess.Move(wk, nk))
            for rep in list(b1.legal_moves):
                if b1.is_capture(rep):
                    continue
                b2 = b1.copy(stack=False)
                b2.push(rep)
                n2 += 1
                st = km.State(next=('r2step2',), corner=cg.corner)
                mr, mm, gap = mine_out(b2, st)
                ar, am, _ = author_out(orc, r2pid, b2)
                mapped = cp.MINE_TO_AUTHOR_RULE.get(mr, mr)
                if mapped != ar or mm != am:
                    key = f'{mr} | {ar}'
                    diff2[key] += 1
                    if len(ex2[key]) < 5:
                        ex2[key].append({'board_before_step1': bd.fen(), 'step1': chess.Move(wk, nk).uci(),
                                         'reply': rep.uci(), 'fen': b2.fen(),
                                         'mine_corner': chess.square_name(cg.corner),
                                         'mine_rule': mr, 'mine': mm, 'mine_gap': gap,
                                         'author_rule': ar, 'author': am})
    res['S2'] = {'r2_step1_boards': len(r2_boards), 'step2_positions': n2,
                 'differing': sum(diff2.values()), 'by_rule_pair': dict(diff2), 'examples': ex2}
    print('S2', json.dumps(res['S2']['by_rule_pair']), flush=True)
    orc.close()
    json.dump(res, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
