# Release-day check of the three method books

Please make one final pass over the three Windows A4 PDFs for release 1.0.0,
dated 7 December 2026. The question is whether a reader can open, navigate,
read and use each book without running into a defect serious enough to hold
the release. Use one review session with a short verdict per book.

## Review copy

Use the books at commit `654b5da83b4ee4e94e7f916f02ec7c56f5dc49e1` on
`codex/post-0.8.0`. They are in `docs/methods/book/`, with each standalone
HTML edition beside its PDF. Confirm the PDF hashes before starting and use
these exact files on the iMac.

| Book and PDF filename | A4 pages | Bookmarks | SHA-256 |
| --- | ---: | ---: | --- |
| `krk-half-board-method-book.pdf` | 75 | 124 | `66273b0f59a3ad53ba28bfc7ecf9101d7e4a0f92d1480454d8c115d61955ab2f` |
| `krk-quarter-board-method-book.pdf` | 70 | 115 | `a583638ddc1ee838b747d9e4676d0ad5167e5b751afa67105f20ce3d874ad71d` |
| `kqk-knight-follow-method-book.pdf` | 51 | 78 | `e92c7cf4801c0eee19c83c892f48e5fbebdb0016d49ab5e0a0313f0766e2ad10` |

Windows Chrome 158 produced the A4 PDFs from the dated HTML. Codex checked
the three covers, all pages at thumbnail scale, bookmark titles after
normalising Chromium's output, and all 1,501 internal PDF link annotations.
The formal quotation checks passed. Extracted page text differs from the
previous print editions only in the cover date. The versioned project links
point to `1.0.0`, with destinations checked against the candidate tree.
Live tag checks follow separately once the tag exists.

## Read each PDF once, in order

1. **Open and orient.** Check the cover date and version, contents and
   outline. Follow a contents link to an illustrated phase, another to
   **The playing instructions**, and one to a complete game or practice.
   Knight Follow puts its contents on page 2. The standalone HTML is the
   reference if a PDF page or target appears incomplete.
2. **Scan the whole book.** Look for missing, duplicated or unreadable
   pages, clipped boards or scores, lost piece symbols, and captions or
   formal instruction blocks that became unusable across a page break.
   Turn to full-size pages where the scan suggests a problem. Include
   diagrams, phase starts, the playing reference, complete game scores,
   practice and answers, and the final pages. Check that the quarter-board
   Phase Three rook-guard tip appears on page 18.
3. **Try the reader's path.** In each book, follow a representative lesson
   caption to its rule, a practice question to its answer and back, and a
   complete-game caption to the playing reference. Inspect the instructions,
   paper and any measurement or PGN links for the intended release path.
   Check each actual target on the pinned tree where applicable. Flag a
   material contradiction only when you can point to the exact text or
   diagram and show how it would mislead a player.

**Scope.** This is a read-only release check of the book artifacts. Carry
forward the prior claims, example and instruction verification. Do not
reimplement a method, write a selector or an instruction model, rerun
full-domain checks, or audit all the claims. Use the existing HTML, formal
instructions and records to resolve a specific suspected defect. Ask Daniel
before widening the task. Small wording preferences and cosmetic layout
differences can wait for a later edition.

## Return a verdict

For each book, say **Ready for release**, **Needs a fix**, or **Check
incomplete** for the pinned PDF. For a serious finding, give the book, page,
visible symptom, how to reproduce it, and the smallest proposed fix. Flag
any release blocker promptly. Stop after the three verdicts and the short
list of unresolved release checks. Write the result to
`review-process/review/method-books-654b5da8-release-day-review-2026-12-07.md`,
commit and push the report, and give Daniel the verdicts and link. Keep the
reviewed artifacts frozen.
