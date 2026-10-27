# comparison.md: stage three, code-aware comparison with the author's implementation (KRK half-board)

Date: 2026-10-26. This compares my frozen independent selector (`krk_method.py`, the first reading
in `reading.md`) with the author's controller `src/krk/half.rs` as run by `krk_daniel --half`. It
is a code-aware comparison. It is not another blind reading and not evidence about human learners.
All earlier artifacts are unchanged (section 9). Access record: `access-stage3.md`. Provenance
reconciliation: `provenance-reconciliation.md`.

---------------------------------------------------------------------------------------------------

## 0. Verdict and the counts that support it

**Complete equivalence on the reachable domain.** From every legal start, through every reachable
paired state, the two implementations offer the same White candidate sets with the same selecting
rules. They face the same legal Black replies, and they carry equivalent memories into every
successor. The per-start longest lines L(s) agree for every start. Every count below is from
`comparison/comparison-summary.json`, produced by harness v2 (sha256 `b2ed4bc6…`; command in
section 8).

| Claim | Supporting fields in `comparison-summary.json` |
|---|---|
| Every legal start was compared | `starts.legal_starts` = 175,168 = `starts.author_roots`; `start_domain_match` = true; `mismatches.start_domain` = 0 |
| Every reachable paired state was compared | `paired_states.total` = 382,496 (`white_to_move` 312,368, `black_to_move` 70,128). There is one JSONL record per state (`states_file.records` = 382,496, `complete` = true). |
| White candidate sets equal | `compared.white_candidate_sets` = 312,368. `white_candidates_independent` = `white_candidates_author` = `white_candidates_paired` = 358,128. `mismatches.white_candidate_set` = 0, `white_duplicate_move` = 0, `author_state_absent` = 0, `author_empty` = 0, `independent_gap` = 0, `author_illegal_move` = 0. |
| Same selecting rule (priority) for every candidate | `mismatches.white_rule` = 0 over 358,128 paired candidates. Per-rule table in `rule_pairs` (section 3). |
| Equivalent memory at every White state | `compared.white_state_memories` = 312,368; `mismatches.white_state_memory` = 0 |
| Black replies equal | `compared.black_reply_sets` = 70,128. `black_replies_independent` = `black_replies_author` = `black_replies_paired` = 282,336. `mismatches.black_reply_set` = 0, `author_reply_inconsistent` = 0, `black_no_reply` = 0. |
| Successor memories equivalent | `compared.successor_memories` = 282,840: 282,336 after Black replies and 504 after mating White moves. `mismatches.successor_memory` = 0, `successor_memory_terminal` = 0, `terminal_kind` = 0. |
| Per-start L(s) equal | `compared.per_start_L` = 175,168. `mismatches.L_paired_vs_frozen` = 0, `L_paired_vs_author` = 0, `L_frozen_vs_author` = 0. These compare my frozen `full-v4/starts.csv.gz`, the author's own `graph` values and L recomputed on the paired graph. |
| The author side is the author's compiled code | The adapter dump agrees with `krk_daniel --half graph` on all 241,840 nodes and 1,097,816 edges (`adapter_vs_cli_graph.differences` = 0). Build id `e4e7d81c5b593e36` equals the packet's `runtime_source_identity`. |
| Both reachable graphs fully covered | `coverage.independent_white_states_in_pairs` = 312,368 and `independent_black_states_in_pairs` = 70,128. These equal the frozen full-v4 graph's 312,368 / 382,496 states. `author_projection_equals_author_graph` = true (241,840). |
| Overall | `mismatches_total` = 0; `complete_equivalence_basis` = true; `mismatch_file.records` = 0 |

Each implementation's full reachable graph is covered. Every candidate and every reply of *both* sides
was paired; none was offered by one side only. So the paired exploration is closed under each side's
own successor relation. Its projection onto my side is my whole reachable graph, and its projection
onto the author's side is the author's whole reachable graph. The latter was checked as exact set
equality.

