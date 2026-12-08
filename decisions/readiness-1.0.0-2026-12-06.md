# Publication readiness for the proposed 1.0.0 release

Candidate commit `4bb074e3dd86566a24288e73981113f91c2a4140` on
`codex/post-0.8.0`. Runtime source identity `dfb8de021c2f3b69`.
The proposed release covers KRK half-board, KRK quarter-board and KQK Knight
Follow. The intended submission is the paper and its build inputs from the
release tag. The author is Daniel Bächli, independent researcher, Switzerland.
Previous candidates are recorded in this report at `68e7f59c`,
`eb8e54a2`, `d67126a8`, `15be6b06`, `fe823ac1`, `d68ccd24`, `3003ab73`,
`f2059860`, `9dc695da`, `482e8f52`, `84e9cf6a`, `57fb7c9d`, `a13c85eb`,
`bace6557`, `ae7b11df`, `a8c6cbbb`, `a5eae1ef`, `a5c98467`, `0240eefc` and
`2764c062`. The final 8 December Windows build, `2e213f4d`, includes that
day's revisions of the method books and the manuscript. Appendix A contains all three sets of definitions and
instructions. Appendix B contains the three complete games. The paper links
the [whole-method verification of 6 December](whole-method-verification-2026-12-06.md),
which measured the earlier build `443117dacc17f82e`. The
[full check of the final candidate](whole-method-verification-1.0.0-2026-12-08.md)
of 8 December measured this exact candidate. An
[earlier check that day](whole-method-verification-2026-12-08.md) measured
`2764c062`.

## Reviewed playing instructions

| Method document | Reviewed excerpt SHA-256 | Independent reviews |
| --- | --- | --- |
| [KRK half-board](../docs/methods/krk-half-board-method.md) | `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` | [Gemini, 6 December](gemini-krk-half-shared-2026-12-06.md) and [Grok, 2 December](grok-krk-half-shared-2026-12-02.md) |
| [KRK quarter-board](../docs/methods/krk-quarter-board-method.md) | `55b00c597dcf2bd807a68f2779e827535ce62a57a45ea95de8cd220f55789c9d` | [Gemini, 2 December](gemini-krk-quarter-shared-2026-12-02.md) and [Grok, 2 December](grok-krk-quarter-shared-2026-12-02.md) |
| [KQK Knight Follow](../docs/methods/kqk-knight-follow-method.md) | `3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0` | [Gemini, 2 December](gemini-knight-follow-shared-2026-12-02.md) and [Grok, 2 December](grok-knight-follow-shared-2026-12-02.md) |

Daniel approved replacing “Start with the first phase.” with “Start with
phase zero.” in Half-board and Knight Follow on 6 December. Phase zero is
already the first listed phase in both methods. The sentence now names that
phase explicitly. The entry tests, priority, permitted moves and continuations
remain the same. Daniel also approved “Start with phase one.” in Quarter-board,
whose first phase is phase one. Reversing only the starting sentence in each
of the three candidate excerpts yields the corresponding reviewed digest above.

| Method | Candidate excerpt SHA-256 |
| --- | --- |
| KRK half-board | `faa5a4dbcffbc6c11c1e66d1d3b4a99a0a559da42f052f1986d416131c0aa46b` |
| KRK quarter-board | `c16562f50f61695f334b2485b70c1b19ebe65cd4ac9c7335706edb38f8193efd` |
| KQK Knight Follow | `8759a97d727cdb644a9d93b1ce11310393b0370cdc216a91cae72a135b809a12` |

