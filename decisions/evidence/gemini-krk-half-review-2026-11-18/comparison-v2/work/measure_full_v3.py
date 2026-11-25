"""
Full-Domain Shared-Graph Runner for KRK Measurement (Version 3)
==============================================================
Builds ONE shared graph per selector scope across all legal starting states as roots.
Interns (board_fen, turn, complete method memory) once.
Expands permitted White choices and legal Black replies once per unique state.
Analyzes the resulting graph once and emits streaming JSONL per root and summary JSON.

Features:
- Dynamically derives all 175,168 legal KRK starting positions.
- Incomplete/limited runs strictly set all_start_max and all_start_mean to None.
- Supports optional --graph-export for subsequent paired-state author comparison.
- Preserves exact integer sums and denominator for successful cohort.
"""

import sys
import os
import time
import json
import argparse
from typing import Dict, Any, List, Optional
import chess
from measure_harness_v3 import SharedKRKGraph, MeasurementAuditV3


def generate_legal_starts():
    """
    Generator yielding every legal KRK starting position with White to move.
    Derived dynamically: White king, Black king (non-adjacent), White rook (distinct square),
    White to move, Black not in check.
    Total derived count: 175,168 positions.
    """
    for wk in chess.SQUARES:
        for bk in chess.SQUARES:
            if chess.square_distance(wk, bk) <= 1:
                continue
            for wr in chess.SQUARES:
                if wr == wk or wr == bk:
                    continue
                b = chess.Board(None)
                b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
                b.turn = chess.WHITE
                if b.is_valid():
                    yield b.fen()


