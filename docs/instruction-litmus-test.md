# Instruction-only first test

Use one fresh AI context per method to implement the written method. This
first test asks whether the instructions are sufficient and whether every
choice they allow works. It is separate from the publication gate's two
independent reviews and actual human practice.

## Who writes what

The reviewer owns the interpretation of the playing instructions. The
coordinator owns the correctness of the machinery that tests that
interpretation.

The reviewer writes its reading and one selector in the
[form given to it](litmus/selector-interface.md): every permitted White move
with its rule number, its step, the one-move mark, the stated ending and what
is remembered after Black's reply. The reviewer writes no measuring and no
comparing program.

The coordinator runs two programs on the frozen selector:

- [review_checker.py](../tools/review_checker.py) follows every permitted
  move and every legal Black reply from every legal start. It knows ordinary
  chess and no rule of any method. It never supplies a missing move and never
  chooses between moves.
- [review_paired_compare.py](../tools/review_paired_compare.py) compares the
  selector with the author's exported graph on every paired state.

Their [controls](../tests/test_review_checker.py) are deliberately faulty toy
selectors: a winning move beside a drawing move, a third occurrence of a
board with different memories, memory that grows on every move, a lost piece
beside a gap, mate where a reply is required, one move with two
continuations, and for the comparison altered moves, rule numbers, steps,
stated endings and continuations, and a graph without starts. Codex audited
both programs on 2026-12-01; the
[audit](../decisions/shared-review-checker-audit-2026-12-01.md) and the
[corrections](../decisions/shared-review-checker-2026-12-01.md#audit-and-corrections)
are recorded. Claude Code [verified the A1–A4 repairs and identified B1](../decisions/quarter-review-preflight-audit-2026-12-01.md).
Claude Code [verified the B1 repair and identified B2](../decisions/selector-exception-repair-audit-2026-12-01.md),
a memory that cannot be hashed. Claude Code [verified the B2 repair](../decisions/selector-return-repair-audit-2026-12-01.md)
and found no remaining blocker for the live quarter-board run.
Use the blind summary in the generated pairing command. An incomplete blind
walk or exhausted pairing budget yields an inconclusive run. Preserve the
frozen artifacts and partial traces and stop before the stage-three assessment.
Run the controls and record both programs' hashes before a
round; use the same versions for every reviewer of the round. If a program
proves wrong, keep the reviewer's frozen selector, correct and verify the
program once, and run it again. Daniel adopted this division on 2026-12-01;
earlier reviews wrote their own measuring and comparing programs. The
[adoption record](../decisions/shared-review-checker-2026-12-01.md) holds the
pilot and the decisions.

Claude Code and Codex audit each other (Daniel, 2026-12-01): the assistant
that did not write or change a review program checks it before it is used in
a live run. Record the audited version by its hash.

## Stages

| Stage | The reviewer receives | The reviewer returns | Counts for the publication gate |
| --- | --- | --- | --- |
| 1 Reading | Request, definitions and playing instructions, form of the selector | Reading, selector, sample games, predictions about a player's work | Yes |
| 2 Blind result | The checker's result for its frozen selector | Assessment of every failure and audit finding | Yes |
| 3 Comparison | The paired comparison and the author's source | Explanation of every difference; the author's controller read against its reading | Yes |
| 4 Explanations and method book | The method document with its explanations, and the illustrated method book | Review of the explanations and of the book | No; optional |

Each stage is frozen before the next begins. The default packet ends at stage three.

### Stage four is optional

There is one review, the independent AI review (Daniel, 2026-12-01 and
2026-12-02). It checks the playing instructions; stages one to three do
that, and only they count for the
[publication gate](../publication-readiness.md). The check of the
explanations and the method book is valuable but optional, and it is run when
Daniel asks for it. In that case add `--with-companion` to the staged packet command.

The reviewer uses its frozen selector, so it implements and measures nothing
twice. With the [request](litmus/04-explanations-and-companion.md) it
receives the method document with its explanations and the method book with its diagrams and annotated games:
the sections that report measurements and implementation are removed, and
links to project records become plain words. No figure is hidden, because
this reviewer has its own measurement and has seen the author's program.

Never give a reviewer the explanations or the method book before stage three
is frozen. With them at hand a reviewer can fill a gap of the instructions
from an example, and the review no longer shows that the instructions stand
alone. A later session of the same reviewer may do stage four if it receives
the frozen artifacts of stages one to three and nothing else.

Findings about the explanations and the method book are feedback for those
documents. If the reviewer finds that they settle something the instructions
leave open, or state a rule the instructions lack, that is a finding about
the instructions and goes to Daniel. A method change needs his agreement, as
always.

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

Record the hashes of the checker and the comparison program before full
execution. Save per-start results and exact sums, original logs and resource
failures. Coordinator execution or metadata completion must be labelled as
such, separately from the reviewer's assessment.

## Running Grok reviews on the iMac

The scripts that give Grok each stage, run both programs on its frozen
selector, freeze the stages and close the run are in
[tools/review_coordinator](../tools/review_coordinator/README.md), with one
settings file per review. The supervision and isolation requirements above
apply to Grok as well.

## Prepare the three packets

Run from the repository root, using a new output directory:

```text
python -X utf8 tools/make_instruction_litmus.py --output target/instruction-litmus-2026-10-18
```

The exporter takes an exact committed version, defaulting to HEAD. It refuses
uncommitted instruction changes and existing output directories. `--ref` can
select a retained older commit for a separate run. It produces one convenient
`three-method-litmus.zip`, a coordinator manifest and three pairs of files:

| Method | Initial packet | Later request |
| --- | --- | --- |
| KRK half-board | `krk-half/01-initial.zip` | `krk-half/02-measure.md` |
| KRK quarter-board | `krk-quarter/01-initial.zip` | `krk-quarter/02-measure.md` |
| KQK knight follow | `kqk-knight-follow/01-initial.zip` | `kqk-knight-follow/02-measure.md` |

The comparison stage saves the result of the paired comparison, every
difference and one record per paired state (`--states`), so an equivalence
verdict can be checked from recorded per-state candidate sets rather than
from the reviewer's prose. Daniel approved this on 2026-10-24, during round
two, after a reviewer claimed complete equivalence from per-start line
lengths alone. The coordinator's comparison program now writes these files.

Review the methods in this order, which Daniel set on 2026-10-23 for every
round: KRK half-board, KRK quarter-board, KQK knight follow. Do not change
the method instructions while a round is running.

To review one method on its own, build its staged packet from a committed
version with
`python tools/prepare_independent_review.py --method kqk-knight-follow --date YYYY-MM-DD --output <new directory>`,
or use its pair from the three-method export.

Only give the chosen initial packet to the reviewer. It contains the
[implementation request](litmus/01-implement.md), the definitions plus
playing instructions and the [form of the selector](litmus/selector-interface.md),
without project code, explanations, prior reviews or results.
Tables
inside definitions are retained; explanatory tables are not extra inputs.
If definitions and instructions alone lack something essential, record that
finding instead of silently adding material.

Use a workspace outside the repository, restricted to the supplied inputs.
Do not use this development conversation as the independent reviewer. Save
the initial reading, selector, access record, inputs and clarifications
as an immutable snapshot with hashes. Run the checker on the frozen selector
outside the reviewer's workspace and freeze its result. Then give the
reviewer that result with the
[assessment request](litmus/02-measure.md). Freeze its assessment too before
running the comparison, revealing the author's code or discussing intended
resolutions. Freeze the comparison report before an optional stage four. The
packet's README lists the commands.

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

The checker reports the number of legal starts, the number that mate under
every allowed choice and reply, the overall maximum, the mean per-start
longest line, and failures with a concrete example. It reports separately
every position where a rule marked as allowing exactly one move supplies
several, every labelled instruction-gap result, and one longest line with
rule labels when the test succeeds. A one-move rule that supplies none is
visible only if the selector reports it as a gap or a note; the reviewer
states how its selector handles that case. Keep unresolved interpretations, the first stage's few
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

The generated `comparison.md` starts with three pending rows. Fill it only
from independent reports, never from existing project measurements. Retain
lasting inputs, code, reports and transcripts under `decisions/evidence/`
with a dated record under `decisions/`, naming the model, access scope and
exact artifact hashes. No independent run is implied by generating a packet.
