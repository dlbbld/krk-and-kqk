# Provenance ledger — who supplied each rule, and what the record says

Five reviews in a row found the ownership counts in the method audits wrong, in
both directions.  The cause was always the same: a count published without a
row-by-row search of the history behind it.  This file is that search, and it is
the **only** place a provenance count in this project comes from.

**Fields, kept separate on purpose.**  Every claim below carries all six; an
empty field is written `—`, never omitted:

| field | meaning |
| --- | --- |
| **introduced** | the commit whose tree first contains the code.  Says *when*, never *whose* |
| **credits** | what the record says about who supplied it — including the introducing commit's own message |
| **ratified** | a **later** commit recording Daniel accepting or dictating it.  Same-commit evidence is `credits`, not this |
| **evolution** | the later commits through which the current executor arrived |
| **note** | a dated dictation note in the audits, with no commit behind it |
| **verdict** | `Daniel's` / `unresolved` / `claimed, not established` |

**Settlement rule.**  A claim is settled only when `credits` or `ratified` names
a person.  A physical introduction settles nothing; neither does chronology; and
neither does an audit document asserting its own authorship — that is the claim
under test, not evidence for it.

**One row per ATOMIC claim.**  Earlier versions bundled several claims into one
row (the L route's targets, its vertical-first leg and its side ordering shared
a row) and recorded the confinement rule twice, so the published total was not
recoverable from the rows.  Each heading below is one claim and appears once.

Every `introduced` cell was located by testing the exact implementing expression
against every historical tree of `src/bin/krk_daniel.rs`, not by `-S` alone:
`-S` reports any change in an expression's occurrence count, and the near-rook
key's expression appears in an unrelated role (`travel +=`) in an earlier
commit, which pointed at the wrong one.

<!-- LEDGER-ROWS-BEGIN -->

## L-ROUTE-TARGETS
- introduced: `977683cc`
- credits: encodes Daniel's dictation and names the centre-first target — **Daniel's**
- ratified: `9b6b2734` — *"Daniel's stated order"*
- evolution: —
- note: —
- verdict: Daniel's

## L-ROUTE-VERTICAL-FIRST
- introduced: `977683cc`
- credits: the same commit names the vertical-first leg as dictated — **Daniel's**
- ratified: `9b6b2734`
- evolution: —
- note: —
- verdict: Daniel's

## L-ROUTE-SIDE-ORDER
- introduced: `977683cc`
- credits: the commit names the side squares as the fallback but says **nothing** about which of the two to prefer
- ratified: —
- evolution: `d675fb5` records this project calling the key *"genuinely the audit's"* in `docs/for-daniel-l-route-decision.md` — a **claim**, and the claim under test
- note: —
- verdict: claimed, not established

## SHRINK-SMALLEST-CAGE-ORDER
- introduced: `977683cc`
- credits: credits the dictation broadly; the ordering *among* legal shrinks is not mentioned
- ratified: —
- evolution: `5738b51` records this project attributing the ordering to the audit in `docs/krk-quarter-method-audit.md` — a **claim**, and the claim under test
- note: —
- verdict: claimed, not established

## WAITING-BOX-CAGE-TIEBREAK
- introduced: `977683cc:1851` — `let key = (bm.len(), box_area(nr, bk))`
- credits: the dictation-encoding commit, which is evidence *against* audit ownership; its message disclaims two other clauses of the waiting rule by name and not this one
- ratified: —
- evolution: `4e5fd0c4` added only the `QWTIE` control; the key was already there; `5738b51` records this project attributing the tie-break to the audit in `docs/krk-quarter-method-audit.md` — a **claim**, and the claim under test
- note: —
- verdict: claimed, not established

