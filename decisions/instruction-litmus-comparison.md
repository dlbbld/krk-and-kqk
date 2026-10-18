# Instruction-only first-test comparison

Updated 2026-10-18. Results below come from independently submitted reports,
with their exact frozen artifacts and coordinator checks retained in the
linked records. Pending entries must not be filled from author measurements.

| Method | Status | Legal starts | Always mate | Max White moves | Mean per-start longest | Findings/report |
| --- | --- | --- | --- | --- | --- | --- |
| KRK half-board | Grok and local Gemini literal reading; reproduced with coordinator draw checks | 175,168 | 175,168 | 47 | 3,850,576 / 175,168 = 21.982189 | [Grok](instruction-litmus-grok-local-krk-half.md), [Gemini](instruction-litmus-gemini-agy-krk-half.md) |
| KRK quarter-board | Pending | — | — | — | — | — |
| KQK cage-knight | Pending | — | — | — | — | — |
| KQK half-board | Pending | — | — | — | — | — |
| KQK quarter-board | Pending | — | — | — | — | — |

KRK half-board: model/provider self-reported as Grok 4.7 / xAI. First-stage
artifacts frozen in `1dfed8a`, measurement artifacts in `d073dd4`. The source
raw SHA-256 is
`0f22265a231f98a4bf81bfa320d15e921f8d97ff9014bf7e98de66c31874f0a7`.
Every permitted White choice and legal Black reply is included. Draw checks
cover both turns' board histories and the fifty-move limit from half-move
clock zero. Each start has weight one; the mean is of its longest permitted
mating line, not a random-play average.

The local Gemini Antigravity run reports Gemini 4 Argon (Medium), Google
DeepMind; this identity/access scope is self-reported. Its first-stage
artifacts are frozen in `330e202`, measurement artifacts in `6a8b6d5`, and
selector raw SHA-256 is
`95da72f8a3c725738c9e581d0db88df9f24eeb5b9cffb1c86dc7d8c99a94d263`.
The complete JSON was reproduced byte for byte. Its original actual-history
repetition function is a stub; separate coordinator graph/path checks fill
that verification gap. Do not attribute those extra checks to Gemini's
submitted harness.

Gemini also measured the following distinct readings. Every row mates from
175,168 of 175,168 starts, with maximum 47, and the coordinator reproduced
the results and supplied actual-history draw verification for each:

| Cage after White's move | B1 cage choice | Sum of per-start longest lines | Mean |
| --- | --- | ---: | ---: |
| Unattacked (Gemini default) | Each axis's own minimum | 3,856,968 | 22.018679 |
| Unattacked | Global minimum | 3,626,496 | 20.702959 |
| Cannot legally capture | Each axis's own minimum (current written reading) | 3,850,576 | 21.982189 |
| Cannot legally capture | Global minimum | 3,620,224 | 20.667154 |

The stricter capture predicate and global B1 minimum are experimental readings,
not adopted changes. Matching aggregate counts and bounds do not establish
complete move-set equivalence between implementations. The earlier Gemini
web submission remains a separate, unaccepted measurement. This table does
not establish human usability or complete the publication-readiness gate.
