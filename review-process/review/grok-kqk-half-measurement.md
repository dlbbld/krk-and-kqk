# Grok KQK half-board measurement review

Frozen received measurement snapshot:
`ce2fa3b206fbf54ac9ed8c1bac5e257018e32e90`.
Candidate instruction/author-source commit:
`0e95267ccd2de8123fa6f9c0e6c6be798216103b`.
Author runtime source identity: `cb118d80c3a47924`, unchanged in this review.
Independent selector raw SHA-256:
`c77129a7e317573827ecea71d06b94ce9dbb817feacaf57030b06cfaf668bc1b`.
Harness v2 raw SHA-256:
`39bb6af6ba61621f6e576defd72d4b851a98b5dbbedcc4fa8d1758294902dab3`.
Codex, 2026-10-21. Received measurement plus scoped receiver checks.
No patched production build or all-start selector rerun is described.

## XMH1 — Second confirming measurement

The selector, reading, initial access record and own tests retain their
stage-one bytes. The v2 result reports all 144,508 starts mating under every
permitted White choice and legal Black reply, maximum 47 White moves,
sum 2,782,956 and mean 695,739/36,127. No failure, cycle or threefold node
is reported. Those aggregates agree exactly with Gemini's frozen result.

Grok saved no histogram or per-start rows. Matching aggregates establish
neither equality at each root nor candidate equivalence between selectors
or with the author implementation. This is confirmation of the chosen
reading, leaving its recorded wording interpretations and human usability
for their respective assessments. No playing instruction is changed.

## XMH2 — Scoped checks pass

Checker: `tools/checks/kqk_half_grok_measurement_check.py`, exact commit
`4712cd2e475a60a8d6fcbb3c39937735075e76e2`, LF SHA-256
`0190ff1528b12a89eef051c7ada23eb4e1bae1dd70210a81fffe119d8d01e346`.

- All 12 original controls reproduce through the measured graph analyzer.
- Another 130 finite DAG cases give 2,058 root comparisons against an
  independent complete-path history oracle. Normal and forced-small chunk
  widths exercise repetition groups, branches and joins on both turns.
- All 249,984 distinct placements are cross-checked geometrically and with
  python-chess, including rejected placements: 144,508 legal, no disagreement.
- The saved longest game matches every candidate, selecting rule, incoming
  memory and legal Black reply. It ends 47. Qh8# under FF5, 93 plies and
  half-move clock 93, with no repeated board on either turn.

The original control named "black second occurrence" actually has only one
live Black-turn visit. Its expected success is correct; the receiver adds
a genuine two-visit control, which also succeeds. No measurement defect was
found in these checks.

## XMH3 — Preserve failed v1 and proceed to comparison

V1 stopped at its repetition bitset-width guard and produced no domain
figures. Its original source and failed log are retained. AST comparison
shows that v2 leaves enumeration, graph building, the main analyzer and
result calculation unchanged, replacing repetition reachability with
chunked processing. The reported successful v2 run and original selector
remain separately identified.

The disclosed terminal records and compaction files are retained at their
raw identities. They are not a complete original tool trace. No author-code
or author-result access is reported; provider identity and prior input
history are not independently certified.

The full graph was not saved and the receiver did not repeat the exhaustive
selector search. Permanent evidence, identities, access limits and scoped
results are in `decisions/kqk-half-independent-2026-10-20.md`.
Both reviewers may now separately receive the prepared comparison prompt
and author-source archive, preserving their independent implementations.
