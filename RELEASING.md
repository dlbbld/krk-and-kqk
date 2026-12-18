# Release procedure

Use a development branch and a pull request for every release. Never commit or push
release work directly to `main`.

## Release scope

**Current status: RELEASE 1.0.0 READY FOR PUBLICATION** (candidate `4bb074e3`, Daniel's
decision of 2026-12-08; later versions are not certified). Read
[PROJECT_DNA.md](PROJECT_DNA.md) first.

**Software and research releases.** Tag `1.0.0` identifies the published
paper and its three method books. Later releases can add software, studies
and evidence while keeping those editions exactly as published. A new
repository version alone does not trigger a new paper, publication review,
DOI, archive deposit or submission.

For a release like `1.1.0`, describe the new work in the changelog and
release notes. Link to the study and its evidence at the new tag. Identify
the existing paper and book editions by their own tag. Leave their files,
dates, links and citations unchanged and omit duplicate PDF attachments.

For `1.1.0`, Daniel approved a [focused verification](decisions/development/project-decisions.md#software-and-research-releases-2026-12-18).
Compare the method instructions, controllers, proofs, tests, existing checkers,
books and paper with `1.0.0`. Confirm the Cargo changes only set the version.
Reuse the published method verification if those checks pass. Reproduce the
random-play results and check the documentation. Record the commit, source
identity, comparisons and results under `decisions/` with the log under
`decisions/evidence/`. Before tagging, repeat the documentation gate and
compare the merge with the verified candidate. Recheck any affected results
if the candidate changes.

Use the normal PR, permanent tag and two-reviewer draft procedure below.
Confirm automatic Zenodo archiving is off before publishing.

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
2. Set the software version in `Cargo.toml` and update the package entry in
   `Cargo.lock`. Never edit `build_id()` by hand.
3. Add a changelog entry headed `VERSION — NAME — DATE` and link to it from
   `README.md`. Check that the link resolves. Create `CHANGELOG.md` for the first
   release under this procedure; earlier releases need not be backfilled.
   Draft the GitHub release notes before the PR merge. Start with the release
   name and the matching changelog entry. Add the full commit SHA after tagging.
4. **New editions only.** Skip this step for editions carried forward unchanged.
   Build each new edition from its release sources. Never distribute an older
   PDF as a new edition.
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
     Run the [bookmark check](decisions/development/method-books/README.md#check-the-print-bookmarks)
     on the generated PDFs before adding them to the release.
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

   Put each final A4 PDF in `docs/methods/book/` beside its HTML edition.
   Commit every changed file under `docs/methods/book/` and `paper/`.
5. Run the verification commands in `README.md` unless the [release scope](#release-scope)
   specifies a different check for this version.
6. Commit and push the release branch.

## Open the PR and merge to main

1. PR target: `main`.
2. PR title field: the release title (`NAME`) only, with no version.
3. PR body starts with `## NAME`.
4. Merge the PR only after verification passes.

## Publish

1. Verify the full merge commit SHA on `main`. Check the tag name is unused locally
   and on GitHub. Create the annotated `VERSION` tag at that SHA and push only that tag.
   A pushed tag is permanent, even during draft review. Never move, delete, recreate
   or reuse it. Match the GitHub tag object and underlying commit to the local tag
   and approved SHA. Check the checkout against that remote commit before any build
   from the tag, including archive reproduction. Stop on any failed lookup, fetch or
   mismatch, without overwriting tags.
2. Create a **draft** GitHub release titled `VERSION` against that existing tag
   (`gh release create VERSION --verify-tag --draft` with the prepared title and notes). Use the
   prepared release notes, add the full commit SHA from
   `git rev-parse "VERSION^{commit}"` (substitute the tag name), and attach the
   final release files.
3. **Codex and Claude Code each check the tagged release before publication.**
   Verify that the GitHub tag points to the verified merge commit, that its full
   SHA matches the release notes, that release immutability is enabled, and that
   the checks for this release type passed. Check the release notes and links
   at the live tag, including any new study and its evidence. For retained
   editions, verify unchanged files against their original tag. For new PDFs,
   open their links, check the destinations and edition dates. Compare each
   downloaded draft attachment byte for byte with its tagged file.
   Each reviewer gives Daniel a verdict naming the tag and full commit SHA.
   Keep the release in draft while either verdict is pending or a finding is open.
   Daniel decides whether a name error is minor. If so, keep the tagged name
   everywhere. Correct other draft-only text or a wrong attachment before publishing
   and have both reviewers recheck affected items. Publication locks the assets.
   If a tagged file needs a substantive fix, follow the replacement steps below.
4. Publish the checked draft after both reviewers clear it and Daniel has
   authorized publishing the GitHub release. For a separately authorized
   archive deposit, use the tagged `paper/paper.pdf` byte for byte and record
   the full commit SHA in the archive metadata. For arXiv, use the manuscript
   sources and required build inputs from the same tag.
5. Delete obsolete remote development branches, and start the next branch from the newly
   released `main`. `main` itself is never one of them; see
   [AGENTS.md](AGENTS.md#permanent-release-branch-pushed-tags-and-published-releases).

### Replacing a candidate

For an abandoned candidate, delete only its unpublished GitHub draft if present.
Keep the pushed tag and record the version as unreleased in [CHANGELOG.md](CHANGELOG.md).
Never publish, deploy or archive that candidate. Never edit or delete a published
release or its assets.

A substantive correction to tagged files or published assets requires the next
unused version. Prepare a new PR. Update the Cargo version and lockfile,
changelog, README and links for that release. For new editions, update their
version references, dates and title pages, and rebuild their PDFs. If an archive
is planned, check its Zenodo record and DOI reservation before deciding whether
a new reservation is needed. Repeat the applicable release checks, including
both independent reviews of the new tagged draft. Publication and
archival deposit still require their respective authorizations.

## After a readiness release: submit the paper to arXiv

Use this checklist when the tagged paper has passed the
[publication-readiness gate](publication-readiness.md) and Daniel has authorized
its arXiv submission. A development release ends with the GitHub steps above.

1. **Prepare the source upload.** From the published tag, make a ZIP with
   `paper.tex` and `references.bib` at its root, the included TeX files under
   `generated/`, and the figure PDFs the manuscript uses under `figures/`.
   Preserve relative paths and filename case. Unpack it into an empty directory
   and run the [documented pdfLaTeX and BibTeX build](paper/README.md) there.
   Check that all figures, citations and cross-references resolve. Keep the
   tagged `paper/paper.pdf` handy as the reading copy.
2. **Start the arXiv submission.** Sign in as Daniel, start a new submission
   and select **Logic in Computer Science (cs.LO)**. Upload the ZIP as soon
   as the form allows. Select `paper.tex` as the main file and pdfLaTeX as
   the processor. If arXiv asks for endorsement before it allows the upload,
   do step 3 first, then resume this same submission.
3. **Send the endorsement request if arXiv requires one.** After selecting
   the category, check Daniel’s inbox for arXiv’s endorsement email. Open the
   prepared Gmail draft to **Dr. Ahmet Kara** and replace
   `[INSERT ARXIV ENDORSEMENT LINK HERE]` with the personal link from that
   email. Include a link to the tagged paper PDF so he can read the manuscript.
   Before sending, confirm that `https://doi.org/10.5281/zenodo.24607246`,
   the DOI of reference [1], resolves to the published 1.0.0 record, or have
   Daniel decide explicitly to go ahead while it is only reserved.
   Once Daniel authorizes sending, send the completed draft. The
   [arXiv endorser listing](https://arxiv.org/auth/show-endorsers/2306.14211)
   identifies eligible authors; the personal link is the one Dr. Kara needs
   to act on the request. See [arXiv’s endorsement instructions](https://info.arxiv.org/help/endorsement.html).
4. **Check the preview and submit.** Once the category endorsement is in place
   and the source has compiled, inspect arXiv’s PDF against the tagged reading
   copy, including the figures, tables, appendices and references. Copy the
   title, author and abstract as plain ASCII text from the tagged
   `paper/paper.tex`, not from the PDF, whose text carries ligatures and curly
   apostrophes that arXiv's metadata fields reject: the title on one line
   without `\\`, the author without `\thanks`, and 175,168 and 144,508 for
   `175{,}168` and `144{,}508`. Confirm the category
   and licence with Daniel, and check that the AI-assistance disclosure is
   present. Recheck the gate for this candidate and confirm again that the DOI
   of reference [1] resolves, or that Daniel decided to go ahead without it,
   before choosing **Submit Article**. Keep the submission confirmation and record the public arXiv
   identifier and abstract-page link when announced.
   [arXiv submission instructions](https://info.arxiv.org/help/submit/index.html)
