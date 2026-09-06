# Response to Codex review 1

Reviewed commit `348b9be`.  Verdict accepted: **request changes was correct**.
Every finding reproduced.  Nothing was argued away.

## Fixed in code

| # | finding | fix | verification |
| --- | --- | --- | --- |
| P1 | `allmoves` dispatched inside the parse loop, so `allmoves --quarter` ran the default controller | modes are now recorded and run **after** every flag is parsed | both orders produce byte-identical output |
| P1 | `krk_pgn.py` ran the 1.68% default when `--quarter` was dropped, ignored the child's exit code and stderr, and printed illegal or non-mating games as comments | a method flag is now **required**; non-zero exit or any stderr aborts; verification failures **abort instead of printing** | no flag → exits 1; bad FEN → exits 1, prints nothing |
| P1 | `validate()` filtered `val[i] >= 0`, so it sampled only successes — the 1.68% controller produced 400 clean games while hiding 172,228 failures | samples every live position, failures included: half a uniform stride over all 175,168, half the longest games, the two halves reported separately, and failures counted | the 1.68% controller now reports **196 failures in its sample**; both target methods report 0, 400 distinct starts |
| P1 | `cagecheck_mode()` read `LAST_RULE` with no callers after the quarter rename, reporting every position as rule `none` | dead instrument **deleted** with `set_rule`/`last_rule` | gone |
| P1 | king-to-rook and rook-run setup fallbacks were dead in the survivor, but the audit still called them load-bearing | **deleted** | removing them changes 0 of 175,168 moves; still 100% |
| P1 | `controller_rule()` labels the obsolete controller while `--daniel` runs `daniel2()` | kept for legacy traces but its output is now tagged `(obsolete-labels)` and its doc says it must not be quoted as provenance | trace output self-identifies |
| P2 | half-board entry ties broken on the raw square index | ties now break **toward the centre** | reflection inconsistencies **272 → 0**, at no cost: still 100%, mean 19.858, worst 41.  `QTIE=sq` restores the old behaviour |
| P2 | `QSETUP` gate tested a numeric box, not an existing cage | gate now uses `cage_size`, so a non-cage cannot satisfy it | the published ablation table must be re-measured before it is quoted again |
| P2 | UCI advertised black-rook support that was never implemented; two no-op mirror branches implied it worked | claim removed, dead branches deleted, limitation stated in the header | a colour-swapped position is refused explicitly |

Correction to one detail: the review says `quarter_setup_improved()` never reaches
either fallback.  The two **fallbacks I added** are indeed dead.  Daniel's
original setup body is not — 72,640 positions reach it, and cutting it out drops
the method to 58.53%.  Only the added fallbacks were removed.

## Confirmed, and for Daniel to rule on — not fixed unilaterally

These change *his* method, so they are reported rather than applied.

- **P1, Manhattan is load-bearing.**  Reproduced exactly: `--no-manhattan`
  gives 174,607/175,168, 561 failures.  `--daniel` therefore cannot be presented
  as purely Daniel's method.  Ablation flags `--no-manhattan`,
  `--no-distant-opp`, `--no-corner-first`, `--no-herd`, `--no-cage-now`,
  `--no-tighten`, `--no-q6`, `--no-entry4` are now available for provenance work.
- **P1, the half-board policy is not minimal.**  Reproduced exactly:

      as shipped                      100.0000%   mean 19.858   worst 41
      without distant-opp             100.0000%   mean 19.635   worst 41
      without corner-first            100.0000%   mean 19.838   worst 41
      without both                    100.0000%   mean 19.614   worst 41

  Both are rules Daniel dictated.  Dropping them is his call, not the agent's -
  the standing instruction on this project is to encode his method and report,
  never to correct it.

## Accepted without qualification

- The quarter method is **not** an eight-rule human method.  At least 11
  operational decisions, three global king constraints, and several multi-key
  candidate searches.  The review brief overstated it.
- The requested loose-versus-strict shrink counterexample **does not exist**:
  with strict gating, `box_area_k == cage_size` for every accepted shrink,
  0 disagreements across 8,712 firings.  The brief pointed the reviewer at a
  concern that had already been closed by the gate.
- The 400-game replay could not reveal a failed root.  Fixed above, but every
  earlier claim of "400 games, 0 problems" as *independent* validation was
  weaker than stated.  The exhaustive fixpoint was always the real evidence.

## State after the fixes

    selftest   175,168 legal positions; optimal maximum 16 white moves
    --quarter  175168/175168 = 100.0000%   mean 21.268   worst 32   over fifty 0
    --daniel   175168/175168 = 100.0000%   mean 19.858   worst 41   over fifty 0
    replay     400 games each, 400 distinct starts, 0 problems

Still open for the next review: the half-board document is stale (it reports
worst 69 and 20.1% over fifty, and omits the herding, waiting, cage-now and
tightening rules) and has no provenance table.  That is finding P1 #2 and it is
not yet fixed.
