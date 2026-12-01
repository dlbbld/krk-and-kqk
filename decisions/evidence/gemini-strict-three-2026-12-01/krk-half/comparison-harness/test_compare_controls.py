#!/usr/bin/env python3
"""Bounded control suite for `/work/compare_harness.py` (Stage 3).

Tests `compare_harness.py` on small closed synthetic `print_graph` exports and
mutated selectors without scanning the full `/work/author-graph.tsv`.
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Dict, List, Optional, Sequence, Tuple

import chess
from selector import (
    Candidate,
    MethodMemory,
    SelectionResult,
    select_candidates as frozen_select_candidates,
)
from measure_harness import (
    TERM_CHECKMATE,
    TERM_NONE,
    TURN_WHITE,
    board_from_key,
    compute_dag_topo_and_dp,
    decode_move_uci,
    fen_from_key,
    find_cycle_sccs,
    build_reachable_graph,
    build_reverse_csr,
    parse_fen_to_bkey,
    reverse_bfs,
    unpack_board,
)
from compare_harness import (
    compare_implementations,
    load_author_graph_tsv,
)


AUTHOR_RULE_LABELS: Dict[str, str] = {
    "0.1.1": "0.1(1) Prepare rook waiting move",
    "0.1.2": "0.1(2) Rook waiting move",
    "0.1.3": "0.1(3) Rank mate",
    "0.2.1": "0.2(1) Prepare rook waiting move",
    "0.2.2": "0.2(2) Rook waiting move",
    "0.2.3": "0.2(3) File mate",
    "1.1": "1.1 Half cage now",
    "1.2": "1.2 Reach the edge",
    "1.3": "1.3 Go to a corner",
    "1.4": "1.4 Go to another corner",
    "2.R1": "2.R1 Tighten the rank cage",
    "2.R2": "2.R2 Tightening square attacked",
    "2.R3": "2.R3 Evade rook",
    "2.R4": "2.R4 Check in king opposition",
    "2.R5": "2.R5 Check with mate trap",
    "2.R6": "2.R6 King approach",
    "2.R7": "2.R7 Rook waiting move",
    "2.R5.1": "2.R5(1) Rook waiting move",
    "2.R5.2": "2.R5(2) File mate",
    "2.F1": "2.F1 Tighten the file cage",
    "2.F2": "2.F2 Tightening square attacked",
    "2.F3": "2.F3 Evade rook",
    "2.F4": "2.F4 Check in king opposition",
    "2.F5": "2.F5 Check with mate trap",
    "2.F6": "2.F6 King approach",
    "2.F7": "2.F7 Rook waiting move",
    "2.F5.1": "2.F5(1) Rook waiting move",
    "2.F5.2": "2.F5(2) Rank mate",
}


def mock_author_memory_debug(mem: MethodMemory) -> str:
    """Format a Rust-style `Half(Play { ... })` string distinct in layout from `MethodMemory`."""
    axis_s = "None" if mem.direction is None else f"Some({mem.direction.capitalize()})"
    phase_map = {
        "INITIAL": "Start",
        "MANOEUVRE_0_1_2": "TrapWait",
        "MANOEUVRE_0_1_3": "TrapMate",
        "MANOEUVRE_0_2_2": "TrapWait",
        "MANOEUVRE_0_2_3": "TrapMate",
        "RULE_1_1": "Build",
        "PHASE_2": "Reduce",
        "RULE_2_R1": "Reduce",
        "RULE_2_F1": "Reduce",
        "POST_2_R5": "PushReply",
        "POST_2_F5": "PushReply",
        "MANOEUVRE_2_R5_2": "PushFinish",
        "MANOEUVRE_2_F5_2": "PushFinish",
    }
    ph = phase_map.get(mem.pointer, mem.pointer)
    return f"Half(Play {{ axis: {axis_s}, optimized: false, phase: {ph} }})"


def write_synthetic_author_tsv(start_fens: Sequence[str], out_tsv: Path) -> None:
    """Build a small closed `print_graph`-format TSV from `frozen_select_candidates`."""
    start_bkeys = [parse_fen_to_bkey(fn) for fn in start_fens]
    g = build_reachable_graph(start_bkeys, selector_fn=frozen_select_candidates, log_fn=lambda _s: None)
    rev = build_reverse_csr(g)
    cyc, _ = find_cycle_sccs(g)
    can_cyc, _ = reverse_bfs(len(g.node_bkey), rev, cyc)
    _, _, max_plies, _ = compute_dag_topo_and_dp(g, can_cyc)

    # Map White nodes in `g` to sequential author node IDs `0 .. W-1`
    white_g_nids = [
        u for u in range(len(g.node_bkey))
        if unpack_board(g.node_bkey[u])[0] == TURN_WHITE and u != g.rook_lost_node_id
    ]
    g_to_a = {u: idx for idx, u in enumerate(white_g_nids)}
    root_set = set(g.start_node_ids)

    lines = [
        "source\tsynthetic_control_build",
        "method\tKRK half-board",
    ]
    for u in white_g_nids:
        a_idx = g_to_a[u]
        is_root = 1 if u in root_set else 0
        L_val = (max_plies[u] + 1) // 2
        fen_s = fen_from_key(g.node_bkey[u])
        mem_s = mock_author_memory_debug(g.memories[g.node_mem_id[u]])
        lines.append(f"node\t{a_idx}\t{is_root}\t0\t{L_val}\t{fen_s}\t{mem_s}")

        for c_idx, e_w in enumerate(range(g.out_offsets[u], g.out_offsets[u + 1])):
            b_nid = g.edge_dst[e_w]
            w_uci = decode_move_uci(g.edge_move[e_w])
            r_code = g.rules[g.edge_rule_id[e_w]]
            r_lbl = AUTHOR_RULE_LABELS.get(r_code, r_code)
            if g.node_term[b_nid] == TERM_CHECKMATE:
                lines.append(f"edge\t{a_idx}\t{c_idx}\t{w_uci}\t-\t-\t{r_lbl}")
            else:
                for e_b in range(g.out_offsets[b_nid], g.out_offsets[b_nid + 1]):
                    b_uci = decode_move_uci(g.edge_move[e_b])
                    dst_w = g.edge_dst[e_b]
                    if dst_w == g.rook_lost_node_id:
                        lines.append(f"edge\t{a_idx}\t{c_idx}\t{w_uci}\t{b_uci}\t-\t{r_lbl}")
                    else:
                        lines.append(f"edge\t{a_idx}\t{c_idx}\t{w_uci}\t{b_uci}\t{g_to_a[dst_w]}\t{r_lbl}")

    out_tsv.write_text("\n".join(lines) + "\n", encoding="utf-8")


def control_c1_equivalence_and_cli_modes(tmp_root: Path) -> None:
    starts = [
        "k1K5/3R4/8/8/8/8/8/8 w - - 0 1",
        "8/8/8/8/1k6/4R3/2K5/8 w - - 0 1",
        "3k4/7R/3K4/8/8/8/8/8 w - - 0 1",
    ]
    mini_tsv = tmp_root / "c1_author.tsv"
    write_synthetic_author_tsv(starts, mini_tsv)

    # Full emission via CLI (`--all-starts` against a mini graph would compare 175k starts;
    # test both `--fens-file` CLI and `exhaustive_domain=True` API!)
    fens_file = tmp_root / "c1_fens.txt"
    fens_file.write_text("\n".join(starts) + "\n", encoding="utf-8")

    out_all = tmp_root / "c1_out_all"
    p1 = subprocess.run(
        [
            sys.executable,
            "/work/compare_harness.py",
            "--author-graph",
            str(mini_tsv),
            "--fens-file",
            str(fens_file),
            "--out-dir",
            str(out_all),
        ],
        cwd="/work",
        capture_output=True,
        text=True,
        check=False,
    )
    assert p1.returncode == 0, f"C1 CLI all failed:\n{p1.stdout}\n{p1.stderr}"
    s_all = json.loads((out_all / "comparison-summary.json").read_text(encoding="utf-8"))
    all_lines = (out_all / "comparison-states.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(all_lines) == s_all["paired_states"]["total_paired_states"]
    assert s_all["paired_states"]["paired_states_locally_mismatched"] == 0
    assert s_all["paired_states"]["paired_states_future_behaviour_mismatched"] == 0
    # Subset run (`--fens-file`) must NOT claim `complete_equivalence_established == True`!
    assert s_all["equivalence_verdict"]["complete_equivalence_established"] is False

    # Also test `--mismatches-only` CLI flag
    out_mis = tmp_root / "c1_out_mis"
    p2 = subprocess.run(
        [
            sys.executable,
            "/work/compare_harness.py",
            "--author-graph",
            str(mini_tsv),
            "--fens-file",
            str(fens_file),
            "--out-dir",
            str(out_mis),
            "--mismatches-only",
        ],
        cwd="/work",
        capture_output=True,
        text=True,
        check=False,
    )
    assert p2.returncode == 0
    s_mis = json.loads((out_mis / "comparison-summary.json").read_text(encoding="utf-8"))
    assert s_mis["states_jsonl_output"]["mode"] == "mismatches_only"
    assert s_mis["states_jsonl_output"]["records_written"] == 0
    assert "--author-graph" in s_mis["states_jsonl_output"]["regenerate_all_records_command"]

    # API test with `exhaustive_domain=True` on matching root domain -> `complete_equivalence_established == True`
    ag = load_author_graph_tsv(mini_tsv, log_fn=lambda _s: None)
    s_ex = compare_implementations(
        ag=ag,
        ind_start_bkeys=[parse_fen_to_bkey(fn) for fn in starts],
        out_dir=tmp_root / "c1_out_ex",
        exhaustive_domain=True,
        log_fn=lambda _s: None,
    )
    assert s_ex["equivalence_verdict"]["complete_equivalence_established"] is True
    assert s_ex["white_candidate_comparisons"]["raw_rule_label_format_only_differences"] > 0
    assert s_ex["white_candidate_comparisons"]["white_candidate_sets_canonical_rule_mismatched"] == 0
    print("[PASS] Control C1: Paired-state equivalence, subset guard, and full/mismatches-only JSONL modes verified")


def control_c2_white_move_mismatch(tmp_root: Path) -> None:
    starts = ["k1K5/3R4/8/8/8/8/8/8 w - - 0 1"]
    mini_tsv = tmp_root / "c2_author.tsv"
    write_synthetic_author_tsv(starts, mini_tsv)
    ag = load_author_graph_tsv(mini_tsv, log_fn=lambda _s: None)

    def bad_move_sel(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        res = frozen_select_candidates(board, mem)
        if mem.pointer == "INITIAL":
            extra = Candidate(
                move=chess.Move.from_uci("d7d5"),
                uci="d7d5",
                san="Rd5",
                rule="0.2.1",
                starred=True,
                next_memory=MethodMemory("MANOEUVRE_0_2_2"),
                authorizes_termination=False,
            )
            return SelectionResult(board.fen(), mem, res.candidates + (extra,))
        return res

    s = compare_implementations(
        ag=ag,
        ind_start_bkeys=[parse_fen_to_bkey(starts[0])],
        out_dir=tmp_root / "c2_out",
        selector_fn=bad_move_sel,
        exhaustive_domain=True,
        log_fn=lambda _s: None,
    )
    assert s["white_candidate_comparisons"]["white_candidate_sets_move_mismatched"] == 1
    assert s["equivalence_verdict"]["complete_equivalence_established"] is False
    print("[PASS] Control C2: White candidate move mismatch detected")


def control_c3_rule_code_mismatch(tmp_root: Path) -> None:
    starts = ["k1K5/3R4/8/8/8/8/8/8 w - - 0 1"]
    mini_tsv = tmp_root / "c3_author.tsv"
    write_synthetic_author_tsv(starts, mini_tsv)
    ag = load_author_graph_tsv(mini_tsv, log_fn=lambda _s: None)

    def bad_rule_sel(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        res = frozen_select_candidates(board, mem)
        if mem.pointer == "INITIAL":
            c = res.candidates[0]
            wrong_r = Candidate(
                move=c.move,
                uci=c.uci,
                san=c.san,
                rule="1.2",  # Wrong rule code, same move and same next_memory!
                starred=False,
                next_memory=c.next_memory,
                authorizes_termination=c.authorizes_termination,
            )
            return SelectionResult(board.fen(), mem, (wrong_r,))
        return res

    s = compare_implementations(
        ag=ag,
        ind_start_bkeys=[parse_fen_to_bkey(starts[0])],
        out_dir=tmp_root / "c3_out",
        selector_fn=bad_rule_sel,
        exhaustive_domain=True,
        log_fn=lambda _s: None,
    )
    assert s["white_candidate_comparisons"]["white_candidate_sets_move_mismatched"] == 0
    assert s["white_candidate_comparisons"]["white_candidate_sets_canonical_rule_mismatched"] == 1
    assert s["equivalence_verdict"]["complete_equivalence_established"] is False
    # Fallback pairing by `w_code` still traversed the remaining 3 moves!
    assert s["paired_states"]["white_paired_states"] == 3
    print("[PASS] Control C3: Canonical rule-label mismatch detected while continuing successor traversal")


def control_c4_successor_memory_future_behaviour_mismatch(tmp_root: Path) -> None:
    starts = ["k1K5/3R4/8/8/8/8/8/8 w - - 0 1"]
    mini_tsv = tmp_root / "c4_author.tsv"
    write_synthetic_author_tsv(starts, mini_tsv)
    ag = load_author_graph_tsv(mini_tsv, log_fn=lambda _s: None)

    def bad_next_mem_sel(board: chess.Board, mem: MethodMemory) -> SelectionResult:
        res = frozen_select_candidates(board, mem)
        if mem.pointer == "INITIAL":
            c = res.candidates[0]
            # Exact same move (`d7d6`) and exact same rule (`0.2.1`) on move 1,
            # but corrupted successor memory (`MANOEUVRE_0_1_2` instead of `MANOEUVRE_0_2_2`)!
            corrupted = Candidate(
                move=c.move,
                uci=c.uci,
                san=c.san,
                rule=c.rule,
                starred=c.starred,
                next_memory=MethodMemory("MANOEUVRE_0_1_2", None),
                authorizes_termination=c.authorizes_termination,
            )
            return SelectionResult(board.fen(), mem, (corrupted,))
        return res

    out_c4 = tmp_root / "c4_out"
    s = compare_implementations(
        ag=ag,
        ind_start_bkeys=[parse_fen_to_bkey(starts[0])],
        out_dir=out_c4,
        selector_fn=bad_next_mem_sel,
        exhaustive_domain=True,
        log_fn=lambda _s: None,
    )
    assert s["successor_memory_comparisons"]["white_to_black_successor_memories_future_mismatched"] == 1
    assert s["successor_memory_comparisons"]["black_to_white_successor_memories_future_mismatched"] == 1
    assert s["equivalence_verdict"]["all_successor_memories_behaviourally_equivalent"] is False
    assert s["equivalence_verdict"]["complete_equivalence_established"] is False

    # Check root record in `comparison-states.jsonl`: `local_matched` is True, `future_behaviour_matched` is False!
    recs = [json.loads(ln) for ln in (out_c4 / "comparison-states.jsonl").read_text(encoding="utf-8").splitlines()]
    root_rec = recs[0]
    assert root_rec["local_matched"] is True
    assert root_rec["future_behaviour_matched"] is False
    assert root_rec["matched"] is False
    assert root_rec["paired_successors"][0]["future_behaviour_matched"] is False
    print("[PASS] Control C4: Corrupted successor memory caught via future-behaviour propagation")


def control_c5_black_reply_and_start_L_mismatches(tmp_root: Path) -> None:
    # Start `8/8/8/8/1k6/4R3/2K5/8 w - - 0 1` has multiple Black replies after `1. Re4+` (`Ka3`, `Ka5`, `Kb5`, `Kc5`)
    s1 = "8/8/8/8/1k6/4R3/2K5/8 w - - 0 1"
    s_extra = "3k4/7R/3K4/8/8/8/8/8 w - - 0 1"
    mini_tsv = tmp_root / "c5_author.tsv"
    write_synthetic_author_tsv([s1, s_extra], mini_tsv)

    # Corrupt `mini_tsv`: inflate root 0's L(s) from 3 to 9, and drop one Black reply edge on node 0!
    raw_lines = mini_tsv.read_text(encoding="utf-8").splitlines()
    mutated: List[str] = []
    dropped_one_edge = False
    for ln in raw_lines:
        if ln.startswith("node\t0\t1\t0\t"):
            parts = ln.split("\t")
            parts[4] = "99"
            mutated.append("\t".join(parts))
        elif ln.startswith("edge\t0\t0\t") and not dropped_one_edge:
            dropped_one_edge = True
            continue
        else:
            mutated.append(ln)
    mini_tsv.write_text("\n".join(mutated) + "\n", encoding="utf-8")

    ag = load_author_graph_tsv(mini_tsv, log_fn=lambda _s: None)
    s = compare_implementations(
        ag=ag,
        ind_start_bkeys=[parse_fen_to_bkey(s1)],  # omit `s_extra` on independent side to test root diff!
        out_dir=tmp_root / "c5_out",
        exhaustive_domain=True,
        log_fn=lambda _s: None,
    )
    assert s["starts"]["starts_only_in_author"] == 1
    assert s["starts"]["per_start_L_mismatched"] == 1
    assert s["black_reply_comparisons"]["black_reply_sets_mismatched"] >= 1
    assert s["author_export_header"]["author_internal_dp_value_mismatches"] >= 1
    assert s["equivalence_verdict"]["complete_equivalence_established"] is False
    print("[PASS] Control C5: Missing Black reply, L(s) mismatch, and start-set mismatch all detected")


def control_c6_real_author_graph_header_format_smoke(tmp_root: Path) -> None:
    real_tsv = Path("/work/author-graph.tsv")
    assert real_tsv.exists(), "Expected /work/author-graph.tsv to exist"
    # Read ONLY the first 25 lines to verify real export syntax without scanning the full file
    head_lines: List[str] = []
    with real_tsv.open("r", encoding="utf-8") as f:
        for _ in range(25):
            head_lines.append(f.readline().rstrip("\r\n"))

    # Remap external target IDs in the 25-line prefix to `-` so `load_author_graph_tsv` can parse the prefix
    cleaned: List[str] = []
    for ln in head_lines:
        parts = ln.split("\t")
        if parts[0] == "edge":
            parts[5] = "-"
            cleaned.append("\t".join(parts))
        else:
            cleaned.append(ln)

    snippet_tsv = tmp_root / "c6_real_prefix.tsv"
    snippet_tsv.write_text("\n".join(cleaned) + "\n", encoding="utf-8")
    ag = load_author_graph_tsv(snippet_tsv, log_fn=lambda _s: None)
    assert ag.source_build_id == "d3244f69d707d36c"
    assert ag.method_name == "KRK half-board"
    assert len(ag.node_bkey) == 4
    print("[PASS] Control C6: Real `/work/author-graph.tsv` header (`d3244f69d707d36c`, `KRK half-board`) and record layout verified")


def main() -> int:
    tmp_root = Path(tempfile.mkdtemp(prefix="krk_compare_controls_"))
    try:
        control_c1_equivalence_and_cli_modes(tmp_root)
        control_c2_white_move_mismatch(tmp_root)
        control_c3_rule_code_mismatch(tmp_root)
        control_c4_successor_memory_future_behaviour_mismatch(tmp_root)
        control_c5_black_reply_and_start_L_mismatches(tmp_root)
        control_c6_real_author_graph_header_format_smoke(tmp_root)
        print("ALL 6 STAGE-3 COMPARISON HARNESS CONTROLS PASSED.")
        return 0
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
