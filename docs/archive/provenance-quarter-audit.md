# Provenance section lifted from the quarter audit

Archived 2026-09-06.  Daniel: the ledger was his own check that he
understood every rule, not a credit system.  That check is done, so the
ownership apparatus is kept as a record and no longer maintained.

## Provenance (rewritten 2026-08-17)

*Superseded twice: the 2026-08-16 table listed rules that are no longer in the
code, and the version before it marked as "unspecified" four things that have
since been measured.  Rules he has dropped are in the tables above, not here.*

**On the introducing-commit standard.**  Review 11 set the rule: name the
introducing commit for every ownership claim, or do not make the claim.  Applied
honestly, this table does not meet it, and saying so is better than implying it
does.

**No count over this table is published here.**  Counting rows of *this* table
would count citations, not history, and an earlier draft blurred the two.  The
history result lives in [docs/provenance-ledger.md](provenance-ledger.md),
which searches row by row with the fields kept separate — physical introduction,
the attribution text in that commit, later ratification, implementation
evolution, dictation note, verdict — and refuses to settle a row on chronology,
on introduction alone, or on this audit asserting its own authorship.

**The ledger has searched 15 atomic claims: 8 `Daniel's`, 0 `unresolved`,
7 `claimed, not established`.**  Every claim this project itself recorded is
now filed as a claim, which is what the ledger's own taxonomy requires.
Those are the only provenance counts this project publishes, and they are
derived there, not here.  Rows of the table below that the ledger has not
reached are labelled *claimed, not established* and are given no owner.

The search keeps finding introducing commits that this table did not cite:
`182cbd4a` (confinement and the mate-in-two waiting rule, both crediting
Daniel), `77505a69` (the smallest-cage setup choice), `e52bb840` (the
nearer-centre setup fallback), `c794d03d` (the Manhattan closing key, crediting
no one) and `977683cc` (the waiting fallthrough, dictated).  Each of the first
three credits Daniel in the commit that introduces the rule.

Two earlier attempts at this count were wrong, and the second was wrong in an
instructive way.  It claimed the waiting-move tie-break was introduced by
`4e5fd0c4`; that commit's **parent already contains the key** — it added the
`QWTIE` control and the instrumentation, not the rule.  The physical
introduction is `977683cc:1851`, `let key = (bm.len(), box_area(nr, bk))`, in
the commit whose message says the method was "encoded from Daniel's dictation,
with every move given reproduced".

That is the distinction this table has repeatedly missed: **a physical
introduction is not ownership evidence**.  Finding where a line first appeared
tells you when, not whose.  `977683cc` introduces the waiting key *inside a
commit that credits the whole implementation to Daniel's dictation*, so it is
evidence against audit ownership if anything.  Their attributions rest on dated dictation notes
in this document and in the chat record, which is weaker evidence — it is what
produced three reversals already.  Treat every unsourced row below as *claimed,
not established*, and resolve them by searching the history before relying on
them.

