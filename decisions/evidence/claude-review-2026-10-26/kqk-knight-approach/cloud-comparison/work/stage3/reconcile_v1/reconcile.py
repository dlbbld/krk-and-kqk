"""Reconcile first-reading findings with reachability and with the author's code (v1).

1. Hand-set memories (positions.md P1-P13): my frozen selector's candidates and the
   author's (validated adapter, same position, the author phase that corresponds to my
   memory by the comparison's correspondence table). These states are NOT reachable
   from any legal start (measurement + comparison); this documents code behaviour only.
2. The reached K1-already-at-knight-distance states (stage-two findings file): which
   author memory they pair with and whether candidate sets matched (comparison-states).
Run: python3 stage3/reconcile_v1/reconcile.py ADAPTER_BINARY OUT_DIR
"""
import gzip
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
import kqk_mechanics as M   # noqa: E402  (frozen)
import kqk_method as K      # noqa: E402  (frozen)

binary, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=False)
MAP = {("P1", ("rule", "C1")): "BuildCage", ("P2", ("rule", "K1")): "ContinuePreparation",
       ("P3", ("rule", "F1")): "ReachFinalCage", (None, ("start",)): None}
CASES = [  # positions.md (frozen first stage)
    ("P1", "8/8/8/8/5Q2/7K/8/k7 w - - 0 1", "P3", ("rule", "F1")),
    ("P2", "8/8/3Q4/8/8/8/8/k5K1 w - - 0 1", "P3", ("rule", "F1")),
    ("P3", "8/8/6Q1/8/8/7K/8/k7 w - - 0 1", "P3", ("rule", "F1")),
    ("P4", "8/8/8/3Q4/8/8/8/k2K4 w - - 0 1", "P3", ("rule", "F1")),
    ("P5", "7K/8/8/8/8/1k6/8/Q7 w - - 0 1", "P3", ("rule", "F1")),
    ("P6", "8/6k1/8/6KQ/8/8/8/8 w - - 0 1", "P3", ("rule", "F1")),
    ("P7", "8/8/8/4Q3/5K2/3k4/8/8 w - - 0 1", "P2", ("rule", "K1")),
    ("P8", "8/8/8/8/8/6K1/7Q/5k2 w - - 0 1", "P2", ("rule", "K1")),
    ("P13", "8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1", "P2", ("rule", "K1")),
    ("P9", "1Q6/8/8/8/8/K7/8/k7 w - - 0 1", "P1", ("rule", "C1")),
]


def mine(fen, phase, mode, strict):
    p = M.from_fen(fen)
    m = K.Method(strict_star=strict)
    m.phase, m.mode = phase, mode
    try:
        d = m.choose(p)
    except K.InstructionGap as g:
        return {"rule": g.rule, "moves": [], "gap": g.reason}
    mv = sorted(M.name(c.frm) + M.name(c.to) for c in d.candidates)
    res = {"rule": d.rule, "moves": mv}
    after = {}
    for c in d.candidates:
        pa = M.apply_white(p, c)
        after[M.name(c.frm) + M.name(c.to)] = M.black_status(pa)
    res["result_after_move"] = after
    return res


inp = "".join(f"{fen}\t{MAP[(ph, md)]}\n" for _, fen, ph, md in CASES)
lines = subprocess.run([binary], input=inp, capture_output=True, text=True, check=True).stdout.splitlines()
rows = []
for (cid, fen, ph, md), line in zip(CASES, lines[1:]):
    f = line.split("\t")
    author = []
    if f[2] != "0":
        author = sorted(x.split(":")[0] + " " + x.split(":")[1] + "->" + x.split(":")[2] for x in f[3].split(" "))
    rows.append({"case": cid, "fen": fen, "my_memory": f"{ph}, {md}", "author_phase": f[1],
                 "mine_default": mine(fen, ph, md, False), "mine_strict": mine(fen, ph, md, True),
                 "author_actions": author})
json.dump({"adapter_build_id": lines[0], "cases": rows}, open(os.path.join(out, "handset.json"), "w"), indent=2)

# reached K1-already states: pairing and match in the default comparison
k1 = [json.loads(l) for l in open(os.path.join(ROOT, "stage2/results/harness_v4/default/findings/"
                                               "K1_with_queen_already_at_knight_distance.jsonl"))]
want = {(r["fen"].rsplit(" ", 2)[0], r["memory"]) for r in k1}
found, author_mem, matched, author_moves = 0, {}, 0, {}
with gzip.open(os.path.join(ROOT, "stage3/compare_v2/runs/default/comparison-states.jsonl.gz"), "rt") as f:
    for line in f:
        r = json.loads(line)
        if r["side"] != "w":
            continue
        key = (r["fen"].rsplit(" ", 2)[0], r["my_memory"])
        if key in want:
            found += 1
            author_mem[r["author_memory"]] = author_mem.get(r["author_memory"], 0) + 1
            matched += r["match"]
            n = len(r["author_candidates"])
            author_moves[n] = author_moves.get(n, 0) + 1
k1sum = {"reached_positions_in_stage_two_findings": len(k1), "paired_records_found": found,
         "author_memory_at_these_states": author_mem, "records_fully_matching": matched,
         "author_candidate_count_histogram": author_moves}
json.dump(k1sum, open(os.path.join(out, "k1_already.json"), "w"), indent=2)
print(json.dumps(k1sum, indent=1))
for r in rows:
    print(r["case"], r["author_phase"], "| mine:", r["mine_default"]["rule"], r["mine_default"]["moves"],
          "| strict:", r["mine_strict"]["rule"], r["mine_strict"]["moves"], "| author:", r["author_actions"])
