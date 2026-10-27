"""Code-aware comparison v2 (v1 + corrected correspondence table + my-side coverage): frozen independent selector vs the author's CLI graph.

Inputs (never modified):
  * my frozen selector through the frozen harness v4 adapter (stage2/harness_v4/kqk_adapter.py,
    src/kqk_method.py, src/kqk_mechanics.py), interpretation default or strict-star;
  * the complete graph printed by the UNMODIFIED author CLI: `kqk_daniel graph`
    (every legal start, every permitted White choice with rule label and successor
    memory, every legal Black reply).

Method: breadth-first walk of the PRODUCT of both graphs from every legal start.
A paired White state is (position, my memory, author memory). At each one:
  * White candidate sets (sorted from-to moves) and selecting rule are compared;
  * for every common candidate, the paired Black state (position after the move,
    my Black-node memory, author post-move memory) compares the legal replies;
  * for every common reply, the successor memories are paired, checked against the
    stated correspondence table (SUCCESSOR_TABLE), and the pair is explored.
Memories are compared as equivalent states, not identical layouts: behaviour is
compared at every paired state, and the raw memory pairing is checked against an
explicit table. Per-start L(s) and per-state failure are compared too.

Usage:
  python3 stage3/compare_v1/compare.py --graph AUTHOR_GRAPH.tsv --interpretation default --out DIR
  [--fault drop-candidate|drop-reply|successor-memory|empty-author]   (harness self-tests only)
"""
import argparse
import csv
import gzip
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter, deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
H4 = os.path.join(ROOT, "stage2", "harness_v4")
sys.path.insert(0, H4)
import engine as E                      # noqa: E402  (frozen harness v4)
from kqk_adapter import KQKAdapter, sqt  # noqa: E402  (frozen harness v4)
import kqk_mechanics as M               # noqa: E402  (frozen selector mechanics)

# My White-node memory mode -> author phases accepted as the same continuation.
# "proceed to X" re-checks entry, so it may meet the author's Mate when the move
# already created the confined final position (the author marks that on the move).
# v2: C2's continuation is "after Black's move, if there is a cage, proceed to phase two";
# the author keeps BuildCage, whose next move re-derives the phase from the position by the
# same entry conditions (starting_phase), so BuildCage is an accepted partner too.
SUCCESSOR_TABLE = {
    ("proceed", "P2"): {"ReachKnightDistance", "Mate", "BuildCage"},
    ("proceed", "P3"): {"ReachFinalCage", "Mate"},
    ("rule", "K1"): {"ContinuePreparation"},
    ("rule", "M1"): {"Mate"},
    ("rule", "F1"): {"ReachFinalCage"},
    ("rule", "C1"): {"BuildCage"},
    ("end",): {"Mate"},
}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


class RawCounter:
    """gzip writer that also records SHA-256, byte length and line count of the raw JSONL."""
    def __init__(self, path):
        self.gz = gzip.open(path, "wb", compresslevel=6)
        self.h = hashlib.sha256()
        self.n = 0
        self.rows = 0

    def write(self, obj):
        b = (json.dumps(obj, separators=(",", ":"), sort_keys=True) + "\n").encode()
        self.gz.write(b)
        self.h.update(b)
        self.n += len(b)
        self.rows += 1

    def close(self):
        self.gz.close()
        return {"raw_sha256": self.h.hexdigest(), "raw_bytes": self.n, "rows": self.rows}


