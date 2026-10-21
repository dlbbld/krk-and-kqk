# Gemini KQK quarter-board initial reading review

Frozen received snapshot commit:
`7accada0abb54810184cedab73402b65bca6db5f`.
Candidate instruction/author-source commit:
`a4d9267e114422410dbb41ad06fbcc210dde0ed3`.
Author runtime source identity: `cb118d80c3a47924`, unchanged.
Independent selector raw SHA-256:
`1cf3cb3e1bd33d5cbd72c21c31d69a8a35d067dd43d015353341ca094920b69c`.
Codex, 2026-10-21. Initial reading, concrete witness checks; no exhaustive
method measurement or author-controller comparison.

## GGMQ1 — L1 reading adds a prohibition and omits a legal mate

L1 says "without going past Black's rank or file". Gemini instead rejects
reaching either line, explaining that Black could otherwise escape. That
extra condition changes an actual fresh-start selection.

White Kc6/Qf7 against Black Kd8:
`3k4/5Q2/2K5/8/8/8/8/8 w - - 0 1`.
Only phase four applies. L1 permits Qd7#, reaching the a8 lock on a guarded
square without passing Black's file. The frozen source instead returns
L3 Kb6. The claimed ...Ke8 escape is illegal because Qd7 attacks e8; the
move actually checkmates, with no Black reply.

This is a discrepancy in the independent implementation, not a demonstrated
failure of the written method. Do not add a reaching prohibition to the
adopted instructions to agree with this reading. The receiver reproduces
eight symmetry witnesses without changing any source.

## GGMQ2 — Four-square reading and table-row feedback

Only size six is forbidden. All eight table configurations with White on
the support square select A1's mating move into a four-square cage on a
fresh scan; the receiver confirms legality and mate. No extra exclusion or
forced M2 labeling is needed.

The phase-four table-row point is useful readability feedback: targets are
needed before the final cage is reached. Gemini identifies the row from
the one-line cage corner and orientation. This reading is retained, with
no adopted clarification or additional playing test yet.

## GGMQ3 — Freeze identities and resolve the witness before measuring

The completed files disclose the Argon-to-Flash switch and the user's request
to avoid looping. They constitute one mixed-model provider review. Initial
inputs match the packet; final source, reading, access record, transcripts,
task logs and scratch prototypes are retained. The prototype census/random
games do not establish results for the final source identity.

Checker: `tools/checks/kqk_quarter_gemini_initial_check.py`, exact commit
`522ed297808dd76325b3169e5f2813f0abcd6c21`, LF SHA-256
`3a2ccbe81dc22d2e1c86b137f9bb8f76bbe8dd574894c89a1ccb1db341e7113b`.
It records the eight L1 witnesses and eight four-square cases using the
frozen source and ordinary python-chess mechanics. The original artifacts
and all method/controller files remain unchanged.

The prepared `01-gemini-L1-followup.md` asks only for the concrete legality
and interpretation check, without another census or random-game run. Any
revision must remain separately identified under revision-02 with a new
reading/access addendum. Do not send measurement or author code to Gemini
until that follow-up is resolved and the chosen source is separately frozen.
Grok may continue its independent measurement without receiving this finding.

All lasting findings, exact witness FENs, source and input identities,
access limitations and scoped results are extracted to
`decisions/kqk-quarter-independent-2026-10-21.md`.