def run_full_measurement_v3():
    parser = argparse.ArgumentParser(description="KRK Shared-Graph Full-Domain Measurement Runner (v3)")
    parser.add_argument("--selector", choices=["original", "revised"], required=True, help="Selector scope to run")
    parser.add_argument("--output-jsonl", required=True, help="Path for streaming JSONL output")
    parser.add_argument("--summary-json", required=True, help="Path for machine-readable summary JSON")
    parser.add_argument("--graph-export", default=None, help="Optional path to export shared graph structure for paired-state comparison")
    parser.add_argument("--progress-interval", type=int, default=25000, help="Print progress every N nodes/starts")
    parser.add_argument("--limit", type=int, default=None, help="Optional limit on starting positions for smoke checks")
    args = parser.parse_args()

    print(f"================================================================================")
    print(f"STARTING MEASUREMENT V3 (SHARED GRAPH): Selector Scope = {args.selector}")
    print(f"Output JSONL: {args.output_jsonl}")
    print(f"Summary JSON: {args.summary_json}")
    print(f"Graph Export: {args.graph_export if args.graph_export else 'None'}")
    print(f"Limit: {args.limit if args.limit is not None else 'None (Exhaustive full-domain)'}")
    print(f"================================================================================\n")

    t_start = time.time()

    # 1. Collect starting positions
    print("Collecting legal starting positions...")
    start_fens: List[str] = []
    for fen in generate_legal_starts():
        start_fens.append(fen)
        if args.limit and len(start_fens) >= args.limit:
            break

    total_starts = len(start_fens)
    print(f"Loaded {total_starts} starting positions as roots in {time.time() - t_start:.2f}s.\n")

    # 2. Build ONE shared graph across all roots
    print(f"Building shared state graph for {args.selector} selector scope...")
    graph = SharedKRKGraph(selector_type=args.selector)
    graph.build_graph(start_fens, progress_interval=args.progress_interval)
    t_built = time.time()
    print(f"Shared graph built: {len(graph.id_to_state)} unique reachable states interned in {t_built - t_start:.2f}s.\n")

    # Optional graph export for subsequent paired-state comparison
    if args.graph_export:
        print(f"Exporting shared graph metadata to {args.graph_export}...")
        export_data = {
            "selector_scope": graph.scope_label,
            "total_nodes": len(graph.id_to_state),
            "total_roots": len(graph.root_fens),
            "roots": graph.root_fens,
            "nodes_sample": [
                {"idx": i, "board_fen": graph.id_to_state[i][0], "turn": graph.id_to_state[i][1], "memory": str(graph.id_to_state[i][2])}
                for i in range(min(500, len(graph.id_to_state)))
            ]
        }
        with open(args.graph_export, "w") as ge_fp:
            json.dump(export_data, ge_fp, indent=2)
        print("Graph export complete.\n")

    # 3. Analyze graph once
    print("Analyzing shared graph: cycle detection, repetition reachability, and backward DAG DP...")
    audits = graph.analyze_graph()
    t_analyzed = time.time()
    print(f"Graph analysis complete in {t_analyzed - t_built:.2f}s.\n")

    # 4. Stream per-root results to JSONL and compile exact summary
    print(f"Writing streaming results to {args.output_jsonl}...")
    successful_starts = 0
    sum_longest_lines = 0
    max_longest_line = 0
    longest_witness_record = None

    failure_counts: Dict[str, int] = {}
    deep_red_starts = 0
    one_move_violation_starts = 0
    instruction_gap_starts = 0
    prescribed_mate_failure_starts = 0
    both_turn_repetition_starts = 0

    first_failure_witness = None

    with open(args.output_jsonl, "w") as jsonl_fp:
        for fen in start_fens:
            audit = audits[fen]
            jsonl_fp.write(json.dumps(audit.to_dict()) + "\n")

            if audit.is_success:
                successful_starts += 1
                l = audit.longest_line or 0
                sum_longest_lines += l
                if l > max_longest_line:
                    max_longest_line = l
                    longest_witness_record = {
                        "fen": fen,
                        "length": l,
                        "witness": audit.longest_line_witness
                    }
            else:
                reason = audit.failure_reason or "unknown_failure"
                failure_counts[reason] = failure_counts.get(reason, 0) + 1
                if first_failure_witness is None:
                    first_failure_witness = {
                        "fen": fen,
                        "reason": reason,
                        "witness": audit.failure_witness
                    }

            if audit.deep_red_mismatches:
                deep_red_starts += 1
            if audit.one_move_violations:
                one_move_violation_starts += 1
            if audit.instruction_gaps:
                instruction_gap_starts += 1
            if audit.prescribed_mate_failures:
                prescribed_mate_failure_starts += 1
            if audit.both_turn_repetitions:
                both_turn_repetition_starts += 1

    t_end = time.time()
    elapsed_total = t_end - t_start

    # Determine completeness
    is_complete_run = (args.limit is None and total_starts == 175168)

    # Per 02-measure.md:
    # "If any start fails or the run is incomplete, leave the all-start maximum and mean undefined."
    if is_complete_run and (successful_starts == total_starts and total_starts > 0):
        all_starts_succeeded = True
        all_start_max = max_longest_line
        all_start_mean = sum_longest_lines / total_starts
    else:
        all_starts_succeeded = False
        all_start_max = None
        all_start_mean = None

    # Separately report successful cohort
    cohort_mean = (sum_longest_lines / successful_starts) if successful_starts > 0 else None

    summary = {
        "selector_scope": graph.scope_label,
        "is_complete_run": is_complete_run,
        "total_starts_examined": total_starts,
        "starts_successful": successful_starts,
        "all_starts_succeeded": all_starts_succeeded,
        "all_start_max_length": all_start_max,
        "all_start_mean_length": all_start_mean,
        "successful_cohort_sum_lines": sum_longest_lines,
        "successful_cohort_denominator": successful_starts,
        "successful_cohort_mean_length": round(cohort_mean, 6) if cohort_mean else None,
        "failure_types_and_counts": failure_counts,
        "deep_red_affected_starts": deep_red_starts,
        "one_move_violation_affected_starts": one_move_violation_starts,
        "instruction_gap_affected_starts": instruction_gap_starts,
        "prescribed_mate_failure_affected_starts": prescribed_mate_failure_starts,
        "both_turn_repetition_affected_starts": both_turn_repetition_starts,
        "nodes_in_shared_graph": len(graph.id_to_state),
        "first_failure_witness": first_failure_witness,
        "longest_witness_record": longest_witness_record,
        "duration_seconds": round(elapsed_total, 2)
    }

    with open(args.summary_json, "w") as sum_fp:
        json.dump(summary, sum_fp, indent=2)

    status_str = "COMPLETE" if is_complete_run else "INCOMPLETE (Limited/Smoke Check)"
    print("\n================================================================================")
    print(f"MEASUREMENT RUN FINISHED: Status = {status_str}")
    print(f"Total starts examined: {total_starts} in {elapsed_total:.2f}s")
    print(f"Nodes in shared graph: {len(graph.id_to_state)}")
    print(f"Successful starts: {successful_starts}")
    print(f"All-start max: {all_start_max} (undefined if incomplete or failing)")
    print(f"All-start mean: {all_start_mean} (undefined if incomplete or failing)")
    print(f"Summary written to {args.summary_json}")
    print("================================================================================")


if __name__ == "__main__":
    run_full_measurement_v3()
