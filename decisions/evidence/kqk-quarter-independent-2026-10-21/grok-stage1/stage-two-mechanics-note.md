# Additional harness checks for the custom chess mechanics

Use this with 02-measure.md, after the initial reading and selector are frozen.
Keep kqk.py and reading.md unchanged. This is measurement-harness validation,
not permission to add a method filter or repair a rule.

Your independent selector implements chess legality itself. Independently
cross-check the enumerated legal-start domain and the White move and Black
reply sets against an ordinary general chess library or a separately derived
mechanics checker. Include positions after White gives check, queen captures,
checkmate and stalemate. At minimum check all move/reply sets used by the
measured graph. Do not let the reference library select method moves.
Record exactly what coverage was completed and retain any disagreement.

The demo/selfcheck is not the exhaustive measurement harness. Preserve every
White candidate and every legal Black reply. Check repetition on both turns,
ignoring method memory but distinguishing side to move. Demonstrate that two
visits are allowed and a third on the same line is detected; separate sibling
branches must not be combined into a fictitious repetition. Include a mating
choice alongside a failing choice, and verify the White-50/White-51 boundary.
An entered phase without a candidate is a failure to report, not permission
to restart phase zero or skip to another phase.

Keep this note as an additional stage-two input in the access addendum. Retain
all controls, source hashes, logs and failures. If a required check cannot be
completed, state the limitation and follow the incomplete-result reporting in
02-measure.md. Do not open author code or another reviewer's results.
