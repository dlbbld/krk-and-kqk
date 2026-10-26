# Code-aware comparison: frozen independent selector vs the author's implementation

Stage: code-aware comparison (03-compare.md), after the coordinator froze the
first reading, preparation and measurement (coordinator commit `01393e1c…`).
My selector, readings, harness and measurement are unchanged. Neither
implementation was repaired.

## 1. Verdict

**COMPLETE EQUIVALENCE in reached play, for both of my interpretations
(default and strict-star).**
- **Scope:** every legal start and every state reachable from one, where the
  two implementations are walked together.
- **Basis:** `stage3/compare_v2/runs/default/comparison-summary.json` and
  `…/strict-star/comparison-summary.json`, produced by comparator v2.

| Count (each run) | Value | Supports |
| --- | --- | --- |
| `starts` | 144,508 mine, 144,508 author, 144,508 paired, 0 unpaired either side | same domain |
| `paired_white_states` / `compared_white_candidate_sets` | 289,168 / 289,168 | every candidate set compared |
| `white_candidates` | 662,168 mine = 662,168 author = 662,168 compared (872 game-ending) | candidate-by-candidate |
| `paired_black_states` / `compared_black_reply_sets` | 116,164 / 116,164 | every reply set compared |
| `black_replies` | 405,288 mine = 405,288 author = 405,288 compared | reply-by-reply |
| `compared_successor_memories` | 405,288 | every successor pairing checked against the table (§3) |
| `per_start_L` | 144,508 compared, 0 mismatches | L(s) equal for every start |
| `coverage` | author 193,772 / 193,772 states paired; mine 288,872 / 288,872 White states paired | no state left out on either side |
| `mismatches` | position 0, candidate_set 0, rule 0, failure_flag 0, reply_set 0, successor_presence 0, successor_memory 0, L_per_start 0 | — |

- **Per-state file:** `comparison-states.jsonl` has one record per paired
  White state and per paired Black state: 405,332 rows, 258,057,344 bytes, raw
  SHA-256 `8e3e44c27df822941f10a8ff928b9845f727c5f713503f96b18542981624d350`.
  It is identical for both interpretations, because the records do not depend
  on the reading in reached play. It is stored gzip-compressed in the evidence
  archive.
- **Equal aggregates** (the author's own audit and my measurement: 144,508/144,508
  starts mate, max 33, mean 15.516566557, same longest start
  `8/8/8/8/8/7Q/2k5/K7 w`) are **not** the basis of the verdict. The state-by-state
  counts above are.

**What the verdict does not cover.**
- States outside reached play. At my hand-set first-reading memories, the two
  codes differ (§5).
- Human usability.
- Clarity of the instruction text.
- Alternative readings I did not implement.

## 2. Inputs and identities

