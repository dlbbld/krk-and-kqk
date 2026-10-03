"""Replay the five legacy brief fixtures with native Python and Windows Git."""
from pathlib import Path
import subprocess
import sys
import tempfile

repo = Path(__file__).resolve().parents[1]
passed = [row[5:] for row in (repo / "tests/last-run.txt").read_text().splitlines() if row.startswith("PASS\t")]
assert passed
padding = "Context that says nothing about a disposition.  " * 12
fixtures = [
    ("a claim with no citation", True, "# Synthetic\n\n## P9-9 — FIXED\n\nIt was fixed. Nothing here names a case, code or path.\n"),
    ("NOT FIXED in heading, FIXED in body", True, "# Synthetic\n\n## P9-9 — NOT FIXED\n\nOn reflection this is FIXED, with nothing cited.\n"),
    ("FIXED beyond 400 body characters", True, f"# Synthetic\n\n## P9-9 — the finding\n\n{padding}\n\nThis is FIXED, with nothing cited.\n"),
    ("NOT FIXED alone", False, "# Synthetic\n\n## P9-9 — NOT FIXED\n\nThis is not done.\n"),
    ("cites a case that passed this run", False, f"# Synthetic\n\n## P9-9 — FIXED\n\nThe case `{passed[0]}` passed.\n"),
]
with tempfile.TemporaryDirectory(dir=repo / "target") as scratch:
    for i, (label, should_reject, body) in enumerate(fixtures):
        path = Path(scratch) / f"review99{i}-brief.md"
        # The checker uses the host's default text encoding.
        path.write_text(body)
        result = subprocess.run([sys.executable, str(repo / "tools/check_brief_claims.py"),
                                 str(path), "--range=HEAD..HEAD"], cwd=repo,
                                capture_output=True, text=True)
        rejected = result.returncode == 1 and "unsupported" in result.stdout
        matched = rejected if should_reject else result.returncode == 0
        assert matched, (label, result.returncode, result.stdout, result.stderr)
        print(f"PASS {label}: exit {result.returncode}")
print("PASS all five brief fixtures with native Windows Git; no abnormal exit counted as acceptance")
