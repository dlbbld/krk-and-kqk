"""
Full-Domain Enumeration Runner for KRK Measurement (Version 2)
==============================================================
Enumerates legal KRK positions with White to move, running the revised
KRKMeasurementHarnessV2 under either the original or revised selector scope.
Produces streaming JSONL records, progress logging, and exact JSON totals.

Revised to address coordinator feedback:
- Dynamically derives legal starts without pre-filled assumptions.
- If --limit is specified or run is incomplete, all_start_max and all_start_mean
  are strictly set to None (undefined per 02-measure.md).
- Saves incremental outputs and progress.
"""

import sys
import os
import time
import json
import argparse
from typing import Dict, Any, Optional
import chess
from measure_harness_v2 import KRKMeasurementHarnessV2, MeasurementAuditV2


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


def run_full_measurement():
    parser = argparse.ArgumentParser(description="KRK Full-Domain Measurement Runner (v2)")
    parser.add_argument("--selector", choices=["original", "revised"], required=True, help="Selector scope to run")
    parser.add_argument("--output-jsonl", required=True, help="Path for streaming JSONL output")
    parser.add_argument("--summary-json", required=True, help="Path for machine-readable summary JSON")
    parser.add_argument("--progress-interval", type=int, default=1000, help="Print progress every N starts")
    parser.add_argument("--limit", type=int, default=None, help="Optional limit for smoke checks/testing")
    args = parser.parse_args()

    harness = KRKMeasurementHarnessV2(selector_type=args.selector)
    print(f"================================================================================")
    print(f"STARTING MEASUREMENT V2: Selector Scope = {harness.scope_label}")
    print(f"Output JSONL: {args.output_jsonl}")
    print(f"Summary JSON: {args.summary_json}")
    print(f"Progress Interval: {args.progress_interval}")
    print(f"Limit: {args.limit if args.limit is not None else 'None (Exhaustive full-domain)'}")
    print(f"================================================================================\n")

    start_time = time.time()
    total_starts_examined = 0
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

    # Open output JSONL file
    with open(args.output_jsonl, "w") as jsonl_fp:
        for fen in generate_legal_starts():
            if args.limit and total_starts_examined >= args.limit:
                break
            total_starts_examined += 1

            audit = harness.evaluate_start(fen)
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

            if total_starts_examined % args.progress_interval == 0:
                elapsed = time.time() - start_time
                rate = total_starts_examined / elapsed if elapsed > 0 else 0
                print(f"[{elapsed:8.1f}s] Examined: {total_starts_examined:6d} | Success: {successful_starts:6d} | "
                      f"Failures: {total_starts_examined - successful_starts:5d} | Rate: {rate:5.1f} starts/s")

    elapsed_total = time.time() - start_time

    # Determine completeness:
    # A run is complete if and only if no limit was set and all 175,168 legal starts were examined.
    is_complete_run = (args.limit is None and total_starts_examined == 175168)

    # Per 02-measure.md:
    # "If any start fails or the run is incomplete, leave the all-start maximum and mean undefined."
    if is_complete_run and (successful_starts == total_starts_examined and total_starts_examined > 0):
        all_starts_succeeded = True
        all_start_max = max_longest_line
        all_start_mean = sum_longest_lines / total_starts_examined
    else:
        all_starts_succeeded = False
        all_start_max = None
        all_start_mean = None

    # Separately report successful cohort
    cohort_mean = (sum_longest_lines / successful_starts) if successful_starts > 0 else None

    summary = {
        "selector_scope": harness.scope_label,
        "is_complete_run": is_complete_run,
        "total_starts_examined": total_starts_examined,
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
        "first_failure_witness": first_failure_witness,
        "longest_witness_record": longest_witness_record,
        "duration_seconds": round(elapsed_total, 2)
    }

    with open(args.summary_json, "w") as sum_fp:
        json.dump(summary, sum_fp, indent=2)

    status_str = "COMPLETE" if is_complete_run else "INCOMPLETE (Limited/Smoke Check)"
    print("\n================================================================================")
    print(f"MEASUREMENT RUN FINISHED: Status = {status_str}")
    print(f"Total starts examined: {total_starts_examined} in {elapsed_total:.2f}s")
    print(f"Successful starts: {successful_starts}")
    print(f"All-start max: {all_start_max} (undefined if incomplete or failing)")
    print(f"All-start mean: {all_start_mean} (undefined if incomplete or failing)")
    print(f"Summary written to {args.summary_json}")
    print("================================================================================")


if __name__ == "__main__":
    run_full_measurement()
