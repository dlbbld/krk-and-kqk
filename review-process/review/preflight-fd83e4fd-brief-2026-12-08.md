# Pre-flight check of the 1.0.0 paper and method books, 8 December 2026

For Claude Code with **UltraCode**, on Opus 5.5 at effort max (the Fable
allowance resets on 11 December). Prepared by Claude Code on 8 December 2026
at Daniel's request.

## What this is

This is the last look at the release candidate before Daniel's readiness
decision: a pre-flight check, not another review. The paper comes first, the
three method books second.

Earlier results stand: the Astra pre-flight of `99f40851`, the release-day
reviews of the paper (`c4f3c9a0`) and of the method books (`654b5da8`),
Codex's follow-ups and the independent AI reviews by Gemini and Grok. This
check confirms that the changes since then landed cleanly and that nothing is
inconsistent, broken or missing in the copies that will be released.

Claude Code wrote most of today's changes. Record this check as a diagnostic
cross-check, not as an independent AI review.

## What not to do

Recalculate nothing. Do not reimplement or re-derive any method, write no
selector or instruction model, and export no graph. Do not run the
controller, python-chess, an engine, the live checks, the evidence harness,
the Lean build or comparisons, or the book checkers. Do not recompute any
count, bound, mean, permitted move or shading mark. These results are
recorded and were checked several times: the three book checkers reported 0
differences at `f6a43c86`. Take every result from the records. If a number in
the paper or a book disagrees with its record, report the disagreement, not a
recomputation. Do not consult outside sources; the bibliography check is
complete.

Allowed: reading the sources and records, PDF inspection (`pdfinfo`,
`pdftotext`, `pypdf`, page rendering), and the empty-folder pdfLaTeX and
BibTeX build of the paper, because the PDF is what is being checked. Edit
nothing except the report.

Do not reopen decisions recorded in the
[book requirements](../../decisions/development/method-books/method-book-requirements.md),
the [book notes](../../decisions/development/method-books/) or today's
commit messages without a concrete error. This covers the section title
"How to follow the rules", the shared book format and the full amber rook
lines. A wording change in a quoted formal text is a method-document change.
If anything reads as a possible method issue, report it with **Method
correction proposed!** for Daniel's decision.

## The reviewed copy

Commit `fd83e4fdaaf2c445a378573234a32071328dd218` on `codex/post-0.8.0`.
Codex built the PDFs on Windows. Confirm the hashes before starting.

| File | Pages | Bookmarks | SHA-256 |
| --- | ---: | ---: | --- |
| `paper/paper.pdf` | 33 | 26 | `6b51b7d923391449c40bdf5fd8d06b80306151bbd5e62c7e4100b8babce9cb8a` |
| `paper/figures/krk-quarter-board-game-mate.pdf` | 1 | | `c1e44b19a2ac127bd9a94e2a1e760082d37f1aa420ee8f21a2ed993ee1dd0df4` |
| `docs/methods/book/krk-half-board-method-book.pdf` | 86 | 129 | `0b7b80f960281b965f438f6787d734429664018679114fbabab78c59c8ad7c95` |
| `docs/methods/book/krk-quarter-board-method-book.pdf` | 72 | 121 | `416afb5c3449ae116c5366c7d29f73b14c38c7ef7f0ad1a97885ebcce82ab6b7` |
| `docs/methods/book/kqk-knight-follow-method-book.pdf` | 51 | 81 | `db72cfaa42cb0bfb7fa79246f20e4fe8369974c96aac7dbcce2a9f9bb40475ee` |

The page text of the paper (`pdftotext -layout`, Poppler 26.07.0 on macOS)
has the SHA-256 `c7660f120714e2782770cf9aac837a1c4f0b2d2749bf014cd9cf332597ab4bf5`.

## Part 1: the paper (first priority)

1. **Changes since the last pre-flight.** Read `git diff 99f40851 fd83e4fd --
   paper/` and check each change in the rendered PDF:
   - Contributions, item 1: "including explicit mating moves" (the required
     correction of the last pre-flight, `6488753f`).
   - Table 2: first column "Verification check". Section 5.3, the Lean
     paragraph and Section 6 now describe the comparisons by their coverage
     (every permitted White move and every Black reply from every legal
     start, every graph node reached, no difference) instead of paired-state
     counts (`86af8dba`). No paired-state count may remain anywhere in the
     paper. Check that the coverage wording agrees with the six reviewer
     records ("comparison complete", every graph node paired, zero
     differences) and is phrased the same way in all three places.
   - Section 6: the build note now reads that the comparisons of Section 5
     used the earlier build `443117dacc17f82e`, "which exports the same
     three graphs as the cited build apart from the identity line"
     (`40ce54c5`). Table 3 names `dfb8de021c2f3b69`. Check that the two
     identities and the sentence read consistently with the linked
     verification record.
   - Appendix B.2, final board after 19.Rh6#: h6 is now amber, so the whole
     h-file is shaded, as in the method books (`5070ef99`, figure PDF in
     `fd83e4fd`). All three final boards of Appendix B should now shade the
     whole mating line, the mating piece's square included: the eighth rank
     with a8 in B.1, the h-file with h6 in B.2 and the queen's square g2 in
     B.3.
2. **Consistency by reading.** The same figure must read the same everywhere:
   the bounds 37, 36 and 31, the means, the graph nodes, the starting
   positions. Wherever the methods appear together, the order is KRK
   half-board, KRK quarter-board, KQK Knight Follow. Method, section and
   appendix names and the figure and table numbers must match their
   references. No reference may remain to an Appendix C or D.
