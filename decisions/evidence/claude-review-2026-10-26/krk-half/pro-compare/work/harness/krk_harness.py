#!/usr/bin/env python3
"""krk_harness.py - generic exhaustive measurement harness, stage two (KRK half-board).

Generic mechanics only. The method is supplied as an opaque *selector*:
    selector.fn(board, memory) -> list of Cand(move, rule, memory_after, starred, terminal_authorized)
or it raises one of selector.gap_types (a labelled instruction gap).
The harness never chooses, filters, repairs or substitutes a White move. It explores
EVERY candidate returned and EVERY legal Black reply.

State = (board: WK, WR, BK squares + side to move) x (opaque method memory).
Positions after a rook capture are terminal (rook lost).

Exploration builds the full reachable state graph from the given roots. Analysis then:
  * Tarjan SCC on the state graph: a non-trivial SCC is a reachable state cycle -> non-terminating.
  * Board repetition on ACTUAL board history, both turns, across DISTINCT memory states:
      P(u): from state u some permitted path reaches another state with the same board
            (a second occurrence of board(u));
      Q(u): from u a path reaches v != u with the same board and P(v)
            (a third occurrence = claimable threefold).
    The queries are exact reachability queries on the SCC condensation, pruned by topological
    order, memory-transition order and interval labels (no false negatives; positives found by search).
  * DP over the condensation: reachable finding classes, longest mating line (White moves),
    deepest non-mate position in plies (fifty-move rule: halfmove clock 0 at the start, nothing
    resets it except the terminal rook capture).
Starts: all legal positions with exactly WK, WR, BK, White to move, counted two independent ways.

Usage (full domain):
    PYTHONPATH=/mechanics python3 harness/krk_harness.py full --out results/<run> [--fifty-plies 100]
Single start (controls / diagnostics):
    PYTHONPATH=/mechanics python3 harness/krk_harness.py single --fen "<FEN>" --out <dir>
Domain count only, restricted to one black-king square (control):
    PYTHONPATH=/mechanics python3 harness/krk_harness.py count --bk a8
"""
from __future__ import annotations

import argparse
import datetime
import gzip
import hashlib
import json
import os
import platform
import random
import resource
import sys
import time
import traceback
from array import array
from collections import deque, namedtuple

import chess

HARNESS_VERSION = "4"
FROZEN_METHOD_SHA256 = "769c0a5153fe7540fdc52497893213c3c05e8990935cf3f36c57205884139ab5"

Cand = namedtuple("Cand", "move rule memory_after starred terminal_authorized")

# edge sentinels (negative child ids)
MATE_AUTH, MATE_RED, STALEMATE, ROOKLOSS, ILLEGAL = -1, -2, -3, -4, -5
SENT_NAME = {MATE_AUTH: "checkmate (termination authorised by the rule)",
             MATE_RED: "checkmate under a rule whose continuation needs a Black move",
             STALEMATE: "stalemate", ROOKLOSS: "rook captured", ILLEGAL: "illegal instructed move"}
INF = 1 << 30

# finding categories
FAIL_CATS = ("GAP", "EMPTY", "ERROR", "ILLEGAL", "STALEMATE", "ROOKLOSS", "CYCLE", "REP3", "FIFTY")
INFO_CATS = ("RED", "STARN", "STAR0", "AUTH_NOT_MATE", "REP2")
CAT_TEXT = {
    "GAP": "labelled instruction gap (missing-move failure)",
    "EMPTY": "selector returned no candidate (missing-move failure)",
    "ERROR": "selector raised an unexpected exception (missing-move failure)",
    "ILLEGAL": "instructed move is illegal (failure)",
    "STALEMATE": "stalemate after a White move (draw, failure)",
    "ROOKLOSS": "Black captures the rook (draw, failure)",
    "CYCLE": "reachable cycle of board+memory states (non-terminating, failure)",
    "REP3": "a board occurs a third time on a permitted line: claimable threefold (possible draw, failure)",
    "FIFTY": "a permitted line reaches halfmove clock >= limit without mate (possible draw, failure)",
    "RED": "DEEP RED: White move ends the game under a rule that requires a Black reply and continuation",
    "STARN": "(*) rule supplied several moves",
    "STAR0": "(*) rule supplied no move (labelled gap under a starred rule)",
    "AUTH_NOT_MATE": "rule says the move is mate but the position is not checkmate",
    "REP2": "a board occurs a second time on a permitted line (not by itself a draw)",
}


# ------------------------------------------------------------------ utilities
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 16), b""):
            h.update(blk)
    return h.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def encode(board):
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = board.pieces(chess.ROOK, chess.WHITE)
    if wk is None or bk is None or len(rooks) != 1 or len(board.piece_map()) != 3:
        raise ValueError("not a WK+WR v BK position: " + board.fen())
    wr = next(iter(rooks))
    return (((wk * 64 + wr) * 64 + bk) << 1) | (1 if board.turn == chess.WHITE else 0)


def decode(code):
    white = code & 1
    x = code >> 1
    bk = x % 64
    x //= 64
    wr = x % 64
    wk = x // 64
    b = chess.Board.empty()
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = chess.WHITE if white else chess.BLACK
    return b


def code_fen(code):
    return decode(code).fen()


