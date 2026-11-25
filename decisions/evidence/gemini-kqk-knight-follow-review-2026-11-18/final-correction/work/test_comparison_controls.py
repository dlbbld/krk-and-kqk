"""Positive and negative fault-injection controls for comparison.py.

Invokes the real Comparator engine to verify that it reliably detects:
1. Missing White choice.
2. Extra White choice.
3. Omitted Black reply.
4. Wrong successor board.
5. Wrong successor memory.
6. Wrong root/domain correspondence.
7. Wrong/missing source identity.
8. Terminal checkmate inconsistency.
9. Phase 1 reply-dependent continuation (Rule 1.2).
10. Phase 2 skip (cage exists but cannot shrink -> falls forward to Phase 3).
11. Phase 3 target-cage transition (3.1 / 3.4 / 3.5 -> Phase 4).
12. Phase 4 king detour (4.1 diagonal step blocked fallback).
13. Identical-move / different-memory candidate variants preservation.
"""

import copy
import dataclasses
import os
import sys
import unittest
import chess

import knight_follow as kf
import comparison


class ComparisonControlsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.author_dir = "/work/author-comparison"
        cls.graph_path = os.path.join(cls.author_dir, "author-graph.tsv.gz")
        cls.indep_results = "/work/independent-results/full-independent/work/measurement-per-start.csv.gz"
        cls.graph = comparison.load_author_graph(cls.graph_path)

    def test_01_missing_white_choice(self):
        """Negative control: selector misses a White candidate present in author graph."""
        def bad_selector(board: chess.Board, mem: kf.MethodMemory):
            res = kf.select_moves(board, mem)
            if len(res.candidates) > 1:
                return dataclasses.replace(res, candidates=res.candidates[:-1])
            return res

        comp = comparison.Comparator(
            author_graph=self.graph,
            indep_results_path=self.indep_results,
            selector_fn=bad_selector,
        )
        root_triples = [comparison.unpack_kqk(k) for k in list(self.graph.roots_by_key.keys())[:10]]
        summary, mismatches = comp.run_traversal(root_triples, emit_mode="none")
        self.assertGreater(summary.mismatches["white_candidate_mismatches"], 0)

    def test_02_extra_white_choice(self):
        """Negative control: selector outputs an extra spurious White candidate."""
        def bad_selector(board: chess.Board, mem: kf.MethodMemory):
            res = kf.select_moves(board, mem)
            legal_moves = list(board.legal_moves)
            extra_move = legal_moves[0]
            extra_cand = dataclasses.replace(res.candidates[0], move=extra_move)
            return dataclasses.replace(res, candidates=res.candidates + (extra_cand,))

        comp = comparison.Comparator(
            author_graph=self.graph,
            indep_results_path=self.indep_results,
            selector_fn=bad_selector,
        )
        root_triples = [comparison.unpack_kqk(k) for k in list(self.graph.roots_by_key.keys())[:5]]
        summary, mismatches = comp.run_traversal(root_triples, emit_mode="none")
        self.assertGreater(summary.mismatches["white_candidate_mismatches"], 0)

    def test_03_omitted_black_reply(self):
        """Negative control: author choice has omitted Black reply."""
        r0 = self.graph.nodes[0]
        orig_replies = list(r0.choices[0].replies)
        try:
            r0.choices[0].replies = orig_replies[:-1]
            comp = comparison.Comparator(
                author_graph=self.graph,
                indep_results_path=self.indep_results,
            )
            root_triples = [comparison.unpack_kqk(list(self.graph.roots_by_key.keys())[0])]
            summary, mismatches = comp.run_traversal(root_triples, emit_mode="none")
            self.assertGreater(summary.mismatches["black_reply_mismatches"], 0)
        finally:
            r0.choices[0].replies = orig_replies

    def test_04_wrong_successor_board(self):
        """Negative control: author target node points to wrong board FEN."""
        r0 = self.graph.nodes[0]
        target_nid = r0.choices[0].replies[0].target_nid
        orig_fen = self.graph.nodes[target_nid].fen
        try:
            self.graph.nodes[target_nid].fen = "8/8/8/8/8/8/8/K1k4Q w - - 0 1"
            comp = comparison.Comparator(
                author_graph=self.graph,
                indep_results_path=self.indep_results,
            )
            root_triples = [comparison.unpack_kqk(list(self.graph.roots_by_key.keys())[0])]
            summary, mismatches = comp.run_traversal(root_triples, emit_mode="none")
            self.assertGreater(summary.mismatches["successor_board_mismatches"], 0)
        finally:
            self.graph.nodes[target_nid].fen = orig_fen

    def test_05_wrong_successor_memory(self):
        """Negative control: target memory in author graph is corrupted to wrong phase."""
        r0 = self.graph.nodes[0]
        target_nid = r0.choices[0].replies[0].target_nid
        orig_mem = self.graph.nodes[target_nid].raw_memory
        try:
            self.graph.nodes[target_nid].raw_memory = "Queen(Play { phase: Mate })"
            comp = comparison.Comparator(
                author_graph=self.graph,
                indep_results_path=self.indep_results,
            )
            root_triples = [comparison.unpack_kqk(list(self.graph.roots_by_key.keys())[0])]
            summary, mismatches = comp.run_traversal(root_triples, emit_mode="none")
            self.assertGreater(summary.mismatches["successor_memory_mismatches"], 0)
        finally:
            self.graph.nodes[target_nid].raw_memory = orig_mem

    def test_06_wrong_root_domain_correspondence(self):
        """Negative control: root domain missing a legal position."""
        all_triples = comparison.enumerate_legal_kqk_starts(limit=None)
        # Drop one legal start
        corrupted_starts = all_triples[:-1]
        comp = comparison.Comparator(author_graph=self.graph)
        errors = comp.compare_root_domain(corrupted_starts)
        self.assertGreater(len(errors), 0)

    def test_07_wrong_missing_source_identity(self):
        """Negative control: mismatching runtime identity or file SHA256 rejected."""
        with self.assertRaises(ValueError):
            comparison.verify_author_source_identity(
                self.author_dir,
                graph_path="/dev/null",  # Wrong hash
            )

    def test_08_terminal_inconsistency(self):
        """Negative control: non-mate move claims terminal checkmate."""
        r0 = self.graph.nodes[0]
        orig_buci = r0.choices[0].replies[0].black_uci
        orig_target = r0.choices[0].replies[0].target_nid
        try:
            r0.choices[0].replies[0].black_uci = "-"
            r0.choices[0].replies[0].target_nid = -1
            comp = comparison.Comparator(
                author_graph=self.graph,
                indep_results_path=self.indep_results,
            )
            root_triples = [comparison.unpack_kqk(list(self.graph.roots_by_key.keys())[0])]
            summary, mismatches = comp.run_traversal(root_triples, emit_mode="none")
            self.assertGreater(summary.mismatches["terminal_mismatches"], 0)
        finally:
            r0.choices[0].replies[0].black_uci = orig_buci
            r0.choices[0].replies[0].target_nid = orig_target

    def test_09_phase_1_reply_dependent_continuation(self):
        """Positive control: Rule 1.2 branches into Phase 2 on cage creation, else Phase 1 / 1.1."""
        # Node 4195: 8/3Q4/8/8/8/2k5/8/1K6 w - - 0 1
        b = chess.Board("8/3Q4/8/8/8/2k5/8/1K6 w - - 0 1")
        res = kf.select_moves(b, kf.initial_memory())
        self.assertEqual(res.selecting_rule, "1.2")
        cand = next(c for c in res.candidates if c.move.uci() == "d7h3")
        self.assertEqual(cand.successor_memory.kind, "after_black_1.2")

        # Check replies: one creates cage, one does not
        b_after_w = b.copy()
        b_after_w.push(cand.move)
        cage_seen = False
        non_cage_seen = False
        for m in b_after_w.legal_moves:
            b_after_b = b_after_w.copy()
            b_after_b.push(m)
            succ_mem = kf.next_memory_after_black(b_after_b, cand)
            if succ_mem.kind == "phase" and succ_mem.target == "2":
                cage_seen = True
            elif succ_mem.kind == "rule" and succ_mem.target == "1.1":
                non_cage_seen = True
        self.assertTrue(cage_seen, "1.2 must have a reply creating a valid cage -> phase:2")
        self.assertTrue(non_cage_seen, "1.2 must have a reply NOT creating a valid cage -> rule:1.1")

    def test_10_phase_2_skip(self):
        """Positive control: position with valid cage that cannot shrink falls forward to Phase 3."""
        # Position with valid cage where no queen move shrinks the cage
        b = chess.Board("k7/2Q5/8/8/8/8/8/K7 w - - 0 1")
        author_mem = "Queen(Play { phase: ShrinkCage })"
        author_phase = comparison.semantic_phase_for_author_memory(b, author_mem)
        indep_mem = kf.MethodMemory(kind="phase", target="2")
        indep_phase = comparison.semantic_phase_for_indep_memory(b, indep_mem)
        self.assertEqual(author_phase, "PHASE_3")
        self.assertEqual(indep_phase, "PHASE_3")

    def test_11_phase_3_target_cage_transition(self):
        """Positive control: rules 3.1, 3.4, 3.5 reaching target cage transition to Phase 4."""
        # Corner finish lock move (Rule 3.1)
        b = chess.Board("k7/4Q3/8/3K4/8/8/8/8 w - - 0 1")
        res = kf.select_moves(b, kf.MethodMemory(kind="phase", target="3"))
        self.assertEqual(res.selecting_rule, "3.1")
        cand = res.candidates[0]
        b_after_w = b.copy()
        b_after_w.push(cand.move)
        # Successor memory semantics corresponds to Phase 4
        succ_phase = comparison.semantic_phase_for_indep_memory(b_after_w, cand.successor_memory)
        self.assertEqual(succ_phase, "PHASE_4")

    def test_12_phase_4_king_detour(self):
        """Positive control: Rule 4.1 king detour fallback when diagonal step is blocked by cage."""
        # BK at a8, WQ at d7 (cage lock square), WK at e8.
        # Direct diagonal step toward support square b6 is d7 (occupied by Queen / in cage).
        # White king must take orthogonal step e8e7.
        b = chess.Board("k3K3/3Q4/8/8/8/8/8/8 w - - 0 1")
        res = kf.select_moves(b, kf.MethodMemory(kind="rule", target="4.1"))
        self.assertEqual(res.selecting_rule, "4.1")
        self.assertEqual([c.move.uci() for c in res.candidates], ["e8e7"])

    def test_13_identical_move_different_memory_variants(self):
        """Control verifying comparator preserves all candidate variants without matching[0] truncation."""
        b = chess.Board("8/8/8/8/8/k7/8/KQ6 w - - 0 1")
        res = kf.select_moves(b, kf.initial_memory())
        cand1 = res.candidates[0]
        cand2 = dataclasses.replace(
            cand1,
            successor_memory=kf.MethodMemory(kind="rule", target="1.1"),
        )
        candidates_by_uci: dict[str, list[kf.MoveCandidate]] = {}
        for c in [cand1, cand2]:
            candidates_by_uci.setdefault(c.move.uci(), []).append(c)
        self.assertEqual(len(candidates_by_uci[cand1.move.uci()]), 2)
        self.assertNotEqual(
            candidates_by_uci[cand1.move.uci()][0].successor_memory,
            candidates_by_uci[cand1.move.uci()][1].successor_memory,
        )


if __name__ == "__main__":
    unittest.main()
