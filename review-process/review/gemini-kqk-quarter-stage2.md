# Gemini revision-02 quarter-board measurement review

Frozen measurement snapshot commit:
`6f70eb2b577c1e2b298ccbe640727472a15e041d`.
Candidate instruction/author-source commit:
`a4d9267e114422410dbb41ad06fbcc210dde0ed3`.
Author runtime source identity: `cb118d80c3a47924`, unchanged.
Independent revised selector raw SHA-256:
`0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3`.
Received harness raw SHA-256:
`28749d78fab9bb63f6ae8db9dbeaf0a94f03f0b63c986b553742b2304719e655`.
Codex, 2026-10-21. Frozen reported measurement and separate receiver audit;
no author-controller comparison, new blind reading or human trial.

## GGMQ4 — Original evaluator can miss a repetition through its cache

The six supplied controls reproduce, but the cache is not generally sound
for board histories. A first occurrence of the current board does not imply
that a later board in its cached suffix has not already occurred twice.

Legal prefix, starting at `k7/3Q4/2K5/8/8/8/8/8 b - - 0 1`:
`a8b8 d7e6 b8a8 e6d7 a8b8 d7d6 b8a8`.
The query board is now `k7/8/2KQ4/8/8/8/8/8 w - - 7 5`, state `{'step': 0}`.
A toy selector plays Qd6-d7 then Qd7-b7#, incrementing step. A fresh isolated
query succeeds in two White moves. With the same earlier board counts, the
uncached evaluator returns `(False, 'threefold_repetition', 4)`, while the
warmed evaluator returns `(True, None, 2)`. The cache skips the third
Black-turn board after Qd7. This is an evaluator counterexample, not a
counterexample to the playing method.

Control 6 overrides `_dfs_white` entirely and therefore does not test the
real evaluator's move-limit handling. The repeated-visit control does not
separately assert each turn or cover warmed suffixes. Qualify the original
general control/draw-completeness claims; retain the received report unchanged.

## GGMQ5 — Actual source outcomes confirmed by a separate full graph audit

The receiver independently expands all candidates and Black replies using
only the unchanged revision-02 selector and ordinary chess mechanics. It
finds 407,360 states, 804,728 White candidates, 2,569,296 Black replies and
1,352 mating edges. No missing/illegal move, stalemate or queen loss occurs.

The graph is acyclic. Every saved per-start length reproduces: all 144,508
starts mate, maximum 37, sum 2,244,404 and mean 561,101/36,127. The saved
37-move line replays with matching rules and legal replies, ending Qb7#.

A separate path-reachability audit examines all board groups large enough
for a third occurrence on each turn: 51,688 White and 67,688 Black groups.
None repeats three times on one path. The generic analyzer agrees with a
complete-path oracle on 250 small DAGs. This is no at-most-once claim; groups
of size two are irrelevant to threefold. Maximum 37 excludes fifty-move
claims from the specified zero-clock starts.

Thus the numbers stand, with distinct provenance: the receiver's graph/history
audit establishes the actual draw conclusion despite the original cache defect.
It does not retroactively repair or generically validate the original evaluator.
No adopted method or production code was changed.

Receiver checker/library source commit:
`94f17f4fcb61b53b995ede8c547925235ae9c241`, raw UTF-8 LF SHA-256:

- Checker: `755ddc894867f2a3235803a270c1f2cf949469506f073d0070f62475bc071517`.
- History library: `2b67e9b282896a5ebc80c62a54316e1208809e24cdc248da3d47f3024faa7344`.

## GGMQ6 — Preserve qualifications and proceed to author comparison

The source, reading and revision access addendum retain their frozen hashes.
The report, harness, original stdout, summary, per-start array and 236 updated
session/task/transcript/input/scratch members are retained. Earlier overwritten
harness/benchmark versions were not all separately frozen. The summary lacks an
explicit original process-exit field; the log records completed report writing.
Neither in-memory graph was saved as a full graph artifact. All retained inputs
and checker identities were verified against committed Git blobs before the
receiver results were recorded.

Give Gemini `03-gemini-measurement-feedback.md`, `03-compare.md` and
`03-author-source.zip` from the coordinator packet. Preserve snapshots before
opening author code and add a separate clarification/access record for the
cache and control limits. No full rerun is needed solely to acknowledge this
note. Compare all reached moves, labels, legal replies, concrete child FENs
and successor memories. Join the saved per-start array to FENs using its own
enumerator order; do not infer per-start identity from a histogram alone.

This remains the Google-provider review after the disclosed L1 follow-up,
not another blind derivation. Hidden host context and exact deployed model
identity remain uncertified. Gemini's author comparison is pending. Grok's
separate source/results should not be supplied. Durable evidence, receipts,
checks and handoff are in `decisions/kqk-quarter-independent-2026-10-21.md`.