**Scope of the verdict.**
- It covers my frozen first reading as coded, and the author's `--half` controller (`SwitchPolicy::Never`;
  the excluded "Optional Optimization" FR0/FF0 never appears: `rule_pairs` has no FR0/FF0).
- The domain is every legal start with halfmove clock 0, explored over every permitted choice and reply.
- Memory equivalence is a mapping I defined (section 2), not an identity of layouts.
- Outside the reachable domain the two codes **do** differ (section 4). Those differences are latent:
  no legal start reaches them.
- Equivalence of the two implementations does not show that the text has only one reading. The author's
  code sharing my choices is evidence of the author's intent, not of textual clarity (section 6). The
  frozen findings and open points in `measurement.md` §7 are not closed by this stage.
- The repetition and fifty-move checks are those of my stage-two measurement, and they apply to the same
  tree. The author's measurement code has no repetition or fifty-move check (section 5c).

---------------------------------------------------------------------------------------------------

## 1. Inputs and identities

| Item | Identity |
|---|---|
| Author source (`/author`, read-only) | 21 files; each sha256 equals `comparison-packet-manifest.json` (`comparison/logs/author_source_sha256.txt`). It was hashed before reading and is unchanged after the build (`AUTHOR_SOURCE_UNCHANGED`). Controller `src/krk/half.rs` `10bd4fed…`. |
| Author build | `CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER=gcc cargo build --release --bins --manifest-path /author/Cargo.toml` with `CARGO_TARGET_DIR=/work/author-build`. The plain command failed because `/usr/bin/cc` is a dangling link (`/etc/alternatives` is absent in this sandbox). Log: `comparison/logs/author_build.log`, exit 101. The override changes the linker only; no source or setting was changed. Run log: `author_build_run2.log`, exit 0. `krk_daniel` sha256 `eb53dd1d…`. `krk_daniel --half build-id` gives `e4e7d81c5b593e36`. |
| Author audit | `krk_daniel --half audit`: 175168/175168 mate; 241,840 states; mean 21.982188528; longest 47 (`comparison/author-cli/audit.stdout.txt`). These aggregates are context only, not evidence of equivalence. |
| Author graph | `krk_daniel --half graph` → `comparison/author-cli/graph.tsv`, sha256 `8e9902e0…` |
| Author adapter | `comparison/harness/author_adapter/` (Cargo.toml `43c06eb4…`, main.rs `f3c23c8f…`, binary `f4786648…`). It calls only `Play::new`, `Play::moves`, `Play::advance`, `core::white_moves`, `core::black_moves` and `core::rook_hits`. Dump `comparison/results/author_adapter_dump.tsv`, sha256 `2dd238b7…`. |
| Independent selector | `krk_method.py` `769c0a51…`. It is hash-checked by the harness, imported, and not modified. |
| Frozen per-start results | `full-v4/starts.csv.gz` `449ded6d…` |
| Comparison harness | `comparison/harness/compare_paired.py` v2 `b2ed4bc6…`. v1 `43bfa27e…` is kept, with its run (section 5c). |
| Mechanics | Python 3.14.4, python-chess 1.11.2 (`/mechanics`); rustc/cargo 1.96.0; gcc 15.2.0 as linker |

All harness hashes were recorded before execution in `comparison/logs/HARNESS_HASHES.log`.

---------------------------------------------------------------------------------------------------

## 2. How the paired comparison works

- **State.** A paired state is (board, my memory, author memory), with White or Black to move. At the
  start my memory is `Memory()` (`phase=start`) and the author's is `Play::new(king, rook, black)`.
