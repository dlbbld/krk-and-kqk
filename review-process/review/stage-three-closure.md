# Stage-three closure: C1 adopted and verified

Reviewed adoption and checker commit: `b1062a20041975b377e89baea27aa7120ec416db`.
Runtime source identity: `c3c95484962c1848`, unchanged from the full run.
Full runtime evidence: `d879824`; successful L1 checker repair: `d39f8cf`.
Reviewer: Codex, 2026-11-01; code-aware technical preparation.

## Result

**C1 is closed. All three technical preparation stages are complete.**

Daniel explicitly answered: "Yes, adopt the explicit mate ending." KQK
half-board 2.R6 and 2.F6 now finish if their prescribed move checkmates;
otherwise they retain the existing continuation with 2.R1 or 2.F1 after
Black replies. No production source, permitted move or remembered state changed.

All eight follow-up checks pass:

- The full terminal audit of all four queen methods, including the 40 mating
  choices under each wait rule, finds no mate outside its written ending.
- The full continuation audit of all six methods finds no text, edge, ending
  or manoeuvre mismatch; its rejection controls still detect defects.
- Terminal-filter and missing-ending controls pass. Removing either adopted
  ending causes rejection before authorizing wait-rule mates.
- Rule forms, definition usage, current surfaces and generated appendices,
  packet isolation controls and document/dependency gates pass.

All 34 recorded input hashes match the retained committed snapshot. Source
reconstruction gives the same runtime identity. Runtime and package files
match the original full candidate, and the method diff is exactly the two
approved endings. The prior full runtime/model/history evidence carries
forward; together with the repaired L1 audit and this follow-up, all 33 live
audits are cleared. Original failed-run receipts remain intact.

The [permanent closure record](../../decisions/kqk-half-wait-mate-ending-2026-11-01.md)
links exact commands, source identities, [results](../../decisions/evidence/kqk-half-wait-mate-ending-2026-11-01/results.json)
and [audit receipts/logs](../../decisions/evidence/kqk-half-wait-mate-ending-2026-11-01/checks.zip).
The original full-run record preserves its broader scope and limits.

Validation used Ubuntu/WSL. Native Windows Rust execution was not validated,
and Windows security settings were preserved. The unrelated README working
edit is untouched. No independent AI review has started; this closes technical
preparation, not publication readiness. Practical usability remains untested.
