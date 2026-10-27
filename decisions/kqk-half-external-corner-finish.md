# KQK half-board: external corner finish with an immediate final cage

Superseded on 2026-10-27: phase zero B was removed from the KQK half-board
method ([record](kqk-half-no-zero-b-2026-10-27.md)).

Adopted by Daniel on 2026-10-23, including his correction of the king step
to Kd7–d6 and Kd8–d7 in the supplied examples.
Exact instruction/controller/test commit:
`57ac47396505360b1d92bba6967f64d887116101`.
Runtime source identity: `3dff09a0c66ff190`.
Final corner/wording/history checker commit:
`dff0bb68c0f0d3748450b3a24d39f692db327be4`.

## Adopted structure and play

Phase zero now contains two complete finishes: Z1 supplies any immediate
mate in corner opposition; Z2 calls the separate corner-finish procedure,
starting with P1. Z2 is a procedure call, not another single-move rule.
The phase's entry set remains unchanged, and the procedure is used only
for this special startup case. Ordinary half-board play remains in phases
one and two.

The procedure remembers Black's starting corner. The new final cage is
the corresponding corner rectangle with the queen on a cage lock square,
Black inside but off the queen's rank/file, and our king outside. This
definition does not redefine the ordinary half-board cages.

Preparation follows these explicit continuations:

- P1 moves the queen to a cage lock square only if it immediately creates
  the final cage. After Black replies, continue with M1.
- Otherwise P2 moves the queen two diagonal steps inward from the target
  corner. After Black replies, continue with P3.
- P3 uses the same queen instruction as P1. After Black replies, continue
  with M1.
- Otherwise P4 moves our king one square along its file towards the queen's
  rank, or along its rank towards the queen's file. After Black replies,
  retry P3. P2 is not repeated.

P1 and P3 are written identically but reached at different continuation
points. This avoids an extra stage test for the player and avoids moving
the queen back to its current square when the later preparation is scanned.

M1 and M2 are word-for-word the knight approach mating rules: approach the
support mating square outside the final cage, keeping every closest legal
destination, then move the queen to the mating square. The local heading
and introduction identify the final rectangle as the cage used here.
The existing eight finishing-table rows are preserved.

The phase-zero coordinate examples and rotation language move to the
explanations. Both of Daniel's games, including both Black replies and the
orthogonal king preparation, are retained as
PGN examples (`docs/methods/examples/kqk-half-final-cage.pgn`, since removed).

## Why the king preparation is part of the method

With Kd7/Qc7 against Ka8, Qc6+ Ka7 allows Qb5 to create the final cage
immediately. After Qc6+ Kb8, Qb5 would give check and require Black's reply
to complete the cage. That latter play is no longer permitted by this
procedure. Instead play Kd6; after the forced Ka7, Qb5 quietly creates the
final cage on White's move.

With Kd8/Qc7 against Ka8, Qd7 would leave our king inside the corner
rectangle. P1 therefore does not supply that move. Qc6+ Ka7 permits Qb5;
after Qc6+ Kb8, the preparation is Kd7 Ka7 before Qb5. The earlier proposed
diagonal king step is not adopted.

The king step is orthogonal movement towards one queen coordinate, not a
requirement to reduce king distance to the queen. Kd7–d6, for example,
leaves that distance at one. In all 16 reached P4 positions there is
exactly one legal move meeting the written instruction.

## Verification

The new external-procedure checker (`tools/checks/kqk_half_external_corner_finish_check.py`, since removed)
models the written geometry and continuations using python-chess for
legality. It pairs every candidate and Black reply with the production
graph, using its own procedure memory:

| Indicator | Result |
| --- | ---: |
| Phase-zero starts | 832 |
| Opposition starts | 376 |
| Other corner-knight starts | 456 |
| Direct P1 shifts | 440 |
| P2 initial preparations | 16 |
| Reached P4 positions | 16 |
| Paired reachable states | 1640 |
| Move/reply/continuation discrepancies | 0 |
| Maximum from a phase-zero start | 9 White moves |