## MANHATTAN-CLOSING-KEY
- introduced: `c794d03d` — `let manh = (fx(nk) - fx(bk)).abs() + (fy(nk) - fy(bk)).abs()`
- credits: **nothing**.  That commit credits Daniel's description for three other defects and for the rook-safety waiting pattern it names, and says nothing about the closing order
- ratified: —
- evolution: `4a034919` (this project's response to Codex review 5) *asserts* the key is the audit's and adds `QORD=danielonly` / `QORD=danielraw`; `47e7bb4` records the same attribution in `docs/for-daniel-closing-key-decision.md`
- note: Daniel stated *"same Chebyshev, opposition wins"* — a first key and a tie-break, which do not order what the tie-break leaves equal
- verdict: claimed, not established

## CONFINEMENT-RULE
- introduced: `182cbd4a`
- credits: the commit's section heading names Daniel and dates the dictation to 2026-08-17 — **Daniel's**
- ratified: —
- evolution: —
- note: —
- verdict: Daniel's

## CONFINEMENT-ENTRY-WIDENING
- introduced: `182cbd4a`
- credits: the commit does not discuss the geometric entry test being broader than the rule as stated (128 of 664 roots)
- ratified: —
- evolution: `c82c6ba` and `5738b51` record this project attributing the widened entry test to the audit — a **claim**, and the claim under test
- note: —
- verdict: claimed, not established

## WAIT-FALLTHROUGH
- introduced: `977683cc`
- credits: the commit's summary of the dictated play ends with the waiting move as the last resort — **Daniel's**
- ratified: —
- evolution: `67b834db` added the `forces_mate` gate; `6a512161` added `QWAITSEL=strict`
- note: —
- verdict: Daniel's

## WAIT-UNRESTRICTED-SELECTOR
- introduced: `977683cc` — the selector ranks every safe rook move, qualifying or not
- credits: not disclaimed and not credited; the message names two *other* clauses of the waiting rule as the agent's inference
- ratified: —
- evolution: `67b834db` split qualifying from non-qualifying candidates; `5738b51` records this project attributing Wait's second way in to the audit — a **claim**, and the claim under test
- note: —
- verdict: claimed, not established

## SETUP-SMALLEST-CAGE
- introduced: `77505a69`
- credits: records Daniel asking whether the starting phase was wrong and preferring the smaller cage — **Daniel's**
- ratified: —
- evolution: —
- note: —
- verdict: Daniel's

## SETUP-NEARER-CENTRE
- introduced: `e52bb840`
- credits: *"Daniel's rule: in the setup, when the rook moves to a king-protected square but no such square creates a cage, take the rank nearer the centre"* — **Daniel's**
- ratified: —
- evolution: —
- note: —
- verdict: Daniel's

## SETUP-NEAR-ROOK-TIEBREAK
- introduced: `977683cc` — the setup's **primary** ordering there, `(fx(t) - fx(wr)).abs() + (fy(t) - fy(wr)).abs()`
- credits: the dictation-encoding commit; the dictated text it quotes describes the setup's target and route but not an ordering among protected squares by distance to the rook
- ratified: —
- evolution: `77505a69` puts cage size ahead of it and calls it *"the old distance rule"*; `e52bb840` puts Daniel's centre key ahead, retaining it at lower priority; `67b834db` **asserts** it, stating the key and attributing it to the audit; `6a512161` adds the `QSETUPNEAR` control
- note: —
- verdict: claimed, not established

## MATE-IN-TWO-WAITING-RULE
- introduced: `182cbd4a`
- credits: same commit, dictated — **Daniel's**
- ratified: —
- evolution: `67b834db` made the selector actually execute the stated rule; until then 20 of 76 waiting decisions did not satisfy it
- note: —
- verdict: Daniel's

## TIGHTEN-RANKS-BEFORE-FILES
- introduced: `6538dd9b`
- credits: records two qualifiers as Daniel's own and that Daniel accepted the cost for playability — **Daniel's**
- ratified: —
- evolution: —
- note: —
- verdict: Daniel's

<!-- LEDGER-ROWS-END -->

## Coverage, derived from the rows above and nowhere else

**15 atomic claims searched**, each appearing exactly once:

| verdict | claims |
| --- | ---: |
| Daniel's | 8 |
| unresolved | 0 |
| claimed, not established | 7 |

`SETUP-NEAR-ROOK-TIEBREAK` is `claimed, not established` rather than
`unresolved` for the same reason `MANHATTAN-CLOSING-KEY` is: `67b834db` states
the key and **attributes it to the audit**, which is a recorded claim by this
project about its own work — under the settlement rule above that is the claim
under test, not evidence for it.  A row is `unresolved` only when no record
claims it in either direction.  Review 20's ledger used to file this row as `unresolved`
and so published 8/6/1; the distinction is the ledger's own and is now applied.

The evidence harness parses the rows between the two markers above and fails if
these three numbers do not match what it counts, if any heading repeats, if any
row is missing one of the six fields, **or if any row's verdict contradicts the
settlement rule** — a `Daniel's` row whose `credits` and `ratified` both fail to
name Daniel, a `claimed, not established` row with no recorded claim, an
`unresolved` row that does carry one, or a `ratified` field holding same-commit
evidence.  The previous version's "15 verdict
entries over 13 rows with 2 splits" was not recoverable from the rows: it
counted the confinement rule twice and left the side-order verdict inside a
bundled row.

**These are the only provenance counts this project publishes.**  The two method
audits and the decision packet carry no count of their own tables; any
attribution they list that is not a claim above is *claimed, not established*
and is given no owner.
