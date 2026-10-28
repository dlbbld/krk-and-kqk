# Knight Push overall development review — 2026-10-28

Reviewed candidate: `852249f4d8c554235ba9792696364fbcff8d6587`.
Runtime source identity: `1785c5ee1ee72bd7`.
Supplementary checker: `f565714baa84ca09abc9c7a938321b1a13ca18f3`.

This is a code-aware development review, not an independent instruction-only
AI review and not evidence of human usability. The candidate's playing text
and all 22 runtime source files remain unchanged during this review.

## Verdict

No chess failure or controller/instruction mismatch was found in the completed
checks. Knight Push is a self-contained four-phase method, with its own
controller, geometry, legality helpers, held direction, tests and document
model. It shares cage vocabulary and build/shrink/mate patterns with the other
methods; it does not call their playing controllers. This establishes
implementation separation, not historical originality or ease of learning.

The current rules are a suitable frozen candidate for a fresh instruction-only
review. The remaining support-tool and documentation findings below should be
finished before describing the development work as complete. Publication
readiness and human usability remain pending.

## Findings

### KP-R1 — P2: example games and PGN tools do not yet support the new method end to end

`tools/kqk_pgn.py:11` exposes only the default Knight Approach and `--half`.
It cannot select Knight Push. `tools/checks/example_games_check.py:26` has no
Knight Push selector, and its `method_of` function at line 41 falls back to
KRK half-board for a filename such as `kqk-knight-push-longest.pgn`.

There is no committed Knight Push full-game teaching example under
`docs/methods/examples/`; the method document currently contains just the
requested inversion explanation. Passing the current example checker
therefore does not establish any Knight Push example coverage.

Add a Knight Push export selection, explicit example-file routing, and fresh
current-rule PGNs covering held rank/file play, inversion, waiting and a longest
defence. Replay them against the current graph and label their source. These
are support changes; they require no new playing rule.

### KP-R2 — P3: integrate Knight Push's finishing-table coverage into the main runner

`tools/checks/kqk_final_cage_table_check.py:22` lists only queen quarter-board
and Knight Approach, and its full-domain CLI comparison selects Knight
Approach's `finish-squares`. Knight Push owns a separate geometry module and
final-cage function, so this existing check must not be cited as a direct
full-domain check of its own finish detector.

The new review checker closes the immediate coverage gap: its direct comparison
of Knight Push's own `finish-squares` output on all 144,508 legal starts finds
896 final cages and zero differences from the written definition/table. It also
checks the eight literal table rows and all selected M1/M2 states. The document
model pairs complete reachable play and the graph replay checks legality and
mate. Integrate this new check into the main runner, or extend the shared
checker to include the same direct comparison, so routine future verification
keeps this coverage. The production detector did not require a correction.

### KP-R3 — P3: review guidance still lists five methods

`docs/instruction-litmus-test.md:58` describes six packets, but its table and
old five-method review order omit Knight Push. `README.md:26` still says the
instruction-only exporter covers five methods. The actual builders include
Knight Push and the staged builder successfully exports its own frozen packet.

Update the inventory and distinguish a standalone Knight Push review from
Daniel's existing ordered review round. Do not silently change that ordered
round, or revise historical release counts which correctly describe release
0.5.0.

## Scope point: the direction-specific first rule is not a global cage restriction

FR1 makes only a queen one-rank quarter cage; FF1 makes only a queen one-file
quarter cage. This requested restriction passes. FR2/FF2 still follow their
unchanged knight-distance, same-corner and non-increasing-span conditions.
They can create the opposite one-line orientation, including the final cage.

A concrete reached witness is Ka1/Qb5 against Kg6, White to move
(`8/8/6k1/1Q6/8/8/8/K7 w - - 0 1`):

1. A1: Qe5, ...Kh7.
2. The cage spans four ranks and four files, so choose rank play.
3. FR1 supplies no one-square move to a one-rank cage. FR2 permits Qg5, ...Kh8.

Qg5 makes the h8 final cage, which is a **one-file** cage, while retaining the
four-rank span. The graph contains this line (1241 → 144703 → 1426), as well
as the same FR2 choice with already-held rank memory at node 188059. This is
agreement between the written rule and controller, not a newly discovered
losing line. The file-play reflection is analogous. Do not claim that every
one-rank cage originates exclusively in rank play, or vice versa. A broader
restriction would be an additional method change; none was adopted here.

## Tests and evidence

