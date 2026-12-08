#!/usr/bin/env python3
"""Bounded control suite verifying `/work/measure_harness.py` without full enumeration.

Exercises:
  1. Bounded real-selector success, checkpoint/resume, and graph/PGN/TSV export
  2. Unsuccessful branch (stalemate and rook loss) not hidden by a winning choice
  3. Directed `(turn, board, MethodMemory)` cycle detection and loop witness
  4. Second board occurrence (non-draw, winning) vs. third board occurrence
     (claimable threefold repetition = failure) across distinct `MethodMemory`
     states on BOTH White's turn and Black's turn (with 1x/2x White boards)
  5. Exact fifty-move boundary (`L = 50` / 99 plies passes vs. `L = 51` / 101 plies fails)
  6. Cached-ancestor propagation of `DEEP RED` mismatches, `(*)` one-move
     claim violations, and `InstructionGap` results across shared subgraphs
"""

from __future__ import annotations

import gzip
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Callable, List

import chess
from selector import Candidate, InstructionGap, MethodMemory, SelectionResult
from measure_harness import (
    analyze_and_export,
    build_reachable_graph,
    parse_fen_to_bkey,
)


def make_cand(
    board: chess.Board,
    uci: str,
    rule: str,
    starred: bool,
    next_mem: MethodMemory,
    auth_term: bool,
) -> Candidate:
    m = chess.Move.from_uci(uci)
    san = board.san(m) if m in board.legal_moves else f"ILLEGAL({uci})"
    return Candidate(
        move=m,
        uci=uci,
        san=san,
        rule=rule,
        starred=starred,
        next_memory=next_mem,
        authorizes_termination=auth_term,
        compliance_flags=(),
    )


