# KQK startup phases that finish in mate

Adopted by Daniel on 2026-10-23. This is development work.

Subsequent label-only refinement on the same date: Daniel approved ZA/ZB
labels in both methods. Z1 becomes ZA1. Half-board's P1–P4 and M1/M2 become
ZB1–ZB6; quarter-board's Z2–Z6 become ZB1–ZB5 in order. Ordinary quarter-board
M1/M2 retain their labels. This supersedes the interim P-label suggestion.
Source and instruction edits were checked as exact identifier substitutions,
with focused label/continuation checks. No exhaustive play verification was
rerun. The measurements and identifiers below describe the pre-rename source;
their original receipts and commits remain unchanged.

Exact controller/instruction/test commit:
`a95e85831422cac4aa81dba9faa7c73c1ad5b48a`.
Final instruction layout and quarter-board text-model commit:
`1af9f0575083e2e0558b35a2e40135ee6f2a81ca`.
Final continuation-checker commit:
`54b6c0bc53e07d1f731de8a51d1d5472ded67a38`.
All three contain the same runtime sources: `0b96c6befe418379`.
Comparison baseline: `6c3ff25dbd5e21aefdda606079de8ba13289af91`,
runtime `3dff09a0c66ff190`.

## Structure

Both queen half-board and quarter-board now check phase zero A, corner
opposition, before phase zero B, corner finish. Each has mate as its result.
Zero A requires Black in a corner and the kings in opposition. Zero B
requires Black in a corner and the queen at knight distance. Ordinary
phase one follows if neither applies; the startup phases are not rescanned
later. Overlapping entries retain opposition priority.

The shared first-applicable-rule guidance now applies directly to every
startup move. The common opening is "Start with the first phase" in all
five methods. The other three startup methods are unchanged.

Half-board places its existing P1–P4 and M1–M2 inside zero B, removing the
external procedure and its delegating Z2 rule. Preparation still remembers
the original corner, and P4 returns to P3 without repeating P2.

Quarter-board retains its own Z2–Z4 preparation. After Black's reply to Z2
or Z4, continue with local Z5/Z6, which use the same finishing instructions
as ordinary M1/M2. The startup finish does not enter phase five or recheck
its entry. The controller remembers this local continuation and displays
Z5/Z6; ordinary phase five retains M1/M2. It does not adopt half-board's
different king-preparation branch.

This supersedes the presentation in
the external half-board procedure record (removed on 2026-11-30, kept in release 0.8.0)
and quarter-board's startup result in
[the earlier phase-zero form record](phase-zero-form.md). Those records and
their measurements remain historical evidence for the exact sources they name.

## Verification

The [startup comparison checker](../tools/checks/kqk_startup_phases_check.py)
passes on the exact committed sources. Its
[complete graph comparison](evidence/kqk-startup-phases/comparison.json)
requires identical root values and normalized states, every White choice,
Black reply and successor. The only normalization maps startup Z5/Z6 to
the former M1/M2 and identifies the finishing continuations `ZMate`, `M`
and `Proceed(5)`. Every state merged by that normalization must itself
have identical outgoing transitions and longest-line value. Other memory,
including Z3's original corner and all ordinary continuations, is preserved.

The checker also verifies that the final cage holds after every Black reply
to Z2/Z4. Thus removing the former phase-five entry test does not change
reached play. From every startup entry, the new quarter-board graph stays
within Z1–Z6 and terminates only through Z1 or Z6.

Unnormalized quarter-board states increase from 293144 to 293848 because
the local startup finish is remembered separately from ordinary M1/M2.
There is no added move choice. The normalized comparison passes for the
whole graph, not only the startup component.

| Whole method | Half-board | Quarter-board |
| --- | ---: | ---: |
| Legal starts | 144508 | 144508 |
| Mate for every permitted choice and reply | 144508 | 144508 |
| Maximum White moves | 47 | 37 |
| Sum of per-start longest lines | 2782948 | 2245292 |
| Mean longest line | 99391/5161 | 80189/5161 |
| Zero A starts, selected first | 376 | 376 |
| Remaining zero B starts | 456 | 456 |

