# Project instructions for AI assistants

**This file holds every instruction for this project, for Codex and Claude Code
alike.** `CLAUDE.md` only imports this file. Add or change rules here and nowhere
else. A rule that exists only in one assistant's memory or in a second
instruction file is not a project rule. Keep this file under 32 KiB: Codex
silently truncates project instructions beyond that size.

**First read [PROJECT_DNA.md](PROJECT_DNA.md) in full.** It summarises Daniel's
standing decisions about the methods, their presentation and publication. The
dated decisions themselves are in the
[project decision log](decisions/development/project-decisions.md); consult
the entries for the area you work in.

@PROJECT_DNA.md

## Working with Daniel

Work step by step with Daniel unless he has explicitly started an autonomous
run (next section).

- Do what was asked, and nothing more. A question gets an answer and no action.
  Feedback or a correction gets a reply, not a change in the repository.
- Before any work, restate the task and its deliverable in one sentence. If that
  is not what Daniel asked, ask.
- If an instruction is open or ambiguous, ask before acting. Do not pick an
  interpretation and run with it. Before building one of Daniel's spoken rule
  ideas, state the exact reading in one line and ask when anything is ambiguous.
- Do not choose goals, change a definition or reimplement something the project
  already has unless Daniel asks for it.
- Small, clearly labelled experiments need no prior agreement, also when they
  optimise, as long as they leave the adopted method, its definitions and the
  project's goals unchanged; see
  [Take initiative](#take-initiative-get-agreement-before-adopting-additional-method-changes).
- Make only the changes Daniel requested. Applying a change to other methods for
  consistency, rewording a phrase while editing, adding definitions or copying
  shared text must be proposed first. An approved list of corrections is exactly
  that list. Name further alignment findings and wait for his word. In the
  closing message, name every change made.
- Install a tool the work needs directly (Homebrew, pip into the project
  `.venv`, cargo, npm) and say what was installed. This does not cover account
  sign-ins or anything needing Daniel's password.
- "Stop", "don't continue" or "don't schedule" for a reviewer, method or run
  means stop every process for it at once, then confirm what was stopped. Never
  start, resume or complete a stopped reviewer or method unless Daniel names it.
  When an instruction could mean "now" or "after it finishes", ask before
  spending his quota.
- Daniel's personal remarks in chat are context only. Never put them into any
  committed or published file. When recording something he dictated, record the
  substance and leave personal asides out.
- Do not link to changed files or send them as file cards in chat; name them in
  plain text (Daniel, 2026-10-27, until he says otherwise).

### Chess positions and examples in chat

- Give every position as FEN, unprompted, never only as prose such as "king a1,
  queen b1". When there are moves, give them as PGN.
- Generate the FEN with the project's tools, never type it by hand. Put the bare
  FEN alone in its own code block, without a "FEN:" label, so it pastes straight
  into a board or engine.
- Say whether an example is rank play or file play.

## Autonomous runs (only when Daniel starts one)

The rules of this section apply **only to an autonomous run**: one Daniel has
explicitly started, for example with "run autonomously" or "go on for a few hours".
In such a run, keep going without asking, and confirm your own course:

- before each new direction, restate the run's goal and check that the step
  serves it;
- do not change the goal itself, for example from writing a method down to
  optimising it; record such a change as an open question for Daniel instead;
- reuse the project's existing definitions and tools;
- state with every figure whose rules it measures.

**Keep working until Daniel says stop**, or until the run's goal is reached.

- Never end a turn with "want me to run that?" or "say go and I'll...". Run it.
- A failed hypothesis is not a stopping point. Record it, form the next
  hypothesis from what it taught, and continue immediately. A solved problem is
  not a stopping point either: if an improvement is found, keep working on it.
- If a direction is genuinely ambiguous, choose the most promising option, state
  the choice in one line and proceed. Daniel redirects later.
- Use background tasks for long runs and chain the next experiment immediately.

**Reporting is not stopping.** Report findings as a side effect of working, never
as a substitute for it. A finished milestone, a clean commit or a written report
is no reason to hand back. Writing "next up is X" means start X now. Stop only
when Daniel says so or there is genuinely no way forward: a hard external blocker
(a permission or paid resource only Daniel can give) or a change of the
project's direction.

The rules on method changes, publishing, releases and `main` still apply in an
autonomous run. Record a decision that is Daniel's as an open question and
continue with other work.

## One definition for one thing

- Every concept has exactly one definition, in one appropriate place. Every other
  document refers to that definition instead of restating it. The shared terms of
  the methods are defined in the [glossary](docs/glossary.md), the master copy.
  The one exception: each method document also carries its own complete
  definitions, so its review packet stays self-contained; the glossary gate
  checks those copies against the master.
- A method defines only the words its rules use, so it stays lean for the human
  reader. It takes each shared term from the glossary; the glossary is not a
  block to copy into every method.
- Terms are added or renamed only by Daniel. When a new term is needed,
  suggestions are welcome, but Daniel must approve the term before it is used.
  A term holds throughout the branch, has one definition and is unambiguous.
- Before writing a definition, a test or a tool, search the repository for the
  existing one and reuse it. If it seems to need changing, ask Daniel first. Never
  redefine silently in a new document. If several definitions of one concept are
  found, stop and report it as a defect.
- Methods are separate and independent. No method uses code of another method;
  only genuinely independent code (the rules of chess, the shared checker,
  definitions kept in one place) is shared.
- A general check, proof step, test or table row that one method has, all
  methods get, unless it is specific to one method's geometry. Otherwise say
  plainly which method lacks it and why. In a review, flag a lone "no" or a
  missing counterpart even when the statement is true.
- State with every figure whose rules and configuration it measures: a method as
  written, a draft, an experiment or exact computer play. A figure measured in
  another configuration is stale; re-derive it before quoting it. Never present a
  measurement of one's own rules as a property of a named method.
  Withdraw a counterfactual figure that has no control, or make it measurable.
  Where possible, measure a fact and its counterfactual in one run, so both come
  from the same build. Cross-check totals: rows that do not add up to the stated
  population reveal an error.

## Take initiative; get agreement before adopting additional method changes

Daniel authors every method rule. Flag a gap in a method; never fill it in.
A gap is any choice Daniel did not state: a tie-break, which of several working
squares to prefer, a case he did not mention. Show it to him as an open decision
in the same turn, not only in a closing list of open points, with example
positions where the choice matters, generated by the project's tools. This holds
even when the choice looks obvious or the exhaustive check shows it does not
affect completeness: the bar is authorship, not completeness. When revisiting a
method's code, check every existing branch this way, not only new ones; an
unstated default in the program is otherwise carried forward through later
rewrites.

Daniel clarified this on 2026-10-15 for both Codex and Claude Code: carry out
method changes he explicitly requests with ordinary progress updates. Those
requested changes do not need a loud method-change warning.

Daniel also explicitly encourages initiative: freely identify improvements,
make recommendations and check them within the task's scope. No prior agreement
is needed to investigate or test an isolated experimental variant. Clearly
distinguish experiments and recommendations from the adopted method.

If checking his proposal reveals unresolved cases or a need for an additional
playing instruction, prominently say **"Method correction proposed!"**.
Explain the failure with a concrete example, the proposed correction and the
rules it would affect. Explicitly and prominently ask whether he agrees to
adopt it, so the decision cannot be missed, then wait for his explicit agreement
before changing the adopted instructions or production controller. A request to implement or check a proposal is
not permission to repair the proposal. Announcing a correction is not approval.
Continue independent, already authorized work where possible.

This applies to added steps, exclusions, priorities, entry/exit conditions and
continuations, including safeguards hidden in code or checkers. Do not adopt
an unrequested method correction to be helpful, or disclose it only afterwards.
Fixing code to match already approved written instructions is ordinary
implementation work; changing those playing instructions requires approval.

After Daniel adopts a change to an article method, follow the
[checklist after an adopted method change](decisions/development/method-change-checklist.md).

KQK Knight Follow is frozen: do not propose, measure or implement changes to its
instructions, wording included, unless Daniel names them himself.

## Meaning of "publish" in chat

Daniel defined this on 2026-10-14: in project chats, **"publish" means commit
the completed, in-scope changes and push them to the active development branch**.
Carry out both steps without asking for another confirmation. A release,
archival deposit, manuscript submission or readiness announcement requires an
explicit request for that action and follows the applicable policy below.

Push every commit in the same turn, without asking (Daniel, 2026-10-26): fetch
first, rebase only your own unpushed commits, push, and say in one line what was
pushed. The other assistant works from the pushed branch.

## Release scope

Tag `1.0.0` identifies the scientific paper and its method books. Follow
[RELEASING.md](RELEASING.md#release-scope) for ordinary software and
research releases. Preserve unchanged editions at their original version.
A repository version change alone does not reopen the publication gate.
Software and research releases that retain the published `1.0.0` editions, and
clearly labelled development releases, follow [RELEASING.md](RELEASING.md#release-scope)
without the gate.

## Publication gate

The status is **RELEASE 1.0.0 READY FOR PUBLICATION**: Daniel's readiness decision of 2026-12-08
covers candidate `4bb074e3` only, and later versions are not certified. Before preparing or carrying
out a release presented as ready, public manuscript submission, archival deposit
or publication-readiness announcement, read:

- [Publication readiness](publication-readiness.md), including the evidence
  required from at least two other independent AIs and technical verification;
- [Release procedure](RELEASING.md);
- [Authorship and publication plan](docs/authorship-and-publication.md).

On 2026-10-29 Daniel removed practical tests by chess players and mandatory
human practice as publication requirements. His final 2026-11-18 framing is:

Present the three article methods as explicit, step-by-step mating procedures
intended for human play, with computational verification of their mating
guarantees over the stated domain. Player-usability studies are outside the
publication scope, not an unfinished requirement. Do not require routine
"practical usability untested" disclaimers or substitute compulsory statements
about author testing or the absence of broader testing. Mention practical
experience only where relevant, describing what was actually done. Reader
feedback is welcome and may inform future revisions. Review concrete readability,
ambiguity, calculations, memory and other player obligations; support claims
with the appropriate evidence.

Keep both qualifying independent AI reviews, the other gate requirements and the
exact-candidate decision; this framing does not itself certify publication readiness.

Check the gate against the exact methods and documents being published. Existing
code audits, an old release, a passing test suite or a generic request to publish
do not fill missing review evidence. If a requirement is unmet, explain the gap
and continue useful preparation without publishing. Daniel can explicitly revise
this policy; record such a decision rather than silently bypassing it.

Both independent AI reviews must first assess and derive the method from the
written instructions without access to project code, tests, prior reviews or
measurement results. Follow the isolated-input and frozen-artifact procedure in
[Publication readiness](publication-readiness.md), including an explicit audit
of player burden and boundary wording. Reveal project code only for the later
comparison. A claim of independent derivation alone does not satisfy this gate.

The initial AI review round is diagnostic, not final confirmation. Review the
revised instructions in a further round. After replacement results are received
and recorded, Daniel permits removing superseded first-round results rather
than keeping a historical collection. Preserve information still needed for
the current candidate and update affected references. On 2026-12-04 he had the
rounds older than the immediately preceding one removed. See the iterative-review policy in the
[project decision log](decisions/development/project-decisions.md) and
[Publication readiness](publication-readiness.md).

Development branches, development pull requests, reviews and draft documents may
continue. Label unfinished method material as development work. This gate does
not require deleting or rewriting existing public releases.

Since 2026-10-14 Daniel permits clearly labelled **development releases**: a
version tag and GitHub release, not yet cleared for scientific publication.
Describe the methods and the scope of their computational verification. Prepare
one only when Daniel asks for it. They follow [RELEASING.md](RELEASING.md) and need its
technical verification, not the readiness evidence. They must not create an
archival deposit, and they do not pass the gate. The
[project decision log](decisions/development/project-decisions.md) records the
decision and what follows from it.

Preserve the distinction between the written playing instructions, their example
implementation, experimental alternatives and evidence about human usability.
Do not claim that a rule is unique, simpler or safe without checking its scope.

## Permanent release branch, pushed tags and published releases

`main` is the branch every release is cut from and the GitHub default branch
([release procedure](RELEASING.md)). In `RELEASING.md`, "release branch" means the
development branch prepared for a release; this section is about `main`.

- Never delete `main`, locally or on GitHub, never force-push to it, and never
  change the GitHub default branch away from it. This holds even when every
  commit on `main` is contained in another branch. A request to clean up, or to
  keep only the active development branches, does not include `main`.
- Never disable, weaken, remove or otherwise change branch protection or repository
  rulesets without Daniel's explicit, separate authorization naming the repository and
  intended change. A rejected push never authorizes changing these protections. Use
  the normal development branch and pull request workflow.
  All changes to `main`, including post-release Zenodo records, go through a PR.
- Every version tag is permanent from its first push, even in draft. Never move,
  delete, recreate or reuse it. Follow the [release checklist](RELEASING.md#publish)
  for corrections. Never edit or delete a published GitHub release or its files.
- A branch or default-branch exception needs Daniel's explicit, separate
  authorization naming this repository and the operation. A general "clean up", an approval given for
  another repository, or a yes to a question that bundles several steps does
  not count. Ask about such a step on its own, never as the default answer.
- Before proposing to delete any branch, list every branch with its full commit
  ID and what it is for. `main` is never on that list.
- If `main`, the default branch or a version tag is found missing or changed,
  stop, change nothing and report it. The restore point is the commit that
  GitHub's branch activity log records before the deletion, never a local
  branch, which may be stale.

Reason: on 17 December 2026 an assistant deleted this branch during a clean-up
and switched the default branch; it was restored on 18 December 2026 at the
exact commit.

## Writing the paper and the method books

[PROJECT_DNA.md](PROJECT_DNA.md#primary-editorial-objective) gives the editorial
objective. In addition:

- Word claims so that they are true, modest and still strong. Describe the
  independent AI reviews as a cross-check: who implemented the methods from the
  text, that the selector was fixed before comparison, who ran the comparison
  and what agreed. Do not present them as a formal protocol or a list of stages.
- In the paper's procedure sections, state what a rule or manoeuvre achieves in
  the instructions' own vocabulary. Do not restate its mechanics, and never
  introduce words the instructions do not use.
- Do not assume that the paper's reader knows chess. Explain each board marking
  and chess notion in one plain sentence, in the paper's own terms (attacked,
  guarded, in check). Check the page flow after any addition.
- The method books are for anyone who wants to learn the methods, mainly
  beginners. This is an aim of the books, not a claim of the paper.
- The annotated games with diagrams and rule numbers are the **method examples**;
  the HTML book (with its PDF at release) is the **method book**. Use only these
  two names. When someone says "companion", ask which is meant.

## Where things live

| folder | holds | lifetime |
| --- | --- | --- |
| `docs/methods/` | the instruction documents and their example games | permanent |
| `docs/` | the implementation guide and the publication plan | permanent |
| `decisions/` | adoption and research records, with their evidence under `decisions/evidence/` | permanent |
| `tools/checks/` | the checkers those records tell you to run | permanent |
| `review-process/` | the current review and the current reply | throwaway |

Several assistant sessions share one checkout. Keep it on the active development
branch and never switch its branch; use `git worktree add` for a side branch.
Stage named paths, never `git add -A`.

When Daniel announces a series of small changes, run the quick checks (document
gates, pytest, any check that reads the edited rule) after each one and the full
`tools/live_checks.py` once, when he says the series is complete. For a small
document change, run only the checks that read the changed files.

## The review exchange

Only one kind of independent AI review exists, called the **independent AI
review**; do not call it high-level or low-level. Start it only when Daniel asks.
Once a review runs, start each next stage, and then the next method in the fixed
order, without asking. Still ask before a method correction, a change to the
review templates or a reviewer that keeps failing. Include the optional fourth
stage on explanations and method book only when Daniel asks, and say before a
launch whether it is included.

When launching Codex as a reviewer, name the model Daniel chose explicitly
(currently `gpt-6.2-sol` at effort high) and check the model recorded after
launch. Never use a GPT Astra model, not even as a fallback; if the chosen model
is unavailable, ask Daniel.

In a paper review, the fresh reader only reads and asks concrete questions; the
coordinator checks them against the existing evidence. Do not let it implement the
procedures or run over the starting domain without Daniel's agreement.

For Gemini independent reviews, actively supervise and keep Gemini progressing
through all requested stages until the review is completed, committed and
pushed. Do not end at a launched background stage or wait for Daniel to ask
for the next checkpoint. Investigate stalls, preserve partial artifacts/logs,
and nudge or resume the isolated context when needed. Keep all isolation and
verification gates. See [the review procedure](docs/instruction-litmus-test.md)
and the 2026-11-18 standing decision in the
[project decision log](decisions/development/project-decisions.md).

`review-process/` is the correspondence between two assistants, and **nothing
outside it may depend on a file inside it**. The reviewer writes this round's
review into `review-process/review/`; the implementer replies in
`review-process/feedback/`. There is no numbering and no bundle file: the
repository is the transport.

Daniel's standing instruction, adopted on 2026-10-14: always commit and push
completed reviews and review follow-ups to the active development branch in
`review-process/review/`. Do not wait for a separate request to publish them.
Include only the review and any authorized standing-policy updates in the commit.

Review findings Daniel wants kept open go into the open-findings list in
`review-process/review/`, a working document, not into `TASKS.md` or
`decisions/`. Remove an entry when it is settled.

**Each side clears only its own folder**, and only once the other side has been
processed and anything lasting has been extracted. Do not clear the other
assistant's folder.

A review states, in its first lines, the commit and the runtime source identity
it describes, so the implementer can verify it is reading a review of the code it
has. Figures from patched builds are labelled as such. A reply addresses findings
by their identifiers, since folders give no per-finding threading.

Anything that must outlive the round is extracted **before the round is closed**:

- rules into the method documents under `docs/methods/`;
- open work into [TASKS.md](TASKS.md), stated in full rather than as a link into
  the exchange folder;
- standing decisions into [PROJECT_DNA.md](PROJECT_DNA.md), with their detailed
  rationale in the [project decision log](decisions/development/project-decisions.md);
- measured evidence into a record under `decisions/`, with its data under
  `decisions/evidence/` and its checker under `tools/checks/`.

A checker another record will need is a library module from the start, never a
`reviewNN_check.py`. A checker pinned to a research commit says so in its own
message and keeps its pin; do not relax a pin to make a checker pass.

Some checkers record a SHA-256 of themselves in their results. Relocating a file
does not change its hash — identical bytes hash identically — but **editing one
does**, and repairing a root derivation or a path is an edit. So a record keeps
the identity of the checker and build that produced it, and an edited checker has
a new identity. Git history supplies the original only when the exact snapshot
was retained; a runtime source identity is a hash, not a Git commit. State any
missing snapshot explicitly. This is a reason to record identities carefully, not a reason
to avoid relocating or refactoring a checker.

## Recording reproducible measurements

Daniel adopted these requirements on 2026-10-14:

1. An adopted or production build must have a real Git commit containing the
   exact measured source before its result is recorded. A patch is insufficient.
2. An experiment may use a retained base commit plus a patch stored permanently
   under `decisions/evidence/`, or a patch generated by an exact committed checker
   version. The record names the base commit and the patch/checker version.
3. Check the source identity at recording time. Reconstruct the experiment from
   its base and patch/checker, and require the resulting identity to equal the
   measured identity before treating the result as permanent evidence.
4. Never squash or rebase away a commit cited by a record. Preserve its contents
   and reachability; do not rewrite the evidence to make a different tree match.

Keep runtime identities, Git commit identifiers and raw file hashes distinct.
Record the line-ending form used for a raw checker hash; CRLF and LF bytes have
different SHA-256 values even when the runtime digest normalises line endings.

## Exchange dependency gate

A round is finished when both folders can be deleted without losing anything.
`python tools/doc_gates.py` enforces this: it fails on a path into
`review-process/` that names a file, written as one literal, as segments joined
by the `/` operator whether on one line or wrapped across several, or with
Windows separators, in the governing documents, `decisions/`, `tools/`,
`tests/`, `src/` and the root build configuration.
`tests/test_doc_gates.py` holds the negative controls.

Two limits, stated rather than implied: a path assembled from a variable at run
time cannot be seen by a static check, and `decisions/evidence/` is deliberately
exempt, because transcripts and recorded input lists legitimately name paths that
no longer exist and rewriting them would falsify what was run.
