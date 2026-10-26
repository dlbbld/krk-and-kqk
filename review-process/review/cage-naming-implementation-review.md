# Review: cage naming implementation

Reviewed commits: `c6b1966` (implementation) and `9148869` (records), against
baseline `039ff2b`. Runtime source identity: `228c59ff10688b16` (baseline
`dbdbac687a2d3632`).
Claude Code, 2026-10-26, at Daniel's request; roles changed for this change.
Review only; no method, controller or record was modified. This does not
satisfy the publication gate's two-independent-AI requirement.

## Verdict

The implementation is sound and play is unchanged. The split into **rook
quarter cage** and **queen quarter cage** is correct. It fixes a flaw in my
proposal's N2, which would have put the queen's knight's-move exclusion into a
shared definition: Kb6/Rc7 against Ka8 is the rook's target cage. Six small
wording findings remain (CI1–CI6); none changes a move.

## Independent verification

Codex verified by inverse label substitution and focused WSL tests, without
full game graphs. This review adds the full graphs, run natively on macOS.

- **All five complete graphs**, exported at `039ff2b` and at `9148869`, are
  identical in every position, move, Black reply, successor and rule
  (`graph_relabel_check.py`): KRK half 241,840 positions and 1,097,816
  moves; KRK quarter 180,056 / 2,647,184; KQK half 202,852 / 1,141,176;
  KQK quarter 293,848 / 2,119,880; knight approach 193,772 / 1,764,832.
- **Rule titles.** Exactly the 16 titles in
  `decisions/evidence/cage-naming/label-map.json` changed in the graphs,
  and no others.
- **Full suites:** document gates, all Python tests and all 16 Rust test
  suites pass. So do the continuation checker, the choice-count checker, the
  final-cage table checker (144,508 positions, no differences), the KRK
  quarter pairing check (0 discrepancies), and the exit-state check on all
  five graphs. The skipped-condition check also passes on all five, with its
  positive controls, after updating my own checker to `18be36b`'s KRK
  quarter numbering.
- **Glossary gate, mutation-tested on the working tree and restored:** it
  rejects a changed table coordinate (h8/g5 row), a bare "cage" in KQK
  quarter B1, a changed queen-quarter-cage definition in knight approach, a
  removed One-rank cage definition in KQK half, and Opposition used in
  knight approach without its definition.

## Findings

- **CI1 — half-replaced term (KRK quarter-board, explanation, line 354).**
  "A restored rank or one-file cage completes phase three" was "a restored
  rank or file cage". It should read "one-rank or one-file cage". The gate
  cannot see this, because "one-file cage" is a registered term.
- **CI2 — KQK quarter-board safety phrasing not unified.** N7 proposed one
  phrase. L1 still says "unattacked or guarded by our king"; L2 says "a
  square guarded by our king or not attacked by Black"; B1, the phase-two
  entry, A1, R1 and R2 say "a square guarded by our king or a square not
  attacked by Black". Use one phrase throughout; the last is the most
  explicit.
- **CI3 — one concept, three names (KQK quarter-board phase zero B).** ZB2
  "Remember Black's corner for ZB3", ZB3 "the remembered corner" and the
  explanation's "Black's original corner" are what KQK half-board now calls
  the glossary term **Black's starting corner**. Under N0, KQK
  quarter-board should define and use that term. ZB1's "Black's corner"
  can stay, since Black is in the corner at that moment.
- **CI4 — depth examples removed (both half-board methods).** The rank and
  file cage definitions lost "For example, with the rook on rank 7 and the
  black king on rank 8, the rank cage has depth one" and the file
  counterpart. Round-two readers used them to fix the counting. Restore each
  as an example sentence after the Depth definition, outside the canonical
  definition text, or in the explanations.
- **CI5 — dangling sentence (KRK quarter-board, Finishing squares).** "There
  are two squares a knight's move inward from the target corner." is followed
  by the unrelated "Once king and rook are connected…". Put "Once king and
  rook are connected…" first, then Target corner, then the knight-move
  sentence, which leads into the final rook and king targets.
- **CI6 — cosmetic.** Four rule titles are wrapped inside the bold text:
  KQK quarter B2 ("Enter an empty edge / line") and R3, and knight approach
  K2 and K3. Keep each title on one line so titles can be found and compared
  with controller labels. In the glossary, King approach square's file-play
  paragraph is unwrapped, and "The target is on …" uses an undefined word
  for the square being defined; "It lies on …" avoids it.

Already present at the baseline and unchanged: KRK half Z1/Z2 labels use a
colon while the document uses a dash, and knight approach labels "C2 Empty
edge line", "C3 Safe corner" and "M2 Move to the mating square" differ from
the document titles.

## Agreement with the implementation reply

Agreed on all points. The rook/queen split, the corner-level lookups (ZB1/ZB2
before a cage exists, and the support mating square before the queen arrives),
the shared final cage, the target cage, the glossary as master copy with
self-contained methods, and the stated limits of the gate are all as
proposed, or improved on it.
