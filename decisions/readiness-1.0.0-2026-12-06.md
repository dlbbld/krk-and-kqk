# Publication readiness for the proposed 1.0.0 release

Candidate commit `a5eae1ef496b783af8c3de819287fff238a2fb45` on
`codex/post-0.8.0`. Runtime source identity `443117dacc17f82e`.
The proposed release covers KRK half-board, KRK quarter-board and KQK Knight
Follow. The intended submission is the paper and its build inputs from the
release tag. The author is Daniel Bächli, independent researcher, Switzerland.
Previous candidates are recorded in this report at `68e7f59c`,
`eb8e54a2`, `d67126a8`, `15be6b06`, `fe823ac1`, `d68ccd24`, `3003ab73`,
`f2059860`, `9dc695da`, `482e8f52`, `84e9cf6a`, `57fb7c9d`, `a13c85eb`, `bace6557`, `ae7b11df` and `a8c6cbbb`. The method-book PDFs sit
beside their HTML editions. `3003ab73` corrected the remaining wrapped bookmark titles in the
Quarter-board and Knight Follow print editions. `f2059860` names both
two-move shrinks in the commentary of the Quarter-board game in Appendix D.
`9dc695da` gives reference [1] the title of its Zenodo record. This revision
applies the text corrections of Claude Code's pre-release review of the paper
at `a4b2230e`, with its suggestion to place Table 1 at the top of its page.
That review found no blocker. This revision also removes the draft comment
from `paper.tex` and the internal check notes from `references.bib`, links
the PDF of reference [11] on Matej Guid's homepage, and extends the example
games check to the three games of Appendix D. The chess-piece artwork notice now
precedes the references, and the PDF bookmarks carry the section numbers and
include the unnumbered parts. The appendix headings and bookmarks read
"Appendix A" to "Appendix D". Two related-work sentences now describe Bramer 1982 and
Bratko 1978 as their originals state them; both were checked in Daniel's
purchased copies. The paper links the final
[whole-method verification](whole-method-verification-2026-12-06.md). The arXiv source ZIP is built
from the final candidate.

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
| [Manuscript source](../paper/paper.tex) | `72c16b7d98a267a740540e0965d4984886db68f9e3b63cdcfe5fa9523d8edb10` |
| [Bibliography](../paper/references.bib) | `69ab0c545236e5d3cfb7cbcc118eb583eedacf23fcd864df241797997a5680bd` |
| [Paper PDF](../paper/paper.pdf) | `a9de3a265036a0173a393b97cf81ac9da301754acb42ce6932be6daff139d4c0` |
| [KRK half-board print edition](../docs/methods/book/krk-half-board-method-book.pdf) | `ec42dfdcb68ba0c73e8449f11bbaed24fdc75c725736fe26a05360e4aaec0038` |
| [KRK quarter-board print edition](../docs/methods/book/krk-quarter-board-method-book.pdf) | `d1697582150d50a259d62bd1ceef55f6d41659113658632e9e5ca543dc75a1fc` |
| [KQK Knight Follow print edition](../docs/methods/book/kqk-knight-follow-method-book.pdf) | `bbc796c6d2282fb585be650fbe9077ea52c38c0fb4fd0d1137dfaedfbc16ab3a` |

The Windows print builds used the books' A4 styles. They show version 1.0.0
and 6 December 2026, and their internal contents links resolve. Each first
page has a single copyright line in the bottom margin. Each book keeps its
full CC BY 4.0 notice and artwork credits at the back. Their
versioned repository links require a live check after tagging. The paper
builds with Tectonic and with pdfLaTeX and BibTeX. Both builds contain the
three instruction appendices and the three complete game scores.
The 15 figure PDFs embed only a subset of Segoe UI, flagged for editable
embedding (OS/2 fsType 8), which permits embedding in a distributed
document; checked on 7 December after the figures were redrawn.
The book PDF outline check found 69 doubled titles and three book title
spacing errors. Correcting the titles preserved the outline hierarchy,
page and named destinations, and accessibility tags. That check recognised
only titles written twice in full. The check now requires every title to
equal a heading of the book's HTML edition. It found nine more titles, five in
Quarter-board and four in Knight Follow, where a wrapped heading was repeated
from its first printed line or lost the space at the wrap. Their correction
changed only those titles. The page text, outline levels, destination pages,
named destinations and accessibility tags stayed the same, and the original
bytes remain unchanged before the appended update. Every bookmark title in
the three print editions now equals a heading of its HTML edition. `qpdf
--check` reports one warning for each corrected file, a missing cross-reference
entry for the update's own cross-reference stream, which qpdf describes as
handled correctly by most applications.

