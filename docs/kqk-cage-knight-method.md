# The queen mate, written out — Daniel's cage-and-knight-distance method

Candidate method, proposed by Daniel (2026-09-06), formalized and
exhaustively verified the same day, refined several times since.

**COMPLETE: 100.0000% of all 144,508 legal White-to-move KQK positions**,
mean 9.991 white moves, worst 25
([FEN "8/8/8/8/5k2/8/8/K5Q1 w - - 0 1"], generated and checked), as of the
thirteenth reading (2026-09-10) — the twelfth reading (single queen rule
+ edge-exception crossing ban), with the corner-target-band king march
(`king_target_band`, established and verified early in this session but
until now only wired into the multi-valued `daniel_kqk_allowed_v2`)
finally wired into the SHIPPED single-valued policy too, ahead of the
general queen tier: once the black king is confined to exactly a corner
and the one square adjacent to it, march the king (by Chebyshev distance)
straight to the mate rather than letting the queen keep shuffling the
cage. See "What is still open" for the full sequence of readings tried
before this, each measured, none silently reverted, several deliberately
kept incomplete in the meantime per Daniel's own instruction: "implement
my logic, we
work from there, but don't do the background adjustment until we have
100%." Every mean/worst figure quoted further down this document besides
this final one was measured against one earlier reading or another and
is flagged where it appears rather than silently rewritten.

This is a first candidate, not a ruling — see "What is still open" at the end.

## The cage — reused unchanged from KRK

Exactly the rook's cage (`docs/krk-methods-written-out.md`): the queen's file
and its rank cut the board into quarters, and the **cage** is the rectangle
containing the black king, bounded by those two lines.

It is **not** a cage if any of these hold:

- the black king stands on the queen's own file or rank — nothing is cut off;
- **our king is inside the rectangle**;
- **our king stands on one of the two walls** — the wall is open beyond that
  square and the black king walks out.

The queen's extra diagonal reach only ever restricts the black king further,
so this rank/file rectangle is a cage for the queen whenever it would be one
for a rook on the same square — the definition did not need to be re-derived,
only reused.

## Constraints on every move, before any rule applies

- **The queen may never be capturable.** It may not end on a square the black
  king attacks, unless our own king defends it.
- **Never stalemate.** Discard any move leaving the black king with no legal
  reply.
- **A cage move never gives a non-mating check.** Excluded from every rule
  below except rule 1 (mate in one) itself. A check that is not mate lets the
  black king escape to the mirror image of the square it came from, and the
  mirror-image check is then on offer right back — an exact two-move cycle
  that never lets our king approach. Measured 2026-09-06: without this
  constraint the method converts only 78.42% of the 144,508 positions, stuck
  oscillating a spite check back and forth near a corner
  ([FEN "8/8/8/8/8/8/4KQ2/7k w - - 0 1"] is one such position).
- **Our king never steps into the cage — as a preference, not a ban.**
  Daniel, 2026-09-07/08, mirroring the rook methods' own wording: "our king
  never steps into the cage... a destination inside the cage is not
  playable" *when closing in* — a preference realized by rule ordering,
  never tested as a universal ban on its own. Three real bugs, in order:
  (1) a first version tested strict interior only, missing our king
  landing ON either wall, which punctures the cage exactly as it does for
  `cage_size_q`'s own wall check — Daniel caught this directly:
  [FEN "8/8/8/6Q1/8/5k2/8/7K w - - 0 1"] played Kg1, standing on the
  g-file wall. (2) A version gating on "does a cage exist right now"
  (rather than testing the raw candidate) fixed a different false-positive
  (our own king already inside the notional rectangle, which means no cage
  exists at all) but still collapsed completeness to 99.9142% before the
  wall check existed, and to 47–55% once it did, whichever way the two
  fixes were combined — tried as outright bans, both times. (3) The fix
  that held: prefer a king destination outside the cage (interior or wall)
  and fall back to inside only when nothing outside qualifies for that
  step. Measured, not assumed: `king-never-enters-cage actually excluded a
  candidate: 2,786 times` (`audit`) / `2,618` (`audit_v2`) — genuinely
  load-bearing now, not the dead code an earlier, narrower version of this
  rule turned out to be.

## The rules — apply the first that fits

1. **Mate in one.** If a move gives mate, play it. UNSPECIFIED, Daniel's
   call: which square, when more than one move mates. The current code
   plays the first one its own move generator happens to produce, which
   carries no meaning. 992 of the 144,508 legal roots have more than one
   mating square — including the position one move before the mate in each
   of Daniel's own three example games:

       [FEN "8/8/8/8/1Q6/8/2K5/k7 w - - 0 1"]   mates: a4, b2, b1, a5, a3
       [FEN "8/8/8/8/1Q6/8/k7/2K5 w - - 0 1"]   mates: a4, b2

   `./target/release/kqk_daniel mates "<fen>"` lists every mating square for
   any position; `mate1_survey <n>` samples `n` tied positions across all
   144,508.

   Daniel, 2026-09-06: this is not a gap to fill, it is the rule — **any**
   mate-in-one move is the method, the tie is not decided. That every square
   `mate_in_one_all` returns is truly a checkmate is immediate from its own
   definition (empty Black replies and a queen check — the same check used
   throughout, cross-verified against python-chess). Whether allowing every
   such move breaks completeness needed checking rather than assuming: it
   does not — `audit_mate1_tie` (built for exactly this) confirms
   144,508/144,508 with every allowed mate-in-one square, not only one,
   because a mate-in-one move is terminal, so which one is chosen cannot
   affect what happens afterward. See "Rules with more than one right
   answer" below for the general machinery this needed.

   **Refined 2026-09-07: the "deadly embrace" is preferred.** The queen
   delivering mate ONE square straight from the black king — orthogonally
   adjacent, same rank or file, not diagonal — with the black king on an
   edge of the board and the queen defended by our own king, is now
   preferred over every other mate-in-one square. Confirmed against
   Daniel's own correction: at
   [FEN "8/8/8/8/6Q1/8/7k/5K2 w - - 0 1"] (one move before the mate in his
   first example game) both Qh4# and Qg2# are legal checkmates, but only
   Qg2# is one square straight from h2 (Qh4 shares the file but is two
   squares away) — the method now plays Qg2#, not Qh4#. `deadly_embrace_tally`
   measures how often this actually settles something: 840 of the 144,508
   roots have a deadly-embrace mate available, **never more than one at
   once**, so this narrows those 840 down to a single square outright and
   leaves the remaining 152 (of the original 992 tied roots) as open as
   before. `is_deadly_embrace` / `deadly_embrace_mate` recognise the pattern
   directly rather than picking it out of a general enumeration.