# ------------------------------------------------------------------ start domain
def starts_geometric(bk_only=None):
    """Independent count 1: pure geometry. Distinct squares; kings not adjacent; the rook does not
    attack the black king along a rank/file unless our king stands strictly between."""
    out = []
    for wk in range(64):
        wf, wrk = wk % 8, wk // 8
        for wr in range(64):
            if wr == wk:
                continue
            rf, rr = wr % 8, wr // 8
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                if bk_only is not None and bk != bk_only:
                    continue
                bf, br = bk % 8, bk // 8
                if max(abs(wf - bf), abs(wrk - br)) <= 1:
                    continue
                check = False
                if rf == bf:
                    lo, hi = sorted((rr, br))
                    check = not (wf == rf and lo < wrk < hi)
                elif rr == br:
                    lo, hi = sorted((rf, bf))
                    check = not (wrk == rr and lo < wf < hi)
                if check:
                    continue
                out.append((((wk * 64 + wr) * 64 + bk) << 1) | 1)
    return out


def starts_python_chess(bk_only=None):
    """Independent count 2: python-chess Board.is_valid() on every placement, White to move,
    no castling, no en passant, halfmove clock 0."""
    out = []
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                if bk_only is not None and bk != bk_only:
                    continue
                b = chess.Board.empty()
                b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
                b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                b.turn = chess.WHITE
                b.castling_rights = chess.BB_EMPTY
                b.ep_square = None
                b.halfmove_clock = 0
                if b.is_valid():
                    out.append(encode(b))
    return out


# ------------------------------------------------------------------ selector adapters
class SelectorGap(Exception):
    def __init__(self, rule, reason):
        super().__init__(f"[{rule}] {reason}")
        self.rule, self.reason = rule, reason


class Selector:
    def __init__(self, name, fn, initial_memory, gap_types=(SelectorGap,), gap_info=None,
                 is_starred_rule=lambda r: False, mem_str=str):
        self.name, self.fn, self.initial_memory = name, fn, initial_memory
        self.gap_types = tuple(gap_types)
        self.gap_info = gap_info or (lambda g: (g.rule, g.reason))
        self.is_starred_rule = is_starred_rule
        self.mem_str = mem_str


def frozen_selector(method_dir="/work", require_hash=True):
    """Adapter for the frozen stage-one implementation krk_method.py (unchanged)."""
    path = os.path.join(method_dir, "krk_method.py")
    h = sha256_file(path)
    if require_hash and h != FROZEN_METHOD_SHA256:
        raise SystemExit(f"krk_method.py hash {h} != frozen {FROZEN_METHOD_SHA256}; refusing to run")
    if method_dir not in sys.path:
        sys.path.insert(0, method_dir)
    import krk_method as km
    starred_labels = {f"Z{i}.{k}" for i in (1, 2) for k in (1, 2, 3)} | \
                     {f"{p}{k}" for p in ("FR", "FF") for k in range(1, 7)}

    def fn(board, mem):
        return [Cand(c.move, c.rule, c.memory_after, bool(c.starred), bool(c.terminal_authorized))
                for c in km.candidates(board, mem)]

    return Selector("frozen krk_method.py", fn, km.Memory(), gap_types=(km.InstructionGap,),
                    gap_info=lambda g: (g.rule, g.reason),
                    is_starred_rule=lambda r: r in starred_labels, mem_str=str), h


