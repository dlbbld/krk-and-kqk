Reviewed commit: `c7434e030f07bbf8f1c54c3d62d9c0198e760b8c`.
Runtime source identity: `e20cabe8110ac1d4`.

# Review: Knight Push README result and evidence-harness entry

Reviewed on 2026-10-28. All 22 runtime source files in the tested checkout
match the reviewed commit's blobs. The change affects only `README.md` and
`tests/evidence_harness.py`; it does not change playing instructions or runtime
rules. The local merge preserves both the reviewed change and the existing
measurement commits.

## Findings

No actionable findings.

The README explicitly labels Knight Push as development work and excludes
it from release 0.5.0. The stated 144,508 mating starts and 30-White-move
maximum agree with the checked controller. The new harness tuple resolves
to `tools/kqk_knight_push_validate.py --graph --n 400`. That wrapper selects
`queen-push`, whose executable command includes `--knight-push`.

## Verification

- Captured the harness's dispatch without executing its other calls: all
  seven method validators remain present, and the new command is correct.
- Ran the added Knight Push validator with its actual `--graph --n 400`
  arguments: independent chess-library replay checked the full graph,
  all 144,508 exported roots mate, maximum 30 White moves, and all 400
  complete longest-line sample games replay legally through checkmate.
- All nine existing method-tools rejection tests passed.
- The local-link, exchange-dependency and shared-glossary gates passed.

Rust execution used Ubuntu through WSL. The validator's executable lookup
was redirected only to the approved separate `target/wsl-tests/release`
directory; its validation code, arguments and playing controller were not
patched. The validator required the executable's source identity to match
the checkout. Native Windows execution is not claimed.

This is a scoped implementation review of the two-file change. The entire
Rust suite and the six unchanged method-validator calls were not rerun.
It is not an isolated-input independent derivation of the method or a human
usability assessment.
