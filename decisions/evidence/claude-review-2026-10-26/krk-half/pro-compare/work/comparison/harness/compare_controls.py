#!/usr/bin/env python3
"""compare_controls.py - negative controls for compare_paired.py (they test the comparison
harness, not either method).

Each control perturbs ONE input copy (author dump, frozen L file) or wraps the frozen selector
in memory (the file krk_method.py is untouched and still hash-checked), runs compare_paired.main
on the full domain, and checks that the expected mismatch counters become non-zero. A control
passes only if every expected counter is > 0.

Usage: PYTHONPATH=/mechanics PYTHONDONTWRITEBYTECODE=1 python3 comparison/harness/compare_controls.py \
          --out comparison/results/controls
"""
import argparse
import gzip
import importlib.util
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(os.path.dirname(HERE))
DUMP = os.path.join(WORK, "comparison/results/author_adapter_dump.tsv")
GRAPH = os.path.join(WORK, "comparison/author-cli/graph.tsv")
STARTS = os.path.join(WORK, "full-v4/starts.csv.gz")

RUNNER = r'''
import importlib.util, sys, types, chess
sys.path.insert(0, {work!r})
spec = importlib.util.spec_from_file_location("krk_method_real", {work!r} + "/krk_method.py")
real = importlib.util.module_from_spec(spec); sys.modules["krk_method_real"] = real; spec.loader.exec_module(real)
mode = {mode!r}
done = [0]
def candidates(board, mem):
    cs = real.candidates(board, mem)
    if mode == "mine_memory" and cs and cs[0].rule == "B2" and done[0] < 1:
        done[0] += 1
        cs = [real.Candidate(c.move, c.rule, real.Memory(phase="one", proceed_to="two"), c.starred,
                             c.terminal_authorized, c.note) for c in cs]
    if mode == "mine_extra" and cs and cs[0].rule == "FR5" and done[0] < 1:
        legal = sorted((m for m in board.legal_moves if m not in [c.move for c in cs]), key=lambda m: m.uci())
        if legal:
            done[0] += 1
            cs = cs + [real.Candidate(legal[0], cs[0].rule, cs[0].memory_after, True, False, "control")]
    return cs
shim = types.ModuleType("krk_method")
shim.candidates, shim.Memory, shim.InstructionGap = candidates, real.Memory, real.InstructionGap
sys.modules["krk_method"] = shim
sys.argv = ["compare_paired.py"] + {args!r}
spec2 = importlib.util.spec_from_file_location("compare_paired", {harness!r})
cp = importlib.util.module_from_spec(spec2); sys.modules["compare_paired"] = cp; spec2.loader.exec_module(cp)
cp.main()
'''


def perturb_dump(src, dst, mode):
    """Change exactly one 'act' line of the adapter dump. Returns a description."""
    lines = open(src).read().split("\n")
    desc = None
    for i, line in enumerate(lines):
        p = line.split("\t")
        if p[0] != "act":
            continue
        if mode == "author_drop" and p[2] == "1":            # second action of a node: drop it
            desc = "dropped " + line[:120]
            lines[i] = None
            break
        if mode == "author_rule" and p[4].startswith("FR1 "):
            p[4] = "FR2 Half-cage tightening square attacked"
            desc = "relabelled FR1->FR2 at node " + p[1]
            lines[i] = "\t".join(p)
            break
        if mode == "author_memory" and p[4].startswith("FR5 ") and p[9]:
            p[6] = p[6].replace("Some(Rank)", "Some(File)")
            desc = "axis Rank->File after FR5 at node " + p[1]
            lines[i] = "\t".join(p)
            break
        if mode == "author_reply" and len(p[9].split(",")) >= 2:
            r, t = p[9].split(","), p[10].split(",")
            p[9], p[10] = ",".join(r[1:]), ",".join(t[1:])
            desc = "dropped reply %s at node %s" % (r[0], p[1])
            lines[i] = "\t".join(p)
            break
        if mode == "author_terminal_memory" and p[4].startswith("FR4 ") and p[9] == "":
            p[6] = p[6].replace("Some(Rank)", "Some(File)")
            desc = "terminal FR4 memory Rank->File at node " + p[1]
            lines[i] = "\t".join(p)
            break
    assert desc, mode
    with open(dst, "w") as fh:
        fh.write("\n".join(x for x in lines if x is not None))
    return desc


def perturb_L(src, dst):
    with gzip.open(src, "rt") as fi, gzip.open(dst, "wt") as fo:
        fo.write(next(fi))
        first = True
        for line in fi:
            if first:
                f = line.rstrip("\n").split(",")
                f[2] = str(int(f[2]) + 1)
                line = ",".join(f) + "\n"
                first = False
            fo.write(line)
    return "L+1 on the first start row"


CONTROLS = [
    ("author_drop", ["white_candidate_set", "adapter_vs_cli_graph"]),
    ("author_rule", ["white_rule", "adapter_vs_cli_graph"]),
    ("author_memory", ["successor_memory", "white_state_memory"]),
    ("author_reply", ["black_reply_set", "adapter_vs_cli_graph"]),
    ("author_terminal_memory", ["successor_memory_terminal"]),
    ("mine_memory", ["successor_memory", "white_state_memory"]),
    ("mine_extra", ["white_candidate_set"]),
    ("frozen_L", ["L_paired_vs_frozen", "L_frozen_vs_author"]),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    results = []
    for name, expect in CONTROLS:
        if a.only and name not in a.only.split(","):
            continue
        d = os.path.join(a.out, name)
        os.makedirs(d, exist_ok=True)
        dump, starts, mode = DUMP, STARTS, "none"
        if name.startswith("author_"):
            dump = os.path.join(d, "dump.tsv")
            desc = perturb_dump(DUMP, dump, name)
        elif name == "frozen_L":
            starts = os.path.join(d, "starts.csv.gz")
            desc = perturb_L(STARTS, starts)
        else:
            mode = name
            desc = "selector wrapper: " + name
        args = ["--adapter", dump, "--author-graph", GRAPH, "--frozen-starts", starts, "--out", d,
                "--states", "/dev/null", "--summary", os.path.join(d, "summary.json")]
        code = RUNNER.format(work=WORK, mode=mode, args=args, harness=os.path.join(HERE, "compare_paired.py"))
        with open(os.path.join(d, "stdout.txt"), "w") as fo:
            rc = subprocess.call([sys.executable, "-c", code], stdout=fo, stderr=subprocess.STDOUT, cwd=WORK)
        s = json.load(open(os.path.join(d, "summary.json"))) if rc == 0 else {"mismatches": {}}
        got = {k: s["mismatches"].get(k, 0) for k in expect}
        ok = rc == 0 and all(v > 0 for v in got.values())
        nonzero = {k: v for k, v in s["mismatches"].items() if v}
        results.append({"control": name, "perturbation": desc, "exit": rc, "expected_nonzero": got,
                        "all_nonzero_counters": nonzero, "pass": ok})
        if name.startswith("author_") and os.path.exists(dump):
            os.remove(dump)                       # large perturbed copy; recreated by this script
        print(json.dumps(results[-1]), flush=True)
    json.dump(results, open(os.path.join(a.out, "controls_result.json"), "w"), indent=1)
    print("PASSED %d/%d" % (sum(r["pass"] for r in results), len(results)))


if __name__ == "__main__":
    main()
