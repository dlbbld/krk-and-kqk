# KRK mate trap maintenance review

Reviewed commit: `41eaee77abd9dfe3108560d6d046811bb866d14a`.
Runtime source identity: `19d230007de9b6be` (current Linux/WSL executables).
Reviewer: Codex, 2026-11-02; code-aware review of the reported repairs.
This is not an independent instruction-first review or publication clearance.

## Verdict

The three reported repairs are correct, and all three targeted checks pass
when rerun here. No existing KRK playing rule, move priority or remembered
continuation was changed by this commit. One presentation/coverage finding
remains below, in addition to the acknowledged provenance-check failure.

The earlier integration explicitly left examples and the illustrated companion
pending. This maintenance commit fixes the stated checker and replay failures;
it does not complete the illustrated companion's coverage of the new rule.

## Confirmed

1. **Continuation controls:** both replacement patterns now recognize the
   renamed opposition-check title and assert that replacement occurred. The
   complete continuation check passes, including the old-FR4 control, the
   rank/file drift control and both body-symmetry controls. Recording FR4 as
   terminal incorrectly is rejected on 2,280 nonterminal FR4 reply edges.
   [Rerun receipt](krk-mate-trap-maintenance/continuations.json).
2. **One-move markers:** the checker now groups each trap's three step labels
   under the parent rule and recognizes the leading numbered-step markers.
   The actual seven-graph count/marker check passes, with 21 KRK half-board
   markers. In separate temporary document copies I removed each of the six
   markers in turn; all six mutations were rejected. The working instructions
   were untouched. [Counts](krk-mate-trap-maintenance/markers.json),
   [negative controls](krk-mate-trap-maintenance/review-probes.json).
3. **Games and generator:** all 64 current example PGNs replay through the
   current stateful method graphs, including their rule annotations where
   present. All three example-generator tests also pass using the current
   WSL `krk_multi`. The commit changes 17 generated PGNs: 13 have changed move
   sequences, and four only change the event/title numbering. Three illustrated
   PGNs change annotations/coverage metadata without changing their moves.
   The quoted `fr5-rank` line is present exactly as reported.
   [Replay receipt](krk-mate-trap-maintenance/examples.json).
4. **KRK playing code:** the only change to `src/krk/half.rs` is the new
   `mate_trap_moves` diagnostic constructor. It calls the existing stateful
   `Play::moves` with the pending reply/finish stage. The normal controller's
   move selection and advancement are unchanged. The CLI exposes this state
   and reports it; the generator carries it through Black's reply instead of
   discarding it. Retreats still take the ordinary continuation through the
   existing `PushReply` handling, rather than being forced into refusal play.
5. **Focused technical checks:** all eight KRK instruction tests pass; release
   binaries build; Rust formatting and Clippy with warnings denied pass; the
   document links, glossary and exchange-dependency gates pass. Compiled
   execution used Linux/WSL and `target/wsl-tests`, preserving native Windows
   artifacts and Windows security settings.

## R1 — [P2] The guide's complete-coverage claim still omits the mate trap

`docs/methods/illustrated/krk-half-board.md:24` still says its two main games
show all six rank and all six file rules. Its rule-map introduction at line
314 claims an illustrated occurrence of every core rule, but neither the map
nor any of the four half-board illustrated PGNs includes **2.R5/2.F5** or
their numbered trap steps. There are now seven ordinary rules per direction.

The coverage checker shares the omission:
`tools/checks/illustrated_guides_check.py:28` constructs the half-board expected
set from the old internal rules 1–6. Current public translation turns that into
rules 1–4, 6 and 7, excluding the new rule 5. It therefore does not detect the
missing illustrations and would reject correctly labelled trap-step examples
until its inventory is updated. The guide builder also retains the old
six-rule note and unconditional complete-coverage sentence.

This is not a new playing-rule correction. Keep the current guide explicitly
partial until the trap is illustrated, or add the required retreat/refusal
examples and extend the expected coverage to the trap steps. Update the
builder as well as generated Markdown/PDF so rebuilding does not restore the
false claim. The existing TASKS item already calls for those new illustrations.

## Acknowledged guide-check failure and scope limits

I reproduced the provenance failure: `illustrated_guides_check.inspect()`
raises `AssertionError: src/krk/half.rs` against its historical approved source.
That source pin was not relaxed or bypassed. Repairing provenance alone will
not address R1's coverage inventory. The old provenance should remain retained
and distinguished from verification of the revised method.

The helper compiled successfully here under Linux/WSL against the current
release library. I cannot confirm the reported Mac compiler-setup failure
from this Windows machine. No PDF visual-layout review was performed.

I checked the live-runner inventory: the illustrated-guide check is absent
from its 33 checks. I did **not** rerun the entire live suite, and cannot verify
the status of a separate ongoing Mac run. The reported three passes were
independently reproduced; this review does not claim all 33 checks have
finished or that the publication checks are clear.
