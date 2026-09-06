# Review 11 — independent re-review of the Review 10 response

Date: 2026-08-24

Reviewed commit: `5738b51ea8daa493b691f347f5286e24752e883f`
(`Act on Codex review 10: twenty-three findings, twenty-three fixes`), tree
`02cf07da35fd4b8d8e8fd54d271011f0e2d9b2b9`.

The reviewed Linux release binary has SHA-256
`0b80de409b9c15e65315b63a97778eea34cb9e20629ae458552ce6adeeacc32a`.
I reviewed the detached remote head, rebuilt independently, and changed no
implementation or method document. This file is the only review output.

## Verdict

Both shipped controllers remain universal, legal, symmetric and inside the
fifty-move budget. Their action maps are unchanged. The principal numerical
repairs in the response also reproduce.

The response is nevertheless not complete. I found **six P1 findings and four
P2 findings**. Three are evidence-boundary failures:

1. the negative-PGN path accepts a forged no-action claim at a root the
   reconstructed graph proves winning;
2. the same path cannot represent a genuine controller with no-action roots;
3. the published 73,760-action L-route provenance union conflicts with two
   earlier, explicit repository records of Daniel’s dictation.

The last point is fundamental. The number 73,760 is a correct union of seven
*switch deltas*. It is not established as a union of audit-authored choices.
A control proves dependence on a choice; it does not establish who supplied
that choice.

## P1 findings

### P1-1 — a forged no-action probe still creates false negative evidence

`tools/krk_pgn.py:359-368` checks that the child’s `qrule` answer has valid
syntax, a published label, the exact queried FEN and the exact `NO MOVE` action
field. Once those checks pass, `tools/krk_pgn.py:369-379` accepts the negative
record under `--allow-nomate`. It never reconciles the claim with the action map,
the reconstructed values or the reconstructed bad-root set. The graph binding
at `tools/krk_pgn.py:415-424` is reached only for positive records.

Exact adversarial reproduction at root 8,264:

    [FEN "8/8/8/8/8/8/k7/1RK5 w - - 0 1"]

- the controlled child returned the genuine shipped-quarter `allmoves` map;
- the child changed only the genuine `qrule` action field to exact `NO MOVE`,
  retaining a real label and the exact FEN;
- the game stream was a structurally normal immediate negative record:
  `GAME -2`, `NOMOVE`, `END`;
- `krk_pgn.py --quarter --allow-nomate` exited **0** and rendered a shipped
  quarter-method `DOES NOT MATE` artifact.

The independent graph values that root and the genuine action map contains its
White action. This is therefore accepted false evidence, not merely an
unverified caption.

Negative records must be required to start in the reconstructed bad-root set.
A `NOMOVE` marker must additionally agree with a typed no-action entry in the
same action map. A second child mode must not be able to overrule the map that
the wrapper already reconstructed.

### P1-2 — `--allow-nomate` rejects genuine no-action configurations

The inverse boundary is broken too. `allmoves` deliberately serializes an
undefined controller action as `index NONE` at
`src/bin/krk_daniel.rs:3408-3414`. The exact parser at
`tools/krk_graph.py:180-211` accepts only square-to-square actions and calls
every `NONE` row malformed. Its total-map check at
`tools/krk_graph.py:212-216` then reports all such roots missing. The wrapper
adds those errors unconditionally at `tools/krk_pgn.py:217-224`, before the
allow-mode exemption can help.

Independent reproduction:

    printf '8/8/8/8/8/1k6/8/K1R5 w - - 0 1\n' |
      .venv/bin/python tools/krk_pgn.py --daniel --no-entry4 --allow-nomate

The underlying exhaustive result is 170,220 mated, 4,944 no-action failures and
4 loops. The wrapper instead exits nonzero with 4,944 malformed `NONE` records
plus one 170,224-of-175,168 coverage error: **4,945 problems and no artifact**.