# ------------------------------------------------------------------ state graph
class Graph:
    def __init__(self, sel):
        self.sel = sel
        self.mem_str = sel.mem_str
        self.key2id = {}
        self.board = array("I")
        self.mem = array("H")
        self.parent = array("i")
        self.pedge = array("i")
        self.off = array("I")
        self.cnt = array("I")
        self.edges = array("i")
        self.emove = array("H")
        self.erule = array("H")
        self.eflag = bytearray()          # bit0 terminal_authorized, bit1 starred
        self.local = {}                   # node -> class bits
        self.events = []                  # (class_id, node, edge, detail)
        self.classes = []                 # (category, qualifier)
        self.class2id = {}
        self.mems, self.mem2idx = [], {}
        self.rules, self.rule2idx = [], {}
        self.roots = []
        self.mate_edges = {}              # (rule, authorised) -> count

    @property
    def n(self):
        return len(self.board)

    def mem_index(self, m):
        i = self.mem2idx.get(m)
        if i is None:
            i = len(self.mems)
            if i >= 4096:
                raise RuntimeError("more than 4096 distinct memory values")
            self.mems.append(m)
            self.mem2idx[m] = i
        return i

    def rule_index(self, r):
        i = self.rule2idx.get(r)
        if i is None:
            i = len(self.rules)
            self.rules.append(r)
            self.rule2idx[r] = i
        return i

    def cls(self, cat, qual):
        k = (cat, qual)
        i = self.class2id.get(k)
        if i is None:
            i = len(self.classes)
            self.classes.append(k)
            self.class2id[k] = i
        return i

    def flag(self, node, cat, qual, edge=-1, detail=""):
        c = self.cls(cat, qual)
        self.local[node] = self.local.get(node, 0) | (1 << c)
        self.events.append((c, node, edge, detail))

    def get_id(self, code, mi, parent, pedge):
        key = (mi << 20) | code
        v = self.key2id.get(key)
        if v is None:
            v = len(self.board)
            self.key2id[key] = v
            self.board.append(code)
            self.mem.append(mi)
            self.parent.append(parent)
            self.pedge.append(pedge)
        return v

    def add_edge(self, child, move, rule_i, flags):
        self.edges.append(child)
        self.emove.append(move.from_square * 64 + move.to_square)
        self.erule.append(rule_i)
        self.eflag.append(flags)
        return len(self.edges) - 1

    # -- expansion
    def expand(self, v):
        code = self.board[v]
        b = decode(code)
        start = len(self.edges)
        if code & 1:
            self._expand_white(v, b)
        else:
            self._expand_black(v, b)
        if len(self.off) != v:
            raise RuntimeError("expansion order broken")
        self.off.append(start)
        self.cnt.append(len(self.edges) - start)

    def _expand_white(self, v, b):
        sel = self.sel
        mem = self.mems[self.mem[v]]
        try:
            cands = list(sel.fn(b, mem))
        except sel.gap_types as g:
            rule, reason = sel.gap_info(g)
            self.flag(v, "GAP", str(rule), detail=str(reason))
            if sel.is_starred_rule(str(rule)):
                self.flag(v, "STAR0", str(rule), detail=str(reason))
            return
        except Exception as e:  # noqa: BLE001 - recorded as a failure, never replaced
            self.flag(v, "ERROR", type(e).__name__, detail=traceback.format_exc(limit=3))
            return
        if not cands:
            self.flag(v, "EMPTY", "-", detail="selector returned an empty candidate list")
            return
        by_rule = {}
        for c in cands:
            by_rule.setdefault(c.rule, []).append(c)
        for r, cs in by_rule.items():
            if any(c.starred for c in cs) and len(cs) > 1:
                self.flag(v, "STARN", str(r), detail=" ".join(c.move.uci() for c in cs))
        for c in cands:
            ri = self.rule_index(str(c.rule))
            fl = (1 if c.terminal_authorized else 0) | (2 if c.starred else 0)
            if not b.is_legal(c.move):
                e = self.add_edge(ILLEGAL, c.move, ri, fl)
                self.flag(v, "ILLEGAL", str(c.rule), e, c.move.uci())
                continue
            b.push(c.move)
            if b.is_checkmate():
                k = (str(c.rule), bool(c.terminal_authorized))
                self.mate_edges[k] = self.mate_edges.get(k, 0) + 1
                if c.terminal_authorized:
                    self.add_edge(MATE_AUTH, c.move, ri, fl)
                else:
                    e = self.add_edge(MATE_RED, c.move, ri, fl)
                    self.flag(v, "RED", str(c.rule) + " mate", e, "checkmate; rule continuation requires a Black move")
            elif b.is_stalemate():
                e = self.add_edge(STALEMATE, c.move, ri, fl)
                self.flag(v, "STALEMATE", str(c.rule), e, "stalemate")
                if c.terminal_authorized:
                    self.flag(v, "AUTH_NOT_MATE", str(c.rule), e, "stalemate where the text says mate")
                else:
                    self.flag(v, "RED", str(c.rule) + " stalemate", e, "stalemate; rule continuation requires a Black move")
            else:
                w = self.get_id(encode(b), self.mem_index(c.memory_after), v, len(self.edges))
                e = self.add_edge(w, c.move, ri, fl)
                if c.terminal_authorized:
                    self.flag(v, "AUTH_NOT_MATE", str(c.rule), e, "game continues where the text says mate")
            b.pop()

    def _expand_black(self, v, b):
        mi = self.mem[v]
        for m in sorted(b.legal_moves, key=lambda m: m.uci()):
            if b.is_capture(m):
                e = self.add_edge(ROOKLOSS, m, 0xFFFF, 0)
                self.flag(v, "ROOKLOSS", "-", e, m.uci())
                continue
            b.push(m)
            w = self.get_id(encode(b), mi, v, len(self.edges))
            b.pop()
            self.add_edge(w, m, 0xFFFF, 0)


def explore(sel, root_codes, log=print, progress_every=250000):
    g = Graph(sel)
    m0 = g.mem_index(sel.initial_memory)
    for code in root_codes:
        g.roots.append(g.get_id(code, m0, -1, -1))
    t0 = time.time()
    v = 0
    while v < g.n:
        g.expand(v)
        v += 1
        if progress_every and v % progress_every == 0:
            el = time.time() - t0
            log(f"[{now()}] explore: expanded {v:,} discovered {g.n:,} edges {len(g.edges):,} "
                f"rate {v / el:,.0f}/s elapsed {el:,.0f}s maxrss {rss_mb():,.0f} MB")
    log(f"[{now()}] explore done: nodes {g.n:,} edges {len(g.edges):,} in {time.time() - t0:,.1f}s "
        f"maxrss {rss_mb():,.0f} MB")
    g.key2id = None   # free
    return g


# ------------------------------------------------------------------ analysis
def tarjan(N, off, cnt, edges):
    index = array("i", [-1]) * N
    low = array("i", [0]) * N
    onst = bytearray(N)
    comp = array("i", [-1]) * N
    st = []
    idx = 0
    ncomp = 0
    for root in range(N):
        if index[root] != -1:
            continue
        index[root] = low[root] = idx
        idx += 1
        st.append(root)
        onst[root] = 1
        stack = [[root, off[root]]]
        while stack:
            fr = stack[-1]
            v, ptr = fr
            end = off[v] + cnt[v]
            pushed = False
            while ptr < end:
                w = edges[ptr]
                ptr += 1
                if w < 0:
                    continue
                if index[w] == -1:
                    fr[1] = ptr
                    index[w] = low[w] = idx
                    idx += 1
                    st.append(w)
                    onst[w] = 1
                    stack.append([w, off[w]])
                    pushed = True
                    break
                if onst[w] and index[w] < low[v]:
                    low[v] = index[w]
            if pushed:
                continue
            stack.pop()
            if stack:
                u = stack[-1][0]
                if low[v] < low[u]:
                    low[u] = low[v]
            if low[v] == index[v]:
                while True:
                    w = st.pop()
                    onst[w] = 0
                    comp[w] = ncomp
                    if w == v:
                        break
                ncomp += 1
    return comp, ncomp


class Analysis:
    pass


