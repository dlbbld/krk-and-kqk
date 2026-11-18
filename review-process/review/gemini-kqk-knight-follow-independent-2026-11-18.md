# Gemini independent KQK Knight Follow review

Candidate commit: `db07505aeccc5e7821bf128bf7ced447141f827d`.
Runtime source identity: `f22ca3c8c77ccf8d`.

Independent exhaustive verification and the complete code-aware comparison
passed. No playing-rule or production-code correction was established.

## Verified results

- All 144,508 legal White-to-move, zero-clock starts mate under every
  permitted White choice and legal Black reply.
- Maximum: 32 White moves. Exact sum of per-start longest lines: 2,127,892;
  mean: `2127892 / 144508 = 14.725080964375675` White moves.
- Failures, instruction gaps, starred-rule violations, terminal/continuation
  mismatches and phase-exit mismatches: zero. Both-turn threefold and
  fifty-move checks pass; no cycle is reachable.
- The comparison checked all 144,508 root lengths, 270,648 paired states,
  every one of the 176,756 author states, 584,392 White candidate moves
  and 1,922,312 Black replies/successor memories. Every mismatch category
  is zero, including selecting rules and destination boards.
- Coordinator reruns of five games (50 White moves, all twelve rules),
  ten measurement controls, thirteen original comparison tests and three
  additional direct comparison controls pass from committed sources.

## Independence and scope

Gemini 4 Argon High independently read and implemented the instruction-only
packet, with no explanations, companion, games, author code or results.
The reading, selector, measurements and independent assessment were frozen
before author disclosure. Argon then read some comparison inputs and hit
its quota; the approved Gemini 3.8 Flash High fallback continued the same
context. This is one review with a model change, not two reviews.

Filesystem/PID isolation excluded the repository, Windows mounts and host
home. The live provider context retained networking with project retrieval,
browsing and delegation prohibited. Coordinator frozen-program executions
had no network, profile or credentials and ran under Ubuntu/WSL.

## Findings and disposition

No necessary method improvement is supported by the verified results.
The initial reading's synthetic zero/multiple-move examples concern
unreachable method states; its illegal-check examples and phase-context
error are preserved with errata. The frozen independent selector was not
changed during measurement or comparison.

The final draft incorrectly calls the method deterministic, remaps original
finding identifiers and introduces unsupported subsidiary counts. Its proposed
checkmate authorization already exists explicitly in 1.1 and 2.1; Phase 2's
entry condition already states that shrinking is possible. Those are not
missing instructions. The permanent record and retained factual erratum
qualify the original report; numerical evidence takes precedence over
inaccurate reviewer prose.

The erratum still quotes paraphrases with incorrect line references; the
permanent record supplies the actual frozen wording. Its table's unqualified
62-ply statement refers to the nonterminal halfmove bound: the complete
longest game is 63 plies. AI reading errors are not human usability data.

Optional discussion concerns a geometric explanation of the finishing table,
extra illustrations, standard-term definitions or redundant explanatory
guidance. None is adopted or required by this review. Suggested formulas and
reduced search procedures need their own equivalence check before adoption.
Predictions about cognitive burden do not establish tested human usability;
the finishing table may be consulted rather than memorized.

The [permanent record](../../decisions/gemini-kqk-knight-follow-review-2026-11-18.md)
retains the original reports, source identities, interruptions, model switch,
complete measurements, comparison outputs and coordinator qualifications.
This review does not by itself certify publication readiness.

Final checks passed: document/link/dependency gates, 24 document-gate tests,
six instruction-export tests, exact candidate-source comparison and retained
hash verification (615 files across 18 snapshots; 293 cited execution-source
files reconstructed). The review-specific Git attribute preserves raw CSV
line endings. A blank-line trailing space in the frozen comparator is
retained as part of its measured source rather than silently edited.
