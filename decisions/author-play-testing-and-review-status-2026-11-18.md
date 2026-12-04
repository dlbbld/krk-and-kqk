# Author play-testing and independent-review status — 2026-11-18

The presentation wording below was superseded later the same day by the
[publication-framing decision](publication-framing-2026-11-18.md). This record
preserves the earlier decision and the still-applicable review-status facts.

Daniel clarified the presentation of the three article methods: KRK
half-board, KRK quarter-board and KQK Knight Follow. This records a claim-scope
and presentation decision, not a new playing rule or a release request.

## Author experience and intended use

Daniel has personally played through the methods and tested their usability.
The blanket description “practical usability has not been tested” wrongly
omits this experience. Use:

> The methods have been play-tested by the author. Broader testing with other
> players has not yet been conducted. Feedback is welcome and may inform
> future versions.

These are proposals for human play, supported by computational verification
over their stated domains and by the author's own practice. Author practice
is experience from one player. No structured protocol, position count,
timing measurements or results from other participants were supplied in this
clarification; none is inferred. It does not establish ease of learning or
playing across a wider audience.

Daniel may invite other players to try the methods, receive feedback and
revise a later version. This is intended future work, not a completed trial
or a new mandatory publication requirement. State the scope in suitable
overview/limitations material rather than repeating a negative disclaimer
on every companion page. Historical review artifacts and release records
retain their original wording.

## Current review inventory

| Method | Gemini | Grok |
| --- | --- | --- |
| KRK half-board | [Complete, 2026-11-18](gemini-krk-half-review-2026-11-18.md), candidate `8cd7d8c8` | [Complete, 2026-11-18](grok-krk-half-review-2026-11-18.md), candidate `737b6eb8`. In progress when this record was written. |
| KRK quarter-board | [Complete, 2026-11-18](gemini-krk-quarter-review-2026-11-18.md), candidate `c9922e39` | [Complete, 2026-11-18](grok-krk-quarter-review-2026-11-18.md), candidate `f3520fc3`. |
| KQK Knight Follow | Complete, 2026-11-18 (`gemini-kqk-knight-follow-review-2026-11-18.md`, removed on 2026-12-04), candidate `db07505a` | Complete, 2026-11-18 (`grok-kqk-knight-follow-review-2026-11-18.md`, removed on 2026-12-04), candidate `063a1e81`. |

Daniel initially understood that both reviewers had finished all three
methods. The local inventory contained the November 11 Grok half-board
instruction-first report and a November 17 high-level report; the earlier
instruction candidate has changes beyond the exit-state clarification.
Daniel then confirmed that a new instruction-first review exists but is
not yet finished. **Leave the overall two-independent-review milestone
pending until that review is completed.** The high-level report is not
substituted for it.

**Update, later on 2026-11-18.** Grok's instruction-first review of KRK
half-board is complete; the table above links its record. Its candidate
`737b6eb8` already has the exit-state clarification, so Grok read the current
wording of that paragraph. Gemini and Grok have now each completed an
instruction-first review of all three article methods. Reconciling the
reviewed versions with the final publication candidate, the other gate items
and Daniel's readiness decision remain open.

Daniel accepts the 2026-11-18 exit-state clarification as preserving the
completed reviews. It describes the position after Black's reply, or
immediately after the phase's prescribed mating White move. It adds no
move, check, priority or continuation. Diffs from Grok's quarter-board and
Knight Follow candidates to the pre-edit branch tip show only this change
in their method documents. Review records retain the exact input versions;
do not say that Grok read the later sentence.

## Presentation follow-up

The standing instructions, publication policy, release procedure, project
overview and paper source now acknowledge author play-testing. The three
active method introductions do likewise. Their companions and the combined
instruction PDF use neutral development footers without the repeated
usability disclaimer. The paper's review-status text identifies the remaining
Grok half-board review. Frozen methods and historical evidence are unchanged.

No release, tag, manuscript submission or general readiness declaration is
authorized here. Completion of the remaining review and the other
exact-candidate publication work remain separate tasks.

## Verification

All three instruction-only exports match their pre-edit bytes; only surrounding
presentation changed. Six instruction-export tests and the documentation
link/dependency gate pass. The three active companions, instruction PDF and
paper PDF were rebuilt; all 78 pages were checked in rendered contact sheets,
with readable first-page inspection. No repeated negative usability footer
remains in these five PDFs. The paper compiled with Tectonic under Ubuntu/WSL.
