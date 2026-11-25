#!/usr/bin/env python3
"""Bounded positive and negative control suite for /work/comparison_v2.py.

Verifies:
1. All 10 original comparator controls run cleanly through `comparison_v2.run_comparison_v2`.
2. Positive supplemental audit: per-rule invocation counts, per-rule cardinality
   distributions, and clean `3.4` cardinality == 2 verification on real `3.4` states.
3. Negative supplemental audit controls (Controls 12a, 12b, 12c):
   - 12a: Matching implementations BOTH suppress a `3.4` alternative -> proves
     `behavioral_equivalence == True` while `supplemental_independent_instruction_audit_clean == False`!
   - 12b: ACTUAL UNMODIFIED `krk_quarter_board.evaluate_white_turn` emits its own real
     `3.4_NOTE: geometric candidate e4d4 is illegal.` with cardinality == 1!
   - 12c: ACTUAL UNMODIFIED `krk_quarter_board.evaluate_white_turn` emits `3.4` cardinality == 0
     with `INSTRUCTION_GAP(3.4)` and both `3.4_NOTE` diagnostics!
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from typing import Any

import chess

import comparison as base_cmp
import comparison_v2 as cmp2
import krk_quarter_board as kqb
import measure_krk as mk
import test_comparison_controls as base_ctrls


def run_all_base_controls_on_v2() -> dict[str, Any]:
    """Run all 10 controls from test_comparison_controls.py routed through comparison_v2."""
    orig = base_cmp.run_comparison
    base_cmp.run_comparison = cmp2.run_comparison_v2  # type: ignore[assignment]
    results = {}
    try:
        for name, fn in [
            ("c1", base_ctrls.control_1_positive_clean_match),
            ("c2", base_ctrls.control_2_missing_and_extra_white_choices),
            ("c3", base_ctrls.control_3_omitted_and_extra_black_replies),
            ("c4", base_ctrls.control_4_wrong_successor_board_and_dangling_target),
            ("c5", base_ctrls.control_5_wrong_successor_memory_manoeuvres_and_phase4),
            ("c6", base_ctrls.control_6_domain_roots_unreachable_and_root_L),
            ("c7", base_ctrls.control_7_source_identity_checks),
            ("c8", base_ctrls.control_8_terminal_inconsistencies),
            ("c9", base_ctrls.control_9_identical_move_different_memory_variants),
            ("c10", base_ctrls.control_10_coverage_continues_past_label_mismatch),
        ]:
            results[name] = fn()
    finally:
        base_cmp.run_comparison = orig  # type: ignore[assignment]
    return {"base_controls_passed_on_v2": len(results)}


def control_11_positive_3_4_and_reachability_audit() -> dict[str, Any]:
    """Verify per-rule invocation counts, cardinality distributions, and clean 3.4 == 2 audit."""
    starts = list(base_ctrls.CORE_STARTS) + [
        (chess.E4, chess.D5, chess.A8),  # Directly triggers 3.4 (e4d4, e4e5)!
    ]
    with tempfile.TemporaryDirectory() as td:
        def preserve_root_vals(nodes, edges, ps):
            ps_map = {r["fen"]: r["L"] for r in ps}
            for n in nodes:
                if n["is_root"] and n["fen"] in ps_map:
                    n["value"] = ps_map[n["fen"]]
        gp, bi, ps = base_ctrls.build_mini_fixture(starts, td, mutate_fn=preserve_root_vals)
        s = cmp2.run_comparison_v2(
            author_graph_path=gp,
            build_identity_path=bi,
            independent_per_start_path=ps,
            expected_starts=starts,
            is_full_domain=True,
            progress_every=0,
        )
        audit = s["supplemental_frozen_selector_audit"]
        r34 = audit["rule_3_4_audit"]

        assert s["verdict"]["behavioral_equivalence"] is True
        assert s["verdict"]["supplemental_independent_instruction_audit_clean"] is True
        assert audit["covers_full_independent_reachable_graph"] is True
        assert audit["states_with_any_diagnostic"] == 0
        assert r34["total_reached_3_4_states"] >= 1
        assert r34["cardinality_buckets"]["2"] == r34["total_reached_3_4_states"]
        assert r34["cardinality_not_2_count"] == 0
        assert r34["non_2_witnesses"] == []
        # Verify per-rule invocation sum equals distinct audited independent states!
        assert sum(audit["per_rule_invocation_counts"].values()) == audit["distinct_reached_ind_states_audited"]
        for rid, cmap in audit["per_rule_cardinality_distributions"].items():
            assert sum(cmap.values()) == audit["per_rule_invocation_counts"][rid]
        assert audit["per_rule_cardinality_distributions"]["3.4"] == {"2": r34["total_reached_3_4_states"]}

        return {
            "distinct_audited": audit["distinct_reached_ind_states_audited"],
            "reached_rules": len(audit["per_rule_invocation_counts"]),
            "r34_buckets": r34["cardinality_buckets"],
        }


def control_12_suppressed_3_4_negative_controls() -> dict[str, Any]:
    """Negative controls actually detecting suppressed 3.4 alternatives and real 3.4_NOTE diagnostics."""
    with tempfile.TemporaryDirectory() as td:
        # ------------------------------------------------------------------
        # 12a: BOTH independent wrapper AND matching author graph suppress one
        #      3.4 move on k7/8/8/3R4/4K3/8/8/8 w - - 0 1 (`e4d4` kept, `e4e5` dropped)
        #      -> behavioral_equivalence == True YET supplemental_audit_clean == False!
        # ------------------------------------------------------------------
        target_fen = "k7/8/8/3R4/4K3/8/8/8 w - - 0 1"
        starts_a = [(chess.E4, chess.D5, chess.A8)]

        class Suppressed34Selector(base_cmp.FrozenIndependentSelector):
            name = "suppressed_34_ctrl"
            def evaluate_white_turn(self, board, state):
                res = super().evaluate_white_turn(board, state)
                if board.fen() == target_fen and res.selecting_rule == "3.4":
                    kept = tuple(c for c in res.candidates if c.move.uci() == "e4d4")
                    return kqb.StepResult(
                        fen=res.fen,
                        input_state=res.input_state,
                        active_state=res.active_state,
                        selecting_rule=res.selecting_rule,
                        single_move_claimed=res.single_move_claimed,
                        candidates=kept,
                        instruction_gap=None,
                        star_violation=False,
                        diagnostics=("3.4_NOTE: synthetic suppressed candidate e4e5.",),
                    )
                return res

        # Build matching mini author graph using the SAME suppressed 3.4 move so behavioral_equivalence == True!
        def drop_e4e5_and_prune(nodes, edges, ps):
            # Remove choice for e4e5 on root 0 and prune nodes unreachable from root 0, then recompute root L
            edges[:] = [e for e in edges if not (e["src"] == 0 and e["white"] == "e4e5")]
            # Recompute reachable nodes from root 0 so there are no unreachable orphans
            adj: dict[int, list[int]] = {}
            for e in edges:
                if e["target"] != "-":
                    adj.setdefault(e["src"], []).append(int(e["target"]))
            reach = {0}
            stack = [0]
            while stack:
                u = stack.pop()
                for v in adj.get(u, ()):
                    if v not in reach:
                        reach.add(v)
                        stack.append(v)
            nodes[:] = [n for n in nodes if n["id"] in reach]
            edges[:] = [e for e in edges if e["src"] in reach and (e["target"] == "-" or int(e["target"]) in reach)]
            # Recompute exact L under Suppressed34Selector for root 0
            class _HWrap:
                name = "sup"
                def initial_state(self): return kqb.initial_state()
                def canonical_state(self, s): return mk.canonical_method_state(s)
                def state_summary(self, s): return s.summary()
                def evaluate_white_turn(self, b, s): return Suppressed34Selector().evaluate_white_turn(b, s)
                def advance_after_black_reply(self, b, a, c): return kqb.advance_after_black_reply(b, a, c)
            h_sup = mk.ExhaustiveHarness(_HWrap())
            s0 = h_sup.evaluate_start(chess.E4, chess.D5, chess.A8)
            L_sup = s0.max_white_moves_mate
            nodes[0]["value"] = L_sup
            ps[0]["L"] = L_sup

        gp_a, bi_a, ps_a = base_ctrls.build_mini_fixture(starts_a, td, mutate_fn=drop_e4e5_and_prune)
        s_12a = cmp2.run_comparison_v2(
            author_graph_path=gp_a,
            build_identity_path=bi_a,
            independent_per_start_path=ps_a,
            expected_starts=starts_a,
            is_full_domain=True,
            ind_selector=Suppressed34Selector(),
            progress_every=0,
        )
        audit_a = s_12a["supplemental_frozen_selector_audit"]
        r34_a = audit_a["rule_3_4_audit"]
        # Key assertion: behavioral equivalence is TRUE, yet supplemental instruction audit is FALSE!
        assert s_12a["verdict"]["behavioral_equivalence"] is True, f"Expected behavioral_eq=True, got {s_12a['mismatches']}"
        assert s_12a["verdict"]["supplemental_independent_instruction_audit_clean"] is False
        assert r34_a["cardinality_buckets"]["1"] == 1
        assert r34_a["cardinality_not_2_count"] == 1
        assert audit_a["states_with_any_diagnostic"] == 1
        assert audit_a["diagnostic_counts_by_prefix"]["3.4_NOTE"] == 1
        w_a = r34_a["non_2_witnesses"][0]
        assert w_a["fen"] == target_fen and w_a["cardinality"] == 1 and w_a["candidates"] == ["e4d4"]

        # ------------------------------------------------------------------
        # 12b: ACTUAL UNMODIFIED krk_quarter_board.evaluate_white_turn emitting
        #      its OWN real `3.4_NOTE: geometric candidate e4d4 is illegal.` (cardinality == 1)!
        #      Position: 8/8/8/3R4/4K3/2k5/8/8 w - - 0 1 (cage a1..d5, BK c3 attacks d4!)
        #      with initial_state forced to continue_rule("3.4") so unmodified kqb runs 3.4 directly.
        # ------------------------------------------------------------------
        class Direct34StartSelector(base_cmp.FrozenIndependentSelector):
            name = "direct_34_unmodified_kqb"
            def initial_state(self) -> kqb.MethodState:
                return kqb.MethodState(mode="continue_rule", phase=3, rule="3.4")

        fen_b = "8/8/8/3R4/4K3/2k5/8/8 w - - 0 1"
        ord_s = base_ctrls._format_author_play(base_cmp.AuthorPlay.ordinary())
        raw_b = (
            "source\tr34_real_rt\nmethod\tKRK quarter-board\n"
            f"node\t0\t1\t0\t1\t{fen_b}\t{ord_s}\n"
            "edge\t0\t0\te4e5\tc3d3\t0\t3.4 Approach\n"
        ).encode("utf-8")
        gp_b = os.path.join(td, "r34_real_1.tsv")
        with open(gp_b, "wb") as f:
            f.write(raw_b)
        bi_b = os.path.join(td, "r34_real_1_bi.json")
        with open(bi_b, "w", encoding="utf-8") as f:
            json.dump({"runtime": "r34_real_rt", "graph_sha256": hashlib.sha256(raw_b).hexdigest()}, f)
        s_12b = cmp2.run_comparison_v2(
            author_graph_path=gp_b,
            build_identity_path=bi_b,
            independent_per_start_path=None,
            expected_starts=[(chess.E4, chess.D5, chess.C3)],
            is_full_domain=False,
            ind_selector=Direct34StartSelector(),
            progress_every=0,
        )
        audit_b = s_12b["supplemental_frozen_selector_audit"]
        r34_b = audit_b["rule_3_4_audit"]
        assert r34_b["cardinality_buckets"]["1"] == 1
        assert audit_b["states_with_any_diagnostic"] == 1
        assert "3.4_NOTE: geometric candidate e4d4 is illegal." in audit_b["diagnostic_counts_by_message"]
        assert r34_b["non_2_witnesses"][0]["candidates"] == ["e4e5"]
        assert s_12b["verdict"]["supplemental_independent_instruction_audit_clean"] is False

        # ------------------------------------------------------------------
        # 12c: ACTUAL UNMODIFIED krk_quarter_board.evaluate_white_turn emitting
        #      3.4 cardinality == 0 + INSTRUCTION_GAP(3.4) + two real 3.4_NOTE diagnostics!
        #      Position: k7/8/8/3R4/3K4/8/8/8 w - - 0 1 (WK d4 already on R file d5, d4d5 occupied by R!)
        # ------------------------------------------------------------------
        fen_c = "k7/8/8/3R4/3K4/8/8/8 w - - 0 1"
        raw_c = (
            "source\tr34_zero_rt\nmethod\tKRK quarter-board\n"
            f"node\t0\t1\t1\t-\t{fen_c}\t{ord_s}\n"
        ).encode("utf-8")
        gp_c = os.path.join(td, "r34_zero.tsv")
        with open(gp_c, "wb") as f:
            f.write(raw_c)
        bi_c = os.path.join(td, "r34_zero_bi.json")
        with open(bi_c, "w", encoding="utf-8") as f:
            json.dump({"runtime": "r34_zero_rt", "graph_sha256": hashlib.sha256(raw_c).hexdigest()}, f)
        s_12c = cmp2.run_comparison_v2(
            author_graph_path=gp_c,
            build_identity_path=bi_c,
            independent_per_start_path=None,
            expected_starts=[(chess.D4, chess.D5, chess.A8)],
            is_full_domain=False,
            ind_selector=Direct34StartSelector(),
            progress_every=0,
        )
        audit_c = s_12c["supplemental_frozen_selector_audit"]
        r34_c = audit_c["rule_3_4_audit"]
        assert r34_c["cardinality_buckets"]["0"] == 1
        assert audit_c["supplemental_instruction_gaps"] == 1
        assert audit_c["states_with_any_diagnostic"] == 1
        assert "3.4_NOTE: WK already on target line (d4)." in audit_c["diagnostic_counts_by_message"]
        assert "3.4_NOTE: geometric candidate d4d5 is illegal." in audit_c["diagnostic_counts_by_message"]
        assert r34_c["non_2_witnesses"][0]["cardinality"] == 0

        return {
            "12a_behavioral_eq_true_supp_audit_false": True,
            "12b_unmodified_kqb_3_4_card1_caught": True,
            "12c_unmodified_kqb_3_4_card0_caught": True,
        }


def main() -> None:
    controls = [
        ("Controls 1-10: Full regression of all 10 base comparator controls on comparison_v2", run_all_base_controls_on_v2),
        ("Control 11: Positive 3.4 == 2 audit, per-rule counts & cardinality distributions", control_11_positive_3_4_and_reachability_audit),
        ("Control 12: Negative suppressed-3.4 controls (12a matching-both-sides, 12b real kqb card=1, 12c real kqb card=0)", control_12_suppressed_3_4_negative_controls),
    ]
    print("=== Running Comparison v2 Control Suite ===")
    for label, fn in controls:
        res = fn()
        print(f"[PASS] {label} -> {res}")
    print("=== ALL COMPARISON V2 CONTROLS PASSED ===")


if __name__ == "__main__":
    main()
