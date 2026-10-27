"""Reanalysis R3 (stage-two completion): independent full-domain cross-check of
the coordinator's full-v1 result.

It does not use exhaust_core / krk_adapter / krk_exhaust.  It loads the frozen
selector /work/src/krk_method.py read-only by path, without any hook, and
re-derives with separately written code:

  * the start set (own enumeration, no python-chess validity call);
  * the reachable method graph of every start (all White candidates, all Black
    replies; node = board + full frozen State, as in stage one);
  * terminal kinds, cycles (DFS colouring), the longest line L(s) in White moves;
  * repetition by a *different algorithm* from the harness: dynamic programming
    over the acyclic graph of the maximum number of occurrences of each position
    (board + side to move) on any path from a node; the start counts once;
  * continuation audit: a game-ending White move whose continuation is not the
    mating task or MR1/MF1 ('end');
  * starred-rule audit: several candidates from a starred rule; and a starred
    rule that was consulted, gave nothing and whose move-independent condition
    holds (R3, FR4/FF4, FR5/FF5, MR1/MF1, MR2/MF2), re-derived from the dispatch
    order instead of an observation hook;
  * instruction gaps / other exceptions;
  * sensitivity of reading I6 ("Black's king is confined to two neighbouring
    edge squares"): at every node where the frozen target-cage test holds,
    whether Black's king could also reach a square outside the two squares.

Per start it compares L(s), success, twofold-W/B and threefold with
full-v1/per_start.jsonl.

  PYTHONPATH=<python-chess> python3 -u /work/stage2/reanalysis/independent_check.py \
      --out /work/stage2/reanalysis/independent-v1 --workers 8
"""
import argparse
import collections
import importlib.util
import json
import multiprocessing as mp
import os
import sys
import time

import chess

SRC = '/work/src/krk_method.py'
km = None

STARRED = {'R1', 'R2', 'R2 step 2', 'R3', 'FR1', 'FR2', 'FR3', 'FR4', 'FR5',
           'FF1', 'FF2', 'FF3', 'FF4', 'FF5', 'MR1', 'MR2', 'MF1', 'MF2'}
ORDER = {
    0: ['Z1'], 1: ['C1', 'C2', 'C3', 'C4'], 2: ['B1', 'B2', 'B3', 'B4'],
    3: ['R1', 'R2', 'R3', 'R4'],
    (4, 'rank'): ['FR1', 'FR2', 'FR3', 'FR4', 'FR5'], (4, 'file'): ['FF1', 'FF2', 'FF3', 'FF4', 'FF5'],
    (5, 'rank'): ['MR1', 'MR2'], (5, 'file'): ['MF1', 'MF2'],
}


def load():
    global km
    spec = importlib.util.spec_from_file_location('krk_method_frozen', SRC)
    km = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(km)


