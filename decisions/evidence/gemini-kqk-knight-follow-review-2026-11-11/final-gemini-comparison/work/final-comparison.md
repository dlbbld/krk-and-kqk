# Final Comparison (`/review/final-comparison.md`)

## 1. Paired Verification
Across all `144,508` legal WTM KQK starts (`sha256:e45051c6...`), the frozen independent program and author controller (`/review/author-knight-follow.rs`) achieve **exact policy equivalence**:
- **Universal mate & length:** All `144,508` starts force mate on every branch in `<=32` White moves (`62` max live plies `<100`; sum `2,127,892`; mean `14.725080964375675`; `0` length mismatches).
- **Move/state equivalence:** Across `296,776` independent White states (`176,756` author), `618,272` candidate contexts, and `1,993,560` Black replies and successor memories, `mismatching_white_records=0`.
- **Acyclicity & repetition:** `reaches_cycle_roots=0`, `possible_threefold_roots=0`, `possible_fifty_move_roots_in_acyclic_play=0`. Author both-turn history (`250` controls) confirms `0` single-path third visits (`808` White, `61,060` Black `>=3`-occurrence groups; max chains `1` and `2`).

## 2. Phase and Move Concerns in Reached Play
- **Phases (`/review/compare_memory.py`):** All `296,776` paired White states match across 7 relations: precomputed initial phase (`144,508`), Phase 2 after `1.1` (`69,008`), conditional Phase 2 after `1.2` via `BuildCage` startup recheck (`256`), Phase 1 continuation after `1.2`/`1.3` (`4,956`), Phase 3 after `2.1` (`28,720`), Phase 3 resumption at `3.1` (`47,512`), and Phase 4 resumption at `4.1` (`1,816`). Checking `final_squares` after White's `3.1`/`3.4`/`3.5` move matches checking after Black's reply because legal Black replies preserve final cages.
- **Moves/boundaries (`/review/boundary-audit.json`):** `local_issues={}`, `queen_losses=0` (Rule `1.2` never loses the queen), and `rule_4_2_without_support=[]` (`4.1` never has `0` moves; all `48` Rule `4.2` moves have king support and mate).
- **Mating rules:** Only `1.1` (`72`), `2.1` (`240`), and `4.2` (`48`) mate; continuing rules (`1.2`, `1.3`, `3.1`–`3.6`, `4.1`) never mate or stalemate.
- **Starred (`*`) rules & controls:** My earlier `3.2`/`3.3` note miscounted `d7` as knight distance from `Ke6` (`(1,1)` vs. `d4` at `(1,2)`). In reached play, Phase 1–2 screening prevents unscreened `3.1` issues: `k7/8/8/5Q2/8/8/8/7K w - - 0 1` plays `2.1` (`f5d7`, `f5b5`) and `k7/2K5/8/5Q2/8/8/8/8 w - - 0 1` plays `1.1` (`f5b5`, `f5b1`). Control `8/k7/8/1Q6/K7/8/8/8 w - - 0 1` reaches `4.1` in four memory contexts and plays `a4b4`.

## 3. Real Limitations Inactive in This Acyclic Run
- **`last_rule_id` splitting (`core.py`):** Expanded White states (`296,776` vs. `176,756`) without altering moves or lengths.
- **Unscreened `4.2` (`selector.py`):** Omits `king==support_mating_square` (checked in `author-knight-follow.rs:110`), but `4.1` always had a move.
- **Harness gaps (`method_bridge.py`, `survey_graph.py`):** Dead `queen_lost` check in `goes_to_four`, skipped Phase 1/3 exit checks on mating continuations, and omitted loop rows in `findings.jsonl` were unreached.

## 4. Unresolved Findings and Witnesses
- **Reached play / equivalence:** **None** (`0` unresolved playing or policy findings).
- **`review_paths.py` cycle-partitioning bug (inactive since `reaches_cycle_roots=0`):** Excluding `reaches_cycle` nodes from `order` drops cross-boundary 3-fold repetition witnesses and masks 50-move failures on sibling acyclic branches (**witness:** Control A in `/review/measurement-audit.md`: `root 0` branching to cycle `1<->2`, 3-fold repetition `0->4->6` on `"B0"`, and 100-ply path `8..108` gives `repetition_witness=None`, `clock_distance[0]=None`).
- **Unscreened Rule `3.1` invariant (unreached from `start`):** Direct `3.1` entry without `1.1`/`2.1` screening allows two lock moves (**witness:** `k7/8/8/5Q2/8/8/8/7K w - - 0 1`, `Qf5-d7/b5`) or leaves `WK` inside the block (**witness:** `k7/2K5/8/5Q2/8/8/8/8 w - - 0 1`, `Qf5-d7` with `Kc7`).

## 5. Inputs Read
`/review/independent-summary.json`, `/review/comparison-summary.json`, `/review/author-verification.json`, `/review/boundary-audit.json`, `/review/measurement-audit.md`, `/review/author-knight-follow.rs`, `/review/compare_memory.py`.