| rule | source |
| --- | --- |
| the rook is protected by our own king when it comes to rest, outside the five systematic exceptions (74,816 outputs) | **Daniel's** |
| setup: rook to a square our king protects | **Daniel's** |
| setup: of those, the one that cages the black king smallest | **Daniel's**, 2026-08-15 |
| setup: if none cages, the square nearer the centre | **Daniel's**, 2026-08-16 |
| setup fallback: the L route, aimed at Daniel's three squares, **centre-file square first and the two side squares as fallback**, **vertical leg of the L before the horizontal** | **Daniel's**, original dictation — commit `977683cc` encodes it "from Daniel's dictation, with every move given reproduced" and names both orderings; `9b6b2734` calls the same keys "Daniel's stated order" |
| same-line rule: rook and both kings on one line | **Daniel's**, 2026-08-16 |
| cage creation, smallest cage first | **Daniel's**, 2026-08-16 |
| cage = the rook alone shuts the black king in, our king neither inside it nor in the wall | **Daniel's**, 2026-08-16 |
| the shrink: make the cage strictly smaller | **Daniel's** |
| the confined position: our king comes orthogonal, one line beyond the rook | **Daniel's**, 2026-08-17 |
| the waiting move: it is a mate in two — one move back, then mate | **Daniel's**, 2026-08-17 |
| the waiting move: the square leaving the black king fewest squares | **Daniel's** |
| the waiting move: on a tie, the smaller box/cage | **claimed, not established** (`WAITING-BOX-CAGE-TIEBREAK`) — Daniel said "as less squares as possible" and nothing about ordering what that leaves equal; physically introduced in `977683cc:1851` — the dictation-encoding commit, which is evidence *against* audit ownership; `4e5fd0c4` only added the `QWTIE` control.  **Ownership unestablished.**  `QWTIE=box` changes **20** outputs, 8 of them outside every other control |
| the shrink: of the legal shrinks, take the one making the SMALLEST cage | **claimed, not established** (`SHRINK-SMALLEST-CAGE-ORDER`) — Daniel's rule is "make the cage strictly smaller", which is a filter, not an ordering.  `QSHRINKTIE=0` changes **1,000** outputs, all of them outside every other control, and stays universal at mean 21.235.  (Contrast the half-board *tighten*, where Daniel did dictate the ordering — "ranks before files when the number is equal" — in `6538dd9b`) |
| the king never steps onto the line the black king is confined to | **Daniel's** |
| rook safety = the rook cannot be **taken** | **Daniel's**, ratified 2026-08-16 |
| mate in one, ahead of everything | **Daniel's**, ratified 2026-08-17 (*"yes, my order"*) |
| the tie-break: nearest the centre, then the move along the rank | **Daniel's**, ratified 2026-08-17 (*"I agree to play as such"*) |
| setup: on a tie, nearest the rook's current square | **claimed, not established** (ledger) — separates 1,760 of 81,384 decisions (counted by the binary), changes **0** outputs (`QSETUPNEAR=0`) |
| the L route's ordering **between the two side squares** (by distance from the rook) | **claimed, not established** (ledger) — Daniel's dictation names the side squares as the fallback but not which of the two to prefer.  `QLSIDE=rev` isolates exactly that key: **980** outputs, 100.0000%, mean 21.193 |
| the confinement rule's entry test, beyond Daniel's precondition | **claimed, not established** (ledger); the rule itself is **Daniel's**, credited in `182cbd4a`.  The isolating control `QCONFINE=cageonly` changes **88** outputs; `QCONFINE=off` changes 92 but also deletes four moves inside Daniel's own real-cage branch |
| Wait's second way in: the king has no admissible move | **claimed, not established** (ledger) for the unrestricted selector; the fallthrough itself is **Daniel's**, dictated in `977683cc`.  Removing the selector leaves **12** roots with no move (`QWAITSEL=strict`) |
| the king closes in: Chebyshev first | **Daniel's** ("same Chebyshev, opposition wins") |
| …then **Manhattan**, ordering everything that statement leaves equal | **claimed, not established** (ledger) — see below |