- **White state.**
  - I compute my candidates with `krk_method.candidates`; gaps are caught and recorded, never repaired.
  - I look up the author's actions for (board, `Play`) in the adapter dump.
  - I compare the sorted move sets and, move by move, the selecting rule (`Z1.k` ↔ `Z1`, otherwise
    identical labels) and the memory after the move.
  - For a move both offer, the successor Black state carries both post-move memories. Mates and
    stalemates are classified by python-chess on my side and by "no reply, rook gives check" on the
    author side (as in the author's `measurement.rs`).
- **Black state.** I compare python-chess legal replies (with a capture flag) with the author's
  `core::black_moves` list. For a reply both offer, the successor White state carries both memories,
  and their equivalence is checked at the new board.
- **Memory equivalence** (canonical state at a White-to-move board; computed in the harness with its own
  cage test, independent of both sides):

  | My memory | Canonical | Author `Play` |
  |---|---|---|
  | `phase=start` | the text's entry checks at this board: phase zero → `Z,1`; no half cage → `one`; otherwise `two`, plus the single axis or `either` | `quick=Some((o,0))` → `Z,1`; otherwise as below |
  | `phase=zero continue_at=Zx.k` | `Z,k` | `quick=Some((o,k-1))` |
  | `phase=one continue_at=B1` | `one` | `axis=None` on a board **without** a half cage |
  | `phase=one proceed_to=phase two` | `two`, plus the axis or `either` from the cages now present | `axis=None` on a board **with** a half cage |
  | `phase=two play=d` | `two,d` | `axis=Some(d)` |
  | (terminal) `…(mate)` | `Z` or `two,d` | `Z` for a Z1/Z2 action, otherwise `two,axis` |

  The author's `Play` has no phase field. Its code runs B1–B4 whenever no half cage exists
  (`allowed_moves_policy`: `if rank.is_none() && file.is_none() { return prepare(..) }`). So an
  author memory with `axis=None` means phase one or "phase two, direction not yet chosen", depending on
  the board. The mapping makes that dependence explicit. A memory pair that the mapping does not equate
  counts as a mismatch, even if the next candidate sets happen to coincide.
- **Records.** `comparison/comparison-states.jsonl` holds 382,496 records (350,391,350 bytes,
  sha256 `3c6a652b…`). I wrote the full file because it was practical. Each record has: FEN; side;
  both raw memories; for White, both canonical memories, both sorted candidate lists (move, rule, memory
  after), and each successor with both memories, its terminal type and its match flag; for Black, both
  sorted reply lists and each successor's canonical memory pair. A `match` flag covers everything.
  Mismatch-only file: `comparison/results/paired/comparison-mismatches.jsonl` (0 records).
- **L(s).** It is recomputed on the paired graph: longest permitted mating line in White moves,
  including the mate, and undefined if any branch fails. It is compared per start with my frozen
  `full-v4/starts.csv.gz` and with the author's own solver values in `graph.tsv`
  (`comparison/results/paired/per_start_L.csv.gz`).
- **Negative controls** (`comparison/harness/compare_controls.py`; section 5c). Each one perturbs a single
  input copy, or wraps my selector in memory, and requires the expected counter to become non-zero.

---------------------------------------------------------------------------------------------------

## 3. Agreements

Selecting rules over all 358,128 paired White candidates (`rule_pairs`), mine|author:

| Rule | Paired candidates | Rule | Paired candidates |
|---|---|---|---|
| Z1.1/Z1.2/Z1.3 \| Z1 | 28 / 28 / 24 | Z2.1/Z2.2/Z2.3 \| Z2 | 28 / 28 / 24 |
| B1 \| B1 | 125,112 | B2 \| B2 | 8,224 |
| B3 \| B3 | 4,952 | B4 \| B4 | 656 |
| FR1/FF1 | 52,236 each | FR2/FF2 | 8,020 each |
| FR3/FF3 | 11,492 each | FR4/FF4 | 1,388 each |
| FR5/FF5 | 34,888 each | FR6/FF6 | 1,488 each |

These equal the per-rule edge counts of my frozen stage-two census (`measurement.md` §5b), as they
must if the trees coincide. Candidate-set sizes over White states: 1 move 269,104; 2 moves 41,092;
3 moves 1,848; 4 moves 324. Every mate (504 edges) is FR4/FF4 on an edge line (456) or Z1.3/Z2.3 (48),
so it falls under a rule that authorises termination on my side. Stalemates 0, rook captures 0, cycles
0.

Memory correspondence at White states (`memory_pairs_at_white_states`; orientation digit abstracted):

| My memory | Author `Play` | States |
|---|---|---|
| `phase=start` | `axis None, quick None` | 99,856 (phase-one starts and both-cage starts) |
| `phase=start` | `axis Some(Rank)` / `Some(File)` | 37,628 / 37,628 (single-cage starts) |
| `phase=start` | `quick Some((o,0))` (axis None 48; Some(Rank) 4; Some(File) 4) | 56 (phase zero) |
| `phase=one continue_at=B1` | `axis None` | 18,416 |
| `phase=one proceed_to=phase two` | `axis None` | 52,112 |
| `phase=two play=rank` / `play=file` | `axis Some(Rank)` / `Some(File)` | 33,284 / 33,284 |
| `phase=zero Z1.2 / Z2.2 / Z1.3 / Z2.3` | `quick Some((o,1))` / `Some((o,2))` | 28 / 28 / 24 / 24 |

Each of my states pairs with exactly one author memory (`pairs_per_independent_state_max` = 1). An
author state pairs with up to two of mine (`pairs_per_author_state_max` = 2). That is why the author
graph has 241,840 White states against my 312,368 (section 5d).

Rule-by-rule code reading (author `half.rs`, `board.rs`, `core.rs`) agrees with my reading on these points:
- **Phase-zero entry.** The black king is in a corner, our king two squares along an edge, and the rook on
  the parallel neighbour line (`quick_orientation`), at any rank of that line.
- **B1.**
  - Candidates are rook moves to squares that are "not adjacent to the black king, or adjacent to our
    king" (`rook_safe`).
  - The minimum depth is taken *per axis*, and the union of both minima is offered (my F8 reading).
  - A move in both pools is listed once (my F9 reading).
  - B1 does not fix the axis (`next_axis: None`; my F10).
- **B2.** Not already on an empty edge line; the target is an empty edge line not adjacent to the black
  king. Emptiness is judged by kings only.
- **B3/B4.** Every corner not adjacent to the black king. The label is B4 if the rook is in a corner,
  otherwise B3 (my F4 and I7).
- **"Attack".** It means geometric adjacency, whatever the protection, in FR1/FF1 and B2–B4 (my F5 and I1).
- **FR1.** The minimum depth among tightening squares not adjacent to the black king.
- **FR2.** The one-step advance would tighten and is adjacent to the black king. The rook then moves
  along its line to the far edge, computed from the black king's file in the north frame (h for a–d,
  a for e–h).
