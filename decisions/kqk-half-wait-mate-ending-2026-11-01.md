# KQK half-board wait-mate ending: C1 resolved

Daniel explicitly approved C1 on 2026-11-01: **"Yes, adopt the explicit mate
ending."** Rules 2.R6 and 2.F6 now finish if their prescribed queen move
checkmates; otherwise they retain their existing continuation after Black's
reply. No permitted move, production controller or continuation memory changed.

Adopted instruction and checker commit:
`b1062a20041975b377e89baea27aa7120ec416db`.
Runtime source identity remains `c3c95484962c1848`.

## Written change and checker contract

The two wait rules now end:

> Then if this move produces mate, we are finished. Otherwise, after any Black
> move, continue with 2.R1.

File play uses 2.F1. The original witnesses remain Kb3/Qf2 against Ka1,
2.R6 Qb2#, and its file reflection Kc2/Qb6 against Ka1, 2.F6 Qb2#.

The continuation checker records these exact endings. The terminal auditor
accepts wait-rule mates only after checking that both adopted endings are
present in the instructions. A regression control independently removes each
ending and requires rejection. Other terminal rules retain their existing
authorization; the audit still requires actual legal checkmate and the complete
set of Black replies for every checking choice.

## Verification and retained evidence

All affected checks pass against the committed adoption snapshot:

- Full terminal audit of all four queen methods: no mating choice outside its
  explicitly authorized ending. Half-board has 40 mating choices under 2.R6
  and 40 under 2.F6, now explicitly covered.
- Full continuation audit of all six methods: no text, edge, ending or
  manoeuvre errors; historical defective-wording and branch-inversion controls
  remain detected.
- Terminal-filter and missing-ending controls: all three tests pass, including
  the exhaustive geometric attack-filter comparison.
- Rule forms, definition usage, current document/CLI surfaces, generated
  appendices, packet isolation controls and document/dependency gates pass.

All 34 recorded input snapshots were compared with the retained commit's
archive, normalizing CRLF to LF, and matched their SHA-256 values. Reconstructing
the ordered runtime FNV-1a digest from committed source produced the same
identity as the executables. Runtime and package files match the original full
stage-three candidate byte for byte. The method-document diff is exactly the
two approved endings, verified by reconstruction of those substitutions.

- [Results, input identities and commands](evidence/kqk-half-wait-mate-ending-2026-11-01/results.json).
- [Audit receipts and logs](evidence/kqk-half-wait-mate-ending-2026-11-01/checks.zip).

The full runtime/chess, document-model, exit, skipped-condition, marker,
finishing and history evidence in the
[stage-three record](method-stage-three-preparation-2026-11-01.md) carries
forward under the unchanged runtime identity. Together with its successful L1
checker repair and this terminal/text follow-up, all 33 current live audits
are cleared. The original failure receipts remain intact as the initial run.

## Reproduction and scope

From the adopted commit in Ubuntu/WSL, build the release binaries and run:

```sh
python3 -m unittest discover -s tests -p test_kqk_terminal_choices.py
python3 tools/checks/kqk_terminal_choices_check.py --output target/wait-mate-terminal.json
python3 tools/checks/explicit_continuations_check.py --output target/wait-mate-continuations.json
python3 tools/checks/method_surface_check.py --binary-dir target/release
python3 tools/doc_gates.py
```

The retained commands include the remaining rule-form, definition and packet
checks. Validation used Ubuntu/WSL; native Windows Rust execution was not
validated and Windows security settings were unchanged. The unrelated README
working edit was preserved.

All three stages of technical preparation are complete. This is not an
independent AI review or a publication-readiness decision. No independent AI
review has started, and practical usability remains untested.
