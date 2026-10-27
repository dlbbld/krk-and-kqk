#!/usr/bin/env python3
"""compare_paired.py - code-aware paired comparison, KRK half-board.

Independent side: the frozen selector krk_method.py (hash-checked, imported read-only, unchanged).
Author side:      the dump written by author_adapter (the author's compiled controller via its
                  public API), cross-checked edge by edge against the author's own
                  `krk_daniel --half graph` output.

From every legal start (White to move, clock 0) the harness walks PAIRED states
(board, independent memory, author memory). At each White state it compares both candidate
sets (moves, selecting rules, memory carried forward). At each Black state it compares both
legal-reply sets. For every successor it compares the two memories as equivalent method
states. Only moves and replies offered by BOTH sides are followed; anything offered by one
side only is a mismatch and is recorded. Nothing is chosen, filtered or repaired.

Memory equivalence ("canonical state", evaluated at a White-to-move board):
  independent  phase=start             -> the text's entry checks at this board
                 (phase zero entry -> ('Z',1); no half cage -> ('one',); else ('two', axis|'either'))
               phase=zero  Zx.k        -> ('Z', k)
               phase=one   continue B1 -> ('one',)
               phase=one   proceed two -> ('two', axis|'either') per the cages now present,
                                          ('two-entry-fails',) if there is none
               phase=two   play d      -> ('two', d)
  author       quick=Some((o, s))      -> ('Z', s+1)
               no half cage on board   -> ('one',)   (author code runs B1-B4 whenever no cage)
               axis=Some(d)            -> ('two', d)
               axis=None               -> ('two', axis|'either') per the cages now present
  Terminal White moves (no successor state): independent ('Z',) | ('two', d) | ('one',);
  author ('Z',) for a Z1/Z2 action | ('two', axis) | ('one',).
Cage existence and the phase-zero entry are computed here, independently of both sides.

Usage:
  PYTHONPATH=/mechanics PYTHONDONTWRITEBYTECODE=1 python3 comparison/harness/compare_paired.py \
     --adapter comparison/results/author_adapter_dump.tsv \
     --author-graph comparison/author-cli/graph.tsv \
     --frozen-starts full-v4/starts.csv.gz --out comparison/results/paired \
     --states comparison/comparison-states.jsonl --summary comparison/comparison-summary.json
"""
from __future__ import annotations

import argparse
import collections
import datetime
import gzip
import hashlib
import itertools
import json
import os
import platform
import sys
import time

import chess

FROZEN_METHOD_SHA256 = "769c0a5153fe7540fdc52497893213c3c05e8990935cf3f36c57205884139ab5"
CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(*a):
    print(now(), *a, flush=True)


# ----------------------------------------------------------------- harness-local geometry
def kings_rook(board):
    wk = board.king(chess.WHITE)
    bk = board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1 or len(board.piece_map()) != 3:
        raise ValueError("not KRK: " + board.fen())
    return wk, rooks[0], bk


def cage_axes(board):
    """Axes ('rank'/'file') on which the rook's line strictly separates the kings."""
    wk, r, bk = kings_rook(board)
    out = []
    for axis, f in (("rank", chess.square_rank), ("file", chess.square_file)):
        if (f(bk) - f(r)) * (f(wk) - f(r)) < 0:
            out.append(axis)
    return out


def axis_word(axes):
    if not axes:
        return None
    return axes[0] if len(axes) == 1 else "either"


def phase_zero_entry_text(board):
    """Black king in a corner, kings in opposition along an edge, rook on the parallel neighbour line."""
    wk, r, bk = kings_rook(board)
    if bk not in CORNERS:
        return False
    F, R = chess.square_file, chess.square_rank
    if R(wk) == R(bk) and abs(F(wk) - F(bk)) == 2:
        return R(r) == (1 if R(bk) == 0 else 6)
    if F(wk) == F(bk) and abs(R(wk) - R(bk)) == 2:
        return F(r) == (1 if F(bk) == 0 else 6)
    return False


