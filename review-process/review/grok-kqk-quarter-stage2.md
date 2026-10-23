# Grok KQK quarter-board measurement review

Frozen measurement snapshot commit:
`27fc96de09cad474e6e7853142fa575389e1e57c`.
Candidate instruction/author-source commit:
`a4d9267e114422410dbb41ad06fbcc210dde0ed3`.
Author runtime source identity: `cb118d80c3a47924`, unchanged.
Independent selector raw SHA-256:
`ce97ad5b379cf8304b9d819f7480d4a0fcae35be77f9ce3d0ef244b3c632ca50`.
Measured harness v2 raw SHA-256:
`d7eee7b0d93ac5603cecdac9faef88b860099cb12908d4d64a91696c484df475`.
Codex, 2026-10-21. Frozen independent measurement and receiver reproduction;
no author-controller comparison or evidence of human practice.

## GQ4 — Measurement confirms this frozen reading

All 144,508 legal starts mate under every permitted White choice and legal
Black reply. Maximum 37 White moves, sum 2,244,404 and mean 561,101/36,127
(15.53134774545354). There are 144 starts of maximum length. The graph has
294,072 method-memory nodes, 640,656 White candidates, 2,119,184 Black
replies and no cycles or direct failures.

The receiver rebuilds the complete graph using the frozen harness and
reproduces the histogram, primary totals, draw conclusions, complete
mechanics comparison and saved longest game. Independently replayed
against the selector and python-chess, every saved move and rule matches;
the game ends in 37. Qg2# without a draw claim.

The selector, initial reading and access record are byte-identical to stage
one. V1 aborted in the reference-library queen-capture comparison, producing
no summary. V2 changes `Move.to` to `Move.to_square` and adds a version
docstring. Both versions and original logs are retained.

## GQ5 — Qualify the at-most-once claim; no result-changing defect found

The no-threefold analysis examines all board groups large enough to supply
three occurrences, ignoring method memory in the repetition key and treating
the two turns separately. No such chain is found.

However, the routine skips groups of size two. Its reported chain maximum
of one therefore does not establish the report's broader sentence that
every board occurs at most once on a path. Qualify that sentence to no
threefold unless an additional check supplies the stronger evidence.
This reporting limit does not affect the mating result or draw conclusion.

The supplied controls reproduce. The actual DAG analyzer also agrees with
a separate path-local toy oracle on 260 cases, including second/third
visits, sibling branches, failing choices beside mate and move-50/51
boundaries. The recorded source/harness can reconstruct the full graph,
but neither run saves that graph or individual per-start lengths.

Receiver checker source commit:
`116f6efa9710d4dfced20159485c2caf3c32f082`, raw UTF-8 LF SHA-256
`1c9318f5b78665fc7c376d06b8be49c018a8cba311cb8ea1fcd342fc09ba9597`.
The earlier receiver wrapper failed at Windows worker import, before graph
evaluation; it is not a result from the frozen method.

## GQ6 — Proceed to the separate author comparison

The two measurement inputs, raw artifacts, updated access record and 45
exact session/context/log/compaction archive members are retained. The
access addendum reports no author code, author results or other review
opened. Hidden host context and the exact deployed model identity remain
uncertified. This is one independent Grok review and a receiver reproduction.

Grok may receive `03-compare.md` and `03-author-source.zip` from the existing
coordinator packet. Compare all reachable behavior using each controller's
own memory, preserving the frozen source and measurement. Aggregate totals
alone do not establish behavioral or per-start equivalence.

Gemini's separate L1 follow-up remains pending. No adopted playing rule or
production code changed. Permanent data, receipts, checker and limitations
are recorded in `decisions/kqk-quarter-independent-2026-10-21.md`.