The frozen Half-board selectors from [Gemini](evidence/gemini-krk-half-shared-2026-12-06/workspace/selector.py)
and [Grok](evidence/grok-krk-half-shared-2026-12-02/initial/selector.py)
both check phase zero before Phase one. Both play `1. Rc5` under 0.1 from
`k7/8/K7/1R6/8/8/8/8 w - - 0 1`, the position in which Gemini showed that
starting at Phase one can lead to `1. Rb7` stalemate. The frozen Knight Follow
selectors from [Gemini](evidence/gemini-knight-follow-shared-2026-12-02/initial/selector.py)
and [Grok](evidence/grok-knight-follow-shared-2026-12-02/initial/selector.py)
both begin in phase zero and play `1. Qb7#` under 0.1 from
`k7/8/K7/8/1Q6/8/8/8 w - - 0 1`. The frozen Quarter-board selectors from
[Gemini](evidence/gemini-krk-quarter-shared-2026-12-01/initial/selector.py)
and [Grok](evidence/grok-krk-quarter-shared-2026-12-02/initial/selector.py)
both initialise play at phase one. These checks used the retained selectors
as written. The documented identity of the intended procedure is the basis
for carrying forward the existing exhaustive independent results under the
[publication policy](../publication-readiness.md#gate-decision-and-repeat-checks).

## Candidate files

These SHA-256 hashes are of the bytes stored in Git.

| File | SHA-256 |
| --- | --- |
| [Manuscript source](../paper/paper.tex) | `4bd656747f26e95d87e86954fdd79c0e549b6bc70d093798c9ca9d90e14d4f51` |
| [Bibliography](../paper/references.bib) | `cff2bf7182d0fa43f0d39736d42ff604d78c96f5cf25ea4f3f7ddca308206603` |
| [Paper PDF](../paper/paper.pdf) | `9adaf41c8d43408bf4615b793d9eccf668d845dc1ab721f1e757c113d057974f` |
| [KRK half-board print edition](../docs/methods/book/krk-half-board-method-book.pdf) | `56cf5f6ebcc59a4b31ee88e1050fc961b870646a64acc20abd547dd0ba75da1d` |
| [KRK quarter-board print edition](../docs/methods/book/krk-quarter-board-method-book.pdf) | `83db96615083ccbfe711ed66b7d30acc06bb95fa2a26566b1fed9d7cdf5184e9` |
| [KQK Knight Follow print edition](../docs/methods/book/kqk-knight-follow-method-book.pdf) | `844f6d766e6c49676d629a7db711274cf485fe910ccbc6ec857fa384354c1b66` |
| [KRK half-board overview, panel 2](../paper/figures/krk-half-board-overview-2.pdf) | `ed69215d7e91b8139c8f7fb5c12225ed2f2dd8c819d0faee5588878ffb881aca` |
| [KRK half-board overview, panel 3](../paper/figures/krk-half-board-overview-3.pdf) | `f48d47d31c222c64a9fad750963e10654eff5b4746dcdf3576230b1f15a214fa` |
| [KRK quarter-board overview, panel 2](../paper/figures/krk-quarter-board-overview-2.pdf) | `b72f0e0cc9304ba00880209f7759316117c639c1bae966fe3799d1d9c4d43fd0` |
| [KRK quarter-board overview, panel 3](../paper/figures/krk-quarter-board-overview-3.pdf) | `7c2a968c32a69d4bf5dce521fef98aed0edd3c3d86b4bae9ccbd38d53140b6dc` |
| [KQK Knight Follow overview, panel 2](../paper/figures/kqk-knight-follow-overview-2.pdf) | `50801f16cafdc385d3a0f50ce8b0d940757d12a30ac5d652cab836305f55081d` |
| [KQK Knight Follow overview, panel 3](../paper/figures/kqk-knight-follow-overview-3.pdf) | `8d645bddf6f947ba39281f0e938533db2c6f5015f1d049c64ef5e2aaa7a64529` |
| [KRK quarter-board final board, Appendix B.2](../paper/figures/krk-quarter-board-game-mate.pdf) | `c1e44b19a2ac127bd9a94e2a1e760082d37f1aa420ee8f21a2ed993ee1dd0df4` |

The three method books were rebuilt on Windows from their current HTML
editions. They use A4 and show version 1.0.0 and
8 December 2026. They have 86, 72 and 54 pages and 129, 121 and 82 bookmarks,
respectively. Every bookmark title matches a heading in its HTML edition,
and the bookmark check finds no malformed title. All 1,545 internal PDF
links resolve, including the practice links in both directions. All 11
complete PGNs match the HTML text, including their FEN headers. Each cover
has one copyright line in the bottom margin. The versioned repository links
require a live check after tagging.

On Windows, Edge exported the six revised overview panels on 7 December.
Codex exported the final board of Appendix B.2 there on 8 December; it now
shades the rook's square h6. All 15 regenerated SVGs match the committed artwork after
normalizing line endings. The seven exports embed Segoe UI, with Segoe UI
Bold for the lock-square labels. The Tectonic reading copy is 33 A4 pages,
has 26 bookmarks and 85 internal links, all resolved; the pdfLaTeX build has
87. Table 3 prints `dfb8de021c2f3b69`. Both Quarter-board rare-corner links on
page 23 open the manoeuvre on page 26, and both Half-board trap-mate links
open their respective headings on page 20. Appendix B opens at the foot of
page 30 with a key to the markings of the final boards, and its three games
keep pages 31 to 33. A Tectonic build of the tracked sources has the same
page text as the committed reading copy.

The arXiv source ZIP will be built from the final tag. A test at this
candidate held 20 files: `paper.tex`,
`references.bib`, three generated appendices and fifteen figure PDFs, written
with Python's `zipfile` module in that order, each group sorted by name, all
with the timestamp 8 December 2026 00:00 and permissions 644. The test ZIP
is 245,389 bytes with the SHA-256
`28d03c89621d7a742a7739ff2f31f49f4351936391790814ae20d92106c8dd22`.
It was extracted to an empty directory and built with pdfLaTeX and
BibTeX, producing a 33-page A4 PDF with all 24 references, citations and
cross-references resolved. The [release procedure](../RELEASING.md#after-a-readiness-release-submit-the-paper-to-arxiv)
specifies arXiv category **Logic in Computer Science (`cs.LO`)**, also used by
the [closest formal verification paper cited in the introduction](https://arxiv.org/abs/1801.07528).

## Claim and availability checks

- The result table matches the [full check of the final candidate](whole-method-verification-1.0.0-2026-12-08.md)
  at runtime identity `dfb8de021c2f3b69`, the build Table 3 cites, and the
  [whole-method run of 6 December](whole-method-verification-2026-12-06.md)
  at `443117dacc17f82e`. Removing seven unadopted experiments in `3d0a722b`
  changed the identity. Independent Windows builds of both versions exported
  byte-identical graphs after the identity line for all three published
  methods and the optional Half-board optimization. The check of `2764c062`
  confirmed this for the three published methods against the digests recorded
  on 6 December, and the final check exported graphs with the same digests. The 59 illustrated example PGNs were re-pinned to `3d0a722b`
  in `665c933d`. The Half-board longest example was replaced on 8 December in
  `e2389e95`, with the same pin, by the rank game of the method book.
- `691845d6` removed the experiment label from the Lean results and comparison
  scripts. Codex checked that those source changes were confined to comments
  and docstrings. On 8 December the Half-board and Knight Follow witnesses
  were changed to replay the games printed as a longest defence. The full
  check of the final candidate built all 86 Lean jobs with Lean 4.36.0 and
  repeated the three comparisons by play at runtime identity
  `dfb8de021c2f3b69`, without a difference.
- The candidate includes Daniel's 19-move quarter-board example from
  `6R1/8/8/8/8/2k5/8/3K4 w - - 0 1`, ending `19. Rh6#`. All White moves
  follow the controller graph for `dfb8de021c2f3b69`. The four marked Black
  replies (`1...Kd3`, `2...Ke3`, `8...Kg5`, `11...Kh5`) allow earlier mate
  than another reply against White's fastest play within the method. The
  paper's two diagrams and replayable score agree with the game.
- Publisher records confirm the cited details for [Bramer](https://www.sciencedirect.com/science/article/pii/B9780080268989500115),
  [Bratko](https://www.sciencedirect.com/science/article/abs/pii/0020019078900042),
  [Thompson](https://journals.sagepub.com/doi/10.3233/ICG-1986-9302),
  [Nalimov, Haworth and Heinz](https://journals.sagepub.com/doi/10.3233/ICG-2000-23304),
  [Marić, Janičić and Maliković](https://link.springer.com/chapter/10.1007/978-3-319-21401-6_17)
  and [Guid and colleagues](https://link.springer.com/chapter/10.1007/978-3-642-12993-3_18).
  The [Oxford proceedings](https://www.cs.ox.ac.uk/techreports/oucl/RR-05-02.pdf)
  contain Hurd's paper. The original [Huberman report](https://ftpmirror.your.org/pub/misc/bitsavers/pdf/stanford/Stanford_CS_TR_Collection_2025-12-12/PDF/1968/CS-TR-68-106.pdf#page=2),
  [Bramer thesis](https://oro.open.ac.uk/56945/1/479863.pdf#page=2),
  [Bramer conference paper](https://people.csail.mit.edu/brooks/idocs/IJCAI79vol1.pdf#page=92)
  and [Zuidema report](https://ir.cwi.nl/pub/9479/9479D.pdf) confirm their
  bibliographic details. The [publisher record for Sadikov and Bratko](https://link.springer.com/article/10.1007/s10994-006-6747-7)
  confirms authors, year, volume and pages.
- Daniel made the repository public on 6 December. The unauthenticated
  GitHub API lists the three HTML editions and three PDFs. The earlier print
  editions downloaded anonymously from branch commit `e099b832` matched
  their candidate files byte for byte. The corrected print editions need the
  signed-out check at the `1.0.0` tag.
  Reference [1] gives `10.5281/zenodo.24607246`. On 6 December Daniel showed
  the unpublished Zenodo draft upload 24607246, version 1.0.0, resource type
  Software, with no files and this reserved DOI. It is his only upload. He
  retitled it “Human-Readable Mating Procedures for KRK and KQK: Reference
  Implementation and Verification Artifacts”, the title reference [1] now
  cites. The DOI resolves only after the record is published, as Zenodo
  [registers a reserved DOI on publication](https://help.zenodo.org/docs/deposit/describe-records/reserve-doi/).
  Before publishing it, set its publication date, now 27 November 2026, to
  the release day and add a description.

## Values for the checks after the tag

The release-day review of `c4f3c9a0` listed checks for after the tag, the
archive record and the arXiv preview. Its expected values predate this
candidate. These values replace them:

- `krk_daniel build-id` at the tag prints `dfb8de021c2f3b69`.
- The reading copy `paper/paper.pdf` has 33 pages, 26 bookmarks, 85 internal
  and 54 external link annotations. Its page text, extracted with
  `pdftotext -layout` of Poppler 26.07.0, has the SHA-256
  `12455a7647a1703dbd3010d4df1b2bdf7a57123dcfaf8560c58964e70f14e0e1`.
- The pdfLaTeX build of the 20 arXiv inputs has 33 pages, 26 bookmarks, 87
  internal and 53 external link annotations. One DOI wraps in the reading
  copy and so counts twice there.
- `git diff --stat 4bb074e3 <tag>` shows records and status documents only:
  nothing under `src`, `tools`, `tests` or `docs/methods`, under `proof` only
  its guide `README.md`, under `paper` only its `README.md`, and no change to
  `Cargo.toml` or `Cargo.lock`.

## Remaining decisions and evidence

The local Zenodo archive preflight was assembled from `d68ccd24`. It contains 578 files and is 4,627,022 bytes. Its SHA-256 is
`b43ad83f2b9bd71e793bcf58469a77c3a765492f4a3e410c0b3c9a7d6f4e9a37`.
It includes the paper, all six method-book files, playing instructions,
PGNs, code, proofs and the six independent review records. The three initial
inputs for each review match the packet manifest. The six frozen selectors
match their paired-result hashes, and the archived checker copies match the
recorded checker hashes. A clean extraction matched the file manifest,
including the paper PDF and both formats of all three books. The unpacked TeX
compiled to 32 pages with pdfLaTeX and BibTeX. The Rust source matches the
previous archive preflight, which passed the compile-only check. The deposit
package must be reassembled from the final release tag, which includes the final verification record. Since
`d68ccd24`, the three print editions, the paper source, its bibliography and
the paper PDF have changed. Repeat the preflight on the final tag.

| Area | Status for this candidate |
| --- | --- |
| Gemini review | Accepted for this candidate. Review coverage carries forward for the starting-phase clarification as documented above. |
| Grok review | Accepted for this candidate. Review coverage carries forward for the starting-phase clarification as documented above. |
| Claim scope and manuscript | The pre-release review at `a4b2230e`, closing review of `398a2496` and release-day review of `c4f3c9a0` informed the manuscript. Both required Section 5.3 corrections are applied. The 7 December revisions clarify the attained bounds, the scope of the move guarantees, the reviewers' roles and the procedure's manoeuvres. Section 5 names the starting phases in method order, and the lead-in stays with its list in the Tectonic build. C13 is closed. On 8 December the paper describes the comparisons by their coverage instead of paired-state counts, its build note names only the earlier build and the identical graphs, and the final board of Appendix B.2 shades the whole mating line. A pre-flight check of `fd83e4fd` that day found no required correction for the paper; four of its optional wording points are applied. Daniel then decided its remaining optional points one by one: Appendix B gained a key to the markings of the final boards, written for a reader who may not know chess, and the other three paper points stay as they are. Daniel checked the paper PDF and the three method books, HTML and PDF, visually on 8 December, and the final method books, HTML and PDF, again before approving the candidate. |
| Simplification and instruction clarity | [Gemini's Half-board proposals](gemini-krk-half-shared-2026-12-06.md#geminis-proposals-for-daniels-decision) have recorded decisions. The two potential Half-board instruction improvements from this discussion are in [TASKS.md](../TASKS.md#potential-method-instruction-improvements). |
| Mutual audit of the verification checks | Recorded in the [Codex audit and candidate recheck](codex-verification-checker-audit-2026-12-06.md). The earlier audit findings on duplicate starts and altered Notes were fixed and rechecked. The report gives the limits of the standalone priority check and the results on the retained graphs. |
| Technical verification | The [full check of the final candidate](whole-method-verification-1.0.0-2026-12-08.md) of 8 December passed on this exact candidate at runtime identity `dfb8de021c2f3b69`: the program tests, the evidence harness, the audits, all 27 live checks, the Lean build with its three comparisons by play, the document gates, the three method-book checkers, all 111 example games with the shading of the 56 Black replies in Appendix B, and the paper builds. Its graphs and instruction excerpts have the digests of the earlier checks. The three method-book checkers changed on 8 December, for the new Half-board boards, the full rook lines in Quarter-board, the printed Knight Follow longest defence, the links to each book's longest defence and the Knight Follow practice tip; they are not among the mutually audited verification checks. Commits after the candidate may add records and change status documents only. Before tagging, confirm with `git diff --stat 4bb074e3 <release commit>` that no runtime source, proof, method document, checker, test, method book, paper source, figure or PDF, or package configuration changed. |
| Authorship and publication package | All 24 references are compared with their originals or, where these were not accessible, with the publisher's record; Bramer 1982 and Bratko 1978 were read in Daniel's purchased copies. The paper makes no claim of priority. Pending: archive checks against the final tag. The version-specific DOI is reserved on the Zenodo draft. The archive inventory and preflight builds are recorded above. The author details and AI-assistance statement are in the manuscript. |

**Readiness decision.** On 8 December 2026 Daniel reviewed the final method
books in HTML and PDF, approved the candidate and asked to cut the release.
He noted two layout points and keeps them for 1.0.0; they are in
[TASKS.md](../TASKS.md#potential-method-book-improvements). His decision
covers this candidate, `4bb074e3`, which then passed the full check. Before
publication he named the release “Human-readable mating procedures for KRK
and KQK”, after the paper, in place of the repository title; the changelog
heading and the README link changed, and the unpublished tag was recreated
on the merge commit of that change. The
[publication checklist](../publication-readiness.md) governs tagging and
publication. The [release procedure](../RELEASING.md#publish) governs the
separate checks of the tagged draft and its assets.
