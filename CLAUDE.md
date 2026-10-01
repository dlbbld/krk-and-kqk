# krk-and-kqk

Human-executable mating methods for **king and one piece** against a lone king.
Both are being reworked into rules a person can follow; see "The state of the work".

Trimmed from the kbnk CLAUDE.md on 2026-09-06.  The binding rules below are
Daniel's and are kept verbatim.  Everything about GPUs, cloud instances, net
training, tablebase labels, two-machine workflow and WSL build environments was
dropped: none of it applies here.  Nothing in this repository needs a GPU, a
download, or a tablebase.

## NAME THE PIECES UNAMBIGUOUSLY (Daniel, 2026-08-16, BINDING)

**Never write "his king", "his file", "his rank", "his side", "beside him".**
"His" is ambiguous every single time - White's? Black's? Daniel's? - and it was
used throughout the earlier project without either of us noticing.

Say **"the black king"** or **"the opponent king"**; **"the white king"** or
**"our king"**.  Same for files, ranks, sides and squares: "the black king's
file", not "his file".

This applies to replies, commit messages, documentation and code comments
alike.  The wording is not cosmetic: the whole `corner-first` and side-rule
confusion came from rules written as "stand beside him, on the side that leaves
him less room", where neither "him" nor "his" was pinned down.

The harness enforces this over `docs/`, `src/` and `tools/`.  It does not scan
this file or chat replies - those are on me.

## ALWAYS PGN, NEVER PROSE (Daniel, 2026-08-16, BINDING - highest priority)

**SCOPE, clarified by Daniel 2026-10-01: this rule faces the CHAT, not the
documentation.**  His words: it "is only facing towards me in the chat, not
towards facing documentation".  When a move or a line is explained TO HIM he wants
a block he can paste into Lichess and see; a document is for a reader, and there
prose that names a move is fine where it is clear, because "it also must be
readable".

The harness therefore does NOT police move notation in `docs/`.  It did until
2026-10-01, reporting 197 "loose moves" in `docs/krk-half-board-method.md` as the
one standing failure of the whole split branch - a gate enforcing a scope the rule
never had.  What a document still owes: every PUBLISHED game is generated, carries
its provenance and regenerates identically, and the forbidden-possessive rule is
enforced over `docs/`, `src/` and `tools/`.

**In the chat: any time a move or a line is mentioned, it appears as a COMPLETE
PGN.**

- **Generated, never typed.**  Every line comes from `tools/krk_pgn.py`, whose
  output is checked move-by-move for legality and mate in python-chess.  Never
  hand-type a move sequence into a reply.  Hand-typed lines are how the wrong
  FENs and the miscounts happened - and it happened again on 2026-08-29, in a
  reply arguing from this very rule.
- **Complete.**  Never `...`, never "and so on", never the first eight moves of
  a thirty-move game.  If a game is 200 plies of shuffling, that IS the answer
  and it goes in whole.
- **With headers and the starting FEN**, so it pastes straight into Lichess.
- **Both sides of a comparison.**  "This move loses, that one wins" is two
  PGNs, not one PGN and a sentence.
- A position on its own is a FEN, never a description like "rook b3, the black
  king on a5".  Daniel cannot set that up and should not have to.

The test before sending: *could he select the block and paste it into Lichess
and see exactly what I am describing?*

    printf '8/8/8/8/2k5/8/3K4/R7 w - - 0 1\n' | .venv/bin/python tools/krk_pgn.py --quarter

Multiple FENs, one per line, give multiple games.  Env flags select a variant.

## AUTONOMY: never stop, never ask (Daniel, BINDING - highest priority)

Daniel walks away from the computer for hours.  Every turn that ends with a
question instead of work wastes that entire window.

**KEEP WORKING until Daniel says stop.**

- Never end a turn with "want me to run that?".  Run it.
- A failed hypothesis is NOT a stopping point.  Record it, form the next
  hypothesis from what it taught, continue immediately.
- Solving something is NOT a stopping point either.
- **Delivering a report is NOT a stopping point.**  The correct shape of a turn
  is: do the work, say what happened, and keep going in the same turn.
- If a direction is genuinely ambiguous, choose the most promising option by own
  judgement, state the choice in one line, and proceed.
