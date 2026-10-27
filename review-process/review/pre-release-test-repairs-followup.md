# Review of the pre-release test repairs

Reviewed commit: `8778492` (repairs in `ae29d4d`). Runtime source identity:
`e4e7d81c5b593e36`. Reviewed on 2026-10-26 after Daniel asked whether these
repairs could be pulled during Claude's independent instruction review.

The pull is safe for the ongoing review: all five method documents and initial
review inputs are unchanged from `2d007c8`, and the runtime edits exactly match
rustfmt output on the previous source. The independent reading remains pinned;
the later code comparison is pinned to `8778492`. No release is being made.

The three earlier failures are addressed in the changes: Rust formatting, the
quarter-board continuation-label map and the current knight-approach checker.
The green macOS rerun is reported by the implementer; this scoped review does
not claim to have repeated that full suite on the notebook.

## TR1 — the new live runner cannot be rerun in the same checkout

`tools/live_checks.py` uses fixed result destinations under `target/live/`.
Four invoked checkers deliberately refuse an existing output file:

- `krk_quarter_continuation_check.py`;
- `kqk_final_cage_table_check.py`;
- `kqk_terminal_choices_check.py`;
- `kqk_half_external_corner_finish_check.py`.

After one successful run their receipts exist, so the next invocation reports
these four checks as failed before they perform their audits. A focused control
ran each unchanged checker with an existing temporary JSON output: all four
exited 1 at their overwrite assertion. No graph rerun was needed for that
control. A full-run reproducer is to run the documented live command twice in
the same built checkout.

Recommendation: give each runner invocation a fresh result directory and record
that location in its summary. Preserve the checkers' receipt protection.

## TR2 — an unknown --only name can report a green run with no checks

The runner accepts arbitrary strings for `--only`. If none match, both dispatch
loops skip every check and `failed` stays empty. It then prints `0 of 0 live
checks passed` and returns 0. This follows directly from the dispatch code;
it was not exercised through the costly graph-export step in this review.

Recommendation: validate names against the complete check inventory before
exporting graphs, and reject any unknown name with a nonzero exit. Explicitly
define or reject an empty `--only` selection as well.

These are runner-maintenance findings, not changes to playing instructions or
evidence against the implementer's first green run. No implementation was
changed by this review.
