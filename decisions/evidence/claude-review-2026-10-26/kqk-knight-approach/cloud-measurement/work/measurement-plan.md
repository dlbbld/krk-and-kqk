# Measurement plan (stage two): KQK knight approach

Status: **prepared, not run.** No full-domain execution has taken place. The run
waits until the coordinator confirms it has retained the preparation commit and
hashes (see `measurement-ready.json`, supplied with the checkpoint).

## 1. What is measured

- **Selector:** the frozen first-stage implementation (`src/kqk_method.py`,
  `src/kqk_mechanics.py` at commit `dc10c35`), unchanged and imported read-only.
- **Two interpretations,** both run in full and reported separately:
  - `default`: a (*) rule whose condition holds but which has no move is
    skipped, and the next rule is checked (R-09, reading.md).
  - `strict-star`: that case is a labelled instruction gap (`--strict-star`).

  Their reachable behaviour differs exactly where a (*) rule applies with zero
  moves. Running both in full measures every such difference.
- **Domain:** every legal position with White king, White queen and Black king,
  White to move, half-move clock 0, no castling rights, no en passant.
  - Derived independently in the controls three ways: own ray code, the frozen
    mechanics, and arithmetic (249,984 placements − 26,040 with adjacent kings
    − 79,436 with Black in check = **144,508**).
  - The full run recounts and reports this number.
- **Method memory at start:** "start of method" (phase checks from zero A). No
  optional extension, and no other source of instructions.

## 2. State and exploration

- **Full state** = piece squares + side to move + method memory:
  - **White to move:** (phase, pending instruction "start" / "proceed to X" /
    "continue with R" / "end", and the last rule when the instruction is "end").
  - **Black to move:** (phase, pending continuation, rule just used, piece
    moved). This is what `Method.after_black` reads.
- **White edges:** exactly the candidates `Method.choose` returns, including
  every tied choice. No filter, ordering or selection.
- **Black edges:** every legal reply, including capturing an unprotected queen.
- The graph of all full states reachable from all 144,508 starts is built
  breadth-first (`engine.Graph.build`).

## 3. Outcome rules (per start; a failure on any branch fails the start)

| Outcome | Definition | Class |
| --- | --- | --- |
| Success | every line from the start ends in checkmate within White's 50th move | success |
| Instruction gap | the selector raises a labelled `InstructionGap` (incl. strict-star (*) gaps, unsupported continuations, "end" mode without mate) | failure (missing move) |
| Stalemate | a permitted White move stalemates | failure |
| Queen lost | a legal Black reply captures the queen | failure |
| Memory cycle | a full state (board + memory) can recur: unbounded play and a repeatable position | failure |
| Claimable threefold | some board (pieces + side to move) can occur a **third** time on one line, on either side's turn, across any memories | failure (possible draw) |
| Second occurrence | some board can occur a second time on a line | informational only, not a failure |
| Fifty-move limit | a line reaches White's 51st move: 100 plies with no capture (clock starts at 0), so a draw is claimable | failure (possible draw) |
| Harness error | any adapter/engine exception | run incomplete |

- **Audits,** counted separately from chess outcome, each with positions, rules
  and affected starts:
  - **DEEP RED:** the rule's continuation needs a Black move, but White's move
    ended the game (mate or stalemate);
  - **(*) one-move claim:** 0 or more than 1 moves where a (*) rule applies;
  - **exit state not met:** a phase is left without its stated exit state;
  - **stated mate not achieved:** ZA1/ZB1/M2 do not mate;
  - **K1 with the queen already at knight distance** (R-13, informational).
- **L(s):** the longest mating line in White moves, mating move included. It is
  defined only for successful starts. The all-start maximum and mean are left
  undefined if any start fails or the run is incomplete. Figures for the
  successful cohort are reported with their denominator.

## 4. Algorithms (harness v4, `stage2/harness_v4/`)

1. **Memory cycles.** Tarjan SCCs on the full-state graph; every node on a
   non-trivial SCC is a memory cycle.
2. **Board repetition.** Project nodes to boards (pieces + side to move) and
   take SCCs of the board graph. A board can repeat on a line only inside a
   non-trivial board SCC; leaving one never returns to it. Inside each such
   SCC, with memory-cycle nodes removed, the subgraph is acyclic. For each node
   the harness computes the largest number of occurrences of each board on any
   path. Only boards with at least two memory nodes are tracked; this is exact,
   because no other board can repeat. Count ≥ 2 marks a second occurrence and
   ≥ 3 a claimable threefold.
3. **Fifty-move test and L.** Dynamic programming in reverse topological order
   of the SCC condensation:
   - `Wn` = the most White turns on any line (infinite on cycles); a start fails
     the fifty-move test if `Wn(start) > 50`;
   - `L` = the longest mating line;
   - reach flags = the OR of every flag reachable.
