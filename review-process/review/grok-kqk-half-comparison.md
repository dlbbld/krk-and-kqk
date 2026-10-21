# Grok KQK half-board author-code comparison review

Frozen received comparison snapshot:
`a02b3c4b8e5fe05bee78575562f563b8556d2725`.
Candidate instruction/author-source commit:
`0e95267ccd2de8123fa6f9c0e6c6be798216103b`.
Author runtime source identity: `cb118d80c3a47924`, unchanged in this review.
Independent selector raw SHA-256:
`c77129a7e317573827ecea71d06b94ce9dbb817feacaf57030b06cfaf668bc1b`.
Received comparison script raw SHA-256:
`5aba2fe1c9f1b62842171a856ca968effb136f04a2817412a8f168d92ff22bc1`.
Codex, 2026-10-21. Complete code-aware receiver comparison; no new blind
review, patched controller or fresh full draw-history measurement.

## XCH1 — Complete reachable agreement confirmed

All prior independent files match their stage-two snapshots and Grok's
pre-comparison backup. Reported comparison/probe hashes match. The exact
author graph is retained as a ZIP member, raw SHA-256
`24d7f0e3e4b3ef8389c79017ac456f3372666bd47ca03ddb45a42dd52aded59b`.
Its bytes match the earlier Gemini receiver's freshly exported author graph.
The extracted sources match the supplied archive after line-ending
normalization. The native binary runs at the expected runtime identity.

The receiver traversed 249,544 paired states and 1,372,288 paired transitions,
covering all 202,836 author states and 144,508 legal roots. White moves,
base rules, complete legal reply sets and exact successor boards agree.
All terminal edges reach mate; all author lengths satisfy the maximum-over-
every-choice-and-reply recurrence. The root histogram equals Gemini's:
maximum 47, sum 2,782,956, mean 695,739/36,127.

The received checker groups candidates by move/base-rule and follows author
target ids without explicitly comparing target FENs. The receiver verifies
both key uniqueness and successor-board equality, with controls rejecting
absent, null and wrong-board targets. No hidden continuation or differing
board was found.

Checker: `tools/checks/kqk_half_grok_comparison_check.py`, exact commit
`2da973c2e99bd6fe232e1a8696db3598a2e38f84`, LF SHA-256
`bbbccb6e8943d44599d913eb86b6c3805c184537c34f257f90800ca6ede19fc8`.

## XCH2 — Latent differences do not change reached play

The pinned probe reproduces 79,744 legal cage-axis scans, 51,520 different
approach-square formulas and zero differing cases selecting rule six.
Ka1/Qb1 against Kd2 in file play has no literal knight-distance target;
the author formula names a3, but both select FF2 Qb8. This explains XH1
without adding an instruction or treating an unused formula as a bad move.

The complete relation likewise confirms the unrestricted minimum-depth
tightening reading (XH2) and finds no candidate difference from the scan-only
Z6 lock condition (XH3). It verifies 1,016 rank and 1,016 file direct-approach
continuations, always selecting FR6/FF6. Broader author corner transfers,
simplified check generation and other inspected shortcuts cause no reached
move difference. None is adopted as a new playing rule.

Recognized zero-move label prefixes account for 118,232 states: S1 50,960,
S2 50,960, S3 16,304 and Z5 eight. Each program retains its own memory;
equivalent reachable behavior does not require identical field layouts.

## XCH3 — Qualify two report examples

The report's "FR1 and S2->FF2" normalization example should say FF2;
FR1 remains FR1. The displayed remembered-corner FEN beginning `1k6/3Q4/1K6`
places Black on b8, although its prose says a8. The remembered corner is a8.
The actual trace and selectors correctly distinguish fresh-start FR5 Qd8#
from remembered-corner Z5->Z6 Qb7#. Neither typo changes the result.

## XCH4 — Computational review cycle complete

Both independent derivations, frozen measurements and subsequent comparisons
are retained, with the original readings unchanged. Permanent findings,
checks, source identities, raw graph and access limitations are in
`decisions/kqk-half-independent-2026-10-20.md`.

Both report universal mating, maximum 47 and the same exact mean. No adopted
instruction or production controller changed. The author solver omits
threefold and fifty-move enforcement; those checks remain separately supplied
by the independently frozen measurements, not newly claimed by this comparison.
Computational completion is not observed human usability or publication-
readiness certification. Provider identity and full prior input freshness
are not independently certified by the retained session records.