- **FR3.** As FR2, when the black king is adjacent to the rook.
- **FR4.** Opposition, then check on the black king's line.
- **FR5.** Approach square = file ±1 (towards h for a–d), on the line next to the rook on our side. The
  king steps by the sign of each coordinate difference, which equals my "shared line, else diagonal" rule.
- **FR6.** Far edge; if already there, one square inward *along the rook's line* (my F7 reading).
- **Direction at phase-two entry.** Both axes are offered when both cages exist (my F11).
- **Approach target.** Neither implementation remembers it; it is recomputed every turn (F18).

---------------------------------------------------------------------------------------------------

## 4. Concrete code differences (none reachable from a legal start)

These were found by reading the code and confirmed with a constructed-state probe
(`comparison/harness/probe_constructed.py` v2 `46f2714d…`; `comparison/results/constructed/`, log
`comparison/logs/probe_constructed_run2.log`). The probe pairs my memory classes with
`krk_daniel --half half-moves none|rank|file` on all 175,168 legal White-to-move boards. Such
pairings are **not** reachable states, and they do not enter the verdict. Two classes agree
everywhere they are defined. Phase-one rules B1–B4 agree on all 87,360 boards without a half cage,
all with non-empty sets. FR1–FR6 and FF1–FF6 agree on all 50,176 boards with a cage on the held axis.

