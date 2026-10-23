# KRK half-board geometric cage and B1 safety adoption

Reviewed instruction commit: `1f13a156cc8fdf1f37bd9e82de4d1a5e952a6840`.
Runtime source identity: `85c2b8f9c8206ca2`; production source unchanged.
Reviewer: Codex. Date: 2026-10-18. No patched production build.

- **G1 — Confirmed instruction applied.** Daniel reiterated his earlier B1
  condition: the destination is not attacked by Black's king or is guarded
  by our king. The condition is now explicit in B1, and the turn-dependent
  cage paragraph is removed. Codex's repeated approval request was unnecessary.
- **G2 — Choice scope preserved.** Apply safety before minimizing each axis.
  Keep free choice between available cage types, all ties and the phase-two
  continuation. The existing controller already implements this decomposition.
- **G3 — Exhaustive local check reproduced.** Checker `51eaf9b` and literal
  selector `330e202` matched their retained snapshots. Their rerun reproduced
  the retained result: zero B1 differences on 87,360 uncaged legal boards,
  including all attacked-and-guarded choices and the requested Ra4 example.
  Documentation gate, six instruction-litmus tests and whitespace checks pass.
  No new full-game measurement or independent review packet is claimed.

Adoption and reproduced evidence are recorded in
`decisions/krk-half-geometric-cage-proposal.md`; standing direction is in
`PROJECT_DNA.md`. Only the tightening-word definition remains pending from
that proposal. KRK quarter-board and the other methods are unchanged.
