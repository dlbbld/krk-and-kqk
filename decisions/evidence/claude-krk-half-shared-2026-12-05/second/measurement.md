# Measured result: KRK half-board (stage two assessment)

Date: 2026-12-05.

## Frozen inputs

Hashes are from `frozen-input-sha256.txt`, supplied by the coordinator.

| File | SHA-256 |
|---|---|
| `selector.py` (main reading) | `dd422f22eaa4e5dc804814d876a71962cf480b7d473e30aa1978c0be8db6bf5a` |
| `reading.md` | `dd7e0f78b8e8b01476d93d25af80e309f8a29df63b3a2f974d0b905708dcd836` |
| `instructions.md` | `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` |
| `selector-approachgap.py` (second reading) | `ced2ab4349f084d15b3cca12601af274f32134253774a444388c923e07a81e15` |

- The selector hash recorded in each `summary.json` matches the frozen hash of
  the file that was run.
- Checker: `tools/review_checker.py`, SHA-256
  `f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c`. I did not
  write it and have not seen it.
- No first-stage artifact was changed.

## Summary table

**Measured by the coordinator's checker on my frozen `selector.py`**
(`blind-result/summary.json`):

| Indicator | Result |
| --- | --- |
| Legal starting positions examined | 175,168 |
| Starts that mate under every choice and reply | 175,168 (all) |
| Maximum L(s) across all starts | 37 (e.g. start `8/8/8/8/8/1k6/8/K1R5 w - - 0 1`) |
| Mean L(s), weighting each starting position once | 18.143610705 (sum of longest lines 3,178,180 / 175,168) |
| Failure types and number of affected starts | None. All twelve failure kinds are 0 (instruction gap, no move, illegal move, stalemate, piece lost, mate stated but not mate, bad selector result, cycle of board and memory, third occurrence of a board, longer than fifty moves, exploration stopped at the state limit, selector exception). |
| DEEP RED instruction/continuation mismatches and affected starts | 0 ("game ends where a reply is required": 0 starts) |
| One-move claim violations, rules and affected starts | 0 ("one-move rule with several moves": 0; "inconsistent one-move declaration": 0) |
| Instruction-gap results, rules and affected starts | 0 |
| Most occurrences of one board on a line, White to move and Black to move | White to move: 2 (board `8/8/8/8/8/2R5/k7/2K5 w`, memories `('start',)` and `('TRAP', 'R', 1)`). Black to move: 1. States from which a board can occur a third time: 0. |

**Other figures from the same `summary.json`:**
- Exploration complete: true. States not examined at the state limit: 0.
- 313,312 states (board with memory, White to move).
- 175,168 boards reached with White to move.
- Findings recorded: 0. Selector notes: 0. `witnesses` is empty and
  `findings.jsonl` is empty.

**Second reading.** `blind-result-approachgap/summary.json` for
`selector-approachgap.py` is identical in every figure:
- starts, mates, maximum, sum, mean;
- states, findings, options by rule, board history.

Only the selector hash and the timings differ, and its `findings.jsonl` is
also empty.

## Main conclusions

1. **Chess success under my reading.**
   - Under my main reading, every legal start in this space (WK+R vs K, White
     to move, half-move clock 0) mates.
   - This holds for every permitted White choice and every Black reply, within
     37 White moves.
   - So the text's claim "checkmate within 50 White moves, whichever permitted
     moves White chooses and however Black replies" holds for my
     implementation of it.
2. **Instruction compliance, as far as the checker can see.**
   - The checker reported no game ending where the text requires a reply (no
     DEEP RED).
   - No stated mate failed. No (\*) instruction returned several moves.
   - There were no gaps, no notes and no exceptions.
   - Every rule and manoeuvre was exercised: all 20 rule labels have non-zero
     option counts.
3. **My two readings give the same results.**
   - The main reading and the second reading (F2: undefined king approach
     square) are indistinguishable on every legal position.
   - The approach witness I asked for is **not a legal White-to-move
     position**: Black's king on e6 is in check from the rook on e4.
     python-chess confirmed this in the coordinator's run of
     `witness_checks.py` (§8).
   - My first-stage claim that the undefined case is reachable was a
     **reasoning error in `reading.md`**, not a text or code effect.
   - The undefined case cannot arise when 2.R6/2.F6 is reached in legal play.
     The proof is under F2 below.
