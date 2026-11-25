# Instruction-only first test

Use one fresh AI context per method to implement the written method and then
measure it. This first test asks whether the instructions are sufficient and
whether every choice they allow works. It is separate from the publication
gate's two independent reviews and actual human practice.

## Running Gemini reviews through the installed CLI

### Active supervision is required

Daniel's standing instruction, 2026-11-18: continuously push Gemini forward
until the requested review is finished. The coordinator must remain active
through independent derivation, exhaustive checks, final comparison and
assessment, and commit and push the completed review. Do not end the turn merely
because a background stage was launched; do not leave completed checkpoints
waiting for Daniel to request continuation.

Monitor status, tool progress, output files and process activity regularly.
Advance each completed stage promptly after its required validation and freeze.
When progress appears stalled, inspect the outstanding tool or computation;
do not mistake a live process alone for useful progress. For a genuine hang,
retain partial outputs and original logs, interrupt only the stalled operation
as needed, and nudge or resume the same isolated context with a focused request
to save progress and finish the next concrete deliverable. Record retries,
interruptions and any model change. Do not repeatedly restart productive work.
If an external blocker prevents continuation, state it explicitly rather than
leaving an unattended run presented as active coordination.

This supervision requirement preserves all isolation, immutable-stage,
measurement-quality and method-adoption requirements below. It does not permit
invented results, premature completion claims or exposing author material early.

### CLI, models and isolation

Use the installed **Antigravity CLI (`agy.exe`)** for Gemini, rather than assuming
a command named `gemini`. Check its version, `models` inventory and supported
effort flags before starting. Daniel's preference, updated on 2026-10-26, is
Argon High first, with **Flash High as the approved fallback when Argon's quota
is exhausted**. This supersedes his earlier instruction against Flash fallback.
Use high effort explicitly. Resolve the actual model ID from the installed
inventory; do not invent an alias or silently choose a different version when
Daniel names one the inventory does not contain. Record the requested name,
resolved ID, effort, provider status and any model switch.
On 2026-10-26 Daniel confirmed the listed fallback
`gemini-3.8-flash-high` (Gemini 3.8 Flash High) after his requested name "F4"
was absent from both installed inventories. Recheck availability in later rounds.

Preserve the same isolated method workspace and its frozen artifacts when
continuing on the approved fallback. Freeze completed work before switching,
keep separate method contexts, and retain the new prompt and access record.
Describe the result as a review with a model change, not two independent
reviews or a fresh first reading. A switch does not reopen the author-code
boundary: measurement and its assessment still precede code comparison.
Do not restart completed methods or expose other reviewers' material.

On Windows, preserve security settings. If the CLI's terminal sandbox is
unavailable, use a restricted WSL workspace with only the method's supplied
inputs and ordinary chess mechanics. Keep author source, other reviews and
host directories outside the boundary. Record the actual restrictions;
filesystem isolation alone is not network isolation. Keep credentials and
private reasoning out of retained evidence. The staged independent packet
builder is [prepare_independent_review.py](../tools/prepare_independent_review.py).

Freeze generic harness source in Git before full execution. Save incremental
per-start results and exact sums, original logs and resource failures. Controls
must exercise failed choices, repetition on both turns, and audit flags below
cached ancestors. A cached subtree must preserve every required audit event.
Bound reusable caches if needed; verify eviction leaves outcomes and flags
unchanged. Coordinator execution or metadata completion must be labelled as
such, separately from the reviewer's assessment.

## Prepare the six packets

Run from the repository root, using a new output directory:

```text
python -X utf8 tools/make_instruction_litmus.py --output target/instruction-litmus-2026-10-18
```

The exporter takes an exact committed version, defaulting to HEAD. It refuses
uncommitted instruction changes and existing output directories. `--ref` can
select a retained older commit for a separate run. It produces one convenient
`six-method-litmus.zip`, a coordinator manifest and six pairs of files:

| Method | Initial packet | Later request |
| --- | --- | --- |
| KRK half-board | `krk-half/01-initial.zip` | `krk-half/02-measure.md` |
| KRK quarter-board | `krk-quarter/01-initial.zip` | `krk-quarter/02-measure.md` |
| KQK knight follow | `kqk-knight-follow/01-initial.zip` | `kqk-knight-follow/02-measure.md` |
| KQK half-board | `kqk-half/01-initial.zip` | `kqk-half/02-measure.md` |
| KQK quarter-board | `kqk-quarter/01-initial.zip` | `kqk-quarter/02-measure.md` |
| KQK knight push (development) | `kqk-knight-push/01-initial.zip` | `kqk-knight-push/02-measure.md` |

The comparison stage must also save `comparison-states.jsonl` and
`comparison-summary.json`, so an equivalence verdict can be checked from
recorded per-state candidate sets rather than from the reviewer's prose.
Daniel approved this on 2026-10-24, during round two, after a reviewer
claimed complete equivalence from per-start line lengths alone. KRK
half-board's comparison stage ran before the change.

Review the methods in this order, which Daniel set on 2026-10-23 for every
round: KRK half-board, KRK quarter-board, KQK knight follow, KQK
half-board, KQK quarter-board. Do not change the method instructions
while a round is running.

Knight Push is a development method outside that ordered round. Review it
on its own, as a standalone review that adds nothing to the round's method
list or order. Build its staged packet from a committed version with
`python tools/prepare_independent_review.py --method kqk-knight-push --date YYYY-MM-DD --output <new directory>`,
or use its pair from the six-method export.

Only give the chosen initial packet to the reviewer. It contains the
[implementation request](litmus/01-implement.md) and definitions plus playing
instructions, without project code, explanations, prior reviews or results.
Tables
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

The generated `comparison.md` starts with six pending rows. Fill it only
from independent reports, never from existing project measurements. Retain
lasting inputs, code, reports and transcripts under `decisions/evidence/`
with a dated record under `decisions/`, naming the model, access scope and
exact artifact hashes. No independent run is implied by generating a packet.
