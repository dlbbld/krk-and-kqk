# KQK quarter-board: reach the final cage before mating under M2

Daniel approved the intended example and its route on 2026-10-22:

```text
White Kc6, Qf7; Black Kd8; White to move
1. Kb6 (L3) Kc8 2. Qe7 (L2) Kb8 3. Qd7 (L1) Ka8 4. Qb7# (M2)
```

## Adopted change and scope

L1 now says "without reaching or crossing Black's rank or file", replacing
"without going past Black's rank or file". The production controller adds
those two destination exclusions to L1 only. L2 retains its existing wording
and one-line-cage condition. No mate-in-one override, extra phase transition,
mate filter or additional playing instruction is added.

The original L1 selected Qf7-d7#, a legal guarded queen move that reached
Black's file. This gave checkmate but not the final cage promised by phase
four. The continuation "after any Black move" does not itself prohibit a
mate: chess ends the game, and there is no reply to continue from. The missed
review issue was the mismatch with the stated intermediate result, rather
than an invented move or an incorrect checkmate classification.

Gemini's initial restriction was not supported by the old text, and its
claimed escape to e8 was a chess error. Daniel's present decision deliberately
changes that old text. Historical independent reports and their inputs remain
frozen; their successful figures describe the previous method. The revised
method has local checks, not a new independent Gemini/Grok derivation.

## Retained source and reproduction

Production source and checker commit:
`2cd1cd3` (the exact source is retained in Git).
The subsequent test-only commit `677c184` replaces an earlier regression
that explicitly expected an L1 mate. Both have runtime source identity
`56830c5f8fb69c2e`; the preceding controller was `4dcfaaa6a4cb8464`.
The final checker snapshot is `e2dc75fbc4f6e7a0d9ad5cab13cb1779a4493f28`.
At recording time, runtime identities reconstructed from both this commit
and `2cd1cd3344d77af93720293387ccca482a06dc37` matched the current source
and native executable. The two final checkers' LF-normalized bytes also
matched that final committed snapshot.

The document model initially retained the pre-alignment M1/M2 names. Its
first run found the same moves and values, but 4,792 selecting-label
differences. That failed comparison is retained as
[legacy-label-comparison.json](evidence/kqk-quarter-l1-final-cage/legacy-label-comparison.json),
using checker LF SHA-256
`5226902c1bfe4d659ab33e3b5017aadc4db729644019f46d1496476aa7a619fa`
from `2cd1cd3`. Commit `975eb57` corrects only those checker labels to the
already-adopted M1 approach / M2 mate names. It does not change moves.

The first graph checker also incorrectly demanded the final cage before
Black's reply. Kc3/Qb6 against Ka3, L1 Qb4+ Ka2, demonstrates why that
test is too strong: Black's forced reply completes confinement. The
corrected checker in `380da2f` follows the written timing and still rejects
every terminal L1 move. This is a checker correction, not an additional
playing exclusion. The original checker snapshot remains in `2cd1cd3`.

The approved [PGN](../docs/methods/examples/kqk-quarter-final-cage-before-mate.pgn)
and a native Rust regression follow the four moves in all eight orientations.
The document model independently derives the new L1 exclusion.

```text
cargo test --release --lib --tests
cargo build --release --bins
python -X utf8 -B tools/checks/kqk_quarter_document_model.py --output target/kqk-quarter-l1-document-model.json
python -X utf8 -B tools/checks/kqk_quarter_l1_check.py --output target/kqk-quarter-l1-check.json
python -X utf8 -B tools/checks/move_choice_counts.py --output target/kqk-quarter-l1-move-choice-counts.json
```

The graph checker independently replays all legal moves and every Black reply,
recomputes universal mating values, checks both turns for repetition, verifies
the supplied PGN against stored continuations, and tests that every reached
L1 choice is nonterminal and every Black reply produces the final cage. A
checking L1 move may force Black into the final two-square confinement;
the phase-five condition is checked after Black's reply as instructed. Its use of
the older repetition helper normalizes B4 to B3 for their identical
"continue with B1" context and adapts M1/M2 to its older approach/mate names;
no move or actual graph rule label is changed.
The all-state result check deliberately follows actual reached continuations,
rather than invoking L1 inside starting pictures owned by phase zero.

## Review procedure

The initial-review prompt now explicitly requires checking phase results,
including unexpected terminal wins. Such an outcome must be reported rather
than silently treated as satisfying an advertised intermediate position, or
silently filtered out of the candidate set. The distinction between chess
success and instruction consistency remains explicit. Existing frozen review
packets are unchanged; the updated prompt applies to future packets.

## Results

The retained [document-model comparison](evidence/kqk-quarter-l1-final-cage/document-model.json)
derives all 293,144 reached states independently, with no gaps, problems,
candidate differences or selecting-rule differences against the controller.
Its LF checker SHA-256 is
`3ed02f8b34ba9f1bd6485b47e06bc74a165a68f1f71810e6863ae0ca44bf1c09`.

