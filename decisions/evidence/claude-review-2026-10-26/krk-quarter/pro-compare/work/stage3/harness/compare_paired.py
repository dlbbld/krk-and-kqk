"""Paired exhaustive comparison: frozen independent selector vs author controller.

Comparison harness only (stage three). Neither selector is changed:
  * mine:   /work/src/krk_method.py, loaded read-only by path (no hook);
  * author: /author (krk::quarter::Play), queried through the Rust oracle
            /work/stage3/oracle (public API only; see its main.rs).

A paired state is (board, my memory, author memory).
  White node: (board WTM, my State, author Play id)
  Black node: (board BTM, my candidate memory = (Cand.state, Cand.cont, Cand.rule),
               author Play id after rule_moves)
From every legal start, every White candidate supplied by BOTH sides and every
legal Black reply is explored. A candidate supplied by only one side is recorded
as a mismatch and its subtree is not paired (there is no partner memory).

Memory equivalence (representations differ; see comparison.md):
  class(mine, White node):  next=('task',n) -> QUICK n; ('enter',0) -> QUICK 3 if
      phase-zero entry holds else ORD; ('r2step2',) -> R2PENDING;
      ('only',MR1|MF1) -> FINISH; anything else -> ORD.
  class(mine, Black node):  cont ('task',n) -> QUICK n; ('r2step2',) -> R2PENDING;
      ('only',..) -> FINISH; ('end',), ('enter',k), ('rule',X), ('b4cond',) -> ORD.
  class(author): quick_task -> QUICK quick_remaining; r2_rook_pending -> R2PENDING;
      finish_pending -> FINISH; none -> ORD (several flags -> joined, never equal).
  target memory: my remembered finishing squares (family, target corner, final rook
      target, final king target) vs the squares the author's code derives from the
      position at that turn (push_moves lines 461-474 for F rules; finish_moves
      corner frame for M rules).
Rule labels: author None -> QUICK; mine 'Z1'/'mating task' -> QUICK;
      mine 'R2 step 2' -> R2Rook; other labels identical.

Usage:
  python3 -I compare_paired.py --oracle BIN --out DIR [--starts i,j,..|--limit N]
                               [--states-mode full|mismatch]
"""
import argparse
import collections
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time

import chess

SELECTOR = os.environ.get('KRK_METHOD_PATH', '/work/src/krk_method.py')
_spec = importlib.util.spec_from_file_location('krk_method', SELECTOR)
km = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(km)

SQN = chess.square_name