3. **Links and navigation.** Every internal link and each of the 26
   bookmarks must lead to its target. Every repository link under
   `blob/1.0.0/` or `tree/1.0.0/` must name a path and heading that exist at
   the reviewed commit; check with `git ls-tree` or by reading the file, not
   by fetching. List the links that resolve only once the tag and the Zenodo
   record exist.
4. **The rendered copy.** Look at every page of the committed PDF and of the
   empty-folder pdfLaTeX and BibTeX build of the tracked sources, which is
   the arXiv build. Look for headings stranded at a page foot, lists cut from
   their lead-in, overflowing lines, unreadable figures, wrong colours and
   figures that do not match their captions. Both builds should have 33
   pages.
5. **Front and back matter.** Check the author details, the copyright and
   licence notice, the use-of-AI statement, the chess-piece artwork notice
   and the software reference with its reserved DOI.
6. **Claims.** Each claim must be true where it stands and stated modestly.
   The independent AI reviews are a cross-check, and the title stays
   "Human-Readable". The paper says what the reader learns, plays or
   verifies; how the project got there belongs in the records.

## Part 2: the method books (second priority)

The release-day review of `654b5da8` found all three books ready for
release. Since then they changed as follows (`git log 654b5da8..fd83e4fd --
docs/methods/book/ decisions/development/method-books/`):

- **7 December:** Questions and Answers headings in practice, the half-board
  file game in three stages, arrows ending on the square centre, plum ring
  letters, the quarter-board two-square shrink and the release date.
- **8 December, all three books:**
  - The copyright line, the artwork credit, the feedback invitation and the
    artwork notice form their own section after "Why the method works". It
    has a white page in the HTML and a page of its own in print, with a small
    notice heading.
  - One format for all three books, in HTML and print: margins, text size
    (no smaller print text in half-board), headings, colours, boxes,
    two-board practice rows, the phone layout and the printed table of
    contents.
  - "How this is organized" now keeps only the first-reading tip. A new
    section, **How to follow the rules**, has its own contents entry and
    bookmark. It holds the rule-order paragraph, the rule labels, the exit
    state, the Note, the caption links and "Tip · If you miss a step".
    "Reading the rules" is gone from "How to read the explanations".
  - "Rule labels", not "rule numbers".
- **8 December, half-board only:**
  - The explanation of the L is gone from "Additional diagram markings".
  - The first example board no longer prints its position.
  - Each phase-zero edge case (0.1 and 0.2) shows the whole three-move
    manoeuvre in three boards.
  - The whole-section "How it works" pages look like the other books' boxes.
- **8 December, quarter-board only:**
  - Every mate shades the whole mating line, the rook's square included.
  - The rare corner start rows shade the rook's full line.
  - "Rook already connected" no longer draws the two-by-two cage in green.

Checks:

1. **One format.** Compare the three PDFs side by side and report any visible
   difference in margins, text size, headings, captions, boxes, colours,
   practice layout, the notices page or the table of contents. Two kinds of
   local print fitting are known and deliberate: quarter-board's first
   chapters, and half-board's two one-page appendices. They use tighter line
   spacing, gaps or board sizes to keep a unit on its page. Report them only
   if they look wrong on the page.
2. **Today's changes, as printed.** In each book, read the changes listed
   above in the PDF:
   - the new section and its contents entry and bookmark;
   - the merged text, which must have no repetition and no gap;
   - the notices page;
   - in half-board, the phase-zero edge boards with their captions and the
     restyled "How it works" sections;
   - in quarter-board, the shading of the mates and the rare corner start
     boards.
3. **Page flow.** Scan every page. Look for stranded headings, boxes split
   badly, clipped boards and lost glyphs. Each half-board appendix must
   stay on one page. An "Answers" box can begin at the foot of a page with
   its boards on the next. Note where this happens, without judging it.
4. **Navigation.** Check the contents links, including the new section. Check
   the bookmark titles against the headings; the counts are in the table
   above. Try one question-to-answer link and its return link per book. Copy
   one complete PGN per book from the text layer and check that it pastes
   whole.
5. **A beginner's reading of the changed parts.** Per book, a fresh reader
   gets the PDF only and reads "How this is organized", "How to follow the
   rules" and, in half-board, phase zero. The reader reads and asks, and does
   not compute. Report any place where a beginner would stop or misread.

## How to run it

At most ten agents, on Opus 5.5 at effort max:

- **Paper:** one agent for Part 1 points 1 and 2, one for points 3 to 5 and
  the pdfLaTeX build, and one fresh reader with the PDF only, who reads and
  asks.
- **Books:** one agent per book for Part 2 points 2 to 4, one for point 1
  across the three books, and one fresh reader with the three PDFs only for
  point 5.
- **Verifiers:** two verifiers reproduce every proposed finding from the
  artifact before it enters the report.

Fresh readers use an agent type without project instructions and without
repository access. Hand the agents the groundwork, such as the PDF paths, the
page counts and the diff, rather than letting each rediscover it.

## Verdict and delivery

For the paper, give one verdict for the exact PDF: **go**, **go after the
listed small corrections**, or **no-go** with the reason. For each book, give
**Ready for release**, **Needs a fix** or **Check incomplete**.

Number the findings. For each one give the file, the PDF page, the source
location, the evidence and the smallest fix. Keep optional suggestions apart
from required corrections. Write the report to
`review-process/review/preflight-fd83e4fd-2026-12-08.md`, commit and push only
the report to `codex/post-0.8.0`, and give Daniel the verdicts and the link.
Corrections wait for his decision.
