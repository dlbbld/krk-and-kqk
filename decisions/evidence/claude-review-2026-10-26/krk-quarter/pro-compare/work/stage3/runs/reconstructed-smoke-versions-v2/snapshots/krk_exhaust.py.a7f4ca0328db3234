"""Exhaustive stage-two measurement driver for the frozen KRK selector.

  PYTHONPATH=/mechanics python3 /work/stage2/harness/krk_exhaust.py \
      --out DIR [--workers N] [--chunk bk|bkwk] [--limit-starts FILE]

Every legal position with White K+R vs Black K, White to move, half-move clock
0, no castling, no en passant is a start (enumerated here with python-chess
validity; cross-checked by count_starts.py).  Starts are split into chunks;
each chunk is explored in its own Graph (so every chunk contains the full
reachable graph of each of its starts), analysed, and discarded.

Outputs in DIR: per_start.jsonl (one record per start, sorted), witnesses.json,
summary.json, chunks.jsonl (per-chunk statistics).  Progress goes to stdout.
"""
import argparse
import json
import multiprocessing as mp
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import chess  # noqa: E402

import exhaust_core as core  # noqa: E402

AD = None


def enumerate_starts():
    out = []
    for wk in chess.SQUARES:
        for bk in chess.SQUARES:
            if bk == wk:
                continue
            for r in chess.SQUARES:
                if r in (wk, bk):
                    continue
                b = chess.Board(None)
                b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                b.set_piece_at(r, chess.Piece(chess.ROOK, chess.WHITE))
                b.turn = chess.WHITE
                b.castling_rights = 0
                b.ep_square = None
                b.halfmove_clock = 0
                b.fullmove_number = 1
                if b.is_valid():
                    out.append(b.fen())
    return out


def init_worker():
    global AD
    import krk_adapter
    AD = krk_adapter.adapter()


def render(g, path, fen, extra=None):
    rows, pgn, end = core.line_to_text(g, path, fen)
    d = dict(start_fen=fen, pgn=pgn, moves=rows, end=end,
             white_moves=sum(1 for r in rows))
    last = path[-1]
    key = g.keys[last]
    d['final_node'] = dict(side=key[0], board=key[1],
                           memory=g.ad.describe_state(key[2]),
                           notes=[(core.FLAG_NAMES[f], r, det) for f, r, det in (g.notes[last] or [])])
    if key[0] == 'B':
        d['final_node']['selecting_rule'] = key[4]
        d['final_node']['cont'] = repr(key[3])
    if len(path) >= 2 and g.keys[path[-2]][0] == 'W':
        a = path[-2]
        d['position_before_last_white_move'] = dict(
            board=g.keys[a][1], memory=g.ad.describe_state(g.keys[a][2]))
    if extra:
        d.update(extra)
    return d