def canon_independent(mem, board):
    if mem.phase == "start":
        if phase_zero_entry_text(board):
            return ("Z", 1)
        w = axis_word(cage_axes(board))
        return ("one",) if w is None else ("two", w)
    if mem.phase == "zero":
        if mem.next_rule == "(mate)":
            return ("Z", "done")
        return ("Z", int(mem.next_rule.split(".")[1]))
    if mem.phase == "one":
        if mem.proceed_to == "two":
            w = axis_word(cage_axes(board))
            return ("two-entry-fails",) if w is None else ("two", w)
        return ("one",)
    if mem.phase == "two":
        return ("two", mem.direction)
    return ("unknown", str(mem))


def parse_author_mem(s):
    # "Play { axis: Some(Rank), quick: Some((3, 0)), optimized: false }"
    axis = None
    if "axis: Some(Rank)" in s:
        axis = "rank"
    elif "axis: Some(File)" in s:
        axis = "file"
    elif "axis: None" not in s:
        raise ValueError(s)
    quick = None
    if "quick: Some((" in s:
        inner = s.split("quick: Some((", 1)[1].split("))", 1)[0]
        o, st = (int(x) for x in inner.split(","))
        quick = (o, st)
    elif "quick: None" not in s:
        raise ValueError(s)
    if "optimized: false" not in s:
        raise ValueError("optimized author memory not expected for --half: " + s)
    return axis, quick


def canon_author(amem, board):
    axis, quick = parse_author_mem(amem)
    if quick is not None:
        return ("Z", quick[1] + 1)
    w = axis_word(cage_axes(board))
    if w is None:
        return ("one",)
    if axis is not None:
        return ("two", axis)
    return ("two", w)


def terminal_canon_independent(mem):
    if mem.phase == "zero":
        return ("Z",)
    if mem.phase == "two":
        return ("two", mem.direction)
    return (mem.phase,)


def terminal_canon_author(amem, rule):
    axis, quick = parse_author_mem(amem)
    if rule.startswith("Z"):
        return ("Z",)
    if axis is not None:
        return ("two", axis)
    return ("one",)


def norm_rule_independent(rule):
    return rule.split(".")[0]          # Z1.2 -> Z1; others unchanged


def norm_rule_author(label):
    return label.split(" ")[0]         # "FR1 Tighten the half cage" -> FR1


# ----------------------------------------------------------------- author dump
def placement_key(fen):
    f = fen.split()
    return f[0] + " " + f[1]


def load_adapter(path):
    roots, nodes = {}, {}
    acts = collections.defaultdict(list)
    source = None
    with open(path) as fh:
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if p[0] == "source":
                source = p[1]
            elif p[0] == "root":
                roots[placement_key(p[2])] = (int(p[1]), p[3])
            elif p[0] == "node":
                nodes[int(p[1])] = (placement_key(p[2]), p[3], int(p[4]))
            elif p[0] == "act":
                # fields: act node action uci label next_axis after legal check replies targets
                reps = [r for r in p[9].split(",") if r] if len(p) > 9 else []
                tgts = [t for t in p[10].split(",") if t] if len(p) > 10 else []
                acts[int(p[1])].append({
                    "idx": int(p[2]), "uci": p[3], "label": p[4], "rule": norm_rule_author(p[4]),
                    "next_axis": p[5], "after": p[6], "legal": p[7] == "1", "check": p[8] == "1",
                    "replies": [(r.rstrip("x"), r.endswith("x")) for r in reps],
                    "targets": [None if t == "-" else int(t) for t in tgts],
                })
    index = {(k, m): i for i, (k, m, _) in nodes.items()}
    return source, roots, nodes, acts, index


def strip_half(m):
    return m[len("Half("):-1] if m.startswith("Half(") and m.endswith(")") else m


