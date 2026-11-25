# Authorship and publication plan

Research checked on 2026-10-07. This is preparation, not authorization to publish.
The [publication gate](../publication-readiness.md) must pass first.

## Scientific claim scope

Daniel revised the scope on 2026-10-29: practical testing by chess players is
not a publication requirement. Present complete mating procedures expressed
as human-readable, human-understandable instructions, with computational
verification for every legal White-to-move starting position in the stated
domain and under the stated assumptions. Present the methods as explicit,
step-by-step procedures intended for human play. Player-usability studies are
outside the publication scope, not an unfinished requirement; no routine
disclaimer or author-testing statement is required. Practical experience may be
mentioned when relevant. Reader feedback is welcome for future revisions.
Readability and interpretation still require review.

The independent-review evidence and other publication requirements remain
in force. Gemini and Grok have each completed an instruction-first review of
the three article methods (2026-11-18); the descriptive exit-state
clarification is accepted as preserving completed reviews.
The [2026-11-19 reconciliation](../decisions/two-independent-reviews-2026-11-19.md)
records all six reviewed versions, their exact relationship to the current
instructions, and the qualifications that accompany the completed milestone.

## The eventual record

Prepare a self-contained paper naming Daniel as author using the author name he
chooses for publication. Explain each method, why its instructions suffice, its
scope and limitations, and what was independently verified. Include instructive
positions and complete games, not just implementation results.

Describe the contribution accurately against relevant earlier chess teaching
literature. Preserve dated development history and describe significant AI use
and review roles. A public record supports attribution and citation; it is not
by itself a determination of originality or priority of invention.

Archive the final PDF together with its source, exact playing instructions,
matching code snapshot, verification summaries and reproduction instructions.
Identify their versions and hashes. Add a citation file and repository citation
link once the real author metadata and persistent identifier are known. Do not
invent a DOI, author identity or publication date for a draft.

## Verification methodology as part of the contribution

Daniel requested this emphasis on 2026-10-29: the article must explain the
layered, instruction-aware verification framework developed through repeated
Codex and Claude Code reviews, alongside the mating procedures. Use
[the verification methodology](verification-methodology.md) as the publication
note and source map for that section.

Explain how a finite state graph represents every permitted game from the
declared starting domain, keeping every allowed White choice, every legal
Black reply and the remembered method state. Explain the additional checks of
rule priorities, candidate sets where document models exist, named-rule
continuations, phase exits, terminal permissions, repetition on both turns,
source identity and rejection controls. The point is to establish both mating
and compliance with the defined instructions, beyond replaying selected games.

Describe the particular verification architecture and its development as a
contribution to assess against prior work. Do not assert first-ever novelty
without that comparison, or give an exact review-round count without checking
the history. Keep code-aware development review distinct from the qualifying
independent instruction-first reviews. Report finite-domain graph verification
for all three methods. Attribute additional Lean results to their specific
method, theorem, starting domain and trust assumptions.

## arXiv

The name Daniel recalled is **arXiv**, a research preprint repository rather than
a peer-reviewed journal. All submissions undergo moderation for scholarly
standards and fit to the communities served. Acceptance of a chess-method paper
cannot be assumed, and suitability is not determined simply by how complicated
the method is. The final paper's contribution and subject fit need assessment.
See [arXiv moderation](https://info.arxiv.org/help/moderation/index.html).

The current policy requires endorsement before a first submission or submission
in a new category. Personal endorsement by a qualified arXiv author is one route;
it is not peer review. Check the current requirements when the paper is ready:
[endorsement](https://info.arxiv.org/help/endorsement.html) and
[submission overview](https://info.arxiv.org/help/submit/index.html).

arXiv also requires disclosure of significant generative-AI use and holds the
human authors responsible for the contents; generative-AI tools are not listed
as authors. See its [AI policy within moderation](https://info.arxiv.org/help/moderation/index.html#policy-for-authors-use-of-generative-ai-language-tools).

## Zenodo

**Zenodo is the initial recommendation for the eventual archival record.** It
supports publications, software and other research objects. Authors upload files,
describe them with metadata such as title and creators, then publish. Publication
automatically registers a DOI for citation and attribution. See the
[quick start](https://help.zenodo.org/docs/get-started/quickstart/) and
[record documentation](https://help.zenodo.org/docs/deposit/about-records/).

A Zenodo deposit is an archive record, not journal peer review or certification
of the method. Published files and the identifier are fixed; changed files need a
new version. Published record metadata is public even when file access is
restricted. Keep preparation as drafts until ready; restricting files does not
make a published record private. See
[record lifecycle, versions and access](https://help.zenodo.org/docs/deposit/about-records/).

When ready, a paper and supporting evidence on Zenodo can meet the goal of a
stable, attributable citation without depending on arXiv acceptance. Consider
arXiv as an additional dissemination route if the finished paper fits its scope.
Neither service guarantees textbook adoption or establishes originality merely
by accepting an upload. Recheck platform policies before the eventual deposit.