The committed harness’s successful `QADVANCE=6` negative example does not cover
this case: that policy retains an action at every root and fails by cycling. The
map format needs an exact no-action record, and the graph needs explicit
no-action failure semantics, without weakening positive-record checks.

### P1-3 — the L-route provenance reversal contradicts the primary history

Current prose says the L route is Daniel’s but both operative orderings are the
audit’s:

- `docs/krk-quarter-method-audit.md:111-124`;
- `docs/for-daniel-l-route-decision.md:5-19`;
- the seven-item ownership union in
  `docs/krk-quarter-method-audit.md:821-843` and
  `docs/for-daniel-open-decisions.md:15-30`.

The repository’s introducing record says otherwise. Commit
`977683cc2c3072c50e532422980736234f72f0ce` states that the method was encoded
from Daniel’s dictation with every supplied move reproduced, then specifies the
centre-file target first, side targets as fallback, and the two-move L route
with the vertical leg first. Its introduced source comment calls the target
sequence Daniel’s order and says the rook moves vertically first. Commit
`9b6b27344f7991cf469dde1f4d7a38a98d21dc05` records the same target sequence
and vertical-first key as Daniel’s stated order and Daniel’s decision. These
records predate the later provenance rewrite and are more specific than its
unsupported assertion that the dictation omitted both choices.

The controls do not repair that conflict:

- `QLLEG=horiz` changes **47,288** actions, but it reverses an explicitly
  recorded Daniel-authored key.
- `QLTORD=rev` changes **72,076** actions, but
  `src/bin/krk_daniel.rs:2264-2274` reverses the entire list: centre target,
  then the two side targets ordered by rook distance. It therefore changes the
  recorded centre-first/fallback priority together with any unrecorded ordering
  between the two side targets. It does not isolate an audit-only choice.
- Their delta sets have union 72,328 and intersection 47,036. Neither set can
  be counted wholesale as audit-authored on the present record.

The seven-switch union is arithmetically **73,760 / 175,168 = 42.108148%**, but
its ownership interpretation is invalid. Excluding both non-isolating L
switches leaves a measured union of 1,432 actions, or 0.817501%, for the five
remaining controls. That is **not** a corrected authorship total because the
side-to-side target ordering remains unisolated.

This needs a history-based provenance correction and, if the side-to-side
ordering really came from the audit, a control that changes only that key. The
source itself still preserves the earlier attribution at
`src/bin/krk_daniel.rs:2264-2300`, while newly added comments at
`src/bin/krk_daniel.rs:2227-2232` assert the opposite. The implementation now
contradicts itself about its own origin.

The L-route packet also remains operationally inconsistent. It correctly says
at `docs/for-daniel-l-route-decision.md:36-40` that `QLROUTE=via` retains both
old orderings as final tie-breaks, then calls the cage-order controller “one
thing to remember” at lines 145-154. That single instruction still does not
reproduce the measured controller whenever its cage score ties.

### P1-4 — most method-specific diagnostics remain optional and transferable

`tools/krk_validate.py:191-223` allowlists all known diagnostic forms, but the
exact-one list at `tools/krk_validate.py:289-308` requires only the common
summary plus close-in/setup for quarter and overlap/cage-now/q6/fence for
half-board. It omits the emitted quarter-rule rows, half-board choice rows,
entry-rook row, cage-waiting row and approach row.

Four independent mutations all exited 0 and reported 400/400:

- delete all nine currently emitted optional quarter rows;
- delete all eight currently emitted optional half-board rows;
- duplicate a quarter diagnostic row;
- append a half-board diagnostic row to quarter output.

Thus the response’s statement that every expected method-specific row is
present exactly once and forbidden under the other method is still false. The
validator can support the published tie/provenance censuses only after it has an
exact per-method schema, including uniqueness and cross-method exclusion for
every emitted row.

### P1-5 — the operative quarter decision documents still mix incompatible controls

