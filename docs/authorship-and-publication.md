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
literature. Preserve dated development history in the repository's decision
and review records. In the paper, describe significant AI use and the review
roles that bear on the reported results. A public record supports attribution and citation; it is not
by itself a determination of originality or priority of invention.

Archive the final PDF together with its source, exact playing instructions,
matching code snapshot, verification summaries and reproduction instructions.
Identify their versions and hashes. Add a citation file and repository citation
link once the real author metadata and persistent identifier are known. Do not
invent a DOI, author identity or publication date for a draft.

## Verification methodology as part of the contribution

Daniel requested this emphasis on 2026-10-29: the article must explain the
layered, instruction-aware verification framework alongside the mating procedures. Use
[the verification methodology](verification-methodology.md) as the publication
note and source map for that section.

Explain how a finite state graph represents every permitted game from the
declared starting domain, keeping every allowed White choice, every legal
Black reply and the remembered method state. Explain the additional checks of
rule priorities, candidate sets where document models exist, named-rule
continuations, phase exits, terminal permissions, repetition on both turns,
source identity and rejection controls. The point is to establish both mating
and compliance with the defined instructions, beyond replaying selected games.

Describe the verification architecture and assess its contribution against
prior work. Substantiate any claim of novelty. Keep code-aware development
review distinct from the qualifying
independent instruction-first reviews. Report finite-domain graph verification
for all three methods. Attribute additional Lean results to their specific
method, theorem, starting domain and trust assumptions.

## arXiv

The name Daniel recalled is **arXiv**, a research preprint repository rather than
a peer-reviewed journal. All submissions undergo moderation for scholarly
standards and fit to the communities served. Acceptance of a chess-method paper
cannot be assumed, and suitability is not determined simply by how complicated
the method is. The planned primary category is Logic in Computer Science
(`cs.LO`), which arXiv describes as including program verification. The paper
verifies that the reference program follows the written procedures, checks every
permitted line exhaustively and proves mating and repetition results in Lean. The
closest cited precedent, Janičić, Marić and Maliković's machine-checked
verification of a KRK strategy, is [listed under `cs.LO`](https://arxiv.org/abs/1801.07528).
Moderators can reclassify a submission. See the
[category taxonomy](https://arxiv.org/category_taxonomy#cs.LO) and
[arXiv moderation](https://info.arxiv.org/help/moderation/index.html#reclassification-of-works).

The current policy requires endorsement before a first submission or submission
in a new category. Personal endorsement by a qualified arXiv author is one route;
it is not peer review. Check the current requirements when the paper is ready:
[endorsement](https://info.arxiv.org/help/endorsement.html) and
[submission overview](https://info.arxiv.org/help/submit/index.html).

arXiv also requires disclosure of significant generative-AI use and holds the
human authors responsible for the contents; generative-AI tools are not listed
as authors. See its [AI policy within moderation](https://info.arxiv.org/help/moderation/index.html#policy-for-authors-use-of-generative-ai-language-tools).

## Zenodo

### Proposed contents of the version 1.0.0 archive

Reference [1] in the paper cites the reference implementation and verification
artifacts. The proposed deposit gives a reader the material to play the three
published methods and independently check the claims in the paper. Assemble it
from an explicit list of files at the verified release tag. Preserve the
repository paths used by build commands and scripts.

| What the reader gets | What to select |
| --- | --- |
| Paper and playing instructions | The tagged `paper/paper.pdf` byte for byte, its TeX source, bibliography, generated appendices, diagrams and build inputs. Include the three instruction documents under `docs/methods/`, their cited game files, and the three release editions of the illustrated method books in HTML and PDF. |
| Programs that play and check the methods | The Rust source under `src/`, Cargo build files, the Python tools and tests used for the published checks, and their local dependencies and required inputs. Include the material needed to regenerate the paper's examples, figures and reported tables. |
| Evidence for the results | The three Lean proofs with their build inputs and comparison tools, the cited exhaustive measurements, and the release verification record. For each of the six independent readings, include the exact instruction input, frozen reviewer program, final report and recorded comparison with the author's program. Include the evidence needed to check those reports and the versions of the checkers that produced the cited figures. |
| A way to reproduce and cite the work | An archive README with a route to each paper result, commands, tool versions and expected results. Include the file list with SHA-256 hashes, full tagged commit, measured source identities, citation information and the repository's licence and artwork notices. |

Select evidence by following each published claim to its files. Include any
older input or checker a cited result depends on, with its original identity.
Internal correspondence, superseded experiments, Git history, local build
output and third-party book copies are outside the proposed contents.

At packaging time, inventory the actual paths at the tag and test the resulting
ZIP after extracting it into an empty directory away from the checkout. Follow
the archive README to build the programs and paper, run the reported checks
and compare the results with the paper and the six review records. Record the
final file list, archive size and checksums. The existing release procedure
covers the separate decision to publish and the check of the reserved DOI.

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