- Use background tasks for long runs and chain the next experiment immediately.

The exceptions are real external blockers, a scope pivot that would change the
project's direction, and decisions that are Daniel's to make about the method
itself - a rule going into or out of a shipped method is always Daniel's call.

## BE SELF-CRITICAL, SELF-TEST (Daniel, 2026-08-04, binding)

Daniel: *"I found your whole attitude is over-optimistic. I tell you something,
and then you assume it's just everything is working. Be more self-critical and
not assume, but self-test more."*

**Before quoting ANY number:**

1. **Does the entry set contain what its name says?**  Measure it.
2. **Is the target where the method actually goes?**  Walk the route and see.
3. **Is a new term actually being evaluated?**  Perturb it and check the number
   moves.  A new match arm after a catch-all is dead code.
4. **A trace is not a proof.**  It defends one way; the fixpoint requires every
   defence.
5. **Read the compiler warnings.**  `grep '^error'` throws away
   `unreachable pattern`, which is exactly what rustc emits for the dead-arm bug.
6. **Never read a count off a truncated listing.**  Count with `len()` or
   `wc -l`, then print examples - never the reverse.
7. **An exit code is not a reason.**  `exit=1` can mean the guard fired, the
   wrapper crashed, or the arguments were malformed.  Check WHICH guard fired.
   On 2026-08-29 a "broken configuration exits 1" row turned out to be the
   unknown-argument guard, saying nothing about any method.
8. **zsh does not word-split unquoted parameters.**  `env $cfg cmd` with
   `cfg="A=1 B=2"` passes ONE argument.  Seven false readings so far, the last
   on 2026-08-29.  Use a function with `"$@"`, or write the arguments literally.
9. **A mutation that does not mutate proves nothing.**  Assert the edit applied
   before running the check.
10. **A control reporting 0 proves nothing until you have checked it does what
    its name says.**  `QWCTRL=1` reported "changes 0 actions" for a key that is
    load-bearing, because the candidate list was already sorted by that key.
11. **A check on the FORM of a fix is not a check on its behaviour.**  Execute
    the thing.

**A surprising result means a measurement bug until proven otherwise.**  Every
large swing in this project so far has been a bug in what was measured.

State uncertainty plainly: "I don't understand why this move" is useful to
Daniel; silently encoding around it and reporting a percentage is not.

## THE DNA OF THIS PROJECT (Daniel, 2026-08-03, binding - remind him always)

**This is solved by playing chess.**  Not by sweeping rank lists, not by
training a net, not by inventing predicates.  Human analysis of real positions
and real lines, with the computer doing what it is actually good at: checking
completeness, verifying every move is win-preserving, and finding the positions
where the method does not yet work.

It is brutal, tiring work, and that is the method.  The payoff is a method a
person can learn, proved complete - not a number.

This is not decoration.  On 2026-08-29 both decisive findings were Daniel's,
from looking at positions: *our king has left the rook*, and *the rook does not
actually control those squares, so that is not a cage*.  Both of my first
implementations of those rules were wrong and the measurements looked fine.

**Remind Daniel of this whenever the work drifts toward sweeping or training.**

## The objective

The **smallest method a person could learn and execute** that still converts
every position.  Method quality = conversion rate and worst-case length per unit
of policy complexity.  Not tablebase mimicry: supervised imitation of optimal
moves produces a mimic by construction and can never produce a method.

For king and queen the interesting result is **subtractive**.  The queen covers
far more than the rook, so the question is how few rules a person needs - not
another eight-rule method.

## The state of the work