| Check | Result |
| --- | --- |
| Knight Push universally mating starts | 144,508 / 144,508 |
| Maximum / mean per-start longest game, White moves | 30 / 12.989869072992498 |
| Reached production states / document-model pairs | 213,252 / 288,352 |
| Document-model gaps / mismatches | 0 / 0 |
| Third board visit on one path, either turn | 0; 250 controls pass |
| Own finish detector versus written definition/table | 144,508 starts; 896 final cages; 0 differences |
| Rust / Python tests | 130 / 75 pass |
| Independent graph replay | All seven method variants pass, plus 400 full games each |
| Live checks of documents, continuations, markers, exits, conditions and history | 32 / 32 pass |
| Release build, formatting, Clippy with warnings denied and document gates | Pass |

The (*) rules are exactly FR1, FF1, FR3, FF3 and M2. All four phase exit
statements hold, no true tested condition is skipped for lack of a move, and
every mating choice belongs to C1, A1 or M2, which explicitly authorize mate.
Other methods retain their current mating bounds.

The [permanent audit and evidence](../../decisions/knight-push-overall-review-2026-10-28.md)
retain exact identities, raw checker outputs, a verified 30-move witness,
driver snapshots and the frozen review packet. Source hashes use LF
normalization and all runtime files match the committed candidate. The original
Python run had two missing legacy build-path errors; all 75 tests pass after
routing that example generator to the WSL binary. Both logs and the resulting
original wrapper exit status are retained, rather than hidden. No method check
failed. Validation used Ubuntu/WSL with separate build artifacts; native Windows
Rust execution is not claimed. The Rust command outcomes are in this chat;
there is no separate saved Rust log.

The average is the equally weighted mean of each legal start's longest
permitted continuation, taking every allowed White choice and every legal
Black reply. It is not a random-play or human-play average. The half-move
clock starts at zero. No additional error allowance is inferred from the
30-move bound.

The supplementary checker tests 536,984 selected rule/move/continuation
combinations and 1,706,016 transformed states across all eight board
symmetries, including identity. It checks held directions, FR1/FF1 orientation,
FR2/FF2 span/corner conditions, inversion corners, the existence and distance
properties of waiting targets, FR5/FF5's asserted starting position, finishing
table rows and mating destinations. This adds observations, not safeguards or
new choices in the production method.

The code-aware document model is valuable agreement evidence, but comes from
the same development process as the controller. Full-domain success does not
prove that a fresh reader will infer the same candidates or find the method
easy to use.

## Player burden and boundary review

The player remembers the current phase/continuation and, after selection, rank
or file play. The corner is read from the current cage rather than remembered
through inversions. The waiting target is recomputed from the current queen
and cage. The fixed finishing table supplies the support and mating squares.

Phase one requires geometric cage recognition, outside-king placement, the
knight-from-corner exclusion and local queen safety. Phase two requires finding
the minimum safe same-corner cage among legal queen moves, including diagonals.
Phase three requires five rules in priority order, the held direction,
direction-specific first-rule cages, span comparison, knight distance, corner
preservation or inversion, and king distance to the waiting target. Phase four
requires the matching table row and the closest available outside king move,
including a detour if needed. These are usability predictions, not human trial
results.

The audit checks arrival on the waiting target and already occupying it,
edge inversions, final cages from earlier phases, equal-span choice, ties,
direct-rule versus phase-entry continuations, goals after Black replies,
explicit terminal authorization, and repetition with method memory ignored.
No extra global stalemate filter, engine choice, lock-square exclusion or
fallback was added to make the test pass.

The waiting-target definition's reference to four diagonals deserves a fresh
reader's boundary assessment: an edge queen has fewer on-board diagonal
neighbours. In reached play, earlier rules supply a move whenever that target
would be off board; every actually used waiting rule has a valid target. That
fact adds no check for the player. Rank/file-count definitions remain deferred
by Daniel; the inclusive-block definitions and ordinary board counting are
what the current implementation uses. No wording or playing change was made.

## Fresh Grok review

A staged packet was generated from candidate `852249f4d8c554235ba9792696364fbcff8d6587`.
Its initial ZIP contains only `instructions.md` and `prompt.md`, with the
Plan of play, definitions and instructions; explanations, code, prior reviews
and measured results are excluded. The coordinator manifest identifies every
input and the later comparison source. Packet generation is not an AI run.

Give a fresh isolated Grok context **only `01-initial.zip` initially**, not
this report, the evidence directory, the coordinator manifest or author-source
ZIP. Freeze its initial reading, rule account, derived implementation, games,
usability predictions, access record and hashes before the measurement stage;
freeze that stage separately before code comparison. Retain instruction-gap
and continuation findings even if play mates. The later comparison needs
per-state candidates, replies and successor memories, not just equal averages.

This review does not replace either independent AI review or actual human
practice required by `publication-readiness.md`.