def process_chunk(task):
    cid, items = task
    t0 = time.time()
    g = core.Graph(AD)
    roots = [g.root(fen) for _, fen in items]
    g.explore(roots)
    t1 = time.time()
    g.analyse()
    t2 = time.time()
    recs = []
    for (idx, fen), r in zip(items, roots):
        f = g.flags[r]
        h = g.h[r]
        hW = None if h >= core.INF else h
        fifty = hW is None or hW > core.FIFTY_WHITE_MOVES
        success = (f & core.CHESS_FAILURES) == 0 and not fifty and bool(f & core.MATE)
        recs.append(dict(i=idx, fen=fen, hW=hW, success=success, fifty=fifty,
                         flags=core.flag_list(f), labels=sorted(g.labels_of(g.dflags[r]))))
    # witnesses: first start of the chunk (by index) for every flag and label
    wit = {}
    for (idx, fen), r in sorted(zip(items, roots)):
        f = g.flags[r]
        for bit, name in core.FLAG_NAMES.items():
            if not f & bit or ('flag:' + name) in wit:
                continue
            if bit in (core.REP2, core.REP2_W, core.REP2_B):
                p = g.repetition_witness(r, 2) if bit == core.REP2 else None
                if bit != core.REP2:
                    p = _side_rep_witness(g, r, 2, 'W' if bit == core.REP2_W else 'B')
            elif bit in (core.REP3, core.REP3_W, core.REP3_B):
                p = g.repetition_witness(r, 3) if bit == core.REP3 else None
                if bit != core.REP3:
                    p = _side_rep_witness(g, r, 3, 'W' if bit == core.REP3_W else 'B')
            elif bit == core.FAIL_CYCLE:
                p = g.cycle_witness(r)
            elif bit == core.MATE:
                continue
            else:
                p = g.path_to_own(r, bit)
            if p is not None:
                wit['flag:' + name] = dict(i=idx, **render(g, p, fen))
        for lab in g.labels_of(g.dflags[r]):
            if ('label:' + lab) in wit:
                continue
            p = g.path_to_label(r, lab)
            if p is not None:
                wit['label:' + lab] = dict(i=idx, **render(g, p, fen))
    # longest lines: max hW among successful starts, and among all finite starts
    best_s = max((rc for rc in recs if rc['success']), key=lambda rc: (rc['hW'], -rc['i']), default=None)
    best_any = max((rc for rc in recs if rc['hW'] is not None), key=lambda rc: (rc['hW'], -rc['i']), default=None)
    rootmap = {idx: r for (idx, _), r in zip(items, roots)}
    for tag, rc in (('longest_success', best_s), ('longest_any', best_any)):
        if rc is not None:
            p = g.longest_path(rootmap[rc['i']])
            if p is not None:
                wit[tag] = dict(i=rc['i'], hW=rc['hW'], **render(g, p, rc['fen']))
    fifty = [rc for rc in recs if rc['fifty']]
    if fifty:
        rc = min(fifty, key=lambda rc: rc['i'])
        p = g.longest_path(rootmap[rc['i']])
        if p is not None:
            wit['fifty'] = dict(i=rc['i'], hW=rc['hW'], **render(g, p, rc['fen']))
    nodecount = {}
    for i, k in enumerate(g.keys):
        nodecount[k[0]] = nodecount.get(k[0], 0) + 1
    own_counts = {}
    for i in range(len(g.keys)):
        for f, r, _ in (g.notes[i] or []):
            lab = g.dlabel(f, r)
            own_counts[lab] = own_counts.get(lab, 0) + 1
    stats = dict(chunk=cid, starts=len(items), nodes=len(g.keys), W=nodecount.get('W', 0),
                 B=nodecount.get('B', 0), multi_groups=g.multi_groups, rep_pairs=g.rep_pairs,
                 cyclic_components=sum(g.cyclic_comp), explore_s=round(t1 - t0, 2),
                 analyse_s=round(t2 - t1, 2), total_s=round(time.time() - t0, 2),
                 node_findings=own_counts)
    return cid, recs, wit, stats


def _side_rep_witness(g, r, times, side):
    bit = (core.REP3_W if side == 'W' else core.REP3_B) if times == 3 else \
          (core.REP2_W if side == 'W' else core.REP2_B)
    p = g.path_to_own(r, bit)
    if p is None:
        return None
    u = p[-1]
    pk = core.pos_key(g.keys[u][1], g.keys[u][0] == 'W')
    same = lambda v: core.pos_key(g.keys[v][1], g.keys[v][0] == 'W') == pk
    for step in range(times - 1):
        cur = p[-1]
        if times == 3 and step == 0:
            nxt = g._bfs(cur, lambda v: same(v) and (g.rep_own[v] & core.REP2), False)
        else:
            nxt = g._bfs(cur, same, False)
        if nxt is None:
            loop = g.cycle_witness(cur)
            return p + (loop[1:] if loop else [])
        p += nxt[1:]
    return p


