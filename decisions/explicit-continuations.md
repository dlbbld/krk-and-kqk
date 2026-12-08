# Explicit continuations instead of a general phase-Result check

2026-10-15. Daniel decided that "How to perform the instructions" must not
contain a playing check that the player applies after every move or Black
reply. Every exit belongs in the rule that makes the move. PROJECT_DNA records
the standing decision under "No general playing checks". This is development
work. It does not pass the publication gate.

## What was wrong

The KRK quarter-board document said, under "How to perform the instructions":
"After Black's reply, proceed to the next phase if the current phase's Result
is reached. Otherwise follow the rule's continuation. Complete any two-move
manoeuvre or finishing sequence as directed." That is a playing instruction
placed among the reading conventions. It asks the player to check the phase
Result after every Black reply. The two-move manoeuvre it mentions is already
expressed by R3's continuation. The explanations repeated the general check:
"At each turn, look at what is already achieved."

Two other documents had no such sentence, but in some positions their written
continuations named a rule that the controller does not play. In these cases
the controller selects the phase from the position, so it supplied a check
absent from the text. This was found while reviewing the queen half-board
(finding H1), then measured for all four methods.

## Measurement

For every White move with a Black reply in the complete exported graph, the
checker asks one question: is the rule played at the next state one that the
moving rule's written continuation allows? Under the previous wording, these
edges failed:

| method | rule | gap edges | what happens after Black's reply |
| --- | --- | ---: | --- |
| KRK quarter-board | B4 | 320 | Black's move completes a cage; R1 follows |
| KRK quarter-board | FR2, FF2 | 8 each | the king move completed the final cage; MR1/MR2 or MF1/MF2 follow |
| KQK cage-knight | C2 | 256 | Black's move completes a valid cage; K1 (248) or F2 (8) follows |
| KQK half-board | B2 | 256 | Black's move creates a cage; FR5/FF5 (208) or FR6/FF6 (48) follows |
| KRK half-board | none | 0 | B2 and B3 never leave a cage after Black's reply |

Examples:

- Quarter-board B4: White Kb1/Ra1 against Kd2, Ra2, then Kc3.
- Cage-knight C2 and queen half-board B2: White Kb1/Qd7 against Kc3, Qh3,
  then Kb4.

The independent document-only model of the queen half-board also finds
exactly these 256 states. It was written from the instruction text alone in
the review of 2026-10-14. Under its literal reading, B1 would move the queen
again. Every start still mates and every per-start bound is unchanged. The
count of FR1/FF1 edges that would need an exit is **zero**. The earlier TASKS
note naming them was inaccurate: FR1/FF1 never complete the final cage.

## Change

All changes are to text only. No controller changed: the runtime source
identity stays `0fa00e1aa6006342`.

- KRK quarter-board: the paragraph is deleted.
  - B4: "Then after any Black move, proceed to phase three if there is a cage;
    otherwise continue with B1."
  - FR2/FF2: "Then if there is the final cage, after any Black move, proceed to
    phase five. Otherwise, after any Black move, continue with FR1/FF1."
  - The explanations no longer tell the player to look at what is achieved at
    each turn. They state these exits instead.
- KQK cage-knight C2: "Then after any Black move, proceed to phase two if there
  is a valid cage; otherwise continue with C1."
- KQK half-board B2: "Then after any Black move, proceed to phase two if there
  is a cage; otherwise continue with B1."
- KRK half-board: unchanged. Its B2/B3 continuations are correct as written.
  This record originally added that the whole method was correct; that was
  wrong for FR4, as the correction at the end of this record explains.

The remaining reading conventions are kept: rule order, free choice among
allowed moves, and entering or skipping a phase when a continuation says to
proceed to it. These say how to read a continuation. They are not checks made
on every turn. The queen half-board's global stalemate prohibition is the one
remaining general playing rule. TASKS already schedules its replacement by
concrete rules.

## Result

With the current wording, every continuation of all four methods agrees with
the rule actually played, over the complete graphs:

| method | edges checked | gaps | starts mating | maximum | mean of per-start longest lines |
| --- | ---: | ---: | --- | ---: | ---: |
| KRK quarter-board | 2,559,304 | 0 | 175,168 / 175,168 | 36 | 24.956658750 |
| KRK half-board | 1,097,328 | 0 | 175,168 / 175,168 | 47 | 21.982188528 |
| KQK cage-knight | 1,764,080 | 0 | 144,508 / 144,508 | 32 | 14.722672793 |
| KQK half-board | 1,084,544 | 0 | 144,508 / 144,508 | 47 | 19.301491959 |

