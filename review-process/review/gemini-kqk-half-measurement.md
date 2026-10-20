# Gemini KQK half-board measurement review

Frozen received measurement snapshot:
`39445636a4d21d4f8081b4c56eea606cb5a09485`.
Candidate instruction/author-source commit:
`0e95267ccd2de8123fa6f9c0e6c6be798216103b`.
Author runtime source identity: `cb118d80c3a47924`, unchanged in this review.
Independent selector raw SHA-256:
`7b4d04fdc03234f966f24008172e30eff6f98a8b73b0bb88aaa853a7fe29d2ad`.
Harness v1 raw SHA-256:
`d1913d7ab15da9708e764c3870cc1f94723a9e43cedb6ff2dfdfae710ed1b795`.
Codex, 2026-10-20. Received measurement plus scoped receiver checks. No patched
production build or all-start selector rerun is described.

## GMH1 — Confirming result for the frozen reading

The selector, reading and initial access record retain their stage-one hashes.
All five reported stage-two artifact hashes match. The report, summary and
original progress log report all 144,508 starts universally mating, maximum
47 White moves, sum 2,782,956 and mean 695,739/36,127. No failure is reported.
The histogram's population, weighted sum, maximum and fraction agree.
The received host transcripts and task log are retained at their disclosed
identities; visible hash commands precede the measurement launch.

This is a result for the independent implementation's chosen readings.
The report's claim about the written rules' formal completeness is broader
than this stage alone establishes. No candidate equivalence with author code
or human usability is certified, and no playing rule is changed.

## GMH2 — Controls, cache and witness checks pass

Checker: `tools/checks/kqk_half_gemini_measurement_check.py`, exact commit
`338a13f362a78290e0228b20e18f3b6af3d5b4dd`, LF SHA-256
`deb2eb2c54fea0041110efac3f7a1977c73fb6d2ffaa704be6230a7360cb76db`.

- All six original controls reproduce through the measured evaluator.
- Sixty-four finite toy selectors give 290 warmed-cache queries agreeing
  with an independent complete-path history oracle. Additional controls check
  prefix repetitions on both turns and the White-50/White-51 boundary.
- Every accepted and rejected distinct placement is cross-checked with
  python-chess: 144,508 legal starts and no geometric disagreement.
- The reported 47-move game replays against the frozen selector, matching
  every move, rule, trace and PGN. It ends Qh8# under FF5 at half-move clock
  93, with no repeated board on either turn.

The cache overlap masks are conservative: possible matches force expansion
with the actual prefix history; ignoring turn in that check can cost reuse
but cannot conceal a matching board. Cached successful lengths must fit the
remaining budget. No measurement defect was found in these scoped checks.

## GMH3 — Preserve limits and proceed separately

The original full game graph and per-start rows were not serialized. The
receiver did not rerun the exhaustive search. All-start success and the
histogram remain received claims supported by the checks above. The first
receiver-checker draft's tuple-versus-JSON-list comparison was corrected in
the committed checker; it was not a received harness or method failure.

Permanent findings, exact artifact hashes, access scope and results are in
`decisions/kqk-half-independent-2026-10-20.md`. Gemini may now receive the
already prepared comparison prompt and author archive, keeping its original
selector unchanged. Grok's measurement is still pending; preserve its
independent inputs until its own artifacts are frozen.
