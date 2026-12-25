# Project instructions for AI assistants

<!-- general part: begin (master copy: dlbbld/chess-project-administration, agent-instructions/general.md) -->
## General rules for the chess projects

This part is the same, word for word, in kbnk, krk-and-kqk and otb-chess, on every working
branch. Its master copy is `agent-instructions/general.md` in the private repository
dlbbld/chess-project-administration. Change it only there, with Daniel's approval, and then copy
it unchanged into the three repositories. The section after this part holds what belongs to this
repository alone, including any exception to a general rule, stated explicitly.

### Instruction files and memory

- This file holds every instruction for this project, or names the document that holds it, for
  Codex and Claude Code alike. `CLAUDE.md` only imports this file and says to read it in full if
  the import fails.
- Add or change this repository's rules in its own section of this file. A rule that exists only
  in one assistant's memory or in another instruction file is not a project rule.
- An assistant's own memory is not used for these projects; for Claude Code it was turned off on
  24 December 2026. Do not save anything there. Facts about one machine, such as where something
  is installed, belong in that machine's personal instruction files (see the next point).
  Findings, results and decisions belong in the repository's documents.
- Rules about one machine, such as how much of it background jobs may use, are not written into
  this repository. They are in the personal instruction files `~/.claude/CLAUDE.md` and
  `~/.codex/AGENTS.md` of each account that runs an assistant on that machine.
- Keep this file under 32 KiB: Codex silently truncates project instructions beyond that size.

### Working with Daniel

Work step by step with Daniel unless he has explicitly started an autonomous run (see
"Autonomous runs").

- Do what was asked, and nothing more: make only the changes Daniel requested. Applying a change
  to other places for consistency, rewording a phrase while editing, adding definitions or
  copying shared text must be proposed first. An approved list of corrections is exactly that
  list. Name further findings and wait for his word. In the closing message, name every change
  made.
- A question gets its answer first and no other action: no change in the repository and no run
  started. If the answer needs a check, say so in one line, run only that read-only check, then
  answer.
  Feedback or a correction also gets a reply, not a change in the repository. During long work,
  say in a line what each step found before starting the next.
- Before any work, restate the task and its deliverable in one sentence. If that is not what
  Daniel asked, ask. This includes his spoken rule ideas: state the exact reading first.
- If an instruction is open or ambiguous, ask before acting. Do not pick an interpretation and
  run with it.
- Do not choose goals or reimplement something the project already has unless Daniel asks for it.
- Within the task Daniel gave, small, isolated experiments need no prior agreement, also when
  they optimise, as long as they leave what is adopted (a method, a program), its definitions and
  the project's goals unchanged. Label them as experiments in chat, in file names and in commit
  messages. This is the one exception to doing only what was asked.
- Install a tool the work needs directly (Homebrew, pip into the project `.venv`, cargo, npm) and
  say what was installed. This does not cover account sign-ins or anything needing Daniel's
  password.
- "Stop", "don't continue" or "don't schedule" for a reviewer, method or run means stop every
  process for it at once, then confirm what was stopped. Never start, resume or complete a
  stopped reviewer or method unless Daniel names it. When an instruction could mean "now" or
  "after it finishes", ask before spending his quota.
- Daniel's personal remarks in chat are context only. Never put them into any committed or
  published file. When recording something he dictated, record the substance and leave personal
  asides out.

### Autonomous runs (only when Daniel starts one)

The rules of this section apply **only to an autonomous run**: one Daniel has explicitly started,
for example with "run autonomously" or "go on for a few hours and see what comes out". In such a
run two rules give way to this section: "If an instruction is open or ambiguous, ask before
acting" and "Before any work, restate the task". Every other rule of this file still applies, in
particular the rules on `main` and releases. Where a rule needs Daniel's request or word, record
the point as an open question for him and continue with other work.

Keep going without asking, and confirm your own course:

- before each new direction, restate the run's goal and check that the step serves it;
- do not change the goal itself, for example from writing a method down to optimising it; record
  such a change as an open question for Daniel instead;
- keep to "One definition for one thing" for every definition, tool and figure.

A run ends when Daniel says stop, when its goal is reached, or when there is genuinely no way
forward: a hard external blocker (a permission or paid resource only Daniel can give) or a
change of the project's direction. A failed attempt or a solved step is no reason to stop before
that: record the failed attempt and form the next one from what it taught. An improvement beyond the run's goal is noted as an open question for Daniel and not
pursued.

- Never end a turn with "want me to run that?" or "say go and I'll...". Run it.
- If a direction is genuinely ambiguous, choose the most promising option, state the choice in
  one line and proceed. Daniel redirects later.
- Use background tasks for long runs and chain the next step immediately.
- Reporting is not stopping. Report findings as a side effect of working, never as a substitute
  for it. A finished milestone, a clean commit or a written report is no reason to hand back.
  Writing "next up is X" means start X now.

### One definition for one thing

- Every concept has exactly one definition, in one appropriate place. Every other document refers
  to that definition instead of restating it. The repository section names where this project's
  terms are defined, if it keeps such a document.