Every start's longest line is unchanged from the exact baseline. These
figures describe the current baseline and adoption; earlier instruction
versions have their own recorded results.

The other five production variants, including queen half-board and the
rook optional extension, have byte-identical graph payloads to
[the baseline fingerprints](evidence/kqk-startup-phases/baseline.json),
after removing only source/method headers. Their remembered states, node
order, moves, replies, labels and values are unchanged.

The [half-board corner check](evidence/kqk-startup-phases/half-corner.json)
still matches all 1640 reached corner states against its separate literal
model, with no discrepancies. Every P1/P3 move creates the final cage
immediately; P4 returns to P3. Both PGNs and all four variations replay
legally to mate. The component's maximum remains nine White moves, and
its both-turn history check finds no third occurrence on an actual line.

Further verification:

- All 103 Rust tests passed natively on Windows; the expanded exhaustive
  startup-entry test separately checks A's priority and B's remaining
  entry set over all 144508 legal queen starts.
- All 59 Python tests, formatting, local links and the exchange dependency
  gate pass. All five instruction-only exports include complete instructions.
- The [continuation check](evidence/kqk-startup-phases/continuations.json)
  passes on 8722928 nonterminal edges, with no current gaps, text, ending
  or manoeuvre errors. Its inverted/historical negative controls pass.
- The [terminal audit](evidence/kqk-startup-phases/terminals.json) finds
  no mate outside explicit mating instructions. Quarter-board's startup
  mating instruction is now Z6; ordinary M2 remains separate.
- The [single-move marker check](evidence/kqk-startup-phases/move-counts.json)
  passes: half-board has 15 markers; quarter-board has eight, including
  Z6. Z5 retains every tied closest king move and is not marked unique.
- The [quarter-board text model](evidence/kqk-startup-phases/quarter-model.json)
  explores all 293848 reached states, mates from every legal start and
  finds no instruction gaps or reported problems. Its per-state rule and
  complete move-set comparison has zero differences from the controller.
- M1/M2 wording in half-board is unchanged and still matches knight
  approach. Quarter-board Z5/Z6 matches ordinary M1/M2 except the local
  continuation label. All eight finishing-table rows are retained.

Windows Smart App Control remained enabled; no WSL fallback was needed.
The continuation check uses Python UTF-8 mode. An initial default-encoding
invocation stopped on a Windows decoding error; a subsequent text check
also exposed an outdated lowercase phrase expectation for standalone Z1.
Neither failed invocation is retained as successful evidence. The final
checker matches the approved capitalized instruction and passes.

## Evidence and reproduction

The [manifest](evidence/kqk-startup-phases/manifest.json) records exact
commits, LF-normalized checker/test hashes, raw receipt hashes, byte forms
and verification commands. Receipt bytes are preserved by the scoped
`.gitattributes` rule. No experimental patch is involved. Every measured
production tree is retained as a real Git commit; do not squash or rebase
away the commits above.

The comparison and half-board receipts use final instruction commit
`1af9f05`; terminal and marker receipts use controller commit `a95e858`;
the final continuation receipt uses checker commit `54b6c0b`. They all
measure runtime `0b96c6befe418379`. The manifest distinguishes these
identities rather than assigning all results to a later combined tree.

To reproduce, build all release binaries in a separate checkout of baseline
`6c3ff25`, run `tools/checks/method_graph_fingerprint.py`, and export
`kqk_daniel --quarter graph` to a binary UTF-8 stream. The raw graph is not
retained permanently: the exact source is retained, and both its raw and
LF-normalized payload hashes are recorded in the comparison receipt.
Then build the recorded adopted source and run the manifest's comparison
command with the baseline graph and fingerprint paths. The checker verifies
the baseline source identity and payload hash before comparing. Use fresh
output paths; do not overwrite the receipts.

These checks do not constitute a fresh independent AI review or human
practice. Publication readiness is unchanged.