The response added the right isolating confinement control, but did not carry
it through the document that asks Daniel to decide:

- `docs/for-daniel-confinement-decision.md:30-44` correctly distinguishes
  `QCONFINE=off` (92 whole-branch action changes) from
  `QCONFINE=cageonly` (88 extension-only action changes).
- `docs/for-daniel-confinement-decision.md:73-109` then compares and aggregates
  the `off` controller as “without the extension,” assigning all 92 outputs to
  the extension.
- `docs/for-daniel-confinement-decision.md:179-183` again says a literal reader
  diverges in 92 positions.
- `docs/krk-quarter-method-audit.md:153-160,816` likewise retains the
  confounded 92-action price in operative analysis/provenance text, despite the
  corrected 88-action row at line 832.

Among the 88 roots whose controller action changes, the isolated `cageonly`
root-value delta, measured as control value minus shipped value, is
`-1×8, 0×8, +13×16, +14×16, +15×32, +16×8` (88 roots). The `off` distribution
has four additional zero-delta roots, producing the stale 92. Those four
actions belong to the dictated real-cage branch, not the extension.

The quarter audit also ends with stale decision state:

- `docs/krk-quarter-method-audit.md:853-855` still calls 41.53% the current
  trustworthy figure;
- `docs/krk-quarter-method-audit.md:990-1001` still says five open items and
  72,756 / 41.53%, contradicting the corrected seven-row table and 73,760 /
  42.11% at lines 821-849;
- `docs/krk-quarter-method-audit.md:1005` assigns the 0.236 mean improvement to
  `QLROUTE=via` alone; exhaustive measurement gives 0.175 for `via` alone, while
  0.236 belongs to `QLROUTE=via QLTARGETS=all`;
- `docs/for-daniel-open-decisions.md:46-57` says six of seven controls cost no
  coverage, although its own `QWAITSEL=strict` row leaves 12 roots with no
  action. Only five of the six non-closing choices in that sentence retain full
  coverage.

These are not harmless historical paragraphs: they are the operative summary
and decision packets. They must use one isolating control and one current
inventory throughout.

### P1-6 — the claimed complete half-board choice sweep omits a live, load-bearing key

`docs/krk-daniel-method-audit.md:191-202` lists eight choice sites. The later
claim “Every half-board choice point now has a control” at lines 436-441 lists
only six, omitting the entry-rook and cage-waiting choices. `QWCTRL` is now
wired into the real waiting selector at `src/bin/krk_daniel.rs:4514-4563`, but
it appears nowhere in either the method document or
`docs/for-daniel-open-decisions.md`.

Independent exhaustive pricing of the omitted control:

- `QWCTRL=1` removes the stated second key, reports **672** choices unresolved
  by the remaining key, and happens to produce the same action map as shipped:
  2,868,188 total White turns, mean 16.373926744611, worst 33.
- `QWCTRL=inv` reverses that key and changes **816** actions. It leaves only
  **30,344 / 175,168 = 17.3228%** winning roots: 144,824 failures comprising
  144,768 pure cycles, 48 forced-stalemate predecessors and 8 direct
  stalemates. Winning-root mean is 9.427629844 and worst is 14.

The key is therefore live and load-bearing even though stable generation order
happens to reproduce it when deleted. Review 10 explicitly required the control
to reach the controller and then be priced before declaring the sweep complete;
only the first half was done.

Two nearby summaries remain wrong as a result of the same incomplete pass:

- `docs/krk-daniel-method-audit.md:214-216` says only cage-now has a cost and
  gives 0.007, while its own current table at lines 139-149 shows nonzero
  cage-now, corner-to-corner and tighten effects; the cage-now delta is
  0.007512787724 and rounds to 0.008.
- `src/bin/krk_daniel.rs:4329-4333` says the ranks-before-files key was applied
  by the audit at tighten, directly contradicting the corrected provenance at
  `docs/krk-daniel-method-audit.md:410-429` and commit `6538dd9b`.