def analyze(g, fifty_plies=100, nlabels=3, seed=20261026, log=print):
    A = Analysis()
    A.fifty_plies = fifty_plies
    N = g.n
    off, cnt, edges, comp_of = g.off, g.cnt, g.edges, None
    t = time.time()
    comp, ncomp = tarjan(N, off, cnt, edges)
    A.comp, A.ncomp = comp, ncomp
    log(f"[{now()}] tarjan: {ncomp:,} components in {time.time() - t:,.1f}s")
    csize = array("i", [0]) * ncomp
    for v in range(N):
        csize[comp[v]] += 1
    cstart = array("i", [0]) * (ncomp + 1)
    s = 0
    for c in range(ncomp):
        cstart[c] = s
        s += csize[c]
    cstart[ncomp] = s
    fill = array("i", cstart[:ncomp])
    order = array("i", [0]) * N
    for v in range(N):
        c = comp[v]
        order[fill[c]] = v
        fill[c] += 1
    del fill
    A.csize, A.cstart, A.order = csize, cstart, order

    def side(v):
        return "white-to-move" if g.board[v] & 1 else "black-to-move"

    # self loops (impossible when sides alternate, checked generically)
    selfloop = set()
    for v in range(N):
        for k in range(off[v], off[v] + cnt[v]):
            if edges[k] == v:
                selfloop.add(comp[v])
    cyc_comps = [c for c in range(ncomp) if csize[c] > 1 or c in selfloop]
    A.cyc_comps = cyc_comps
    for c in cyc_comps:
        mem_nodes = [order[i] for i in range(cstart[c], cstart[c + 1])]
        g.flag(mem_nodes[0], "CYCLE", "state", detail=f"component of {len(mem_nodes)} states")
        for v in mem_nodes:
            g.flag(v, "REP2", side(v), detail="in a state cycle")
            g.flag(v, "REP3", side(v), detail="in a state cycle")
    log(f"[{now()}] cycles: {len(cyc_comps):,} non-trivial components "
        f"({sum(csize[c] for c in cyc_comps):,} states)")

    # memory-transition order (generic filter for repetition queries)
    M = len(g.mems)
    madj = [set() for _ in range(M)]
    for v in range(N):
        mv = g.mem[v]
        for k in range(off[v], off[v] + cnt[v]):
            w = edges[k]
            if w >= 0:
                madj[mv].add(g.mem[w])
    mreach = []
    for a in range(M):
        seen = {a}
        dq = [a]
        while dq:
            x = dq.pop()
            for y in madj[x]:
                if y not in seen:
                    seen.add(y)
                    dq.append(y)
        mreach.append(seen)
    A.mem_transitions = sorted((g.mem_str(g.mems[a]), g.mem_str(g.mems[b])) for a in range(M) for b in madj[a] if a != b)

    # condensation children
    def cchildren(c):
        out = set()
        for i in range(cstart[c], cstart[c + 1]):
            v = order[i]
            for k in range(off[v], off[v] + cnt[v]):
                w = edges[k]
                if w >= 0:
                    cw = comp[w]
                    if cw != c:
                        out.add(cw)
        return out

    # interval labels (label 0: Tarjan emission order is a post-order of the condensation)
    t = time.time()
    labels = []
    low0 = array("i", range(ncomp))
    for c in range(ncomp):
        m = c
        for d in cchildren(c):
            if low0[d] < m:
                m = low0[d]
        low0[c] = m
    labels.append((None, low0))
    rng = random.Random(seed)
    for _ in range(max(0, nlabels - 1)):
        po = array("i", [-1]) * ncomp
        lo = array("i", [0]) * ncomp
        visited = bytearray(ncomp)
        roots = list(range(ncomp))
        rng.shuffle(roots)
        counter = 0
        for r in roots:
            if visited[r]:
                continue
            visited[r] = 1
            ch = list(cchildren(r))
            rng.shuffle(ch)
            stack = [(r, ch, 0)]
            while stack:
                c, ch, i = stack[-1]
                if i < len(ch):
                    stack[-1] = (c, ch, i + 1)
                    d = ch[i]
                    if not visited[d]:
                        visited[d] = 1
                        dch = list(cchildren(d))
                        rng.shuffle(dch)
                        stack.append((d, dch, 0))
                    continue
                stack.pop()
                po[c] = counter
                m = counter
                for d in ch:
                    if lo[d] < m:
                        m = lo[d]
                lo[c] = m
                counter += 1
        labels.append((po, lo))
    log(f"[{now()}] labels: {len(labels)} in {time.time() - t:,.1f}s")

    def label_ok(cu, cv):
        for rk, lo in labels:
            ru = cu if rk is None else rk[cu]
            rv = cv if rk is None else rk[cv]
            if not (lo[cu] <= rv <= ru):
                return False
        return True

    A.queries = A.dfs_queries = 0

    def reach(cu, cv):
        A.queries += 1
        if cu == cv:
            return True
        if cu < cv or not label_ok(cu, cv):
            return False
        A.dfs_queries += 1
        seen = {cu}
        stack = [cu]
        while stack:
            c = stack.pop()
            for d in cchildren(c):
                if d == cv:
                    return True
                if d < cv or d in seen or not label_ok(d, cv):
                    continue
                seen.add(d)
                stack.append(d)
        return False

    A.reach = reach
    A.label_ok = label_ok

    # repetition: group states by board
    t = time.time()
    head = {}
    nxt = array("i", [-1]) * N
    for v in range(N):
        bcode = g.board[v]
        nxt[v] = head.get(bcode, -1)
        head[bcode] = v
    P, Q = {}, {}
    multi = 0
    for bcode, h in head.items():
        if nxt[h] == -1:
            continue
        multi += 1
        if multi % 50000 == 0:
            log(f"[{now()}] repetition: {multi:,} multi-state boards; P={len(P):,} Q={len(Q):,}; "
                f"queries {A.queries:,} searched {A.dfs_queries:,}; {time.time() - t:,.0f}s maxrss {rss_mb():,.0f} MB")
        members = []
        v = h
        while v != -1:
            members.append(v)
            v = nxt[v]
        members.sort(key=lambda x: -comp[x])

        def ok(u, w):
            return u != w and g.mem[w] in mreach[g.mem[u]] and reach(comp[u], comp[w])
        for u in members:
            for w in members:
                if ok(u, w):
                    P[u] = w
                    break
        for u in members:
            for w in members:
                if w in P and ok(u, w):
                    Q[u] = w
                    break
    A.P, A.Q = P, Q
    for u, w in P.items():
        g.flag(u, "REP2", side(u), detail=f"second occurrence reachable at state {w}")
    for u, w in Q.items():
        g.flag(u, "REP3", side(u), detail=f"third occurrence reachable via state {w}")
    A.boards_multi_state = multi
    A.rep_boards = {"REP2": {}, "REP3": {}}
    for name, D in (("REP2", P), ("REP3", Q)):
        bs = {}
        for u in D:
            bs.setdefault(side(u), set()).add(g.board[u])
        A.rep_boards[name] = {k: len(x) for k, x in bs.items()}
    log(f"[{now()}] repetition: {multi:,} boards with >1 state; P={len(P):,} Q={len(Q):,}; "
        f"queries {A.queries:,} (searched {A.dfs_queries:,}) in {time.time() - t:,.1f}s")
    del head, nxt

    # DP over the condensation (sinks first)
    t = time.time()
    Lm = array("i", [-1]) * ncomp
    ext = array("i", [0]) * ncomp
    bits = [0] * ncomp
    cycset = set(cyc_comps)
    for c in range(ncomp):
        if c and c % 1000000 == 0:
            log(f"[{now()}] dp: {c:,}/{ncomp:,} components")
        if c in cycset:
            b = 0
            for i in range(cstart[c], cstart[c + 1]):
                b |= g.local.get(order[i], 0)
            for d in cchildren(c):
                b |= bits[d]
            bits[c] = b
            Lm[c] = INF
            ext[c] = INF
            continue
        v = order[cstart[c]]
        b = g.local.get(v, 0)
        white = g.board[v] & 1
        lm = -1
        ex = 0
        for k in range(off[v], off[v] + cnt[v]):
            w = edges[k]
            if w >= 0:
                cw = comp[w]
                b |= bits[cw]
                x = Lm[cw]
                if x >= 0:
                    y = INF if x >= INF else (x + 1 if white else x)
                    if y > lm:
                        lm = y
                y = INF if ext[cw] >= INF else ext[cw] + 1
                if y > ex:
                    ex = y
            elif w == MATE_AUTH or w == MATE_RED:
                if lm < 1:
                    lm = 1
            elif w == STALEMATE:
                if ex < 1:
                    ex = 1
        bits[c] = b
        Lm[c] = lm
        ext[c] = ex
    A.Lm, A.ext, A.bits = Lm, ext, bits
    log(f"[{now()}] dp done in {time.time() - t:,.1f}s")

    # per start
    fail_mask = 0
    for i, (cat, q) in enumerate(g.classes):
        if cat in FAIL_CATS:
            fail_mask |= 1 << i
    A.fail_mask = fail_mask
    A.start_rows = []
    for r in g.roots:
        c = comp[r]
        fifty = ext[c] >= fifty_plies
        fl = bits[c]
        ok = (fl & fail_mask) == 0 and not fifty
        A.start_rows.append((r, fl, fifty, ok, Lm[c], ext[c]))
    A.cchildren = cchildren
    A.complete = True
    return A


