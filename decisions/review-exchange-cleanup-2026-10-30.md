# Reset the development review exchange

Daniel explicitly requested on 2026-10-30 that both exchange folders be cleared
before writing a new review of Claude Code's five-phase Knight Push changes.
This one-time request overrides the standing restriction that each assistant
clears only its own side. It changes neither the review protocol nor the
publication gate.

The [manifest](evidence/review-exchange-cleanup-2026-10-30/manifest.json) identifies
every tracked old exchange entry by Git blob and LF-normalized SHA-256. Their
exact snapshot is retained in commit
`bdd5f1a` and its ancestors; do not rewrite away those commits. The manifest is
an inventory, not a replacement for scientific evidence or missing remote
snapshots.

Lasting method changes and standing decisions already reside in the method
documents and PROJECT_DNA. The old feedback points to permanent adoption and
verification records, including the [wording follow-up](claude-wording-review-followup.md),
[cage naming adoption](cage-naming-adoption.md) and
[pre-release verification](pre-release-verification-2026-10-26.md).
The [received-review assessment](received-review-findings-2026-10-26.md) and its
retained inputs preserve the relevant older AI-review findings and their
evidence limitations. Unresolved manuscript matters from the recent paper
reviews have been restated in full in TASKS.md before clearing the exchange.
Practical tests are no longer a publication requirement; the standing decision
supersedes that older requirement wherever it appears in correspondence.

The new exchange will contain only the current Knight Push review, with an
empty feedback side available for the implementer's reply. The dependency gate
is checked after cleanup; permanent work must not depend on disposable files.
