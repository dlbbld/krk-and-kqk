"""Reanalysis R6: reachability of situations named in the stage-one findings
(reading.md F1, F3-F7, F12) and of "already on target" / "goal reached by
Black's reply" cases, over every node reachable from every start under the
frozen selector (all White candidates, all Black replies).  Counts are of
distinct reachable nodes (union over all starts, deduplicated globally per
(board, memory)) and of starts that can reach them.  Separate from the
measurement; it changes no result.

  PYTHONPATH=<python-chess> python3 -u /work/stage2/reanalysis/scan_stage1_findings.py --workers 8
"""
import argparse
import collections
import json
import multiprocessing as mp
import sys
import time

import chess

sys.path.insert(0, '/work/stage2/reanalysis')
import independent_check as ic  # noqa: E402

km = None


def init():
    global km
    ic.load()
    km = ic.km


def props_white(board, st, cands):
    out = []
    wk, rook, bk = km.men(board)
    sel = cands[0].rule
    nxt = st.next
    if sel == 'B4':
        out.append('B4 played')
        if nxt == ('rule', 'B1'):
            out.append('B4 played again after B4 continuation (F1 situation)')
    if nxt == ('rule', 'B1') and sel in ('B2', 'B3'):
        out.append('after B4 + Black reply without cage: ' + sel + ' supplied the move (F1 resolved by B2/B3)')
    if sel == 'R2 step 2':
        out.append('R2 step 2 played')
    if sel in ('C2', 'B2', 'B3'):
        for c in cands:
            b2 = board.copy(stack=False)
            b2.push(c.move)
            if b2.is_stalemate():
                out.append(sel + ' candidate is stalemate (F5)')
            if b2.is_checkmate():
                out.append(sel + ' candidate is checkmate')
    if st.fin is not None and sel[:2] in ('FR', 'FF'):
        fin = st.fin
        if wk == fin.fkt and rook != fin.frt:
            out.append('phase four: king already on final king target, rook not on final rook target (F7)')
            if sel in ('FR4', 'FF4', 'FR5', 'FF5'):
                if any(c.move.to_square != fin.fkt for c in cands):
                    out.append(f'phase four: {sel} moves king OFF the final king target (F7)')
        if rook == fin.frt and wk != fin.fkt:
            out.append('phase four: rook already on final rook target, king not on final king target')
    if nxt[0] == 'enter' and nxt[1] == 4 and st.fin is not None:
        cg = km.the_cage(board)
        if cg is not None and len(cg.kinds()) == 2:
            out.append('phase four entry with a cage both one-rank and one-file (F3)')
    if sel in ('MR1', 'MF1', 'MR2', 'MF2') and nxt[0] == 'enter':
        out.append('phase five entered via entry check (target cage present on arrival)')
    if sel in ('MR1', 'MF1', 'MR2', 'MF2') and nxt[0] == 'rule':
        out.append('phase five reached by FR3/FF3 "continue with ' + nxt[1] + '"')
    if nxt[0] == 'enter' and sel[0] in 'MF' and nxt[1] == 3:
        out.append('told to proceed to phase three, phase three skipped (one-line cage already)')
    if sel in ('Z1', 'C1', 'B1'):
        out.append(f'mating task started by {sel}; first-move choices {len(cands)}')
    return out


def explore(fens):
    nodes = {}
    keys = []
    kids = []
    props = []
    roots = []

    def nid(k):
        i = nodes.get(k)
        if i is None:
            i = len(keys)
            nodes[k] = i
            keys.append(k)
            kids.append(None)
            props.append(())
        return i

    for fen in fens:
        roots.append(nid(('W', chess.Board(fen).board_fen(), km.State())))
    stack = list(roots)
    while stack:
        i = stack.pop()
        if kids[i] is not None:
            continue
        k = keys[i]
        ch = []
        if k[0] == 'W':
            board = chess.Board(k[1] + ' w - - 0 1')
            st = k[2]
            if len(board.piece_map()) == 3:
                cands = km.candidates(board, st)      # full-v1 / R3: never raises
                props[i] = props[i] + tuple(props_white(board, st, cands))
                for c in cands:
                    b2 = board.copy(stack=False)
                    b2.push(c.move)
                    ch.append(nid(('B', b2.board_fen(), c.state, c.cont, c.rule)))
        else:
            board = chess.Board(k[1] + ' b - - 0 1')
            _, _, cst, cont, rule = k
            if not board.is_game_over():
                class C:
                    pass
                cv = C()
                cv.state, cv.cont, cv.rule = cst, cont, rule
                for m in board.legal_moves:
                    b3 = board.copy(stack=False)
                    b3.push(m)
                    if cont == ('b4cond',):
                        p = 'B4 conditional: cage after Black reply -> phase three' if km.the_cage(b3) is not None \
                            else 'B4 conditional: no cage after Black reply -> continue with B1'
                    else:
                        p = None
                    st2 = km.after_black(b3, cv) if len(b3.piece_map()) == 3 else None
                    j = nid(('W', b3.board_fen(), st2))
                    if p:
                        props[j] = props[j] + (p,) if p not in props[j] else props[j]
                    ch.append(j)
        kids[i] = ch
        stack.extend(c for c in ch if kids[c] is None)
    # starts reaching each property (union over reachable nodes; DAG verified by R3)
    per_start = collections.Counter()
    for r in roots:
        seen = {r}
        st = [r]
        ps = set()
        while st:
            v = st.pop()
            ps.update(props[v])
            for c in kids[v]:
                if c not in seen:
                    seen.add(c)
                    st.append(c)
        per_start.update(ps)
    node_props = {}
    for i, k in enumerate(keys):
        for p in props[i]:
            node_props.setdefault(p, {})[(k[1], repr(k[2]))] = None
    return per_start, {p: list(v) for p, v in node_props.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--out', default='/work/stage2/reanalysis/scan_stage1_findings.json')
    a = ap.parse_args()
    t0 = time.time()
    print(f'[{time.strftime("%Y-%m-%dT%H:%M:%S%z")}] start', flush=True)
    chunks = collections.defaultdict(list)
    for bk, wk, fen in ic.starts():
        chunks[(bk, wk)].append(fen)
    tasks = sorted(chunks.values(), key=len, reverse=True)
    starts = collections.Counter()
    nodes = {}
    with mp.get_context('fork').Pool(a.workers, initializer=init) as pool:
        for n, (ps, npx) in enumerate(pool.imap_unordered(explore, tasks), 1):
            starts.update(ps)
            for p, lst in npx.items():
                d = nodes.setdefault(p, {})
                for x in lst:
                    if len(d) < 2_000_000:
                        d[tuple(x)] = None
            if n % 400 == 0:
                print(f'[{time.time() - t0:6.0f}s] chunks {n}/{len(tasks)}', flush=True)
    res = {}
    for p in sorted(set(starts) | set(nodes)):
        ex = next(iter(nodes.get(p, {})), None)
        res[p] = dict(starts=starts[p], distinct_nodes=len(nodes.get(p, {})), example=ex)
        print(f'{starts[p]:7d} starts {len(nodes.get(p, {})):7d} nodes  {p}   e.g. {ex}', flush=True)
    json.dump(res, open(a.out, 'w'), indent=1)
    print(f'[{time.strftime("%Y-%m-%dT%H:%M:%S%z")}] end; {time.time() - t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