**D1. "Continue with B1" while a half cage exists** (my F1).
- My code applies B1 under reading A: any rook move after which a cage exists, minimum depth. The
  author's code has no phase memory and plays phase two whenever a cage exists.
- Example `8/8/8/4k3/R7/8/4K3/8 w - - 0 1`, memory `phase=one continue_at=B1`:
  - mine: B1 {Rb4, Rc4, Rg4, Rh4};
  - author `half-moves none`: `e2d3:1`, i.e. FR5 Kd3 with rank axis.
- Probe class `one_B1`: 87,808 cage boards differ (63,748 in moves, 24,060 only in the carried axis).
  Example `8/8/8/8/8/2k5/1R6/K7 w`: mine B1 has 10 moves; author {Rb8 (file), Rh2 (rank)}.
- Text: "When an instruction names a rule, continue at that rule without rechecking a phase's entry
  condition" against "**Enter if:** there is a half cage". In effect the author's code takes my
  reading C, which I had said the text does not allow.
- Reached: **never**. The paired graph has 18,416 White states with `continue_at=B1`, and the author is
  `axis=None` on a cage-free board in all of them (0 `white_state_memory` mismatches). This matches
  my census, which found F1 not reached.
- Classification: a prose ambiguity, resolved differently in unreachable states. It is not a reachable
  code error on either side.

**D2. Phase-two memory on a board with no half cage.**
- My code raises a labelled gap. The author's code falls back to B1–B4.
- Example `8/8/8/4k3/8/8/4K3/R7 w - - 0 1`, memory `phase=two play=rank`:
  - mine: `GAP FR1 no rank cage exists`;
  - author `half-moves rank`: `a1a4:0` (B1).
- The same holds after B1 with "proceed to phase two" and no cage. Example `8/8/8/8/8/k7/8/KR6 w`:
  - mine: `GAP B1 told to proceed to phase two but its entry condition fails`;
  - author: `b1b2` (phase one).
- Probe: 87,360 boards in each of `one_P2`, `two_rank` and `two_file`.
- Text: "Phases go forward only. Once you leave or skip a phase, never return to it." The author's
  fallback would return to phase one.
- Reached: **never**. A cage cannot disappear in phase two without a rook capture, and there were 0
  captures. My selector raised no gap.
- Classification: a latent divergence in unreachable states. The author's behaviour there would conflict
  with the text, and mine is a labelled gap. Neither is a reachable error.

**D3. Held axis has no cage but the other axis has one.**
- Both sides supply no move. Mine raises a labelled `GAP FR1`/`FF1`; the author returns an empty list,
  which its measurement counts as a failure.
- Example `8/8/8/8/8/8/2k5/KR6 w`, memory `phase=two play=rank`.
- Probe: 37,632 boards per axis. Reached: never.
- Classification: a representation difference (labelled gap vs unlabelled empty set).

