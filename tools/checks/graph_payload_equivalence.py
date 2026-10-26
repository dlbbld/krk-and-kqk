"""Compare complete graph payloads while allowing only source headers to differ."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from method_tools import SOURCE_FILES, source_digest


def committed_identity(commit):
    value = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        data = subprocess.check_output(["git", "show", f"{commit}:{name}"], cwd=ROOT)
        for byte in data.replace(b"\r\n", b"\n"):
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    return f"{value:016x}"


def payload_digest(path, source):
    with path.open("rb") as stream:
        assert stream.readline().decode().strip() == f"source\t{source}"
        return hashlib.file_digest(stream, "sha256").hexdigest()


def compare(before, after, before_source, after_source):
    before_digest = payload_digest(before, before_source)
    after_digest = payload_digest(after, after_source)
    assert before_digest == after_digest, "Graph payloads differ"
    nodes = edges = roots = maximum = total = 0
    with after.open(encoding="utf-8") as stream:
        for line in stream:
            if line.startswith("node\t"):
                row = line.rstrip("\n").split("\t")
                assert int(row[1]) == nodes and row[3] == "0" and row[4] != "-", row
                nodes += 1
                if row[2] == "1":
                    roots += 1
                    maximum = max(maximum, int(row[4]))
                    total += int(row[4])
            elif line.startswith("edge\t"):
                edges += 1
    assert nodes > 0 and edges > 0 and roots > 0
    return {"payload_sha256_lf": after_digest, "states": nodes,
            "reply_or_terminal_edges": edges, "legal_starts": roots,
            "maximum_white_moves": maximum, "sum_start_bounds": total}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--before-commit", required=True)
    parser.add_argument("--after-commit", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    before_source = committed_identity(args.before_commit)
    after_source = committed_identity(args.after_commit)
    assert source_digest() == after_source, "Checkout differs from measured production source"
    result = {"before_commit": args.before_commit, "after_commit": args.after_commit,
              "before_runtime_source": before_source, "after_runtime_source": after_source,
              "checker_sha256_lf": hashlib.sha256(
                  Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
              "comparison": compare(args.before, args.after, before_source, after_source)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
