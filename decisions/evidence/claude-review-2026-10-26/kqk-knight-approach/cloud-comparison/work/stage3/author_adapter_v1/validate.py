"""Validate the comparison-only adapter against the unmodified author CLI graph.
For EVERY node of `kqk_daniel graph`, the adapter's actions (move, rule, successor
phase) must equal the graph's choices; the successor phase is checked wherever the
graph prints a target (terminal choices print none).
Run: python3 stage3/author_adapter_v1/validate.py GRAPH.tsv ADAPTER_BINARY OUT.txt
"""
import re
import subprocess
import sys

graph, binary, out = sys.argv[1:4]
nodes, choices = {}, {}
phase_re = re.compile(r"phase: (\w+)")
for line in open(graph):
    p = line.rstrip("\n").split("\t")
    if p[0] == "node":
        nodes[int(p[1])] = (p[5], phase_re.search(p[6]).group(1))
    elif p[0] == "edge":
        choices.setdefault(int(p[1]), {}).setdefault(p[3], [p[6].split()[0], set()])
        if p[5] != "-":
            choices[int(p[1])][p[3]][1].add(int(p[5]))
order = sorted(nodes)
inp = "".join(f"{nodes[i][0]}\t{nodes[i][1]}\n" for i in order)
res = subprocess.run([binary], input=inp, capture_output=True, text=True, check=True).stdout.splitlines()
build = res[0]
bad, checked_moves, checked_next = [], 0, 0
for i, line in zip(order, res[1:]):
    f = line.split("\t")
    got = {}
    if f[2] != "0":
        for item in f[3].split(" "):
            mv, rule, nxt = item.split(":")
            got[mv] = (rule, nxt)
    exp = choices.get(i, {})
    if set(got) != set(exp):
        bad.append((i, "moves", sorted(got), sorted(exp)))
        continue
    for mv, (rule, targets) in exp.items():
        checked_moves += 1
        if got[mv][0] != rule:
            bad.append((i, "rule", mv, got[mv][0], rule))
        for t in targets:
            checked_next += 1
            if nodes[t][1] != got[mv][1]:
                bad.append((i, "next", mv, got[mv][1], nodes[t][1]))
report = (f"{build}\nnodes validated: {len(order)}\nmoves compared: {checked_moves}\n"
          f"successor phases compared: {checked_next}\nmismatches: {len(bad)}\n"
          + "".join(f"{b}\n" for b in bad[:50]) + ("RESULT: PASS\n" if not bad else "RESULT: FAIL\n"))
open(out, "w").write(report)
print(report)
sys.exit(0 if not bad else 1)