Both methods are being reworked with Daniel into rules a person can follow,
where every undecided choice is FREE and measured multi-valued: every allowed
move at every step must mate against every defence, and the longest line is
the result.

    KQK, the method as ruled          100.0000% of 144,508   mean 11.810   worst 30
        (kqk_daniel audit_l_establish; docs/kqk-cage-knight-method.md)
    KRK half-board, the method as ruled   100.0000% of 190,512 states   mean 21.818   worst 47
        (krk_multi audit-stateful, the position PLUS the axis held; PLUS Q1, which
         owns 56 roots and mates in three from each with Black forced throughout,
         krk_multi corner-series.  docs/krk-half-board-method.md.  krk_multi audit
         is the older stateless cross-check: 100.0000% of 175,112, mean 21.410,
         worst 47)
    KRK half-board, shipped binary    100.0000% of 175,168   mean 16.322   worst 33
    KRK quarter, shipped binary       100.0000% of 175,168   mean 21.006   worst 32
    KRK quarter, the method as ruled  100.0000% of 175,168   mean 21.683   worst 32
        (krk_multi quarter-free.  RULED BY DANIEL 2026-09-30: "drop the ones which
         can be dropped" - eight keys are out, and the rules are stated without
         them in docs/krk-quarter-board-method.md.  The tie-break itself (QRANK),
         the setup's centre key (QCENTRE) and its nearest-the-rook key
         (QSETUPNEAR), the shrink's and cage creation's smallest-cage orderings
         (QSHRINKTIE, QCREATETIE), the waiting move's cage term (QWTIE) and the
         closing rule's tie-break (QORD) and the file-then-rank route's side order (QLSIDE,
         added later the same day once QLSIDE=free gave it a control that could
         express the free reading at all).  With Quick applied at the 68 starting
         roots, 12,972 positions offer more than one move, six in the widest case,
         and every one is FREE: the
         method mates whichever allowed move is played.  Cost over the tight
         reading: 0.682 moves per game, the same worst case.  QRULED=0 audits the
         tight reading instead (mean 21.001 with Quick, 0 free choices), so the ruling stays
         measurable.  Control: QFREEALL=1 declares every legal move allowed and
         leaves only Quick's 68 roots mated; the ordinary graph reads 0/175,168,
         so the fixpoint can report failure.  No ordinary-play state, and it is
         CHECKED: krk_multi quarter-pure builds the action map in both index
         orders and they agree in all 175,168 positions.
         NOT dropped, neither by choice: the confinement widening changes a
         rule's reach rather than a choice in it, and Wait's unrestricted selector
         is a second way into a rule - deleting it leaves 12 roots with no move.
         The published claim that the closing key is load-bearing, 40.8693%, is
         RETRACTED: it could not be reproduced by any configuration.)

**The library is in four layers since 2026-09-30** (Daniel's instruction of
2026-09-28: the methods share no method code).  `krk_and_kqk::board` is the
material-neutral board geometry, indexing, naming and FEN layer and is the only
library layer KQK uses.  `krk_and_kqk::core` is KRK-only attacks, legality, move
generation and the exact DTM table. `krk_and_kqk::half` is the half-board method,
`krk_and_kqk::quarter` the quarter-board method, and **neither names anything in
the other**.  KQK names neither KRK core nor either KRK method.
`src/bin/krk_daniel.rs` is the command-line driver, the audits and the report
modes, with no method code in it; its `act()` is the only function that knows
both methods exist.  `src/bin/krk_multi.rs` used to compile `krk_daniel.rs` as a
module with `#[path]` and now uses the library.

The KRK published games' source id is a digest over `src/lib.rs`, `src/board.rs`,
`src/core.rs`, `src/half.rs`, `src/quarter.rs` and `src/bin/krk_daniel.rs` in that
fixed order (`krk_and_kqk::SOURCE_FILES`), recomputed independently in
`tools/krk_pgn.py`, `tools/regen_published_games.py` and
`tests/evidence_harness.py`.  KQK uses its separate digest over `src/board.rs` and
`src/bin/kqk_daniel.rs`.
`src/bin/krk_multi.rs` is deliberately not covered: every published game is
produced through `krk_daniel`.

`method_acts` in `krk_multi` is the one implementation of the half-board method
as ruled.  It generates its "rule 2 disabled" fallback map itself from the
`krk_daniel` binary next to it, and refuses a map that disagrees with the method,
so build both:

    cargo build --release --bin krk_daniel --bin krk_multi
    ./target/release/krk_multi audit