The separate [graph check](evidence/kqk-quarter-l1-final-cage/graph-check.json)
replays all White choices and legal Black replies, verifies successor boards
and universal mating values, and checks repetition on both turns. All 144,508
legal starts mate under every choice and reply. The maximum remains 37 White
moves; the per-start longest-length sum is 2,245,292, giving mean
`2245292/144508 = 15.537492733966285`. Compared with the previous controller,
the sum increases by 888 and the reached graph has 16 additional states.
The maximum excludes a fifty-move claim from the stipulated zero clock.
The repetition check finds no threefold path. Every one of the 3,608 reached
L1 choices is nonterminal and reaches the final cage after each Black reply.
The approved PGN follows exactly L3, L2, L1 and M2 and ends in mate.
Graph-checker LF SHA-256:
`46c9a6de65a215d7a19a8a3f705a76b9279329a557937aa0ba3fccae75105622`.

All 98 native Windows library/integration tests pass, including the example
in eight orientations. The six instruction-packet controls, two repetition
controls, continuation-text check, document gates and formatting checks pass.
The fresh [move-choice counts](evidence/kqk-quarter-l1-final-cage/move-choice-counts.json)
cover all six production graphs and retain every existing uniqueness marker.
This is the current marker-count snapshot for runtime `56830c5f8fb69c2e`.
Raw retained JSON bytes are copied unchanged; checker hashes explicitly use
LF normalization. The full graph is reproducible from the committed source;
its raw SHA-256 is retained in the graph-check result rather than committing
the approximately 145 MB export.

## Separate remaining question: A1 can mate

The graph still has 200 terminal mating choices labelled A1 (counting
position-and-method states, not distinct geometric positions). For example,
fresh-start Kb6/Qd7 against Ka8 selects A1 Qb7#, which makes a four-square
cage and mates. Its FEN is `k7/3Q4/1K6/8/8/8/8/8 w - - 0 1`.
This satisfies A1's smaller-cage result, unlike the former L1 move that lost
the cage, but still ends before its written Black-reply continuation.
Daniel's approved L1 change does not adopt a global ban on mates outside
Z1/M2. That broader presentation/playing choice remains open; no unrequested
filter or exclusion has been added to A1 or another rule.

### Daniel's Qb2 example: confirmed A1 continuation mismatch

After adopting the explicit DEEP RED review requirement, Daniel supplied
White Kc6/Qb2 against Ka8, fresh start:
`k7/8/2K5/8/8/8/1Q6/8 w - - 0 1`.
There is already a cage: the a8-b2 rectangle has 14 squares and our king
on c6 is outside it. Phase zero does not apply; phase one is skipped.
The controller selects A1 Qb7#, not B1. The guarded destination creates a
four-square cage, which is allowed because only six-square cages are
forbidden. Independent python-chess confirms the legal start, legal move,
checkmate and absence of any Black reply.

**DEEP RED — INSTRUCTION/CONTINUATION MISMATCH.** A1 says "Then after any
Black move, proceed to phase three." The actual line is `1. Qb7#`, so that
Black reply and continuation cannot occur. The smaller-cage result is
achieved, but the continuation fails Daniel's explicit review standard.
This is an additional witness of the open A1 issue, not a B1 failure or a
new playing change. The full graph's terminal-choice labels contain Z1,
A1 and M2 only; it reports no reached B1 terminal choice. Checked snapshot
`0851f70`, unchanged runtime `56830c5f8fb69c2e`.

## Discussion: describe the boundary through the cage

Daniel proposed replacing the Black-rank/file boundary wording in L1/L2
with retention of a one-line cage and its existing corner. This is discussion
only, not an adopted instruction or controller change. Reviewed snapshot
`3c9ec27`, runtime `56830c5f8fb69c2e`.

The proposed shared condition is "retaining a one-line cage with the same
corner". Keep the existing destination-safety conditions in both rules and
L2's orthogonal movement, distance minimum and forbidden-cage exclusion.
Put the retention condition inside the availability test, before choosing
the move reducing distance as much as possible.

The corner qualification matters. With Ka1/Qg8 against Kh6 the current
one-line cage has corner h1. Qg4 is a legal queen move and leaves a one-line
cage, but its corner is now h8. Retaining merely *a* one-line cage would not
exclude that crossing; retaining the same corner does.

Geometrically, the corner identifies which side of the queen's rank and file
Black occupies. Reaching either Black line leaves no cage, while crossing
one changes the corner. Thus a retained cage with the same corner excludes
both reaching and crossing. In L2 the current cage requirement already
excludes reaching, so replacing "without going past" with "without reaching
or crossing" alone would clarify wording without changing its moves.
The proposed cage-based replacement of both conditions expresses that same
restriction with one geometric task.

For L1 the existing full-graph check proves that every reached candidate
already retains a geometric cage before Black replies; its tabulated lock
retains one interior line. Strict side preservation gives the same corner.
Conversely, the new proposed retention condition implies strict side
preservation and cannot add a previously excluded L1 candidate. Consequently
the formulations preserve choices on current reached play. This is not a
claim about arbitrary forced continuations inside phase-zero starting pictures,
nor a new all-start measurement or independent AI review.

