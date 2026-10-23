# Half-board selection subsection review

Reviewed instruction/source commit: `5729162be257414cd097b6afeec7e4df20ac3d52`.
Runtime source identity: `834c26417cb870e3`. Date: 2026-10-23.
Baseline commit: `60bf12805aeba89b9272f488a2023c2e9ad080a5`, runtime
`b0fa722997975e2f`.

## HS1 — Approved placement implemented in both half-board methods

Phase one still builds the cage. The separate selection-only phase is
removed, and phase two now shrinks the cage and mates. It begins with the
same unlabelled direction-selection subsection in KRK and KQK: rank for
only a rank cage, file for only a file cage, either for both. Immediately
play a move using the chosen direction on that White turn. The former
shrinking phase three is renumbered two; S1–S3 are retired from the current
instructions. FR/FF labels and playing rules are unchanged.

## HS2 — Startup and after-Black selection are both covered

The subsection applies even when a starting cage skips phase one.
Ka1/Qc3 against Ke4 and Ka1/Rc3 against Ke4 retain both rank and file
choices. After B1, choose only after Black's reply, as before. The queen's
conditional B2 continuation is unchanged. The selected direction stays
fixed in core play; the optional rook switch policy is preserved.

## HS3 — Complete play is identical

The controllers already fold selection into the first rank/file move.
Only source comments naming the phases change. Complete snapshots from
exact committed sources prove all six graph payloads byte-identical after
verifying and excluding the source/method headers. No labels or memories
are normalized. Thus all moves, Black replies, stored state, failures and
longest-line values are preserved. Runtime identity changes because source
comments participate in it, not because playing code changed.

## HS4 — Checks and remaining proposal

All 18 focused native half-board Rust tests and 59 Python tests pass.
All five continuation-text checks, matching-selection text checks,
formatting and documentation gates pass. Current explanations, examples,
implementation guide and checker expectations use the new structure.
Fresh review-packet smoke preparation succeeds for both methods.

The phase-zero document is explicitly a discussion draft. Its layout,
phase-zero references and replacement one-pass note remain unadopted.
The current common note is not changed by this selection approval.

Permanent adoption, complete snapshot receipts and exact reproduction
identities are retained in `decisions/half-board-selection-subsection.md`
and `decisions/evidence/half-board-selection-subsection/`. They do not
depend on this review exchange. No fresh independent AI review or human
usability result is claimed; the publication gate remains unchanged.