## P2 findings

### P2-7 — the two new executable tests can pass without executing anything

The response says the mode tests now invoke all 703 unordered pairs and the
incompatible method pair. Both tests hard-code
`$CARGO_MANIFEST_DIR/target/release/krk_daniel`, then silently return when that
file is absent:

- `src/bin/krk_daniel.rs:7470-7478`;
- `src/bin/krk_daniel.rs:7494-7499`.

With a clean isolated `CARGO_TARGET_DIR`, `cargo test --bin krk_daniel` reported
9/9 in 0.00 seconds while both executable tests took the early return. The suite
therefore passes vacuously in a normal clean/custom-target run. Use a
test-provided executable path, or fail explicitly when the executable under test
is unavailable.

### P2-8 — the half-board order and cost corrections leave contradictory residue

The published operative order is now Evade, q6, Check, and the measured fence
overlaps support it. Yet the diagnostic description still says “the Check the
published order would propose” at
`src/bin/krk_daniel.rs:1560-1561,3550` and
`tools/krk_validate.py:212-213,268-277`. The old publication proposed Check
first; the current publication does not. `docs/krk-daniel-method-audit.md:247-253`
retains the same stale explanation immediately after saying the list was fixed.

This does not move an action, but it makes the meaning of a required evidence
row false. Rename it as the earlier-order counter, or state the predicate
overlap without attributing it to the current published order.

### P2-9 — the binding language and generated-evidence sweep regressed again

`CLAUDE.md:4-17` prohibits two ambiguous pronoun tokens in documentation,
source comments, replies and commit messages. The four central changed files
contain **15** matches at the reviewed commit, up from **3** at parent
`474becd2`:

| file | reviewed | parent |
| --- | ---: | ---: |
| `docs/review10-brief.md` | 5 | 0 |
| `docs/krk-quarter-method-audit.md` | 4 | 1 |
| `docs/krk-daniel-method-audit.md` | 4 | 1 |
| `src/bin/krk_daniel.rs` | 2 | 1 |

Across tracked `*.md`, `*.py` and `*.rs`, the count rises from 170 to 178. This
directly contradicts the response’s claimed pre-commit sweep.

The complete-generated-PGN rule also remains breached:

- `docs/krk-quarter-method-audit.md:936` gives a concrete two-action comparison
  outside a generated PGN;
- `docs/for-daniel-confinement-decision.md:150-152` asserts the other seven
  two-controller comparisons from FENs plus a command only;
- `docs/for-daniel-l-route-decision.md:84-101` asserts all 16 extreme
  two-controller comparisons while providing only FENs for those cases;
- `tests/evidence_harness.py:306` still hard-codes an action record. It happens
  to equal the generated first record, so the case named “duplicate
  contradictory record” actually tests an identical duplicate.

### P2-10 — nonbaseline depth/cut flags are excluded from artifact identity

The response says any nonbaseline CLI flag creates a modified-method artifact.
`tools/krk_pgn.py:72-75` deliberately filters every `--depth=*` and `--cut=*`
flag out of the variant identity, not only the baseline pair. Consequently
`--quarter --depth=1 --cut=1` keeps the shipped-method White header and reports
`control flags: (none)`, although the raw flags remain visible in `Opening`.

I compared quarter depth/cut 1/1, 6/6, 7/7 and 8/8, and half-board 1/1, 7/7 and
8/8. Their action-map hashes were identical within each method. This is
therefore a literal identity/contract overclaim today, not evidence of a changed
controller being passed as shipped. Either document the exception and why the
flags are inert for these methods, or classify every nonbaseline pair as a
variant as claimed.

## Independently verified successes

### Shipped policy proofs