The arXiv test ZIP is built from the final candidate after the pre-release
review of the paper. The last test, at `f2059860`, held 20 files: `paper.tex`,
`references.bib`, three generated appendices and fifteen figure PDFs, written
with Python's `zipfile` module in that order, each group sorted by name, all
with the timestamp 6 December 2026 00:00 and permissions 644.
The ZIP was extracted to an empty directory and built with pdfLaTeX and
BibTeX, producing a 32-page A4 PDF with all citations and cross-references
resolved. The [release procedure](../RELEASING.md#after-a-readiness-release-submit-the-paper-to-arxiv)
specifies arXiv category **Logic in Computer Science (`cs.LO`)**, also used by
the [closest formal verification paper cited in the introduction](https://arxiv.org/abs/1801.07528).

## Claim and availability checks

- The result table matches the [final whole-method run](whole-method-verification-2026-12-06.md)
  of 6 December, as it matched the [run of 5 December](whole-method-verification-2026-12-05.md).
  All 17 runtime files are byte-identical to the run at `d1ed7c9a`. The
  runtime digest is `443117dacc17f82e`. The change to the instruction
  excerpts names the already checked starting phase in each method. All
  Lean build inputs match `41da5faa`, which verified the 36-move quarter-board
  kernel witness. The retained graphs independently give the paper's root
  counts, state counts, maxima and rounded means. The three method-book
  graph checks against those exports each reported zero differences.
  The Windows format and compile-only checks passed.
- The candidate includes Daniel's 19-move quarter-board example from
  `6R1/8/8/8/8/2k5/8/3K4 w - - 0 1`, ending `19. Rh6#`. All White moves
  follow the controller graph for `443117dacc17f82e`. The four marked Black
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
`d68ccd24`, the Quarter-board and Knight Follow print editions, the paper
source, its bibliography and the paper PDF have changed; repeat the preflight on the final tag.

| Area | Status for this candidate |
| --- | --- |
| Gemini review | Pending final readiness decision. Review coverage carries forward for the starting-phase clarification as documented above. |
| Grok review | Pending final readiness decision. Review coverage carries forward for the starting-phase clarification as documented above. |
| Claim scope and manuscript | Claude Code's pre-release review at `a4b2230e` found no blocker. Its text corrections are applied. C13 is closed. Section 5.3's statement about the author's decisions agrees with [Gemini's completed Half-board record](gemini-krk-half-shared-2026-12-06.md#findings-on-the-playing-instructions). The [example games check](../tools/checks/example_games_check.py) now covers the three Appendix D games; the [final whole-method run](whole-method-verification-2026-12-06.md) passed it with 111 games, and the paper links that record. The release-branch verification (RELEASING.md step 5) runs it again. |
| Simplification and instruction clarity | [Gemini's Half-board proposals](gemini-krk-half-shared-2026-12-06.md#geminis-proposals-for-daniels-decision) have recorded decisions. The two potential Half-board instruction improvements from this discussion are in [TASKS.md](../TASKS.md#potential-method-instruction-improvements). |
| Mutual audit of the verification checks | Recorded in the [Codex audit and candidate recheck](codex-verification-checker-audit-2026-12-06.md). The earlier audit findings on duplicate starts and altered Notes were fixed and rechecked. The report gives the limits of the standalone priority check and the results on the retained graphs. |
| Technical verification | Passed. The [final whole-method run](whole-method-verification-2026-12-06.md) on a clean checkout of `0bc5bba0` passes every check, with the method surface check after its one-line correction in `c637bd14`. Before tagging, confirm that no runtime source, method document, checker or package configuration changed since `c637bd14`. The quarter-board print edition must be rebuilt for the tip added to its HTML in `bb00c549`. |
| Authorship and publication package | All 24 references are compared with their originals or, where these were not accessible, with the publisher's record; Bramer 1982 and Bratko 1978 were read in Daniel's purchased copies. The paper makes no claim of priority. Pending: archive checks against the final tag. The version-specific DOI is reserved on the Zenodo draft. The archive inventory and preflight builds are recorded above. The author details and AI-assistance statement are in the manuscript. |

Daniel's readiness decision for the identified candidate is pending. The
[publication checklist](../publication-readiness.md) governs tagging and
publication. The [release procedure](../RELEASING.md#publish) governs the
separate checks of the tagged draft and its assets.