The graphs are the measured ones: the controllers did not change. The queen
half-board payload hash, `113c6a4f…f81070`, equals the one in
`kqk-half-remove-evade-results.json`.

Every conditional exit is checked by its written condition. The checker
evaluates the condition from the position, after White's move or after
Black's reply as the wording places it. The next rule must belong to the
branch that the condition selects:

| method | rule | exit | restart |
| --- | --- | ---: | ---: |
| KRK quarter-board | B4, cage after Black's reply | 320 | 3,080 |
| KRK quarter-board | R1, one-line cage | 720 | 31,360 |
| KRK quarter-board | R2, one-line cage | 88 | 6,544 |
| KRK quarter-board | FR2 / FF2, final cage | 8 each | 400 each |
| KQK cage-knight | C2, valid cage after Black's reply | 256 | 3,632 |
| KQK cage-knight | K2, final cage | 3,368 | 61,336 |
| KQK cage-knight | F3, final cage | 2,056 | 78,480 |
| KQK half-board | B2, cage after Black's reply | 256 | 3,656 |

The checker has two negative controls; if either fails, the run fails:

- **The previous wording** must reproduce exactly the gap counts above.
- **The inverted conditions** must flag every one of the 195,968 conditional
  edges. The two branches of each rule lead to disjoint sets of rules.

## Limits

The checker compares rule labels, not moves. It confirms that each
continuation leads to the right rule. It does not check that each rule's move
set matches its text; the existing per-method rule checkers do that, and so
does the document-only model for the queen half-board.

The first version of this checker, at `0c41f5b`, accepted either branch of a
conditional exit. It argued that this was sound because the controllers choose
the phase from the position. In its review of `92f54fe`, Codex pointed out that
this relies on the controller being checked (finding V1). Codex then verified
the B4, FR2, FF2, C2 and B2 branches with independent position checks, and its
counts agree with the table above. Since `2ca8d5f`, the standing checker
evaluates every condition itself, using predicates written from the documents'
definitions. That extends the check to R1, R2, K2 and F3.

## Reproduction

Rule changes: commit `0c41f5b`. Condition-aware checker: commit `2ca8d5f`.
Runtime source identity `0fa00e1aa6006342`, unchanged by both. Executed
natively on macOS with release binaries built from that source:

- `krk_daniel` SHA-256 `c9534038…ebddea878`;
- `kqk_daniel` SHA-256 `f384364b…14155c95`.

```
cargo build --release --bins
python3 tools/checks/explicit_continuations_check.py --output decisions/evidence/explicit-continuations-results.json
```

The default output is `target/explicit-continuations.json`. On Windows the
checker runs the Linux binaries through WSL. Checker SHA-256, UTF-8 with LF
line endings: `614067c1197a3ff27a1915ab8b81cd46e49d0e771755151fed5841f8711970a6`.
The [raw result](evidence/explicit-continuations-results.json) records every
graph payload hash, audit and gap example.

## Later update

On 2026-10-15 the quarter-board FR2/FF2 rule was split into FR2/FF2 "Build
the final cage", which proceeds to phase five unconditionally, and FR3/FF3
"Approach", which always continues with FR1/FF1. The checker's tables changed
accordingly, at `a98d7c9`, so FR2/FF2 are no longer conditional exits. The
checker now also verifies that every FR2/FF2 move leaves the final cage and no
FR3/FF3 move does. See [the split record](krk-quarter-final-cage-split.md). The
results above remain the evidence for runtime source `0fa00e1aa6006342`.

## Correction: KRK half-board FR4 had no continuation

This record said that every continuation of all four methods agreed with the
rule actually played. For KRK half-board FR4 that was false. Until `c3935ad`
FR4 read: "move the rook along its file onto the black king's rank to check.
If that is rank 1 or rank 8, it is mate". It gave no continuation for a check
on any other rank. Codex made the continuation explicit in `c3935ad`, and
Daniel asked why this checker had not caught it.

The checker never read the documents. It compared the controller with a
hand-written table, and for both half-board methods that table gave all six
FR and FF rules "continue with FR1" or "FF1" in one line, without checking
each rule's text. FR4's missing continuation was supplied by the table, and
the controller agreed with the supplied one.