**Six live selectors are not established as Daniel's**, and the earlier blanket
claim that every rule was Daniel's is withdrawn.  Each has its own control and
each control's semantics is named.  The ownership itself is **not settled the
other way either**: [docs/provenance-ledger.md](provenance-ledger.md) searched
all six and **none** is established as the audit's: every one is `claimed, not
established` — this project's own records claim them and nothing settles them —
and confinement additionally has a commit crediting the *rule* to Daniel.  Earlier versions of this sentence called all six
audit-authored; the ledger's verdicts replace that label row by row.

| selector | ledger verdict | control | semantics | outputs it moves |
| --- | --- | --- | --- | ---: |
| the **Manhattan closing key** | claimed, not established | `QORD=danielonly` | substitution — Daniel's stated ordering alone | 324, and conversion collapses to 40.8693% |
| the **shrink's smallest-cage key** | claimed, not established | `QSHRINKTIE=0` | deletion of the ordering, Daniel's "strictly smaller" filter kept | 1,000, still 100%, mean 21.235 |
| the **L route's side-to-side ordering** | claimed, not established | `QLSIDE=rev` | substitution, isolated to that one key | 980, still 100%, mean 21.193 |
| the **confinement rule's entry test** | claimed, not established (rule Daniel's) | `QCONFINE=cageonly` | deletion of the EXTENSION only, Daniel's real-cage case kept | 88, still 100%, mean 21.195 |
| the **waiting move's box/cage tie-break** | claimed, not established | `QWTIE=box` | deletion of the ordering | 20, still 100% |
| **Wait's no-admissible-move path** | claimed, not established (fallthrough Daniel's) | `QWAITSEL=strict` | deletion | 12 roots left with no move |

A seventh, the **setup's nearest-the-rook tie-break**, is *claimed, not
established* — the record shows only that Daniel's nearer-the-centre rule
**superseded** it in `e52bb840` — and it **separates 1,760 decisions while
changing 0 baseline actions**, two statements neither of which is "it decides
nothing" (see the setup rule above).

Taken together those six controls change a union of **2,412 of 175,168 actions,
or 1.38%**.

**That is an action-delta figure, and it is not a provenance share.**  This
document has now presented it as one and the label is withdrawn.  Three
different quantities are involved and they are not interchangeable:

| level | what it counts | the shrink key, as an example |
| --- | --- | ---: |
| **action delta** | outputs that change when the control is thrown | 1,000 |
| **narrowing** | decisions where the key distinguishes candidates at all | 2,512 |
| **tie-breaking** | decisions where it separates what the remaining keys leave tied | 504 |
| **authorship** | who supplied the rule | *not a number* |

All three of the first are now emitted by the binary for the shrink; `full`
prints the row.  They differ because a control's delta is suppressed wherever
another, Daniel-authored key independently picks the same move — so the delta is
a *lower* bound on participation, and participation is not ownership at all.

The same gap shows in close-in: Manhattan separates in 2,440 **consultations**
while the rule decides 3,744, and `QORD=danielonly` changes only 324 actions
because Daniel's opposition key and the ratified tie-break remain live.  And in
the setup, the near-rook key separates 1,760 decisions while changing **0**
actions.

So the honest summary is: **these six controls change 2,412 actions between
them**, and the rules they sit in participate in more decisions than that.  How
many of the method's rules are Daniel's is **not answered here at all**, and no
count over this table is published: the row-by-row search and the only
provenance counts live in [docs/provenance-ledger.md](provenance-ledger.md).
None of these numbers settles the ownership question.

### The two corrections behind that number, and what they cost

This figure has been wrong twice, both times in the same way: **a control proves
that a choice matters; it does not establish who made it.**

The first draft said five entries and 72,756 / 41.53%.  Two live selectors were
missing — the shrink's ordering and the waiting move's tie-break — and the
confinement figure came from a control that also deletes four moves inside
Daniel's own rule.  Corrected, that became seven entries and 73,760 / 42.11%.

That was still wrong, and much more seriously.  It counted the L route's target
ordinal (72,076 outputs) and vertical-first legs (47,288) as the audit's on the
strength of the current prose.  The **introducing commit says the opposite**:
`977683cc` encodes the method "from Daniel's dictation, with every move given
reproduced" and names "the square one step along the king's file toward the
centre; two-move L-route, vertically first; side squares as fallback".
`9b6b2734` repeats it as "Daniel's stated order".  Both keys are Daniel's, and
`QLTORD=rev` was never an isolating control anyway — it reverses the whole
target list, so it also reverses the centre-first priority the dictation
records.

What Daniel's dictation does **not** settle is which of the two side squares to
prefer once the centre-file target is unavailable.  That key alone is
`claimed, not established` — `d675fb5` claims it for the audit and nothing
settles it — and `QLSIDE=rev` isolates it: **980 outputs**.

Removing the two L keys and adding the isolated one takes the union from 73,760
actions to **2,412**.  The five non-L controls alone are 1,432 actions, or
0.82%.  Both figures are action deltas; neither is a share of the method's
authorship, and the "42.11% of the method" phrasing the earlier draft used was
wrong twice over — wrong in its components, and wrong in what kind of quantity
it claimed to be.

### Is that union complete?  Every live key now has a control

The 1.38% is only trustworthy if no *further* unsettled key is sitting
somewhere without a switch — which is exactly how the setup's nearest-the-rook
key escaped notice for three reviews.  So every decision point in `quarter()`
was walked and its sort key read against the control list.  The thirteen slots,
their share of the census, and what prices each key:

| slot | decides | keys beyond Daniel's tie-break | controls |
| --- | ---: | --- | --- |
| mate in one | 1,512 | none | `QMATE1` |
| setup: the protected square | 81,384 | cage measure, centre, nearest-the-rook | `QSETUPCAGE`, `QCENTRE`, `QSETUPNEAR` |
| setup fallback: the L route | 72,640 | target ordinal and leg order (Daniel's), side-to-side order **claimed, not established** (`L-ROUTE-SIDE-ORDER`) | `QLTORD`, `QLLEG`, `QLSIDE`, `QLROUTE`, `QLTARGETS` |
| cage creation | 5,964 | smallest cage (Daniel's, 2026-08-16) | `QCREATE`, `QCREATETIE` |
| shrink | 8,712 | the size measure, and the size key **claimed, not established** (`SHRINK-SMALLEST-CAGE-ORDER`) | `QSHRINK`, `QCAGE`, `QSHRINKTIE` |
| the confinement rule | 664 | the rule **Daniel's** (`CONFINEMENT-RULE`); **the entry predicate** **claimed, not established** (`CONFINEMENT-ENTRY-WIDENING`) — it fires on the geometry, not on a proved cage — then Manhattan to the goal square | `QCONFINE=cageonly` isolates the predicate (88 outputs); `QCONFINE=0` / `=off` for the branch |
| close in | 3,744 | Chebyshev, then Manhattan | `QORD` |
| the waiting move | 76 | forcing and squares left (Daniel's), quiet (inert), box/cage key **claimed, not established** (`WAITING-BOX-CAGE-TIEBREAK`) | `QWAITSEL`, `QWTIE` |
| same line | 472 | none | `QSAMELINE` |
| corner finish | 0 | — | `QCORNER=1` (dropped) |
| opposition: which post | 0 | nearest, then rank-before-file | `QOPP=1` (dropped) |
| opposition: the step toward it | 0 | — | `QOPP=1` (dropped) |
| setup: one move to Daniel's three | 0 | — | `QSETUPCAGE=0` (dropped) |

The nine live rows sum to exactly 175,168.  Two keys had no control until this
sweep — cage creation's "smallest cage" and the shrink's size key:

    QCREATETIE=0     928 outputs   100.0000%   mean 21.215
    QSHRINKTIE=0   1,000 outputs   100.0000%   mean 21.235

**Adding a control is not the same as settling ownership.**  This section has
now made that mistake in both directions: first it priced two keys and called
both Daniel's, then a later pass priced the L route's two orderings and called
both the audit's.  The rule that came out of it is to check the **introducing
commit** every time, and to say which commit — a rule this document states and,
outside the four items below, does not yet meet.  See the note above the table.

- the L route's target ordinal and vertical-first leg are **Daniel's** —
  `977683cc` ("encoded from Daniel's dictation, with every move given
  reproduced", naming the centre target, the side fallback and vertical-first)
  and `9b6b2734` ("Daniel's stated order");
- the L route's side-to-side ordering is **claimed, not established**
  (`L-ROUTE-SIDE-ORDER`) — no record PREFERS one side square over the other,
  and `d675fb5` records this project claiming the key for the audit;
- cage creation's smallest-cage key is attributed to **Daniel**, 2026-08-16, on
  the dictation note only; **no introducing commit identified**;
- the shrink's ordering is **claimed, not established** (`SHRINK-SMALLEST-CAGE-ORDER`):
  Daniel's recorded rule is "make the cage strictly smaller", a filter rather
  than an ordering, and the only record that claims the ordering is this
  project's own (`5738b51`), which the settlement rule does not accept;
- the remaining three of the six selectors **do** have introducing commits, all
  three located since: the Manhattan closing key in `c794d03d`, the confinement
  entry widening in `182cbd4a`, and Wait's unrestricted selector in `977683cc`
  (see [docs/provenance-ledger.md](provenance-ledger.md)).  A physical
  introduction settles no ownership — that is the whole point of the settlement
  rule — but it is identified, and this list used to say it was not.

So of the six selectors, **none is established as the audit's** — and the
ledger turns up something stronger: `182cbd4a` credits the confinement rule to
Daniel outright — its section heading names Daniel and dates the dictation to
2026-08-17 — so what remains
arguably the audit's there is only the *geometric broadening* of the entry test,
not the rule.  Two earlier
versions of this section said six and then two; both were wrong.

- the L route's **side-to-side** ordering is a *different row* from the target
  and leg orderings `977683cc` establishes as Daniel's.  No record prefers one
  side square over the other; what does exist is `d675fb5`, this project
  claiming the key for the audit, which is the claim under test and not an
  establishing record;
- the waiting move's box/cage tie-break is introduced by `977683cc` itself, the
  dictation-encoding commit — which does not establish audit ownership either.

None of the six is established as the audit's.  Their ledger verdicts, which
are the authority: `MANHATTAN-CLOSING-KEY` **claimed, not established**;
`SHRINK-SMALLEST-CAGE-ORDER`, `L-ROUTE-SIDE-ORDER`,
`CONFINEMENT-ENTRY-WIDENING`, `WAITING-BOX-CAGE-TIEBREAK` and
`WAIT-UNRESTRICTED-SELECTOR` **claimed, not established** — and of the last pair's parent
rules, `CONFINEMENT-RULE` and `WAIT-FALLTHROUGH` are credited to **Daniel**.
The measurements beside them are exact; the ownership labels come from the
ledger and nowhere else.

The union of the six controls' individual action deltas is **2,412**; thrown
together they change **2,346**.  Neither figure is an authorship share.

One caveat for the future: the dropped opposition rule carries a
*rank-before-file* key that would be audit-authored if Daniel ever restores it —
`QOPP=1` changes 48 moves — and it is not counted here because the rule decides
nothing today.

Everything else that decides a move is **attributed** to Daniel.  Where
[docs/provenance-ledger.md](provenance-ledger.md) has searched the row, that
attribution rests on a commit that credits or ratifies Daniel; where it has not, it
rests on a dated dictation note alone and is *claimed, not established*.  The
ledger says which, row by row; this section publishes no count of its own.  On
2026-08-16 four rules were not Daniel's: mate in one, the "step off the line"
sharpening, the waiting gate and the tie-break; he has since dictated or
ratified all four.  (An earlier version of this sentence stated the attribution
categorically, which the note above the table contradicts.)


### The Manhattan closing key, measured

Daniel said *"same Chebyshev, opposition wins"*.  That is a first key and a
tie-break; it does not say how to order the candidates the tie-break leaves
equal, and the gap was filled with Manhattan distance — `MANHATTAN-CLOSING-KEY`,
`claimed, not established`, claimed for the audit by `4a034919` and `47e7bb4`
and settled by neither.  This document used
to claim the second key merely delivered the first.  Half of that is true — an
opposition square is exactly Chebyshev 2 *and* Manhattan 2, so minimising
Manhattan does take the opposition wherever one exists — but the converse is
false, and the measurement says how false:

    close-in consultations                                 3,800
    Manhattan separates the Chebyshev-tied candidates in   2,440
    no opposition candidate exists at all in               2,768

In most of the positions where Manhattan decides there is no opposition square
for the stated rule to prefer.  And the key is **load-bearing**: the stated
ordering alone (`QORD=danielonly` — Chebyshev, then opposition, with the
tie-break still in place) changes 324 moves, drops the method to **40.8693%**
and leaves **112** closing choices undetermined; without the tie-break as well
(`QORD=danielraw`) it is 16.9534% with **1,848** undetermined.  *(An earlier
version of this paragraph attached the 112 to `danielraw`; it belongs to
`danielonly`.)*

Two further corrections to that diagnostic: the 2,768 "no opposition candidate"
count is a broader population than the separations — it includes 1,240
consultations in which Manhattan does not separate anything — and the counter
itself only reports under the baseline key, because under `QORD=danielonly` and
`danielraw` the field it reads is the opposition boolean rather than Manhattan.

It decides real moves, its ledger verdict is **claimed, not established** (`MANHATTAN-CLOSING-KEY`), and Daniel has not ruled on it.

### Rules dropped or retired, and by whom

| rule | gone | why |
| --- | --- | --- |
| the edge rule — rook and king on an edge, step the rook off | **Daniel**, 2026-08-15 | redundant: deleting it changed 0 of 175,168 moves |
| the checking rook move in `8/8/8/8/8/8/k7/1RK5 w - - 0 1` | **Daniel**, 2026-08-15 | Daniel rejected the checking rook move there because a cage already exists; the game the method now plays from that position is below |
| the shrink acting where there is no cage | **Daniel**, 2026-08-16 | *"we define a cage such that the rook creates the cage only"* |
| the rook-flight rule | agent's, 2026-08-15 | −0.37 points once the box measure was honest |
| "do not stand in your rook's way", and vacating the rook's square | agent's, 2026-08-15 | worth exactly zero |
| setup: "the king goes to the rook", "the rook runs" | audit-forced, retired 2026-08-16 | Daniel's own smallest-cage setup covers those positions |
| the opposition rule | **Daniel**, 2026-08-16 | decided 0 of 175,168 positions |
| "a check is not a shrink" | **Daniel**, 2026-08-16 | impossible for it to matter |
| "the quiet move over the check" | **Daniel**, 2026-08-16 | 0 moves |
| the box discounting a blocked cut | **Daniel**, 2026-08-16 | 0 moves |
| the setup's one-move branch | **Daniel**, 2026-08-16 | fires 0 times |
| "never increase the distance to the black king" | agent's, 2026-08-16 | 0 moves; implied by "closest first" |
| the "step off the line" sharpening | **Daniel**, 2026-08-17 | replaced by Daniel's confinement rule; that rule carried 352 positions until the 2026-08-24 Wait repair rescued them, and is worth length only now |
| the waiting gate as a size threshold | **Daniel**, 2026-08-17 | replaced by Daniel's mate-in-two reading |
| the corner finish | **Daniel**, 2026-08-17 | 0 moves once Daniel's confinement rule arrived |
| "a king move never leaves the rook unguarded" | **Daniel**, 2026-08-17 | stopped carrying, started costing |
| the shrink's cage gate | **Daniel**, 2026-08-17 | 0 moves |

The game from that position, generated and checked:

```
[Event "KRK method - mate in 13 white moves"]
[Site "krk_daniel, exhaustive audit"]
[Round "18"]
[White "the quarter method"]
[Black "the defence that holds out longest"]
[Result "1-0"]
[Annotator "krk_daniel source:24e88f396be758b9 (verified) binary-sha256:d28faa02a0b9c4ff (observed, unverified)"]
[Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/k7/1RK5 w - - 0 1"]

1. Kc2 Ka3 2. Rb2 Ka4 3. Rb3 Ka5 4. Kc3 Ka4 5. Kc4 Ka5 6. Rb4 Ka6 7. Rb5 Ka7 8. Kc5 Ka6 9. Kc6 Ka7 10. Rb6 Ka8 11. Kc7 Ka7 12. Rc6 Ka8 13. Ra6# 1-0
```

The position from the second row of that table, played by the method as Daniel
corrected it:

    [Event "KRK method - mate in 13 white moves"]
    [Site "krk_daniel, exhaustive audit"]
    [Round "18"]
    [White "the quarter method"]
    [Black "the defence that holds out longest"]
    [Result "1-0"]
    [Annotator "krk_daniel source:24e88f396be758b9 (verified) binary-sha256:d28faa02a0b9c4ff (observed, unverified)"]
    [Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
    [Variant "From Position"]
    [SetUp "1"]
    [FEN "8/8/8/8/8/8/k7/1RK5 w - - 0 1"]

    1. Kc2 Ka3 2. Rb2 Ka4 3. Rb3 Ka5 4. Kc3 Ka4 5. Kc4 Ka5 6. Rb4 Ka6 7. Rb5 Ka7 8. Kc5 Ka6 9. Kc6 Ka7 10. Rb6 Ka8 11. Kc7 Ka7 12. Rc6 Ka8 13. Ra6# 1-0

### The position Daniel challenged, closed

    [Event "KRK method - mate in 13 white moves"]
    [Site "krk_daniel, exhaustive audit"]
    [Round "15"]
    [White "the quarter method"]
    [Black "the defence that holds out longest"]
    [Result "1-0"]
    [Annotator "krk_daniel source:24e88f396be758b9 (verified) binary-sha256:d28faa02a0b9c4ff (observed, unverified)"]
    [Opening "flags: --quarter --depth=7 --cut=7 | control flags: (none) | env: (none)"]
    [Variant "From Position"]
    [SetUp "1"]
    [FEN "8/8/8/8/8/8/8/RK1k4 w - - 0 1"]

    1. Ra2 Ke1 2. Rc2 Kd1 3. Kb2 Ke1 4. Kc3 Kd1 5. Kd3 Ke1 6. Rd2 Kf1 7. Re2 Kg1 8. Ke3 Kf1 9. Kf3 Kg1 10. Rf2 Kh1 11. Kg3 Kg1 12. Rf3 Kh1 13. Rf1# 1-0

The first move of that game is unchanged, but no longer for the reason Daniel
rejected.  `qrule`
names the rule and it is **Daniel's same-line rule**: the rook, our king and the
black king all stand on rank 1, which is not a cage, so the rook steps one
square off the shared line, away from the edge the black king is nearer to.  Daniel's
objection was to the justification, and the justification is now Daniel's own — and
as the section above shows, it is the only thing still holding that line.