# ------------------------------------------------------------------ lines and witnesses
def root_path(g, v):
    """Edge indices from the discovery root to v (a concrete permitted line)."""
    path = []
    while g.parent[v] != -1:
        path.append(g.pedge[v])
        v = g.parent[v]
    path.reverse()
    return v, path


def edge_owner_child(g, e):
    return g.edges[e]


def path_between(g, A, u, v):
    """Edge path u -> v in the state graph (exists by construction of P/Q or a cycle)."""
    comp = A.comp
    cv = comp[v]
    par = {u: (-1, -1)}
    dq = deque([u])
    while dq:
        x = dq.popleft()
        for k in range(g.off[x], g.off[x] + g.cnt[x]):
            w = g.edges[k]
            if w < 0 or w in par:
                continue
            cw = comp[w]
            if cw < cv or not (cw == cv or A.label_ok(cw, cv)):
                continue
            par[w] = (x, k)
            if w == v:
                out = []
                y = v
                while par[y][0] != -1:
                    out.append(par[y][1])
                    y = par[y][0]
                out.reverse()
                return out
            dq.append(w)
    return None


def cycle_path(g, A, v):
    """Edge path v -> ... -> v inside v's component."""
    comp = A.comp
    c = comp[v]
    par = {}
    dq = deque([v])
    seen = {v}
    while dq:
        x = dq.popleft()
        for k in range(g.off[x], g.off[x] + g.cnt[x]):
            w = g.edges[k]
            if w < 0 or comp[w] != c:
                continue
            if w == v:
                out = [k]
                y = x
                while y != v:
                    py, pk = par[y]
                    out.append(pk)
                    y = py
                out.reverse()
                return out
            if w not in seen:
                seen.add(w)
                par[w] = (x, k)
                dq.append(w)
    return None


def edge_source(g, e, hint_nodes):
    for x in hint_nodes:
        if g.off[x] <= e < g.off[x] + g.cnt[x]:
            return x
    raise RuntimeError("edge source not found")


