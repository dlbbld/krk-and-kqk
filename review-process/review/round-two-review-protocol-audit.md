# Round-two review protocol audit

Reviewed commit: `6c3ff25dbd5e21aefdda606079de8ba13289af91`.
Runtime source identity: `3dff09a0c66ff190` (unchanged since `d27da27`).
Reviewer: Claude Code (Opus 5.5). Date: 2026-10-23. Branch: `further-ai-review`.

This answers the Claude Code check requested in the round-two packet
assessment. It audits the review procedure, not the methods. It may see the
project and is not one of the isolated readings. No template, builder or
method text was changed; every item below is a recommendation for Daniel.

## Verdict

The procedure is sound in structure: three frozen stages, identical
two-file initial packets, committed-source manifests, and DEEP RED findings
outside any cap. I built all five packets from the reviewed commit. Each
initial ZIP holds only `prompt.md` and `instructions.md`, and every excerpt
is self-contained (no reference to the cut explanations or examples).

It is **not yet ready to send**. Two prompt defects can make a compliant
reviewer miss what this round must test (R1, R2), the templates do not ask
all three questions the publication gate requires (R5), and round one's
isolation was weaker in practice than the policy requires (R8). I agree
with all four Codex recommendations (P1–P4), with the refinements in R3,
R4, R6 and R7.

## Findings

### R1 — The prompt restates rule selection differently from the methods

`01-implement.md` line 21: "Return every candidate allowed by the first
applicable rule". All five methods instead say: "check the rules in order
and use the first one that supplies a candidate."

The difference matters for rules without an "If" clause. KQK half-board
FR1 reads "Move the queen to an unattacked square to tighten the rank cage
as far as possible", with no condition. A reviewer following the prompt can
treat FR1 as always applicable, find no such square, and report a missing
move. The method sends the player on to FR2. The prompt thus supplies its own
selection rule and could create a false gap or hide a real one.

**Proposed change:** "Return every candidate the instructions allow at that
point, selecting rules exactly as the instructions describe." Do not
paraphrase the method's selection convention in the prompt.

### R2 — The one-move markers are never tested

All five packets contain "(*) When this instruction applies, it allows
exactly one move. This describes positions reached by following the method
and adds no check for the player." There are between 5 and 15 starred rules per
method. The markers were adopted on 2026-10-21; the templates last changed
on 2026-10-22, and neither mentions them.

Failure scenario: a reviewer trusts the marker and returns only the first
move of a starred rule whose text contains "or". If a reached position
actually allows two moves, stage two never explores the second. The
results show neither a failure nor a claim violation. The marker is a
factual claim about reached positions, and the round should test it.

**Proposed change:** stage one implements starred rules from their text
alone and returns every move the text allows. Stage two reports, as a
separate category with FEN, memory and rule, every reached position where
a starred rule supplies zero or several moves. Like DEEP RED, this does not
change chess success, but the instructions cannot be called confirmed while
any instance remains.

### R3 — Cap only optional readability points (Codex P1, agreed)

Line 60: "Identify at most three wording points". Line 50 exempts only red
findings. A reviewer with five genuine gaps can comply by reporting three.
Exempt every missing instruction, undefined term or lookup, materially
different reading and unsupported assumption; keep the three-point list only
for the points that most affected confidence.

### R4 — Require an auditable interpretation account (Codex P2, agreed)

In addition: require the code to raise a labelled instruction-gap error
instead of falling through to a default (an `else`, a nearest row, or the
first legal move), and to list every default or fallback branch it contains.
This makes "silently choose a missing table row" or "invent a fallback"
visible in the source, not only in the reviewer's prose.

### R5 — The templates do not ask all three gate questions

`publication-readiness.md` requires each reviewer to address:

- **Understanding**, including "identify undefined terms and distinguish
  unique moves from permitted choices";
- **Independent play**: "play full games … Record actual positions, selected
  moves and rule reasons";
- **Human usability**: "plausible mistakes. Suggest simpler equivalent
  wording or rules, and state which claims are predictions".

`01-implement.md` asks for checks, calculations and memory, and for
rule-labelled code. It does not ask for undefined terms, recorded games,
plausible mistakes, concentration, simpler equivalent wording, or the
prediction/observation distinction. No later stage asks for them either.
Two reviewers could complete every stage and the round would still leave
the gate's third question unanswered.

**Proposed change:** stage one adds `games.md` (three to five hand-picked
games with FEN, rule and memory per White move, chosen for phase changes,
corners, ties and long defence) and `usability.md` (per phase: checks,
memory, likely mistakes, simpler equivalent wording, each marked as a
prediction). Keep `usability.md` separate from `reading.md` so wording
proposals stay apart from the interpretation.

### R6 — Bound stage-one work (Codex P3, agreed)

Codex's proposal conflicts with line 77: "Do not report success from
inspection alone." Resolve both together: stage one runs the small games of
R5 and local checks, makes no full-domain claim, and leaves the census to
stage two. Round one's Grok KRK half-board run did the full 175,168-position
census inside stage one. Save artifacts before any long computation.

### R7 — Comparison completeness (Codex P4, agreed)

Round one shows why: Gemini's own KQK comparison "covered roots and a
10,000-edge sample" (TASKS.md). State that complete equivalence needs every
reachable paired state, candidate set, reply and successor memory, and that
anything less keeps its stated scope.

### R8 — Coordinator isolation must be physical, not only requested

Both round-one KRK half-board access records list the inputs at
`…\work\repo\target\instruction-litmus-2026-10-18\…`, inside the author's
repository checkout. The reviewers report opening nothing else, but the
policy's requirement was not met: "Use a separate workspace containing only
the supplied material rather than giving the reviewer the whole repository
and merely asking it not to look." The Grok KQK half-board intake also
records unknown prior-session history and same-session compaction.

**Proposed additions to the packet README:**

1. Copy the two files into a new, empty folder outside every repository and
   away from round-one workspaces such as `C:/temp/agy` and `C:/temp/grok`.
   Start each CLI from that folder in a new session, one per method and
   reviewer.
2. Before launch, inspect the CLI's persistent memory and record what is
   there. Clear or disable anything about this project. This covers
   AGY/Gemini memory and knowledge items and Grok's memory or session store.
3. Disable web search and fetch tools where the CLI allows it. The project is
   public on GitHub, and searching for the method name would find it.
4. Prefer one non-interactive prompt per stage. Answer any clarification
   request with one fixed, recorded sentence: "No clarification is
   available; record the uncertainty as a finding."
5. Stage two may start a new session that reads only its own frozen
   stage-one files plus `02-measure.md`. Record which was done.
6. Keep the CLI's own transcript or tool log where it provides one.

### R9 — Practical status

Neither `agy`, `grok` nor `gemini` is installed on this Mac, so Claude Code
cannot launch the round here yet. Round one ran on Windows. Signing in to
either CLI is Daniel's step.

## Recommended order

1. Daniel decides on R1–R8 (and P1–P4).
2. Adopted template and README changes are committed; packets are then built
   from that commit, because the builder reads templates from the commit.
3. Launch two reviewers × five methods, staged and frozen as above.

## Applied

Later on 2026-10-23 Daniel asked for R1–R8 and Codex's P1–P4 to be applied.
They are now in `docs/litmus/01-implement.md`, `docs/litmus/02-measure.md`,
the comparison prompt and coordinator README written by
`tools/prepare_independent_review.py`, and `docs/instruction-litmus-test.md`.
R9 (installing and signing in to the CLIs) remains Daniel's step.
