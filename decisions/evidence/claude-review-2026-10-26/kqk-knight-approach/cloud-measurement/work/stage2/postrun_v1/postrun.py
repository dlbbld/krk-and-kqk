"""Post-run reanalysis v1 (separate identity; does not modify any run output).

Uses harness v4 (unchanged) to rebuild the graph of one interpretation, first
asserting that it reproduces the original run's summary.json and per_start.csv,
then adds statistics the run did not report:
  * rule census: reached White positions and affected starts per selecting rule
  * every reached application of a (*) rule (condition held) and its move count,
    recomputed with the frozen Method.choose trace
  * which rules deliver the game-ending White moves
  * replay of the longest mating line of every start with maximal L, using one
    persistent frozen Method object (as src/play.py does)
  * naive-oracle cross-check of L on a seeded random sample of starts
Run: python3 stage2/postrun_v1/postrun.py --interpretation default --out stage2/postrun_v1/output/default
"""
import argparse
import csv
import hashlib
import json
import os
import random
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
H4 = os.path.join(ROOT, "stage2", "harness_v4")
sys.path.insert(0, H4)
import engine as E                       # noqa: E402
from engine import Graph                 # noqa: E402
from kqk_adapter import KQKAdapter, sqt  # noqa: E402
from naive_oracle import naive           # noqa: E402
import kqk_mechanics as M                # noqa: E402
import kqk_method as K                   # noqa: E402