def chunk_starts(fens, mode):
    chunks = {}
    for i, fen in enumerate(fens):
        b = chess.Board(fen)
        bk = b.king(chess.BLACK)
        wk = b.king(chess.WHITE)
        key = bk if mode == 'bk' else (bk, wk)
        chunks.setdefault(key, []).append((i, fen))
    return [(str(k), v) for k, v in sorted(chunks.items(), key=lambda kv: str(kv[0]))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=max(1, os.cpu_count() - 2))
    ap.add_argument('--chunk', choices=['bk', 'bkwk'], default='bkwk')
    ap.add_argument('--limit-starts', help='file with start indices (smoke runs only)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=False)
    t0 = time.time()
    print(f'[{time.strftime("%Y-%m-%dT%H:%M:%S%z")}] start; python {sys.version.split()[0]}; '
          f'chess {chess.__version__}; workers {a.workers}; chunk {a.chunk}', flush=True)
    fens = enumerate_starts()
    print(f'enumerated starts: {len(fens)}', flush=True)
    chunks = chunk_starts(fens, a.chunk)
    if a.limit_starts:
        keep = set(int(x) for x in open(a.limit_starts).read().split())
        chunks = [(c, [it for it in v if it[0] in keep]) for c, v in chunks]
        chunks = [(c, v) for c, v in chunks if v]
        print(f'LIMITED RUN: {sum(len(v) for _, v in chunks)} starts in {len(chunks)} chunks', flush=True)
    total = sum(len(v) for _, v in chunks)
    # big chunks first for load balance
    order = sorted(chunks, key=lambda cv: -len(cv[1]))
    recs_all, wit_all = [], {}
    done = 0
    ctx = mp.get_context('fork')
    with open(os.path.join(a.out, 'chunks.jsonl'), 'w') as cf, \
            ctx.Pool(a.workers, initializer=init_worker) as pool:
        for cid, recs, wit, stats in pool.imap_unordered(process_chunk, order):
            recs_all.extend(recs)
            done += len(recs)
            for k, w in wit.items():
                old = wit_all.get(k)
                if k.startswith('longest'):
                    better = old is None or (w['hW'], -w['i']) > (old['hW'], -old['i'])
                else:
                    better = old is None or w['i'] < old['i']
                if better:
                    wit_all[k] = w
            cf.write(json.dumps(stats) + '\n')
            cf.flush()
            nf = sum(1 for r in recs if not r['success'])
            print(f'[{time.time() - t0:8.0f}s] chunk {cid}: {stats["starts"]} starts, '
                  f'{stats["nodes"]} nodes, {stats["total_s"]}s, non-success {nf}; '
                  f'progress {done}/{total}', flush=True)
    recs_all.sort(key=lambda r: r['i'])
    with open(os.path.join(a.out, 'per_start.jsonl'), 'w') as f:
        for r in recs_all:
            f.write(json.dumps(r) + '\n')
    with open(os.path.join(a.out, 'witnesses.json'), 'w') as f:
        json.dump(wit_all, f, indent=1)
    summary = summarise(recs_all, len(fens), total, a)
    summary['elapsed_s'] = round(time.time() - t0, 1)
    with open(os.path.join(a.out, 'summary.json'), 'w') as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1), flush=True)
    print(f'[{time.strftime("%Y-%m-%dT%H:%M:%S%z")}] end', flush=True)


def summarise(recs, n_enum, n_run, a):
    s = dict(enumerated_starts=n_enum, examined_starts=len(recs),
             limited_run=bool(a.limit_starts))
    s['complete'] = (len(recs) == n_enum) and not a.limit_starts
    succ = [r for r in recs if r['success']]
    s['success_starts'] = len(succ)
    flags = {}
    labels = {}
    for r in recs:
        for x in r['flags']:
            flags[x] = flags.get(x, 0) + 1
        for x in r['labels']:
            labels[x] = labels.get(x, 0) + 1
        if r['fifty']:
            flags['fifty_move_limit_exceeded'] = flags.get('fifty_move_limit_exceeded', 0) + 1
    s['starts_per_flag'] = dict(sorted(flags.items()))
    s['starts_per_label'] = dict(sorted(labels.items()))
    all_ok = s['complete'] and len(succ) == len(recs)
    hs = [r['hW'] for r in succ]
    s['all_start_max_L'] = max(hs) if all_ok else None
    s['all_start_mean_L'] = (sum(hs) / len(hs)) if all_ok else None
    s['success_cohort'] = dict(denominator=len(succ), max_L=max(hs) if hs else None,
                               mean_L=(sum(hs) / len(hs)) if hs else None)
    dist = {}
    for h in hs:
        dist[h] = dist.get(h, 0) + 1
    s['success_L_distribution'] = dict(sorted(dist.items()))
    return s


if __name__ == '__main__':
    main()
