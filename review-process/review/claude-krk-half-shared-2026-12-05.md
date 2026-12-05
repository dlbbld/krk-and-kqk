# Claude Code’s KRK half-board review

Reviewed commit d10c686dd9c6eecfe97698f1930fc01ef740e329.
Runtime source identity 443117dacc17f82e.
Reviewer Anthropic Claude Opus 5.5 at high effort, 5 December 2026.

[Permanent record, earlier stages and evidence](../../decisions/claude-krk-half-shared-2026-12-05.md)

## Claude’s frozen comparison report

# Comparison with the author's program: KRK half-board (stage three)

Date: 2026-12-05. Everything from stages one and two stays frozen. I changed
neither selector and no method text.

## Identities

| Item | Identity |
|---|---|
| My selector compared | `selector.py`, SHA-256 `dd422f22eaa4e5dc804814d876a71962cf480b7d473e30aa1978c0be8db6bf5a`; the same hash as in `frozen-input-sha256.txt` and both blind runs |
| `instructions.md` | SHA-256 `2be3ea6db90f9e6a342ea10007eccb246f9ee9f3f362136bdb9950e810dc2e8c` |
| `reading.md` | SHA-256 `dd7e0f78b8e8b01476d93d25af80e309f8a29df63b3a2f974d0b905708dcd836` |
| Comparing program | `tools/review_paired_compare.py`, SHA-256 `e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7`. I did not write it and have not seen it. |
| Author graph source | `443117dacc17f82e` (method "KRK half-board", 242,840 nodes) |
| Author source | Git commit `d10c686dd9c6eecfe97698f1930fc01ef740e329`; runtime source identity `443117dacc17f82e`; `03-author-source.zip` SHA-256 `ce0da2c5324cf2a06042a152aa2d646ffcc27bc1a831f65d81d0f34f241aeca9` (from `author-source-identity.txt`) |
| Controller read | `author-source/src/krk/half.rs`; command line `krk_daniel --half` |

- The runtime identity in `paired.json` (`graph.source`) matches the one in
  `author-source-identity.txt`.
- I did not compute any hash myself, and I did not build the source.

## Measured verdict

**Complete equivalence on every paired state, as measured by the
coordinator's comparing program.** All three criteria of `03-compare.md`
hold.

**1. Zero differences of every kind** (`comparison/paired.json`, under
`differences`):

| Kind | Count |
|---|---|
| expected starts missing from the graph | 0 |
| starts of the graph that are not expected | 0 |
| selector exception | 0 |
| selector reports a gap | 0 |
| selector result that cannot be read | 0 |
| White move sets that differ | 0 |
| rule numbers that differ on a shared move | 0 |
| continuations of one move under one rule that differ | 0 |
| manoeuvre steps that differ | 0 |
| Black reply sets or game endings that differ | 0 |
| game ends where the selector expects a reply | 0 |
| selector states mate where the game continues | 0 |
| selector states mate at stalemate | 0 |
| reply without a successor | 0 |

- `examples` is empty, and `comparison/differences.jsonl` is empty.

**2. Every entry under `established` is true:**
- "no difference on any paired state": true
- "at least one start paired": true
- "every node of the author graph paired": true
- "starts of the graph equal the expected starts": true, with 175,168
  expected starts

Also: "comparison complete": true; "complete equivalence on every paired
state": true.

**3. Equal per-start longest lines** (`comparison/by-board.json`):
- `"passed": true`, `"rule_numbers_agree": true`, and `"differences": []`.
  The rule-number differences ("same moves, another rule number") count is 0.
- Both sides report 175,168 starts, 175,168 mating starts, maximum 37, and
  mean 18.143610705.
- Both sides have 175,168 boards and 216,344 board-move pairs.
- Every rule's move-rule pair count is equal, from `0.1` (80/80) to `2.R7`
  (404/404).
- I take the empty `differences` list together with `passed: true` as the
  per-start equality of L(s). The file does not list the individual L(s)
  values, so I did not inspect them one by one.

**What was compared** (from `paired.json`, under `compared`):

| Item | Count |
|---|---|
| starts paired | 175,168 |
| White move sets compared | 313,984 |
| shared moves compared for rule number | 359,936 |
| shared moves compared for manoeuvre step | 359,936 |
| Black reply sets compared | 359,936 |
| successors paired | 1,404,656 |
| moves with several continuations under one rule | 0 |

