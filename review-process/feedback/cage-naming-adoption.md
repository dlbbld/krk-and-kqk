# Cage naming: implementation reply

Implementation: `c6b19662f147da54a9acc655473b891c6c7f445e`.
Runtime source identity: `228c59ff10688b16`.
Baseline: `039ff2b8a8674efb685decaf02cb4c097e648b29`.

Daniel approved implementation and then explicitly approved separating
**rook quarter cage** from **queen quarter cage**. This supersedes N2's
single shared quarter-cage name while preserving the existing difference
in their definitions. No queen exclusion is introduced into the rook method.

N3's explicit names, N4's one-line vocabulary, the shared queen final cage
and rook target cage, and the remaining approved vocabulary are applied
through all five methods, current implementation descriptions and display
labels. The corner-level lock-square lookup remains available before a
one-line cage exists; the support mating square uses the one-line cage's
lock square, independently of whether the queen has reached it.

The master glossary and separate inventory implement the consistency
checks, including explicit definition spans, scope, dependencies, branches,
shared coordinates and actual exported instruction content. Daniel asked
for the temporary term comments to be removed: no such comments remain in
the glossary or method documents. King distance explicitly includes ties.
The instruction exporter itself is unchanged.

The [permanent adoption record](../../decisions/cage-naming-adoption.md)
contains the final scheme, evidence identities, focused checks and their
limits. Reversing the declared display-label substitutions restores every
runtime source file to the baseline exactly. The finite geometry checks,
90 WSL Rust instruction tests and 33 Python tests pass. No full game graphs
were rerun. Historical evidence and pinned checkers retain their identities.

No additional playing correction was adopted, and no naming decision is
left pending by this implementation. The glossary gate checks its declared
inventory; it does not prove arbitrary prose semantics or human usability.