Since `0481ab7` the checker also checks the documents' own text:

- `TEXT` records every rule's continuation word for word. A run fails if a
  document's rule has a different continuation, has none, or is missing from
  `TEXT`.
- A rule recorded as ending play must contain its stated phrase. If it is a
  single-move rule, every one of its moves in the graph must end play.
- Every labelled rule with a continuation must have a meaning in the
  allowed-rule table, and every table entry must have a continuation in
  `TEXT`. This removed the queen half-board table's stale FR3/FF3 entries.
- A negative control restores FR4's old wording. The text check rejects it.
  Recorded as an ending rule instead, 2,280 of its moves in the graph would
  not end play.

All four methods pass at runtime source `e36959685059f44d`, which builds the
`0481ab7` source: 28, 22, 13 and 22 document rules with no text problems and
zero continuation gaps. The same run also recorded a FR4/FF4 asymmetry for
Daniel. In the KRK half-board, FR4 now continues with FR2 and states the mate
on rank 1 or rank 8. FF4 still continues with FF1 and does not mention the
mate on the a-file or h-file. Daniel then decided that FF4 must match: it now states the mate on the
a-file or h-file and continues with FF2. Its 2,280 non-mating reply edges
lead only to FF5 or FF3, never to FF1, just as FR4's lead only to FR5 or FR3.
The checker's `TEXT` and table were updated with it.

Checker SHA-256 (LF):
`34af032193f37e429e1159e5368d345e9978247f08283bf9302a45db3b204094`.
The result is in [the text-check result](evidence/explicit-continuations-text-results.json).

## Symmetry and precision

Daniel noticed the same day that FR4 and FF4 had drifted apart, with FR4
continuing with FR2 and FF4 with FF1, and that neither was precise. After a
non-mating check, Black stands on the line next to the rook, so the cage
cannot be tightened and FR1/FR2 or FF1/FF2 cannot apply. He set the
continuations to FR3 and FF3. The 2,280 non-mating reply edges of each lead
only to FR3/FF3 or FR5/FF5, so no move changed.

Two blind spots let this pass. Nothing compared rank and file continuations.
And the checker asks only whether a continuation is correct: "continue with
FR2" allows FR2 onwards, so a correct but loose continuation always passes.

Since `37dfdd6` the checker:

- requires every FRn/FFn continuation pair to mirror each other, swapping rank
  and file wording. The drifted pair serves as a negative control;
- reports, without failing, any "continue with X" whose next rule in the
  graph is never X.

At that snapshot the report is empty for the KRK half-board. For the KQK half-board it
lists FR4/FF4: they continue with FR1/FF1, but the next rule is never before
FR5/FF5. That is for Daniel to decide.

Checker SHA-256 (LF): `8a7b1a6eff85d28d38069b6bdbc167dd42092df69808297bbf0c17eaa1cb86ac`. Runtime source `e36959685059f44d`, unchanged.
The result is in [the symmetry result](evidence/explicit-continuations-symmetry-results.json).

Daniel subsequently approved separate special/standard queen checks and
direct continuations to the renumbered king approach: FR4/FR5 continue with
FR6, and FF4/FF5 with FF6. The
queen check record (removed on 2026-11-30, kept in release 0.8.0) retains the new implementation,
merged checker identity and final continuation evidence. The earlier results
above retain their original source and checker snapshots.

## Whole-rule symmetry

At Daniel's request the symmetry check now covers whole rule bodies, not
only continuations. Since `f82a0a7`, every FFn rule must be its FRn rule with
rank and file swapped, in every method. In the KQK half-board it found FF5's
"A check on file a or file h is mate", where the mirror of FR5 and the rook
method's FF4 both read "the a-file or h-file". FF5 now uses that wording.
This is a text change only.

One asymmetry remains and is reported on every run as known: KRK half-board
FF2 alone carries "(never increases distance to mate)". That is an open
TASKS item for Daniel. Two controls must fail the body check: the rook FF4
as it read before `497726e`, and the queen FF5's former wording.

Runtime source `3ac48e7b59b4ac3d`. Checker SHA-256 (LF): `434fd6bee06930ddb46bdc7498c9051080949d6462303dd11c4d9dbf8bf63a5e`.
The result is in [the body-symmetry result](evidence/explicit-continuations-body-symmetry-results.json).