- Paired states: 313,984.
- Author nodes paired: 242,840 of 242,840 (0 not reached).
- Selector states paired: 313,312, which equals the state count of my blind
  run.

**Scope of the verdict.** It is equivalence between **my frozen `selector.py`
and the author's program**, in every state reachable from every legal start.
It does not show:
- that either implementation is the only correct reading of the text;
- anything about states that neither side reaches.

Section 2 below lists where the two differ in unreached states.

**Why the counts differ while the play is identical** (representation only;
these are my interpretations, not verified against the comparing program):
- 242,840 author nodes against 313,312 selector states. My memory
  distinguishes more labels for the same playing situation, for example
  `('start',)`, `('P1',)` and `('P2', None)` against the author's
  `Play { phase, axis }`.
- 313,984 paired states. Some boards pair under more than one memory
  combination.
- The move-rule counts in `by-board.json` (for example 1.1: 103,664) are below
  the per-state option counts in my blind `summary.json` (1.1: 125,656).
  by-board counts distinct board-move-rule pairs; the blind run counted
  options per state.

## 1. Differences, by kind

**No difference of any kind was found.** There is no example to reproduce and
none to classify as a prose ambiguity, a coding mistake of mine, or an error
of the author's program.

**Differences of representation that change no move,** found by reading the
code:
- **Rule labels.** The author's internal enum names are offset: `FR5` prints
  "2.R6 King approach", `FR6` prints "2.R7 Rook waiting move", and `PushR`
  prints "2.R5 Check with mate trap". The trap steps print as "2.R5(1)" and
  "2.R5(2)", where my selector uses `rule='2.R5'`, `step=1/2`. The comparison
  found 0 rule-number and 0 step differences, so the mapping is consistent.
