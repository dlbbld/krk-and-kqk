# KQK half-board: fresh independent review packet

Prepared 2026-10-20 at Daniel's request, after committing and pushing the
completed method refinements to the active development branch.
Source document, production source and packet-builder commit:
`0e95267ccd2de8123fa6f9c0e6c6be798216103b`.
Runtime source identity: `cb118d80c3a47924`.
No AI review or independent measurement is claimed by this preparation.

## Frozen input

The source document is `docs/methods/kqk-half-board-method.md`, LF SHA-256
`a3558733b8086ba6dc9d2bfdef49f46db5d51dbc978b049f4717d6acba255d6d`.
The excerpt starts with Plan of play and stops before Explanations. It
includes The words, the finishing-square table and all How to play rules.
The instruction-only LF SHA-256 is
`cb19b37fdd5f0107dbe82a612ed31773e0a9101f476c49a752410c42ca60b93b`.

The [initial ZIP](evidence/kqk-half-independent-2026-10-20/01-initial.zip)
contains exactly `prompt.md` and `instructions.md`. Its raw SHA-256 is
`9e66634f80286167ea894647a5ccec593e0096ea023e42422f0d9789c2fae124`.
The [manifest](evidence/kqk-half-independent-2026-10-20/manifest.json)
records every input, template, builder and archive identity, the source
commit and the runtime digest. The [coordinator guide](evidence/kqk-half-independent-2026-10-20/README.md)
explains the delivery stages. Existing independent-review packets are unchanged.

## Delivery and isolation

Use separate fresh Gemini and Grok contexts and isolated workspaces outside
the repository. Initially give each only the ZIP's two files. No project
code, tests, prior reviews, results, explanations or example games belong in
the initial workspace. Do not reuse the previous method's conversation or
implementation. Prior project knowledge must be disclosed; an instruction
to forget is not evidence of a fresh context.

The prompt asks for a literal implementation returning every candidate of
the first applicable rule, rule labels and complete method memory. It asks
for at most three actual wording difficulties, distinguishing genuine
uncertainty from alternatives listed for completeness, and explicitly allows
the reviewer to say the text was clear. Player checks, memory, target arrival,
already occupied targets, ties and goals reached by Black's reply are covered.
Do not provide intended resolutions or the other reviewer's findings.

First retain `reading.md`, independent code, `access.md`, all inputs and the
conversation/tool trace when available. Freeze and hash them before giving
the [measurement prompt](evidence/kqk-half-independent-2026-10-20/02-measure.md).
That stage preserves the selector, explores every choice and reply, checks
draw histories and reports reproducible results, failures and harness controls.
Keep revisions as separate versions and freeze the measurement independently.

Only then supply the [comparison prompt](evidence/kqk-half-independent-2026-10-20/03-compare.md)
and [author source](evidence/kqk-half-independent-2026-10-20/03-author-source.zip).
The controller is `src/kqk/half.rs`, CLI `kqk_daniel --half`. The archive
contains exact Git blobs for Cargo build files and production source; it
contains no separate tests, review or measurement directories. Do not open
it during the initial independent derivation or measurement stages.

## Local copies and checks

Coordinator files are copied byte-for-byte to
`C:/temp/kqk-half-review-2026-10-20/`. A separate delivery directory,
`C:/temp/kqk-half-independent-2026-10-20/`, contains only the initial two
files. These are delivery copies; the repository retains the frozen evidence.

Reproduce the packet from its named source commit with:

```text
python -X utf8 -B tools/prepare_independent_review.py --method kqk-half --ref 0e95267ccd2de8123fa6f9c0e6c6be798216103b --date 2026-10-20 --output NEW_DIRECTORY
```

The exporter refuses to overwrite an existing directory. Its exact committed
builder and dependencies reproduced every exported file byte-for-byte. The
initial archive member list and bytes, extraction boundary, local copies and
all author-archive member hashes were checked. The existing six packet
isolation/reproducibility tests and documentation checks pass.

Reviewers' readings, implementations, access histories and measurements remain
pending. This preparation is development review work; it supplies neither
publication certification nor evidence about human learners.