Every P1/P3 move creates the final cage before Black replies and gives no
check. Every reply preserves that final cage. Only Z1/M2 terminate play
inside the corner procedure. Both PGNs and all four complete variations
replay legally to checkmate with matching rule labels; native tests also
follow them through all eight board symmetries.

Both-turn board-history checks on the complete corner component find no
third occurrence on an actual line. No White board has three graph
occurrences; among Black-board groups with at least three graph occurrences,
the maximum actual chain is one. The acyclic graph's nine-move bound also
rules out a fifty-move draw in this component.

The complete controller and independent python-chess graph replay agree:

| Whole method | Result |
| --- | ---: |
| Legal starts | 144508 |
| Mate under every permitted choice and Black reply | 144508 |
| Reachable controller states | 202852 |
| Maximum L(s) | 47 White moves |
| Sum of per-start L(s) | 2782948 |
| Mean L(s) | 695737/36127 = 19.258089518… |

The ordinary half-board rule/action functions are byte-identical after LF
normalization to baseline `880c921`. Their actions remain in ordinary play;
they do not enter the corner procedure. The five other complete graph
payloads, including the optional rook half-board variant, are byte-identical
to the baseline fingerprints retained with the
[Claude review follow-up](claude-wording-review-followup.md), excluding
source and method headers. Thus the changed playing region is the startup
corner finish, whose history and continuations are checked separately above.

Further checks pass:

- All 103 Rust tests natively on Windows and all 59 Python tests.
- Complete continuation checks for all five methods: 8721328 nonterminal
  edges, no current gaps, text/ending/manoeuvre errors, and passing negative
  controls.
- Queen terminal-choice audit: no terminal move outside explicit mating
  instructions; the existing half-board B1 mating ending remains authorized.
- All uniqueness markers: half-board queen preparation P1–P4 each gives
  one move wherever reached. This document now has 15 markers; the other
  documents' counts are unchanged.
- M1/M2 body equality with knight approach, P1/P3 body equality, and all
  eight finishing-table rows.
- All five shared instruction-reading sections remain identical. Their
  named-rule sentence is now location-neutral so it also covers procedure
  calls; its scan and phase-entry semantics are unchanged.
- All five instruction-only review exports include their complete playing
  instructions; the half-board export includes the external procedure.
- Formatting, document links and the exchange-dependency gate.

Windows Smart App Control stayed enabled; no WSL fallback was needed.
These are implementation/regression checks, not a fresh independent AI
review or evidence of human usability. Publication readiness is unchanged.

## Exact evidence and reproduction

The [evidence directory](evidence/kqk-half-external-corner-finish/) holds
the corner comparison, continuation result, terminal audit, marker counts
and graph fingerprints. Its [manifest](evidence/kqk-half-external-corner-finish/manifest.json)
records raw receipt hashes and LF/CRLF byte forms, exact source/checker
commits, dependency hashes, verification commands and comparison baseline.
The manifest's raw UTF-8 LF SHA-256 is
`b09be58670ba614ca11333477863af220018737d7d674421bb094b7f2ae8ee70`.
Local Git attributes preserve the receipt bytes.

The original research checker `tools/checks/kqk_half_corner_finish_check.py`
is retained unchanged with its historical source pin. The adopted procedure
has the separately named external-procedure checker. No old pin or receipt
was relaxed to accept this runtime identity.

The continuation, terminal, marker and fingerprint receipts use checker
commit `66df1f1ab32eebc5d17a1c36a61e585fafc76d75`; the final corner receipt
uses `dff0bb68c0f0d3748450b3a24d39f692db327be4`. Runtime sources are identical
at both commits. Rebuild the release binaries at the appropriate retained
commit, require runtime identity `3dff09a0c66ff190`, then run the manifest's
commands with new output paths. Preserve the cited commits and receipt
bytes rather than overwriting older results.
