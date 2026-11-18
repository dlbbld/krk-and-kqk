# Final Review: KRK Quarter-Board Method

- **Author Candidate Commit:** `c9922e39205d9abded8891f7731d46b849c5af11`
- **Author Runtime Source Identity:** `f22ca3c8c77ccf8d` (verified against [build-identity.json](file:///work/author-comparison/build-identity.json) and [author-graph.tsv.gz](file:///work/author-comparison/author-graph.tsv.gz), uncompressed SHA-256 `0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523`)
- **Instructions Reviewed:** [instructions.md](file:///work/instructions.md) (`sha256: f7ad8b6a63afa682c2b9ea5a4dd536a881d395e58f4de4cccc4f45de618c95ff`)

> **Review Scope Notice:** **This document is development review evidence, not publication certification.** All frozen independent sources, measurement outputs, comparison outputs, and earlier stage reports remain unmodified. Live Gemini operated with provider networking under filesystem/PID isolation; **only** the coordinator's frozen-program executions (`frozen-controls`, `full-independent`, and `full-comparison`) ran in network-disabled `bwrap` sandboxes.

---

## 1. Separate Verdicts

| Review Axis | Verdict | Scope and Evidence Basis |
| --- | --- | --- |
| **1. Understanding** *(blind reading of `instructions.md` alone)* | **Clear and implementable from prose alone (`0` confirmed instruction defects; `2` minor non-functional editorial observations + minor terminology notes)** | A literal blind implementation ([krk_quarter_board.py](file:///work/krk_quarter_board.py)) written strictly from [instructions.md](file:///work/instructions.md) before any author source disclosure proved behaviorally identical to the author's production graph across all `288,928` reachable paired White states, all `671,760` White candidate variants, and all `3,407,248` legal Black replies (`0` discrepancies). All hypothetical gaps and ambiguities flagged during blind reading (`R-F1`–`R-F4`, `R-F6`, `R-W2`, `R-W3`) were unreachable or vacuous on the full legal domain; only minor non-functional editorial points (`R-F5`, `R-F2`/`R-W1`, minor prose style items) remain. |
| **2. Independent Play and Derivation** *(exhaustive measurement + code-aware comparison + supplemental audit)* | **Verified on all `175,168` legal White-to-move KRK starts (`hmc = 0`); complete behavioral equivalence with candidate `c9922e39` / `f22ca3c8c77ccf8d`; clean code-aware supplemental audit** | Independent exhaustive sweep (`full-independent`, commit `4354d8b4`): **`175,168 / 175,168`** starts mate under every permitted White choice and legal Black reply (`0` failures across all 9 categories, `0` DEEP RED mismatches, `0` `(*)` violations, `0` instruction gaps, exact sum `4,363,236`, denominator `175,168`, max `36`, reduced rational mean `1,090,809 / 43,792` ≈ `24.9088646328`). Code-aware full graph comparison (`full-comparison`, commit `df354658`): `0` mismatch events across all `175,168` roots, `288,928` paired White states, `671,760` White variants, `671,208` paired Black states, `3,407,248` Black replies/successors, all `176,672` author nodes (`0` unvisited/unreachable), and all `175,168` root `L(s)` values. Later code-aware v2 supplemental audit of the unchanged frozen selector closed Stage 2's reporting gap (`0` diagnostics across `288,928` states; Rule `3.4` exact cardinality `2` on all `4,800 / 4,800` reached states). Verified longest game saved to [longest-game.pgn](file:///work/longest-game.pgn) (`36` White moves, derived from the frozen independent witness). |
| **3. Readability and Player Obligations** *(human factors & documented requirements)* | **Untested for human usability; non-trivial explicit player obligations documented; do NOT apply unverified prose rewrites** | **No practical human usability experiment was conducted.** Every numerical or qualitative prediction in [usability.md](file:///work/usability.md) about human speed, ease, cognitive load, or error rate is **untested**. Documented player obligations in `instructions.md` are concrete and non-trivial (4 geometric definitions, `proceed to phase P` vs. `continue with rule X`, 3 multi-move manoeuvres, Phase-4 fixed lock squares held without recalculation, `3.3`'s 4-branch decision tree, and mirrored `4.R`/`4.F` and `5.R`/`5.F` tracks). An audit of our own Stage-1 wording proposals (§5) shows that several would alter priority, add move restrictions, omit checks, or recalculate fixed targets and are **not** approved changes. |

---

## 2. Full-Run Independent Measurement and Code-Aware Comparison Coverage

No verdict is inferred from a single `complete` boolean flag. Every supporting coverage count from [measurement-summary.json](file:///work/independent-results/full-independent/work/measurement-summary.json) and [comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json) is reported explicitly below.

### 2.1 Independent Exhaustive Measurement (Stage 2, Blind to Author Source)
- **Execution:** Coordinator network-disabled Ubuntu WSL (`bwrap`), 6 GiB `RLIMIT_AS`, frozen commit `4354d8b4ec63f294ecb69842224e5fcee12ad1d2`, unchanged frozen [krk_quarter_board.py](file:///work/krk_quarter_board.py) (`5d295d08...`) and [measure_krk.py](file:///work/measure_krk.py) (`70b166f2...`), exit `0`, `0` stderr bytes, `882.87 s`, peak RSS `1,274.61 MiB`, `0` cache evictions. All 11 positive/negative controls passed in the coordinator's isolated `frozen-controls` rerun ([stdout.log](file:///work/independent-results/frozen-controls/stdout.log)).
- **Domain and chess outcomes:**
  - Legal White-to-move KRK starts examined (`hmc = 0`, no castling, no en passant): **`175,168`**
  - Starts mating under every permitted White choice and every legal Black reply: **`175,168 / 175,168`**
  - Failing starts across all 9 failure categories (`instruction_gap`, `illegal_move`, `stalemate`, `rook_captured`, `fifty_move_draw`, `threefold_repetition_white`, `threefold_repetition_black`, `state_cycle`, `mate_claim_failed`): **`0`**
  - Exact per-start `L(s)` statistics (weighted once per start, cross-checked against all `175,168` rows of [per-start-records.jsonl.gz](file:///work/independent-results/full-independent/work/per-start-records.jsonl.gz)):
    - **Exact integer sum:** **`4,363,236`**
    - **Exact integer denominator:** **`175,168`**
    - **Minimum `L(s)`:** **`1`** (`344` starts)
    - **Maximum `L(s)`:** **`36`** White moves (`1,096` starts — strictly below the 50-White-move limit)
    - **Exact reduced rational mean `L(s)`:** **`1,090,809 / 43,792`** (decimal **`24.9088646328`**)
    - **Interpretation boundary:** This mean (`24.9088646328`) is the **mean of per-start longest permitted lines `L(s)`** (worst-case permitted White choice combined with longest legal Black defence per start); it is **not** average human or random game length.
- **Instruction-audit compliance (separate from chess outcomes):**
  - Starts with all checkmates explicitly authorized by selecting rule: **`175,168 / 175,168`**
  - DEEP RED continuation/outcome mismatches: **`0`** (`0` unauthorized checkmates, `0` stalemates, `0` no-reply, `0` mate-claim failures, `0` rook captures, `0` phase exit-state mismatches)
  - `(*)` single-move claim violations: **`0`** (`0` zero-move, `0` multi-move)
  - Labelled instruction gaps: **`0`**
  - Reachable graph size: **`288,928`** `(board, MethodState)` transitions across **`28`** distinct canonical method states.
  - Draw-check completeness: stalemate, rook capture, `(board, state)` cycles, claimable threefold board repetition on both White and Black turns across distinct method memories, twofold-vs-threefold distinction, 50-move limit (`hmc >= 100`), all permitted White variants, and all legal Black replies all verified (`true`).

### 2.2 Code-Aware Full State-Graph Comparison (Stage 3, `comparison_v2.py`)
- **Execution:** Coordinator network-disabled Ubuntu WSL (`bwrap`), 6 GiB `RLIMIT_AS`, frozen commit `df35465801a91560318fa83c8f826192cf6be6cd` (`comparison-source-v2`), [comparison_v2.py](file:///work/comparison_v2.py) (`0aa9a7a5...`), exit `0`, `0` stderr bytes, `398.27 s`, peak RSS `1,556.14 MiB`. Pre-freeze test suite ([test_comparison_v2_controls.py](file:///work/test_comparison_v2_controls.py)) passed all 10 base controls plus v2 Controls 11, 12a, 12b, and 12c.
- **Full coverage counts ([comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json)):**
  - Source identity verified: `true` (`candidate = c9922e39205d9abded8891f7731d46b849c5af11`, `runtime = f22ca3c8c77ccf8d`, uncompressed graph SHA-256 `0f44f67857fd14955a424c9031a88582d46f6ea7f3d3680ea8693b675639d523`).
  - Domain & roots: **`175,168 / 175,168`** legal starts paired (`0` missing, `0` extra, `0` duplicate author roots).
  - Per-start `L(s)` comparison: **`175,168 / 175,168`** roots matched (`0` mismatched; `ind_sum_L = auth_sum_L = 4,363,236`; `ind_max_L = auth_max_L = 36`; `ind_succeeding = auth_succeeding = 175,168`).
  - Reachable paired states & transitions:
    - Paired White states examined and matched: **`288,928 / 288,928`** (matching Stage 2's `trans_evals = 288,928`)
    - White candidate sets compared: **`288,928`**
    - White candidate variants paired 1-to-1: **`671,760 / 671,760`** (`0` unpaired independent, `0` unpaired author)
    - Terminal checkmate variants compared: **`552`**
    - Paired Black states compared and matched: **`671,208 / 671,208`** (`671,760 - 552`)
    - Legal Black replies compared: **`3,407,248`** (`0` unpaired independent, `0` unpaired author)
    - Paired successor boards and semantic memories matched: **`3,407,248 / 3,407,248`**
    - Author graph node coverage: **`176,672 / 176,672`** visited (`0` unvisited, `0` unreachable in author graph, `0` reachable-but-unvisited).
  - **Discrepancies by type:** **`0` total mismatch events** across every mismatch category (`counts_by_kind = {}`; [comparison-states.jsonl](file:///work/comparison-results/work/comparison-states.jsonl) contains `0` records in mismatch-only mode; full all-states regeneration command is recorded in [comparison.md](file:///work/comparison.md#L19-L31)).
  - **Rule-label formatting vs. selecting-rule and representation differences:** Descriptive author titles (`"3.1 Shrink"`, `"1.1(2) Rook waiting move"`, shared `"4.R1 ..."` for internal `FR1`/`FR2`) differ syntactically from independent short IDs (`"3.1"`, `"Corner.A.2"`, `"4.R1"`), but **`0` actual selecting-rule discrepancies** occurred anywhere. Likewise, six structural representation/algorithm differences in [quarter.rs](file:///work/author-comparison/source/src/krk/quarter.rs) (collapsed `Play::ordinary()`, Phase-4 lock-square recomputation, `3.2(2)` guarded-cage filter, `3.4` guarded orthogonal filter, `4.R4`/`4.F4` Chebyshev `king_distance` minimizer, `4.R1`/`4.F1` internal `FR1`/`FR2` split) proved behaviorally identical to literal prose execution across all `288,928` paired states (details in [comparison.md](file:///work/comparison.md#L97-L143)).

### 2.3 Code-Aware Supplemental Audit of Frozen Selector (`comparison_v2` Extension)
- **Strict attribution:** Collected during the **later code-aware `comparison_v2.py` traversal** of the unchanged frozen [krk_quarter_board.py](file:///work/krk_quarter_board.py) to close the reporting limitation documented in Stage 2 ([independent-measurement-assessment.md](file:///work/independent-measurement-assessment.md#L79-L80)). These numbers are **not** retroactively attributed to Stage 2's [measurement-summary.json](file:///work/independent-results/full-independent/work/measurement-summary.json).
- **Observed supplemental results ([comparison-summary.json](file:///work/comparison-results/work/comparison-summary.json#L87-L296)):**
  - `288,928 / 288,928` distinct reached independent states audited (`covers_full_independent_reachable_graph = true`), `0` diagnostics emitted (`states_with_any_diagnostic = 0`, so `3.4_NOTE = 0`), `0` `(*)` violations, `0` gaps.
  - **Rule `3.4` exact cardinality:** `total_reached_3_4_states = 4,800`; buckets: `0 -> 0`, `1 -> 0`, `2 -> 4,800`, `>2 -> 0` (`cardinality_not_2_count = 0`). Every reached `3.4` state supplies **both** stated orthogonal king moves.
  - **Per-rule reachability & non-determinism:** All `34` reachable rule/substep labels fired (with `2.1->Corner.A/B.mate = 0` matching `quarter.rs` lines 127–128 because a connected rook is always on or adjacent to the kings' line). **`140,880` of `288,928` reached White states (`48.76%`) permit `2` to `6` White moves** (`1.2`, `1.3`, `1.4`, `2.2`, `2.3`, `3.4`). Because the method explicitly allows tied choices on nearly half of all reachable states, **it must not be called deterministic**.

### 2.4 Frozen Independent Longest Witness Deliverable
- **Files:** [longest-game.pgn](file:///work/longest-game.pgn) (`sha256: 530f4145261cc9036dc20e096de23abec1f3542c6bd53294c963ef9e9eb88c5e`) and reproducible generator/verifier [generate_longest_game.py](file:///work/generate_longest_game.py).
- **Provenance:** Derived strictly from our frozen Stage-2 independent longest witness in [measurement-summary.json](file:///work/independent-results/full-independent/work/measurement-summary.json) (not a newly chosen author line): start `8/8/8/8/8/4R3/8/1K1k4 w - - 0 1`, ending in authorized `5.F2.2` checkmate at `7k/5K2/7R/8/8/8/8/8 b - - 71 36` (`36` White moves / `71` plies, `7` tied permitted White moves on the line, `0` repetitions on either turn, final halfmove clock `71 < 100`).
- **Independent verification (`python3 /work/generate_longest_game.py --check`):** `verified_ok = true`, `errors = []` — verified PGN parsing, legality of all 71 plies, candidate membership in frozen `krk_quarter_board.py`, exact selecting-rule comment on all 36 White moves, move count `36`, authorized mate, and exact match to the frozen witness and per-start record.

---

## 3. Final Disposition of All Original Findings and Wording Points

Every original observation from [reading.md](file:///work/reading.md) (`R-F1`–`R-F6`, `R-W1`–`R-W3`) and [reading-addendum.md](file:///work/reading-addendum.md) (`RA-F5`) is preserved below with its final disposition and evidence.

| ID | Original Observation | Concrete Evidence (Independent + Author Comparison + v2 Audit) | Final Disposition |
| --- | --- | --- | --- |
| **`R-F1`** | Potential DEEP RED continuation mismatches (`"after any Black move"` vs. premature mate/stalemate/rook loss) and Phase 1–2 `"or checkmate"` exits (`reading.md` §5.1) | Stage 2: `0` DEEP RED events across `175,168` starts / `288,928` transitions; `175,168 / 175,168` mates strictly at authorized rules. Stage 3: `552 / 552` terminal variants matched (`1.1->Corner.A/B.mate`: 236+236, `Corner.A/B.3`: 24+24, `5.R1/F1`: 12+12, `5.R2.2/F2.2`: 4+4); `0` mismatches. | **Hypothetical / unreachable concern (refuted)** |
| **`R-F2`** | Rule `2.3` phrasing `"Otherwise the rook is on our king's file:"` — potential gap if reached diagonally (`reading.md` §5.2) | Stage 2: `0` `INSTRUCTION_GAP(2.3)` across `175,168` starts despite explicit gap guard. Stage 3 v2 audit: `2.3` fired `2,624` times (`464` single-move, `2,160` two-move), `0` gaps, `0` mismatches vs. `quarter.rs` `Rule::B4`. | **Hypothetical concern refuted + minor non-functional editorial observation** |
| **`R-F3`** | `4.R4`/`4.F4` if WK already occupies `king_cage_lock_square` (`reading.md` §5.3) | Stage 2: `0` gaps despite explicit guard. Stage 3: `4.R4` (`876`) and `4.F4` (`876`) matched `quarter.rs` `FR5`/`FF5` identically (`quarter.rs` lines 662–665 also explicitly note `"Quick owns this one-square confinement; ordinary play cannot create it"`). | **Hypothetical / unreachable concern (refuted)** |
| **`R-F4`** | Potential `(*)` violation in `3.1` (`4.R1`/`4.F1`) from symmetric equal-area shrinks (`reading.md` §5.4) | Stage 2: `0` `(*)` violations. Stage 3 v2 audit: `3.1` (`18,888`), `4.R1` (`580`), and `4.F1` (`580`) all had exact cardinality `{1: N}` on `100%` of reached states. | **Hypothetical / unreachable concern (refuted)** |
| **`R-F5`** | Phase 4 header ordering: `"On entering this phase, determine the rook cage lock square..."` (lines 202–204) appears before `"Enter if: there is no target cage."` (line 208) (`reading.md` §5.5) | Under the literal reading (check `Enter if` using the global **Target cage** definition first, then fix lock squares upon entering Phase 4), all `175,168` starts succeed and match `quarter.rs` across all `3,096` Phase 4 states (`4.R1..4`: `1,548`, `4.F1..4`: `1,548`, `0` mismatches). | **Remaining non-functional editorial observation** |
| **`R-F6`** | Potential edge/legality/uniqueness failures in `3.3`, `3.4`, `4.R3`/`4.F3`, `4.R4`/`4.F4`, `Corner Task A/B`, and global pass guarantee (`reading.md` §5.6) | Stage 2: `0` gaps, `0` illegal moves, `0` `(*)` violations, `0` mate-claim failures. Stage 3 v2 supplemental audit closed Stage 2's `3.4` reporting limitation: `3.4` had exact cardinality `2` on all `4,800 / 4,800` states (`0` diagnostics), and every `(*)` rule (`29,848` states) had exact cardinality `1`. | **Hypothetical concerns refuted; Stage-2 `3.4` reporting limitation closed by v2 supplemental audit** |
| **`RA-F5`** | Addendum item 5 (changed topic from `R-F5`): tied-choice path sensitivity in `2.3` (`k7/2KR4/8/8/8/8/8/8`: `d7d6` → 3 moves vs. `d7d8` → 14 moves) (`reading-addendum.md` §2.5) | Stage 2 & 3: all permitted tied choices (`140,880` multi-candidate states across `1.2`, `1.3`, `1.4`, `2.2`, `2.3`, `3.4`) mate in `<= 36` White moves and match the author graph identically. | **Valid permitted choice (not a defect)** |
| **`R-W1`** | `2.3` `"Otherwise the rook is on our king's file:"` (`reading.md` §6.1) | `0` gaps on `2,624` reached `2.3` states; precondition holds everywhere reachable; `0` divergence from `quarter.rs`. | **Vacuous alternative / editorial observation only** |
| **`R-W2`** | Non-mate `"Then after any Black move..."` vs. Phase 1–2 `"or checkmate"` (`reading.md` §6.2) | `0` DEEP RED events across `175,168` starts (`552 / 552` terminal variants strictly on authorized mating rules). | **Hypothetical concern refuted** |
| **`R-W3`** | `3.1` `* ... smallest such valid quarter cage` vs. line 105 tied-choice note (`reading.md` §6.3) | `0` `(*)` violations across `18,888` `3.1`, `580` `4.R1`, and `580` `4.F1` states; tie-breaking never arises. | **Hypothetical concern refuted** |

**Ordinary reviewer coding mistakes (kept strictly separate from method findings):**
- *Stage 1:* Hand-typed illegal adjacent-kings test FEN resolved by ordinary chess input validation (`board.is_valid()` + KRK check) in `krk_quarter_board.py`.
- *Stage 2 (pre-freeze harness engineering in `measure_krk.py` / `test_measure_controls.py`):* Bit-unpacking shift `>> 20` → `>> 19`, Bloom hash mixing + turn-split piece masks, FIFO → LRU eviction, `_dfs`-guided witness walk, and Control 9 setup — all fixed before commit `4354d8b4`.
- *Stage 3 (pre-freeze comparator engineering in `comparison.py` / controls):* Removing retained `chess.Board` objects from LRU cache, adding `Corner.A/B` and `5.R1/5.F1` semantic checks, fixing Control 9's synthetic continuation and Control 11's root-`L` fixture preservation — all fixed before commit `df354658`.

---

## 4. Readability, Player Obligations, and Untested Usability Predictions

1. **Concrete player obligations documented in `instructions.md`:**
   - Tracking four spatial definitions (`connected`, `quarter cage` with strict outside-block and non-2×2 validity, `one-line quarter cage`, and `target cage`).
   - Distinguishing `proceed to phase P` (check entry condition, possibly skip) from `continue with rule X` (resume directly without rechecking entry condition), even though our code-aware comparison proved stateless phase re-dispatch happens to agree on all reachable states.
   - Tracking active step state across three multi-move manoeuvres (`3.2` step 2, `5.R2`/`5.F2` step 2, and `Corner Task A/B` steps 2–3, including the board-edge direction reversal in step 2).
   - Determining and holding Phase 4's two lock squares (`rook cage lock square`, `king cage lock square`) and track (`R` vs. `F`) fixed `"without recalculating them"`.
   - Evaluating Rule `3.3`'s 4-way nested `if / else if / else if / else` decision tree and applying mirrored rank/file terminology across Phases 4 and 5.
2. **Strict epistemic limitation on human usability:**
   - **No human usability experiment was conducted.** Every numerical or difficulty prediction in [usability.md](file:///work/usability.md) (e.g., predicting Phase 3 has the highest cognitive load, predicting plausible human errors, or estimating re-identification time such as `"in 1 second"`) is **untested speculation**, not evidence. Exhaustive AI/program verification establishes mathematical correctness of the rules, not human learnability, speed, or over-the-board accuracy.

---

## 5. Audit of Our Own Stage-1 Wording Proposals (`usability.md`)

Before recommending any edit from [usability.md](file:///work/usability.md), every proposal made in Stage 1 was audited for whether it alters behavior, priority, restrictions, checks, or player obligations. **Passing the original method does NOT establish equivalence of any modified wording.**

| Proposal in `usability.md` | What It Changes | Audit Classification | Recommendation |
| --- | --- | --- | --- |
| **Phase 1 (`usability.md:42`):** Unify `1.2` and `1.3` (*"preferring one that builds a valid quarter cage if possible"*) | **Alters priority:** soft wording risks converting mandatory `1.2`-before-`1.3` priority (`120,536` states) into a preference. | **Behavioral / priority change — UNVERIFIED** | **Do NOT apply / NOT approved.** |
| **Phase 3 (`usability.md:85-86`):** Rewrite `3.3` into a 2-line visual description | **Replaces decision logic:** informal *"separating our king from the blocked shrink target"* is unverified across `1,592` `3.3` states and risks geometric misparsing. | **Semantic rewrite — UNVERIFIED** | **Do NOT apply / NOT approved.** |
| **Phase 4 (`usability.md:101`):** Commentary suggesting a player can visually re-identify Phase 4 lock squares from the corner | **Recalculates fixed targets:** contradicts `instructions.md:202-204` (*"without recalculating them"*). Author code equivalence on unchanged rules does not authorize altering the written obligation. | **Alters player obligation — UNVERIFIED** | **Do NOT present as an approved rule change.** |
| **Phase 4 (`usability.md:110`):** Add `"one square along its rank [file]"` and substitute `"opposition"` in `4.R3`/`4.F3` | **Adds a move restriction** not in `instructions.md:221-222,246-247` (which allow any guarded king move onto R's file/rank, including diagonal if ever present), and bare `"opposition"` drops axis specificity. | **Adds move restriction — UNVERIFIED** | **Do NOT apply / NOT approved.** |
| **Phase 4 (`usability.md:111`):** Parameterize `4.R`/`4.F` into `"long axis / short axis"` | **Replaces concrete rank/file wording** with a new abstraction whose human error profile and exact edge cases are untested. | **Unverified rewrite** *(only verbatim side-by-side layout of unchanged text is purely visual)* | **Do NOT rewrite wording; verbatim side-by-side layout only if desired.** |
| **Phase 5 (`usability.md:129`):** Combine `5.R` and `5.F` into one brief visual sentence | **Omits explicit checks:** *"pull the rook one square back along its mating line"* drops explicit guarded-by-WK, target-cage, and rank/file checks. | **Omits checks / unverified rewrite** | **Do NOT apply / NOT approved.** |
| **Global (`usability.md:21`):** 1-sentence quadrant summary for **Quarter cage** | Informal gloss (*"bordering rook segments"* is looser than `"outside the whole block"`). | **Non-normative visual note only** (not safe as replacement) | **Not approved as replacement; optional clearly marked non-normative note only.** |
| **Phase 2 (`usability.md:62`):** Replace `2.3` `"Otherwise the rook is on our king's file:"` with `"If..."` | Vacuous on reachable states (`0` gaps on `2,624` states), but introduces a syntactically open `else` for arbitrary positions. | **Editorial trade-off** | **Keep existing text or add only a brief non-normative invariant note.** |
| **Phase 3 (`usability.md:87`):** Use defined `"one-line quarter cage"` in `3.1`/`3.2` | Exact substitution of a term defined at `instructions.md:65-66`. | **Purely editorial / definitional** | **Low-risk editorial option** *(still requires normal re-verification if prose is edited).* |
| **Corner Task (`usability.md:149`):** Parenthetical `(c-file / f-file)` & `(3rd / 6th rank)` gloss | Exact coordinate arithmetic for edge files (`a`/`h`) and edge ranks (`1`/`8`) when kept strictly as a parenthetical gloss alongside the original rule. | **Purely editorial parenthetical gloss** *(untested for human ease)* | **Low-risk optional gloss only** *(do not delete general wording).* |
| **Phase 4 (`R-F5`):** Place `"Enter if: there is no target cage."` before `"On entering this phase..."` | Pure presentation ordering (matches how Phases 1–3 and 5 place `Enter if:` first). | **Purely editorial layout** | **Low-risk editorial option** *(re-verify reading if edited).* |

---

## 6. Remaining Limitations and Epistemic Boundaries

1. **Development review evidence, not publication certification:** All results are conditional on the faithfulness of [krk_quarter_board.py](file:///work/krk_quarter_board.py) to `instructions.md`, the soundness of [measure_krk.py](file:///work/measure_krk.py) and [comparison_v2.py](file:///work/comparison_v2.py) (corroborated by their control suites), the integrity of `python-chess 1.11.2`, and the verified build identity of candidate commit `c9922e39205d9abded8891f7731d46b849c5af11` / runtime `f22ca3c8c77ccf8d`.
2. **Scope boundaries:** Measured domain is strictly legal KRK White-to-move positions with starting `halfmove_clock = 0` (matching `instructions.md` lines 7–8). Harmless *twofold* board occurrence counts were not tabulated (only claimable *threefold* repetitions on both turns were tracked and confirmed `0`).
3. **Network isolation distinction:** Live Gemini turns operated with provider networking under filesystem/PID isolation; only the coordinator's frozen-program runs (`frozen-controls`, `full-independent`, `full-comparison`) ran in network-disabled `bwrap` sandboxes.
4. **No human empirical evidence:** Practical human learnability, execution time, and error rate remain untested.
