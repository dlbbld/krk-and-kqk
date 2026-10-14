# Project instructions for AI assistants

Read [PROJECT_DNA.md](PROJECT_DNA.md) before working on this project. It records
Daniel's standing decisions about the methods, their presentation and publication.

## Publication gate

The project is **NOT READY FOR FURTHER PUBLICATION**. Before preparing or carrying
out a release, public manuscript submission, archival deposit or announcement of
the methods as ready to learn, read:

- [Publication readiness](publication-readiness.md), including the evidence
  required from at least two other independent AIs and actual human practice;
- [Release procedure](RELEASING.md);
- [Authorship and publication plan](docs/authorship-and-publication.md).

Check the gate against the exact methods and documents being published. Existing
code audits, an old release, a passing test suite or a generic request to publish
do not fill missing review evidence. If a requirement is unmet, explain the gap
and continue useful preparation without publishing. Daniel can explicitly revise
this policy; record such a decision rather than silently bypassing it.

Development branches, development pull requests, reviews and draft documents may
continue. Label unfinished method material as development work. This gate does
not require deleting or rewriting existing public releases.

Preserve the distinction between the written playing instructions, their example
implementation, experimental alternatives and evidence about human usability.
Do not claim that a rule is unique, simpler or safe without checking its scope.

## Where things live

| folder | holds | lifetime |
| --- | --- | --- |
| `docs/methods/` | the three instruction documents and their example games | permanent |
| `docs/` | the implementation guide and the publication plan | permanent |
| `decisions/` | adoption and research records, with their evidence under `decisions/evidence/` | permanent |
| `tools/checks/` | the checkers those records tell you to run | permanent |
| `review-process/` | the current review and the current reply | throwaway |

## The review exchange

`review-process/` is the correspondence between two assistants, and **nothing
outside it may depend on a file inside it**. The reviewer writes this round's
review into `review-process/review/`; the implementer replies in
`review-process/feedback/`. There is no numbering and no bundle file: the
repository is the transport.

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
- standing decisions into [PROJECT_DNA.md](PROJECT_DNA.md);
- measured evidence into a record under `decisions/`, with its data under
  `decisions/evidence/` and its checker under `tools/checks/`.

A checker another record will need is a library module from the start, never a
`reviewNN_check.py`. A checker pinned to a research commit says so in its own
message and keeps its pin; do not relax a pin to make a checker pass. Note that
a checker which records a hash of itself cannot be moved without invalidating
that recorded hash, so prefer to get its location right when it is written.

A round is finished when both folders can be deleted without losing anything.
`python tools/doc_gates.py` enforces this: it fails on any path into
`review-process/` naming a file.
