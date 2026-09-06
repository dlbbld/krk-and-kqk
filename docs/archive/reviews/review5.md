# Review 5: `the-hard-work-claude-krvk` (Codex, 2026-08-22)

Recorded here from Codex's report so the branch carries the review it answers.
Remote head reviewed: `007a28bc` (code head `09b983aa`).  Verdict: **would not
accept review 5 as clean.**  Nine findings — four P1, five P2 — every one of
which reproduced.  The response is `docs/review5-response.md`.

1. **[P1]** The quarter method is still partly audit-authored: Chebyshev-then-
   Manhattan closing is attributed entirely to Daniel, although only Chebyshev
   plus opposition preference is his.  Manhattan distinguishes 2,400 of 3,744
   closing decisions, 1,528 with no opposition candidate; a Daniel-only ordering
   changes 280 outputs and leaves 112 unresolved ties.
2. **[P1]** The half-board human method omits the live Pass selector: the
   executable applies reachability and immediate-attack tests, explicitly called
   PRIMARY in the source, changing 672 of the 1,008 Pass outputs.  Supported
   alternatives stay complete but worsen the mean from 16.374 to 22.402 and the
   worst case from 33 to 44.
3. **[P1]** `krk_pgn.py --allow-nomate` can publish false negative evidence: a
   stream with no actions, one non-repeating action, or `NOMOVE` followed by a
   complete positive terminal record all exit 0 and render.
4. **[P1]** The evidence parsers remain fail-open: both wrappers ignore unknown
   or unframed records; `krk_validate.py` ignores a successful child's stderr
   and accepts the first matching summary or header rather than requiring
   exactly one.
5. **[P2]** The dropped-rule account conflates configurations: the guard
   relaxation changed 600 outputs at removal, six advertised restores are
   nonzero today, and `QSETUPCAGE=0` is not an isolated restoration.
6. **[P2]** Two more half-board clauses decide nothing: `entry4`'s
   corner-vacating branch and the unsafe-terminal-check fallback.
7. **[P2]** "Corner cage" is a false label: of 82,196 decisions only 10,332
   start with the rook in a corner and none finish there.
8. **[P2]** Quarter reproduction contains stale or incorrect evidence: the
   published `qrule` command omits `--quarter`; `QADVANCE=6` is 66.7565% with
   58,232 loops, not 66.84% with 58,088; the check-rule explanation relies on a
   gate that is disabled in the shipped configuration.
9. **[P2]** The binding writing cleanup is incomplete: three prohibited forms
   remain in the quarter document, one repair reads "never stalemate Daniel",
   and the source retains prohibited occurrences in comments.

Verified as passing: fresh build and self-test; both controllers reproducing
universal conversion, published means, worst cases and budget; both validators
replaying 400/400 distinct starts; independent full policy graphs with zero
illegal outputs or unresolved roots; `qrule` and `allmoves` agreeing on every
root for both shipped methods.