def sha256(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


# ------------------------------------------------------------------ oracle
class Oracle:
    def __init__(self, binary):
        self.p = subprocess.Popen([binary], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True, bufsize=1)
        self.debug = {}

    def ask(self, line):
        self.p.stdin.write(line + '\n')
        self.p.stdin.flush()
        return self.p.stdout.readline().rstrip('\n')

    def build_id(self):
        return self.ask('I').split()[1]

    def new(self, k, r, b):
        _, pid, dbg = self.ask(f'N {k} {r} {b}').split(' ', 2)
        pid = int(pid)
        self.debug[pid] = dbg
        return pid

    def white(self, pid, k, r, b):
        _, rule, npid, moves = self.ask(f'W {pid} {k} {r} {b}').split(' ')
        npid = int(npid)
        if npid not in self.debug:
            self.debug[npid] = self.ask(f'D {npid}').split(' ', 1)[1]
        mv = [] if moves == '-' else [tuple(int(x) for x in m.split('.'))
                                      for m in moves.split(',')]
        return rule, mv, npid

    def black(self, k, r, b):
        t = self.ask(f'B {k} {r} {b}').split(' ')[1]
        if t == '-':
            return []
        return [(int(s), c == '1') for s, c in (x.split(':') for x in t.split(','))]

    def legal(self, k, r, b):
        return self.ask(f'L {k} {r} {b}') == 'L 1'

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def author_flags(dbg):
    """Parse 'Play { quick_task: false, quick_remaining: 0, r2_rook_pending: ..,
    finish_pending: .. }' into a compact tuple."""
    body = dbg[dbg.index('{') + 1:dbg.rindex('}')]
    d = {}
    for part in body.split(','):
        k, v = part.split(':')
        v = v.strip()
        d[k.strip()] = (v == 'true') if v in ('true', 'false') else int(v)
    return (d['quick_task'], d['quick_remaining'], d['r2_rook_pending'], d['finish_pending'])


def author_class(flags):
    qt, qr, r2, fp = flags
    c = []
    if qt:
        c.append(f'QUICK {qr}')
    if r2:
        c.append('R2PENDING')
    if fp:
        c.append('FINISH')
    return '+'.join(c) if c else 'ORD'


# ------------------------------------------------------------------ mine
def mine_class_w(st, board):
    n = st.next
    if n[0] == 'task':
        return f'QUICK {n[1]}'
    if n == ('enter', 0):
        return 'QUICK 3' if km.entry(board, 0, st) else 'ORD'
    if n[0] == 'r2step2':
        return 'R2PENDING'
    if n[0] == 'only':
        return 'FINISH'
    return 'ORD'


def mine_class_b(cont):
    if cont[0] == 'task':
        return f'QUICK {cont[1]}'
    if cont[0] == 'r2step2':
        return 'R2PENDING'
    if cont[0] == 'only':
        return 'FINISH'
    return 'ORD'


def fin_json(fin):
    if fin is None:
        return None
    return {'family': fin.family, 'corner': SQN(fin.corner), 'frt': SQN(fin.frt),
            'fkt': SQN(fin.fkt), 'other': SQN(fin.other)}


def state_json(st):
    return {'next': list(st.next), 'corner': SQN(st.corner) if st.corner is not None else None,
            'fin': fin_json(st.fin), 'phase': st.phase}


MINE_TO_AUTHOR_RULE = {'Z1': 'QUICK', 'mating task': 'QUICK', 'R2 step 2': 'R2Rook'}


# ------------------------------------------------- author-derived targets
def F(s):
    return s % 8


def Rk(s):
    return s // 8


def sqa(x, y):
    return y * 8 + x


def corner_frame(o, s):
    x, y = F(s), Rk(s)
    return [sqa(x, y), sqa(x, 7 - y), sqa(7 - x, y), sqa(7 - x, 7 - y),
            sqa(y, x), sqa(y, 7 - x), sqa(7 - y, x), sqa(7 - y, 7 - x)][o]


def from_corner_frame(o, s):
    return corner_frame({5: 6, 6: 5}.get(o, o), s)


def author_targets(rule, k, r, b, after_wait):
    """Finishing squares implied by the author's code at this turn, or None."""
    if rule.startswith('FR') or rule.startswith('FF'):
        rank = rule.startswith('FR')
        corner = sqa(0 if F(b) < F(r) else 7, 0 if Rk(b) < Rk(r) else 7)   # quarter.rs 461-464
        dx = 1 if F(corner) == 0 else -1
        dy = 1 if Rk(corner) == 0 else -1
        frt = sqa(F(corner) + dx * (2 if rank else 1), Rk(corner) + dy * (1 if rank else 2))
        fkt = sqa(F(corner) + dx * (1 if rank else 2), Rk(corner) + dy * (2 if rank else 1))
        return {'family': 'rank' if rank else 'file', 'corner': SQN(corner),
                'frt': SQN(frt), 'fkt': SQN(fkt)}
    if rule in ('MR1', 'MR2', 'MF1', 'MF2'):
        for o in range(8):                                                # quarter.rs 617-645
            kf, rf, bf = corner_frame(o, k), corner_frame(o, r), corner_frame(o, b)
            if kf != sqa(1, 2):
                continue
            cont = after_wait and rf == sqa(2, 2) and bf == sqa(0, 0)
            final = rf == sqa(2, 1) and bf in (sqa(0, 0), sqa(1, 0))
            if not cont and not final:
                continue
            corner = from_corner_frame(o, sqa(0, 0))
            rank = Rk(corner) == Rk(from_corner_frame(o, sqa(1, 0)))
            return {'family': 'rank' if rank else 'file', 'corner': SQN(corner),
                    'frt': SQN(from_corner_frame(o, sqa(2, 1))),
                    'fkt': SQN(from_corner_frame(o, sqa(1, 2))),
                    'other': SQN(from_corner_frame(o, sqa(1, 0)))}
        return {'family': None}
    return None


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--oracle', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--starts', default=None)
    ap.add_argument('--limit', type=int, default=None)
    ap.add_argument('--states-mode', choices=['full', 'mismatch'], default='full')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=False)
    t0 = time.time()
    me = os.path.abspath(__file__)
    ident = {'harness': me, 'harness_sha256': sha256(me),
             'oracle_binary': a.oracle, 'oracle_binary_sha256': sha256(a.oracle),
             'selector': SELECTOR, 'selector_sha256': sha256(SELECTOR),
             'python': sys.version.split()[0], 'python_chess': chess.__version__,
             'argv': sys.argv}
    print('identity', json.dumps(ident), flush=True)
    orc = Oracle(a.oracle)
    ident['author_build_id'] = orc.build_id()

    # ---- starts: mine (python-chess validity) vs author (legal_wtm)
    starts = []
    start_mismatch = []
    for k in range(64):
        for r in range(64):
            for b in range(64):
                if len({k, r, b}) < 3:
                    al = orc.legal(k, r, b)
                    if al:
                        start_mismatch.append((k, r, b, 'author legal, squares coincide'))
                    continue
                bd = chess.Board(None)
                bd.set_piece_at(k, chess.Piece(chess.KING, chess.WHITE))
                bd.set_piece_at(r, chess.Piece(chess.ROOK, chess.WHITE))
                bd.set_piece_at(b, chess.Piece(chess.KING, chess.BLACK))
                bd.turn = chess.WHITE
                ml = bd.is_valid()
                al = orc.legal(k, r, b)
                if ml != al:
                    start_mismatch.append((k, r, b, f'mine {ml} author {al}'))
                if ml:
                    starts.append((k, r, b, bd))
    n_enumerated = len(starts)
    if a.starts:
        sel = [int(x) for x in a.starts.split(',')]
        starts = [starts[i] + (i,) for i in sel]
    else:
        starts = [s + (i,) for i, s in enumerate(starts)]
        if a.limit:
            starts = starts[:a.limit]
    print(f'enumerated starts {n_enumerated}; start-set mismatches {len(start_mismatch)}; '
          f'exploring {len(starts)}', flush=True)

    states_f = open(os.path.join(a.out, 'comparison-states.jsonl'), 'w')
    mism_f = open(os.path.join(a.out, 'comparison-mismatches.jsonl'), 'w')

    wid, bid = {}, {}
    w_children, b_children, b_term = [], [], []
    queue = collections.deque()
    C = collections.Counter()
    MK = collections.Counter()
    MK_rules = collections.defaultdict(collections.Counter)
    examples = {}
    rule_pairs = collections.Counter()
    root_ids = []

    def w_intern(board, st, apid):
        key = (board.board_fen(), st, apid)
        i = wid.get(key)
        if i is None:
            i = len(w_children)
            wid[key] = i
            w_children.append(None)
            queue.append(('w', i, board, st, apid))
        return i

    def b_intern(board, cand, apid):
        key = (board.board_fen(), cand.state, cand.cont, cand.rule, apid)
        i = bid.get(key)
        if i is None:
            i = len(b_children)
            bid[key] = i
            b_children.append(None)
            b_term.append(None)
            queue.append(('b', i, board, cand, apid))
        return i

    def emit(rec, kinds, rule_for_kind=''):
        rec['match'] = not kinds
        rec['mismatch_kinds'] = sorted(set(kinds))
        line = json.dumps(rec, separators=(',', ':'))
        if a.states_mode == 'full':
            states_f.write(line + '\n')
        if kinds:
            mism_f.write(line + '\n')
            for kd in set(kinds):
                MK[kd] += 1
                MK_rules[kd][rule_for_kind] += 1
                examples.setdefault(kd, rec)

    for (k, r, b, bd, idx) in starts:
        pid = orc.new(k, r, b)
        root_ids.append((idx, bd.fen(), w_intern(bd, km.State(), pid)))

    last = time.time()
    while queue:
        item = queue.popleft()
        if item[0] == 'w':
            _, i, board, st, apid = item
            C['white_nodes'] += 1
            wk, rk, bk = km.men(board)
            kinds = []
            # mine
            mine_gap = None
            try:
                cands = km.candidates(board, st)
                mrule = cands[0].rule
                if len({c.rule for c in cands}) != 1:
                    kinds.append('mine_several_rules')
            except km.InstructionGap as e:
                cands, mrule, mine_gap = [], 'GAP:' + e.rule, str(e)
            except Exception as e:  # selector error, reported not hidden
                cands, mrule, mine_gap = [], 'ERROR', repr(e)
            mmoves = {c.move.uci(): c for c in cands}
            # author
            a_before = author_flags(orc.debug[apid])
            arule, amv, napid = orc.white(apid, wk, rk, bk)
            a_after = author_flags(orc.debug[napid])
            amoves = {}
            for nk, nr in amv:
                mv = chess.Move(wk, nk) if nk != wk else chess.Move(rk, nr)
                amoves[mv.uci()] = (nk, nr)
            C['white_candidate_sets'] += 1
            C['white_candidates_mine'] += len(mmoves)
            C['white_candidates_author'] += len(amoves)
            mapped = MINE_TO_AUTHOR_RULE.get(mrule, mrule)
            rule_pairs[(mrule, arule)] += 1
            if mine_gap is not None:
                kinds.append('mine_gap_or_error')
            if not amoves:
                kinds.append('author_empty')
            if set(mmoves) != set(amoves):
                kinds.append('white_candidates')
            if mapped != arule:
                kinds.append('white_rule')
            mcw = mine_class_w(st, board)
            acw = author_class(a_before)
            C['white_memory_pairs'] += 1
            if mcw != acw:
                kinds.append('memory_class_white')
            # target memory
            eff_fin = cands[0].state.fin if cands else st.fin
            at = author_targets(arule, wk, rk, bk, a_before[3])
            tgt = None
            if at is not None or eff_fin is not None:
                C['target_memory_compared'] += 1
                mf = fin_json(eff_fin)
                tgt = {'mine': mf, 'author_derived': at}
                if at is None or mf is None or any(mf.get(x) != at.get(x) for x in at):
                    kinds.append('target_memory')
            succ = []
            kids = []
            for u in sorted(set(mmoves) & set(amoves)):
                c = mmoves[u]
                nb = board.copy(stack=False)
                nb.push(c.move)
                mcb = mine_class_b(c.cont)
                acb = author_class(a_after)
                C['successor_memories_white_to_black'] += 1
                ok = mcb == acb
                if not ok:
                    kinds.append('successor_memory_black_node')
                j = b_intern(nb, c, napid)
                kids.append(j)
                succ.append({'move': u, 'mine_rule': c.rule, 'mine_memory': state_json(c.state),
                             'mine_cont': list(c.cont), 'mine_class': mcb,
                             'author_play': napid, 'author_class': acb, 'class_match': ok,
                             'black_node': j})
            w_children[i] = kids
            rec = {'node': f'w{i}', 'side': 'w', 'fen': board.fen(),
                   'mine_memory': state_json(st), 'mine_class': mcw,
                   'author_play': apid, 'author_flags': list(a_before), 'author_class': acw,
                   'mine_rule': mrule, 'author_rule': arule,
                   'mine_candidates': sorted(mmoves), 'author_candidates': sorted(amoves),
                   'successors': succ}
            if mine_gap:
                rec['mine_gap'] = mine_gap
            if tgt:
                rec['target_memory'] = tgt
            emit(rec, kinds, mrule)
        else:
            _, j, board, cand, apid = item
            C['black_nodes'] += 1
            wk, rk, bk = km.men(board)
            kinds = []
            mrep = {m.to_square: board.is_capture(m) for m in board.legal_moves}
            arep = dict(orc.black(wk, rk, bk))
            C['black_reply_sets'] += 1
            C['black_replies_mine'] += len(mrep)
            C['black_replies_author'] += len(arep)
            if mrep != arep:
                kinds.append('black_replies')
            if board.is_checkmate():
                term = 'mate'
            elif board.is_stalemate():
                term = 'stalemate'
            else:
                term = None
            if term:
                C['terminal_' + term] += 1
            acls = author_class(author_flags(orc.debug[apid]))
            succ = []
            kids = []
            for s in sorted(set(mrep) & set(arep)):
                mv = chess.Move(bk, s)
                if mrep[s]:
                    C['rook_captures'] += 1
                    kinds.append('rook_capture_reachable')
                    succ.append({'reply': mv.uci(), 'capture': True})
                    continue
                nb = board.copy(stack=False)
                nb.push(mv)
                C['successor_memories_black_to_white'] += 1
                try:
                    nst = km.after_black(nb, cand)
                    mcw = mine_class_w(nst, nb)
                    nsj = state_json(nst)
                except km.InstructionGap as e:
                    nst, mcw, nsj = None, 'GAP', str(e)
                    kinds.append('mine_gap_or_error')
                ok = mcw == acls
                if not ok:
                    kinds.append('successor_memory_white_node')
                if nst is not None:
                    w = w_intern(nb, nst, apid)
                    kids.append(w)
                else:
                    w = None
                    kids.append(-1)
                succ.append({'reply': mv.uci(), 'mine_memory': nsj, 'mine_class': mcw,
                             'author_play': apid, 'author_class': acls, 'class_match': ok,
                             'white_node': w})
            b_children[j] = kids
            b_term[j] = term
            rec = {'node': f'b{j}', 'side': 'b', 'fen': board.fen(),
                   'mine_memory': {'state': state_json(cand.state), 'cont': list(cand.cont),
                                   'rule': cand.rule},
                   'mine_class': mine_class_b(cand.cont),
                   'author_play': apid, 'author_class': acls,
                   'terminal': term,
                   'mine_replies': sorted(chess.Move(bk, s).uci() for s in mrep),
                   'author_replies': sorted(chess.Move(bk, s).uci() for s in arep),
                   'successors': succ}
            emit(rec, kinds, cand.rule)
        if time.time() - last > 30:
            last = time.time()
            print(f'[{time.time() - t0:8.0f}s] W {C["white_nodes"]} B {C["black_nodes"]} '
                  f'queue {len(queue)} mismatching records {sum(MK.values())}', flush=True)

    states_f.close()
    mism_f.close()
    orc_debug = dict(orc.debug)
    orc.close()

    # ---- per-start longest line on the paired graph (White moves incl. mate)
    NW = len(w_children)
    INF_FAIL = None
    wval = [0] * NW          # 0 unknown, -1 in progress, >0 value, -2 failure
    sys.setrecursionlimit(10000)

    def bval(j):
        t = b_term[j]
        if t == 'mate':
            return 0
        if t == 'stalemate' or b_children[j] is None:
            return -2
        best = 0
        for w in b_children[j]:
            if w < 0:
                return -2
            v = wv(w)
            if v < 0:
                return -2
            best = max(best, v)
        return best

    def wv(i):
        # iterative-deepening-free recursion is bounded by line length (<= ~100 plies)
        v = wval[i]
        if v == -1:
            return -3        # cycle
        if v != 0:
            return v
        wval[i] = -1
        kids = w_children[i]
        if not kids:
            wval[i] = -2
            return -2
        best = 0
        for j in kids:
            x = bval(j)
            if x < 0:
                wval[i] = -2 if x != -3 else -3
                return wval[i]
            best = max(best, x + 1)
        wval[i] = best
        return best

    per_start_path = os.path.join(a.out, 'paired-per-start.jsonl')
    Ldist = collections.Counter()
    with open(per_start_path, 'w') as f:
        for idx, fen, w in root_ids:
            v = wv(w)
            Ldist[v] += 1
            f.write(json.dumps({'i': idx, 'fen': fen, 'paired_L': v if v > 0 else None,
                                'paired_fail': v <= 0}) + '\n')
    succ_L = [v for v in (wval[w] for _, _, w in root_ids) if v > 0]

    summary = {
        'identity': ident,
        'author_play_debug': {str(k): v for k, v in sorted(orc_debug.items())},
        'starts_enumerated': n_enumerated,
        'start_set_mismatches': len(start_mismatch),
        'start_set_mismatch_examples': start_mismatch[:20],
        'starts_explored': len(starts),
        'paired_states': NW + len(b_children),
        'paired_white_states': NW,
        'paired_black_states': len(b_children),
        'counts': dict(C),
        'mismatch_records_by_kind': dict(MK),
        'mismatch_records_by_kind_and_mine_rule': {k: dict(v) for k, v in MK_rules.items()},
        'mismatch_records_total': sum(1 for _ in open(os.path.join(a.out,
                                                                   'comparison-mismatches.jsonl'))),
        'rule_label_pairs_mine_author': {f'{m} | {au}': n for (m, au), n in
                                         sorted(rule_pairs.items())},
        'paired_L': {'starts_with_value': len(succ_L),
                     'max': max(succ_L) if succ_L else None,
                     'sum': sum(succ_L),
                     'mean': (sum(succ_L) / len(succ_L)) if succ_L else None,
                     'distribution': {str(k): v for k, v in sorted(Ldist.items())}},
        'states_mode': a.states_mode,
        'elapsed_s': round(time.time() - t0, 1),
        'mismatch_examples': examples,
    }
    with open(os.path.join(a.out, 'summary.json'), 'w') as f:
        json.dump(summary, f, indent=1)
    print('done', json.dumps({k: summary[k] for k in ('paired_states', 'counts',
                                                      'mismatch_records_by_kind',
                                                      'elapsed_s')}), flush=True)


if __name__ == '__main__':
    main()
