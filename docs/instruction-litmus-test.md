# Instruction-only first test

Use one fresh AI context per method to implement the written method and then
measure it. This first test asks whether the instructions are sufficient and
whether every choice they allow works. It is separate from the publication
gate's two independent reviews and actual human practice.

## Prepare the five packets

Run from the repository root, using a new output directory:

```text
python -X utf8 tools/make_instruction_litmus.py --output target/instruction-litmus-2026-10-18
```

The exporter takes an exact committed version, defaulting to HEAD. It refuses
uncommitted instruction changes and existing output directories. `--ref` can
select a retained older commit for a separate run. It produces one convenient
`five-method-litmus.zip`, a coordinator manifest and five pairs of files:

| Method | Initial packet | Later request |
| --- | --- | --- |
| KRK half-board | `krk-half/01-initial.zip` | `krk-half/02-measure.md` |
| KRK quarter-board | `krk-quarter/01-initial.zip` | `krk-quarter/02-measure.md` |
| KQK knight approach | `kqk-knight-approach/01-initial.zip` | `kqk-knight-approach/02-measure.md` |
| KQK half-board | `kqk-half/01-initial.zip` | `kqk-half/02-measure.md` |
| KQK quarter-board | `kqk-quarter/01-initial.zip` | `kqk-quarter/02-measure.md` |

The comparison stage must also save `comparison-states.jsonl` and
`comparison-summary.json`, so an equivalence verdict can be checked from
recorded per-state candidate sets rather than from the reviewer's prose.
Daniel approved this on 2026-10-24, during round two, after a reviewer
claimed complete equivalence from per-start line lengths alone. KRK
half-board's comparison stage ran before the change.

Review the methods in this order, which Daniel set on 2026-10-23 for every
round: KRK half-board, KRK quarter-board, KQK knight approach, KQK
half-board, KQK quarter-board. Do not change the method instructions
while a round is running.

Only give the chosen initial packet to the reviewer. It contains the
[implementation request](litmus/01-implement.md) and definitions plus playing
instructions, without project code, explanations, prior reviews or results.
The KRK half-board optional optimization is outside this first test. Tables
inside definitions are retained; explanatory tables are not extra inputs.
If definitions and instructions alone lack something essential, record that
finding instead of silently adding material.

Use a workspace outside the repository, restricted to the supplied inputs.
Do not use this development conversation as the independent reviewer. Save
the initial reading, implementation, access record, inputs and clarifications
as an immutable snapshot with hashes. Then send the
[measurement request](litmus/02-measure.md). Freeze its outputs too before
revealing the author's code or discussing intended resolutions.

## Wording findings are part of the result

The review must list every missing instruction, undefined term or lookup,
materially different reading and unsupported assumption, without limit, and
account for each rule's condition, candidates, ties, memory and continuation.
Separately, it identifies the few phrases that most affected implementation
confidence, as well as reporting whether the derived code mates. Only that
separate list is capped at three main points: quote the text, identify the
chosen interpretation and any material alternative, and explain the effect
on moves, checks or remembered state. Distinguish uncertainty actually
encountered from alternatives listed for completeness, and distinguish both
from an ordinary chess, coding or measurement error. An unchanged candidate
set can still conceal an added interpretation or player check worth
discussing.

Do not infer ease of reading from a passing run, or infer difficulty merely
from the number of alternatives listed. If the first-stage account does not
identify what was genuinely difficult, ask a short diagnostic follow-up after
both stages are frozen. Ask for concise explanations grounded in the original
artifacts; label retrospective impressions. Keep any wording proposal and
follow-up response separate from the frozen initial reading and source.

Do not teach the intended resolutions to a new independent reviewer. Existing
packets and their prompts remain historical inputs; updating the request for
future packets does not change what earlier reviewers were given.

## The small result set

Ask for the number of legal starts, the number that mate under every allowed
choice and reply, the overall maximum, the mean per-start longest line, and
failures with a concrete example. Report separately every position where a
rule marked as allowing exactly one move supplies none or several, and every
labelled instruction-gap result. Save one longest PGN with rule labels when
the test succeeds. Keep unresolved interpretations, the first stage's few
rule-labelled games and its usability predictions (player checks, memory,
likely mistakes, simpler wording). Do not ask for optimizations or repairs
in this run.

For each starting position, take the longest line over **all permitted White
choices and all legal Black replies**. Average those lengths with each start
weighted once. This gives a reproducible average worst-case cost. It is not
average game length under random or human play; that would require a choice
policy and a separate experiment.

If any branch fails, its start fails. If any start fails or required work is
incomplete, the all-start maximum and mean are undefined. Successful-cohort
figures must be labelled with their denominator. Report overlapping failure
categories separately. Draw checks include actual board-history repetition
and the fifty-move limit, starting with half-move clock zero.

The generated `comparison.md` starts with five pending rows. Fill it only
from independent reports, never from existing project measurements. Retain
lasting inputs, code, reports and transcripts under `decisions/evidence/`
with a dated record under `decisions/`, naming the model, access scope and
exact artifact hashes. No independent run is implied by generating a packet.
