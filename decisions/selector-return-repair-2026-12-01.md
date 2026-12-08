# B2 repair and KRK quarter-board rerun

Implementation `784165da426c0dd77900958defd32e8441b4afa5`, chess runtime `443117dacc17f82e`. Base `e7035f4140a20be491a23bf65dd14c41d083bf8d` contains [Claude Code’s B2 finding](selector-exception-repair-audit-2026-12-01.md).

| Checker | SHA-256 of committed source, LF |
| --- | --- |
| Blind | `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c` |
| Paired | `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7` |

## What changed

Both programs check a memory when the selector returns it, before the checker uses it as a lookup key. A hash failure names the callback and the type of memory at the affected board. A missing callback follows the same reporting path as a raised exception. The two programs also share the code that reads a decision. A malformed option, a broken iterator or an unreadable notes field produces a finding. Other readable options still enter the chess walk, even on the board with the defect.

The blind checker fails each start that reaches the defect and retains every other start’s length. The paired checker records a difference, including when it encounters the bad return while testing alternate continuations. A coding error leaves the reviewer’s original selector available for inspection.

## Reproduction

Run these commands at the implementation commit with python-chess installed. Use a fresh output directory.

```sh
audit=decisions/evidence/selector-exception-repair-audit-2026-12-01
starts=decisions/evidence/quarter-review-preflight-audit-2026-12-01/raising_starts.txt
python tools/review_checker.py --piece R --selector "$audit/unhashable_memory_selector.py" \
    --starts "$starts" --output b2-out
python "$audit/audit.py" .
python -m unittest discover -s tests -p test_review_checker.py
```

The first command exits 1 and writes both start rows, both reached boards, two findings and a summary. Both starts call `start_memory` and receive an unusable `Memory`. The audit’s positive control makes the dataclass frozen. It mates from the corner in one move and from the shuttle position in three. The paired check of that control exits 0.

In Claude Code’s mixed fixtures the corner start, `7k/8/7K/8/8/8/8/R7 w - - 0 1`, retains `a1a8#`. The shuttle start, `7k/8/6K1/8/8/8/8/5R2 w - - 0 1`, fails on a numeric decision, numeric notes or a list-valued step. Both programs exit 1 with a specific finding for each fixture. The tests also cover one start returning unusable memory, memory becoming unusable after Black’s reply, a missing callback and a move iterator yielding a valid sibling before raising. Claude’s unchanged B1 observations for callback exceptions and alternate continuations match the recorded observations.

## Quarter-board verification

Both blind runs mated from every one of the 175,168 legal starts. The maximum was 36 White moves and the mean was 24.908864633. Their per-start and reached tables matched the B1 tables byte for byte. Against the frozen Grok tables, the project comparator found exact agreement on permitted moves, longest length at every start and rule numbers for all 508,056 reached board/move pairs.

Both paired runs covered all 176,672 author nodes. With the archived adapter the only differences were the known 1,880 manoeuvre-step labels. The copy with the previously recorded label patch produced zero differences. The fresh graph matched the previous graph byte for byte.

All 154 Python tests passed, including 54 checker controls. The 75 Rust release tests, four quarter-board live checks, two illustrated companion replays, quarter-board book check and both document gates passed. The Lean quarter-board theorem built, its graph comparison gave zero differences and its four negative controls were detected. The regenerated initial reviewer archive retained its previous SHA-256.

Follow the [B1 exhaustive reproduction](selector-exception-repair-2026-12-01.md#quarter-board-checks) with the B2 checker hashes above. The [machine-readable receipt](evidence/selector-return-repair-2026-12-01/results.json) identifies both adapters, the graph, the initial packet, the TSVs and the comparisons.

Claude Code’s independent audit of the two implementation hashes is the next step before the separate Gemini run.