2. **Cage.** Make a cage if there is none, or shrink the one that is there —
   the queen moves, staying uncapturable and not stalemating, to a square
   that creates a cage strictly smaller than whatever cage exists now (or any
   cage at all, if none exists yet). Among the squares on offer, prefer one
   that also lands the queen a **knight's move** from the black king; within
   that preference (or without it, if no such square is on offer), take the
   **smallest cage**.

   This is Daniel's dictation: "if the queen can create a cage where the
   queen is a knight's move from the black king, do it; otherwise just create
   a cage; if there's a tiebreak, the smaller cage." Confirmed against three
   of Daniel's own games (below): every queen move but the mating one is
   knight-distance from the black king.

   **RULED by Daniel, 2026-09-12: this rule applies whether or not the queen
   is currently at knight distance.** The question was whether a cage held
   with the queen NOT at knight distance has any rule covering it at all —
   Daniel: "I never thought of and I never specified a rule" for that case,
   and his recollection of the method was that the queen acts only to
   establish the L position, after which our king approaches by minimum
   Manhattan distance. That is not what rule 2 does, and he has ruled in
   favour of the rule as it stands: the queen shrinks the cage every move it
   can, regardless of its own distance to the black king, and **our king
   marches only when the queen has no cage move left at all** (rule 3).
   Nothing in the shipped policy changes as a result of this ruling — it
   already behaved this way; what changes is that the behaviour is now
   Daniel's stated rule rather than an unexamined consequence of the
   implementation.

   Checked, not asserted: at [FEN "8/8/8/8/6k1/8/8/KQ6 w - - 0 1"] the queen
   on b1 is not at knight distance from the black king on g4, the cage is 42,
   and `explain` reports the policy plays `Qf1` (cage 42 to 14) while
   declining the king move `Kb2` that reduces Manhattan distance from 9 to 7.
   The alternative reading — queen only to establish the L position, king
   otherwise — is a materially different method and was NOT what Daniel
   chose; it has never been measured.

   **2b. Reposition, added 2026-09-08.** With no shrink available, still
   move the queen to a knight-distance square over marching the king,
   PROVIDED the move stays on the same side of both the black king's
   current file and its current rank as the queen's square already was —
   never crossing either. Without that restriction the rule cycles forever
   (see "What is still open"); with it, still 100.0000% of 144,508, but
   mean and worst both rose substantially (9.837 → 16.548, 25 → 38).

3. **King march.** With no cage move available, walk our king one square
   closer to the black king (Manhattan distance), staying legal and not
   stalemating. If no king move reduces that distance at all — which happens
   when the two kings are blocked face to face across an open rank or file,
   two squares apart, and every closer square is illegal (adjacent to the
   black king) — step instead to a square a **knight's move** from the black
   king; one is always reachable in a single king step from such a block.

4. **Waiting move.** Neither of the above applies (the black king is already
   as confined as the queen alone can make it, and our king cannot approach
   without stalemating it). Play the safe, non-checking, non-stalemating
   queen move with the smallest resulting cage, even though it cannot be
   smaller than the current one — this hands the black king back exactly one
   square without releasing the rest of the confinement.

There is no further rule: the exhaustive audit below has zero positions that
reach past rule 4.

## Rules with more than one right answer

Two of Daniel's rules are deliberately **multi-valued**: they do not resolve
a tie, any allowed choice is the method, and completeness must hold for
every one of them — not just whichever one an implementation happens to
try first. Rule 1 (mate in one, above) is the easy case: every allowed move
ends the game immediately, so the choice cannot affect anything downstream.

The harder case is rule 3 (king march), specifically once the queen has the
black king down to exactly two squares in a corner. Daniel's own example:
queen b5, black king shuffling a7/a8, our king starting at f6. The king's
target is whichever of c6/c7/c8 is nearest by Chebyshev distance — from f6
all three are equally near (distance 3), and Daniel's rule does not pick a
target or a route among the ties: both branches below are simultaneously
"the method," verified independently:

[Event "KQK corner-confinement king march (via e6-d6-c6)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "k7/8/5K2/1Q6/8/8/8/8 w - - 0 1"]

1. Ke6 Ka7 2. Kd6 Ka8 3. Kc6 Ka7 4. Qb7# 1-0

[Event "KQK corner-confinement king march (via e7-d7-c7)"]
[Variant "From Position"]
[SetUp "1"]
[FEN "k7/8/5K2/1Q6/8/8/8/8 w - - 0 1"]

1. Ke7 Ka7 2. Kd7 Ka8 3. Kc7 Ka7 4. Qb7# 1-0

Both legal, both checkmate, confirmed in python-chess. This is why Daniel
flagged "the number of variations to check": unlike the mate-in-one tie,
this choice is NOT terminal — a human could pick either target or either
route and the method has to keep working from wherever they end up, several
moves before the mate. `full_solve_multi` / `audit_method_multi` (in
`src/bin/kqk_daniel.rs`) generalize the exhaustive fixpoint audit for
exactly this: a White-to-move node only resolves when *every* move the rule
allows there — not one fixed choice — leads to a resolved position, with
the reported worst case being the longest a human could make it by
choosing differently each time.

### The general rule, confirmed

Daniel's general statement (2026-09-07): black king confined to exactly a
corner and the one square adjacent to it, the king's destination band is
"the two squares opposite the two available squares with one square in
between, and then the diagonal square of the corner with one diagonal
square in between." For queen b5, black confined to a7/a8: opposite a8
with one square between is c8, opposite a7 is c7, and the corner's diagonal
two steps out is c6 — exactly the three squares already found.

`corner_pair_confinement()` detects the shape directly (the black king has
exactly one quiet reply, and that reply's own only quiet reply is back to
where it started, with one of the two an actual board corner) rather than
assuming it only arises from a knight-distance queen check.
`king_target_band()` computes the up to three squares from Daniel's
restated rule, and `king_march_multi()` allows every shortest-Chebyshev-step
move toward any of them — genuinely multi-valued, per his instruction not
to decide the tie. Verified against **four** generated and checked
positions before being written: the original (corner a8, confined along the
file, targets c6/c7/c8), the h8 mirror (confined along the file, targets
f6/f7/f8), and a1 confined along the *rank* instead (targets a3/b3/c3) —
covering both axes and more than one corner, not just the one example.

Combined with the mate-in-one tie into one policy
(`daniel_kqk_allowed_v2`) and run through the same exhaustive multi-valued
audit: still **100.0000%** of all 144,508 positions, with every allowed
choice at every branching point — not one traced line — proven to resolve.
Mean actually improved slightly, 9.641 white moves (versus the shipped
single-valued policy's 9.837); worst case unchanged at 25. Not yet folded
into the single-valued shipped policy `daniel_kqk` itself — that is
Daniel's call, same as every other rule shape in this document.

`./target/release/kqk_daniel band "<fen>"` reports the target band (or
that the pattern doesn't apply) for any position; `audit_v2` runs the full
exhaustive check.

## What each rule is actually for (measured, not assumed)

Tallied across all 144,508 legal positions (a position may be counted more
than once, since the fixpoint audit below revisits unresolved nodes — these
are relative weights, not a census):

    mate in one:              2,448
    cage move, knight-distance: 1,056,252
    cage move, plain:            384,086
    king march (Manhattan):       42,558
    king march (knight post):      5,819
    waiting move:                  2,624

Daniel's proposed setup fallback — "if it's not possible to do any of these
two cages from a starting position, bring [the queen] onto the side" — is
**proven dead**: tallied at 0 across all 144,508 positions. Whenever no cage
move exists, the king march (including its knight-post fallback) always has
something. Removing the call and re-running the audit reproduces the exact
same 144,508/144,508, unchanged — the setup fallback is not needed, at least
under this rule ordering.

## How this was verified

Not sampled. `src/bin/kqk_daniel.rs` computes the exact win/loss table for
all 64×64×64 king/queen/king placements from scratch by retrograde analysis —
no tablebase read or needed — confirming 144,508 legal White-to-move
positions (matching Daniel's count) and optimal play mating in at most 10
white moves.

The method itself is checked by a second, independent fixpoint: at every
White-to-move node the method names exactly one action; at every
Black-to-move node **every** legal reply must resolve, not merely one. A
position only counts as converted if it is proven to reach mate against
**every** black defense, not just one line. This is the same "exhaustive
fixpoint, not a single trace" standard the rook methods were held to.

    cargo build --release --bin kqk_daniel
    ./target/release/kqk_daniel selftest   # legal count + exact optimal DTM
    ./target/release/kqk_daniel audit      # the method, checked exhaustively

## Three of Daniel's own games, replayed and checked

Generated by `kqk_daniel game` (Black plays its worst legal reply by the
exact DTM table) and turned into checked PGN by `tools/kqk_pgn.py`, which
replays every move through python-chess and refuses to print anything that
isn't legal and doesn't end in checkmate:

    printf '8/8/8/8/8/8/2k2K2/6Q1 w - - 0 1\n' \
        | ./target/release/kqk_daniel game | .venv/bin/python tools/kqk_pgn.py

[Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
[Site "kqk_daniel, exhaustive fixpoint audit"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/2k2K2/6Q1 w - - 0 1"]

1. Qe1 Kb3 2. Qc1 Ka2 3. Qc3 Kb1 4. Qd2 Ka1 5. Ke1 Kb1 6. Kd1 Ka1 7. Qb4 Ka2 8.
Kc2 Ka1 9. Qa4# 1-0

[Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
[Site "kqk_daniel, exhaustive fixpoint audit"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/8/8/2k2KQ1/8 w - - 0 1"]

1. Qd5 Kb2 2. Qd3 Ka1 3. Qd2 Kb1 4. Ke1 Ka1 5. Kd1 Kb1 6. Qc3 Ka2 7. Qb4 Ka1 8.
Kc1 Ka2 9. Qa4# 1-0

[Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
[Site "kqk_daniel, exhaustive fixpoint audit"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/8/8/2k5/8/5KQ1/8 w - - 0 1"]

1. Qf3 Kc5 2. Qd3 Kb4 3. Qc2 Ka3 4. Qc4 Kb2 5. Ke2 Ka1 6. Qb4 Ka2 7. Kd2 Ka1 8.
Kc1 Ka2 9. Qa4# 1-0

(The second FEN Daniel typed contained an invalid character — `2k2FKQ1`
instead of `2k2KQ1` — read back verbatim before this was noticed and treated
as a typo, since the reconstruction is the only one that parses and the whole
line checks out move-by-move.)

## The worst case found by the exhaustive audit

25 white moves — the longest the method ever needs, against the black king's
best defense at every single step (not merely the worst under separately
optimal play, which is a different and generally shorter path):

    printf '8/8/Q7/3k4/8/8/8/K7 w - - 0 1\n' \
        | ./target/release/kqk_daniel game_worst | .venv/bin/python tools/kqk_pgn.py

[Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
[Site "kqk_daniel, exhaustive fixpoint audit"]
[Variant "From Position"]
[SetUp "1"]
[FEN "8/8/Q7/3k4/8/8/8/K7 w - - 0 1"]

1. Qb6 Ke5 2. Qc6 Kd4 3. Qb5 Kc3 4. Kb1 Kd4 5. Qe2 Kd5 6. Qe3 Kc4 7. Qd2 Kb3 8.
Ka1 Kc4 9. Kb2 Kc5 10. Qd3 Kb4 11. Ka2 Kc5 12. Kb3 Kc6 13. Qd4 Kc7 14. Qd5 Kb6
15. Qc4 Ka5 16. Ka3 Kb6 17. Kb4 Kb7 18. Qc5 Ka6 19. Ka4 Kb7 20. Kb5 Kb8 21. Qc6
Ka7 22. Ka5 Kb8 23. Qd7 Ka8 24. Ka6 Kb8 25. Qb7# 1-0

## Two ablations, measured (not assumed)

- **Is "cage, plain" (the non-knight-distance fallback) load-bearing, or
  just a convenience?** Removing it — knight-distance cage moves only, then
  king march, then a knight-distance-only waiting move — collapses
  completeness to **35.73%** (`kqk_daniel audit_kd_only`). It is genuinely
  necessary: most of the board does not offer a knight-distance cage move at
  all, and without the plain fallback the method has nothing to do there.

- **Is the knight-distance PREFERENCE itself load-bearing** — i.e. does
  preferring a knight-distance square over an even smaller plain-cage square
  ever matter for completeness? Dropping the preference entirely (always
  take the smallest cage on offer, knight-distance or not) still converts
  **100.0000%**, with mean 9.767 white moves (very slightly *better* than
  9.837) and the same worst case of 25. So the preference is not needed for
  correctness or for these two aggregate numbers. It does change what the
  method actually plays: tallied against the "always smallest" alternative,
  it picks a different square in **213,731 of roughly 1,440,000** cage moves
  (~15%) — matching Daniel's own games (every non-mating queen move in all
  three is knight-distance) is a real, measured difference in behavior, just
  not one the completeness proof or the two aggregate figures can see.

  Reading this: the knight-distance idea is not a hidden extra constraint
  the cage rule needs to work — a plain "take the smallest cage" already
  produces a complete method, and knight-distance squares are apparently
  very often *already* the smallest-cage choice (which is presumably why
  Daniel's games are naturally full of them). The preference matters for
  whether the method's play matches the specific pattern Daniel described
  and demonstrated, not for whether it wins.

## The tie-break, measured against an alternative

Where two cage moves tie on size (and on knight-distance preference), the
shipped policy breaks the tie by the lower square index — not a rule a
person could actually apply, only a deterministic one, chosen because
Daniel did not specify one. Tried "nearest the centre of the board" instead
(a real, statable rule): still **100.0000%**, mean 9.878 (very slightly worse
than the shipped 9.837), worst case unchanged at 25. Both tie-breaks are
complete; "nearest the centre" is the one a person could actually follow.

## Combining both simplifications

Both held up alone, so tried together: drop the knight-distance preference
AND use the centre-distance tie-break — "smallest cage; nearest the centre
breaks a tie," full stop, no knight-distance concept anywhere in the cage
rule at all. Still **100.0000%**, mean 9.812 (between the two individual
variants), worst case unchanged at 25.

Under this reading, knight-distance survives only inside rule 3 (the king's
sidestep when directly blocked two squares from the black king) — the
queen's own rule no longer mentions it. That is a genuinely shorter
description: "make the black king's cage as small as possible, preferring
the centre on a tie" is one sentence, with no geometric pattern to notice or
teach on top of it. Whether that is a *better* method — for a human to
learn, not just for the audit to pass — is exactly the judgment call the
project's DNA reserves for Daniel: the numbers cannot decide it, only which
description a person can actually follow.

## Can a plain cage always be converted to knight-distance? No (2026-09-12)

Daniel's question: for every position where a cage can be established with the
queen but *not* at knight distance from the black king, can the queen always go
to knight distance on the next move while still holding a cage — evaluated both
with and without crossing the black king's rank or file?

`./target/release/kqk_daniel l_from_plain_cage_check` answers it exhaustively
over all 64x64x64 placements, using this file's own `cage_size_q`,
`is_knight_dist` and `queen_cage_candidates`, so every standing constraint
(queen never capturable, never stalemate, no non-mating check once a cage
exists) applies exactly as the shipped method applies it. Mate-in-one positions
are excluded from both scopes, since rule 1 takes precedence there regardless.

**The answer is no, in both scopes.**

Scope 1 — a cage exists right now, the queen is not at knight distance
(57,824 positions):

    a knight-distance cage move exists                47,624   82.3603%
      ... same-side only (strict, never crossing)     46,808   80.9491%
      ... shipped rule (same-side OR queen on edge)   47,216   81.6547%
      ... and the cage does not grow                  47,624   82.3603%
      ... shipped-legal AND cage does not grow        47,216   81.6547%

Scope 2 — the rule-2 fallback proper: no cage exists AND no knight-distance
cage move is available either, so a plain cage move is taken; then the black
king makes **every** legal reply and the question is asked again. A
(position, plain cage move) pair counts as resolved only if every reply can be
answered, not merely one (28,268 fallback positions, 113,944 pairs):

    every black reply answerable by an L-cage         70,408   61.7918%
      ... same-side only (strict, never crossing)     61,728   54.1740%
      ... shipped rule (same-side OR queen on edge)   64,552   56.6524%

That figure averages over every plain cage move available, which is the worst a
human could do, not what the method plays: `best_cage_move` picks one of them
(smallest cage, lower square index on a tie). Scored on that single choice
instead, one per fallback position (28,268 of them):

    every black reply answerable by an L-cage         21,860   77.3313%
      ... shipped rule (same-side OR queen on edge)   18,380   65.0205%

So the answer stays no even for the move the method itself plays: roughly one
fallback position in four cannot reach knight distance the following move
whatever the black king does, and one in three under the crossing rule.

Two readings of this:

Which rule covers these positions is no longer an open question: Daniel ruled
on 2026-09-12 that rule 2 applies whether or not the queen is at knight
distance, so a cage held without knight distance is simply shrunk by the queen
like any other (see rule 2's RULED note). The measurements below therefore
describe how often the method can *also* pick up knight distance while doing
that — not a gap in the rules.

- **Knight distance is a target of opportunity, not an invariant.** Roughly one
  position in five cannot reach it at once, and — playing the move the method
  actually plays — about one fallback position in four cannot guarantee it
  against every black reply one move later. The method does not depend on this
  — rule 2's plain-cage fallback is already measured load-bearing (removing it
  collapses completeness to 35.73%, `audit_kd_only`) — but a human following the
  method should not expect to be able to re-establish the L position on demand.
- **What the crossing exclusion costs depends entirely on which scope is
  asked, and the cheap-looking readings are the misleading ones.** In scope 1
  it costs 0.7 percentage points (82.36% to 81.65%), and averaged over every
  plain cage move in scope 2 only 2.5 (61.79% to 56.65%) — but on the single
  move the method actually plays it costs **12.3 points** (77.33% to 65.02%),
  five times the per-pair figure. Averaging over choices the policy never makes
  dilutes the restriction's real effect; the per-pair number should not be read
  as "the rule is nearly free."

Examples of the failures, as FENs rather than descriptions, each checked
against `explain` rather than read off the scan alone.

Scope 1: [FEN "8/8/8/8/6k1/8/8/KQ6 w - - 0 1"] and
[FEN "4k3/8/8/8/8/8/8/KQ6 w - - 0 1"] both hold a cage of 42 and offer **no
knight-distance cage move at all** — `explain` lists f1, d3, e1, b5, c2 and the
rest, every one of them `kd=false`. The restriction is not what blocks these;
there is simply nothing at knight distance to move to.

Scope 2: at [FEN "k7/8/8/8/8/8/8/K1Q5 w - - 0 1"] the plain cage moves d2, e3,
f4 and g5 cannot be followed up against every black reply — but they are not
the only ones available, and not what the method plays: `explain` also lists
c6 (cage 4), b2, c5, c4 and c3, and `best_cage_move` picks **c6**, which can be
followed up. Same shape at [FEN "8/8/k7/8/8/8/8/K2Q4 w - - 0 1"], where d2 and
e2 are unanswerable while the policy plays b3. The per-pair figure above is
therefore a bound on the worst a human could choose, not a description of the
shipped method — which is exactly why the single-choice figure is reported
alongside it.

**One observation not yet separately checked:** in scope 1 the "cage does not
grow" counters came out *exactly* equal to the unrestricted ones (47,624 and
47,216 both times), i.e. no position was found where a knight-distance cage move
exists but every one of them enlarges the cage. That is plausible — a queen a
knight's move from the black king cuts a small rectangle — but an exact
coincidence between two independently computed counters deserves its own
dedicated check before being quoted as a fact.

## What is still open

- This is a candidate Claude formalized from Daniel's dictation and verified
  exhaustively; **a rule going into or out of a shipped method is Daniel's
  call**, not settled by this document — including whether the
  knight-distance preference belongs in the shipped method at all, now that
  it is measured as optional for completeness, and which tie-break to use.
  The mate-in-one tie and the king-target-band rule are no longer open in
  the sense of "unspecified" — both are confirmed and verified multi-valued
  (see "Rules with more than one right answer") — but whether the shipped
  policy `daniel_kqk` should itself become multi-valued, or keep making one
  deterministic choice within what Daniel allows, is still his to decide.
- Mean/worst here (9.837 / 25 white moves) are far from optimal play's
  5.117 / 10 — expected for a simple human method, but not yet compared
  against what a slightly different rule ordering could buy.
- No comparison yet to the classical "queen and king" textbook technique's
  usual description, or to whether four rules is genuinely the floor.
- **Resolved, 2026-09-08: the queen knight-distance reposition, with a
  fourth constraint.** "Always prefer a knight-distance queen move over
  the king when no strict shrink exists" collapsed completeness to 91.70%
  via an exact, generated, checked PGN cycle — Qe2/Qb5 forever from
  [FEN "8/8/8/1Q6/3k4/8/8/K7 w - - 0 1"], the king never getting a turn.
  Daniel's fix: **once repositioning at knight-distance, never cross
  either the black king's current file or its current rank** — the
  reposition must stay on the same side of both as the queen's current
  square. At the cycle above, Qe2 crosses *both* (b5 is west of d4's file
  and north of its rank; e2 is east and south); Qc6 crosses *neither*
  (still west, still north) — and Qc6 is exactly the move that breaks the
  cycle, verified against Daniel's own full line to mate (15 white moves).
  With this constraint added, the shipped policy is still **100.0000%**
  of all 144,508 positions — but not for free: mean rose from 9.837 to
  **16.548** white moves, worst from 25 to **38**
  ([FEN "8/8/1Q6/4k3/8/8/8/7K w - - 0 1"], both generated and checked).
  The rule fixes a real bug and matches every example given so far, but it
  is measurably a more expensive method than the version without it — a
  genuine trade Daniel may want to weigh, not a free improvement.

  **Two more real bugs, caught by Daniel in that same game, both fixed
  2026-09-08.** (1) The "never enter the cage" check only tested strict
  interior, missing the wall itself: [FEN "8/8/8/6Q1/8/5k2/8/7K w - - 0 1"]
  played Kg1, landing exactly on the queen's own file — which punctures the
  cage the same way it does for `cage_size_q`'s own "king stands on a
  wall" check, a check `in_cage_q` had simply never had. (2) The same-side
  rule above was scoped only to the reposition tier; rule 2 (create/shrink)
  had no such restriction, so once bug (1) invalidated the cage, rule 2
  treated every cage-forming queen move as fair game and crossed sides
  freely: [FEN "8/8/8/6Q1/4k3/8/8/6K1 w - - 0 1"] played Qd2 from g5 — west
  of e4's file — straight across to the east side.

  Both fixes, tried as outright bans (never enter the cage at all,
  same-side required everywhere), collapsed completeness even further
  (down to 47–55%): the queen's rank/file often runs through the only
  squares that make real progress, and a hard ban on ever crossing them —
  in either sense — leaves large parts of the position space with no move
  at all. The fix that held: **both are preferences, not absolute bans** —
  prefer a king destination outside the cage (interior or wall) and fall
  back to one inside only when nothing outside qualifies; keep the
  same-side rule scoped to the reposition tier only, where Daniel actually
  stated it, not applied to cage creation/shrink, where which side the
  queen cuts from is not a free choice — it is determined by the black
  king's own current side, which genuinely flips as it moves. This matches
  the rook methods' own wording for the analogous rule: "our king never
  steps into the cage... a destination inside the cage is not playable"
  — a preference realized through rule ordering, not a universal ban
  tested in isolation.

  With both fixes properly scoped: still **100.0000%** of all 144,508
  positions (confirmed on the shipped policy and both multi-valued
  variants — `daniel_kqk_allowed_v2` needed the same reposition tier added
  to it too, since it predated rule 2b and was independently found stuck
  in the very oscillation rule 2b exists to fix), mean 16.936 white moves,
  worst 36
  ([FEN "8/8/8/8/3k4/8/8/2Q3K1 w - - 0 1"], generated and checked).

  **A third bug caught by Daniel in that same worst-case game, fixed.** At
  the very first move ([FEN "8/8/8/8/8/8/4k1K1/7Q w - - 0 1"]), the
  method played Kg1 instead of establishing a cage — Daniel's rule: "if
  we're not yet in the L position [knight-distance + cage], we establish
  the smallest cage possible." The only cage-forming move available there
  is Qf1+ — a CHECK, which the "never give a non-mating check" constraint
  (needed to stop the earlier corner-oscillation bug) excluded outright,
  leaving zero cage candidates and falling through to a king move. Fixed
  by exempting that constraint specifically when no cage exists yet: the
  oscillation the exclusion stops is a check that shuffles an
  ALREADY-established cage sideways forever; a check that creates the
  very first cage is not that (there is nothing yet to shuffle away from).
  Confirmed against the audit: still 100.0000%, mean/worst essentially
  unchanged (16.936 white moves / 36, from 16.986 / 36-37 with rounding
  noise between runs).

  **A fourth issue, raised but NOT fixed — reverted, brought back rather
  than guessed at again.** Daniel additionally flagged a genuine crossing
  inside the corrected line (move 2, Qf3, crossing the black king's rank)
  and restated the rule once more: same-side applies once the queen is
  ALREADY knight-distance from the black king with a cage already
  established for the CURRENT position — not merely "any cage exists"
  (the broader reading already measured broken above). Implemented exactly
  that narrower trigger and applied it to the shrink tier too: still
  broke completeness, to 81.52%, via a real, generated, checked 22-move
  cycle — the queen spirals around the board (Qc1-Qd1-Qe1-Qf1-Qe2-Qd3-
  Qc4-Qb5-Qa6-...) satisfying "same side" at every single step while the
  king barely moves, until the position exactly repeats:

      [FEN "8/8/8/8/8/8/3k4/KQ6 w - - 0 1"]
      1. Ka2 Ke2 2. Qc1 Kf2 3. Qd1 Kg2 4. Qe1 Kh2 5. Qf1 Kg3 6. Qe2 Kf4
      7. Qd3 Ke5 8. Qc4 Kd6 9. Qb5 Kc7 10. Qa6 Kb8 11. Kb3 Kc7 12. Qb5 Kd6
      13. Qc4 Ke5 14. Qd3 Kf4 15. Qe2 Kg3 16. Qf1 Kh2 17. Kc2 Kg3 18. Qe2
      Kf4 19. Qd3 Ke5 20. Qc4 Kd6 21. Qb5 Kc7 22. Qa6 Kb8 23. Kb3 Kc7 *

  (the position after move 23 is identical to the position after move 11
  — verified programmatically, not eyeballed.) Reverted; the shrink tier
  is unconstrained by same-side again, same as before this round.

  **Daniel's fifth reading, CURRENTLY SHIPPED as instructed even though it
  measures incomplete: not a ban at all, a tie-break.** "If we have more
  than one square with knight distance, we choose the smaller cage; if two
  squares tie, we choose the one that does not cross" — implemented inside
  `best_cage_move` itself (used by every tier), so it only reorders
  candidates already equally good on (knight-distance, cage size); it can
  never remove the sole available move the way the earlier bans did.
  Measured anyway, not assumed safe just because it is "only" a tie-break:
  **94.1256%** (8,489 of 144,508 unresolved) — because the tie-break has
  nothing to act on when a position, i.e. exactly the very first cycle
  found several rounds ago
  ([FEN "8/8/8/8/8/8/3k4/KQ6 w - - 0 1"], Qb3 is the sole knight-distance
  candidate there, nothing tied against it), reopens: a genuine exclusion
  removed that one bad candidate and forced a fallback; a tie-break with
  only one candidate to rank changes nothing.

  Per Daniel's instruction, this is NOT reverted — it is the current
  implementation, worked from rather than silently replaced. The method as
  it stands is measurably incomplete (94.1256%) until this is resolved
  further.

  **Sixth reading, 2026-09-09 morning: freeze the queen entirely once
  cage+knight-distance both hold; king marches nearest by Chebyshev
  distance, never entering the cage.** Measured **26.0858%** — badly
  worse. Mechanism (three generated, checked cycles): with the queen never
  moving to reshape the box, the king runs out of room to improve almost
  everywhere and just oscillates between equally-near squares, e.g.

      [FEN "8/8/8/8/8/8/5k2/KQ6 w - - 0 1"]
      1. Qd3 Ke1 2. Kb1 Kf2 3. Kc1 Ke1 4. Kc2 Kf2 5. Kc1 Ke1 *

  Kept, not reverted, per the same "work from what I state" instruction.
  The function (`king_chebyshev_no_cage`) is still in the source, unused,
  for the record.

  **Seventh reading, same day afternoon: reinstate the crossing rule as a
  HARD exclusion once a cage exists (not tie-break-only), and give the
  queen a files-before-ranks lexicographic shrink priority** ("reduce
  files if possible, otherwise reduce ranks"). Measured **6.1630%** —
  worse still. Mechanism: prioritizing files over ranks lets the queen
  always find a file-reducing move almost every turn, so it never falls
  back to reducing ranks — the box narrows sideways while staying tall,
  and the black king simply retreats up the board, e.g.

      [FEN "8/8/8/8/8/8/5k2/KQ6 w - - 0 1"]
      1. Qd1 Kg2 2. Qe1 Kh2 3. Qf1 Kg3 4. Qe2 Kh3 5. Qf2 Kg4 6. Qe3 Kh4
      7. Qf3 Kg5 8. Qe4 Kh5 9. Qf4 Kg6 10. Qe5 Kh6 11. Qf5 Kg7 12. Qe6 Kh7
      13. Qf6 Kg8 14. Qe7 Kh8 15. Qg5 Kh7 16. Qf6 Kg8 *

  **Eighth reading, same day evening: the files-first/ranks-second
  priority holds, but the RANK-reduce step now hard-requires
  knight-distance AND holding the file span EXACTLY constant** (fixing a
  bug Daniel caught: the previous rank-reduce step let files regress while
  reducing ranks). When neither reduces (a genuine plateau — "we cannot
  reduce ranks maintaining files, and maintaining files we cannot reduce
  ranks"), the king approaches a square at knight distance FROM THE QUEEN
  (not from the black king), nearest the black king. Measured **38.2553%**
  — a real recovery from reading seven, still far from complete. Along the
  way this also surfaced that Daniel's own reference line for reading six
  (`8. Qf4+`) crosses the black king's rank AND is a non-mating check —
  both hard-excluded by standing rules — flagged rather than resolved.

  **Ninth reading, 2026-09-09: the opposition-check tier.** Once at the
  plateau, if White's king has already reached DIRECT OPPOSITION with the
  black king (same file or rank, exactly two squares apart), the queen
  checks along the shared line's other axis instead of the king moving
  further — explicitly exempted by Daniel from BOTH standing hard
  exclusions ("I never had this rule that you cannot check with our
  queen"; "not crossing... only applies when we go from knight distance
  position to knight distance position" — this maneuver is neither).
  Measured **38.4131%** — only a marginal gain, because Black's reply to
  the check is not always the cooperative one: `Kh3` lets the method
  finish, but `Kh4` survives longer and runs the plateau's
  knight-distance-from-queen king tier into its own e4↔f3 oscillation at
  the board's edge.

  **Tenth reading, same day: retire the knight-distance-from-queen king
  tier entirely**, since (a) opposition-check now covers the position it
  was originally built for, and (b) Daniel's own worked continuation for
  the `Kh4` branch plays `13. Kf4` — plain best-Manhattan-progress toward
  the black king, cage-avoiding, knight-distance from neither the queen
  nor the black king — i.e. ordinary king-marching, unmodified, is what he
  actually wants there. Measured **52.1431%** (69,157 of 144,508
  unresolved) — the best reading since the tie-break-only one. Daniel's
  own full example, replayed by the actual policy's exhaustive worst-case
  adversary (not merely the one line he typed), still finds and delivers
  mate:

      [FEN "8/8/8/8/8/8/5k2/KQ6 w - - 0 1"]
      1. Qd1 Kg2 2. Qe1 Kh3 3. Qg1 Kh4 4. Qg2 Kh5 5. Qg3 Kh6 6. Qg4 Kh7
      7. Qg5 Kh8 8. Kb2 Kh7 9. Kc3 Kh8 10. Kd4 Kh7 11. Ke5 Kh8 12. Kf6 Kh7
      13. Qg7# 1-0

  A newly-surfaced, distinct failure remains, verified and generated: with
  the obvious cage-shrinking queen move correctly forbidden by the
  knight-distance-to-knight-distance crossing rule (confirmed: both the
  source and destination squares are genuine "L positions" there, so the
  rule is doing exactly what Daniel specified, not misfiring), plain
  king-marching alone oscillates between two adjacent squares chasing
  stalemate traps rather than closing in, e.g.

      [FEN "8/8/8/8/8/8/5k2/KQ6 w - - 0 1"]
      1. Qd1 Kg2 2. Qe1 Kh2 3. Qf1 Kg3 4. Kb2 Kh2 5. Kc2 Kg3 6. Kd3 Kh2
      7. Ke2 Kg3 8. Ke3 Kh2 9. Ke2 Kg3 *

  Not yet resolved — reported to Daniel with this concrete line rather
  than guessed at.

  **Eleventh reading, 2026-09-10: collapse the whole structure to one
  rule.** "Establish the cage with L-distance [knight distance] if
  possible; if not possible with one move, just establish a cage, the
  smallest cage, which is not L-distance" — any knight-distance
  cage-forming move is taken UNCONDITIONALLY (not merely when it also
  shrinks the cage), else the smallest strictly cage-shrinking move; the
  same-side/crossing hard exclusion (2026-09-08) and opposition_check
  (2026-09-09) are BOTH dropped — "forget this also king opposite each
  other, queen giving check". Verified against Daniel's own new example
  ([FEN "8/8/8/8/8/8/4k3/KQ6 w - - 0 1"] 1. Qc1 Kd3 2. Qc5 Ke4 3. Qd6 Kf5
  4. Qe7 Kg6 5. Qf8 Kh7 6. Qf6 Kg8 7. Kb2 Kh7 8. Qg5 Kh8 9. Kc3 Kh7
  10. Kd4 Kh8 11. Ke5 Kh7 12. Kf6 Kh8 13. Qg7#) — legal and mate, and the
  policy's own worst-case adversary from this same root also reaches mate
  (a different, longer line, 27 plies).

  Along the way: Daniel's move 2 (Qc1->Qc5, against the black king on d3)
  CROSSES the black king's rank, and both c1 and c5 are independently
  confirmed genuine "L positions" (cage exists, queen knight-distance)
  against that black king — i.e. a knight-distance-to-knight-distance
  transition, exactly the case his own stated scope for the crossing rule
  ("only applies when we go from knight distance position to knight
  distance position") says IS covered. Flagged, not resolved by picking a
  side; the rule was dropped to measure the literal instruction.

  Measured: **94.1256%** (8,489 of 144,508 unresolved) — identical, ply
  for ply, to the tie-break-only reading from 2026-09-08: the same root
  cycle reopens (`Qb5`/`Qe2` forever from
  [FEN "8/8/8/8/8/8/3k4/KQ6 w - - 0 1"]), for the same underlying reason —
  with no hard crossing exclusion left anywhere, `Qb5` is the sole
  knight-distance candidate at that position, so there is nothing to
  choose over it and no smaller-cage alternative to fall back to either.

  **Twelfth reading, 2026-09-10, same day: reinstate the crossing
  exclusion, with an edge exception.** "No more crossing the line unless
  the queen is at the edge — the queen can only pass the rank or file the
  black king stands on if it's on the edge [of the board]." This resolves
  the eleventh reading's flagged conflict cleanly: Daniel's own `Qc1->Qc5`
  crossing move has the queen on c1 — rank 1, an edge square — before the
  move, so it is exempted; `Qb5` (not an edge square: file b, rank 5) is
  not, so the `Qb5`/`Qe2` cycle above is now excluded outright, with
  `Qb5` alone (cage 24, knight-distance, shrinking) surviving as the only
  candidate — nothing to fall back to and cycle with.

  **Measured: 100.0000% — COMPLETE.** All 144,508 positions mated, 0
  unresolved (`trace_fails_uci` finds nothing to report), mean 16.939
  white moves, worst 35
  ([FEN "8/8/8/8/5k2/8/8/K5Q1 w - - 0 1"], generated and checked):

      [Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
      [Variant "From Position"]
      [SetUp "1"]
      [FEN "8/8/8/8/5k2/8/8/K5Q1 w - - 0 1"]
      [Result "1-0"]

      1. Qg2 Kf5 2. Qg3 Ke4 3. Qf2 Kd3 4. Kb1 Ke4 5. Qg3 Kd5 6. Qe3 Kc4
      7. Qd2 Kc5 8. Qd3 Kb4 9. Qc2 Ka3 10. Ka1 Kb4 11. Qd3 Ka4 12. Qc3 Kb5
      13. Qd4 Ka5 14. Qc4 Kb6 15. Qd5 Ka6 16. Qc5 Kb7 17. Qd6 Ka8 18. Qd7
      Kb8 19. Qc6 Ka7 20. Qb5 Ka8 21. Ka2 Ka7 22. Qc6 Kb8 23. Qd7 Ka8
      24. Ka3 Kb8 25. Qc6 Ka7 26. Qb5 Ka8 27. Ka4 Ka7 28. Qc6 Kb8 29. Qd7
      Ka8 30. Ka5 Kb8 31. Qc6 Ka7 32. Kb5 Kb8 33. Qd7 Ka8 34. Ka6 Kb8
      35. Qb7# 1-0

  As of this reading, Daniel's method, in full, was FOUR rules: (1)
  mate-in-one (deadly-embrace-preferred) first; (2) a single queen rule —
  knight distance unconditionally if available, else the smallest
  strictly shrinking cage — subject to one hard exclusion (never cross
  the black king's current rank/file, unless the queen already stands on
  the edge of the board); (3) ordinary king-marching (Manhattan,
  cage-avoiding) when the queen has nothing left to offer; (4) the
  waiting move, when neither of the above has anything and every king
  move would stalemate the black king (5,716 firings — real, not dead).
  (A fifth "true last resort" catch-all existed alongside rule 4 until
  this same day — measured dead, 0 firings, every reading since
  2026-09-06 — and was dropped on Daniel's word: "drop 4b.") **This count
  changed again the same day — see "Thirteenth reading" below, which adds
  a corner-mate-finish tier ahead of rule 2.**

  **Thirteenth reading, same day: "something fundamentally missing."**
  Daniel: once the black king is confined to exactly a corner and the one
  square adjacent to it (e.g. a8/b8), the king should march (by Chebyshev
  distance — "king with Chebyshev distance") toward the corner directly,
  rather than the queen continuing to shuffle the cage indefinitely, and
  the FINAL mating move should prefer the orthogonal "deadly embrace"
  square over a diagonal one. The corner-pair-confinement detector
  (`corner_pair_confinement`) and its target-square computation
  (`king_target_band`) were already established and exhaustively verified
  early in this session (2026-09-06/07) — but only wired into the
  multi-valued `daniel_kqk_allowed_v2`, never into the shipped
  single-valued `daniel_kqk`. The mate-in-one deadly-embrace preference
  was already in place and unaffected; the missing piece was purely the
  king being allowed to approach ahead of the queen once this exact
  confinement holds.

  Added as a new top priority tier (`king_target_band_march`, a
  deterministic pick from `king_march_multi`'s candidates — smallest
  Chebyshev distance to the nearest target square, cage-avoidance
  preferred, tie-broken by square index; Daniel has not ruled on this
  tie-break, the underlying rule is genuinely multi-valued). Confirmed
  against his own example
  ([FEN "8/8/8/8/5k2/8/8/K5Q1 w - - 0 1"]): without this tier, the policy
  cycled Qc6/Qd7/Qb5 forever once the black king reached {a8, b8}; with
  it, the king marches directly and mates in 25 white moves via the exact
  shape Daniel described (`Ka3→Ka4→Ka5→Ka6`, `Qb7#`/`Qa7#`-style deadly
  embrace).

  **Measured: still 100.0000%, and substantially more efficient** — mean
  dropped from 16.939 to **9.991** white moves, worst from 35 to **25**:

      [Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
      [Variant "From Position"]
      [SetUp "1"]
      [FEN "8/8/8/8/5k2/8/8/K5Q1 w - - 0 1"]
      [Result "1-0"]

      1. Qg2 Kf5 2. Qg3 Ke4 3. Qf2 Kd3 4. Kb1 Ke4 5. Qg3 Kd5 6. Qe3 Kc4
      7. Qd2 Kc5 8. Qd3 Kb4 9. Qc2 Ka3 10. Ka1 Kb4 11. Qd3 Ka4 12. Qc3 Kb5
      13. Qd4 Ka5 14. Qc4 Kb6 15. Qd5 Ka6 16. Qc5 Kb7 17. Qd6 Ka7 18. Qc6
      Kb8 19. Qd7 Ka8 20. Ka2 Kb8 21. Ka3 Ka8 22. Ka4 Kb8 23. Ka5 Ka8
      24. Ka6 Kb8 25. Qb7# 1-0

  **Fourteenth reading, same day: no cage-size preference when
  establishing knight-distance.** Daniel: rule 2's smallest-cage tie-break
  among knight-distance candidates is an assessment a human can't make in
  fast chess — drop it specifically for the one transition of
  ESTABLISHING the L position (cage + knight-distance both, for the first
  time, or after it was lost), where every same-side knight-distance
  cage-forming move becomes equally "the method." (Once already in the L
  position, this changes nothing — the exhaustive scan the turn before
  found that case never has more than one same-side candidate to begin
  with.) Mid-turn addition: "if our queen is at the edge with knight
  distance to the black king, we will always move inside the board" —
  layered on top, not a contradiction: when the current queen square is on
  the edge, prefer whichever candidates move off it into the interior,
  falling back to an edge-to-edge choice only if none exist.

  Measured as its OWN genuinely multi-valued policy
  (`daniel_kqk_allowed_kd_establish`, `full_solve_multi`): every one of
  White's allowed moves at every step must itself resolve to mate — the
  reported worst case is the maximum over ALL of White's choices along the
  way, not merely over Black's replies, i.e. the worst outcome a human
  could reach by picking any permitted move at any point.

  **Result: still 100.0000% (every allowed choice, at every step,
  resolves), mean 11.618 white moves, worst-case-over-all-choices 32**
  ([FEN "8/8/3k4/8/8/8/8/KQ6 w - - 0 1"], generated, checked, and traced
  by deliberately picking the worst of White's own allowed moves at each
  step, not just the worst Black defense):

      [Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
      [Variant "From Position"]
      [SetUp "1"]
      [FEN "8/8/3k4/8/8/8/8/KQ6 w - - 0 1"]
      [Result "1-0"]

      1. Qb7 Ke6 2. Qc7 Kd5 3. Qb6 Ke5 4. Qc6 Kd4 5. Qb5 Kc3 6. Ka2 Kd4
      7. Qc6 Ke5 8. Qd7 Kf6 9. Qe8 Kg5 10. Qe6 Kf4 11. Qd5 Ke3 12. Qc4 Kd2
      13. Qb3 Kc1 14. Ka1 Kd2 15. Qc4 Ke3 16. Qd5 Kf4 17. Qe6 Kg5 18. Qf7 Kh4
      19. Qf5 Kg3 20. Qe4 Kf2 21. Qd3 Ke1 22. Qc2 Kf1 23. Qd2 Kg1 24. Qe2 Kh1
      25. Kb1 Kg1 26. Kc1 Kh1 27. Kd1 Kg1 28. Qf3 Kh2 29. Qg4 Kh1 30. Ke1 Kh2
      31. Kf1 Kh1 32. Qg1# 1-0

  So the trade for "no assessment needed among knight-distance options"
  is real but bounded: worst case rises from 25 (the deterministic
  smallest-cage-first policy) to 32 white moves under the strictest
  possible reading of "any allowed choice is the method" — but the method
  stays exhaustively complete either way.

  **Bug found by Daniel, same day, in the corner-target-band king march
  itself.** [FEN "8/8/8/8/8/8/4Q3/3K2k1 w - - 0 1"]: the black king is
  confined to g1/h1 (a genuine corner pair against the queen on e2), and
  the correct play is for the queen to STOP MOVING and the king to walk
  around to a support square (f3) so the queen can deliver mate — but
  `king_target_band_march` played a queen move (`Qf3`) instead. Cause: the
  rule compared each candidate king square's own Chebyshev distance to the
  target band against the CURRENT square's distance, requiring STRICT
  improvement every single move. That fails exactly when the queen sits on
  the direct diagonal between the king and its target: from d1, the
  straight path to f3 runs through e2 (the queen's own square), so every
  OTHER adjacent square (d2, e1) only TIES at the same distance rather than
  improving on it — the greedy check found nothing and let the queen tier
  act instead, even though a detour (d1-d2-e3-f3) is still the shortest
  path overall.

  **Fixed by replacing the greedy one-ply check with a proper shortest-path
  BFS** (`dist_to_band`, multi-source from every target square, over the
  legal king-move graph at that queen position — never onto the queen's
  own square, never onto a stalemating square) in both
  `king_target_band_march` (the shipped single-valued rule) and
  `king_march_multi` (its multi-valued twin, same underlying bug). Verified
  directly against the broken position: `explain` now chooses `Kd2`
  instead of `Qf3`, and the full worst-case line reproduces Daniel's
  pattern exactly:

      [Event "KQK candidate method (Daniel's cage + knight-distance rule)"]
      [Variant "From Position"]
      [SetUp "1"]
      [FEN "8/8/3k4/8/8/8/8/KQ6 w - - 0 1"]
      [Result "1-0"]

      1. Qb7 Ke6 2. Qc7 Kd5 3. Qb6 Ke5 4. Qc6 Kd4 5. Qb5 Kc3 6. Ka2 Kd4
      7. Qc6 Ke5 8. Qd7 Kf6 9. Qe8 Kg5 10. Qe6 Kf4 11. Qd5 Ke3 12. Qc4 Kd2
      13. Qb3 Kc1 14. Ka1 Kd2 15. Qc4 Ke3 16. Qd5 Kf4 17. Qe6 Kg5 18. Qf7 Kh4
      19. Qf5 Kg3 20. Qe4 Kf2 21. Qd3 Ke1 22. Qc2 Kf1 23. Qd2 Kg1 24. Qe2 Kh1
      25. Kb1 Kg1 26. Kc1 Kh1 27. Kd2 Kg1 28. Ke3 Kh1 29. Kf3 Kg1 30. Qg2# 1-0

  Note the queen freezing on `e2` from move 24 while the king walks
  `d2-e3-f3` (moves 27-29), then `Qg2#` — exactly Daniel's stated pattern.

  **Measured after the fix: BOTH policies still 100.0000%.** The
  deterministic single-valued `daniel_kqk`: mean 9.882 white moves (was
  9.991), worst still 25. The multi-valued
  `daniel_kqk_allowed_kd_establish`: mean 11.275 white moves (was 11.618),
  worst-case-over-all-choices **30** (was 32, at the same root above).
  Daniel also asked to confirm mate-in-one still takes precedence
  regardless of whether the mate arises from this pattern or not — it does
  unconditionally (`mate_in_one_q` is checked first, before this or any
  other tier, unchanged by this fix), and the exhaustive re-audit (100%,
  0 unresolved, both policies) is itself the confirmation that nothing
  elsewhere broke.
