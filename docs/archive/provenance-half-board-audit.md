# Provenance section lifted from the half-board audit

Archived 2026-09-06.  Daniel: the ledger was his own check that he
understood every rule, not a credit system.  That check is done, so the
ownership apparatus is kept as a record and no longer maintained.

## Provenance

**No count over this table is published here.**  The row-by-row search of the
history, and the only provenance counts this project publishes, live in
[docs/provenance-ledger.md](provenance-ledger.md); of the rows below, the ledger
has searched the tighten detail (`6538dd9b`, **Daniel's**).  Every row it has
not reached is *claimed, not established* and is labelled that way rather than
assigned an owner.

That governs the conclusions below the table too.  The entries assigned away
from Daniel — the two corner key applications and the corner-transfer rule with
its priority — have **no introducing record establishing audit ownership**; they
are this audit's reading of what the dictation does and does not cover — a reading, not a record — and the
ledger's settlement rule does not accept that reading as evidence.  An earlier
version of this section stated them categorically while the note above said the
opposite.

| rule | source |
| --- | --- |
| the cage manoeuvre: check, evade, pass | *claimed, not established* — attributed to Daniel on a dictation note, 2026-08-11; the ledger has not searched this row |
| "attacked is attacked" — evade even a defended attacker | *claimed, not established* — attributed to Daniel on a dictation note; the ledger has not searched this row |
| `q6`: advance square attacked → the other end | *claimed, not established* — attributed to Daniel on a dictation note; the ledger has not searched this row |
| `cage-now`: build a cage as soon as one is available | *claimed, not established* — attributed to Daniel on a dictation note; the ledger has not searched this row |
| `tighten`: a strictly smaller cage, ranks before files | *claimed, not established* — attributed to Daniel on a dictation note; the ledger has not searched this row |
| the march goal: the knight square towards the centre | *claimed, not established* — attributed to Daniel on a dictation note, 2026-08-16; the ledger has not searched this row |
| the march approach: Manhattan distance | *claimed, not established* — attributed to Daniel on a dictation note, 2026-08-16; the ledger has not searched this row |
| the king may take the opposition | *claimed, not established* — attributed to Daniel on a dictation note, 2026-08-16 (Daniel dropped Daniel's own earlier ban); the ledger has not searched this row |
| `entry4`: free line → edge → corner → cage | *claimed, not established* — attributed to Daniel on a dictation note; the ledger has not searched this row |
| "further" means Manhattan | *claimed, not established* — attributed to Daniel on a dictation note, 2026-08-17; the ledger has not searched this row |
| rook safety = the rook cannot be **taken** | *claimed, not established* — attributed to Daniel on a dictation note, 2026-08-16; the ledger has not searched this row |
| the entry tie-break: furthest, then nearest the centre, then along the rank | *claimed, not established* — attributed to Daniel on a dictation note, 2026-08-16; the ledger has not searched this row |
| the same keys applied to the orientation and fence choices | Daniel's keys, applied by the audit 2026-08-17 — **extensional no-ops**, 0 moves either way (`QORIENT=idx`, `QFENCETB=0`) |
| the same keys applied to the cage-now and corner-to-corner choices | **claimed, not established** — Daniel has never ruled on these two choice points, and the audit's own reading is not evidence of authorship.  They change 4,020 and 180 moves (`QCCTB=0`, `QCTCTB=0`) |
| "ranks before files" applied to the **tighten** choice | **Daniel's**, dictated 2026-08-11 with the tighten rule itself — commit `6538dd9b` records it as one of two qualifiers of Daniel's that were load-bearing, and records that he accepted its cost in one position "for playability".  It had no control until 2026-08-24; `QTIGHTTB=0` prices it at **6,916 outputs**, 100.0000%, mean 16.383 |
| **the corner-transfer rule itself, and its priority above cage-now** | **claimed, not established** — its introducing commit names no author, and it preempts an available cage in 208 of its 220 roots (a king-protected one in 80), which contradicts Daniel's later instruction to build a cage before any edge or corner trip.  Awaiting Daniel's ruling |
| never stalemate | implied, never dictated |
| *squeeze* | **Daniel's**, dropped by Daniel 2026-08-17 — it decided 0 positions |
| mate is not searched for: the rules produce it | — |

**Three entries are assigned away from Daniel, and all three are *claimed, not
established***: none has an introducing record settling ownership, and the
ledger's settlement rule refuses to settle them on the audit's own reading.  The
count published here has been wrong three times — two until the
corner-transfer rule was admitted, then three; then a sweep on 2026-08-24 priced
the tighten choice's "ranks before files" key, found it had no control, and
wrongly wrote it up as a fourth key assigned away from Daniel.  It is **Daniel's** — commit
`6538dd9b` credits it to Daniel explicitly, along with Daniel's acceptance of
its cost — and adding a control to a key is not the same as discovering who
chose it.  No ownership count is published here any more; the three
entries, each *claimed, not established*, are:

1. **the two corner choice points**, where Daniel's keys were applied by the
   audit to choices he was never shown, worth 4,020 and 180 moves.  Reusing a
   key he chose elsewhere is not provenance for a new choice point.  They are
   labelled "audit-derived key extension" here and in the source until he rules;
   what they replaced was worse — generator order and a hard-coded corner list;
2. **the corner-transfer rule itself**, whose introducing commit names no
   author;
3. **its priority above cage-now**, which preempts an available composed cage in
   208 of its 220 roots (a king-protected one in 80) and so contradicts Daniel's
   later instruction to build a cage before any edge or corner trip;
Applying Daniel's keys at the orientation and fence choices, by contrast, is
bookkeeping: it changes no move, and is not counted among the three.

**Every half-board choice point now has a control** — all **eight**, not the six
an earlier version of this paragraph listed.  Their consultations and switches:
orientation 87,808 (`QORIENT`), tighten 52,540 (`QTIGHTTB`, and `--no-tighten`
for the rule), the rook's end of the fence 12,712 (`QFENCETB`), the march 21,548
(`QAPPROACH`, `QSIDE`, `QTARGET`, `QFILE`), cage-now 82,196 (`QCCTB`,
`--no-cage-now`), corner-to-corner 220 (`QCTCTB`), the entry rook choice 4,944
(**`QPICK`**), and the cage waiting move 1,008 (`QWCTRL`).  All eight report 0
ties as shipped.

*(An earlier version of this list assigned the entry rook choice to `QPASSTB`.
That variable controls Pass attack safety, as this document explains above:
`QPASSTB=0` changes 0 actions and leaves the entry diagnostic at 4,944 / 0, so
it never touched that site.  The live control is `QPICK` — `QPICK=norank`
changes 0 actions but leaves 152 entry choices unresolved, and `QPICK=wk`
changes 928 actions with 280 reported ties, still universal at mean 16.375.
`QTIE=sq` reaches an older raw-square branch that bypasses the diagnostic
entirely and changes 152 actions.  Codex review 12, P1-4.)*

The waiting-move key is the one that had to be *priced* as well as wired, and it
took three attempts to price it honestly:

    QWCTRL=1     0 actions change, 672 choices reported undetermined
    QWCTRL=inv   816 actions change, conversion 17.3228%, mean 9.428, worst 14
    QWCTRL=raw   336 actions change, conversion 99.9840% — 28 roots FAIL

**`QWCTRL=1` is not a deletion**, and the 0 it reports is not a measurement.
`fence_choices` hands `waiting_move` a vector already ordered by distance from
the black king, and the second key is that same quantity — so zeroing the later
comparator leaves the stable sort inheriting the identical preference from the
input.  Nothing is removed.  An earlier version of this section read the 0 as
"deleting the key is free because generation order happens to agree"; the order
was never generation order.

`QWCTRL=raw` suppresses the upstream sort as well, which is the genuine
deletion.  Then the key is not free at all: 336 actions change, **28 roots stop
winning** — 4 direct stalemates and 24 positions from which Black can force one —
and among the roots that still win, mean 16.6227 and worst 35 against 16.3739
and 33.

Two lessons, both paid for: a control that reports 0 is worth nothing until you
have checked it does what its name says; and a tie counter reading "undetermined"
under a partial control is not evidence the choice is undetermined.

And the deeper version of the same question — **is there a choice with no
counter at all**, invisible to both the tie audit and the control audit?  Every
selection site in the half-board path was read.  Three looked like uncounted
choices and none is one:

- the call sites that re-sort `fence_choices`' result by the primary key alone
  are **redundant, not a second choice**: `sort_by_key` is stable in Rust, so
  re-sorting by a coarser key preserves the centre tie-break the closure already
  applied;
- the `distant_opp` forward step is behind a restore flag that is off as
  shipped, and its filters pin the destination to one square anyway — there is
  nothing to choose;
- the `hr(15)` closing step is control-only and does not appear in the shipped
  census.

In the quarter method the same question is answered by construction: every
decision goes through `qbest`, which counts, and the `qrule` census over the
thirteen slots sums to exactly 175,168.

