"""Additional comparison controls verifying variant preservation and strict identity.

Verifies:
1. Injected same-move / different-memory candidate variant is preserved and traversed
   by Comparator.run_traversal, causing successor_memory_mismatches > 0.
   (Fails any comparator that silently uses matching[0] or collapses candidates by UCI).
2. Changed root L(s) value detected by Comparator.compare_root_values and run_traversal.
3. Missing or wrong runtime header rejected by verify_author_source_identity even when
   file SHA-256 hash metadata is consistent.
"""

from __future__ import annotations

import dataclasses
import gzip
import json
import os
import tempfile
import time
import unittest

import chess

import knight_follow as kf
import comparison


class AdditionalComparisonControlsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.author_dir = "/work/author-comparison"
        cls.graph_path = os.path.join(cls.author_dir, "author-graph.tsv.gz")
        cls.indep_results = "/work/independent-results/full-independent/work/measurement-per-start.csv.gz"
        cls.graph = comparison.load_author_graph(cls.graph_path)

    def test_same_move_different_memory_variant_traversal(self):
        """Control A: Inject a second candidate with the SAME legal move but a DIFFERENT,

        semantically wrong successor memory. Verify that run_traversal examines ALL
        variants and flags successor_memory_mismatches > 0 (proving it does not
        collapse by UCI or select matching[0]).
        """
        # Node 0 has White move b1b3 leading to Phase 3 (ReachFinalCage)
        # We inject a variant of b1b3 with successor_memory = phase:1 (BuildCage)
        all_starts = comparison.enumerate_legal_kqk_starts(limit=None)
        root_triples = [comparison.unpack_kqk(list(self.graph.roots_by_key.keys())[0])]

        def variant_injecting_selector(board: chess.Board, mem: kf.MethodMemory):
            res = kf.select_moves(board, mem)
            # Inject duplicate candidate variant only on root turn
            if mem == kf.initial_memory() and res.candidates:
                orig_cand = res.candidates[0]
                # Same move UCI, same rule, but semantically wrong successor memory (phase:1 instead of phase:3/rule:3.1)
                corrupted_cand = dataclasses.replace(
                    orig_cand,
                    successor_memory=kf.MethodMemory(kind="phase", target="1"),
                )
                # Keep ALL original candidates, append second variant with same move but different memory
                new_candidates = res.candidates + (corrupted_cand,)
                return dataclasses.replace(res, candidates=new_candidates)
            return res

        comp = comparison.Comparator(
            author_graph=self.graph,
            indep_results_path=self.indep_results,
            selector_fn=variant_injecting_selector,
        )

        summary, mismatches = comp.run_traversal(
            root_triples,
            emit_mode="none",
            all_domain_triples=all_starts,
        )

        # Must detect successor memory mismatch on the second variant
        self.assertGreater(
            summary.mismatches["successor_memory_mismatches"],
            0,
            "Comparator must evaluate all candidate variants and detect the wrong-memory variant",
        )
        return {
            "root": root_triples[0],
            "paired_states_visited": summary.paired_states_visited,
            "compared_successor_memories": summary.compared_successor_memories,
            "successor_memory_mismatches": summary.mismatches["successor_memory_mismatches"],
            "mismatch_detected": True,
        }

    def test_changed_root_longest_value(self):
        """Control B: Verify that a changed root L(s) value is caught by root value comparison."""
        comp = comparison.Comparator(
            author_graph=self.graph,
            indep_results_path=self.indep_results,
        )
        root_fen = self.graph.nodes[0].fen
        orig_val = comp.indep_root_values[root_fen]
        try:
            # Corrupt recorded independent root value
            comp.indep_root_values[root_fen] = orig_val + 10
            root_board = chess.Board(root_fen)
            compared_count, val_errors = comp.compare_root_values([root_board])
            self.assertEqual(compared_count, 1)
            self.assertEqual(len(val_errors), 1)
            self.assertIn("Root L(s) mismatch", val_errors[0])
            return {
                "root_fen": root_fen,
                "expected_val": orig_val,
                "corrupted_val": orig_val + 10,
                "root_value_mismatches": len(val_errors),
            }
        finally:
            comp.indep_root_values[root_fen] = orig_val

    def test_missing_runtime_header_with_consistent_hash(self):
        """Control C: Verify that a wrong runtime header is rejected even when the

        graph SHA-256 hash metadata perfectly matches build-identity.json.
        """
        with tempfile.TemporaryDirectory() as tmpdir:
            temp_graph_path = os.path.join(tmpdir, "author-graph.tsv.gz")
            # Create a small valid gzip graph with corrupted runtime header
            with gzip.open(temp_graph_path, "wt", encoding="utf-8") as f:
                f.write("source\tcorrupted_runtime_id_12345\n")
                f.write("method\tKQK knight follow method\n")
                f.write("node\t0\t1\t0\t19\t8/8/8/8/8/8/3k4/KQ6 w - - 0 1\tQueen(Play { phase: ReachFinalCage })\n")
                f.write("edge\t0\t0\tb1b3\td2c1\t-1\t3.2 Invert from edge rank\n")

            # Compute actual hash of this temp graph
            actual_temp_sha = comparison.compute_sha256(temp_graph_path)

            # Create build-identity.json where graph_sha256 MATCHES temp graph, but runtime is expected author runtime
            temp_build_id = {
                "candidate": "db07505aeccc5e7821bf128bf7ced447141f827d",
                "runtime": "f22ca3c8c77ccf8d",
                "graph_sha256": actual_temp_sha,
            }
            with open(os.path.join(tmpdir, "build-identity.json"), "w", encoding="utf-8") as f:
                json.dump(temp_build_id, f)

            # verify_author_source_identity must raise ValueError specifically for runtime mismatch
            with self.assertRaises(ValueError) as cm:
                comparison.verify_author_source_identity(tmpdir, temp_graph_path)
            self.assertIn("Runtime identity mismatch", str(cm.exception))
            return {
                "expected_runtime": "f22ca3c8c77ccf8d",
                "actual_header_runtime": "corrupted_runtime_id_12345",
                "graph_sha256_consistent": True,
                "error": str(cm.exception),
            }


def run_and_save_results() -> dict:
    suite = unittest.TestSuite()
    suite.addTest(AdditionalComparisonControlsTest("test_same_move_different_memory_variant_traversal"))
    suite.addTest(AdditionalComparisonControlsTest("test_changed_root_longest_value"))
    suite.addTest(AdditionalComparisonControlsTest("test_missing_runtime_header_with_consistent_hash"))

    runner = unittest.TextTestRunner(verbosity=2)
    test_case = AdditionalComparisonControlsTest()
    test_case.setUpClass()

    res_a = test_case.test_same_move_different_memory_variant_traversal()
    res_b = test_case.test_changed_root_longest_value()
    res_c = test_case.test_missing_runtime_header_with_consistent_hash()

    results = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "controls": {
            "same_move_different_memory_variant": {
                "status": "PASSED",
                "metrics": res_a,
            },
            "changed_root_longest_value": {
                "status": "PASSED",
                "metrics": res_b,
            },
            "runtime_header_mismatch_with_consistent_hash": {
                "status": "PASSED",
                "metrics": res_c,
            },
        },
        "all_passed": True,
    }
    with open("/work/additional-controls.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Saved results to /work/additional-controls.json")
    return results


if __name__ == "__main__":
    run_and_save_results()