4. **No coding mistake was found.** No `selector-corrected.py` is needed, and
   none was written.
5. **Open points.** Several first-stage findings remain open as wording points
   even though they have no measured effect:
   - F1, "first phase": the alternative was not implemented.
   - F2, F3 and F4: dormant gaps in the text.

   I do not call the instructions *fully confirmed*: this result covers only
   my readings and only the claims the checker tests. See the final section.

---

## 1. Failure and audit kinds reported

`summary.json` reports **no** failure kind and **no** audit kind for any
start, in either run. Its `witnesses` object is empty and both
`findings.jsonl` files are empty. There is therefore no checker witness to
reproduce or classify:

| Kind | Count |
|---|---|
| Coding mistake | 0 |
| Your reading | 0 |
| The text | 0 |

**DEEP RED.** No game ended under an entry with `expect='reply'`. Every
continuation that the text announces ("Then after any Black move …", "After
Black's reply …") could occur in every branch the checker followed.

**One-move claims and how my selector handles a (\*) instruction that
supplies no move:**
- Manoeuvre steps (0.1/0.2 steps 1–3, trap-mate steps 1–2) return
  `{'options': [], 'notes': [...]}`. The checker then sees "no move" and a
  note.
- For phase-two rules 2.x2–2.x6, if the condition holds but no described move
  is legal, the main reading attaches a note and checking continues with the
  next rule (reading.md I3/F3). The rule's "no move" is therefore visible as a
  note, not hidden.
- 2.x7, the last rule, returns `{'options': [], 'notes': [...]}`.
- 2.x1 ("If you can tighten …") and 2.x6 with our king already on the
  approach square ("If our king is elsewhere") are conditions that are simply
  false. They are skipped silently, as the text's order requires.
- An undefined approach square at 2.x6 gives a note (main) or a gap
  (second reading).

The checker found **0 notes and 0 no-move results**. So in every state it
reached, no (\*) instruction whose condition held supplied zero moves, and
none supplied several.

**Selector exceptions:** 0.

## 2. The approach witness, reconciled with both blind runs

`approach-witness.txt` (coordinator run, FEN `8/8/4k3/8/4R3/8/2K5/8 w - - 0 1`,
memory `('start',)`):
- `selector.py` returned 2.R7 `e4a4`, with the note "2.R6: king approach square
  undefined …";
- `selector-approachgap.py` returned `{'gap': '2.R6', …}`.

Both match what I predicted in reading.md F2.

**But the FEN is not a legal White-to-move start.**
- White: Kc2, Re4. Black: Ke6.
- The rook on e4 attacks along the e-file through the empty e5, so Black's
  king is in check while White is to move.
- python-chess's `Board()` constructor does not reject such a FEN, and my
  selector does not check legality of the input position. That is why both
  files produced output.
- I first made this point by hand. The coordinator's run of
  `witness_checks.py` part A then observed `is_valid(): False`, status flags
  `['STATUS_OPPOSITE_CHECK']`, and "Black king e6 attacked by White: True"
  (§8).

**Reconciliation:**
- The checker starts only from legal positions. Every later White-to-move
  state follows a legal Black reply, so Black is never in check there either.
- This board is therefore neither a start nor a reached state in either blind
  run.
- Both runs report 0 notes and 0 gaps, and the two summaries are identical.
- So the undefined-approach branch was **never reached** in either run.

**Why it is unreachable in general (proof by hand).** In direction *d*, let
*k* be the distance between the rook's line and Black's king's line. Phase
two always has the cage of the selected direction (F14), so *k* ≥ 1. Suppose
*k* ≥ 2 and we have reached 2.x6, so 2.x1–2.x5 did not apply.
- **Black's king on the rook's cross line** (straight ahead on the rook's file
  in rank play). Nothing can block between them: our king is strictly on the
  other side of the rook's line. Black is therefore in check, which is
  impossible with White to move.
- **Cross distance ≥ 2.** The square on the rook's file next to Black's king's
  line is strictly inside the cage and not adjacent to Black's king. The path
  to it is empty, because neither king is on that file segment. So 2.x1 can
  tighten, which is a contradiction.
- **Cross distance 1 and *k* ≥ 3.** The square two lines short of Black's king
  is strictly inside the cage and at distance 2 from Black's king. So 2.x1
  applies, which is a contradiction.
- **Cross distance 1 and *k* = 2.** This is exactly the condition of 2.x2: a
  knight's move with one line between. The target edge is never the rook's
  current file, and the rook's line is free of kings. So 2.x2 supplies a move,
  which is a contradiction.

So 2.x6 is reached only with *k* = 1, where the approach square is defined
and lies on the board. My first-stage F2 example, and the sentence "The
undefined case reaches 2.R6 when Black's king is exactly two squares straight
ahead of the rook", were **wrong: that configuration is check.** This is an
error in my first-stage reasoning. It is not a coding mistake and not a text
effect. `reading.md` stays frozen; this correction lives here.

## 3. Board history

| Side to move | Most occurrences of one board on one line |
|---|---|
| White | 2 |
| Black | 1 |

- 2,872 boards can recur in the projection without memory, in 248
  components.
- 0 states can lead to a third occurrence.
- The "third occurrence of a board" failure count is 0.

**Example with two occurrences** (White to move): board
`8/8/8/8/8/2R5/k7/2K5 w` (White Kc1, Rc3; Black Ka2). `summary.json` gives
memories `('start',)` and `('TRAP', 'R', 1)`. `reached.tsv` lists for this
board `c3c8:1.2 c3d3:0.2 c3h3:1.2 c3h3:2.R5`. So it is also reached inside
the 0.2 manoeuvre, at step 2.

I reconstructed a line by hand that reaches it twice. The coordinator's run of
`witness_checks.py` part C then replayed it through the frozen selector exactly
as planned (§8). The table below is my hand reconstruction; the observed
permitted moves and Black's legal replies are in §8.

| Move | White (rule) | Memory before | Black | Memory after |
|---|---|---|---|---|
| 1 | Rc8 (1.2) | `('start',)` | Kb3 | `('P1',)` |
| 2 | Rc2 (1.1; guarded by Kc1, the only rank-cage square) | `('P1',)` | Ka3 | `('P2', None)` |
| 3 | Rc3+ (2.R5: ranks 1/2/3, our king on c, Black's king on a) | `('P2', None)` → rank play | Ka2 | `('TRAP','R',1)`: no rank cage. **Board repeats: second occurrence.** |
| 4 | Rh3 (trap step 1) | `('TRAP','R',1)` | Ka1 (forced) | `('TRAP','R',2)` |
| 5 | Ra3# (trap step 2) | `('TRAP','R',2)` | — | — |

The memory differs between the two occurrences, and the trap manoeuvre then
forces mate. A third occurrence is not possible on this line.

## 4. Assessment of every first-stage finding (reading.md F1–F18)

| # | First-stage finding | Measured evidence | Status / classification |
|---|---|---|---|
| F1 | "Start with the first phase" (phase zero or phase one) | Phase-zero rules were used (`0.1`: 80 options, `0.2`: 80 options), and every such start mates. | **Open wording point (your reading).** The phase-one-first alternative was not implemented or measured. Under it, phase-zero corner starts would be handled by phases one and two. |
| F2 | 2.x6 with an undefined approach square | 0 notes and 0 gaps; both runs identical. The witness FEN is illegal (Black in check). | **Dormant text gap**: the wording does not cover the undefined case, but by the proof in §2 legal play never reaches it. My first-stage reachability claim and example were my own reasoning error. The two readings are observationally equivalent. |
| F3 | Guarantee versus "first one that supplies a candidate" | 0 notes: no rule whose condition held ever lacked a legal move. | **Dormant.** For my reading, the text's guarantee held in all 313,312 states. `STRICT_GUARANTEE=True` would give the identical result, because it differs only where a note would appear. |
| F4 | 1.1 re-entered when Black's reply already made a cage | No direct counter. Proof below shows it cannot occur. | **Dormant; the readings coincide.** See the proof after this table. |
| F5 | Phase-one exit state versus 1.2–1.4 | Same as F4. | **Dormant.** Phase one is always left through 1.1. |
| F6 | 1.1 ties may include stalemating or mating squares | 0 stalemates and 0 games ending where a reply was required, across every option followed. | **Not observed.** No 1.1 candidate in any reached state stalemates or mates. |
| F7 | 1.4 has no condition | 0 notes, so 1.3 never had its condition hold without a move. 1.4 (656 options) was reached only with the rook in a corner. | **Dormant.** Inference I9 was never used. |
| F8 | 0.2 has no stated condition | 0.2 used, no failures. | Harmless wording asymmetry. |
| F9 | Phase zero relies on Black's replies | 0.1 and 0.2 lines all mate, with no failures. | **Confirmed working** for every Black reply. |
| F10 | 0.x step 2 "farther" undefined when the rook is on Black's king's line | 0 gaps. | **Dormant.** |
| F11 | A stated mate that is not mate has no continuation | "mate stated but not mate": 0; 0 gaps. | **Not observed.** Every ": mate" / "is mate" move was mate. |
| F12 | Trap mate not exercised in the samples | `2.R5`/`2.F5`: 800 options each. `TRAP` memory appears in the board history, and `reached.tsv` shows `c3h3:2.R5` (trap step 1). No failures. | **Exercised and working.** |
| F13 | "to check" read as a filter | 0 notes, so no non-checking move onto the line was ever excluded. | **Dormant.** The readings coincide. |
| F14 | No cage at direction selection, or the selected cage lost | 0 gaps. | **Dormant**, as argued in stage one. |
| F15 | Red check | DEEP RED 0, "mate stated but not mate" 0. | **No red finding**, under my reading. |
| F16 | "within 50 White moves" | Maximum L(s) = 37. | **Holds for my reading**, over all 175,168 starts. |
| F17 | (\*) entries from two directions at once | "inconsistent one-move declaration": 0; "one-move rule with several moves": 0. | No issue. |
| F18 | No clarification available | — | Unchanged. All open points remain recorded as findings. |

**Proof for F4/F5** (by hand; this replaces my first-stage "not observed").
1. Phase one is entered only with no half cage.
2. A 1.2 move slides the rook along one of its lines to an edge square. That
   line is unchanged, and the rook's other line becomes an edge line. A 1.3
   or 1.4 move puts the rook in a corner, so both of its lines become edge
   lines. A half cage on an edge line is impossible, because one king would
   have to stand beyond the edge.
3. Before the move, no cage existed on the unchanged line. Either our king is
   on that line, and stays there, so no cage can form. Or both kings are
   strictly on the same side.
   - Black's king cannot be on the line without being in check: there is no
     blocker, since our king is not on it.
4. Black's king cannot cross the line in one step. Every square of the line is
   attacked by the rook, and the rook's square is not attacked by Black's king
   (1.2–1.4 require that), so it cannot be captured.
5. So after 1.2–1.4 and any reply, there is still no cage. 1.1 is therefore
   always applied with no cage present, and "make" can only mean "create".

**Main wording points (reading.md §5), reassessed:**
1. **F2.** The uncertainty in wording is real. But the practical consequence I
   predicted does not exist in legal play, so I overstated it in stage one.
2. **F4.** Dormant, by the proof above. The wording point has no practical
   consequence.
3. **F1.** Still open and untested. It is the only one of the three with a
   measurable alternative that I did not implement.

## 5. Corrected selector

None. No finding is a coding mistake, and no finding rests on a reading that
another reading would avoid. `selector.py` is unchanged.

## 6. The longest line

From `summary.json`. The start is `8/8/8/8/8/1k6/8/K1R5 w - - 0 1`, with
L = 37, and it is the same line in both runs:

```
1. c1h1 {1.3} b3c3 2. h1b1 {1.1} c3d2 3. b1b8 {2.F2} d2c3 4. a1a2 {2.F6} c3c4
5. a2a3 {2.F6} c4c5 6. a3a4 {2.F6} c5c6 7. a4a5 {2.F6} c6d7 8. b8b1 {2.F2} d7c6
9. b1b2 {2.F7} c6c7 10. a5a6 {2.F6} c7d6 11. b2c2 {2.F1} d6d5 12. a6b5 {2.F6} d5d4
13. c2c8 {2.F7} d4d3 14. b5b4 {2.F6} d3e4 15. c8d8 {2.F1} e4e5 16. b4c4 {2.F6} e5e6
17. c4c5 {2.F6} e6f7 18. d8d1 {2.F2} f7e6 19. d1d2 {2.F7} e6e7 20. c5c6 {2.F6} e7f6
21. d2e2 {2.F1} f6f5 22. c6d5 {2.F6} f5f4 23. e2e8 {2.F7} f4f3 24. d5d4 {2.F6} f3g4
25. e8f8 {2.F1} g4g5 26. d4e4 {2.F6} g5g6 27. e4e5 {2.F6} g6h7 28. f8f1 {2.F2} h7g6
29. f1f2 {2.F7} g6g7 30. e5e6 {2.F6} g7h6 31. f2g2 {2.F1} h6h5 32. e6f5 {2.F6} h5h4
33. g2g8 {2.F7} h4h3 34. f5f4 {2.F6} h3h2 35. f4f3 {2.F6} h2h1 36. f3f2 {2.F6} h1h2
37. g8h8# {2.F4}
```

I hand-checked the first three White moves against the text:
1. **c1h1 (1.3).** 1.1 fails: c2, the only rank-2 square the rook can reach,
   is attacked by Black's king and not guarded, and no file lies between a and
   b. 1.2 does not apply, because the rook is on the edge. 1.3 goes to h1,
   since a1 is occupied.
2. **h1b1 (1.1).** It ties with h1h2: both give depth 7. This line took the
   file cage.
3. **b1b8 (2.F2).** 2.F1 cannot tighten, because c1 is attacked. Black's king
   on d2 is a knight's move from the rook with one file between, so the rook
   goes to rank 8, the edge rank farthest from Black's king's rank 2.

The line is long because Black repeatedly attacks the tightening square
(2.F2) and White answers with waiting moves (2.F7). The cage shrinks by one
file per cycle.

## 7. What this result does not show

**Readings not implemented:**
- F1: phase one as "the first phase".
- Alternative meanings of single-reading terms:
  - "neighbouring file/rank";
  - "towards" (the king-step rule was implemented literally);
  - "inward" taken as along the file.
- The `STRICT_GUARANTEE` and F13 alternatives were not run. They differ from
  the main reading only where notes would appear, and none appeared.

**Claims the checker does not test:**
- Human usability (`usability.md` contains predictions only).
- Whether the text's (\*) marks are right for positions *not* reached by
  following the method. The text limits the claim to reached positions.
- The Note "The king approach square is a knight's move from Black's king":
  I checked it geometrically, and the checker does not test it.
- Positions with Black to move, a non-zero half-move clock, or other material
  are outside this run.
- Whether a human reading the same text would choose my readings.

**Whose method this tests:** the result tests the method *as I implemented
it*. A different implementation of the same text, for example under F1, may
differ.

**Not reproduced by me:**
- I did not run the checker, and I cannot independently reproduce the
  175,168 start count, the mean or the state count. I rely on the
  coordinator's output.
- I read only the first lines of `per-start.tsv` and `reached.tsv`, plus two
  targeted searches.
- No checker witnesses existed to reproduce.
- The illegality of the approach FEN and the two-occurrence line in §3 were
  first hand analysis. Both have since been observed in the coordinator's run
  of `witness_checks.py` (§8).
- The unreachability proofs for F2 and F4/F5 are still hand proofs. Part B of
  the witness run shows only two instances; it does not prove the general
  case.

**Checker independence:** I cannot verify the checker's correctness or
independence. I have only its hash.

## 8. Requested individual witness check

`witness_checks.py`, saved in the workspace, uses the frozen `selector.py`
unchanged and python-chess for chess mechanics only. Run:

```
python witness_checks.py
```

It checks, one position at a time and with no search:
- **A.** The legality status of the approach-witness FEN (expected: Black in
  check, so not valid).
- **B.** Two legal neighbours of that FEN. In them, Black's king is two ranks
  ahead of the rook but on a different file, and 2.R2 or 2.R1 takes over
  (expected: `e4h4` by 2.R2 and `e4e5` by 2.R1). This illustrates the proof
  in §2.
- **C.** It replays the §3 line, asserting that each White move is among the
  selector's entries, and counts how often the start board occurs.

### 8.1 Observed output (coordinator run, `stage2-witness-results.txt`)

The coordinator ran `witness_checks.py` offline with the frozen `selector.py`
and python-chess. The first output line, "bwrap: Only the last --chdir option
will take effect", is sandbox noise and not part of the check.

| Part | My prediction, written before the run | Observed | Agreement |
|---|---|---|---|
| A | `is_valid()` False; flag `STATUS_OPPONENT_CHECK` present | `is_valid(): False`; flags `['STATUS_OPPOSITE_CHECK']`; "Black king e6 attacked by White: True" | **Agrees in substance.** python-chess names the flag `STATUS_OPPOSITE_CHECK`; my expected-text string used a wrong name. The position is not a legal White-to-move start. |
| B1 | `8/8/3k4/8/4R3/8/2K5/8 w`: `e4h4 (2.R2)` | valid: True; start memory gives `e4h4(2.R2)` | Agrees |
| B2 | `8/8/2k5/8/4R3/8/2K5/8 w`: `e4e5 (2.R1)` | valid: True; start memory gives `e4e5(2.R1)` | Agrees |
| C | The planned line replays; the start board occurs twice, with memories `('start',)` and `('TRAP','R',1)`; the final move is mate | "line replayed as planned: True", "final checkmate: True", "occurrences of start board: 2"; the recurrence is reported with memory `('TRAP', 'R', 1)` | Agrees |

**Observed detail for part C** (exact selector entries and Black's legal
replies):

| # | FEN before White's move | Memory | Permitted | Played (rule, expect) | Black's legal replies → played |
|---|---|---|---|---|---|
| 1 | `8/8/8/8/8/2R5/k7/2K5 w - - 0 1` | `('start',)` | c3c8 (1.2), c3h3 (1.2) | c3c8 (1.2, reply) | a2a1 a2a3 a2b3 → a2b3 |
| 2 | `2R5/8/8/8/8/1k6/8/2K5 w - - 2 2` | `('P1',)` | c8c2 (1.1) | c8c2 (1.1, reply) | b3a3 b3a4 b3b4 → b3a3 |
| 3 | `8/8/8/8/8/k7/2R5/2K5 w - - 4 3` | `('P2', None)` | c2c3 (2.R5) | c2c3 (2.R5, reply) | a3a2 a3a4 a3b4 → a3a2: **start board recurs, occurrence 2, memory `('TRAP', 'R', 1)`** |
| 4 | `8/8/8/8/8/2R5/k7/2K5 w - - 6 4` | `('TRAP', 'R', 1)` | c3h3 (2.R5 step 1) | c3h3 (2.R5 s1, reply) | a2a1 → a2a1 (only reply) |
| 5 | `8/8/8/8/8/7R/8/k1K5 w - - 8 5` | `('TRAP', 'R', 2)` | h3a3 (2.R5 step 2) | h3a3 (2.R5 s2, mate) | mate=True |

**What this adds and what it does not:**
- The run confirms mechanically:
  - the approach FEN is illegal for White to move;
  - each of these individual positions gets the selector entries I predicted;
  - the §3 two-occurrence line exists, with the stated memories, and ends in
    mate on a move with `expect='mate'`.
- At move 1 the start board offers two 1.2 choices, and in moves 1–3 Black had
  other legal replies. This one line therefore shows only how a second
  occurrence arises. That no third occurrence is possible comes from the
  checker's board-history figure ("states from which a board can occur a third
  time": 0), not from this replay.
- Part B shows two cases of the §2 argument (cross distance 1 gives 2.R2;
  cross distance 2 gives 2.R1). The general unreachability of an undefined
  approach square, and the F4/F5 proof, remain hand proofs. They are
  consistent with the blind runs' 0 notes and 0 gaps.
- No measured figure in this report changes. No selector or first-stage
  artifact was modified.