| method | action-map SHA-256 | records | graph edges | valued / bad | total White turns | mean | worst |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| quarter | `f8b480a92b72102585899463db0b8335b69f038d620e37aaa4adcc7128ae7dbc` | 175,168 | 869,344 | 175,168 / 0 | 3,710,992 | 21.185330654001 | 32 |
| half-board | `a8372db6b47d72ef0459ea10099634d27fad6d7b3ea4ebe09aaedd43193fb99c` | 175,168 | 660,148 | 175,168 / 0 | 2,868,188 | 16.373926744611 | 33 |

For quarter, an independent `qrule` regeneration agreed with every one of the
175,168 actions. Horizontal, vertical and 180-degree covariance each had zero
mismatches. Independent action checks found zero illegal actions, rook captures
or stalemates, and zero violations of the documented cage-create, shrink and q6
geometry invariants.

The evidence harness reports **33/33**. The quarter validator reports 400/400,
longest 32 and maximum halfmove clock 63. The half-board validator reports
400/400, longest 33 and maximum clock 65. `selftest` passes. Rust tests report
9/9, subject to P2-7.

### Repairs that reproduce

- The old positive-record attack against an incomplete/bad graph now rejects at
  ply 1 because reply values are incomplete. P1-1 above is a distinct negative
  claim path.
- Trailing action junk, contradictory duplicate indices and an action from an
  empty source square all reject.
- The exact two-token `qrule` injection rejects with genuine published labels.
- Extra material rejects in the wrapper before child-stream processing.
- An injected direct stalemate produces one direct-stalemate cause and 13
  forced-stalemate predecessors, with none misclassified as loops. The genuine
  Daniel-only closing map retains 103,578 pure loops.
- The ranked-boundary substitution is rejected with one expected root missing
  and one unexpected root present; noncanonical worst-position syntax rejects;
  `--no-herd` is labeled as a modified half-board artifact.
- The branch-name table now covers the full live identifier range.

### Substantive controller controls

The q6 repair is correct. Shipped half-board has 4,420 consultations: 4,420
premise-met, 0 blocked and 0 declined, with zero shipped action changes. Under
`--no-tighten`, 53,424 consultations split 11,284 met, 0 blocked and 42,140
declined; restoring the old gate changes 40,820 actions. The corrected
`--no-herd --no-tighten` graph gives 32,520 wins (18.5650%), 900 no-action roots
and 141,748 loops, mean 11.135 and worst 18. The old gate gives 29,372 wins
(16.7679%), mean 10.772.

`QTRANSFER=0` and `QTRANSFER=after` each change exactly 208 half-board actions,
produce the same action-map SHA-256
`2ec49414235d46b63d703eaf32b81af4ee20a977ee4716c366be6a390d4ab233`,
and remain universal. They reduce total White turns by 248 to 2,867,940, mean
16.372510960906 and worst 33. The response’s transfer measurement is sound.

The corrected quarter controls also reproduce individually:

- `QCONFINE=cageonly`: 88 actions, universal, mean 21.195241139934;
- `QSHRINKTIE=0`: 1,000 actions, universal, mean 21.235499634636;
- `QWTIE=box`: 20 actions, universal, 8 unique to its union contribution;
- `QWAITSEL=strict`: 12 no-action roots;
- `QORD=danielonly`: 324 actions, 71,590 wins, 103,578 loops, 40.8693%;
- `QSTALE=0`: 6,780 wins, 56 stalemates and 168,332 loops.

The current seven-control union and all-controls rows reproduce numerically.
Their experimental measurements are valid; P1-3 and P1-5 concern the ownership
claim and the way those measurements are presented, not the action-map deltas.

## Evidence boundary

The exhaustive graphs prove the two exact shipped deterministic policies at the
reviewed binary hash. They do not prove provenance, make a confounded ablation
isolating, or make optional diagnostics independently true. Likewise, a
validator accepting a controlled child establishes only the checks the
validator actually performs. The findings above keep those boundaries separate
from the verified controller results.