**D4. Phase-zero sequence targets.**
- The author fixes all three targets in the corner frame found at the start (`quick_move`: c-file of
  the frame; step 1 on the same rank, step 2 one rank away from the edge or back, step 3 on the edge
  rank). Mine recomputes each step from the current position (the black king's current file or rank).
- These coincide whenever Black's replies are the forced ones. The paired graph confirms identical moves
  and rules at every reached phase-zero state, from all 56 phase-zero starts. That is 160 paired Z
  candidates: 28 + 28 + 24 per sequence, because some step-3 states are reached from more than one
  start. The census shows all 104 phase-zero Black states have exactly one reply.
- Reached divergence: none. Classification: representation (stored orientation vs recomputation).

**D5. Rule guards present in my code and absent in the author's.**
- These are F12 (approach square "defined only when Black is on the rank immediately next to the
  rook's rank"), F13 (an illegal approach step), FR2/FR3 "rook already on the far edge", and FR4/FR6
  move legality.
- The author computes the target without the definedness test and keeps it only if it is legal (an
  empty set otherwise). Mine raises a labelled gap.
- The probe shows no legal board with a cage on the held axis where these produce any difference
  (50,176 identical per axis). These guards are therefore vacuous over the whole cage space, not only
  the reachable part.
- Classification: representation; neither code is in error.

**D6. B3/B4 with no reachable safe corner** (my F3).
- Mine raises a labelled `GAP B4`; the author returns an empty list.
- No legal board without a cage produces this under B1 memory (87,360 identical, all non-empty).
- Classification: representation; vacuous.

**D7. Termination flag.**
- My candidates carry `terminal_authorized` for Z1.3/Z2.3 and edge FR4/FF4. The author's `Action`
  has no such notion. Its measurement treats any checkmate as a win.
- The DEEP RED audit is therefore defined only on my side. It applies unchanged to the author's tree,
  because moves and rules coincide (504 mates, all under authorising rules).
- Classification: representation.

**D8. Axis preset at the start.**
- `Play::new` stores the axis when exactly one cage exists, even while the Z sequence is active, where
  it is ignored. Mine sets the direction with the first phase-two move.
- These are equivalent: the paired starts show `phase=start` ↔ `axis Some(d)` 75,256 times, all matched.
- Classification: representation.

**D9. Author code not used by `--half`.**
- `SwitchPolicy::First/Optional` (FR0/FF0, `--half-optimized`, the one-strip experiment) and
  `Play::optimized` are present in the source but inactive here. The excluded "Optional Optimization"
  is therefore not part of this comparison.

The constructed F2 positions (B1 stalemate) are **shared**. Under phase-one memory the author's B1 also
gives `h7b7` in `k1K5/7R/8/8/8/8/8/8 w` and `b1b7` in `k7/8/K7/8/8/8/8/1R6 w`, both stalemate
(`comparison/logs/author_cli_probes.log`). Both are unreachable for both implementations: at the start
these boards enter phase zero (author: `h7h6` Z1).

---------------------------------------------------------------------------------------------------

## 5. Classification of differences

**5a. Prose ambiguity.**
- D1 is the one point where the two codes resolve the text differently (F1). It has no reachable
  effect.
- D2 rests on the same text ("never return", "continue at that rule without rechecking"). The
  author's code would return to phase one, but no legal start reaches that state.
- Every other wording point is resolved the same way by both codes (section 6).

**5b. Code errors.**
- None found in either implementation on the reachable domain: 0 mismatches of every kind.
- Latent, unreachable: the author's position-derived phase (D1, D2) departs from the literal phase
  rules in states that cannot arise from a legal start. I do not call this an error of play, and I
  have not repaired it.

**5c. Measurement and harness errors** (mine, this stage; all preserved):
- **Comparison harness v1** (`43bfa27e…`) read the adapter's reply and target fields one column too
  far right.
  - Every author reply list was empty. Run 1 reported 70,080 `black_reply_set`, 175,000 L and
    241,464 cross-check mismatches, and explored only the starts.
  - The outputs are kept in `comparison/results/run1-v1-field-index-bug/` (gzipped) with log
    `comparison/logs/compare_paired_run1.log`.
  - v2 fixes only the two field indices.
- **Controls v1** (`2cb7deb0…`) crashed at selector import in every control; `dataclasses` needs the
  module in `sys.modules`. Kept in `comparison/results/controls-run1-v1-module-registration-bug/`.
  v2 registers the module.
- **Probe v1** counted "both empty" as "same"; the run is kept as `results/constructed-run1-v1`.
  **Provenance check v1** compared two logs without alignment; its log is kept.
- **Author measurement code** (`measurement.rs`): it counts White-to-move states only and has no
  repetition or fifty-move check. That is a difference of measurement scope, not of method. My stage-two
  checks found no repetition (not even a second occurrence) and a deepest non-mate ply of 92 on the
  same tree.
- The longest line printed by `krk_daniel --half game` for `8/8/8/8/8/1k6/8/K1R5 w` (1.Rc8 Kb4 …)
  differs in Black's choices from my `longest.pgn` (1.Rc8 Ka3 …). Both have 47 White moves. Several
  longest lines exist; each tool prints one of them.
- **Negative controls v2** (they test the harness only), `comparison/results/controls/controls_result.json`:

  | Control | Perturbation (one item) | Expected counters (value) | Pass |
  |---|---|---|---|
  | author_drop | dropped one author action (node 54, c1c8 B2) | white_candidate_set 1, adapter_vs_cli_graph 1 | yes |
  | author_rule | relabelled FR1->FR2 at node 344 | white_rule 1, adapter_vs_cli_graph 1 | yes |
  | author_memory | axis Rank->File after FR5 at node 337 | successor_memory 5, white_state_memory 5 | yes |
  | author_reply | dropped reply c2c1 at node 0 | black_reply_set 1, adapter_vs_cli_graph 1 | yes |
  | author_terminal_memory | terminal FR4 memory Rank->File at node 44676 | successor_memory_terminal 1 | yes |
  | mine_memory | selector wrapper: mine_memory | successor_memory 9, white_state_memory 9 | yes |
  | mine_extra | selector wrapper: mine_extra | white_candidate_set 1 | yes |
  | frozen_L | L+1 on the first start row | L_paired_vs_frozen 1, L_frozen_vs_author 1 | yes |

  Result: **8/8 passed** (log `comparison/logs/compare_controls_run2.log`; `controls_result.json` sha256 `b85ba87f…`). Each control ran on the full domain.

**5d. Representation differences.**
- Memory layout (section 2): my phase/rule/proceed/direction against the author's axis plus the
  Z orientation and step.
- My graph keeps `phase=start`, `continue_at=B1` and `proceed_to=two` distinct where the author
  collapses them into `axis=None` or a preset axis. Hence 312,368 against 241,840 White states.
- Labels: `Z1.1–Z1.3` against `Z1`.
- Labelled gaps against empty lists (D3, D5, D6), and the termination flag (D7).

---------------------------------------------------------------------------------------------------

## 6. Stage-one uncertainty: actually encountered vs. listed for completeness

The quoted status comes from frozen `reading.md` §5 and §4. The "author code" column comes from
`half.rs`. Agreement of the codes is not a resolution of the wording.

| Point | Stage-one status | Author code | Reachable effect |
|---|---|---|---|
| F1: B1 under "continue with B1" when a cage exists | **Actually encountered**: "This is an uncertainty I actually had to resolve in code". Chose reading A. | Position-derived phase, effectively reading C (D1) | None: not reached (18,416 `continue_at=B1` states, all cage-free) |
| F5: meaning of "attack" | **Actually encountered**: "I had to choose a meaning". Chose adjacency, "moderate confidence". | Adjacency (`adjacent`), with the B1 exception `rook_safe` | Same choice. Census: the protection-aware variant would change no reached set. |
| F8: B1 "smallest" per kind vs overall | **Actually encountered**: "I had to decide whether 'smallest' is per kind or overall". Chose per kind. | Per axis, union | Same choice. The overall reading (stage-two edge filter) gives mean 20.667…; untested by either code. |
| F9: a move making both cages | Implemented choice (I6) | Listed once in the union | Same; impossible in the reached domain |
| F3: B4 "another corner" with the rook not in a corner | Gap raised (I8), "never encountered" | Empty list | Same (no move); vacuous over all cage-free boards |
| F12, F13: FR5 undefined square, illegal step | Gap raised, "never triggered" | No guard; legality filter | None; vacuous over all cage boards |
| F7: "inward" in FR6/FF6 | **Listed for completeness**: "contextually clear; listed only for completeness". Along-the-file "seems not intended". | Along the rook's line (`waiting_file` 1 or 6) | Same choice. The along-file alternative is still unimplemented and reached by 166,960 starts (`measurement.md` §7.1). |
| F4: B3 as an assertion | **Listed for completeness**: "the candidates are identical; only the rule label differs" | B3/B4 label by rook-in-corner, the same as mine | None |
| F1 reading B (B1 inapplicable → B2–B4) | **Listed for completeness** (alternative) | Not taken | Unreached |
| F6, F15a, F20, F21 | Stated **clear** / no practical effect | Same treatment | None |
| F10, F11 | Literal choices, not wording doubts | Same (`next_axis: None`; both axes offered) | F11 reached at 12,544 starts; identical |

Of the three main wording points, two (F5, F8) were resolved identically by both codes. One (F1) was
resolved differently, but only in states that neither implementation reaches. The alternatives I listed
only for completeness (F7 along-file, F4 assertion, F1 reading B) are not taken by the author's code
either.

---------------------------------------------------------------------------------------------------

## 7. Frozen findings after comparison (status notes only; `reading.md` and `measurement.md` unchanged)

- **No new reachable finding.** The author's tree equals mine, so stage two's RED 0, (*) 0 per rule
  and gaps 0 describe the author's reachable behaviour as well. The per-turn (*) note (F11, 12,544
  starts with two moves at phase-two entry) is the same in the author's code.
- **F2** (B1 can stalemate in constructed states): shared by the author's code; unreachable for both.
- **Open points remain open:** F7 along-file, F5 protection-aware, F8 overall minimum, and their
  combinations (`measurement.md` §7.1–7.4). Neither implementation exercises them. This stage adds no
  measurement of alternative readings.

---------------------------------------------------------------------------------------------------

## 8. Commands (from /work)

```
# author build (plain command fails here: dangling /usr/bin/cc)
CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER=gcc cargo build --release --bins --manifest-path /author/Cargo.toml
author-build/release/krk_daniel --half audit
author-build/release/krk_daniel --half graph > comparison/author-cli/graph.tsv
# adapter
CARGO_TARGET_DIR=/work/comparison/adapter-target CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER=gcc \
  cargo build --release --offline --manifest-path comparison/harness/author_adapter/Cargo.toml
comparison/adapter-target/release/author-adapter > comparison/results/author_adapter_dump.tsv
# paired comparison (regenerates comparison-states.jsonl and comparison-summary.json)
PYTHONPATH=/mechanics PYTHONDONTWRITEBYTECODE=1 python3 -u comparison/harness/compare_paired.py \
  --adapter comparison/results/author_adapter_dump.tsv --author-graph comparison/author-cli/graph.tsv \
  --frozen-starts full-v4/starts.csv.gz --out comparison/results/paired \
  --states comparison/comparison-states.jsonl --summary comparison/comparison-summary.json
# negative controls, constructed-state probe, provenance check
PYTHONPATH=/mechanics PYTHONDONTWRITEBYTECODE=1 python3 -u comparison/harness/compare_controls.py --out comparison/results/controls
PYTHONPATH=/mechanics PYTHONDONTWRITEBYTECODE=1 python3 -u comparison/harness/probe_constructed.py \
  --author-bin author-build/release/krk_daniel --out comparison/results/constructed
python3 -I comparison/harness/provenance_check.py /work
```

Raw logs are in `comparison/logs/`: build, adapter run, compare runs 1–2, controls runs 1–2, probe
runs 1–2, CLI probes, provenance check and hash snapshots.

---------------------------------------------------------------------------------------------------

## 9. Preservation

- Before opening `/author`, I hashed the 304 files then under `/work`
  (`comparison/logs/originals_sha256_before.txt`, 05:28:03Z).
- Against the stage-two "after" snapshot, the only differences were files added since then; no
  pre-existing file had changed.
- After this stage the same 304 files are re-hashed (`comparison/logs/originals_sha256_after.txt`).
  The result is in `access-stage3.md`.
- Neither selector nor any method was repaired. New material lives only in `comparison/`,
  `author-build/`, `comparison.md`, `access-stage3.md` and `provenance-reconciliation.md`.