def cheb(a, b):
    return max(abs(a % 8 - b % 8), abs(a // 8 - b // 8))


def starts():
    """Own enumeration: distinct squares, kings not adjacent, Black not in check."""
    out = []
    for wk in range(64):
        for bk in range(64):
            if wk == bk or cheb(wk, bk) <= 1:
                continue
            for r in range(64):
                if r in (wk, bk):
                    continue
                rf, rr, bf, br = r % 8, r // 8, bk % 8, bk // 8
                check = False
                if rf == bf or rr == br:
                    df = (bf > rf) - (bf < rf)
                    dr = (br > rr) - (br < rr)
                    f, k = rf + df, rr + dr
                    check = True
                    while (f, k) != (bf, br):
                        if f + 8 * k == wk:
                            check = False
                            break
                        f, k = f + df, k + dr
                if check:
                    continue
                b = chess.Board(None)
                b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                b.set_piece_at(r, chess.Piece(chess.ROOK, chess.WHITE))
                b.turn = chess.WHITE
                out.append((bk, wk, b.fen()))
    return out


def phase_of(rule):
    return {'Z': 0, 'C': 1, 'B': 2, 'R': 3, 'F': 4, 'M': 5}[rule[0]]


def rule_list(rule, st):
    p = phase_of(rule)
    return ORDER[p] if p <= 3 else ORDER[(p, st.fin.family)]


def starred_condition_holds(board, rule, st):
    """Move-independent stated condition of a starred rule (own code)."""
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    wf, wr, bf, br, rf, rr = wk % 8, wk // 8, bk % 8, bk // 8, rook % 8, rook // 8
    if rule == 'R3':
        # shrink targets: on the rook's file towards Black's rank, on its rank towards Black's file
        ts = []
        if br != rr:
            ts.append(rook + 8 * (1 if br > rr else -1))
        if bf != rf:
            ts.append(rook + (1 if bf > rf else -1))
        return any(cheb(wk, t) == 1 and cheb(bk, t) == 1 for t in ts)
    if rule == 'FR4':
        return wf == bf and abs(wr - br) == 2
    if rule == 'FF4':
        return wr == br and abs(wf - bf) == 2
    if rule in ('FR5', 'FF5'):
        return True
    if rule in ('MR1', 'MF1'):
        return st.fin is not None and bk == st.fin.corner
    if rule in ('MR2', 'MF2'):
        return st.fin is not None and bk == st.fin.other
    return False


def consulted_before(state, sel_rule, cstate):
    """Rules that the frozen dispatch consulted (and found empty) before the
    selected rule, re-derived from the documented order."""
    kind = state.next[0]
    if kind not in ('enter', 'rule'):
        return []
    if sel_rule == 'mating task':
        return []
    if sel_rule == 'R2 step 2':
        return []
    lst = rule_list(sel_rule, cstate)
    if kind == 'rule':
        first = state.next[1]
        if phase_of(first) != phase_of(sel_rule):
            return ['<phase changed unexpectedly>']
        i0 = lst.index(first)
    else:
        i0 = 0
    return lst[i0:lst.index(sel_rule)]


def black_reach(board):
    b = board.copy(stack=False)
    b.turn = chess.BLACK
    return {m.to_square for m in b.legal_moves}


def explore_chunk(items):
    """items: list of start FENs (one (bk, wk) pair).  Returns per-start records
    and chunk statistics."""
    nodes = {}          # key -> idx
    keys = []
    kids = []
    info = []           # per node dict-lite: term kind
    finds = collections.Counter()
    examples = {}
    rule_max = collections.Counter()
    rule_nodes = collections.Counter()
    conf = collections.Counter()

    def nid(k):
        i = nodes.get(k)
        if i is None:
            i = len(keys)
            nodes[k] = i
            keys.append(k)
            kids.append(None)
            info.append(None)
        return i

    def note(kind, k, detail):
        finds[kind] += 1
        examples.setdefault(kind, (k[1], repr(k[2]), detail))

    roots = []
    for fen in items:
        b = chess.Board(fen)
        roots.append(nid(('W', b.board_fen(), km.State())))
    stack = list(roots)
    while stack:
        i = stack.pop()
        if kids[i] is not None:
            continue
        k = keys[i]
        ch = []
        if k[0] == 'W':
            _, bf, st = k
            board = chess.Board(bf + ' w - - 0 1')
            if len(board.piece_map()) < 3:
                info[i] = 'material'
            elif st is None or isinstance(st, tuple):
                info[i] = 'gap'
                note('gap', k, st)
            else:
                try:
                    cands = km.candidates(board, st)
                except km.InstructionGap as g:
                    info[i] = 'gap'
                    note('gap:' + g.rule, k, str(g))
                    cands = None
                except Exception as e:      # noqa: BLE001
                    info[i] = 'error'
                    note('error', k, f'{type(e).__name__}: {e}')
                    cands = None
                if cands is not None:
                    if not cands:
                        info[i] = 'empty'
                        note('empty', k, '')
                    rules = {c.rule for c in cands}
                    if len(rules) > 1:
                        note('several_rules', k, sorted(rules))
                    for r in rules:
                        rule_nodes[r] += 1
                        rule_max[r] = max(rule_max[r], len(cands))
                    sel = cands[0].rule if cands else None
                    if sel in STARRED and len(cands) > 1:
                        note('starred_several:' + sel, k, [c.move.uci() for c in cands])
                    if sel is not None:
                        cst0 = cands[0].state      # holds the finishing squares once fixed
                        for r in consulted_before(st, sel, cst0):
                            if r.startswith('<'):
                                note('dispatch_unexpected', k, (sel, st.next))
                            elif r in STARRED and starred_condition_holds(board, r, cst0):
                                note('starred_none:' + r, k, f'{r} condition holds, no move; {sel} used')
                    # I6 sensitivity at W nodes in phase five
                    if st.fin is not None and km.is_target_cage(board, st.fin):
                        out = black_reach(board) - {st.fin.corner, st.fin.other}
                        conf['W_target_cage'] += 1
                        if out:
                            conf['W_target_cage_black_can_leave'] += 1
                            examples.setdefault('I6_leave_W', (bf, repr(st), sorted(chess.square_name(s) for s in out)))
                    for c in cands:
                        if c.move not in board.legal_moves:
                            note('illegal', k, c.move.uci())
                            continue
                        b2 = board.copy(stack=False)
                        b2.push(c.move)
                        ch.append(nid(('B', b2.board_fen(), c.state, c.cont, c.rule)))
        else:
            _, bf, cst, cont, rule = k
            board = chess.Board(bf + ' b - - 0 1')
            ends = cont[0] in ('task', 'end')
            claims = cont == ('end',) or cont == ('task', 0)
            if cst.fin is not None and km.is_target_cage(board, cst.fin) and rule in ('FR3', 'FF3', 'FR1', 'FF1', 'FR2', 'FF2', 'FR4', 'FF4', 'FR5', 'FF5'):
                out = black_reach(board) - {cst.fin.corner, cst.fin.other}
                conf['B_target_cage_built_by_' + rule] += 1
                if out:
                    conf['B_target_cage_black_can_leave'] += 1
                    examples.setdefault('I6_leave_B', (bf, repr(cst), rule, sorted(chess.square_name(s) for s in out)))
            if board.is_checkmate():
                info[i] = 'mate'
                if not ends:
                    note('continuation_mismatch_mate:' + rule, k, cont)
            elif board.is_stalemate():
                info[i] = 'stalemate'
                note('stalemate:' + rule, k, cont)
                if not ends:
                    note('continuation_mismatch_stalemate:' + rule, k, cont)
            else:
                if claims:
                    note('terminal_claim_false:' + rule, k, cont)
                class C:      # minimal candidate view for after_black
                    pass
                cv = C()
                cv.state, cv.cont, cv.rule = cst, cont, rule
                for m in board.legal_moves:
                    b3 = board.copy(stack=False)
                    b3.push(m)
                    if len(b3.piece_map()) < 3:
                        st2 = None
                    else:
                        try:
                            st2 = km.after_black(b3, cv)
                        except km.InstructionGap as g:
                            st2 = ('gap', g.rule)
                            note('gap_after_black:' + g.rule, k, str(g))
                        except Exception as e:      # noqa: BLE001
                            st2 = ('error', str(e))
                            note('error_after_black', k, str(e))
                    ch.append(nid(('W', b3.board_fen(), st2)))
        kids[i] = ch
        stack.extend(c for c in ch if kids[c] is None)

    n = len(keys)
    # --- topological order by iterative DFS; detect cycles (grey hit)
    colour = [0] * n
    order = []
    cyclic = False
    for r in range(n):
        if colour[r]:
            continue
        colour[r] = 1
        it = [(r, 0)]
        while it:
            v, j = it[-1]
            if j < len(kids[v]):
                it[-1] = (v, j + 1)
                c = kids[v][j]
                if colour[c] == 0:
                    colour[c] = 1
                    it.append((c, 0))
                elif colour[c] == 1:
                    cyclic = True
            else:
                colour[v] = 2
                order.append(v)
                it.pop()
    if cyclic:
        finds['cycle'] += 1
    # order: children before parents (post-order)
    pos = [keys[v][1] + (' w' if keys[v][0] == 'W' else ' b') for v in range(n)]
    cnt = collections.Counter(pos)
    multi = {p for p, c in cnt.items() if c > 1}
    L = [0] * n
    bad = [False] * n       # any non-mate terminal reachable
    occ = [None] * n        # dict position -> max occurrences on a path from v
    for v in order:
        ks = kids[v]
        if not ks:
            L[v] = 0
            bad[v] = info[v] != 'mate'
            d = {}
        else:
            L[v] = max(L[c] for c in ks) + (1 if keys[v][0] == 'W' else 0)
            bad[v] = any(bad[c] for c in ks)
            d = {}
            for c in ks:
                for p, m in occ[c].items():
                    if m > d.get(p, 0):
                        d[p] = m
        if pos[v] in multi:
            d = dict(d)
            d[pos[v]] = d.get(pos[v], 0) + 1
        occ[v] = d
    recs = []
    for fen, r in zip(items, roots):
        mw = max([m for p, m in occ[r].items() if p.endswith(' w')] or [1])
        mb = max([m for p, m in occ[r].items() if p.endswith(' b')] or [1])
        success = (not cyclic) and not bad[r] and mw < 3 and mb < 3 and L[r] <= 50
        recs.append(dict(fen=fen, L=None if cyclic else L[r], success=success,
                         max_occ_w=mw, max_occ_b=mb))
    stats = dict(nodes=n, W=sum(1 for k in keys if k[0] == 'W'),
                 terminals=dict(collections.Counter(x for x in info if x)),
                 findings=dict(finds), examples={k: list(map(str, v)) for k, v in examples.items()},
                 rule_nodes=dict(rule_nodes), rule_max=dict(rule_max), conf=dict(conf),
                 cyclic=cyclic)
    return recs, stats


def worker(task):
    cid, fens = task
    t = time.time()
    recs, stats = explore_chunk(fens)
    stats['chunk'] = cid
    stats['secs'] = round(time.time() - t, 2)
    return recs, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--limit', type=int, default=0, help='only first N chunks (trial)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=False)
    t0 = time.time()
    print(f'[{time.strftime("%Y-%m-%dT%H:%M:%S%z")}] start; python {sys.version.split()[0]}; '
          f'chess {chess.__version__}; workers {a.workers}', flush=True)
    st = starts()
    print('own start enumeration:', len(st), flush=True)
    chunks = collections.defaultdict(list)
    for bk, wk, fen in st:
        chunks[(bk, wk)].append(fen)
    tasks = sorted(chunks.items(), key=lambda kv: -len(kv[1]))
    if a.limit:
        tasks = tasks[:a.limit]
    orig = {}
    for line in open('/work/full-v1/per_start.jsonl'):
        r = json.loads(line)
        orig[r['fen']] = r
    print('full-v1 records:', len(orig), ' enumeration equal to full-v1 start set:',
          set(f for _, _, f in st) == set(orig), flush=True)
    agg = collections.Counter()
    term = collections.Counter()
    rule_nodes = collections.Counter()
    rule_max = collections.Counter()
    conf = collections.Counter()
    examples = {}
    mism = []
    Ls = []
    succ = 0
    nrec = 0
    rep = collections.Counter()
    done = 0
    with mp.get_context('fork').Pool(a.workers, initializer=load) as pool, \
            open(os.path.join(a.out, 'chunks.jsonl'), 'w') as cf:
        for recs, stats in pool.imap_unordered(worker, tasks):
            cf.write(json.dumps(stats, default=str) + '\n')
            agg.update(stats['findings'])
            term.update(stats['terminals'])
            rule_nodes.update(stats['rule_nodes'])
            for r, m in stats['rule_max'].items():
                rule_max[r] = max(rule_max[r], m)
            conf.update(stats['conf'])
            for k, v in stats['examples'].items():
                examples.setdefault(k, v)
            for r in recs:
                nrec += 1
                o = orig.get(r['fen'])
                tw = r['max_occ_w'] >= 2
                tb = r['max_occ_b'] >= 2
                rep['twofold_W'] += tw
                rep['twofold_B'] += tb
                rep['twofold_any'] += tw or tb
                rep['threefold_any'] += r['max_occ_w'] >= 3 or r['max_occ_b'] >= 3
                rep['max_occ_w_' + str(r['max_occ_w'])] += 1
                rep['max_occ_b_' + str(r['max_occ_b'])] += 1
                if r['success']:
                    succ += 1
                    Ls.append(r['L'])
                ok = (o is not None and o['hW'] == r['L'] and o['success'] == r['success']
                      and ('twofold_white_to_move' in o['flags']) == tw
                      and ('twofold_black_to_move' in o['flags']) == tb
                      and ('threefold_claimable' in o['flags']) == (r['max_occ_w'] >= 3 or r['max_occ_b'] >= 3))
                if not ok:
                    mism.append(dict(mine=r, orig=o))
            done += 1
            if done % 200 == 0 or done == len(tasks):
                print(f'[{time.time() - t0:7.0f}s] chunks {done}/{len(tasks)} starts {nrec} '
                      f'mismatches {len(mism)} findings {dict(agg)}', flush=True)
    dist = collections.Counter(Ls)
    summary = dict(
        own_enumerated_starts=len(st), chunks_run=len(tasks), starts_checked=nrec,
        complete=(not a.limit) and nrec == len(st),
        success=succ, max_L=max(Ls) if Ls else None, mean_L=sum(Ls) / len(Ls) if Ls else None,
        L_distribution=dict(sorted(dist.items())),
        repetition=dict(sorted(rep.items())), terminals_node_count_summed_over_chunks=dict(term),
        findings_node_count_summed_over_chunks=dict(agg), finding_examples=examples,
        rule_selected_at_nodes_summed_over_chunks=dict(sorted(rule_nodes.items())),
        rule_max_candidates=dict(sorted(rule_max.items())),
        I6_confinement=dict(conf),
        mismatches_vs_full_v1=len(mism), mismatch_examples=mism[:20],
        elapsed_s=round(time.time() - t0, 1))
    with open(os.path.join(a.out, 'summary.json'), 'w') as f:
        json.dump(summary, f, indent=1, default=str)
    print(json.dumps(summary, indent=1, default=str), flush=True)
    print(f'[{time.strftime("%Y-%m-%dT%H:%M:%S%z")}] end', flush=True)


if __name__ == '__main__':
    main()