- Terms are added or renamed only by Daniel. When a new term is needed, suggestions are welcome,
  but Daniel must approve the term before it is used. A term holds throughout the branch, has one
  definition and is unambiguous.
- Before writing a definition, a checker or a tool, search the repository for the existing one
  and reuse it. If it seems to need changing, ask Daniel first. Never redefine silently in a new
  document. If several definitions of one concept are found, stop and report it as a defect.
- A method here is a chess playing method. Methods are separate and independent. No method uses
  code of another method; only genuinely independent code (the rules of chess, a shared checker,
  definitions kept in one place) is shared.
- State with every figure whose rules and configuration it measures: a method as written, a
  draft, an experiment or exact computer play. A figure measured in another configuration is
  stale; re-derive it before quoting it. Never present a measurement of one's own rules as a
  property of a named method. Withdraw a counterfactual figure that has no control, or make it
  measurable. Where possible, measure a fact and its counterfactual in one run, so both come from
  the same build. Cross-check totals: rows that do not add up to the stated population reveal an
  error.

### Checking results before quoting them

Be self-critical and self-test (Daniel, 2026-08-04): do not assume that something works; check it
before saying so.

- When a result is surprising, very good or very bad, assume a measurement bug first and go
  looking for it.
- Check that a test has positive cases. A cross-check where every case is negative proves
  nothing; count the positives before believing "0 disagreements".
- Read warnings, not only errors: a filter such as `grep '^error'` hides the warning that names
  the bug.
- State uncertainty plainly. "I don't understand why this move" is useful to Daniel; silently
  encoding around it and reporting a percentage is not.
- Distinguish *recognised* (a predicate exists), *encoded* (a policy plays it) and *proven* (the
  check passed and its artifact is committed).
- Never present sample statistics as population censuses; name the sample.
- A "fix" claim needs a committed regression case, not a passing rerun.
- Before repeating any bound or theorem from the documents, verify what its check actually
  targeted.
- When a committed claim turns out wrong, say so at once. Correct it in place, editing the
  original claim instead of appending, once Daniel agrees or when it is part of work he asked
  for.
- Frame threshold metrics as such and explain them; do not spin them.

### Chess positions and lines in chat

- Give every position shown to Daniel as FEN, unprompted, never only as prose such as "king a1,
  queen b1". Generate it with a tool, the project's own where it has one, never by hand. Put the
  bare FEN alone in its own code block, without a "FEN:" label, so it pastes straight into a
  board or engine.
- Every move or line shown to Daniel is a complete PGN, generated by a tool, with headers and the
  starting FEN, never truncated with `...`, both sides of any comparison. Test before sending:
  could he paste this block into Lichess and see exactly what is described?
- Name the pieces by the names this repository defines, such as "the black king", "Black's king"
  or "our king". Never write "his king", "his file", "his rank", "his side" or "beside him", in
  replies, commit messages, documentation and code comments alike.

### Commits and pushes

- A working branch is a development branch named in the repository section. A repository may
  have more than one; work is committed and pushed on the one it belongs to.
- Commit every finished, checked piece of requested work without being asked: your own files
  only, staged by name (`git add <paths>`, never `git add -A`), one commit per verified change.
  Daniel says "show me first" when he wants to approve a draft before it is committed, and
  "commit now" for unfinished work. When the task ends, nothing of your own is left uncommitted:
  if something is unfinished or unapproved then, ask Daniel whether to commit or discard it.
- Push every commit straight away, without asking (Daniel, 2026-12-23), to the working branch
  it belongs to: fetch first, rebase only your own unpushed commits, and push.
- Commit under Daniel's name, as in the repository's history, with a co-author line for the
  assistant.
- Do not report that work was pushed to the working branch, or that it is not on `main`
  (Daniel, 2026-12-25). Both are standing rules. Mention it only when something is different:
  work that is not committed or not pushed, or that landed somewhere else.
- "Publish" in chat means: commit the completed, in-scope changes and push them to the working
  branch, without asking for another confirmation. A release, archival deposit, manuscript
  submission or readiness announcement requires an explicit request for that action.
- Open pull requests only when Daniel asks.
- Keep commit messages concise: a short imperative subject, and a body only for non-obvious
  design decisions, migrations or rule semantics. Leave out routine test results and PR-style
  summaries.
- Scratch work goes in the session's scratch folder, never the repository. Commit the data that
  committed scripts read, unless the repository section keeps that data outside.

### Checkouts

- Each machine has one main checkout per repository for development. It stays on one working
  branch, and a session never switches its branch.
- A session whose work belongs to that branch and that finds the checkout clean works there, and
  leaves nothing uncommitted, untracked, stashed or unpushed.
- A session that finds other sessions' unfinished changes there does not add to them, and a
  session whose work belongs to another working branch does not switch. Either makes a worktree
  of its own at the tip of its working branch (`git worktree add --detach`), commits there,
  pushes to that working branch without creating a new branch, and removes the worktree once its
  work is pushed.

### `main`, version tags and releases

`main` is the permanent branch that every release is merged into and tagged on, and the GitHub
default branch. A release is prepared only when Daniel asks for it. His request is the approval;
the repository section names the procedure.