- **Phase-zero labels.** The author labels "0.1(1)…(3)" and "0.2(1)…(3)" by
  whether our king shares the corner's file: `if file_of(king) ==
  file_of(corner) { file_rule }`. This is the same as my 0.1 "kings share a
  file" / 0.2 split.
- **Depth.** "The written KRK half-board depth includes the rook line and is
  this value + 1." `half_board_cage` returns `7 - p`. All depth comparisons
  are unchanged by the offset.
- **Memory.** The author keeps `Play { axis, optimized, phase }`, with phases
  `Trap`, `TrapWait`, `TrapMate`, `Build`, `Reduce`, `PushReply` and
  `PushFinish`. My selector keeps tuples. There is a one-to-one
  correspondence of meaning: Build = `P1`, Reduce = `P2`, PushReply = the
  2.x5 token evaluated after the reply, PushFinish = `TRAP` step 2.
- **`expect`.** The author's program has no `expect` field. Mates and
  continuations were compared through the game endings and Black reply sets,
  with 0 differences.

## 2. The controller against my reading

**What I read:**
- `author-source/src/krk/half.rs`, once, in full.
- The helpers it calls, from `src/board.rs` and `src/core.rs`: `adjacent`,
  `half_board_cage`, `is_corner`, `north_frame`, `from_north_frame`,
  `legal_wtm`, `white_moves`, `rook_safe` and `corner_frame`.
- The `--half` wiring in `src/bin/krk_daniel.rs`, `support/cli.rs` and
  `support/measurement.rs`. `Method::Half` uses `half::Play::new`, so
  `optimized: false` and `SwitchPolicy::Never`.

I did not build or run the source; no difference needed it.

**Reachability.** Every item below is a difference in *unreached* or
*impossible* states. The comparison found 0 differences in reached states.
For each item I give the reason it is not reached. These are hand arguments
unless a measured count is cited.

### 2.1 In the controller but not in my reading

| # | Code | Text / my reading | Effect |
|---|---|---|---|
| C1 | **Legality gate.** `if !legal_wtm(king, rook, black) { return Vec::new(); }` in `Play::moves`, `trap_moves` and `allowed_moves_policy`. `legal_wtm` includes `!rook_hits(rook, black, king)`. | The text has no such check. My selector computes moves for any board python-chess accepts. That is how the illegal approach FEN in stage two got answers from both selectors. | No reached state is illegal (measured: the compare started from legal starts only). This is a safeguard, not a rule. |
| C2 | **Phase-zero geometry recheck at every step.** `trap_moves` finds a corner orientation with `corner_frame(o, black) == black_square`. The required square is a1 at step 1, **b1 at step 2** and **a1 at step 3**, with `corner_frame(o, king) == square_at(0, 2)` and the rook on file b, then c. Otherwise it returns `Vec::new()`. | 0.1/0.2 steps 2–3 contain no condition: "After Black's reply, move the rook one square along its file farther from Black's king's rank"; "move the rook onto Black's king's rank: mate". My reading applies them to whatever position arises. | Black's replies are forced (Kb1, then Ka1, in the corner frame). The geometry always holds; measured: 0.1/0.2 80/80 pairs each, 0 differences. If it did not hold, the author would give no move and mine would play the described move. |
| C3 | **Phase-zero entry requires the step-1 move to exist.** `Play::new` enters phase zero only `if !trap_moves(…).is_empty()`. | "Enter if: Black's king is in a corner, the kings are in opposition, and …". No move-availability condition. | The step-1 move (rook from b to c along its rank) is never blocked: our king is on a3 and Black's king on a1 in the corner frame. So the two conditions coincide. |
| C4 | **"Phase zero comes first, whether or not a half cage exists."** (comment in `Play::new`) | My F1 reading ("first phase" = phase zero) is the same. | It agrees with my reading of F1. That is evidence of the author's intent, not of the text's wording; F1 stays a wording point. |
| C5 | **The approach square is always computed.** `target = square_at(file_of(b) ± 1, rank_of(rook_in_frame) - 1)`, with no check that Black's king is on the rank next to the rook. | "this square is defined only when Black's king is on a rank immediately next to the rook's rank." My main reading skips 2.x6 (with a note) when it is undefined; the second reading returns a gap. | This is the F2 gap: the author's code fills it silently by ignoring the restriction. It is unreachable: by the stage-two proof, 2.x6 is reached only with Black's king next to the rook's line. The 0 notes in my blind run agree. |
| C6 | **2.x2 is phrased as "tightening square attacked".** `advance_tightens && adjacent(advance, black_in_frame)`, where `advance` is the square one rank ahead of the rook and `rank+1 < black rank`. | "If Black's king is a knight's move from the rook and there is one rank between them". | The code's condition also admits Black's king straight ahead, two ranks up (file difference 0). That is check and therefore illegal. On legal boards the two conditions are identical. The heading "Tightening square attacked" matches the code. |
| C7 | **2.x4 requires file opposition with the rook between.** `file_of(king_in_frame) == file_of(black_in_frame) && rank diff == 2 && king rank < rook rank < black rank`. | "If the kings stand in opposition", which by definition also includes rank-sharing opposition. | Under a rank cage the kings are on opposite sides of the rook's rank, so they cannot share a rank, and the rook's rank lies between them. Identical within cage play. |
| C8 | **2.x5 is placed after 2.x4 and before 2.x6/2.x7 by post-filtering.** `follow_cage` returns the ordinary result unless its first rule is `FR5/FR6/FF5/FF6` (2.x6/2.x7). Only then does it test the trap condition. | Text order: 2.x1, 2.x2, 2.x3, 2.x4, 2.x5, 2.x6, 2.x7. | The same priority, different code structure. |
| C9 | **2.x5 panics if the move is not unique.** `assert_eq!(checking.len(), 1, "edge-push condition must supply its exact move")`. | The text marks 2.R5 with (\*). My selector returns every move and adds a note if there are several (I16), or a note and falls through if there are none (I3). | Never triggered on either side (0 exceptions, 0 notes). A crash is a stronger safeguard than the text gives. |
| C10 | **Trap-mate steps require a fixed geometry.** `refusal_moves` needs our king on file c with Black's king **on file a exactly** (or f with h), `rank_of(r) == rank_of(k) + 2`, and Black's king on `rank_of(k) + 1` at step 1 or `rank_of(k)` at step 2. Otherwise `return Vec::new(); // No fallback outside the prescribed refusal geometry.` | Trap steps 1–2 have no condition: "Move the rook to the edge file farthest from Black's king's file. If it is already on that file, move it one square inward instead." / "move the rook onto Black's king's file: mate." | When the cage is lost after the 2.x5 check, Black's king must have stepped to the a-file square on the old rook rank (the b-file square is guarded by our king on c). Its next move is forced to the a-file square below. So the geometry always holds. Measured: 2.R5/2.F5 380/380 pairs, 0 differences. |
| C11 | **No fall-through from 2.x6 when its king step is illegal.** `legal.iter().copied().filter(|&m| m == movement)` is returned as is, possibly empty. | "use the first one that supplies a candidate". My main reading falls through to 2.x7 with a note (I3). | Never happened: 0 notes and 0 no-move results. In cage play the step is always legal; see reading.md I3/F3. |
| C12 | **Silent fall-through from B2 (1.2).** `if !edge_moves.is_empty() { return …B2 }`, otherwise it continues to B3/B4 without remark. | My reading falls through as well, but adds a note (F3). | Never happened (0 notes). |
| C13 | **B3/B4 are merged, with no B3→B4 fall-through.** `if is_corner(rook) { Rule::B4 } else { Rule::B3 }`, with the same corner filter. | 1.3 and 1.4 are separate rules. My selector would pass from an empty 1.3 to 1.4, and 1.4 is then the same empty set. | Same moves; there is no reached case of an empty 1.3. |
| C14 | **No held-axis cage means no move.** In `reduce_moves_policy`, `if let Some((depth, orientation)) = cage(…)` and otherwise nothing is added. | My selector returns a labelled gap (F14). | Unreachable on both sides (0 gaps). |
| C15 | **Experimental switch rules FR0/FF0.** "Experiment, not in the written instructions: FR0/FF0 before the ordinary rules on every turn." `SwitchPolicy::First/Optional`; the `legacy_wait` trap waiting choices. | Not in the text. | Disabled under `--half`: `Play::new` sets `optimized: false`, so `SwitchPolicy::Never` and `legacy_wait = false`. No effect on the compared program. |
| C16 | **Direction is held as `next_axis`.** B1 sets `None`: "B1 does not choose the axis for the next turn". A phase-two action carries `Some(axis)`. | "Before your first move in this phase, select the playing direction … Keep the chosen playing direction". | The same behaviour. Both sides return both directions' moves while the axis is undecided. |

