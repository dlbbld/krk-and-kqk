#!/usr/bin/env python3
"""provenance_check.py - reconcile coordinator-provenance/ with the frozen stage-two records.

Read-only. Checks (1) the coordinator manifest's file and trace hashes, (2) the coordinator's
recorded input hashes against the current workspace, (3) the original full-run stdout against
full-v4 outputs and the reviewer's reproduction log, and (4) facts in the interrupted
preparation trace (model, end reason, files written, hashes printed).

Usage: python3 -I comparison/harness/provenance_check.py /work > comparison/logs/provenance_check.log
"""
import collections
import hashlib
import json
import os
import re
import sys

W = sys.argv[1] if len(sys.argv) > 1 else "/work"
P = os.path.join(W, "coordinator-provenance")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


man = json.load(open(os.path.join(P, "manifest.json")))
print("== 1. manifest hashes")
for rel, h in man["file_sha256_raw"].items():
    p = os.path.join(W, rel)
    print(" ", rel, "OK" if os.path.exists(p) and sha(p) == h else "MISMATCH/ABSENT")
for rel, h in man["trace_sha256_raw"].items():
    p = os.path.join(P, rel)
    print(" ", "coordinator-provenance/" + rel, "OK" if os.path.exists(p) and sha(p) == h else "MISMATCH/ABSENT")
print("  derived_artifacts:", man.get("derived_artifacts"))
print("  graph_retention:", man.get("graph_retention"))

print("== 2. coordinator run inputs vs current workspace")
acc = json.load(open(os.path.join(P, "coordinator-measure-access.json")))
c = collections.Counter()
diffs = []
for rel, h in acc["input_files_sha256_raw"].items():
    p = os.path.join(W, rel)
    if not os.path.exists(p):
        c["absent_now"] += 1
        diffs.append(("absent", rel))
    elif sha(p) == h:
        c["identical"] += 1
    else:
        c["different_now"] += 1
        diffs.append(("different", rel))
print(" ", dict(c), "of", len(acc["input_files_sha256_raw"]))
for d in diffs:
    print("   ", d)
for k in ("stage", "committed_inputs", "harness_sha256_raw", "selector_sha256_raw", "network", "modifications",
          "started_utc", "finished_utc", "seconds", "exit_code"):
    print("  %s: %s" % (k, acc.get(k)))
print("  sandbox --unshare-net present:", "--unshare-net" in acc["command"])

print("== 3. original full-run stdout")
out = open(os.path.join(P, "coordinator-measure-stdout.log")).read()
print("  stderr bytes:", os.path.getsize(os.path.join(P, "coordinator-measure-stderr.log")))
summ = json.load(open(os.path.join(W, "full-v4/summary.json")))
for key, pat in (("states", r"explore done: nodes ([\d,]+)"), ("edges", r"edges ([\d,]+) in"),):
    m = re.search(pat, out)
    v = int(m.group(1).replace(",", "")) if m else None
    print("  stdout %s=%s summary=%s" % (key, v, summ["graph"]["states" if key == "states" else "edges"]))
print("  stdout exit line:", [l for l in out.splitlines() if "end exit status" in l])
rep = open(os.path.join(W, "stage2-analysis/repro-v4-by-reviewer/stdout.txt")).read()
strip = lambda s: [re.sub(r"^\[[^\]]*\] ", "", l) for l in s.splitlines()]
a, b = strip(out), strip(rep)
import difflib
norm = lambda ls: [re.sub(r"(rate [\d,]+/s|elapsed \d+s|in [\d.]+s|maxrss \d+ MB|\(\d+\.\ds\)|; \d+s )", "<t>", l)
                   for l in ls]
d = list(difflib.unified_diff(norm(a), norm(b), "original-full-v4-stdout", "reviewer-repro-stdout", n=0, lineterm=""))
print("  original %d lines, reproduction %d lines; aligned diff after removing timestamps/timings:" % (len(a), len(b)))
for l in d:
    print("    " + l[:160])

print("== 4. interrupted preparation trace")
pa = json.load(open(os.path.join(P, "measure-prepare-access.json")))
for k in ("stage", "started_utc", "finished_utc", "exit_code", "cli_version", "context", "network_scope", "credentials"):
    print("  %s: %s" % (k, pa.get(k)))
models, writes, denials, result = collections.Counter(), [], [], None
bash_writes = collections.Counter()
hashes_seen = set()
for line in open(os.path.join(P, "measure-prepare-stream.jsonl")):
    o = json.loads(line)
    if o.get("type") == "system" and o.get("subtype") == "init":
        print("  init model:", o.get("model"), "| tools:", o.get("tools"), "| apiKeySource:", o.get("apiKeySource"))
    if o.get("type") == "assistant":
        models[o["message"].get("model")] += 1
        for blk in o["message"].get("content", []):
            if blk.get("type") == "tool_use":
                inp = blk.get("input", {})
                if blk["name"] in ("Write", "Edit"):
                    writes.append((blk["name"], inp.get("file_path")))
                elif blk["name"] == "Bash":
                    cmd = inp.get("command", "")
                    for m in re.finditer(r"(?:cat|tee)\s*>{1,2}?\s*([\w./-]+)|>\s*([\w./-]+\.(?:py|md|txt|log|json))", cmd):
                        bash_writes[m.group(1) or m.group(2)] += 1
    if o.get("type") == "user":
        txt = json.dumps(o)
        hashes_seen.update(re.findall(r"[0-9a-f]{64}", txt))
    if o.get("type") == "system" and o.get("subtype") == "permission_denied":
        denials.append(json.dumps(o)[:300])
    if o.get("type") == "result":
        result = o
print("  assistant model ids:", dict(models))
print("  Write/Edit tool calls:", len(writes))
for w in writes:
    print("    ", w)
print("  Bash redirection targets (cat/tee/>):", dict(bash_writes))
print("  permission denials:", denials)
print("  result: subtype=%s is_error=%s terminal_reason=%s result=%r turns=%s" % (
    result.get("subtype"), result.get("is_error"), result.get("terminal_reason"), result.get("result"),
    result.get("num_turns")))
for name, h in (("harness v4", "7cc28b63fb385b7400408658d0da0da15824105bb6d07e5ce9653dec021f530a"),
                ("controls v2", "29b722cc56f1954f3b6d81aa86daf3f60a225b1f73b3b78c0104940ff6a0f65e"),
                ("selector", "769c0a5153fe7540fdc52497893213c3c05e8990935cf3f36c57205884139ab5")):
    print("  %s hash printed in a tool result of the trace: %s" % (name, h in hashes_seen))
print("  measurement-plan.md present in workspace:", os.path.exists(os.path.join(W, "measurement-plan.md")))