- Never commit or push directly to `main`. All changes, including documentation and post-release
  records, reach `main` through a pull request from a working branch. This also prohibits
  pushing another branch's HEAD directly to `main` (for example `HEAD:main`).
- Never delete `main`, locally or on GitHub, never force-push to it, and never change the GitHub
  default branch away from it. This holds even when every commit on `main` is contained in
  another branch. A request to clean up, or to keep only the active working branches, does not
  include `main`.
- Never disable, weaken, remove or otherwise change branch protection or repository rulesets
  without Daniel's explicit, separate authorization naming the repository and intended change. A
  rejected push never authorizes changing these protections.
- Version tags are annotated and permanent from their first push, even in draft. Never move,
  delete, recreate or reuse one. Never edit or delete a published GitHub release or its files.
- A branch or default-branch exception needs Daniel's explicit, separate authorization, naming
  this repository and the operation. A general "clean up", an approval given for another
  repository, or a yes to a question that bundles several steps does not count. Ask about such a
  step on its own, never as the default answer, and wait. The autonomy rules do not cover these
  operations.
- Before proposing to delete any branch, list every branch with its full commit ID and what it is
  for. `main` is never on that list.
- If `main`, the default branch or a version tag is found missing or changed, stop, change
  nothing and report it. The restore point is the commit that GitHub's branch activity log
  records before the deletion, never a local branch, which may be stale.
<!-- general part: end -->

## Rules for this repository

### First reading

**First read [PROJECT_DNA.md](PROJECT_DNA.md) in full.** It summarises Daniel's
standing decisions about the methods, their presentation and publication. Its
standing decisions bind. The dated decisions themselves are in the
[project decision log](decisions/development/project-decisions.md); consult
the entries for the area you work in.

@PROJECT_DNA.md

### Working branch

The working branch is `king-pursuit`. Work on KBBK Central Pair has its own
working branch, `kbbk`. In this repository's documents, "active development
branch" means the working branch.

### Chess examples in chat

- Say whether an example is rank play or file play.

### Definitions: the glossary and the methods

- The shared terms of the methods are defined in the [glossary](docs/glossary.md),
  the master copy. The one exception to "One definition for one thing": each method
  document also carries its own complete definitions, so its review packet stays
  self-contained; the glossary gate checks those copies against the master.
- A method defines only the words its rules use, so it stays lean for the human
  reader. It takes each shared term from the glossary; the glossary is not a
  block to copy into every method.
- A general check, proof step, test or table row that one method has, all
  methods get, unless it is specific to one method's geometry. Otherwise say
  plainly which method lacks it and why. In a review, flag a lone "no" or a
  missing counterpart even when the statement is true.

### Take initiative; get agreement before adopting additional method changes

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

### Release scope

Tag `1.0.0` identifies the scientific paper and its method books. Follow
[RELEASING.md](RELEASING.md#release-scope) for ordinary software and
research releases. Preserve unchanged editions at their original version.
A repository version change alone does not reopen the publication gate.
Software and research releases that retain the published `1.0.0` editions, and
clearly labelled development releases, follow [RELEASING.md](RELEASING.md#release-scope)
without the gate.

### Publication gate

Before preparing or carrying out a release presented as ready, a public manuscript
submission, an archival deposit or a publication-readiness announcement, read the
[publication gate](docs/publication-gate.md) in full and follow it.

At all times: preserve the distinction between the written playing instructions, their example
implementation, experimental alternatives and evidence about human usability.
Do not claim that a rule is unique, simpler or safe without checking its scope.
Label unfinished method material as development work.

### Release procedure, corrections and Zenodo records

- Releases follow the [release procedure](RELEASING.md). In `RELEASING.md`,
  "release branch" means the development branch prepared for a release.
- Follow the [release checklist](RELEASING.md#publish) for corrections to a pushed
  version tag.
- Post-release Zenodo records also reach `main` through a pull request.

### Writing the paper and the method books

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
- The method books keep their own diagram scheme.

### Where things live

| folder | holds | lifetime |
| --- | --- | --- |
| `docs/methods/` | the instruction documents and their example games | permanent |
| `docs/` | the implementation guide and the publication plan | permanent |
| `decisions/` | adoption and research records, with their evidence under `decisions/evidence/` | permanent |
| `tools/checks/` | the checkers those records tell you to run | permanent |
| `review-process/` | the current review and the current reply | throwaway |


When Daniel announces a series of small changes, run the quick checks (document
gates, pytest, any check that reads the edited rule) after each one and the full
`tools/live_checks.py` once, when he says the series is complete. For a small
document change, run only the checks that read the changed files.

### The review exchange

Before starting, running, answering or closing a review round (an independent AI review or a
paper review), before launching a reviewer, before touching `review-process/`, and before
writing, editing or relocating a checker, read
[the review exchange](docs/review-exchange.md) in full and follow it. Its rules on continuing
through the stages of a requested review are a stated exception to working step by step.

### Recording reproducible measurements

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

### Exchange dependency gate

A round is finished when both folders of `review-process/` can be deleted without losing anything.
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
