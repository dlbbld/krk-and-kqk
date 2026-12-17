"""EXPERIMENT runner: solve one edge-plan variant over all 175,168 KRK starts.

    python run.py designs/minimal.py
    python run.py checks/daniel.py entry_from_cut=1

Options NAME=VALUE set the module's reading switches: entries of its OPT dictionary
(1 = true, 0 = false) or, for checks/strip.py, the environment switches MIRROR and B_AFTER_A.
"""
import importlib.util
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness  # noqa: E402

path, options = Path(sys.argv[1]), sys.argv[2:]
for option in options:
    name, value = option.split("=")
    if name in ("MIRROR", "B_AFTER_A"):
        os.environ[name] = value
spec = importlib.util.spec_from_file_location(path.stem, path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
for option in options:
    name, value = option.split("=")
    if hasattr(module, "OPT") and name in module.OPT:
        module.OPT[name] = value == "1"
start = time.time()
result = harness.solve(module.rule_moves)
harness.report(f"{path} {' '.join(options)} ({time.time() - start:.0f}s)", result)
