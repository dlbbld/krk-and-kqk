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

## Additions by Claude Code at preparation, 7 December

Daniel asked for these on 7 December. They extend the brief above; where
they differ, they govern.

1. **Pinned copy, checked at preparation.** The three PDFs at
   `8ade48ba` are byte-identical to `654b5da8` and have the SHA-256 values in
   the table. Codex's brief covers the PDF as an object well: page flow,
   entry points, copying a game. It does not yet ask whether the books are
   complete and usable as teaching material. Points 3 to 5 add that.
2. **No recalculation.** Take the methods, games, counts, permitted moves,
   shading marks and guarantees as correct. Do not run the controller, a
   graph, python-chess, an engine or any new implementation, and do not
   enumerate positions. A reviewer who reads a board may say that something
   looks wrong to a careful player and why; that is a question for Daniel,
   not a computed finding. Ask Daniel before any computation.
3. **Nothing missing.** Look for the gross omission that every check so far
   could have missed: a rule or manoeuvre step of the playing instructions
   with no lesson, no explanation, no illustration or no practice, for
   example 3.1 quoted in the playing instructions but absent from the phase
   three lesson. Per book, build one table from the outline and the text
   layer: each formal phase and each rule or numbered step against where it
   is quoted in full, explained, illustrated with a board, used in a complete
   game and practised. An empty cell is a finding only where the
   [book requirements](../../decisions/development/method-books/method-book-requirements.md)
   expect that element; say which requirement. Phase titles and rule names
   must read verbatim as in the playing instructions.
4. **Practice, the least tested part.** In each book read every question and
   its answer as a reader would, without computing:
   - Q and A numbering per phase, phase order and part headings as in the
     requirements (line 51); every question has its answer and both links
     work in the PDF.
   - Each question states whose move it is and any stage or pending move the
     reader needs; it asks for White's move or moves.
   - Each answer's label names an existing rule or step with its exact number
     and name, and links to the playing instructions.
   - The moves in the answer text, the solution line and the answer board
     agree with one another, and the answer board shows the question's
     position.
   - The explanation fits the board as printed (squares, pieces, the rule's
     condition as quoted).
   Report any pair that would confuse a reader, with the page.
5. **Three readers, good to go or not.** Daniel finds this view the hardest
   to take himself, so give it explicitly. For each book, read as three
   readers and give one short judgment each, **good to go** or **not good to
   go**, with at most three reasons:
   - a *beginner* who knows the rules of chess and the names of the pieces,
     and wants to learn this mate from the book alone;
   - a *club player* who already mates with king and rook, or king and
     queen, and wants a reliable procedure;
   - an *advanced reader or trainer* who wants to check that the book teaches
     exactly the published method and could teach from it.
   This is a release judgment, not a wish list. "Not good to go" needs a
   concrete place where that reader would get stuck, misread a rule or play
   a move the method does not permit. Minor wording and taste stay out.
6. **How to run it.** Use one clean export of `654b5da8` (or a later commit
   with identical book PDFs) and the PDFs only, as Codex says. A sensible
   size on Opus 5.5 at effort max: per book one agent for Codex's PDF checks
   and points 3 and 4, one for the three readers of point 5, and one
   verifier who reproduces each proposed finding from the PDF; nine agents
   in all. The reader agents get the book PDF and nothing else (agent type
   without project instructions, no repository access) and only read and
   raise questions. The coordinator reproduces every "Needs a fix" before the
   verdict. Do not reopen decisions recorded in the
   [book notes](../../decisions/development/method-books/) or the frozen
   KQK Knight Follow text without a concrete error. A wording change in a
   quoted formal text is a method-document change and needs Daniel's
   explicit agreement.
7. **Report.** Per book: Codex's verdict (**Ready for release**, **Needs a
   fix** or **Check incomplete**), then the three reader judgments, then the
   findings with page, visible symptom, how to reproduce it and the smallest
   fix. Write it to the report path above, commit and push only the report,
   and give Daniel the verdicts and the link. Corrections wait for his
   decision.