def load_author(path, log):
    nodes, edges = {}, {}
    phase_re = re.compile(r"phase: (\w+)")
    with open(path) as f:
        head = [next(f).rstrip("\n").split("\t") for _ in range(2)]
        for line in f:
            p = line.rstrip("\n").split("\t")
            if p[0] == "node":
                i = int(p[1])
                nodes[i] = (p[2] == "1", p[3] == "1", None if p[4] == "-" else int(p[4]), p[5],
                            phase_re.search(p[6]).group(1))
            elif p[0] == "edge":
                i = int(p[1])
                edges.setdefault(i, []).append((int(p[2]), p[3], p[4], None if p[5] == "-" else int(p[5]), p[6]))
    log(f"author graph: {len(nodes)} nodes, {sum(len(v) for v in edges.values())} edges; header {head}")
    return head, nodes, edges


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--graph", required=True)
    ap.add_argument("--interpretation", choices=["default", "strict-star"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fault", choices=["none", "drop-candidate", "drop-reply", "successor-memory",
                                        "empty-author"], default="none")
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit("refusing to overwrite " + a.out)
    os.makedirs(a.out)
    logf = open(os.path.join(a.out, "compare.log"), "w", buffering=1)

    def log(*x):
        s = f"[{utc()}] " + " ".join(str(v) for v in x)
        print(s, flush=True)
        logf.write(s + "\n")

    ident = {"command": " ".join([sys.executable] + sys.argv), "start_utc": utc(), "python": sys.version,
             "comparator_sha256": {"compare.py": sha(__file__)},
             "harness_v4_sha256": {f: sha(os.path.join(H4, f)) for f in ("engine.py", "kqk_adapter.py")},
             "frozen_selector_sha256": {f: sha(os.path.join(ROOT, f)) for f in
                                        ("src/kqk_method.py", "src/kqk_mechanics.py")},
             "author_graph_sha256": sha(a.graph), "fault": a.fault}
    json.dump(ident, open(os.path.join(a.out, "identity.json"), "w"), indent=2)
    log("identity recorded", a.interpretation, "fault", a.fault)

    head, anodes, aedges = load_author(a.graph, log)
    if a.fault == "empty-author":
        anodes, aedges = {}, {}
    ad = KQKAdapter(strict_star=(a.interpretation == "strict-star"))
    my_starts = ad.starts()
    my_by_fen = {ad.describe(k)["fen"]: k for k in my_starts}
    a_roots = {v[3]: i for i, v in anodes.items() if v[0]}
    root_only_mine = sorted(set(my_by_fen) - set(a_roots))
    root_only_author = sorted(set(a_roots) - set(my_by_fen))
    log(f"starts: mine {len(my_by_fen)}, author {len(a_roots)}, only mine {len(root_only_mine)}, "
        f"only author {len(root_only_author)}")

    cache = {}

    def expand(k):
        e = cache.get(k)
        if e is None:
            e = cache[k] = ad.expand(k)
        return e

    def uci_white(key, lab):
        side, wk, wq, bk, mem = ad.decode(key)
        frm = wq if lab < 64 else wk
        return M.name(frm) + M.name(sqt(lab % 64))

    def mem_text(key):
        return ad.memory_text(key)

    C = Counter()
    mism = Counter()
    mism_examples = {}
    pair_table = Counter()
    states = RawCounter(os.path.join(a.out, "comparison-states.jsonl.gz"))
    mism_file = open(os.path.join(a.out, "comparison-mismatches.jsonl"), "w")
    seen_w, seen_b = set(), set()
    q = deque()
    for fen in sorted(set(my_by_fen) & set(a_roots)):
        q.append((my_by_fen[fen], a_roots[fen]))
        seen_w.add((my_by_fen[fen], a_roots[fen]))
    a_visited, my_visited = set(), set()
    fault_tick = Counter()

    def flag(kind, rec):
        mism[kind] += 1
        mism_examples.setdefault(kind, rec)

    t0 = time.time()
    while q:
        mk, ai = q.popleft()
        a_visited.add(ai)
        my_visited.add(mk)
        an = anodes[ai]
        ex = expand(mk)
        fen = an[3]
        my_fen = ad.describe(mk)["fen"].rsplit(" ", 2)[0]
        if my_fen != fen.rsplit(" ", 2)[0]:
            flag("position", {"fen": fen, "my_fen": my_fen})
        # ---- White candidate sets
        my_moves = {}
        o = 0
        for e in ex.edges:
            my_moves[uci_white(mk, e.label)] = e
        if a.fault == "drop-candidate" and my_moves and (mk % 97 == 0):
            my_moves.pop(sorted(my_moves)[-1])
            fault_tick["drop-candidate"] += 1
        a_choices = {}
        for (ci, white, black, target, label) in aedges.get(ai, []):
            a_choices.setdefault(white, {"label": label, "replies": []})["replies"].append((black, target))
        my_set, a_set = sorted(my_moves), sorted(a_choices)
        my_rule = ex.rule if (ex.edges or ex.flags & E.F_GAP) else None
        a_rules = sorted({c["label"].split()[0] for c in a_choices.values()})
        a_rule = a_rules[0] if len(a_rules) == 1 else (a_rules or None)
        C["white_states"] += 1
        C["white_candidate_sets"] += 1
        C["white_candidates_mine"] += len(my_set)
        C["white_candidates_author"] += len(a_set)
        kinds = []
        if my_set != a_set:
            kinds.append("candidate_set")
        if my_set and my_rule != a_rule:
            kinds.append("rule")
        # my node fails exactly where the author's graph marks `failed`: no move, a
        # stalemating move, or a Black reply that captures the queen
        my_failed = (not ex.edges) or bool(ex.flags & E.F_ERROR) or any(e.child == E.STALEMATE for e in ex.edges) \
            or any(be.child == E.QUEEN_LOST for e in ex.edges if e.child not in (E.MATE, E.STALEMATE)
                   for be in expand(e.child).edges)
        if my_failed != an[1]:
            kinds.append("failure_flag")
        succ_recs = []
        for mv in sorted(set(my_set) & set(a_set)):
            e = my_moves[mv]
            ch = a_choices[mv]
            C["white_candidates_compared"] += 1
            a_terminal = all(t is None and b == "-" for b, t in ch["replies"])
            my_terminal = e.child in (E.MATE, E.STALEMATE)
            # Black state
            if my_terminal or a_terminal:
                C["terminal_white_moves"] += 1
                if my_terminal != a_terminal:
                    kinds.append("successor_presence")
                succ_recs.append({"move": mv, "terminal": E.TERMINAL_NAMES.get(e.child, "?") if my_terminal else "author-terminal"})
                continue
            bex = expand(e.child)
            bk_from = M.name(ad.decode(e.child)[3])
            my_rep = {}
            for be in bex.edges:
                my_rep[bk_from + M.name(sqt(be.label))] = be.child
            a_targets = {b: t for b, t in ch["replies"]}
            a_next_mem = {anodes[t][4] for b, t in ch["replies"] if t is not None}
            a_next = sorted(a_next_mem)[0] if len(a_next_mem) == 1 else sorted(a_next_mem)
            if a.fault == "drop-reply" and my_rep and (e.child % 89 == 0):
                my_rep.pop(sorted(my_rep)[0])
                fault_tick["drop-reply"] += 1
            bkey = (e.child, str(a_next))
            new_b = bkey not in seen_b
            seen_b.add(bkey)
            b_kinds = []
            if sorted(my_rep) != sorted(a_targets):
                b_kinds.append("reply_set")
            b_succ = []
            for r in sorted(set(my_rep) & set(a_targets)):
                C["black_replies_compared"] += 1 if new_b else 0
                mc, at = my_rep[r], a_targets[r]
                if mc == E.QUEEN_LOST or at is None:
                    if not (mc == E.QUEEN_LOST and at is None):
                        b_kinds.append("successor_presence")
                    b_succ.append({"reply": r, "terminal": "queen captured"})
                    continue
                my_mode = ad.decode(mc)[4][1]
                a_phase = anodes[at][4]
                if a.fault == "successor-memory" and at % 101 == 0:
                    a_phase = "ReachKnightDistance" if a_phase != "ReachKnightDistance" else "BuildCage"
                    fault_tick["successor-memory"] += 1
                ok_mem = a_phase in SUCCESSOR_TABLE.get(tuple(my_mode), set())
                pair_table[(str(tuple(my_mode)), a_phase)] += 1 if new_b else 0
                if new_b:
                    C["successor_memories_compared"] += 1
                if not ok_mem:
                    b_kinds.append("successor_memory")
                b_succ.append({"reply": r, "my_memory": mem_text(mc), "author_memory": a_phase, "memory_match": ok_mem})
                if (mc, at) not in seen_w:
                    seen_w.add((mc, at))
                    q.append((mc, at))
            if new_b:
                C["black_states"] += 1
                C["black_reply_sets"] += 1
                C["black_replies_mine"] += len(my_rep)
                C["black_replies_author"] += len(a_targets)
                brec = {"side": "b", "fen": ad.describe(e.child)["fen"], "my_memory": mem_text(e.child),
                        "author_memory": a_next, "my_replies": sorted(my_rep), "author_replies": sorted(a_targets),
                        "successors": b_succ, "match": not b_kinds, "mismatch": sorted(set(b_kinds))}
                states.write(brec)
                for k in set(b_kinds):
                    flag(k, brec)
                if b_kinds:
                    mism_file.write(json.dumps(brec) + "\n")
            succ_recs.append({"move": mv, "my_black_memory": mem_text(e.child), "author_next_memory": a_next})
        rec = {"side": "w", "fen": fen, "my_memory": mem_text(mk), "author_memory": an[4],
               "my_rule": my_rule, "author_rule": a_rule, "my_candidates": my_set, "author_candidates": a_set,
               "successors": succ_recs, "match": not kinds, "mismatch": sorted(set(kinds))}
        states.write(rec)
        for k in set(kinds):
            flag(k, rec)
        if kinds:
            mism_file.write(json.dumps(rec) + "\n")
        if C["white_states"] % 50000 == 0:
            log(f"paired White states {C['white_states']}, queue {len(q)}, {time.time() - t0:.0f}s")
    mism_file.close()
    st = states.close()
    log("walk done")
    # per-start L(s)
    L_mismatch, L_compared = 0, 0
    per_start = os.path.join(ROOT, "stage2", "results", "harness_v4", a.interpretation, "per_start.csv")
    myL = {r["start_fen"]: (int(r["L"]) if r["L"] else None) for r in csv.DictReader(open(per_start))}
    for fen, ai in a_roots.items():
        if fen in myL:
            L_compared += 1
            if myL[fen] != anodes[ai][2]:
                L_mismatch += 1
                mism_examples.setdefault("L", {"fen": fen, "mine": myL[fen], "author": anodes[ai][2]})
    mism["L_per_start"] = L_mismatch
    # v2: coverage of my side: every White state of my frozen graph must be paired
    from engine import Graph
    g = Graph(ad, log=lambda *x: None)   # same adapter: memory indices in keys must agree
    g.build()
    my_white_total = sum(1 for v in range(g.n) if g.side[v] == 0)
    my_white_keys = {g.keys[v] for v in range(g.n) if g.side[v] == 0}
    log(f"my frozen graph: {g.n} nodes, {my_white_total} White states; paired {len(my_visited)}; "
        f"unpaired {len(my_white_keys - my_visited)}")
    summary = {
        "interpretation": a.interpretation, "fault_injected": a.fault,
        "starts": {"mine": len(my_by_fen), "author": len(a_roots), "paired": len(set(my_by_fen) & set(a_roots)),
                   "only_mine": len(root_only_mine), "only_author": len(root_only_author)},
        "paired_white_states": C["white_states"], "paired_black_states": C["black_states"],
        "compared_white_candidate_sets": C["white_candidate_sets"],
        "white_candidates": {"mine": C["white_candidates_mine"], "author": C["white_candidates_author"],
                             "compared": C["white_candidates_compared"], "game_ending": C["terminal_white_moves"]},
        "compared_black_reply_sets": C["black_reply_sets"],
        "black_replies": {"mine": C["black_replies_mine"], "author": C["black_replies_author"],
                          "compared": C["black_replies_compared"]},
        "compared_successor_memories": C["successor_memories_compared"],
        "per_start_L": {"compared": L_compared, "mismatches": L_mismatch},
        "coverage": {"author_nodes_total": len(anodes), "author_nodes_paired": len(a_visited),
                     "my_white_states_total": my_white_total,
                     "my_white_states_paired_distinct": len(my_visited)},
        "mismatches": {k: mism.get(k, 0) for k in ["position", "candidate_set", "rule", "failure_flag",
                                                    "reply_set", "successor_presence", "successor_memory",
                                                    "L_per_start"]},
        "successor_memory_pairs_observed": {f"{k[0]} <-> {k[1]}": v for k, v in sorted(pair_table.items())},
        "successor_table": {str(k): sorted(v) for k, v in SUCCESSOR_TABLE.items()},
        "comparison_states_file": dict(file="comparison-states.jsonl.gz", **st),
        "fault_injection_ticks": dict(fault_tick),
        "comparator_sha256": ident["comparator_sha256"]["compare.py"],
        "author_graph_sha256": ident["author_graph_sha256"],
        "command": ident["command"], "end_utc": utc(),
    }
    total_mism = sum(summary["mismatches"].values())
    complete = (summary["starts"]["paired"] == 144508 and not root_only_mine and not root_only_author
                and summary["coverage"]["author_nodes_paired"] == len(anodes) and len(anodes) > 0
                and len(my_visited) == my_white_total and my_white_keys <= my_visited
                and C["white_states"] > 0 and C["black_states"] > 0)
    summary["verdict"] = ("COMPLETE EQUIVALENCE" if complete and total_mism == 0 else
                          "NOT EQUIVALENT" if complete else "INCOMPLETE COMPARISON")
    json.dump(summary, open(os.path.join(a.out, "comparison-summary.json"), "w"), indent=2)
    json.dump({k: v for k, v in mism_examples.items()}, open(os.path.join(a.out, "mismatch-examples.json"), "w"),
              indent=2)
    log("verdict:", summary["verdict"], "mismatches:", summary["mismatches"])
    sys.exit(0)


if __name__ == "__main__":
    main()
