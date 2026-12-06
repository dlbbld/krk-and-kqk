# Publication readiness for the proposed 1.0.0 release

Candidate commit `ad64c86ed514a45ce5b45b29ac27bbbb1528acfa` on
`codex/post-0.8.0`. Runtime source identity `443117dacc17f82e`.
The proposed release covers KRK half-board, KRK quarter-board and KQK Knight
Follow. The intended submission is the paper and its build inputs from the
release tag. The author is Daniel Bächli, independent researcher, Switzerland.
The previous candidate, `d7c3904c36c5d4b5221eb0e33287c1aa640e1d66`, is
recorded in the version of this report at `68e7f59c`. The revision replaces
the quarter-board example in Appendix D.2 and has the same reviewed
instructions, implementation and method books.

## Reviewed playing instructions

| Method document | Reviewed excerpt SHA-256 | Independent reviews |
| --- | --- | --- |
| [KRK half-board](../docs/methods/krk-half-board-method.md) | `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` | [Gemini, 6 December](gemini-krk-half-shared-2026-12-06.md) and [Grok, 2 December](grok-krk-half-shared-2026-12-02.md) |
| [KRK quarter-board](../docs/methods/krk-quarter-board-method.md) | `55b00c597dcf2bd807a68f2779e82753562a57a45ea95de8cd220f55789c9d` | [Gemini, 2 December](gemini-krk-quarter-shared-2026-12-02.md) and [Grok, 2 December](grok-krk-quarter-shared-2026-12-02.md) |
| [KQK Knight Follow](../docs/methods/kqk-knight-follow-method.md) | `3ae6200cd84cb068bdbd4c0638775f43c6193909f6ec18f28a0b2ee4129f12e0` | [Gemini, 2 December](gemini-knight-follow-shared-2026-12-02.md) and [Grok, 2 December](grok-knight-follow-shared-2026-12-02.md) |

Each digest matches the candidate's extracted playing instructions, the
generated appendix and both review records. The method documents gained
licence lines outside those extracts. The candidate changes the article's
illustrative games and the books' print layout and edition date.

## Candidate files

These SHA-256 hashes are of the bytes stored in Git.

| File | SHA-256 |
| --- | --- |
| [Manuscript source](../paper/paper.tex) | `6ddc549f2a3281277c57248dbe8ad64aa35ead3c50d537629e8f686f83bd7a57` |
| [Bibliography](../paper/references.bib) | `26b46521041cc67bdab8abca54db01bf7588970ace0c145cbd0085fa34dc9517` |
| [Paper PDF](../paper/paper.pdf) | `55eed7b64b8014d42e739ac7cf966d243ab55e413c0d68dfb4e682ea506d067c` |
| [KRK half-board print edition](../output/pdf/krk-half-board-method-book.pdf) | `783d0cb7c914456ee86408b71c42e1f098280be127cb073c8076c22500308e94` |
| [KRK quarter-board print edition](../output/pdf/krk-quarter-board-method-book.pdf) | `40b8d2185cbab51be1d73424c9b300681246e43edc8bf020733b7b8dfdd53c69` |
| [KQK Knight Follow print edition](../output/pdf/kqk-knight-follow-method-book.pdf) | `76241eb3b94bd1f83a76769bd32e981fed1fcace94e91eaf4ae94ec9bf664645` |

The Windows print builds used the books' A4 styles. They show version 1.0.0
and 6 December 2026, and their internal contents links resolve. Their
versioned repository links require a live check after tagging. The paper
builds with Tectonic and with pdfLaTeX and BibTeX. Both builds contain the
three instruction appendices and the three complete game scores.

The local arXiv test ZIP contains 20 files from the candidate commit:
`paper.tex`, `references.bib`, three generated appendices and fifteen figure
PDFs. Its SHA-256 is
`52016c7b1652fd451c8eb990a286fa148e8f2d6805c4ce41229ab299df4871f1`.
The ZIP was extracted to an empty directory and built with pdfLaTeX and
BibTeX, producing a 32-page A4 PDF with all citations and cross-references
resolved. The [release procedure](../RELEASING.md#after-a-readiness-release-submit-the-paper-to-arxiv)
specifies arXiv category **Logic in Computer Science (`cs.LO`)**, also used by
the [closest formal verification paper cited in the introduction](https://arxiv.org/abs/1801.07528).

## Claim and availability checks

- The result table matches the [5 December whole-method run](whole-method-verification-2026-12-05.md).
  A source comparison shows no change under `src/` since that run. The
  canonical instruction excerpts are unchanged. The later Lean build
  verified the addition of the 36-move quarter-board kernel witness.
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
  contain Hurd's paper. The remaining reference checks stay open.
- `gh repo view` confirms that the repository is private. The paper cites
  release-tag links, so reader access requires a publication decision and
  a signed-out link check. Reference [1] gives `10.5281/zenodo.24607246`.
  Confirm it on the 1.0.0 draft record in Zenodo. Zenodo
  [registers a reserved DOI when the record is published](https://help.zenodo.org/docs/deposit/describe-records/reserve-doi/).

## Remaining decisions and evidence

| Area | Status for this candidate |
| --- | --- |
| Gemini review | Pending incorporation in the final readiness decision. The three reviewed excerpts match. |
| Grok review | Pending incorporation in the final readiness decision. The three reviewed excerpts match. |
| Claim scope and manuscript | Pending final review of the 32-page paper and its evidence links. |
| Simplification and instruction clarity | Pending a recorded disposition for the remaining proposals. The half-board review flags “Start with the first phase.” Both implementations start at Phase zero. The review gives `k7/8/K7/1R6/8/8/8/8 w - - 0 1` as a witness: beginning in Phase one allows `1. Rb7`, stalemate. Naming Phase zero explicitly is an open wording proposal. |
| Technical verification | Pending the final candidate record. The [whole-method run](whole-method-verification-2026-12-05.md) used the same runtime identity and agrees with the reviewed excerpts. The [subsequent checks](checks-for-all-three-methods-2026-12-05.md) cover the later Lean witness and build configuration. The [note claims run](note-claims-2026-12-05.md) covers the additional checks. The current Windows compile-only check passed. Native test execution still requires a suitable build environment. |
| Authorship and publication package | Pending final reference checks, archive inventory, and confirmation of the version-specific DOI. The author details and AI-assistance statement are in the manuscript. |

Daniel's readiness decision for the identified candidate is pending. The
[publication checklist](../publication-readiness.md) governs tagging and
publication. The [release procedure](../RELEASING.md#publish) governs the
separate checks of the tagged draft and its assets.