### 2.2 In my reading or selector but not in the controller

| # | My reading / selector | Controller | Effect |
|---|---|---|---|
| M1 | Notes for a rule whose condition holds without a legal move, then fall-through (I3, F3). | Silent: fall-through at B2, empty result elsewhere (C11, C12). | None reached. |
| M2 | A note at 2.x6 for an undefined approach square, and a gap in the second reading (F2, I4). | Always computes a target (C5). | None reached. |
| M3 | **"to check" filter** at 2.x4/2.x5. Only rook moves onto Black's king's line that give check are returned (I6). | Builds the single square `(rook file, black rank)` and keeps it if it is legal. There is no explicit check test. | Identical in cage play: the move always checks (stage-one F13; 0 notes). |
| M4 | **`END` gap** after a stated mate that Black survives (I7, F11). | There is no `expect`. After `MateR`/`TrapMate`, `advance` sets `Phase::Reduce` or leaves the trap state, with no explicit failure label. | 0 "mate stated but not mate" on both sides. Representation of an unreachable case. |
| M5 | **Gaps** for 0.x step 2 "farther" undefined (F10), an approach square off the board, and no cage at direction selection (F14). | Empty move lists, or cases that cannot arise in the frame geometry. | Unreachable (0 gaps). |
| M6 | **`expect` per move**: `'mate'` for 2.x4 on an edge line and for the final manoeuvre steps; `'reply'` otherwise. | Not represented. | No game ended under `'reply'` (0 in the comparison and in the blind run). |
| M7 | **1.1 on re-entry with an existing cage** (F4): any qualifying move after which a cage exists. | `prepare` evaluates the B1 cages in the same way. It does not ask whether a cage already exists. | The same code meaning; unreachable anyway (stage-two proof). |
| M8 | **No input legality check** (the opposite of C1). | `legal_wtm` gate. | Only illegal inputs differ. |

