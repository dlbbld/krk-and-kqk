#!/usr/bin/env python3
"""Run Grok stages one to three for the KRK half-board review of 2026-11-18 (same flow as the KRK quarter-board and KQK Knight Follow reviews of that day)."""
import subprocess, sys, time
R = "/Users/claudecode/review-krk-half-2026-11-18"
M = "krk-half"
PROMPTS = {
    "stage1": "Read prompt.md and instructions.md in this folder, then follow prompt.md.",
    "stage2": "Your first-stage artifacts are saved. Read 02-measure.md in this folder and follow it.",
    "stage3": "Your first two stages are complete. Read 03-compare.md in this folder and follow it.",
}
RECOVERY = "Your previous run was interrupted. Continue the task from where you stopped."


def ended(tag):
    try:
        lines = open(f"{R}/{M}/grok/{tag}-stream.jsonl").read().splitlines()[-3:]
    except FileNotFoundError:
        return False
    return any('"type":"end"' in l.replace(" ", "") and "end_turn" in l for l in lines)


subprocess.run([f"{R}/bin/prepare_grok.sh", M], check=True)
for stage in ("stage1", "stage2", "stage3"):
    tag, text, notes = stage, PROMPTS[stage], []
    for attempt in range(4):
        code = subprocess.run([f"{R}/bin/launch_grok.sh", M, tag, text]).returncode
        if code == 0 and ended(tag):
            break
        notes.append(f"{tag} exited {code} without a normal end")
        time.sleep(300)
        tag, text = f"{stage}-retry{attempt + 1}", RECOVERY
    note = "; ".join(notes + ([f"resumed with: {RECOVERY}"] if notes else []))
    subprocess.run([f"{R}/bin/freeze_grok.sh", M, stage, PROMPTS[stage], note], check=True)
    print(f"{M} {stage} frozen", flush=True)
print("grok krk half-board stages complete; workspace kept until reviewed", flush=True)
