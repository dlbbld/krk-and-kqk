#!/usr/bin/env python3
"""Run Grok's KRK half-board review of 2026-12-02: stages one to three and the optional fourth stage.

The reviewer writes the reading and the selector. Between the stages the coordinator runs the shared checker
and the paired comparison on the frozen selector (run_checker.sh, run_compare.sh). Every stage is frozen
before the next begins. The driver stops, and starts nothing further, when a result needs a decision:
no selector, an incomplete blind walk, a corrected selector, or a comparison that did not complete.

usage: run_review.py [first stage, default stage1]
"""
import glob, os, subprocess, sys, time
R = "/Users/claudecode/review-krk-half-2026-12-02"
M = "krk-half"
STAGES = ("stage1", "stage2", "stage3", "stage4")
PROMPTS = {
    "stage1": "Read prompt.md, instructions.md and selector-interface.md in this folder, then follow prompt.md.",
    "stage2": "Your first-stage artifacts are saved. Read 02-measure.md in this folder and follow it.",
    "stage3": "Your first two stages are complete. Read 03-compare.md in this folder and follow it.",
    "stage4": "Your first three stages are complete. Read 04-explanations-and-companion.md in this folder and follow it.",
}
RECOVERY = "Your previous run was interrupted. Continue the task from where you stopped."


def say(text):
    print(time.strftime("%H:%M:%S"), text, flush=True)


def step(*args):
    code = subprocess.run([f"{R}/bin/{args[0]}", *args[1:]]).returncode
    if code:
        say(f"STOPPED: {' '.join(args)} exited {code}")
        sys.exit(code)


def ended(tag):
    try:
        lines = open(f"{R}/{M}/grok/{tag}-stream.jsonl").read().splitlines()[-3:]
    except FileNotFoundError:
        return False
    return any('"type":"end"' in l.replace(" ", "") and "end_turn" in l for l in lines)


def frozen(stage, name):
    return os.path.exists(f"{R}/{M}/grok/{stage}-frozen/workspace/{name}")


first = sys.argv[1] if len(sys.argv) > 1 else "stage1"
for stage in STAGES[STAGES.index(first):]:
    if stage == "stage1":
        step("prepare_grok.sh")
    elif stage == "stage2":
        step("run_checker.sh", "stage1", "selector.py", "blind-original")
        for path in sorted(glob.glob(f"{R}/{M}/grok/stage1-frozen/workspace/selector-*.py")):
            name = os.path.basename(path)
            step("run_checker.sh", "stage1", name, "blind-" + name[len("selector-"):-3])
        step("give_stage.sh", "stage2")
    elif stage == "stage3":
        if frozen("stage2", "selector-corrected.py"):
            step("run_checker.sh", "stage2", "selector-corrected.py", "run-corrected")
            say("STOPPED: the reviewer saved a corrected selector; its separate result is in run-corrected. Decide what is compared.")
            sys.exit(7)
        step("run_compare.sh")
        step("give_stage.sh", "stage3")
    else:
        step("give_stage.sh", "stage4")
    tag, text, notes = stage, PROMPTS[stage], []
    for attempt in range(4):
        code = subprocess.run([f"{R}/bin/launch_grok.sh", tag, text]).returncode
        if code == 0 and ended(tag):
            break
        notes.append(f"{tag} exited {code} without a normal end")
        say(notes[-1])
        if attempt == 3:
            say(f"STOPPED: {stage} did not end normally after four attempts; nothing frozen for it")
            sys.exit(8)
        time.sleep(300)
        tag, text = f"{stage}-retry{attempt + 1}", RECOVERY
    note = "; ".join(notes + ([f"resumed with: {RECOVERY}"] if notes else []))
    step("freeze_grok.sh", stage, PROMPTS[stage], note)
    say(f"{M} {stage} frozen")
say("grok krk half stages complete; workspace kept until reviewed")