| Item | Identity |
| --- | --- |
| Author archive `03-author-source.zip` | SHA-256 `5a1b4a2a…f3dd8`, matches manifest (`37a0b7d1-manifest.json`, SHA-256 `99b53d5e…043b`) |
| `03-compare.md` | `1f125da5…a629`, matches manifest |
| Author source | commit `8778492432ca0435911caef249572f2a01650d99`. All 21 files in `comparison_source_sha256_raw` matched, with no extras. Re-verified unchanged after all runs. Extracted read-only to `/home/user/author-source` (outside my repository) |
| Toolchain | rustc 1.97.0 (2d8144b78 2026-07-07, LLVM 22.1.6, x86_64-unknown-linux-gnu); cargo 1.97.0 (c980f4866 2026-06-30); Linux sandbox (no Windows/WSL involved) |
| Build | `cd /home/user/author-source && CARGO_TARGET_DIR=/home/user/author-build cargo build --release --bins --locked --offline` (no dependencies; separate target dir so the source tree stays unmodified) |
| Runtime identity | `kqk_daniel build-id` → `e4e7d81c5b593e36` (matches the coordinator's runtime identity); binary SHA-256 `bbf45502…26da` |
| Author graph | `kqk_daniel graph > stage3/author_cli/graph.tsv`: 1,958,606 lines (193,772 nodes, 1,764,832 edges), 120,994,066 bytes, SHA-256 `fa0fd392b3cfbecc27c794181dbd117a1c5c5dd28dfc3e6be7086215ef9dae00`; also `audit.txt`, `labels.txt` |
| My selector | frozen `src/kqk_method.py` `84d44c48…c42e`, `src/kqk_mechanics.py` `228f0e75…69ac`, through frozen harness v4 adapter (`engine.py` `e05968ff…6101`, `kqk_adapter.py` `152486c6…d6a5`) |
| Comparator | v1 `stage3/compare_v1/compare.py` `21a87392…dad5c`; **v2** `stage3/compare_v2/compare.py` `f9e409a0…1b45` (hashes recorded before its runs) |
| Rust adapter (reconciliation only) | `stage3/author_adapter_v1/` (`src/main.rs` `897cacda…1eac`, `Cargo.toml` `e8b8c78b…c18c`); binary `3f586b6a…1e02`, built with `CARGO_TARGET_DIR=/home/user/adapter-build cargo build --release --offline` |

**Comparison commands** (from the repository root):

```sh
python3 stage3/compare_v2/compare.py --graph stage3/author_cli/graph.tsv --interpretation default --out stage3/compare_v2/runs/default
python3 stage3/compare_v2/compare.py --graph stage3/author_cli/graph.tsv --interpretation strict-star --out stage3/compare_v2/runs/strict-star
```

## 3. How states are paired (equivalent states, not identical layouts)

**The two memories.**
- **The author's** memory is one `Phase` value: `Quick`, `QuickKnightMate`,
  `BuildCage`, `ReachKnightDistance`, `ContinuePreparation`, `ReachFinalCage` or
  `Mate`.
- **Mine** is the phase plus a pending instruction ("start", "proceed to X",
  "continue with R", "end").

**The walk.** The comparator walks the product of both graphs breadth-first
from each legal start.
- At each paired White state it compares the sorted from-to candidate set and
  the selecting rule label.
- For every common candidate, it compares the Black reply set.
- For every common reply, it pairs the successor memories and continues.

**Correspondence table.** Behaviour is compared at every paired state. In
addition, each successor pairing is checked against this table (my memory →
accepted author phases):

| My memory after Black's reply | Author phase | Observed successor pairings (default) |
| --- | --- | --- |
| proceed to P2 (entry check) | ReachKnightDistance, Mate, BuildCage | 309,344 / 800 / 256 |
| proceed to P3 (entry check) | ReachFinalCage, Mate | 22,816 / 448 |
| continue with K1 | ContinuePreparation | 31,536 |
| continue with F1 | ReachFinalCage | 32,136 |
| continue with M1 | Mate | 2,368 |
| continue with C1 | BuildCage | 5,584 |

**Representation differences, not behavioural ones:**
- **Final position detected each move.** The author detects the final
  confinement (`final_squares`) at the start of every move, in every phase, and
  marks `Mate` on the move that creates it. Mine reaches phase four through
  "proceed to P2/P3" entry checks or "continue with M1".
- **`BuildCage` re-derives the phase.** The author keeps `BuildCage` after C2
  and re-derives the phase from the position on the next move. My C2
  continuation records "proceed to P2" when a cage exists after the reply.
- **Several memories map onto one.**
  - 296 of my states, all "proceed to P2", pair with two author memories
    depending on the path (BuildCage or Mate, versus ReachKnightDistance).
  - 85,028 author states pair with 2 to 5 of my memories, because the author's
    memory is coarser.
  - Behaviour matched in every pairing.

## 4. Harness revisions, failures and fault tests (all retained)

1. **Comparator v1.** Its `default` run (`stage3/compare_v1/runs/default/`)
   matched in every behavioural count, but reported **96 successor-memory
   mismatches** (256 pairings). All were "proceed to P2" ↔ `BuildCage` after
   C2. That was **a defect in my correspondence table**, not in either
   implementation: the author's `BuildCage` re-applies the same entry
   conditions. The v1 verdict "NOT EQUIVALENT" is retained as produced.
2. **Comparator v2.**
   - Adds `BuildCage` to the "proceed to P2" row, with the reason in the code.
   - Adds a coverage check that every White state of my frozen graph is
     paired. While writing that check I found it built a second adapter, whose
     memory numbering would not match. I fixed this before any v2 run;
     `compare.py.sha256-before-runs` records the hash actually run.
3. **Fault tests** (deliberate faults, full domain). None produced an
   equivalence verdict:

   | Run | Fault | Result |
   | --- | --- | --- |
   | v1 `fault-drop-candidate` | 1 candidate removed at 3,025 of my White states | 3,025 candidate-set mismatches; INCOMPLETE |
   | v2 `fault-drop-candidate` | same | 3,025 candidate-set mismatches; INCOMPLETE |
   | v2 `fault-drop-reply` | 1 Black reply removed at 1,293 paired Black states | 1,293 reply-set mismatches; INCOMPLETE |
   | v2 `fault-successor-memory` | author successor phase altered for 915 pairings | 915 successor-memory mismatches; NOT EQUIVALENT |
   | v2 `fault-empty-author` | empty author graph | 0 states compared; INCOMPLETE (an empty comparison cannot pass) |

4. **Adapter validation.** The Rust adapter (public API only: `Play { phase }`,
   `moves`, `advance`) was validated against **every** node of the unmodified
   CLI graph. All 193,772 states, 520,752 moves and 1,764,016 successor phases
   matched (`stage3/author_adapter_v1/validation_result.txt`). It is used only
   for §5; the verdict in §1 uses the CLI graph directly.

## 5. First-reading findings reconciled with reachability and the author's code

### 5.1 The uncertainty I actually encountered: K1 with the queen already at knight distance

- **Reading.** My reading.md wording point 1 / R-13: after K2's "continue with
  K1", Black's reply can already have put the queen at knight distance.
- **Reached.** This happens in reached play: 3,528 White positions from 37,520
  starts (stage-two measurement).
- **The author's code** resolves it the way my literal reading does. `K2` sets
  `ContinuePreparation`, documented as "Continue directly with K1 after K2; do
  not recheck phase entry". The knight-distance shortcut applies only to
  `ReachKnightDistance`.
- **Comparison result.** All 3,528 states pair with `ContinuePreparation`, and
  every one matched, each with exactly one candidate
  (`stage3/reconcile_v1/output/k1_already.json`).
- **What this agreement does not settle.** It shows two implementations agree;
  it does not show the prose is unambiguous. The competing reading ("K1's goal
  is met, proceed to phase three") remains a possible reading of the text. It
  was not measured, and it would play differently at these states.

### 5.2 Hand-set memories (F-01 to F-10; listed for completeness, unreachable)

- **Unreachable in both implementations.** None of these states is reachable
  from any legal start in either implementation: every reachable paired state
  is in the comparison, and none matches.
- **Code-level comparison** at the same position, with the author phase that
  corresponds to my memory (`stage3/reconcile_v1/output/handset.json`):

| Case (finding) | My default | My strict-star | Author | Kind of difference |
| --- | --- | --- | --- | --- |
| P1, P2 (F-05 F1 two moves) | F1: Qb4, Qd2 | same | F1: same two moves (both to Mate) | agreement; text claim "exactly one" fails in both codes |
| P9 (F-01 DEEP RED) | C1: Qb2#, Qh2 | same | C1: Qb2#, Qh2 (→ReachKnightDistance) | agreement: both codes allow the mating C1 move whose continuation cannot occur |
| P3 (F-06 F1 no move) | falls through to F4 | gap at F1 | no move | prose ambiguity (R-09). The author's code behaves like my strict-star reading |
| P4 (F-07) | F1: Qd2 | same | no move (author requires a current cage first) | code difference from a reading choice: F1's wording has no cage condition |
| P5 (F-08 F2 corner queen) | F2: Qa5, Qc1 | same | no move (no cage) | as P4 |
| P6 (F-09) | gap at F3 | gap at F2 | no move | agreement on "no instruction" |
| P7 (F-04) | gap K1..K3 | same | no move | agreement on "no instruction" |
| P8 (F-03) | K3: Qd2 (then M1 gap) | same | no move (author's K3 = moves that create the final confinement) | code difference: K3 formulation |
| P13 (F-02) | K3: Qd2+ (hangs the queen) | same | no move | as P8 |

**Code-level definition differences that never change reached behaviour:**
- **Final cage.** The author's is confinement-based (`valid_cage` +
  `corner_pair`: Black's king limited to a corner and its neighbour). Mine is
  "queen on a cage lock square of the cage's corner".
- **K3.** The author's K3 is any queen move that creates the final
  confinement. Mine is the one-line cage's lock square.
- **F2.** The author requires a cage-forming, non-edge target on the queen's
  file or rank. Mine is the perpendicular inward ray with no cage condition.
- **C2 with no candidate.** The author returns no move; mine falls through to
  C3.
- **Order of the final check.** The author checks for the final position
  before F1; my F-loop continues at F1.
- **Missing moves.** The author returns empty move sets and marks the state
  failed; mine raises labelled gaps.
- **Effect.** All of these coincide on every reached state, as the zero
  mismatch counts show.

## 6. Kinds of difference, kept separate

- **Prose ambiguity (instructions):**
  - R-13 / K1 already at knight distance: reached, and resolved identically
    by both codes;
  - R-09 / (*) zero-move fall-through: unreached; the author's code is
    strict-like;
  - "same corner" with no cage: unreached; both codes give no move;
  - plus the other terms and inferences of reading.md.

  These remain open as text findings.
- **Code errors.** None found in either implementation for reached play. At
  unreached hand-set states, the C1 mate (P9) and the F1 double move (P1, P2)
  are shared consequences of the wording, not errors of one implementation.
- **Measurement errors.** None. Per-start L(s) agrees for all 144,508 starts,
  and the author's audit totals equal my measurement.
- **Representation differences:** memory layout and where the final position
  is detected (§3).
- **Harness error (mine):** comparator v1's correspondence table, corrected in
  v2 (§4).

## 7. Files

- `stage3/author_cli/`: audit, labels, graph timing and stderr. `graph.tsv`
  itself (121 MB) is in the evidence archive, gzip-compressed, with the raw
  SHA-256 above.
- `stage3/compare_v1/`, `stage3/compare_v2/`: comparator source, hash recorded
  before runs, and per run `identity.json`, `compare.log`,
  `comparison-summary.json`, `comparison-mismatches.jsonl`,
  `mismatch-examples.json`. Every run's `comparison-states.jsonl.gz` is in the
  evidence archive; the raw SHA-256, bytes and rows of each are in its
  summary.
- `stage3/author_adapter_v1/`: adapter source, `Cargo.lock`, validator,
  validation result.
- `stage3/reconcile_v1/`: reconciliation script and outputs.
- `access-addendum-2026-10-26-comparison.md`.
