# Release-day check of the three method books

Use **UltraCode** for one final pass over the three Windows A4 PDFs for
release 1.0.0, dated 7 December 2026. Look for serious defects a reader
could encounter in the finished PDFs that the usual release checks might
miss. Finish with a short verdict per book.

**Scope.** Review the PDFs as delivered. Do not calculate or analyse the
methods, reimplement any method, write selectors or instruction models,
replay the chess games, or recheck the books' claims or computational
guarantees. Carry forward the completed machine checks. Use PDF inspection
tools for navigation, display and text extraction. Ask Daniel before any
work outside this scope.

## Review copy

Use the books at commit `654b5da83b4ee4e94e7f916f02ec7c56f5dc49e1` on
`codex/post-0.8.0`. The three PDFs in `docs/methods/book/` are the review
inputs. Confirm their hashes before starting and use those exact Windows
builds on the iMac.

| Book and PDF filename | A4 pages | Bookmarks | SHA-256 |
| --- | ---: | ---: | --- |
| `krk-half-board-method-book.pdf` | 75 | 124 | `66273b0f59a3ad53ba28bfc7ecf9101d7e4a0f92d1480454d8c115d61955ab2f` |
| `krk-quarter-board-method-book.pdf` | 70 | 115 | `a583638ddc1ee838b747d9e4676d0ad5167e5b751afa67105f20ce3d874ad71d` |
| `kqk-knight-follow-method-book.pdf` | 51 | 78 | `e92c7cf4801c0eee19c83c892f48e5fbebdb0016d49ab5e0a0313f0766e2ad10` |

The Windows build checks already cover the dates, page sizes, bookmark
titles, internal link destinations and formal quotations. The text on every
page matches the preceding PDF editions except for the cover date. The
release checklist handles the live `1.0.0` links once the tag exists.

## Read each PDF once and try a few reader tasks

1. **Look for broken page flow.** Scan every page in order and open suspect
   pages at normal size. Look for missing or repeated material, clipped
   boards, lost glyphs, or a page break that makes it unclear which caption,
   board or continuation goes with a rule. Check one crowded spread per book
   at A4 size, including the outer edge and bottom of the page.
2. **Enter partway through.** Jump directly from the contents or outline to
   a phase, a practice answer and a complete game. Check what actually
   appears in the reader window. A technically valid destination can still
   hide the heading or land on the wrong occurrence of a repeated rule
   name. Try one question-to-answer link and its return link where provided.
3. **Try copying a game score.** Copy a complete PGN from each PDF into
   plain text. Check that the starting-position header and the full printed
   score copy together, without missing lines, page furniture or character
   substitutions that would make the pasted score unusable. This is a
   check of the PDF's text layer.

These are spot checks. Follow up on a concrete anomaly if it prevents
reading, navigation or use. Leave minor wording and cosmetic layout alone.

## Return a verdict

For each book, say **Ready for release**, **Needs a fix**, or **Check
incomplete** for the pinned PDF. For a serious finding, give the book, page,
visible symptom, how to reproduce it, and the smallest proposed fix. Flag
any release blocker promptly. Stop after the three verdicts and the short
list of unresolved release checks. Write the result to
`review-process/review/method-books-654b5da8-release-day-review-2026-12-07.md`,
commit and push the report, and give Daniel the verdicts and link. Keep the
reviewed artifacts frozen.
