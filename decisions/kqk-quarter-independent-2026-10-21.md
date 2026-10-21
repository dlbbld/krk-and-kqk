# KQK quarter-board: fresh independent review packet

Prepared 2026-10-21 at Daniel's request for the last method's initial
independent Gemini and Grok review. This prepares inputs; no reviewer was
launched and no new review or measurement is claimed.

## Candidate and exact input

Source and packet-builder commit: `a4d9267e114422410dbb41ad06fbcc210dde0ed3`.
Runtime source identity: `cb118d80c3a47924`.
Source document: `docs/methods/kqk-quarter-board-method.md`.
Source document LF SHA-256:
`941b46421679022c8013cd87c9259c777066ad46afe125d636d73ddf4ec55f2f`.

The excerpt is the exact committed Plan of play, The words and How to play,
ending before Explanation. It includes the finishing-square table, all six
phases and all 17 rules: Z1-Z4, B1-B3, A1, R1-R4, L1-L3 and M1-M2.
Explanatory material, example games, source code, tests, previous reviews
and known measurements are not included in the initial inputs.

[01-initial.zip](evidence/kqk-quarter-independent-2026-10-21/01-initial.zip)
contains exactly `prompt.md` and `instructions.md`. Its raw SHA-256 is
`ef0311e40f15038ec11677be0e7c15a61d851fc05b3fcfec03facfbe7534b1dc`.
Instruction input LF SHA-256:
`9eb42a8f5ca5fc38dbdb97c0acaa96969e827378086632f8d83cc7405797c52a`.
Initial prompt LF SHA-256:
`b816000008f675c9f5b50b014230de885b3db52edfde538c89df2d4da3b84d32`.

The [manifest](evidence/kqk-quarter-independent-2026-10-21/manifest.json)
records source identity, boundaries, builder/templates, initial-input hashes
and every later source-archive member. The
[coordinator guide](evidence/kqk-quarter-independent-2026-10-21/README.md)
records staged delivery and retention. Earlier review packets and all method
instructions remain unchanged.

## Delivery and reviewer workspaces

Local coordinator directory: `C:/temp/kqk-quarter-review-2026-10-21`.
Two new reviewer directories were prepared:

- Gemini: `C:/temp/agy-kqk-quarter-board`.
- Grok: `C:/temp/grok-kqk-quarter-board`.

Each contains only the same two initial files. Start a fresh reviewer context
in each directory; do not continue a previous method's conversation. The
prompt requires zero prior project knowledge, disclosure of remembered or
automatically loaded context, and no retrieval of author or previous-review
material. Workspaces and access instructions are not a claim of filesystem
sandboxing or certified freshness. Record actual access and preserve available
conversation/tool traces with the outputs.

The initial task asks for all candidates of the first applicable rule, labels,
state and literal implementation without added safeguards. It asks about
arrival, already-on-target cases, ties, goals reached by Black's reply,
player checks/calculations/memory and at most three genuine wording issues.
Do not force a criticism where the wording was clear. Initial deliverables
are `reading.md`, independent code with a run command, and `access.md`.

After separately retaining and hashing each initial response, give that
reviewer [02-measure.md](evidence/kqk-quarter-independent-2026-10-21/02-measure.md).
It requires the frozen selector, independent legal-start derivation, every
White choice and Black reply, actual board-history repetition on both turns,
fifty-move checks, harness controls, exact per-start longest-line statistics,
original logs, code identities and a stage-two access addendum. Missing moves,
failing branches or incomplete checks must be reported; they are not permission
to repair the selector silently. Keep the reviewers' findings separate.

Only after freezing that reviewer's measurement supply
[03-compare.md](evidence/kqk-quarter-independent-2026-10-21/03-compare.md) and
[03-author-source.zip](evidence/kqk-quarter-independent-2026-10-21/03-author-source.zip).
The later controller is `src/kqk/quarter.rs`, CLI `kqk_daniel --quarter`.
The archive holds the exact committed crate/build sources. Its raw SHA-256 is
`d4c39a10b35a304c319578b2be680007a0a5c4b6db91d0938823f0a25341d1e4`.
Compare corresponding states with each program's own memory, all candidates,
replies, priorities, continuations, targets and delegated mating tasks. Keep
original findings and inputs unchanged. Use approved WSL validation if Windows
executable trust blocks native testing; never change security settings.

## Preparation checks and status

The existing committed `tools/prepare_independent_review.py` built this packet.
A second in-memory build reproduced every output byte. The initial ZIP has
exactly the two expected members; the excerpt equals its committed contiguous
range, contains all six phases and 17 rules, and excludes Explanation and
unrendered template placeholders. Both reviewer folders have only those exact
initial bytes. The first receiver verification draft mistakenly expected 22
rules; its count assertion was corrected to the 17 present in the source,
without any change to the exported instructions or packet builder.

Gemini: initial reading pending. Grok: initial reading pending. Measurements
and later comparisons are pending. A prepared packet or a future machine
success does not establish human usability or publication readiness.
