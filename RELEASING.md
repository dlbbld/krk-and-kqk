# Release procedure

Use a development branch and a pull request for every release. Never commit or push
release work directly to `main`.

## Canonical release title

Choose one title in this exact form:

> `VERSION — NAME`

For example `1.4.0 — Short Descriptive Name`, where `NAME` is the few words that say what
the release is.

Use that title unchanged as:

- the pull-request title;
- the version name in the changelog heading, followed by the release date;
- the GitHub release title.

The Cargo package version and the Git tag carry only `VERSION`, for example `1.4.0`.

Fix the title before opening the pull request and do not reword it afterwards. The whole
point of the form is that one set of words identifies the release in the pull request, in
the changelog and on the release page, so they can be compared without interpretation.

## Prepare the release branch

1. Start from the released `main`, then make and verify the intended changes on a
   development branch. A branch that predates the last release merges the released `main`
   into itself and resolves the conflicts first.
2. Set `version` in `Cargo.toml`. That is the only place to edit: nothing else in the
   source carries the release version. `build_id()` identifies the source files, not the
   release, and is never edited by hand.
3. Add a dated changelog entry headed with the canonical release title. `CHANGELOG.md`
   does not exist yet, so the first release that follows this procedure creates it;
   `0.1.0` predates it and is not backfilled.
4. Verify the branch with the commands `README.md` documents. They are not repeated here,
   so the two cannot drift apart.
5. Commit and push the release branch, then open or update the pull request using the
   canonical release title.

## Publish

1. Merge the pull request into `main` only after verification passes.
2. Create the annotated `VERSION` tag from the merge commit and push it.
3. Publish a GitHub release whose title is the canonical release title, with the matching
   changelog entry as the release notes.
4. Delete obsolete remote development branches, and start the next branch from the newly
   released `main`.

## The release that predates this

`0.1.0` does not follow the form above: its GitHub release is titled `0.1.0`, and its name
— "King and rook: two complete methods, every rule Daniel's" — sits in the annotated tag
rather than in the title. It is left as it stands.
