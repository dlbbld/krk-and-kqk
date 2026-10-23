# Gemini KQK half-board author-code comparison review

Frozen received comparison snapshot:
`9980bcde408f7bc99ee9f8f475c4e92b8e197aab`.
Candidate instruction/author-source commit:
`0e95267ccd2de8123fa6f9c0e6c6be798216103b`.
Author runtime source identity: `cb118d80c3a47924`, unchanged in this review.
Independent selector raw SHA-256:
`7b4d04fdc03234f966f24008172e30eff6f98a8b73b0bb88aaa853a7fe29d2ad`.
Received comparison script raw SHA-256:
`75fd3cbc9fdbb82251ba03edcb29879d9efef05439e6109567bc0de5fffd1127`.
Codex, 2026-10-21. Code-aware comparison with a complete receiver traversal;
no new blind review, patched controller or fresh full draw-history search.

## GCH1 — Reachable behavior and per-root lengths agree

The received comparison reports zero move/rule, reply and per-start L(s)
differences. All earlier independent files and their pre-comparison backups
remain unchanged. Reported hashes and the author archive identity match.
The extracted source matches the archive after line-ending normalization.

The receiver rechecked 249,576 corresponding states and 1,372,320 paired
transitions, covering all 202,836 author nodes and all 144,508 legal roots.
White candidates, selecting rule codes, full Black reply sets and successor
boards match. Terminal edges reach mate and every author length satisfies
the maximum-over-all-choices recurrence. The root histogram equals the frozen
independent measurement: maximum 47, sum 2,782,956, mean 695,739/36,127.

The extra independent states reflect memory representation on this reachable
domain. All state-correspondence counts reproduce, including 1,016 rank and
1,016 file post-check states that always select FR6/FF6. The original B1
union interpretation matches the author's implementation. No behavioral
implementation defect was found and no playing instruction was changed.

## GCH2 — Explicit successor and uniqueness checks close checker gaps

The received script queues the author successor alongside the independently
resulting board without explicitly comparing their FENs. Its move/rule
dictionary would also collapse duplicate keys with distinct continuations.
The receiver explicitly checked every successor board and verified that
such duplicate keys do not occur anywhere in this domain. Small controls
reject null, missing and wrong-board targets.

Checker: `tools/checks/kqk_half_gemini_comparison_check.py`, exact commit
`b68ef45410cc7764a1813ece94b9d505ba04dc54`, LF SHA-256
`c8c67073a9a7f7be28d12bd6e70d700da9779e6a0f54c95bbaf3af5c51d38749`.
The supplied native Windows binary executed successfully at the expected
runtime identity; no security setting was changed. Its raw identity and
the exported graph identity are retained with the results.

## GCH3 — Qualify an explanatory overstatement

Report Section 4.4(3) says that a queen on a board edge cannot separate the
two kings. Ka1/Qb1 against Kd2 is a valid counterexample: the b-file forms
a half-board cage. FEN: `8/8/8/8/8/8/3k4/KQ6 w - - 0 1`.
The complete reachable comparison confirms B2-B4 continuations despite that
overgeneral explanation. No new playing restriction follows from it.

Similarly, "zero code errors" and "zero measurement errors" should mean no
such defect found within the checked scope, not a general proof of error-free
programs. The received report is preserved rather than rewritten.

## GCH4 — Retention and next step

Reports, source identities, summaries, receipts and checks are recorded in
`decisions/kqk-half-independent-2026-10-20.md`. Updated disclosed transcripts
and both build/audit and comparison task logs are retained. Both tasks report
exit zero. This is explicitly a source-aware stage after the frozen initial
derivation, not additional blind evidence or human-usability evidence.

Grok's separate author-code comparison remains outstanding. Its independent
selector and interpretations should remain unchanged during that comparison.
