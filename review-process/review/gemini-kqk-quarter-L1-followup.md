# Gemini KQK quarter-board L1 follow-up review

Frozen revised-source snapshot commit:
`b8ec0cbffb75d89fc6b694cb83712d5be8f4e26f`.
Candidate instruction/author-source commit:
`a4d9267e114422410dbb41ad06fbcc210dde0ed3`.
Author runtime source identity: `cb118d80c3a47924`, unchanged.
Independent revision-02 selector raw SHA-256:
`0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3`.
Codex, 2026-10-21. Scoped follow-up verification; no exhaustive measurement
or author-controller comparison.

## GGMQ1 — Discrepancy acknowledged and fixed in a separate implementation

Gemini confirms Qd7# in Kc6/Qf7 against Kd8, and that the claimed ...Ke8
escape is attacked by Qd7. L1's "without going past" permits reaching;
reusing R2's stronger reaching exclusion was an implementation/interpretation
discrepancy. The adopted written method and production code need no change
to resolve this witness.

The original source, reading and access record remain byte-identical to the
stage-one snapshot. The separately saved revision has one executable change:
L1 calls a new helper that allows reaching while excluding going strictly
past Black's lines. All other executable syntax is unchanged. Retain both
interpretations and their access history.

The receiver confirms the corrected L1 mate in all eight board reflections,
where the original still selects L3, and confirms all eight four-square A1
mates remain permitted. Checker source commit:
`bcb25680a3382cbffc37c1656346a923677ae6ef`, raw UTF-8 LF SHA-256
`fb8d723566922106b3d27a3dd3133327076c9047bdf2dc86a9db3e10e957e0e4`.

A minor prose attribution remains wrong: Kc6 does not attack c8; Qd7 does.
This does not affect checkmate or the revised selector. Preserve the received
record and qualify that statement rather than silently rewriting it.

## GGMQ3 — Measure the identified revision; preserve follow-up provenance

The follow-up question was supplied and the updated access record discloses
it. An updated archive retains 61 session/transcript/task/scratch/input
members. This is the same Google-provider review after receiver feedback,
not a new blind reading. Exact deployed model identity and hidden host context
remain uncertified. The stage-two addendum should supply a complete current
model/tool/file/environment inventory.

Gemini may receive `02-gemini-revision02.md` and the unchanged `02-measure.md`
from the coordinator packet. The cover note binds the run to the revised
source, reading and access hashes. Results belong under revision-02 with
new harness/log/access records. The originals and revision files stay frozen;
no prototype census or random-game claim transfers to the revised source.
The harness must isolate the selector's mutable input state and exercise
its actual evaluator with small failure/draw controls.

No exhaustive result is yet claimed and no author source should be supplied
until the revised measurement is frozen. Grok's separate author comparison
can proceed independently. Durable identities, receipts, results and the
handoff are in `decisions/kqk-quarter-independent-2026-10-21.md`.
