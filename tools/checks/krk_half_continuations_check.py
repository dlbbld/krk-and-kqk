"""Compare KRK half-board graphs after adding literal continuation memory.

Only the runtime header and the newly explicit phase field may differ. Every
node, root bound, move, selecting rule, Black reply and successor must agree.
This checks reached play; tests/half_instructions.rs separately tests the
review's constructed-state witnesses, where behavior must change.
"""
import argparse
from collections import Counter
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import re
import subprocess
import sys

import chess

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


def has_cage(fen, axis=None):
    board = chess.Board(fen)
    king, black = board.king(chess.WHITE), board.king(chess.BLACK)
    rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    for name, coordinate in (("Rank", chess.square_rank), ("File", chess.square_file)):
        if axis is not None and axis != name:
            continue
        k, r, b = map(coordinate, (king, rook, black))
        if k < r < b or b < r < k:
            return True
    return False


def compare(before, after, before_source, after_source):
    counts, phases = Counter(), Counter()
    digest = hashlib.sha256()
    root_sum = maximum = 0
    headers = set()
    with before.open(encoding="utf-8") as a, after.open(encoding="utf-8") as b:
        for old, new in zip_longest(a, b):
            assert old is not None and new is not None, "Graph lengths differ"
            if old.startswith("source\t"):
                assert "source" not in headers
                assert old.strip().split("\t")[1] == before_source
                assert new.strip().split("\t")[1] == after_source
                headers.add("source")
                continue
            row = new.rstrip("\n").split("\t")
            if row[0] == "node":
                assert int(row[1]) == counts["states"]
                assert row[3] == "0" and row[4] != "-", row
                matches = re.findall(r", phase: (Build|Reduce)(?= })", row[6])
                assert len(matches) == 1, row
                phase = matches[0]
                phases[phase] += 1
                # Phase memory is an explicit control location, never inferred
                # anew to choose a different phase. These are reached invariants.
                if "quick: None" in row[6]:
                    if phase == "Build":
                        assert not has_cage(row[5]), row
                    else:
                        held = re.search(r"axis: Some\((Rank|File)\)", row[6])
                        assert has_cage(row[5], held[1] if held else None), row
                normalized = re.sub(r", phase: (?:Build|Reduce)(?= })", "", new)
                assert normalized == old, (old, new)
                digest.update(normalized.encode())
                counts["states"] += 1
                if row[2] == "1":
                    counts["legal_starts"] += 1
                    root_sum += int(row[4])
                    maximum = max(maximum, int(row[4]))
            else:
                assert old == new, (old, new)
                digest.update(new.encode())
                if row[0] == "edge":
                    counts["reply_or_terminal_edges"] += 1
                else:
                    assert row[0] == "method" and "method" not in headers, row
                    headers.add("method")
    assert headers == {"source", "method"}
    assert counts["legal_starts"] == 175168
    assert phases["Build"] > 0 and phases["Reduce"] > 0
    return {**dict(counts), "maximum_white_moves": maximum,
            "sum_start_bounds": root_sum, "phase_states": dict(phases),
            "normalized_payload_sha256_lf": digest.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path)
    parser.add_argument("--before-commit", required=True)
    parser.add_argument("--after-commit", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    before_source = committed_identity(args.before_commit)
    after_source = committed_identity(args.after_commit)
    assert after_source == source_digest(), "Checkout differs from committed measured source"
    checker = Path(__file__).read_bytes().replace(b"\r\n", b"\n")
    committed_checker = subprocess.check_output(
        ["git", "show", f"{args.after_commit}:tools/checks/{Path(__file__).name}"], cwd=ROOT)
    assert committed_checker.replace(b"\r\n", b"\n") == checker
    result = {"before_commit": args.before_commit, "after_commit": args.after_commit,
              "before_runtime_source": before_source, "after_runtime_source": after_source,
              "checker_sha256_lf": hashlib.sha256(checker).hexdigest(),
              "validation": "Linux/WSL builds; exact reachable-graph comparison",
              "graphs": {}}
    for method, suffix in (("half", ""), ("half-optimized", "-optimized")):
        result["graphs"][method] = compare(
            args.directory / f"before{suffix}.tsv", args.directory / f"after{suffix}.tsv",
            before_source, after_source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
