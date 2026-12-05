# Release procedure

Use a development branch and a pull request for every release. Never commit or push
release work directly to `main`.

## Development release or readiness release

**Current status: NOT READY FOR FURTHER PUBLICATION.** Read
[PROJECT_DNA.md](PROJECT_DNA.md) first. There are two kinds of release.

**Development release.** Permitted since 2026-10-14 without the readiness
evidence, prepared only when Daniel asks for one. It requires:

- technical verification of a candidate commit that already carries the
  version, changelog entry and release documentation: the verification commands
  in [README.md](README.md), recorded in a `decisions/release-VERSION-verification.md`
  record with its log under `decisions/evidence/`. The record names the candidate
  commit and runtime source identity. Commits after the candidate may only add
  that record and log or change documentation; before tagging, rerun the
  documentation gate on the final commit and confirm with
  `git diff --stat <candidate> <final>` that no runtime source, method document
  or package configuration changed;
- the words "development release" in the changelog entry, pull-request body
  and GitHub release notes, with an accurate description of the methods and
  the scope of their computational verification. Daniel's final 2026-11-18
  framing requires no player-testing disclaimer or author-testing statement;
  preserve earlier releases' historical learner-certification labels;
- no archival deposit: confirm that any automatic GitHub-to-Zenodo archiving is
  off for the repository before publishing the GitHub release.

A development release never passes the readiness gate and never certifies a
candidate.

**Readiness release.** Any release presented as ready for scientific publication, and
any manuscript, archival deposit or readiness announcement, first passes the
[publication-readiness gate](publication-readiness.md). Require a completed
report for the exact candidate: at least two other independent AI reviews covering
understanding, independent play, readability and player obligations, each starting without
implementation access and freezing its instruction-derived findings and artifacts
before comparison with project code; simplification review; technical evidence;
and a prepared authorship/manuscript
package. If evidence is missing or blocking findings remain, continue development
without such a release. Passing tests alone does not satisfy this gate.

Player-usability studies are outside the publication scope, following Daniel's
2026-10-29 decision and final 2026-11-18 framing. They are not an unfinished
release requirement. The remaining reviews and verification still apply.

For a readiness release, repeat this check immediately before merging the release
PR and before pushing the release tag, publishing the GitHub release, submitting a
manuscript or publishing an archival deposit or readiness announcement. Check the
actual artifacts against the reviewed identities and apply the re-review rules for
changes.

The gate permits development branches, development PRs and draft documents.
Existing public releases remain historical records. A completed candidate review
does not give blanket clearance for later versions. When readiness changes, update
this status together with the files named in the gate.

## Release names and headings

Choose the version, release name and release date once. Use these forms:

| Where | Form |
| --- | --- |
| Pull-request title | `NAME` |
| First heading in the pull-request body | `## NAME` |
| Changelog heading | `VERSION — NAME — DATE` |
| GitHub release title | `VERSION` |
| Release-notes heading | `NAME` |

`NAME` is the release title: a short description of the release.
`DATE` uses `YYYY-MM-DD`.

The Cargo package version and the Git tag carry only `VERSION`, for example `1.4.0`.

Fix the version and name before opening the pull request. Keep the same version and
name in the changelog and release notes.

## Prepare the release branch

1. Start from the released `main`, then make and verify the intended changes on a
   development branch. A branch that predates the last release merges the released `main`
   into itself and resolves the conflicts first.
2. Set the software release version in `Cargo.toml`. The method-book title pages
   are updated in step 4. `build_id()` identifies the source files and is never
   edited by hand.
3. Add a changelog entry headed `VERSION — NAME — DATE` and link to it from
   `README.md`. Check that the link resolves. Create `CHANGELOG.md` for the first
   release under this procedure; earlier releases need not be backfilled.
   Draft the GitHub release notes before the PR merge. Start with the release
   name and the matching changelog entry. Add the full commit SHA after tagging.
4. Build the PDFs of the release. During development the PDFs are not rebuilt after
   every change, and a release must not go out with an older one (Daniel, 2026-12-02).
   - **Method books.** Immediately before the final Windows PDF build, set the
     title line in all three HTML books to the release version and actual release
     date. Update both the printed date and the `datetime` attribute and remove
     any “(planned)” qualifier. Generate the three PDFs and confirm the version
     and date on the first page of each. If the release date changes, update the
     HTML and rebuild the PDFs. Check the diagrams, captions, complete game
     scores and page fit. The decisions on
     [book editions](decisions/development/project-decisions.md#book-editions-2026-11-20) and on
     [companion PDFs at release only](decisions/development/project-decisions.md#companion-pdfs-at-release-only-2026-12-02)
     govern this.
   - Check that the internal table of contents works in each PDF and that external
     links point to the release tag. The technical examples and their annotated
     PGNs are part of the [method instructions](README.md).
   - **Paper.** As the last of these steps, compile `paper/paper.pdf` from
     `paper/paper.tex` as the [paper notes](paper/README.md) describe, so that the
     committed PDF corresponds to the source of the release (Daniel, 2026-12-04).
     The front page links to this PDF.
     Use `VERSION` for the paper's software reference and its links to versioned
     repository files. The full release commit SHA goes in the release notes
     after tagging (Daniel, 2026-12-05). Check that the runtime
     source identity printed in the paper is the `build-id` of the release source,
     and that the DOI in the software reference is the one reserved for this
     version's archive record. Before tagging, finish the manuscript review,
     verify the arXiv source inputs with pdfLaTeX and BibTeX, and include the
     reviewed sources and matching PDF in the release commit.

   Commit every file under `docs/methods/book/`, `output/pdf/` and `paper/` that changed.
5. Verify the branch with the commands `README.md` documents. They are not repeated here,
   so the two cannot drift apart.
6. Commit and push the release branch.

## Open the PR and merge to main

1. PR target: `main`.
2. PR title field: the release title (`NAME`) only, with no version.
3. PR body starts with `## NAME`.
4. Merge the PR only after verification passes.

## Publish

1. Create the annotated `VERSION` tag from the merge commit and push it.
2. Create a **draft** GitHub release titled `VERSION` against that tag. Use the
   prepared release notes, add the full commit SHA from
   `git rev-parse "VERSION^{commit}"` (substitute the tag name), and attach the
   final release files.
3. **Codex and Claude Code each check the tagged release before publication.**
   Verify that the GitHub tag points to the verified merge commit, that its full
   SHA matches the release notes, that release immutability is enabled, and that
   the checks for this release type passed. Open the repository links in the
   tagged paper PDF and the three Windows-built method-book PDFs. Check the
   versioned destinations at the live tag and the books' edition dates. Compare
   downloaded draft PDF assets byte for byte with the tagged files.
   Each reviewer gives Daniel a verdict naming the tag and full commit SHA.
   Keep the release in draft while either verdict is pending or a finding is open.
   If a tagged file needs correction, merge the fix through another PR and
   recreate the unpublished tag on the corrected merge commit. Update the draft
   and have both reviewers recheck the affected items if the tag or draft changes.
4. Publish the checked draft after both reviewers clear it and Daniel has
   authorized publishing the GitHub release. For a separately authorized
   archive deposit, use the tagged `paper/paper.pdf` byte for byte and record
   the full commit SHA in the archive metadata. For arXiv, use the manuscript
   sources and required build inputs from the same tag.
5. Delete obsolete remote development branches, and start the next branch from the newly
   released `main`.