def render_line(g, root, eds, extra_terminal=None):
    """Replay a line on a real python-chess board (halfmove clock 0 at the start) and
    verify each state; return dict with FEN, SAN/UCI with rules, memories and
    python-chess repetition/fifty indicators at the end."""
    board = chess.Board(code_fen(g.board[root]))
    v = root
    plies = []
    san_parts = []
    for i, e in enumerate(eds):
        if not (g.off[v] <= e < g.off[v] + g.cnt[v]):
            raise RuntimeError("line edge does not leave current state")
        mv = chess.Move(g.emove[e] // 64, g.emove[e] % 64)
        white = board.turn == chess.WHITE
        fen_before = board.fen()
        san = board.san(mv)
        rule = g.rules[g.erule[e]] if white else None
        memb = g.mem_str(g.mems[g.mem[v]])
        board.push(mv)
        child = g.edges[e]
        if child >= 0:
            if encode(board) != g.board[child]:
                raise RuntimeError("replayed board differs from harness state")
        plies.append({"ply": i + 1, "fen_before": fen_before, "uci": mv.uci(), "san": san,
                      "rule": rule, "memory_before": memb,
                      "memory_after": g.mem_str(g.mems[g.mem[child]]) if child >= 0 else None,
                      "result": SENT_NAME.get(child) if child < 0 else None})
        if white:
            san_parts.append(f"{board.fullmove_number}. {san} {{{rule}; {memb}}}")
        else:
            san_parts.append(f"{san}")
        if child < 0:
            v = None
            break
        v = child
    final = {
        "fen": board.fen(),
        "memory": g.mem_str(g.mems[g.mem[v]]) if v is not None else None,
        "is_checkmate": board.is_checkmate(), "is_stalemate": board.is_stalemate(),
        "halfmove_clock": board.halfmove_clock,
        "is_repetition_2": board.is_repetition(2), "is_repetition_3": board.is_repetition(3),
        "can_claim_threefold": board.can_claim_threefold_repetition(),
        "can_claim_fifty": board.can_claim_fifty_moves(),
    }
    # occurrence count of the final position along the actual history (independent count)
    key = board._transposition_key()
    cnt = 0
    tmp = board.copy()
    while True:
        if tmp._transposition_key() == key:
            cnt += 1
        if not tmp.move_stack:
            break
        tmp.pop()
    final["occurrences_of_final_position"] = cnt
    start_fen = code_fen(g.board[root])
    pgn = f'[SetUp "1"]\n[FEN "{start_fen}"]\n\n' + " ".join(san_parts)
    return {"start_fen": start_fen, "plies": plies, "final": final, "movetext": pgn,
            "uci": " ".join(p["uci"] for p in plies)}


def longest_line(g, A, root):
    comp, Lm = A.comp, A.Lm
    v = root
    eds = []
    while True:
        c = comp[v]
        target = Lm[c]
        white = g.board[v] & 1
        chosen = None
        for k in range(g.off[v], g.off[v] + g.cnt[v]):
            w = g.edges[k]
            if w in (MATE_AUTH, MATE_RED) and target == 1:
                chosen = k
                break
            if w >= 0:
                x = Lm[comp[w]]
                if (white and x >= 0 and x + 1 == target) or (not white and x == target):
                    chosen = k
                    break
        if chosen is None:
            raise RuntimeError("longest line walk failed")
        eds.append(chosen)
        w = g.edges[chosen]
        if w < 0:
            return eds
        v = w


def deepest_line(g, A, root, limit):
    comp, ext = A.comp, A.ext
    v = root
    eds = []
    ply = 0
    while ply < limit + 2:
        c = comp[v]
        best, bk = -1, None
        for k in range(g.off[v], g.off[v] + g.cnt[v]):
            w = g.edges[k]
            x = (ext[comp[w]] + 1 if w >= 0 else (1 if w == STALEMATE else 0))
            if x > best:
                best, bk = x, k
        if bk is None or best <= 0:
            break
        eds.append(bk)
        ply += 1
        w = g.edges[bk]
        if w < 0:
            break
        v = w
    return eds


def witness_for_event(g, A, cls_id, node, edge):
    cat, qual = g.classes[cls_id]
    root, eds = root_path(g, node)
    note = ""
    if cat in ("RED", "STALEMATE", "ILLEGAL", "ROOKLOSS", "AUTH_NOT_MATE") and edge >= 0:
        eds = eds + [edge]
    elif cat in ("REP2", "REP3"):
        if node in A.P or node in A.Q:
            tgt = A.P.get(node) if cat == "REP2" else A.Q.get(node)
            if tgt is not None:
                p1 = path_between(g, A, node, tgt)
                eds = eds + p1
                if cat == "REP3":
                    t2 = A.P[tgt]
                    eds = eds + path_between(g, A, tgt, t2)
        else:  # node inside a state cycle: loop twice to show 2nd and 3rd occurrence
            cp = cycle_path(g, A, node)
            eds = eds + cp + (cp if cat == "REP3" else [])
            note = "line loops a state cycle"
    elif cat == "CYCLE":
        cp = cycle_path(g, A, node)
        eds = eds + cp
        note = "line ends where the board+memory state first repeats"
    return root, eds, note


# ------------------------------------------------------------------ reporting
INSTANCE_CAP = {"REP2": 200, "REP3": 200, "CYCLE": 200}


def summarize(g, A, meta, out_dir, max_instances=5000, md_witness_per_class=3, log=print):
    os.makedirs(out_dir, exist_ok=True)
    nstart = len(A.start_rows)
    # per class affected starts
    ncls = len(g.classes)
    cls_starts = [0] * ncls
    cls_first_start = [None] * ncls
    cat_starts = {}
    fifty_starts = 0
    succ = []
    for (r, fl, fifty, ok, L, ex) in A.start_rows:
        cats = set()
        x = fl
        i = 0
        while x:
            if x & 1:
                cls_starts[i] += 1
                if cls_first_start[i] is None:
                    cls_first_start[i] = r
                cats.add(g.classes[i][0])
            x >>= 1
            i += 1
        if fifty:
            fifty_starts += 1
            cats.add("FIFTY")
        for ccat in cats:
            cat_starts[ccat] = cat_starts.get(ccat, 0) + 1
        if ok:
            succ.append((L, r))
    any_fail = len(succ) != nstart
    sumL = sum(L for L, _ in succ)
    S = {"meta": meta,
         "graph": {"states": g.n, "white_to_move_states": sum(1 for x in g.board if x & 1),
                   "edges": len(g.edges), "components": A.ncomp,
                   "nontrivial_components": len(A.cyc_comps),
                   "memory_values": [g.mem_str(m) for m in g.mems],
                   "memory_transitions": A.mem_transitions,
                   "boards_with_several_states": A.boards_multi_state,
                   "reachability_queries": A.queries, "reachability_searches": A.dfs_queries,
                   "mate_edges_by_rule": [{"rule": k[0], "authorised": k[1], "edges": n}
                                          for k, n in sorted(g.mate_edges.items())]},
         "fifty_plies_limit": A.fifty_plies,
         "starts": {"examined": nstart, "succeed_under_every_choice_and_reply": len(succ),
                    "fail": nstart - len(succ),
                    "max_L_all_starts": None if any_fail or not A.complete else max(L for L, _ in succ),
                    "mean_L_all_starts": None if any_fail or not A.complete else sumL / len(succ),
                    "success_cohort": {"n": len(succ), "denominator_starts": nstart,
                                       "max_L": max((L for L, _ in succ), default=None),
                                       "sum_L": sumL,
                                       "mean_L": (sumL / len(succ)) if succ else None}},
         "categories_affected_starts": {c: cat_starts.get(c, 0) for c in FAIL_CATS + INFO_CATS},
         "category_text": CAT_TEXT,
         "repeated_boards_by_side": A.rep_boards,
         "classes": [], "complete": A.complete}
    S["witness_errors"] = 0
    S["witnesses_complete"] = None
    with open(os.path.join(out_dir, "summary.json"), "w") as f:
        json.dump(S, f, indent=1)
    with gzip.open(os.path.join(out_dir, "starts.csv.gz"), "wt") as f:
        f.write("fen,success,L,deepest_nonmate_ply,categories\n")
        for (r, fl, fifty, ok, L, ex) in A.start_rows:
            cats = sorted({g.classes[i][0] + ":" + g.classes[i][1] for i in range(len(g.classes)) if fl >> i & 1}
                          | ({"FIFTY"} if fifty else set()))
            f.write(f"{code_fen(g.board[r])},{int(ok)},{L if ok else ''},{'inf' if ex >= INF else ex},{'|'.join(cats)}\n")
    log(f"[{now()}] wrote counts (summary.json, starts.csv.gz); rendering witnesses")
    instances = {}
    for (cid, node, edge, detail) in g.events:
        instances.setdefault(cid, []).append((node, edge, detail))
    findings = []
    md = [f"# Witness lines ({meta.get('label', '')})", ""]
    for cid, (cat, qual) in enumerate(g.classes):
        inst = instances.get(cid, [])
        entry = {"category": cat, "qualifier": qual, "affected_starts": cls_starts[cid],
                 "distinct_instances": len(inst), "instances": []}
        md.append(f"## {cat} / {qual}: {cls_starts[cid]} affected starts, {len(inst)} distinct state instances")
        md.append("")
        cap = INSTANCE_CAP.get(cat, max_instances)
        for j, (node, edge, detail) in enumerate(inst[:cap]):
            try:
                root, eds, note = witness_for_event(g, A, cid, node, edge)
                line = render_line(g, root, eds)
            except Exception:  # recorded, never hidden
                S["witness_errors"] += 1
                entry["instances"].append({"state_fen": code_fen(g.board[node]),
                                           "memory": g.mem_str(g.mems[g.mem[node]]), "detail": detail,
                                           "witness_error": traceback.format_exc(limit=4)})
                md.append(f"- state `{code_fen(g.board[node])}`: WITNESS ERROR (see findings.json)")
                continue
            rec = {"state_fen": code_fen(g.board[node]), "memory": g.mem_str(g.mems[g.mem[node]]),
                   "detail": detail, "witness_start": line["start_fen"], "witness_uci": line["uci"],
                   "witness_rules": [p["rule"] for p in line["plies"]], "final": line["final"], "note": note}
            entry["instances"].append(rec)
            if j < md_witness_per_class:
                md += [f"- state `{rec['state_fen']}` memory `{rec['memory']}` detail: {detail}",
                       f"  - start `{line['start_fen']}`; line ({len(line['plies'])} plies): {line['movetext'].split(chr(10))[-1]}",
                       f"  - final `{line['final']['fen']}` memory `{line['final']['memory']}`; python-chess: "
                       f"rep2={line['final']['is_repetition_2']} rep3={line['final']['is_repetition_3']} "
                       f"claim3={line['final']['can_claim_threefold']} occurrences={line['final']['occurrences_of_final_position']} "
                       f"hmc={line['final']['halfmove_clock']} mate={line['final']['is_checkmate']} "
                       f"stalemate={line['final']['is_stalemate']} {note}"]
        if len(inst) > cap:
            entry["instances_truncated_at"] = cap
        md.append("")
        findings.append(entry)
        S["classes"].append({k: entry[k] for k in ("category", "qualifier", "affected_starts", "distinct_instances")})
    # fifty witness
    if fifty_starts:
        try:
            r = next(r for (r, fl, fifty, ok, L, ex) in A.start_rows if fifty)
            line = render_line(g, r, deepest_line(g, A, r, A.fifty_plies))
            S["fifty_witness"] = {"start": line["start_fen"], "uci": line["uci"], "final": line["final"]}
            md += ["## FIFTY", "", f"- start `{line['start_fen']}`: {line['movetext'].splitlines()[-1]}",
                   f"  - final hmc {line['final']['halfmove_clock']}, python-chess can_claim_fifty={line['final']['can_claim_fifty']}", ""]
        except Exception:
            S["witness_errors"] += 1
            S["fifty_witness"] = {"witness_error": traceback.format_exc(limit=4)}
    # longest line among successful starts
    if succ:
        try:
            Lmax = max(L for L, _ in succ)
            r = next(r for L, r in succ if L == Lmax)
            line = render_line(g, r, longest_line(g, A, r))
            S["longest_line_success_cohort"] = {"L": Lmax, "start": line["start_fen"], "pgn": line["movetext"],
                                                "rules": [p["rule"] for p in line["plies"] if p["rule"]],
                                                "final": line["final"]}
            md += ["## Longest mating line (success cohort)", "", "```", line["movetext"], "```", ""]
        except Exception:
            S["witness_errors"] += 1
            S["longest_line_success_cohort"] = {"witness_error": traceback.format_exc(limit=4)}
    S["witnesses_complete"] = S["witness_errors"] == 0
    with open(os.path.join(out_dir, "summary.json"), "w") as f:
        json.dump(S, f, indent=1)
    with open(os.path.join(out_dir, "findings.json"), "w") as f:
        json.dump(findings, f, indent=1)
    with open(os.path.join(out_dir, "witnesses.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    log(f"[{now()}] wrote summary.json findings.json witnesses.md starts.csv.gz to {out_dir}; "
        f"witness errors {S['witness_errors']}")
    return S


def environment_meta(argv, sel_hash=None):
    here = os.path.abspath(__file__)
    meta = {"harness_path": here, "harness_sha256": sha256_file(here), "harness_version": HARNESS_VERSION,
            "command": " ".join([sys.executable, sys.argv[0]] + list(argv)), "python": sys.version.split()[0],
            "platform": platform.platform(), "python_chess_version": chess.__version__,
            "python_chess_file": chess.__file__, "python_chess_init_sha256": sha256_file(chess.__file__),
            "PYTHONPATH": os.environ.get("PYTHONPATH")}
    for name in ("krk_method.py", "instructions.md", "reading.md"):
        p = os.path.join("/work", name)
        if os.path.exists(p):
            meta[name + "_sha256"] = sha256_file(p)
    if sel_hash:
        meta["selector_source_sha256"] = sel_hash
    return meta


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(description="KRK stage-two measurement harness")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pf = sub.add_parser("full")
    pf.add_argument("--out", required=True)
    pf.add_argument("--fifty-plies", type=int, default=100)
    pf.add_argument("--labels", type=int, default=3)
    ps = sub.add_parser("single")
    ps.add_argument("--fen", required=True)
    ps.add_argument("--out", required=True)
    ps.add_argument("--fifty-plies", type=int, default=100)
    pc = sub.add_parser("count")
    pc.add_argument("--bk", default=None)
    a = ap.parse_args(argv)

    def log(s):
        print(s, flush=True)

    if a.cmd == "count":
        bk = chess.parse_square(a.bk) if a.bk else None
        A1, A2 = starts_geometric(bk), starts_python_chess(bk)
        log(json.dumps({"bk": a.bk, "geometric": len(A1), "python_chess": len(A2), "identical_sets": set(A1) == set(A2)}))
        return 0 if set(A1) == set(A2) else 3

    started = now()
    log(f"[{started}] start harness {HARNESS_VERSION} cmd={a.cmd}")
    status = {"command": " ".join([sys.executable, sys.argv[0]] + list(argv)), "started": started}
    try:
        rc = _run(a, argv, started, log)
        status.update(ended=now(), exit_status=rc, complete=(rc == 0))
    except BaseException:
        status.update(ended=now(), exit_status=2, complete=False, error=traceback.format_exc())
        log(status["error"])
        rc = 2
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "run_status.json"), "w") as f:
        json.dump(status, f, indent=1)
    log(f"[{now()}] end exit status {rc}")
    return rc


