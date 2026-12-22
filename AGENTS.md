# Project instructions for AI assistants

Read [PROJECT_DNA.md](PROJECT_DNA.md) before working on this project. It
summarises Daniel's standing decisions about the methods, their presentation
and publication. The dated decisions themselves are in the
[project decision log](decisions/development/project-decisions.md); consult
the entries for the area you work in.

## KBBK phase one must use bishops only

**Current development constraint.** Find out how far we can get using
the bishops alone. In phase one **keep our king on its starting square**.
Never introduce a phase-one king move without Daniel's explicit approval,
even to clear a central square such as d4. Daniel may later approve a
king move for specific circumstances. Phase zero remains the separate
approved finish to avoid stalemate and give mate.

Use only the bishops to force the correct central pair for Black's triangle.
Check the pair after Black's reply. Recognize the
[direct six as well as the twelve](decisions/kbbk-six-square-entry-2026-12-22.md).
Never expand a completed six to twelve to satisfy a setup test. Our king
may be inside the cage. Count an earlier bishop mate separately. Start
the king walk only after the pair is in place.

1. Check the written rules and controller against every legal defence,
   including every permitted White choice. **Any phase-one king move
   invalidates the line**, including a clearance, approach, wait or king
   move giving mate. Never present that line as a valid method game or
   longest PGN, even with a warning or a passing mate audit.
2. If the method cannot continue with bishops alone, stop the line and
   report **METHOD INCOMPLETE**. Give Daniel the FEN, the moves and the
   affected rules. Continue the investigation by testing **all legal bishop moves**
   with our king fixed. Distinguish a missed solution, a proved impossibility
   and an incomplete search. A failed line or a search cutoff proves nothing
   about impossibility. If no bishop-only solution exists, show the position
   and explain why. Daniel decides whether and when to allow a king move.
3. Run the [bishop-only check](kbbk/README.md#check-the-bishop-only-objective)
   before recommending or publishing a KBBK method change. Report its result
   separately from the mate bound. Keep unresolved cases visible. Never fill
   a gap with a king move, an exclusion or a hidden fallback. Obtain Daniel's
   explicit agreement to any proposed exception or new playing rule first.

The [current conflict](decisions/development/project-decisions.md#kbbk-bishop-only-setup-2026-12-22)
is open. Keep this check in place across future revisions unless Daniel
explicitly changes the objective.

## Take initiative; get agreement before adopting additional method changes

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

## Meaning of "publish" in chat

Daniel defined this on 2026-10-14: in project chats, **"publish" means commit
the completed, in-scope changes and push them to the active development branch**.
Carry out both steps without asking for another confirmation. A release,
archival deposit, manuscript submission or readiness announcement requires an
explicit request for that action and follows the applicable policy below.

## Release scope

Tag `1.0.0` identifies the scientific paper and its method books. Follow
[RELEASING.md](RELEASING.md#release-scope) for ordinary software and
research releases. Preserve unchanged editions at their original version.
A repository version change alone does not reopen the publication gate.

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

Keep the other gate requirements and the exact-candidate decision; this framing
does not itself certify publication readiness.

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

## Where things live

| folder | holds | lifetime |
| --- | --- | --- |
| `docs/methods/` | the three instruction documents and their example games | permanent |
| `docs/` | the implementation guide and the publication plan | permanent |
| `decisions/` | adoption and research records, with their evidence under `decisions/evidence/` | permanent |
| `tools/checks/` | the checkers those records tell you to run | permanent |
| `review-process/` | the current review and the current reply | throwaway |

## The review exchange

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