def crosscheck_cli_graph(path, nodes, acts, index):
    """Compare the adapter dump with the author's own `krk_daniel --half graph` output."""
    cli_nodes, cli_edges, cli_info = {}, collections.defaultdict(set), {}
    source = None
    with open(path) as fh:
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if p[0] == "source":
                source = p[1]
            elif p[0] == "node":
                i = int(p[1])
                cli_nodes[i] = (placement_key(p[5]), strip_half(p[6]))
                cli_info[i] = {"root": p[2] == "1", "failed": p[3] == "1",
                               "value": None if p[4] == "-" else int(p[4])}
            elif p[0] == "edge":
                cli_edges[int(p[1])].add((p[3], p[4], p[5], p[6]))
    diffs = []
    cli_index = {v: i for i, v in cli_nodes.items()}
    if set(cli_index) != set(index):
        diffs.append({"kind": "node-set", "only_cli": len(set(cli_index) - set(index)),
                      "only_adapter": len(set(index) - set(cli_index))})
    for key, ci in cli_index.items():
        ai = index.get(key)
        if ai is None:
            continue
        mine = set()
        for a in acts[ai]:
            if not a["replies"]:
                mine.add((a["uci"], "-", "-", a["label"]))
            for (r, cap), t in zip(a["replies"], a["targets"]):
                tk = "-" if t is None else nodes[t][:2]
                mine.add((a["uci"], r, tk, a["label"]))
        theirs = set()
        for (w, b, t, lab) in cli_edges[ci]:
            theirs.add((w, b, "-" if t == "-" else cli_nodes[int(t)], lab))
        if mine != theirs:
            diffs.append({"kind": "edges", "state": list(key), "adapter_only": sorted(map(str, mine - theirs)),
                          "cli_only": sorted(map(str, theirs - mine))})
    values = {cli_nodes[i]: info for i, info in cli_info.items()}
    return source, len(cli_nodes), sum(len(v) for v in cli_edges.values()), diffs, values


