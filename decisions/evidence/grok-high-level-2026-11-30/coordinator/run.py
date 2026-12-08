#!/usr/bin/env python3
"""Run one Grok high-level review (one stage) and freeze it. usage: run.py <method>"""
import subprocess, sys, time
R = "/Users/claudecode/review-high-level"
M = sys.argv[1]
W = f"/Users/reviewer/high-level/grok/{M}"
PROMPT = "Read prompt.md in this folder and follow it."
INTERRUPTED = "Your previous run was interrupted. Continue the task from where you stopped."
UNFINISHED = "Your previous run ended before all requested files were written. Continue the task from where you stopped."
REQUIRED = ("per-start.tsv", "reached.tsv", "measurement.md", "companion-review.md", "text-gaps.md", "access.md")


def ended(tag):
    try:
        lines = open(f"{R}/{M}/grok/{tag}-stream.jsonl").read().splitlines()[-3:]
    except FileNotFoundError:
        return False
    return any('"type":"end"' in l.replace(" ", "") and "end_turn" in l for l in lines)


def missing():
    have = subprocess.run(["sudo", "-n", "-u", "reviewer", "/bin/ls", W], capture_output=True, text=True, cwd="/tmp").stdout.split()
    return [name for name in REQUIRED if name not in have]


subprocess.run([f"{R}/bin/prepare_grok.sh", M], check=True)
tag, text, notes = "run", PROMPT, []
for attempt in range(5):
    code = subprocess.run([f"{R}/bin/launch_grok.sh", M, tag, text]).returncode
    normal = code == 0 and ended(tag)
    lack = missing()
    if normal and not lack:
        break
    if normal:
        notes.append(f"{tag} ended normally without {', '.join(lack)}; resumed with: {UNFINISHED}")
        text = UNFINISHED
    else:
        notes.append(f"{tag} exited {code} without a normal end; resumed with: {INTERRUPTED}")
        text = INTERRUPTED
        time.sleep(300)
    tag = f"retry{attempt + 1}"
else:
    notes.append("gave up after five launches; missing: " + ", ".join(missing()))
subprocess.run([f"{R}/bin/freeze_grok.sh", M, PROMPT, "; ".join(notes)], check=True)
print(f"{M} frozen; notes: {'; '.join(notes) or 'none'}", flush=True)
print("grok high-level review complete; workspace kept until reviewed", flush=True)
