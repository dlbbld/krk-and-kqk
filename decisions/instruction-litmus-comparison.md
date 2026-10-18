# Instruction-only first-test comparison

Updated 2026-10-18. Results below come from independently submitted reports,
with their exact frozen artifacts and coordinator checks retained in the
linked records. Pending entries must not be filled from author measurements.

| Method | Status | Legal starts | Always mate | Max White moves | Mean per-start longest | Findings/report |
| --- | --- | --- | --- | --- | --- | --- |
| KRK half-board | Grok local, complete; coordinator reproduced | 175,168 | 175,168 | 47 | 3,850,576 / 175,168 = 21.982189 | [Frozen reading, report and reproduction](instruction-litmus-grok-local-krk-half.md) |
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

The separate Gemini submissions do not yet supply an accepted completed
measurement. This table does not establish human usability or complete the
publication-readiness gate.
