# Release procedure

Use a development branch and a pull request for every release. Never commit or push
release work directly to `main`.

## Publication readiness comes first

**Current status: NOT READY FOR FURTHER PUBLICATION.** Before preparing a release,
read [PROJECT_DNA.md](PROJECT_DNA.md) and check the
[publication-readiness gate](review/publication-readiness.md). Require a completed
report for the exact candidate: at least two other independent AI reviews covering
understanding, independent play and human usability; actual human practice;
simplification review; technical evidence; and a prepared authorship/manuscript
package. If evidence is missing or blocking findings remain, continue development
without a release. Passing tests alone does not satisfy this gate.

Repeat this check immediately before merging a release PR and before pushing a
release tag, publishing a GitHub release, submitting a manuscript or publishing
an archival deposit or readiness announcement. Check the actual artifacts against
the reviewed identities and apply the re-review rules for changes.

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
2. Set `version` in `Cargo.toml`. That is the only place to edit: nothing else in the
   source carries the release version. `build_id()` identifies the source files, not the
   release, and is never edited by hand.
3. Add a changelog entry headed `VERSION — NAME — DATE` and link to it from
   `README.md`. Check that the link resolves. Create `CHANGELOG.md` for the first
   release under this procedure; earlier releases need not be backfilled.
4. Verify the branch with the commands `README.md` documents. They are not repeated here,
   so the two cannot drift apart.
5. Commit and push the release branch.

## Open the PR and merge to main

1. PR target: `main`.
2. PR title field: the release title (`NAME`) only, with no version.
3. PR body starts with `## NAME`.
4. Merge the PR only after verification passes.

## Publish

1. Create the annotated `VERSION` tag from the merge commit and push it.
2. Publish a GitHub release titled `VERSION`. Begin its release notes with the heading
   `NAME`, followed by the matching changelog entry's content.
3. Delete obsolete remote development branches, and start the next branch from the newly
   released `main`.
