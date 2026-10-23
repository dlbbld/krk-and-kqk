# Half-board direction selection belongs to the shrinking phase

Adopted by Daniel on 2026-10-23 for both KRK and KQK half-board.
Exact adopted instruction/source commit:
`5729162be257414cd097b6afeec7e4df20ac3d52`, runtime source identity
`834c26417cb870e3`.

## Written structure

Phase one still builds a cage. The former selection-only phase two is
removed, and the former shrinking phase three becomes phase two:
"shrink the cage and mate", entered when there is a cage, with mate as
its result. Its first subsection, "Select rank or file", has identical
wording in both methods:

> Before your first move in this phase, select the playing direction:
>
> - If only a rank cage exists, choose rank play.
> - If only a file cage exists, choose file play.
> - If both cages exist, choose either direction.
>
> Keep the chosen rank or file play. On the same turn, follow the rank or
> file instructions below and make a move.

The subsection applies on entry with an existing cage as well as after
cage building. B1 still advances after Black's reply; the queen's B2
retains its conditional after-Black continuation. The choice is made from
the cages present on that White turn, not committed on the cage-building
move. A position such as Ka1/Qc3 against Ke4 skips cage building and still
receives the choice before its first phase-two move. The corresponding
rook position retains both choices too.

S1–S3 are no longer labelled rules. Their three existing alternatives
are the subsection's unlabelled bullets. FR/FF labels, conditions, priorities
and continuations are unchanged. Core play holds the chosen direction;
the optional rook switching rules retain their existing behavior.
Current explanations, examples, implementation guide and continuation-text
expectations use the new structure. Historical review inputs and checkers
whose older S labels identify historical results remain unchanged.

## Controller and complete-graph comparison

Both controllers already combine selection with the first playing move.
No Rust expression or control flow changes. Only source comments naming
the phases were updated; stripping full-line comments gives identical
Rust source before and after in the two affected modules. Because runtime
identity includes comments, the identity changes even though play does not.

The complete baseline was captured from
`60bf12805aeba89b9272f488a2023c2e9ad080a5`, runtime `b0fa722997975e2f`.
After committing the adopted source and rebuilding all release binaries,
the [graph fingerprint checker](../tools/checks/method_graph_fingerprint.py)
compared all six controller graphs. Every node/edge byte is identical
after verifying and excluding only the source and displayed-method headers.
There is no rule-label normalization or memory normalization in this run.

| Controller | States | Reply edges |
| --- | --- | --- |
| KRK half-board | 241,840 | 1,097,816 |
| KRK half-board with optimization | 241,040 | 1,078,360 |
| KQK half-board | 202,836 | 1,141,168 |

Thus legal starts, every playing choice and Black reply, successor memory,
failure flags and longest-line values are unchanged, including the other
three methods. No draw histories are added or removed by the presentation
change. This is an exact regression comparison, not a fresh independent
derivation, draw-checker run or human-usability result.

## Verification

All 18 focused native Windows half-board Rust tests pass, including deferred
selection, retaining the chosen axis, optional switches and the startup
finishes. All 59 Python tests pass. The five-method continuation-text checks
pass with the retired S entries removed from the current expectation table.
The two selection subsections match exactly, and neither half-board document
retains a phase-three reference or S1–S3 reference. Formatting and documentation
gates pass. Both methods' independent-review packet builders prepare fresh
instruction-only packets successfully; those smoke checks run no AI review.

## Exact evidence and reproduction

The fingerprint checker was committed before both captures; its LF-normalized
SHA-256 is `79764375d829aa5987ccdb1a838b56f3ab9b93158b77aa6232d0c475514eaf2a`.
The receipts record each exact commit, every dependency hash, runtime and
binary identities, node/edge counts and graph payload hashes.

| Receipt | Raw byte form | Raw SHA-256 |
| --- | --- | --- |
| [Before](evidence/half-board-selection-subsection/before.json) | UTF-8 CRLF | `e3d7e773e00d66a5db4a144255028b259ec985886c256625621db5630b1c45ed` |
| [After and comparison](evidence/half-board-selection-subsection/after.json) | UTF-8 CRLF | `ce8e84683a81bd4a083a80d42b41cb8479de0b3bd78becdc3148714e1a1cca9f` |

Local Git attributes preserve the receipt bytes. To reproduce, build each
recorded commit's release binaries and run the fingerprint checker with
`--output` naming a new snapshot. At the adopted commit, supply the retained
baseline with `--compare` as well. Do not update old receipt source identities
or relax another checker's pin to accept a different build.

The phase-zero layout and common one-pass note were not adopted by this
selection change. Daniel subsequently approved them separately; see the
[phase-zero form adoption](phase-zero-form.md). That later presentation
change preserves this record's measured source identity and graph results.
The publication gate remains unchanged.