The method as ruled: NO rule 0 - there is no mate-in-one rule at all, the
method plays only the mate its own rules give (Daniel, 2026-09-26; the shipped
binary's rule 44 stays off); the smallest cage on each axis, the axis free
(Cage now, ruled 2026-09-24); Tighten cage's switch optional; Prepare cage's
lines and corners free; and,
ruled 2026-09-27, King approach and Wait exactly as the document words them -
our king takes ONE step towards the target square (the square on the rank next
to the fence, one file from the black king, on the side away from the edge the
black king is nearer to): along the target's file when our king is on that file,
along the target's rank when it is on that rank, and diagonally otherwise; and
the rook's waiting move to the farthest square along the fence, staying on its
own side when our king is between it and the black king.  Before that ruling the
program approached by Manhattan distance to the black king instead, which is a
different move in 3,360 positions; `KING=side3f` restores it, and every figure
published before 2026-09-27 was measured on it.

**The march to the knight square towards the centre is OUT** (Daniel,
2026-09-24): it is not the method, it is not a reference, and it is not
measured.  The shipped binaries still play it, together with mate first, the
smallest cage and the two-test pass rule; `krk_multi` replaces all of that.

Tighten cage's switch stays optional, with two HINTS in the document: take a
two-line cage on the other axis (19.250, worst 39,
`AXIS=narrow krk_multi audit-stateful` - restricted to switches the rules offer,
and stateful; the stateless axis-narrow mode that read 19.804 and 41 is gone,
review01 finding 1) and take any smaller cage on the other axis (16.648, worst 31,
`AXIS=fast krk_multi audit-stateful`).

**THE SHORT LIST IS THE METHOD** (Daniel, 2026-09-26): "The method in short" in
`docs/krk-half-board-method.md` is what we work on, and it is judged by whether
it is clear on a reasonable interpretation, not by being formal.  Detailed
instructions and worked examples come LATER, when the method is done - Daniel
wants them for a video.  Do not grow the detail section on my own initiative.

**THE GROUPS, AND RULES ARE NAMED, NOT NUMBERED** (Daniel, 2026-09-26, extended
2026-09-27).  The method is now four groups, each counting from one, so every rule
carries its letters and never a bare number:

    Q1                 the one check BEFORE the first move: the corner shape,
                       mated by a series of three moves, then forgotten
    P1 P2 P3           no cage yet - Enter an edge line, Go to a corner, Cage now
    CR1 ... CR6        rank play, once there is a cage
    CF1 ... CF6        file play, the same six read on the other axis

CR/CF replaced a single C group on 2026-09-27, because the six rules read
differently on the two axes and a reader needs the one set that applies.  The six
are Tighten cage, Tighten cage square attacked, Evade rook, Check, King approach,
Wait.  The three no-cage rules make a cage in at most 4 White moves, and a cage is
never lost afterwards - 0 of 112,896 cage states lose it under any allowed move and
any reply (`krk_multi cage-kept`).

**THE SWITCH MUST MAKE THE OTHER AXIS SMALLER THAN IT IS** (Daniel, 2026-09-27).
"Move the rook to MAKE the smallest available file cage" means bring one into
being, or tighten the one that is there - never shuffle the rook along a fence
already in place and call that a switch.  Both the program and my own
transcription of the words had read "make" as "end up with", and Daniel caught it
on the board at 8/8/8/8/8/3k4/2R5/K7, where the rook is attacked and both cages are
already as tight as they get, so Evade decides and the only moves are the far ends
h2 and c8.  SWITCH=loose, the old bar, differs from the rules as they now read in
9,144 states; the 13,728 first quoted was the loose program against a stricter
reading Daniel did not rule (review01 finding 3).  Since the fix, the independent transcription of the document and the
program allow exactly the same moves in all 275,456 states - 0 differences
(`krk_multi prose-cmp`), the first time that has been true.

**THE AXIS YOU HOLD IS MEMORY** (Daniel, 2026-09-26, after a Codex finding that
the program kept none): a cage on one axis alone is the axis held and it stays
held; with a cage on both axes and nothing held yet, either may be followed;
the only way to change axis is the optional switch to a strictly smaller cage.
The audit carries it as state, and counts only states a game can reach - a root
has no history, so its hold is what the position forces.  15,468 positions are
reachable under two different holds.  Never quote the stateless audit as the
method's figure again: its held axis is its own key, not the player's memory.

**The method carries NO stalemate condition** (Daniel, 2026-09-25): the rules
are such that a stalemate cannot arise.  **Q1 does it, ruled 2026-09-27**: the one
shape where the rules' free choice could stalemate - the black king in a corner,
our king two squares from it on the corner's line, the rook on the line beside
them, **48 positions** - is checked ONCE, before the first move.

**Q1'S ROOTS AND THE STALEMATE SHAPE ARE NO LONGER THE SAME SET** (2026-09-30).
Q1 was extended to the specification in
`review/half-board-q1-extension-spec.md`: its entry shape now admits the rook one
line inward from the corner as well, so it owns **56** roots and mates in three
from all of them (`krk_multi corner-series`, 56/56).  The stalemate-hazard shape
is still those 48, and all 48 lie inside the 56 (`krk_multi stale-entry`).  Do not
quote one number for the other.
Play can never reach a Q1 root - `krk_multi q1-entry` sweeps every allowed move
from every state and every legal reply over all **56** and finds **0**; the older
`krk_multi stale-entry` answers the same question for the 48 hazard states only,
which is why the enlarged shape needed its own check.  So Q1 is forgotten
afterwards and the rules never meet it.  Of the 68 stalemate positions with Black
to move, nine up to rotation and reflection, the method can produce none
(`krk_multi stalemate-census`).  With Q1 in place, **P1 has no farthest-travel
proviso any more** - it was there for 40 of those 48 - and P3 may build a one-line
cage freely.  `Q1=0` audits the 56 under the ordinary rules instead,
`ENTRY=proviso` restores P1's proviso, `STALE=1` the old stalemate condition.
Measured alternatives to Cage now, both withdrawn: every cage
(CAGE=any, 23.699 and 47) and the smallest cage there is (CAGE=min, 20.381
and 47).  Other readings of
King approach and Wait are measured with `krk_multi king-follow <approach> <wait>`.

**King and queen has 144,508 legal White-to-act positions, not 175,168.**  With
White to move the black king may not already be in check, and the queen also
attacks the diagonals, so 30,660 placements that are legal with a rook are
illegal with a queen.

## Running it

Nothing is downloaded and no tablebase is needed: the exact table is computed
from scratch.  The only dependency is `python-chess`.

```bash
cargo build --release --bins
./target/release/krk_daniel selftest
./target/release/krk_daniel --quarter full
./target/release/krk_multi quarter-free
.venv/bin/python tools/krk_validate.py --quarter
.venv/bin/python tools/kqk_validate.py --n 400
.venv/bin/python tests/evidence_harness.py
```

## The evidence harness

The audit checks the method.  The harness (105 results, including its own fixed
case-inventory check) checks the **checkers**: it
breaks things on purpose and confirms the guards catch them, and catch them for
the right reason.  It exists because the validator once reported "400/400
verified" for a configuration with 3,252 known failures.

**A method change costs an hour of re-stamping.**  The validator recognises the
shipped configuration by its action-map digest, and the census tables, rule-row
counts, per-root digests and diagnostic tuples are all fixed constants that
authenticate the report.  When a method changes they must all be re-derived by
hand.  On 2026-08-29 a single stale digest silently switched off every exact
check and produced twelve unrelated-looking failures at once.

**The evidence is keyed by material.** KRK's two methods share the KRK validator
and six-file source identity; KQK has its own validator, allowed-set digest,
rule census and two-file source identity. The publication harness selects the
material from each record's producer rather than applying KRK constants to KQK.

## Conventions

- Work on a branch, then PR to `main`.  `main` is `0.1.0`.
- One title for the PR, the release notes and the named tag.  Tags carry no `v`
  prefix (`0.1.0`, not `v0.1.0`); the release is named for the version and its
  body opens with that one title as an `# H1`.
- Golden files (`tests/case-inventory.txt`, `tests/guard-manifest.txt`,
  `docs/publication-inventory.txt`) are never written by a failing run.
  Introducing a field is a deliberate, reviewed edit.
- Every example game in `docs/` is regenerated from the current build and
  checked; none is hand-written.
- **The documents state the FINAL METHOD, not how it got there** (Daniel,
  2026-10-01): no dates, no attributions, no withdrawn alternatives, no
  suggestion-versus-ruling narrative.  The measured figures stay, because they
  are the method's quality.  How a rule was arrived at belongs in the commit
  history and the review record, not in front of a reader.