4. **Per-rule counts.** Flag propagation per (category, rule).
5. **Witnesses:**
   - a BFS-shortest line from some start to every flagged position;
   - for cycles, the cycle walked twice, showing the third occurrence;
   - for threefold, the path through all three occurrences;
   - for the fifty-move limit, a line to White's 51st move;
   - for the successful cohort, the longest line as PGN with the rule on every
     White move.

## 5. Exact commands (run from the repository root)

```sh
mkdir -p stage2/results/harness_v4 && python3 stage2/harness_v4/run_measurement.py --interpretation default --out stage2/results/harness_v4/default > stage2/results/harness_v4/default.stdout 2>&1
mkdir -p stage2/results/harness_v4 && python3 stage2/harness_v4/run_measurement.py --interpretation strict-star --out stage2/results/harness_v4/strict-star > stage2/results/harness_v4/strict-star.stdout 2>&1
```

- **Before running,** the runner writes `identity.json`: the command, start
  time, Python version, and SHA-256 of the frozen inputs (`prompt.md`,
  `instructions.md`, `reading.md`, `src/kqk_mechanics.py`, `src/kqk_method.py`,
  `src/play.py`) and of the harness files. It refuses to overwrite an existing
  output directory.
- **Outputs:**
  - `run.log` (timestamped progress) and the `.stdout` capture;
  - `summary.json` (machine-readable indicators);
  - `per_start.csv`;
  - `findings/*.jsonl` (every flagged position with FEN, memory, rule, moves,
    notes and a witness line; memory-cycle and repetition listings are capped
    at 2000 entries, with counts complete in `summary.json`);
  - `witnesses.md` (rule quotations from `instructions.md`);
  - `longest_line.pgn`;
  - `status.json` (end time, exit status, traceback on failure).
- **Afterwards:** `measurement.md` is written from these files, with the
  indicator table required by the specification. Nothing is regenerated: if a
  log is missing, the report will say so.

**Expected cost (estimate, not measured on the full domain).**
- Control graphs expand about 11,000–15,000 nodes per second.
- The full graph size is unknown before the run; a few million nodes means
  minutes to tens of minutes per interpretation.
- Memory is dominated by the state dictionary and edge arrays; the machine has
  16 GB.
- If a run fails (memory, time), the failure and partial logs are kept, and
  any revised harness is a new version.

## 6. Controls already run (they test the harness, not the method)

- `harness_v4/controls.py` → `controls_result.txt`: 71 checks passed.
  - **Toy games** through both the engine and an independent naive
    line-by-line oracle:
    - success with ties;
    - a failing White choice;
    - a failing Black reply (gap);
    - queen loss;
    - memory cycles (with and without an exit);
    - second vs third occurrence, on White's turn and on Black's turn, across
      distinct memories;
    - the same placement with the other side to move (not a repetition);
    - fifty-move limit: 50 moves passes, 51 fails;
    - DEEP RED on mate counted as an audit, not a failure;
    - a (*) audit;
    - one subtree shared by a failing and a succeeding start.
  - **Witness extraction.**
  - **Start count** derived three ways.
  - **Frozen games.** The five frozen games' lines are found edge by edge in the
    graph, with identical candidate sets.
  - **Naive oracle vs engine** on six small real starts, both interpretations.
  - **Hand-set memory cases** from positions.md are surfaced: DEEP RED, queen
    lost, gaps, (*) and exit state.
  - **The runner itself,** checked for its category labels.
- `controls_extra.py`: naive vs engine on hand-set memories. 5 passed; the
  memory-cycle case was skipped (naive budget).
- `controls_replay.py`: engine witnesses replayed with one persistent frozen
  `Method`. The real memory cycle reaches a third occurrence, and the longest
  lines mate after exactly L White moves.

## 7. Limits and untested points (to be restated with the results)

- **Repetition** is checked on the actual board identity (placement + side to
  move). No castling or en passant can arise in KQK, so this equals the FIDE
  position identity. Claims are treated as possible draws. The 75-move and
  fivefold automatic draws are implied by the fifty-move and threefold failures
  and are not counted separately.
- **Witness lines** start from whichever start reached the position first in
  breadth-first order. An affected-start count is the number of starts from
  which some permitted line reaches the position.
- **Graph-level checks.** "Exit state" and "stated mate" audits use the frozen
  selector's own notes. The rule-to-quotation map is extracted mechanically
  from `instructions.md`.
- **Not tested here:** human usability; any author result; any interpretation
  other than default and strict-star. The competing readings R-13 (K1 already
  at knight distance) and the "same corner" lookup are not implemented as
  separate runs. They remain recorded as unresolved in reading.md, and are
  counted where they occur: the K1 informational flag, and gaps at K1, F3 and
  M1.
