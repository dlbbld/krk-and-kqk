# Codex audit of the verification checks, 6 December 2026

Reviewed commit `b0f86dc12e344cd1f08e2d1c4221e2f7af67dff9`.
Manuscript candidate `f2059860fb59b9d372201a832c0dee0a696faa77`.
Chess runtime source identity `443117dacc17f82e`.

## Earlier review and repairs

Codex already audited the verification coverage for `a1d5ab48` on
5 December. The audit in `226151a055d1f8008455ef14f590c6b108a08626`
rebuilt the producers on Ubuntu, reran the pairings, priority and mating
checks and the 13 Notes, and rebuilt the quarter-board Lean witness.
It found that the half-board pairing then accepted a duplicate start and
that the Notes checker accepted an altered claim. Claude repaired both
in `1c5fc3135349e8587fda576a152df4771713a367` and added rejection tests.
The live-run records had been written before that audit.

The later Codex audits in the [half-board review preparation](codex-krk-half-preparation-2026-12-05.md#repairs-after-codexs-audit)
covered the independent-review coordinator, its isolated inputs and
interruption recovery. The [launch clearance](codex-krk-half-preparation-clearance-2026-12-06.md)
applies to that work. The coverage audit above applies to the checkers
supporting the article's verification table.

## Recheck of the release candidate

Relative to the earlier coverage audit, the method documents add copyright
notices and explicitly name the starting phase. The runtime and the
half-board instruction model are byte-identical to that audit. The
[readiness record](readiness-1.0.0-2026-12-06.md#reviewed-playing-instructions)
shows that the starting-phase wording names the phase already used by the
frozen reviewers.

I reviewed the half-board model against the written instructions, including
phase zero, the choice between rank and file play, and the continuation
after the mate-trap check. I reviewed the pairing logic and the duplicate-root
test. The checker compares the complete choice and reply sets, follows both
memories from every legal starting board, and recomputes the longest lines.
I reran the pairing and its five rejection controls on the retained export.
The result reproduced 175,168 legal starts, 313,984 paired states and
1,405,240 compared transitions, with zero differences and a maximum of 37.
All five rejection controls passed. The separate regression test rejects a
duplicate starting board. The reader also rejects duplicate node IDs.

I rechecked `skipped_condition_check.py`, `mating_rules_check.py`,
`QuarterWitness.lean`, `test_rule_checks.py` and
`test_krk_quarter_method_book.py`. The three priority checks reported zero
skipped true factual conditions and zero undefined conditions on
254,960 half-board, 175,168 quarter-board and 195,148 Knight Follow decisions.
The mating checks reported zero discrepancies on 283,824, 509,496 and
531,128 White choices respectively. Their terminal classification uses the
graph verifier's checkmate result. The quarter-board HTML checker reported
zero discrepancies and rejected a copy of the graph with 3.3 relabelled
as 3.4, producing 14 discrepancies. The formal-quotation tests passed.

I replayed all 71 plies of the Lean witness with python-chess 1.11.1 and
followed the same line through the quarter-board graph from its
36-move root, Kb1 and Rh8 against Ke3. Every move was legal and permitted,
and 36.Rf8 was checkmate. Lean's witness converts the replay to a path in
the quarter-board move relation, with legal start and mate statements.
Its source, proof inputs and Lake configuration are byte-identical to
`41da5faa`. The [existing clean Lean build](evidence/checks-for-all-three-methods-2026-12-05/lean-build.log#L55)
reports only `propext`, `Classical.choice` and `Quot.sound` for the witness.
The earlier Codex audit included a fresh Lean build. Today's recheck used
the recorded kernel result and a fresh chess and graph replay.

I reviewed `note_claims_check.py` and all seven tests in
`test_note_claims.py`. Its full-text matcher now rejects the wording change
found on 5 December. All 13 Notes in the printed instruction excerpts
passed the current check. They cover 15 checked statements because two
Notes each contain two claims. Across the four requested test files,
21 tests ran successfully on Windows. The quarter-book tests that require
a matching Rust executable were exercised separately using the checked
quarter-board export, including the negative label test described above.

The retained graph inputs were byte-identical to the graph exports in the
[5 December verification summary](evidence/whole-method-verification-2026-12-05/summary.txt).
Their SHA-256 values include both header lines and use LF.

| Graph | SHA-256 |
| --- | --- |
| KRK half-board | `d1360df93efb45070bf6165fac7969617e90042449f3f6f16f8af69697ae8ed2` |
| KRK quarter-board | `822dac9f753971651078f91aac29661d06830546fd42dd225bd7db3688f51912` |
| KQK Knight Follow | `b3e333c2d21738c2bf6622cbd18b204c6f88bfb272dac601f6485e71990c0ca4` |

## Limits found in the priority checker

- The rare-corner branch check accepts either mating title for a direct
  mate. In the legal quarter-board start
  `8/8/8/8/8/K7/2R5/k7 w - - 0 1`, the kings share the a-file and
  1.Rc1# is **Rank mate**. Changing only the title to **File mate**
  passes that check. The terminal-label checker also accepts the title
  because both titles announce mate under that instruction. I checked
  direction separately on every actual rare-corner entry choice. All
  168 rank mates, 168 file mates and 96 preparations had the correct label.
- The priority checker deliberately leaves move-availability predicates to
  the model pairings. For the half-board start
  `7R/8/8/8/8/4k3/8/1K6 w - - 0 1`, the model finds a 1.1 move, yet
  presenting a 1.4 choice makes the priority checker exit successfully.
  The checker also logs an undefined earlier predicate without failing,
  and silently skips unmatched rule IDs. The real exports contain no
  undefined predicates in this check. Full pairing and terminal-label
  checks supply complementary coverage. The priority checker alone
  tests the factual conditions in its configured scan groups.

On 6 December Claude Code tightened the check on the direction of the direct
rare corner mate, on undefined earlier conditions and on unknown labels. See
[the follow-up](checks-for-all-three-methods-2026-12-05.md#rule-priority-tightened-6-december).
Move availability stays with the model pairings.

The audits and repairs are accounted for. The current evidence supports
the coverage rows and the quarter-board witness. The priority checker's
limits affect what a standalone pass establishes on altered inputs.
The full release verification on the Mac and the final readiness
decision remain separate steps.