Recommendation: retain shared L1/L2 instructions rather than duplicating rank
and file versions. If coordinate wording is preferred instead, rank play
needs only the Black-file boundary, and file play only the Black-rank boundary.
The queen's other coordinate remains fixed on its existing cage wall.

## Discussion: explicitly permit A1's mating outcome

Daniel stated that A1's mating moves should be kept and proposed:
"If this move produces mate, we are finished. Otherwise, after any Black
move, proceed to phase three." This is a clear explicit terminal branch:
it would resolve the continuation mismatch without removing a prescribed
move or adding a mate search. The assessment recommends this wording;
the present discussion does not edit the adopted instructions or controller.

Daniel also asked whether B1 can terminate with mate. In the retained full
graph for runtime `56830c5f8fb69c2e`, B1 selects moves in 78,096
position-and-method states, with 360,968 distinct White choices and no
terminal B1 choice. These are the B1 counts in the retained move-choice
snapshot, combined with the graph check's complete terminal-rule inventory.
A direct reread verified the raw graph hash against that retained receipt.
The scope is every B1 invocation actually reached from any legal start,
not an artificial call ignoring phase entry. Thus no analogous B1 mating
branch is needed for the current method. Reviewed snapshot `66c96dc`, with
unchanged runtime identity.

## Adopted cage-based L1/L2 wording, 2026-10-22

Daniel explicitly approved "retaining the one-line cage with the same
corner" for both L1 and L2. It replaces the coordinate boundary clauses,
and in L2 combines that restriction with the previous one-line-cage clause.
Destination safety, orthogonal L2 moves, distance minimization, forbidden
cages and continuations remain unchanged. The explanatory example now says
that immediate Qd7 would lose the cage. The example implementation retains
its equivalent coordinate predicates; no production source changed.

The literal document model now uses the geometric retention condition.
The committed comparison checker verifies the exact hash of the previous
fully checked production graph, extracts every reached L1/L2/L3 state,
and checks the geometric model's moves and selecting rules against it.
Its expected state count comes from the retained full-model result, preventing
an accidentally incomplete phase-four subset from passing.

Source and checker snapshot: `3c79d61c1ee6bf204f7368293ae802f463655f25`.
Runtime remains `56830c5f8fb69c2e`. The
[retained comparison](evidence/kqk-quarter-l1-final-cage/cage-wording-comparison.json)
checks all 13,072 reached phase-four states with zero differences. Checker
LF SHA-256: `fdb018d5d42a2e2a9658caa2e42061cb85c3666b6f3495caace22f332233d685`.
Model LF SHA-256: `b63a76b415a2d439420718769dc64b9149aaf403cacc08fd033b5accacd627e6`.
The prior full graph, results and model snapshots remain unchanged. This
scoped comparison preserves their applicability to reached play; it is not
a new global census or a new independent AI review. Six instruction-packet
controls, continuation-text checks, document gates and whitespace checks pass.

Reproduce from the committed snapshot, generating the graph with the retained
full-graph checker first if the ignored export is no longer present:

```text
python -X utf8 -B tools/checks/kqk_quarter_cage_wording_check.py --graph target/kqk-quarter-l1-final-cage.tsv --output target/kqk-quarter-cage-wording.json
```

## Check: A1 can identify mate by its four-square result

Daniel proposed an explicit geometric ending rather than an unspecified mate
test: "If this move results in a four-square cage, this is mate and we are
finished. Otherwise, after any Black move, proceed to phase three."
This proposal is valid for A1's current candidates. It is recommended for
adoption; this check does not edit the playing instructions or controller.

A four-square quarter-board cage is two by two. Black occupies its sole
interior square, diagonally next to the queen. A1 therefore cannot use the
"not attacked" alternative: the queen must be guarded by our king. The
queen controls both other escape squares, and Black cannot capture the
guarded queen. This is mate. The conclusion relies on A1's existing safety
condition; a purely geometric four-square cage with an unguarded queen is
not necessarily mate.

The committed checker `tools/checks/kqk_quarter_a1_finish_check.py`, snapshot
`4bdff9c7d654fdf548f807b9f4fdb1c1a27ec024`, verifies the retained full graph's
identity and compares every A1 choice's resulting cage size with its already
independently verified terminal status. Across all 131,720 reached A1 choices,
the 200 four-square results are exactly the 200 mating choices: no smaller-
cage continuation is lost and no larger-cage A1 mate is omitted by the test.
An independent python-chess check also confirms mate for all 20 possible
guarded four-square placements with our king outside the cage, covering all
four corners. The
[retained result](evidence/kqk-quarter-l1-final-cage/a1-four-square-check.json)
contains the full size histogram and identities. Runtime stays
`56830c5f8fb69c2e`; checker LF SHA-256 is
`2b7320c4b4fbc65b6e9d41f2436d3892ae1e7444be0afbd1c6ccb67f3a34841a`.
This is a scoped local check of the proposed ending, not a new independent
AI review or confirmation that the entire method is finished.

Reproduce from the committed checker snapshot and the retained graph identity:

```text
python -X utf8 -B tools/checks/kqk_quarter_a1_finish_check.py --graph target/kqk-quarter-l1-final-cage.tsv --output target/kqk-quarter-a1-four-square.json
```
