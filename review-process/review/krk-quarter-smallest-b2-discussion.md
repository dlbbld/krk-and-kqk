# KRK quarter-board smallest-B2 discussion

Reviewed commit: `71f3332b12044b92e0040d8635b0cb19d3e86c51`.
Runtime source identity: `ba105d44de275add`; production source unchanged.
Reviewer: Codex. Date: 2026-10-18. No experimental production build.

- **SB1 — The proposed implication fails even after a minimum B2.** With
  Kb1/Ra1 against Kc3, Ra2 is the only eligible B2 move and makes the
  smallest available cage, size 56. After Kd3, R1 selects Rc2 (size 42),
  rather than Rb2 (size 49). Rc2 is a guarded, non-crossing two-square move.
  The legal line and complete local candidate sets were checked with
  python-chess and found in the current retained graph.
- **SB2 — Other entries also matter.** C2 can reach the same position,
  and the position before R1 may itself be a legal start. B2 alone cannot
  establish a universal one-square R1 property.
- **SB3 — Discussion only.** No instruction or controller changed. No new
  full measurement is claimed. An explicit one-square R1 remains a separate
  possible experiment, not an adopted repair to Daniel's proposal.

The lasting counterexample and assessment are in
`decisions/krk-quarter-smallest-b2-discussion.md`.
