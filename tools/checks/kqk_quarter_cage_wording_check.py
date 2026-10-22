"""Compare the adopted cage-based L1/L2 reading with a verified complete graph.

The receipt's hash ensures that the phase-four subset comes from the exact
previously replayed full graph. No new global mating census is claimed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import kqk_quarter_document_model as model

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import source_digest


def lf_hash(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check(graph):
    receipt_path = ROOT / "decisions/evidence/kqk-quarter-l1-final-cage/graph-check.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["passed"]
    assert receipt["runtime_source_identity"] == source_digest()
    assert hashlib.sha256(graph.read_bytes()).hexdigest() == receipt["graph_sha256"]
    selected, block, include = [], [], False
    with graph.open(encoding="utf-8") as stream:
        assert stream.readline().strip() == "source\t" + source_digest()
        for line in stream:
            if line.startswith("node\t"):
                if include:
                    selected.extend(block)
                block, include = [line], False
            elif line.startswith("edge\t"):
                block.append(line)
                include |= line.rstrip("\n").split("\t")[6].split()[0] in {"L1", "L2", "L3"}
        if include:
            selected.extend(block)
    document = ROOT / "docs/methods/kqk-quarter-board-method.md"
    model.TABLE = model.finish_table(document.read_text(encoding="utf-8"))
    states, differences, examples = model.compare("".join(selected))
    baseline_path = receipt_path.with_name("document-model.json")
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    assert baseline["passed"] and baseline["controller"]["source"] == source_digest()
    expected = sum(baseline["model"]["states_where_rule_moves"][rule]
                   for rule in ("L1", "L2", "L3"))
    assert states == expected > 0 and not differences, (states, differences, examples)
    return dict(runtime_source_identity=source_digest(), phase_four_states=states,
                differing_states=sum(differences.values()), passed=True,
                source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                      cwd=ROOT, text=True).strip(),
                checker_sha256_lf=lf_hash(Path(__file__)),
                model_sha256_lf=lf_hash(Path(model.__file__)),
                document_sha256_lf=lf_hash(document),
                graph_sha256=receipt["graph_sha256"], receipt_sha256_lf=lf_hash(receipt_path),
                baseline_model_sha256_lf=lf_hash(baseline_path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check(args.graph)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