# ----------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--author-graph", required=True)
    ap.add_argument("--frozen-starts", required=True)
    ap.add_argument("--method-dir", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    ap.add_argument("--out", required=True)
    ap.add_argument("--states", required=True, help="comparison-states.jsonl (full)")
    ap.add_argument("--summary", required=True)
    a = ap.parse_args()
    t0 = time.time()
    started = now()
    os.makedirs(a.out, exist_ok=True)
    harness_sha = sha256_file(os.path.abspath(__file__))
    method_path = os.path.join(a.method_dir, "krk_method.py")
    msha = sha256_file(method_path)
    log("harness sha256", harness_sha)
    log("frozen selector", method_path, msha)
    if msha != FROZEN_METHOD_SHA256:
        sys.exit("frozen selector hash differs; refusing to run")
    sys.path.insert(0, a.method_dir)
    import krk_method as km  # noqa: E402  (unchanged frozen selector)

    log("loading adapter dump", a.adapter)
    asrc, roots, anodes, acts, aindex = load_adapter(a.adapter)
    log("adapter source id", asrc, "roots", len(roots), "nodes", len(anodes),
        "actions", sum(len(v) for v in acts.values()))
    log("cross-checking adapter dump against author CLI graph", a.author_graph)
    gsrc, gn, ge, gdiffs, avalues = crosscheck_cli_graph(a.author_graph, anodes, acts, aindex)
    log("cli graph source id", gsrc, "nodes", gn, "edges", ge, "differences", len(gdiffs))

    frozen = {}
    with gzip.open(a.frozen_starts, "rt") as fh:
        next(fh)
        for line in fh:
            fen, succ, L, deep, cats = line.rstrip("\n").split(",", 4)
            frozen[placement_key(fen)] = (succ == "1", int(L) if L not in ("", "None") else None, cats)

    # ---- start domain (independent count here: python-chess validity over all placements)
    starts = []
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk in (wk, wr):
                    continue
                b = chess.Board.empty()
                b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
                b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                b.turn = chess.WHITE
                if b.is_valid():
                    starts.append(placement_key(b.fen()))
    log("legal starts", len(starts))
    start_set = set(starts)

    MISMATCH_KINDS = (
        "start_domain", "author_state_absent", "white_state_memory", "white_candidate_set", "white_rule",
        "white_duplicate_move", "independent_gap", "author_empty", "author_illegal_move", "terminal_kind",
        "successor_memory_terminal", "black_reply_set", "author_reply_inconsistent", "successor_memory",
        "black_no_reply", "independent_RED_mate_unauthorised", "L_paired_vs_frozen", "L_paired_vs_author",
        "L_frozen_vs_author", "adapter_vs_cli_graph")
    cnt = collections.Counter()
    mism = collections.Counter({k: 0 for k in MISMATCH_KINDS})
    examples = collections.defaultdict(list)
    wid, bid, b_author_replies = {}, {}, {}
    wsucc, bsucc = {}, {}
    queue = collections.deque()
    ids = itertools.count()
    mis_path = os.path.join(a.out, "comparison-mismatches.jsonl")
    states_fh = open(a.states, "w")
    mis_fh = open(mis_path, "w")
    n_records = [0, 0]
    pair_table = collections.Counter()
    rule_table = collections.Counter()

    def get_white(pk, mem, amem):
        k = (pk, mem, amem)
        i = wid.get(k)
        if i is None:
            i = wid[k] = next(ids)
            queue.append(("w", k))
        return i

    def get_black(pk, mem, amem, areplies):
        k = (pk, mem, amem)
        i = bid.get(k)
        if i is None:
            i = bid[k] = next(ids)
            b_author_replies[k] = areplies
            queue.append(("b", k))
        elif b_author_replies[k] != areplies:
            mism["author_reply_inconsistent"] += 1
        return i

    def note(kind, rec):
        mism[kind] += 1
        if len(examples[kind]) < 20:
            examples[kind].append({"id": rec["id"], "side": rec["side"], "fen": rec["fen"],
                                   "mem_independent": rec["mem_independent"], "mem_author": rec["mem_author"]})

    def emit(rec):
        line = json.dumps(rec, separators=(",", ":")) + "\n"
        states_fh.write(line)
        n_records[0] += 1
        if not rec["match"]:
            mis_fh.write(line)
            n_records[1] += 1

    if set(roots) != start_set:
        mism["start_domain"] += len(set(roots) ^ start_set)
    root_ids = {}
    for pk in starts:
        if pk in roots:
            root_ids[pk] = get_white(pk, km.Memory(), roots[pk][1])

    log("paired exploration")
    while queue:
        side, key = queue.popleft()
        pk, mem, amem = key
        fen = pk + " - - 0 1"
        board = chess.Board(fen)
        if side == "w":
            rid = wid[key]
            cnt["white_states"] += 1
            rec = {"id": rid, "side": "w", "fen": fen, "mem_independent": str(mem), "mem_author": amem}
            ci, ca = canon_independent(mem, board), canon_author(amem, board)
            rec["canon_independent"], rec["canon_author"] = list(ci), list(ca)
            rec["memory_match"] = ci == ca
            cnt["white_state_memories_compared"] += 1
            pair_table[(str(mem), amem if "quick: Some" not in amem else
                        amem.split("quick: Some((")[0] + "quick: Some((o, " + amem.split("quick: Some((")[1].split(", ", 1)[1])] += 1
            if ci != ca:
                note("white_state_memory", rec)
            gap = None
            try:
                mc = km.candidates(board, mem)
            except km.InstructionGap as g:
                mc, gap = [], [g.rule, g.reason]
            except Exception as e:  # selector error: recorded, never repaired
                mc, gap = [], ["ERROR", repr(e)]
            ai = aindex.get((pk, amem))
            ac = acts[ai] if ai is not None else []
            if ai is None:
                note("author_state_absent", rec)
            rec["gap_independent"] = gap
            rec["candidates_independent"] = sorted([c.move.uci(), c.rule, str(c.memory_after)] for c in mc)
            rec["candidates_author"] = sorted([x["uci"], x["rule"], x["after"]] for x in ac)
            ms, as_ = sorted(c.move.uci() for c in mc), sorted(x["uci"] for x in ac)
            rec["candidate_set_match"] = ms == as_
            cnt["white_candidate_sets_compared"] += 1
            cnt["white_candidates_independent"] += len(ms)
            cnt["white_candidates_author"] += len(as_)
            cnt["white_sets_size_%d" % len(ms)] += 1
            if gap:
                note("independent_gap", rec)
            if not ac:
                note("author_empty", rec)
            if ms != as_:
                note("white_candidate_set", rec)
            if len(set(ms)) != len(ms) or len(set(as_)) != len(as_):
                note("white_duplicate_move", rec)
            by_m = {c.move.uci(): c for c in mc}
            by_a = {x["uci"]: x for x in ac}
            rules_ok, succ, wl = True, [], []
            for u in sorted(set(by_m) | set(by_a)):
                if u not in by_m or u not in by_a:
                    wl.append("fail")          # unpaired move: L(s) undefined on the paired graph
                    continue
                c, x = by_m[u], by_a[u]
                cnt["white_candidates_paired"] += 1
                rm, ra = norm_rule_independent(c.rule), x["rule"]
                rule_table[(c.rule, ra)] += 1
                s = {"move": u, "rule_independent": c.rule, "rule_author": ra, "rule_match": rm == ra,
                     "mem_independent": str(c.memory_after), "mem_author": x["after"]}
                if rm != ra:
                    rules_ok = False
                    note("white_rule", rec)
                if not x["legal"]:
                    note("author_illegal_move", rec)
                b2 = board.copy(stack=False)
                b2.push(chess.Move.from_uci(u))
                if b2.is_checkmate() or b2.is_stalemate():
                    term = "mate" if b2.is_checkmate() else "stalemate"
                    aterm = ("mate" if x["check"] else "stalemate") if not x["replies"] else "not-terminal"
                    tm = terminal_canon_independent(c.memory_after)
                    ta = terminal_canon_author(x["after"], x["label"])
                    s.update({"terminal": term, "terminal_author": aterm, "terminal_canon_independent": list(tm),
                              "terminal_canon_author": list(ta), "memory_match": tm == ta,
                              "authorised_independent": bool(c.terminal_authorized)})
                    cnt["successor_memories_compared"] += 1
                    cnt["successor_memories_compared_terminal"] += 1
                    cnt["terminal_" + term] += 1
                    if tm != ta:
                        note("successor_memory_terminal", rec)
                    if term != aterm:
                        note("terminal_kind", rec)
                    if term == "mate" and not c.terminal_authorized:
                        note("independent_RED_mate_unauthorised", rec)
                    wl.append("mate" if term == "mate" else "fail")
                else:
                    if not x["replies"]:
                        note("terminal_kind", rec)
                    b_id = get_black(placement_key(b2.fen()), c.memory_after, x["after"], tuple(x["replies"]))
                    s["terminal"] = None
                    s["black_state"] = b_id
                    wl.append(b_id)
                succ.append(s)
            if not ms or not as_ or gap:
                wl.append("fail")
            rec["rule_match"] = rules_ok
            rec["successors"] = succ
            rec["match"] = bool(rec["memory_match"] and rec["candidate_set_match"] and rules_ok and gap is None
                                and ac and all(s.get("memory_match", True) for s in succ)
                                and all(s["terminal"] is None or s["terminal"] == s["terminal_author"] for s in succ))
            wsucc[rid] = wl
        else:
            rid = bid[key]
            cnt["black_states"] += 1
            rec = {"id": rid, "side": "b", "fen": fen.replace(" w ", " b "), "mem_independent": str(mem),
                   "mem_author": amem}
            board.turn = chess.BLACK
            pr = sorted((m.uci(), board.is_capture(m)) for m in board.legal_moves)
            ar = sorted(b_author_replies[key])
            rec["replies_independent"] = [r + ("x" if cap else "") for r, cap in pr]
            rec["replies_author"] = [r + ("x" if cap else "") for r, cap in ar]
            rec["reply_set_match"] = pr == ar
            cnt["black_reply_sets_compared"] += 1
            cnt["black_replies_independent"] += len(pr)
            cnt["black_replies_author"] += len(ar)
            if pr != ar:
                note("black_reply_set", rec)
            if not pr:
                note("black_no_reply", rec)
            succ, bl = [], []
            for (u, cap) in sorted(set(pr) | set(ar)):
                if (u, cap) not in pr or (u, cap) not in ar:
                    bl.append("fail")
                    continue
                cnt["black_replies_paired"] += 1
                if cap:
                    cnt["rook_captures"] += 1
                    succ.append({"reply": u, "capture": True, "terminal": "rook-captured"})
                    bl.append("fail")
                    continue
                b3 = board.copy(stack=False)
                b3.push(chess.Move.from_uci(u))
                ci, ca = canon_independent(mem, b3), canon_author(amem, b3)
                cnt["successor_memories_compared"] += 1
                cnt["successor_memories_compared_after_black"] += 1
                w_id = get_white(placement_key(b3.fen()), mem, amem)
                succ.append({"reply": u, "capture": False, "white_state": w_id, "mem_independent": str(mem),
                             "mem_author": amem, "canon_independent": list(ci), "canon_author": list(ca),
                             "memory_match": ci == ca})
                if ci != ca:
                    note("successor_memory", rec)
                bl.append(w_id)
            if not pr:
                bl.append("fail")
            rec["successors"] = succ
            rec["match"] = bool(rec["reply_set_match"] and pr and all(s.get("memory_match", True) for s in succ))
            bsucc[rid] = bl
        emit(rec)
    states_fh.close()
    mis_fh.close()
    log("paired states", len(wid) + len(bid), "white", len(wid), "black", len(bid))

    # ---- L(s) on the paired graph: longest permitted mating line in White moves (None = fails)
    log("longest lines on the paired graph")
    val, state = {}, {}
    cyc = [0]

    def kids(n):
        return [c for c in (wsucc[n] if n in wsucc else bsucc[n]) if isinstance(c, int)]

    def compute(n):
        items = wsucc[n] if n in wsucc else bsucc[n]
        if not items or "fail" in items:
            return None
        best = 0
        for c in items:
            v = 0 if c == "mate" else val.get(c)
            if v is None:
                return None
            best = max(best, v)
        return best + 1 if n in wsucc else best

    for r in list(wid.values()):
        if r in state:
            continue
        state[r] = 1
        stack = [(r, iter(kids(r)))]
        while stack:
            n, it = stack[-1]
            pushed = False
            for c in it:
                st = state.get(c)
                if st == 1:
                    cyc[0] += 1
                elif st is None:
                    state[c] = 1
                    stack.append((c, iter(kids(c))))
                    pushed = True
                    break
            if not pushed:
                stack.pop()
                val[n] = compute(n)
                state[n] = 2
    cnt["paired_graph_back_edges"] = cyc[0]

    Lrows = []
    Lcmp = collections.Counter()
    for pk in starts:
        rid = root_ids.get(pk)
        lp = val.get(rid) if rid is not None else None
        fs, lf, cats = frozen.get(pk, (False, None, "missing"))
        lf = lf if fs else None
        av = avalues.get((pk, roots[pk][1])) if pk in roots else None
        la = av["value"] if av else None
        Lrows.append((pk, lf, la, lp))
        Lcmp["compared"] += 1
        if lp != lf:
            mism["L_paired_vs_frozen"] += 1
        if lp != la:
            mism["L_paired_vs_author"] += 1
        if lf != la:
            mism["L_frozen_vs_author"] += 1
    mism["adapter_vs_cli_graph"] = len(gdiffs)
    with gzip.open(os.path.join(a.out, "per_start_L.csv.gz"), "wt") as fh:
        fh.write("fen,L_independent_frozen_full_v4,L_author_cli_graph,L_paired\n")
        for pk, lf, la, lp in Lrows:
            fh.write(f"{pk} - - 0 1,{'' if lf is None else lf},{'' if la is None else la},{'' if lp is None else lp}\n")
    succ_L = [lp for _, _, _, lp in Lrows if lp is not None]

    proj_i = {(k[0], k[1]) for k in wid}
    proj_a = {(k[0], k[2]) for k in wid}
    proj_ib = {(k[0], k[1]) for k in bid}
    coverage = {
        "independent_white_states_in_pairs": len(proj_i),
        "independent_black_states_in_pairs": len(proj_ib),
        "independent_states_in_pairs_total": len(proj_i) + len(proj_ib),
        "frozen_full_v4_graph": "see full-v4/summary.json graph.states / white_to_move_states",
        "author_white_states_in_pairs": len(proj_a),
        "author_graph_states_adapter": len(aindex),
        "author_projection_equals_author_graph": proj_a == set(aindex),
        "pairs_per_independent_state_max": max(collections.Counter((k[0], k[1]) for k in wid).values()),
        "pairs_per_author_state_max": max(collections.Counter((k[0], k[2]) for k in wid).values()),
    }
    ended = now()
    total_mismatch = sum(v for k, v in mism.items())
    summary = {
        "harness": {"path": "comparison/harness/compare_paired.py", "sha256": harness_sha,
                    "command": "PYTHONPATH=/mechanics PYTHONDONTWRITEBYTECODE=1 python3 " + " ".join(sys.argv),
                    "started_utc": started, "ended_utc": ended, "seconds": round(time.time() - t0, 1),
                    "python": platform.python_version(), "python_chess": chess.__version__},
        "inputs": {
            "independent_selector": {"path": "krk_method.py", "sha256": msha},
            "author_adapter_dump": {"path": a.adapter, "sha256": sha256_file(a.adapter), "author_build_id": asrc},
            "author_cli_graph": {"path": a.author_graph, "sha256": sha256_file(a.author_graph), "author_build_id": gsrc},
            "frozen_starts": {"path": a.frozen_starts, "sha256": sha256_file(a.frozen_starts)},
        },
        "starts": {"legal_starts": len(starts), "author_roots": len(roots),
                   "start_domain_match": set(roots) == start_set},
        "paired_states": {"total": len(wid) + len(bid), "white_to_move": len(wid), "black_to_move": len(bid)},
        "compared": {
            "white_candidate_sets": cnt["white_candidate_sets_compared"],
            "white_candidates_independent": cnt["white_candidates_independent"],
            "white_candidates_author": cnt["white_candidates_author"],
            "white_candidates_paired": cnt["white_candidates_paired"],
            "white_state_memories": cnt["white_state_memories_compared"],
            "black_reply_sets": cnt["black_reply_sets_compared"],
            "black_replies_independent": cnt["black_replies_independent"],
            "black_replies_author": cnt["black_replies_author"],
            "black_replies_paired": cnt["black_replies_paired"],
            "successor_memories": cnt["successor_memories_compared"],
            "successor_memories_after_black_reply": cnt["successor_memories_compared_after_black"],
            "successor_memories_terminal_white_move": cnt["successor_memories_compared_terminal"],
            "per_start_L": Lcmp["compared"],
        },
        "mismatches": dict(mism),
        "mismatches_total": total_mismatch,
        "mismatch_examples": dict(examples),
        "outcomes_on_paired_graph": {
            "terminal_mate_edges": cnt["terminal_mate"], "terminal_stalemate_edges": cnt["terminal_stalemate"],
            "rook_capture_edges": cnt["rook_captures"], "back_edges_cycles": cnt["paired_graph_back_edges"],
            "starts_with_L": len(succ_L), "max_L": max(succ_L) if succ_L else None,
            "mean_L": (sum(succ_L) / len(succ_L)) if succ_L else None, "sum_L": sum(succ_L)},
        "white_candidate_set_sizes": {k[len("white_sets_size_"):]: v for k, v in sorted(cnt.items())
                                      if k.startswith("white_sets_size_")},
        "rule_pairs": {f"{k[0]}|{k[1]}": v for k, v in sorted(rule_table.items())},
        "memory_pairs_at_white_states": {f"{k[0]} || {k[1]}": v for k, v in sorted(pair_table.items())},
        "coverage": coverage,
        "adapter_vs_cli_graph": {"cli_nodes": gn, "cli_edges": ge, "adapter_nodes": len(anodes),
                                 "differences": len(gdiffs), "first_differences": gdiffs[:20]},
        "states_file": {"path": a.states, "records": n_records[0], "complete": True,
                        "bytes": os.path.getsize(a.states), "sha256": sha256_file(a.states)},
        "mismatch_file": {"path": mis_path, "records": n_records[1], "sha256": sha256_file(mis_path)},
        "complete_equivalence_basis": (total_mismatch == 0),
    }
    with open(a.summary, "w") as fh:
        json.dump(summary, fh, indent=1, sort_keys=False)
    log("mismatches total", total_mismatch, dict((k, v) for k, v in mism.items() if v))
    log("done", ended)


if __name__ == "__main__":
    main()