No other condition, filter, priority or safeguard of the controller is
missing from my reading, and my reading has none that the controller lacks.
- The phase-one cage choice is the same: `rook_safe` = "not adjacent to
  Black's king or adjacent to our king", with the smallest depth per axis and
  their union.
- The 1.2 edge filter is the same: `!adjacent(next_rook, black)`.
- 2.x1 is the same: `!adjacent` and the minimum smaller depth.
- 2.x3 is the same: `adjacent(rook, black)`.
- The farthest edge is the same: `file_of(black) <= 3 → h, else a`.
- The 2.x7 inward rule is the same: `if edge == 0 { 1 } else { 6 }` on the
  rook's rank.
- The king step is the same: the signum of both differences equals "along the
  shared line, otherwise diagonally reducing both differences".
- The 2.x5 continuation is the same: `PushReply` resumes ordinary play if
  `cage(…)` still exists for the held axis, and otherwise goes to
  `refusal_moves`.

### 2.3 What the code reading changes in my earlier findings

- **F1** ("first phase"): the author's code agrees with my reading (C4). The
  text's wording is still ambiguous.
- **F2** (undefined approach square): the author's program fills the gap
  silently (C5). It is unreachable, so all three treatments (mine, the second
  reading, the author's) are equivalent on legal play. This matches the
  identical blind runs.
- **F3** (guarantee versus fall-through): the author's program has no single
  policy (C11, C12). It is unreachable.
- **F4/F5, F10, F11, F13, F14**: the code contains no special handling, and
  none is needed in reached states.
- **No coding mistake of mine and no error of the author's program** is
  evidenced by this comparison.

## 3. Proposed changes to the playing instructions

These are **proposals only**. They are **not** part of the checked method.
- The checked method is `instructions.md` as frozen (SHA-256 `2be3ea6d…2e8c`).
  Every measured statement above refers to it, as implemented by my frozen
  `selector.py` and by the author's program at commit `d10c686d…e329`.
- None of the proposals below has been implemented or measured.
- I made no change to either method or selector.

The first five are wording repairs. **On every reachable position they are
intended to change no move**, and on the arguments above I expect none
would. Any adopted version should still be re-measured before it is called
equivalent.

1. **Phase zero is "the first phase"** (F1, C4). Replace "Start with the first
   phase" with "Start with phase zero". This removes the one ambiguity that
   neither measurement could test.
2. **King approach square domain** (F2, C5). Either delete "defined only when
   Black's king is on a rank immediately next to the rook's rank", or keep it
   and add to 2.R6/2.F6: "(When this rule is reached, Black's king is always
   on the rank next to the rook's rank.)" Either change removes the apparent
   gap. The author's program already behaves as if the restriction were
   absent.
3. **Guarantee wording** (F3). State one policy explicitly, for example: "If
   a rule's condition holds, it supplies a legal move; you never need to pass
   on to the next rule because of illegality." This is a claim, and the
   measurement supports it for reached states (0 notes).
4. **Condition for 0.2** (F8). Add "If the kings share a rank," to 0.2 for
   symmetry with 0.1.
5. **Rule 1.1 on re-entry** (F4). Optionally add "(No half cage exists when
   you apply 1.1.)" The stage-two proof shows this always holds.

The next two are usability proposals, carried over from `usability.md`. They
are **predictions about human players, untested**, and **they change
wording, not intended play**. Whether they are exactly equivalent would need
a new measurement.

6. Merge 2.x2 and 2.x3 as "If Black's king attacks the rook, or attacks the
   square the rook would tighten to next, move the rook to the far edge file."
   This matches the code's own formulation (C6) and heading. Equivalence on
   legal boards is argued in C6 but not measured as a merged rule.
7. Present the approach square as "a knight's move from Black's king, on our
   side next to the rook's rank, one file towards the board's centre". Present
   2.x5 and the trap mate as a named pattern with a diagram.

**Not proposed:**
- No change to any rule's moves, priorities or (\*) marks. The measured result
  gives no reason to change them: all starts mate within 37 moves, there is
  no DEEP RED instance, and no (\*) rule returned several moves.
- No adoption of the author's code safeguards (C1, C2, C9, C10) into the
  text. They concern unreachable states and would add player checks without
  changing play.