STAR = ["ZB1", "K3", "F1", "F2", "M2"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--interpretation", choices=["default", "strict-star"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", type=int, default=150)
    ap.add_argument("--seed", type=int, default=20261026)
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit("refusing to overwrite " + a.out)
    os.makedirs(a.out)
    run_dir = os.path.join(ROOT, "stage2", "results", "harness_v4", a.interpretation)
    log = open(os.path.join(a.out, "postrun.log"), "w", buffering=1)
    def say(*x):
        s = f"[{utc()}] " + " ".join(str(v) for v in x)
        print(s, flush=True)
        log.write(s + "\n")
    ident = {"command": " ".join([sys.executable] + sys.argv), "start_utc": utc(),
             "postrun_sha256": {"postrun.py": sha(__file__)},
             "harness_v4_sha256": {f: sha(os.path.join(H4, f)) for f in
                                   ("engine.py", "kqk_adapter.py", "naive_oracle.py", "run_measurement.py")},
             "frozen_sha256": {f: sha(os.path.join(ROOT, f)) for f in
                               ("src/kqk_method.py", "src/kqk_mechanics.py", "instructions.md")},
             "original_run_files_sha256": {f: sha(os.path.join(run_dir, f)) for f in
                                           ("summary.json", "per_start.csv", "identity.json", "run.log")}}
    json.dump(ident, open(os.path.join(a.out, "identity.json"), "w"), indent=2)
    strict = a.interpretation == "strict-star"
    ad = KQKAdapter(strict_star=strict)
    g = Graph(ad, log=say)
    g.build()
    g.analyse()
    summ = json.load(open(os.path.join(run_dir, "summary.json")))
    rows = list(csv.DictReader(open(os.path.join(run_dir, "per_start.csv"))))
    res = g.start_results()
    same = (g.n == summ["graph"]["nodes"] and len(g.child) == summ["graph"]["edges"] and len(res) == len(rows)
            and all(ad.describe(g.keys[s])["fen"] == r["start_fen"] and str(L) == r["L"]
                    for (s, f, L, w), r in zip(res, rows)))
    say("reproduces original run:", same)
    out = {"interpretation": a.interpretation, "reproduces_original_run": same}

    # rule census and (*) applications
    sel_nodes, sel_starts_bits = {}, {}
    star_apps = {r: {} for r in STAR}
    mate_rules = {}
    rules = sorted(set(r for r in g.rule if r))
    bit = {r: i for i, r in enumerate(rules + [f"*{r}" for r in STAR])}
    own = [0] * g.n
    for v in range(g.n):
        if g.side[v] != 0 or g.cnt[v] == 0:
            continue
        r = g.rule[v]
        sel_nodes[r] = sel_nodes.get(r, 0) + 1
        own[v] |= 1 << bit[r]
        o, k = g.off[v], g.cnt[v]
        for j in range(k):
            c = g.child[o + j]
            if c < 0:
                name = E.TERMINAL_NAMES[c]
                mate_rules.setdefault(name, {}).setdefault(r, 0)
                mate_rules[name][r] += 1
        side, wk, wq, bk, mem = ad.decode(g.keys[v])
        m = K.Method(strict_star=strict)
        m.phase, m.mode = mem[0], mem[1]
        if mem[2] is not None:
            m.last_rule = mem[2]
        d = m.choose(M.Pos(wk, wq, bk, True))
        for t in d.trace:
            mt = re.match(r"(\w+): condition holds; (\d+) candidate", t)
            if mt and mt.group(1) in STAR:
                n = int(mt.group(2))
                star_apps[mt.group(1)][n] = star_apps[mt.group(1)].get(n, 0) + 1
                own[v] |= 1 << bit["*" + mt.group(1)]
    reach = [0] * g.n
    for comp in g.comps:
        x = 0
        for v in comp:
            x |= own[v]
            for c in g.children(v):
                if c >= 0 and g.comp[c] != g.comp[v]:
                    x |= reach[c]
        for v in comp:
            reach[v] = x
    starts_per = {name: sum(1 for s in g.starts if reach[s] >> i & 1) for name, i in bit.items()}
    out["rule_census"] = {r: {"reached_white_positions_selected": sel_nodes.get(r, 0),
                              "starts_reaching": starts_per[r]} for r in rules}
    out["rules_never_selected"] = sorted(set(K.RULE_PHASE) - set(rules))
    out["star_rule_applications"] = {r: {"moves_supplied_histogram": {str(k): v for k, v in sorted(star_apps[r].items())},
                                         "starts_reaching_an_application": starts_per["*" + r]} for r in STAR}
    out["game_ending_white_moves_by_rule"] = mate_rules
    say("census done")

    # longest-line replay for every start with maximal L
    Ls = [L for s, f, L, w in res]
    mx = max(Ls)
    tops = [s for s, f, L, w in res if L == mx]
    ok_all = True
    for s in tops:
        edges = g.longest_mating_line(s)
        side, wk, wq, bk, mem = ad.decode(g.keys[s])
        p = M.Pos(wk, wq, bk, True)
        m = K.Method(strict_star=strict)
        nwhite, mated = 0, False
        for e in edges:
            lab = g.label[e]
            if p.white_to_move:
                d = m.choose(p)
                piece = "Q" if lab < 64 else "K"
                mv = M.Move(piece, p.wq if piece == "Q" else p.wk, sqt(lab % 64))
                ok_all &= mv in d.candidates
                pa = M.apply_white(p, mv)
                m.after_white(d, mv, p, pa)
                nwhite += 1
                if M.black_status(pa) == "mate":
                    mated = True
                    break
                p = pa
            else:
                to = sqt(lab)
                ok_all &= to in M.black_king_destinations(p)
                p = M.apply_black(p, to)
                m.after_black(p)
        ok_all &= mated and nwhite == mx
    out["longest_line_replay"] = {"max_L": mx, "starts_with_max_L": len(tops), "all_replayed_to_mate_in_max_L": ok_all}
    say("replay done", ok_all)

    # naive-oracle sample
    rng = random.Random(a.seed)
    sample = rng.sample(range(len(res)), a.sample)
    agree = skipped = disagree = 0
    for i in sample:
        s, f, L, w = res[i]
        nv = naive(ad, g.keys[s], budget=400_000)
        if nv is None:
            skipped += 1
        elif nv["L"] == (L if L >= 0 else None) and not (nv["flags"] & E.FAILURE_MASK):
            agree += 1
        else:
            disagree += 1
    out["naive_sample"] = {"seed": a.seed, "sampled": a.sample, "agree": agree, "disagree": disagree,
                           "skipped_budget_400000_calls": skipped}
    say("naive sample:", out["naive_sample"])
    out["end_utc"] = utc()
    json.dump(out, open(os.path.join(a.out, "postrun.json"), "w"), indent=2)
    say("done")


if __name__ == "__main__":
    main()