def _run(a, argv, started, log):
    sel, sel_hash = frozen_selector()
    meta = environment_meta(argv, sel_hash)
    meta["started"] = started
    log(json.dumps(meta, indent=1))
    if a.cmd == "full":
        t = time.time()
        A1 = starts_geometric()
        A2 = starts_python_chess()
        same = set(A1) == set(A2)
        meta["start_count_geometric"] = len(A1)
        meta["start_count_python_chess"] = len(A2)
        meta["start_sets_identical"] = same
        log(f"[{now()}] starts: geometric {len(A1):,} python-chess {len(A2):,} identical={same} ({time.time() - t:,.1f}s)")
        if not same:
            log("start enumerations disagree: stopping (incomplete)")
            return 3
        roots = sorted(A1)
        meta["label"] = "full domain"
    else:
        roots = [encode(chess.Board(a.fen))]
        meta["label"] = f"single start {a.fen}"
    g = explore(sel, roots, log)
    A = analyze(g, fifty_plies=a.fifty_plies, nlabels=getattr(a, "labels", 3), log=log)
    meta["ended_analysis"] = now()
    S = summarize(g, A, meta, a.out, log=log)
    log(json.dumps({"starts": S["starts"], "categories_affected_starts": S["categories_affected_starts"],
                    "complete": S["complete"]}, indent=1))
    return 0 if S["complete"] else 4


if __name__ == "__main__":
    sys.exit(main())