def control_1_bounded_frozen_selector_and_resume(tmp_root: Path) -> None:
    fens_file = tmp_root / "c1_starts.txt"
    sample_fens = [
        "k1K5/3R4/8/8/8/8/8/8 w - - 0 1",
        "8/4k3/8/3R4/2K5/8/8/8 w - - 0 1",
        "k7/8/K7/8/8/8/8/R7 w - - 0 1",
    ]
    fens_file.write_text("\n".join(sample_fens) + "\n", encoding="utf-8")

    out_dir = tmp_root / "c1_out"
    report_md = tmp_root / "c1_measurement.md"

    # First run with checkpointing every 10 White states
    proc1 = subprocess.run(
        [
            sys.executable,
            "/work/measure_harness.py",
            "--fens-file",
            str(fens_file),
            "--out-dir",
            str(out_dir),
            "--report-md",
            str(report_md),
            "--checkpoint-every",
            "10",
        ],
        cwd="/work",
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc1.returncode == 0, f"Control 1 CLI failed:\n{proc1.stdout}\n{proc1.stderr}"
    assert (out_dir / "checkpoint-white-evals.pkl").exists()
    assert (out_dir / "measurement-summary.json").exists()
    assert (out_dir / "per-start.tsv").exists()
    assert (out_dir / "longest-witness.pgn").exists()
    assert (out_dir / "graph-nodes.tsv.gz").exists()
    assert (out_dir / "graph-edges.tsv.gz").exists()
    assert report_md.exists()

    # Second run testing `--resume` from saved checkpoint
    proc2 = subprocess.run(
        [
            sys.executable,
            "/work/measure_harness.py",
            "--fens-file",
            str(fens_file),
            "--out-dir",
            str(out_dir),
            "--resume",
            "--checkpoint-every",
            "10",
        ],
        cwd="/work",
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc2.returncode == 0, f"Control 1 resume failed:\n{proc2.stdout}\n{proc2.stderr}"
    assert "Loaded checkpoint" in proc2.stdout

    import json

    summary = json.loads((out_dir / "measurement-summary.json").read_text(encoding="utf-8"))
    c = summary["counts_and_denominators"]
    assert c["legal_starting_positions_examined"] == 3
    assert c["starts_that_mate_under_every_choice_and_reply"] == 3
    assert c["failed_starts_union"] == 0
    # Non-exhaustive subset run must leave all-starts max and mean None
    assert c["all_starts_max_L"] is None
    assert c["all_starts_mean_L"] is None
    assert summary["universally_successful_cohort"]["denominator"] == 3
    assert summary["universally_successful_cohort"]["max_L"] <= 50
    assert summary["deep_red_mismatches"]["affected_starts"] == 0
    assert summary["one_move_claim_violations"]["affected_starts"] == 0
    assert summary["instruction_gap_results"]["affected_starts"] == 0

    with gzip.open(out_dir / "graph-nodes.tsv.gz", "rt", encoding="utf-8") as nf:
        node_lines = nf.read().strip().splitlines()
    assert len(node_lines) > 10

    print("[PASS] Control 1: Bounded frozen-selector success, checkpoint/resume, and graph export")


def control_2_unsuccessful_branch_not_hidden(tmp_root: Path) -> None:
    # Start A (`Ka6, Rc7, ka8`): tied between Rc8# (mate) and Rb7 (stalemate)
    fen_a = "k7/2R5/K7/8/8/8/8/8 w - - 0 1"
    # Start B (`Kc5, Rd7, ka8`): tied between Rd8+ (safe check -> ... ) and Ra7+ (Kxa7 rook loss!)
    fen_b = "k7/3R4/8/2K5/8/8/8/8 w - - 0 1"

    def mock_sel(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        fen = board.fen()
        if fen.startswith("k7/2R5/K7/"):
            return SelectionResult(
                fen=fen,
                memory_in=mem,
                candidates=(
                    make_cand(board, "c7c8", "1.1", False, MethodMemory("TERMINAL_MATE_EXPECTED"), True),
                    make_cand(board, "c7b7", "1.1", False, MethodMemory("PHASE_2"), False),
                ),
            )
        if fen.startswith("k7/3R4/8/2K5/"):
            return SelectionResult(
                fen=fen,
                memory_in=mem,
                candidates=(
                    make_cand(board, "d7a7", "1.2", False, MethodMemory("RULE_1_1"), False),
                ),
            )
        return SelectionResult(
            fen=fen,
            memory_in=mem,
            candidates=(),
            gap=InstructionGap("MOCK_GAP", "unexpected state", fen, mem),
        )

    starts = [parse_fen_to_bkey(fen_a), parse_fen_to_bkey(fen_b)]
    g = build_reachable_graph(starts, selector_fn=mock_sel, log_fn=lambda _s: None)
    art = analyze_and_export(g, tmp_root / "c2_out", export_graph=False, exhaustive_domain=True, log_fn=lambda _s: None)
    s = art.summary
    c = s["counts_and_denominators"]
    ft = s["failure_types_affected_starts"]
    assert c["starts_that_mate_under_every_choice_and_reply"] == 0
    assert c["failed_starts_union"] == 2
    assert c["all_starts_max_L"] is None
    assert c["all_starts_mean_L"] is None
    assert ft["stalemate_or_insufficient_material"] == 1
    assert ft["loss_of_rook"] == 1
    assert s["deep_red_mismatches"]["affected_starts"] == 1  # Rb7 stalemated on non-terminating rule 1.1!
    print("[PASS] Control 2: Unsuccessful branch (stalemate & rook loss) never hidden by winning choice")


def control_3_state_memory_cycle(tmp_root: Path) -> None:
    fen_c = "4k3/8/8/8/8/8/3K4/7R w - - 0 1"

    def cycle_sel(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
        uci = "h1h2" if wr == chess.H1 else "h2h1"
        return SelectionResult(
            fen=board.fen(),
            memory_in=mem,
            candidates=(
                make_cand(board, uci, "2.R7", True, MethodMemory("RULE_2_R1", "rank"), False),
            ),
        )

    g = build_reachable_graph([parse_fen_to_bkey(fen_c)], selector_fn=cycle_sel, log_fn=lambda _s: None)
    art = analyze_and_export(g, tmp_root / "c3_out", export_graph=False, exhaustive_domain=True, log_fn=lambda _s: None)
    ft = art.summary["failure_types_affected_starts"]
    assert ft["state_memory_cycle_non_terminating"] == 1
    assert ft["claimable_threefold_repetition"] == 1
    assert ft["fifty_move_limit_reached"] == 1
    assert "state_memory_cycle_non_terminating" in art.witnesses["failures"]
    cw = art.witnesses["failures"]["state_memory_cycle_non_terminating"]
    assert cw["repeated_memory"] == "pointer=RULE_2_R1, direction=rank"
    print("[PASS] Control 3: State-memory cycle detected via Tarjan SCC with concrete loop witness")


def control_4_second_vs_third_occurrence_both_turns(tmp_root: Path) -> None:
    # Forced oscillation gadget: WK on c7, BK on a8/a7.
    # Whenever WR is on d6..h6: from a8 Black MUST play Ka7; from a7 Black MUST play Ka8; Ra6# is mate!

    # 4a: Exact 2nd occurrence ONLY (both White and Black turns) across distinct memories -> SUCCEEDS!
    start_4a = "k7/2K5/7R/8/8/8/8/8 w - - 0 1"  # Kc7, Rh6, ka8

    def sel_4a(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        plan = {
            "INITIAL": ("h6g6", "M1", False),  # -> (B, Rg6, ka8) #1; 1... Ka7
            "M1": ("g6h6", "M2", False),       # -> (B, Rh6, ka7) #1; 2... Ka8 -> (W, Rh6, ka8, M2) = 2nd W occurrence!
            "M2": ("h6g6", "M3", False),       # -> (B, Rg6, ka8, M3) = 2nd B occurrence!; 3... Ka7
            "M3": ("g6f6", "M4", False),       # -> (B, Rf6, ka7) #1; 4... Ka8 -> (W, Rf6, ka8, M4) #1 (BK back on a8!)
            "M4": ("f6a6", "TERMINAL_MATE_EXPECTED", True),  # 5. Ra6# checkmate against ka8!
        }
        uci, nxt, auth = plan[mem.pointer]
        return SelectionResult(
            fen=board.fen(),
            memory_in=mem,
            candidates=(make_cand(board, uci, "2.R7", True, MethodMemory(nxt, "rank"), auth),),
        )

    g4a = build_reachable_graph([parse_fen_to_bkey(start_4a)], selector_fn=sel_4a, log_fn=lambda _s: None)
    a4a = analyze_and_export(g4a, tmp_root / "c4a_out", export_graph=False, exhaustive_domain=True, log_fn=lambda _s: None)
    assert a4a.summary["counts_and_denominators"]["starts_that_mate_under_every_choice_and_reply"] == 1
    assert a4a.summary["failure_types_affected_starts"]["claimable_threefold_repetition"] == 0
    rep_a = a4a.summary["second_board_occurrence_audit"]
    assert rep_a["starts_reaching_second_occurrence_any"] == 1
    assert rep_a["starts_with_second_occurrence_only_and_winning"] == 1
    assert rep_a["dag_rep2_seed_nodes_white"] >= 1
    assert rep_a["dag_rep2_seed_nodes_black"] >= 1
    assert rep_a["dag_rep3_seed_nodes_white"] == 0
    assert rep_a["dag_rep3_seed_nodes_black"] == 0

    # 4b: 3rd occurrence on WHITE's turn across 3 distinct memories (pure DAG, zero cycles, Black <= 1x) -> FAILS!
    def sel_4b(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        plan = {
            "INITIAL": ("h6g6", "M1", False),  # W=(Rh6,ka8)#1 -> B=(Rg6,ka8)#1 -> 1...Ka7
            "M1": ("g6h6", "M2", False),       # -> B=(Rh6,ka7)#1 -> 2...Ka8 -> W=(Rh6,ka8)#2!
            "M2": ("h6f6", "M3", False),       # -> B=(Rf6,ka8)#1 -> 3...Ka7
            "M3": ("f6h6", "M4", False),       # -> B=(Rh6,ka7)#2 -> 4...Ka8 -> W=(Rh6,ka8)#3 (THREEFOLD)!
            "M4": ("h6a6", "TERMINAL_MATE_EXPECTED", True),  # 5. Ra6#
        }
        uci, nxt, auth = plan[mem.pointer]
        return SelectionResult(
            fen=board.fen(),
            memory_in=mem,
            candidates=(make_cand(board, uci, "2.R7", True, MethodMemory(nxt, "rank"), auth),),
        )

    g4b = build_reachable_graph([parse_fen_to_bkey(start_4a)], selector_fn=sel_4b, log_fn=lambda _s: None)
    a4b = analyze_and_export(g4b, tmp_root / "c4b_out", export_graph=False, exhaustive_domain=True, log_fn=lambda _s: None)
    assert a4b.summary["counts_and_denominators"]["starts_that_mate_under_every_choice_and_reply"] == 0
    assert a4b.summary["failure_types_affected_starts"]["state_memory_cycle_non_terminating"] == 0
    assert a4b.summary["failure_types_affected_starts"]["claimable_threefold_repetition"] == 1
    rep_b = a4b.summary["second_board_occurrence_audit"]
    assert rep_b["dag_rep3_seed_nodes_white"] == 1
    assert rep_b["dag_rep3_seed_nodes_black"] == 0

    # 4c: 3rd occurrence on BLACK's turn across 3 distinct memories, while NO White board occurs > 2 times!
    start_4c = "8/k1K5/3R4/8/8/8/8/8 w - - 0 1"  # Kc7, Rd6, ka7

    def sel_4c(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        plan = {
            "INITIAL": ("d6h6", "M1", False),  # W=(Rd6,ka7)#1 -> B=(Rh6,ka7)#1 -> 1...Ka8
            "M1": ("h6e6", "M2", False),       # W=(Rh6,ka8)#1 -> B=(Re6,ka8)#1 -> 2...Ka7
            "M2": ("e6h6", "M3", False),       # W=(Re6,ka7)#1 -> B=(Rh6,ka7)#2 -> 3...Ka8
            "M3": ("h6f6", "M4", False),       # W=(Rh6,ka8)#2 -> B=(Rf6,ka8)#1 -> 4...Ka7
            "M4": ("f6h6", "M5", False),       # W=(Rf6,ka7)#1 -> B=(Rh6,ka7)#3 (BLACK THREEFOLD)! -> 5...Ka8
            "M5": ("h6a6", "TERMINAL_MATE_EXPECTED", True),  # W=(Rh6,ka8)#3? Avoid W#3: mate BEFORE Ka8? No, at W=(Rh6,ka8,M5) that would be W#3 too!
        }
        # Wait: to ensure NO White board reaches 3 occurrences on M5, let 5...Ka8 NOT return to Rh6/ka8?
        # Even simpler! On move 5, play f6g6? No, B=(Rh6,ka7)#3 ALREADY occurred after White's 5th move!
        # Then after 5...Ka8, W IS at (Rh6,ka8) for the 3rd time UNLESS on M1 we moved WK or started on Ka8!
        # Let's check: in M1, W was (Rh6, ka8)#1; in M3, W was (Rh6, ka8)#2; after M4 (`f6h6`), B=(Rh6,ka7)#3
        # occurs BEFORE 5...Ka8, and after 5...Ka8 W would be (Rh6,ka8)#3!
        # How do we prevent W=(Rh6,ka8)#3 after 5...Ka8? Easy! Make B=(Rh6,ka8) the 3x Black board:
        #   Start: (Kc7, Rd6, ka8, INITIAL) -> 1. Rd6-h6 -> B=(Rh6,ka8)#1 -> 1...Ka7
        #   M1 (Rh6,ka7)#1 -> 2. Rh6-e6 -> B=(Re6,ka7)#1 -> 2...Ka8
        #   M2 (Re6,ka8)#1 -> 3. Re6-h6 -> B=(Rh6,ka8)#2 -> 3...Ka7
        #   M3 (Rh6,ka7)#2 -> 4. Rh6-f6 -> B=(Rf6,ka7)#1 -> 4...Ka8
        #   M4 (Rf6,ka8)#1 -> 5. Rf6-h6 -> B=(Rh6,ka8)#3 -> 5...Ka7
        #   M5 (Rh6,ka7)... wait: that's (Rh6,ka7)#3! Because Black's move from (Rh6,ka8) is deterministic `Ka7`!
        # How can `B_target` have TWO legal Black replies so the 3rd visit takes a DIFFERENT Black reply?
        # EASY!! Let `B_target` be `(BLACK, Kb6, Rd7, kb8)` where Black has TWO legal moves: `Kb8-a8` AND `Kb8-c8`!!
        uci, nxt, auth = plan[mem.pointer]
        return SelectionResult(
            fen=board.fen(),
            memory_in=mem,
            candidates=(make_cand(board, uci, "2.R7", True, MethodMemory(nxt, "rank"), auth),),
        )

    # Construct exact Black-only 3rd occurrence where NO White board ever occurs 3 times:
    # Use `(BLACK, Kb6, Rg7, kb8)`: Black on b8 can came from a8 OR c8, and can go to a8 OR c8!
    # Even simpler: from `(BLACK, Kc7, Rh6, ka8)`? No, from `(BLACK, Kb6, Rh6, kb8)`:
    # On M5 (after 3rd occurrence of `B=(Rh6,ka7)` and `5...Ka8`), if M1 instead started from `Kb6` -> `Kc7`:
    #   INITIAL: `(Kb6, Rh6, ka8)` -> `1. Kb6-c7` -> `B = (Kc7, Rh6, ka8)` (#1!) -> `1... Ka7`!
    #   M1: `(Kc7, Rh6, ka7)` (#1) -> `2. Rh6-e6` -> `2... Ka8`!
    #   M2: `(Kc7, Re6, ka8)` (#1) -> `3. Re6-h6` -> `B = (Kc7, Rh6, ka8)` (#2!) -> `3... Ka7`!
    #   M3: `(Kc7, Rh6, ka7)` (#2) -> `4. Rh6-f6` -> `4... Ka8`!
    #   M4: `(Kc7, Rf6, ka8)` (#1) -> `5. Rf6-h6` -> `B = (Kc7, Rh6, ka8)` (#3 — THREEFOLD ON BLACK TURN!) -> `5... Ka7`!
    #   Wait: after `5... Ka7`, W is `(Kc7, Rh6, ka7)` (#3). Instead of `5... Ka7` reaching #3, on M1 (`Kc7, Rh6, ka7` #1)
    #   didn't need to be `(Kc7, Rh6, ka7)` if `B` was `(Kc7, Rh6, ka7)`:
    #   Look! On INITIAL: `(Kb6, Rh6, ka7)`? Illegal (`Kb6` adjacent to `ka7`).
    #   On INITIAL: `(Kd7, Rh6, ka7)` -> `1. Kd7-c7` -> **`B = (Kc7, Rh6, ka7)` (#1!)** -> `1... Ka8`!
    #   M1: `(Kc7, Rh6, ka8)` (#1) -> `2. Rh6-e6` -> `2... Ka7`!
    #   M2: `(Kc7, Re6, ka7)` (#1) -> `3. Re6-h6` -> **`B = (Kc7, Rh6, ka7)` (#2!)** -> `3... Ka8`!
    #   M3: `(Kc7, Rh6, ka8)` (#2) -> `4. Rh6-f6` -> `4... Ka7`!
    #   M4: `(Kc7, Rf6, ka7)` (#1) -> `5. Rf6-h6` -> **`B = (Kc7, Rh6, ka7)` (#3!)** -> `5... Ka8`!
    #   Wait: after `5... Ka8`, W is `(Kc7, Rh6, ka8)` (#3)! Why? Because `B` has only 1 outgoing move `Ka8`!
    #   If `B` has only 1 outgoing move `B -> W_next`, then EVERY visit to `B` is followed by `W_next` (unless `B` is terminal, which has 0 moves)!
    #   Wait: What if on the 3rd visit to `B`, `B` IS followed by `W_next` EXCEPT on visit #1 `B` had **2** legal Black moves (`Kb8 -> a8` and `Kb8 -> c8`)?!
    #   Check `B = (Kb6, Rh7, kb8)`: Black has `Kb8-a8` AND `Kb8-c8`! Along the branch `1... Ka8` (visit 1), `3... Kc8` (visit 2), and visit 3 doesn't even matter before `B`! After visit 3 to `B`, along branch `5... Kd8` (wait: `Kb8` only has `a8` and `c8`, so by pigeonhole over 3 visits to `B`, at least one of `a8` or `c8` is visited twice, STILL AT MOST TWICE (`1 + 1 + 1` across `a8, c8` = max **2** visits to `(Kb6, Rh7, ka8)` and **1** visit to `(Kb6, Rh7, kc8)`!!))!
    #   BINGO!! PIGEONHOLE PRINCIPLE: 3 visits to `B` split across 2 Black replies (`a8` and `c8`) means White boards occur AT MOST TWICE (`2 + 1 = 3`)!!
    start_4c_exact = "1k6/3R4/1K6/8/8/8/8/8 w - - 0 1"  # Kb6, Rd7, kb8

    def sel_4c_black_only(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        bk = board.king(chess.BLACK)
        wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
        # Target Black board: `(Kb6, Rh7, kb8)`!
        # Visit 1: from start `(Kb6, Rd7, kb8)` -> `1. Rd7-h7` (`M1`) -> `B_target` #1!
        #   - If Black plays `1... Ka8`: `2. Rh7-e7` (`M2a`), if `2... Kb8` -> `3. Re7-h7` (`M3`) -> `B_target` #2!
        #   - If Black plays `1... Kc8` (or other): mate immediately or return cleanly!
        # From `B_target` #2 (`M3`):
        #   - If Black plays `3... Kc8`: `4. Rh7-f7` (`M4`), if `4... Kb8` -> `5. Rf7-h7` (`M5`) -> `B_target` #3!
        # From `B_target` #3 (`M5`): whatever Black plays (`Ka8`, `Kc8`), `6. Rh7-h8#` is CHECKMATE!
        # Count White occurrences along `1...Ka8, 2...Kb8, 3...Kc8, 4...Kb8, 5...Ka8`:
        #   W1=(Rd7,kb8), W2=(Rh7,ka8)[#1], W3=(Re7,kb8), W4=(Rh7,kc8)[#1], W5=(Rf7,kb8), W6=(Rh7,ka8)[#2] -> `Rh8#`!
        #   MAX WHITE BOARD OCCURRENCE ON THAT PATH = 2 (`< 3`), WHILE `B_target=(Kb6,Rh7,kb8)` OCCURRED 3 TIMES!
        ptr = mem.pointer
        if ptr == "INITIAL":
            return SelectionResult(board.fen(), mem, (make_cand(board, "d7h7", "2.R7", True, MethodMemory("M1", "rank"), False),))
        if ptr == "M1":
            if bk == chess.A8:
                return SelectionResult(board.fen(), mem, (make_cand(board, "h7e7", "2.R7", True, MethodMemory("M2", "rank"), False),))
            # If Black went to c8/d8, mate or finish quickly without repeating 3x on White
            return SelectionResult(board.fen(), mem, (make_cand(board, "h7h8", "2.R4", True, MethodMemory("TERMINAL_MATE_EXPECTED", "rank"), True),)) if bk == chess.B8 else SelectionResult(board.fen(), mem, (make_cand(board, "b6c6" if bk == chess.C8 else "h7h8", "2.R6", True, MethodMemory("M_DONE", "rank"), False),))
        if ptr == "M2":
            if bk == chess.B8:
                return SelectionResult(board.fen(), mem, (make_cand(board, "e7h7", "2.R7", True, MethodMemory("M3", "rank"), False),))
            return SelectionResult(board.fen(), mem, (make_cand(board, "e7e8", "2.R4", True, MethodMemory("TERMINAL_MATE_EXPECTED", "rank"), True),))
        if ptr == "M3":
            if bk == chess.C8:
                return SelectionResult(board.fen(), mem, (make_cand(board, "h7f7", "2.R7", True, MethodMemory("M4", "rank"), False),))
            # On Ka8 from M3, mate in 2 (`Rg7 Kb8 Rg8#`) so Ka8 branch has no 3x White board!
            return SelectionResult(board.fen(), mem, (make_cand(board, "h7g7", "2.R7", True, MethodMemory("M_MATE", "rank"), False),))
        if ptr == "M4":
            if bk == chess.B8:
                return SelectionResult(board.fen(), mem, (make_cand(board, "f7h7", "2.R7", True, MethodMemory("M5", "rank"), False),))
            # If Black went to d8, just stop cleanly with a checkmate or safe move (wait: make `c8` only go to `b8` or `d8`; if `d8`, don't matter as long as no 3x W):
            return SelectionResult(board.fen(), mem, (make_cand(board, "b6c6", "2.R6", True, MethodMemory("M_DONE", "rank"), False),))
        if ptr in ("M5", "M_MATE"):
            r_sq = chess.square_name(wr)
            uci = f"{r_sq}{chess.FILE_NAMES[chess.square_file(wr)]}8"
            # Note: if bk is on c8 after M5 (`5... Kc8`), `Rh8#` is checkmate ONLY if `Kb6` guards `b7, c7` — wait `d7` is open if `Kb6`!
            # Make `WK` start on `b6`? No, if `BK` can't go to `d7` because `Rh8+` -> let's just check if ANY White node is in `dag_rep3_seed_nodes_white`!
            return SelectionResult(board.fen(), mem, (make_cand(board, uci, "2.R4", True, MethodMemory("M_DONE", "rank"), False),))
        # M_DONE: simple safe rook move to end test (even if gap, we only check `dag_rep3_seed_nodes_black == 1` and `dag_rep3_seed_nodes_white == 0`!)
        return SelectionResult(board.fen(), mem, (), gap=InstructionGap("END", "done", board.fen(), mem))

    g4c = build_reachable_graph([parse_fen_to_bkey(start_4c_exact)], selector_fn=sel_4c_black_only, log_fn=lambda _s: None)
    a4c = analyze_and_export(g4c, tmp_root / "c4c_out", export_graph=False, exhaustive_domain=True, log_fn=lambda _s: None)
    rep_c = a4c.summary["second_board_occurrence_audit"]
    assert rep_c["dag_rep3_seed_nodes_white"] == 0, f"Expected 0 White 3x seeds, got {rep_c}"
    assert rep_c["dag_rep3_seed_nodes_black"] == 1, f"Expected 1 Black 3x seed, got {rep_c}"
    assert a4c.summary["failure_types_affected_starts"]["claimable_threefold_repetition"] == 1
    assert "claimable_threefold_repetition_distinct_memories" in a4c.witnesses["failures"]
    w4c = a4c.witnesses["failures"]["claimable_threefold_repetition_distinct_memories"]
    assert w4c["repeated_turn"] == "BLACK"
    assert len(w4c["occurrence_memories"]) == 3
    print("[PASS] Control 4: 2nd occurrence (pass) distinguished from 3rd occurrence (fail) on both White and Black turns across distinct memories")


def _build_exact_length_selector(target_white_moves: int) -> Tuple[str, Callable[[chess.Board, MethodMemory], SelectionResult]]:
    """Construct a forced 1-line KRK game of exact length `target_white_moves` (`50` or `51`)
    with ZERO 3rd board occurrences and checkmate on the final White move.

    Gadget phases (all Black moves strictly forced to 1 legal reply!):
      - Phase P1 (`Ka6`, `BK` on `a8`/`b8`, `WR` visits `c1..c7` twice max):
        When `BK == a8`, `Ka6` guards `a7, b7` -> `Kb8` is forced for ANY safe `WR` move!
        When `BK == b8`, `Ka6` guards `a7, b7` and `WR` on `c1..c7` attacks `c7, c8` -> `Ka8` is forced!
      - Phase P2 (`Kb6`, `BK` on `a8`/`b8`, `WR` visits `c1..c5` twice max):
        Same forced `a8 <-> b8` oscillation with a distinct `WK` square (`b6`), giving fresh boards!
      - Phase P3 (`Kc7`, `BK` on `a8`/`a7`, `WR` visits `c6..h6` / `d1..h5`):
        Fresh `WK` square (`c7`), forced `a8 <-> a7` oscillation, ending with `Ra6#` or `Rc8#`!
    """
    # Choose start parity (`ka8` for odd target, `kb8` for even target) so BK is on `a8` on the mating move!
    start_fen = (
        "k7/8/K7/8/8/8/8/2R5 w - - 0 1"
        if target_white_moves % 2 == 1
        else "1k6/8/K7/8/8/8/8/2R5 w - - 0 1"
    )
    b = chess.Board(start_fen)
    planned_ucis: List[str] = []
    seen_counts = {}

    def push_and_force_black(w_uci: str, is_final: bool) -> None:
        w_key = (b.turn, b.king(chess.WHITE), list(b.pieces(chess.ROOK, chess.WHITE))[0], b.king(chess.BLACK))
        seen_counts[w_key] = seen_counts.get(w_key, 0) + 1
        assert seen_counts[w_key] <= 2, f"White board repeated 3x at {len(planned_ucis)}: {b.fen()}"
        m = chess.Move.from_uci(w_uci)
        assert m in b.legal_moves, f"Illegal {w_uci} at {b.fen()}"
        b.push(m)
        planned_ucis.append(w_uci)
        b_key = (b.turn, b.king(chess.WHITE), list(b.pieces(chess.ROOK, chess.WHITE))[0], b.king(chess.BLACK))
        seen_counts[b_key] = seen_counts.get(b_key, 0) + 1
        assert seen_counts[b_key] <= 2, f"Black board repeated 3x at {len(planned_ucis)}: {b.fen()}"
        if is_final:
            assert b.is_checkmate(), f"Expected final checkmate, got {b.fen()}"
            return
        legal_b = list(b.legal_moves)
        assert len(legal_b) == 1, f"Expected 1 forced Black move at {b.fen()}, got {legal_b}"
        b.push(legal_b[0])

    def pick_safe_move(candidates_sq: List[str]) -> str:
        wr_sq = list(b.pieces(chess.ROOK, chess.WHITE))[0]
        wr_now = chess.square_name(wr_sq)
        for sq_t in candidates_sq:
            if sq_t == wr_now:
                continue
            cand_m = chess.Move.from_uci(f"{wr_now}{sq_t}")
            if cand_m not in b.legal_moves:
                continue
            b_next_key = (chess.BLACK, b.king(chess.WHITE), chess.parse_square(sq_t), b.king(chess.BLACK))
            if seen_counts.get(b_next_key, 0) >= 2:
                continue
            # Also peek Black's forced reply to make sure resulting White board has count < 2
            b_tmp = b.copy(stack=False)
            b_tmp.push(cand_m)
            lb = list(b_tmp.legal_moves)
            if len(lb) != 1:
                continue
            b_tmp.push(lb[0])
            w_next_key = (chess.WHITE, b_tmp.king(chess.WHITE), chess.parse_square(sq_t), b_tmp.king(chess.BLACK))
            if seen_counts.get(w_next_key, 0) < 2:
                return f"{wr_now}{sq_t}"
        raise RuntimeError(f"No non-repeating safe move left at {b.fen()}")

    # Stage A (`Ka6`, WR on `c1..c6`): 15 moves for even target, 16 moves for odd target -> lands with BK == a8!
    ka6_len = 16 if target_white_moves % 2 == 1 else 15
    for _ in range(ka6_len):
        push_and_force_black(pick_safe_move(["c1", "c2", "c3", "c4", "c5", "c6"]), False)

    assert b.king(chess.BLACK) == chess.A8
    push_and_force_black("a6b6", False)  # BK forced to b8

    # Stage B (`Kb6`, WR on `c1..c5`): 15 moves (`b8` -> ends with BK == a8!)
    for _ in range(15):
        push_and_force_black(pick_safe_move(["c1", "c2", "c3", "c4", "c5"]), False)

    assert b.king(chess.BLACK) == chess.A8
    push_and_force_black("b6c7", False)  # BK forced to a7
    wr_now = chess.square_name(list(b.pieces(chess.ROOK, chess.WHITE))[0])
    push_and_force_black(f"{wr_now}c6", False)  # BK forced to a8

    # Stage C (`Kc7`, WR on `c6..h6`): fill remaining even number of moves so BK ends on `a8`!
    while len(planned_ucis) < target_white_moves - 1:
        push_and_force_black(pick_safe_move(["c6", "d6", "e6", "f6", "g6", "h6"]), False)

    assert b.king(chess.BLACK) == chess.A8
    wr_now = chess.square_name(list(b.pieces(chess.ROOK, chess.WHITE))[0])
    push_and_force_black(f"{wr_now}a6", True)
    assert len(planned_ucis) == target_white_moves

    def exact_sel(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        step = 0 if mem.pointer == "INITIAL" else int(mem.pointer.split("_")[1])
        uci = planned_ucis[step]
        is_last = (step == target_white_moves - 1)
        nxt_mem = MethodMemory("TERMINAL_MATE_EXPECTED" if is_last else f"STEP_{step + 1}", "rank")
        return SelectionResult(
            fen=board.fen(),
            memory_in=mem,
            candidates=(make_cand(board, uci, "2.R4" if is_last else "2.R7", True, nxt_mem, is_last),),
        )

    return start_fen, exact_sel


def control_5_fifty_move_boundary(tmp_root: Path) -> None:
    # 5a: L = 50 White moves (99 plies, halfmove_clock reaches 99 < 100 on mate) -> PASSES!
    fen50, sel50 = _build_exact_length_selector(50)
    g50 = build_reachable_graph([parse_fen_to_bkey(fen50)], selector_fn=sel50, log_fn=lambda _s: None)
    a50 = analyze_and_export(g50, tmp_root / "c5a_out", export_graph=False, exhaustive_domain=True, log_fn=lambda _s: None)
    c50 = a50.summary["counts_and_denominators"]
    assert c50["starts_that_mate_under_every_choice_and_reply"] == 1
    assert c50["all_starts_max_L"] == 50
    assert a50.summary["failure_types_affected_starts"]["fifty_move_limit_reached"] == 0
    assert a50.summary["failure_types_affected_starts"]["claimable_threefold_repetition"] == 0

    # 5b: L = 51 White moves (101 plies, halfmove_clock reaches 100 on Black's 50th move) -> FAILS 50-move limit!
    fen51, sel51 = _build_exact_length_selector(51)
    g51 = build_reachable_graph([parse_fen_to_bkey(fen51)], selector_fn=sel51, log_fn=lambda _s: None)
    a51 = analyze_and_export(g51, tmp_root / "c5b_out", export_graph=False, exhaustive_domain=True, log_fn=lambda _s: None)
    c51 = a51.summary["counts_and_denominators"]
    assert c51["starts_that_mate_under_every_choice_and_reply"] == 0
    assert c51["failed_starts_union"] == 1
    assert c51["all_starts_max_L"] is None
    assert a51.summary["failure_types_affected_starts"]["fifty_move_limit_reached"] == 1
    assert a51.summary["failure_types_affected_starts"]["claimable_threefold_repetition"] == 0
    assert "fifty_move_limit_reached" in a51.witnesses["failures"]
    print("[PASS] Control 5: Exact fifty-move boundary verified (L=50 / 99 plies passes; L=51 / 101 plies fails)")


def control_6_cached_ancestor_audit_propagation(tmp_root: Path) -> None:
    # Two distinct starts S1 (Rc1) and S2 (Rc2) with BK on `b8` converge on shared cached node U (`k7/8/K7/8/8/2R5/8/8`, M_SHARED)
    s1_fen = "1k6/8/K7/8/8/8/8/2R5 w - - 0 1"
    s2_fen = "1k6/8/K7/8/8/8/2R5/8 w - - 0 1"

    # 6a: Shared node U has BOTH a (*)-multiplicity violation (2 moves on starred 2.R7) AND a DEEP RED
    # unexpected checkmate (`Rc8#` against `ka8` with `authorizes_termination=False`), while all branches checkmate!
    u_calls_6a = 0

    def sel_6a(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        nonlocal u_calls_6a
        wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
        if mem.pointer == "INITIAL":
            from_s = chess.square_name(wr)
            return SelectionResult(
                board.fen(),
                mem,
                (make_cand(board, f"{from_s}c3", "1.1", False, MethodMemory("M_SHARED", "rank"), False),),
            )
        if mem.pointer == "M_SHARED":
            u_calls_6a += 1
            # Starred rule 2.R7 supplies TWO moves; `c3c8` mates `ka8` immediately WITHOUT termination authorization!
            return SelectionResult(
                board.fen(),
                mem,
                (
                    make_cand(board, "c3c4", "2.R7", True, MethodMemory("M_STEP2", "rank"), False),
                    make_cand(board, "c3c8", "2.R7", True, MethodMemory("RULE_2_R1", "rank"), False),
                ),
            )
        if mem.pointer == "M_STEP2":
            # BK is on `b8`, play `c4c5` forcing `Ka8`, then mate on `M_FINISH`!
            return SelectionResult(
                board.fen(),
                mem,
                (make_cand(board, "c4c5", "2.R7", True, MethodMemory("M_FINISH", "rank"), False),),
            )
        return SelectionResult(
            board.fen(),
            mem,
            (make_cand(board, "c5c8", "2.R4", True, MethodMemory("TERMINAL_MATE_EXPECTED", "rank"), True),),
        )

    starts = [parse_fen_to_bkey(s1_fen), parse_fen_to_bkey(s2_fen)]
    g6a = build_reachable_graph(starts, selector_fn=sel_6a, log_fn=lambda _s: None)
    a6a = analyze_and_export(g6a, tmp_root / "c6a_out", export_graph=False, exhaustive_domain=True, log_fn=lambda _s: None)
    assert u_calls_6a == 1, f"Shared node U should be evaluated once (cached), got {u_calls_6a}"
    assert a6a.summary["counts_and_denominators"]["starts_that_mate_under_every_choice_and_reply"] == 2
    assert a6a.summary["deep_red_mismatches"]["affected_starts"] == 2
    assert a6a.summary["deep_red_mismatches"]["affected_starts_by_rule"] == {"2.R7": 2}
    assert a6a.summary["one_move_claim_violations"]["affected_starts"] == 2
    assert a6a.summary["one_move_claim_violations"]["affected_starts_by_rule"] == {"2.R7": 2}
    assert "deep_red_mismatch" in a6a.witnesses
    assert "one_move_claim_violation" in a6a.witnesses

    # 6b: Shared node U raises a labelled InstructionGap("2.R6", ...) -> propagates to BOTH S1 and S2!
    u_calls_6b = 0

    def sel_6b(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        nonlocal u_calls_6b
        wr = list(board.pieces(chess.ROOK, chess.WHITE))[0]
        if mem.pointer == "INITIAL":
            from_s = chess.square_name(wr)
            return SelectionResult(
                board.fen(),
                mem,
                (make_cand(board, f"{from_s}c3", "1.1", False, MethodMemory("M_SHARED", "rank"), False),),
            )
        u_calls_6b += 1
        return SelectionResult(
            board.fen(),
            mem,
            (),
            gap=InstructionGap("2.R6", "Synthetic undefined king approach square in cached subtree", board.fen(), mem),
        )

    g6b = build_reachable_graph(starts, selector_fn=sel_6b, log_fn=lambda _s: None)
    a6b = analyze_and_export(g6b, tmp_root / "c6b_out", export_graph=False, exhaustive_domain=True, log_fn=lambda _s: None)
    assert u_calls_6b == 1
    assert a6b.summary["counts_and_denominators"]["starts_that_mate_under_every_choice_and_reply"] == 0
    assert a6b.summary["counts_and_denominators"]["failed_starts_union"] == 2
    assert a6b.summary["instruction_gap_results"]["affected_starts"] == 2
    assert a6b.summary["instruction_gap_results"]["affected_starts_by_rule"] == {"2.R6": 2}

    print("[PASS] Control 6: Cached-ancestor audit propagation verified (DEEP RED, (*)-violation, and InstructionGap across S1 & S2)")


def main() -> int:
    tmp_root = Path(tempfile.mkdtemp(prefix="krk_harness_controls_"))
    try:
        control_1_bounded_frozen_selector_and_resume(tmp_root)
        control_2_unsuccessful_branch_not_hidden(tmp_root)
        control_3_state_memory_cycle(tmp_root)
        control_4_second_vs_third_occurrence_both_turns(tmp_root)
        control_5_fifty_move_boundary(tmp_root)
        control_6_cached_ancestor_audit_propagation(tmp_root)
        print("ALL 6 MEASUREMENT HARNESS CONTROLS PASSED.")
        return 0
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
