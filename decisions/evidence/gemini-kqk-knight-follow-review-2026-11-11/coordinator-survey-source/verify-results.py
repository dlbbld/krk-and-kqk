"""Verify exact coverage and aggregate accounting in the retained per-root rows."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("domain", type=Path)
    args = parser.parse_args()
    summary = json.loads((args.directory / "summary.json").read_bytes())
    domain = json.loads(args.domain.read_bytes())
    digest = hashlib.sha256()
    lengths = []
    affected = Counter()
    repeats = fifty = cycles = count = 0
    previous = None
    with (args.directory / "per-root.jsonl").open(encoding="utf-8") as stream:
        for index, line in enumerate(stream):
            row = json.loads(line)
            squares = row["squares"]
            assert row["node"] == index
            assert previous is None or previous < squares, (previous, squares)
            previous = squares
            digest.update(bytes(squares))
            count += 1
            possible_repeat = row["possible_threefold"]
            clock = row["maximum_ply_at_live_state"]
            repeats += possible_repeat
            fifty += clock is not None and clock >= 100
            cycles += clock is None
            affected.update(row["issues"])
            length = row["longest_white_moves"]
            if row["all_branches_mate"]:
                assert type(length) is int and length > 0 and not possible_repeat and clock < 100
                lengths.append(length)
            else:
                assert length is None
    assert summary["full_domain"]
    assert count == summary["starts"] == domain["count"]
    assert digest.hexdigest() == summary["root_square_bytes_sha256"] == domain["root_square_bytes_sha256"]
    assert len(lengths) == summary["all_branches_mate"]
    assert sum(lengths) == summary["successful_cohort_exact_sum"]
    assert max(lengths, default=None) == summary["successful_cohort_longest"]
    assert summary["all_start_max"] == (max(lengths) if len(lengths) == count else None)
    assert summary["all_start_mean"] == (sum(lengths) / count if len(lengths) == count else None)
    assert repeats == summary["possible_threefold_roots"]
    assert fifty == summary["possible_fifty_move_roots_in_acyclic_play"]
    assert cycles == summary["reaches_cycle_roots"]
    assert dict(affected) == summary["roots_affected_by_issue"]
    print(json.dumps({"passed": True, "legal_roots": count,
                      "root_square_bytes_sha256": digest.hexdigest(),
                      "successful_roots": len(lengths), "successful_cohort_exact_sum": sum(lengths),
                      "scope": "Exact root set, coverage, and aggregate accounting. No move selection."},
                     indent=2))


if __name__ == "__main__":
    main()
