#!/usr/bin/env python3
"""Bounded positive and negative control suite for /work/comparison.py.

Every control executes the REAL `comparison.run_comparison` engine end-to-end on
mini author-graph TSV files, build-identity JSON files, and per-start JSONL files.
These controls verify the comparator itself — NOT the full author production graph.
"""

from __future__ import annotations

from collections import deque
import hashlib
import json
import os
import tempfile
from typing import Any

import chess

import comparison as cmp_mod
import krk_quarter_board as kqb
import measure_krk as mk


# ---------------------------------------------------------------------------
# Helper: generate a clean mini author-format graph directly from frozen selector
# ---------------------------------------------------------------------------

def _ind_to_author_play(st: kqb.MethodState) -> cmp_mod.AuthorPlay:
    if st.mode == "manoeuvre":
        if st.manoeuvre in ("Corner.A", "Corner.B"):
            rem = 4 - (st.manoeuvre_step or 2)
            return cmp_mod.AuthorPlay(True, rem, False, False, st.phase == 2)
        if st.manoeuvre == "3.2" and st.manoeuvre_step == 2:
            return cmp_mod.AuthorPlay(False, 0, True, False, False)
        if st.manoeuvre in ("5.R2", "5.F2") and st.manoeuvre_step == 2:
            return cmp_mod.AuthorPlay(False, 0, False, True, False)
    return cmp_mod.AuthorPlay.ordinary()


def _format_author_play(p: cmp_mod.AuthorPlay) -> str:
    b = lambda x: "true" if x else "false"
    return (
        f"Quarter(Play {{ quick_task: {b(p.quick_task)}, quick_remaining: {p.quick_remaining}, "
        f"r2_rook_pending: {b(p.r2_rook_pending)}, finish_pending: {b(p.finish_pending)}, "
        f"quick_from_b1: {b(p.quick_from_b1)} }})"
    )


NORM_TO_AUTHOR_RAW: dict[str, str] = {v: k for k, v in cmp_mod.AUTHOR_LABEL_MAP.items()}


def build_mini_fixture(
    starts: list[tuple[int, int, int]],
    td: str,
    runtime_id: str = "ctrl_runtime_01",
    mutate_fn=None,
) -> tuple[str, str, str]:
    """Generate clean (graph_tsv, build_identity_json, per_start_jsonl) for `starts`, with optional mutation hook."""
    # Compute exact L(s) using ExhaustiveHarness on these bounded starts
    harness = mk.ExhaustiveHarness(mk.FrozenKRKSelector())
    per_start_lines: list[dict[str, Any]] = []
    node_values: dict[tuple[int, cmp_mod.AuthorPlay], int] = {}

    # Build author-format graph via BFS from `starts`
    node_index: dict[tuple[int, cmp_mod.AuthorPlay], int] = {}
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    q: deque[tuple[int, kqb.MethodState, int]] = deque()
    seen_ind: set[tuple[int, kqb.MethodState]] = set()

    def get_or_add_node(bkey: int, play: cmp_mod.AuthorPlay, is_root: bool, val: int | None) -> int:
        key = (bkey, play)
        nid = node_index.get(key)
        if nid is None:
            nid = len(nodes)
            node_index[key] = nid
            wk, wr, bk, _ = mk.unpack_board_key(bkey)
            nodes.append({
                "id": nid,
                "is_root": is_root,
                "failed": False,
                "value": val,
                "fen": mk.make_krk_board(wk, wr, bk).fen(),
                "mem": _format_author_play(play),
                "bkey": bkey,
                "play": play,
            })
        else:
            if is_root:
                nodes[nid]["is_root"] = True
            if val is not None:
                nodes[nid]["value"] = val
        return nid

    for wk, wr, bk in starts:
        s_sum = harness.evaluate_start(wk, wr, bk)
        assert s_sum.all_branches_mate and s_sum.failure_flags == 0
        L = s_sum.max_white_moves_mate
        bkey = mk.pack_board_key(wk, wr, bk, False)
        per_start_lines.append({
            "fen": mk.make_krk_board(wk, wr, bk).fen(),
            "succeeds_all_branches": True,
            "L": L,
            "all_mates_authorized": True,
            "failures": [],
            "audits": [],
            "audit_rules": [],
        })
        nid = get_or_add_node(bkey, cmp_mod.AuthorPlay.ordinary(), True, L)
        st0 = kqb.initial_state()
        if (bkey, st0) not in seen_ind:
            seen_ind.add((bkey, st0))
            q.append((bkey, st0, nid))

    emitted_for_nid: set[int] = set()
    while q:
        bkey, st, nid = q.popleft()
        if nid in emitted_for_nid:
            continue
        emitted_for_nid.add(nid)
        wk, wr, bk, _ = mk.unpack_board_key(bkey)
        assert wr is not None
        board = mk.make_krk_board(wk, wr, bk)
        step = kqb.evaluate_white_turn(board, st)
        norm_r = cmp_mod.normalize_ind_rule(step.selecting_rule, st)
        raw_lbl = NORM_TO_AUTHOR_RAW[norm_r]

        for c_idx, cand in enumerate(step.candidates):
            w_uci = cand.move.uci()
            bw = board.copy(stack=False)
            bw.push(cand.move)
            if bw.is_checkmate() or bw.is_stalemate():
                edges.append({
                    "src": nid, "choice": c_idx, "white": w_uci,
                    "black": "-", "target": "-", "label": raw_lbl,
                })
                if bw.is_stalemate():
                    nodes[nid]["failed"] = True
                continue
            for bm in bw.legal_moves:
                bb = bw.copy(stack=False)
                bb.push(bm)
                nwk, nwr, nbk = kqb.get_krk_pieces(bb)
                assert nwr is not None
                nst, _ = kqb.advance_after_black_reply(bb, step.active_state, cand.continuation)
                nst = mk.canonical_method_state(nst)
                nbkey = mk.pack_board_key(nwk, nwr, nbk, False)
                nplay = _ind_to_author_play(nst)
                tgt_id = get_or_add_node(nbkey, nplay, False, 1)
                edges.append({
                    "src": nid, "choice": c_idx, "white": w_uci,
                    "black": bm.uci(), "target": str(tgt_id), "label": raw_lbl,
                })
                if (nbkey, nst) not in seen_ind:
                    seen_ind.add((nbkey, nst))
                    q.append((nbkey, nst, tgt_id))

    header_source: str | None = runtime_id
    header_method: str | None = "KRK quarter-board"
    build_id_override: dict[str, Any] = {}

    if mutate_fn is not None:
        mut = mutate_fn(nodes, edges, per_start_lines)
        if isinstance(mut, dict):
            if "header_source" in mut:
                header_source = mut["header_source"]
            if "header_method" in mut:
                header_method = mut["header_method"]
            if "build_id_override" in mut:
                build_id_override = mut["build_id_override"]

    graph_path = os.path.join(td, "mini-author-graph.tsv")
    lines: list[str] = []
    if header_source is not None:
        lines.append(f"source\t{header_source}")
    if header_method is not None:
        lines.append(f"method\t{header_method}")
    edges_by_src: dict[int, list[dict[str, Any]]] = {}
    for e in edges:
        edges_by_src.setdefault(e["src"], []).append(e)
    for n in nodes:
        val_s = "-" if n["value"] is None else str(n["value"])
        lines.append(
            f"node\t{n['id']}\t{1 if n['is_root'] else 0}\t{1 if n['failed'] else 0}\t{val_s}\t{n['fen']}\t{n['mem']}"
        )
        for e in edges_by_src.get(n["id"], []):
            lines.append(
                f"edge\t{e['src']}\t{e['choice']}\t{e['white']}\t{e['black']}\t{e['target']}\t{e['label']}"
            )
    raw_bytes = ("\n".join(lines) + "\n").encode("utf-8")
    with open(graph_path, "wb") as f:
        f.write(raw_bytes)
    gsha = hashlib.sha256(raw_bytes).hexdigest()

    bi_path = os.path.join(td, "build-identity.json")
    bi_obj = {
        "candidate": "ctrl_commit",
        "runtime": runtime_id,
        "graph_sha256": gsha,
    }
    bi_obj.update(build_id_override)
    with open(bi_path, "w", encoding="utf-8") as f:
        json.dump(bi_obj, f)

    ps_path = os.path.join(td, "per-start.jsonl")
    with open(ps_path, "w", encoding="utf-8") as f:
        for rec in per_start_lines:
            f.write(json.dumps(rec) + "\n")

    return graph_path, bi_path, ps_path


# Four real starts exercising:
# - 1.1 Corner Task A 3-move manoeuvre (quick_from_b1=false)
# - 2.1 Corner Task A 3-move manoeuvre (quick_from_b1=true)
# - Phase 3 3.2 manoeuvre (r2_rook_pending=true) + Phase 4.F fixed lock squares + 5.F2 manoeuvre
# - Phase 4.R fixed lock squares (4.R4/4.R1/4.R2) + 5.R1/5.R2 manoeuvre (finish_pending=true)
# - Phase 2 2.3 tied choice (`d7d8` vs `d7d6`)
CORE_STARTS: list[tuple[int, int, int]] = [
    (chess.A6, chess.B1, chess.A8),  # 1.1 Corner A 3-move
    (chess.A6, chess.B7, chess.A8),  # 2.1 Corner A 3-move (quick_from_b1=true)
    (chess.D6, chess.C6, chess.A7),  # 3.2 manoeuvre -> Phase 4.F -> 5.F2
    (chess.E6, chess.D7, chess.A8),  # Phase 4.R fixed targets -> 5.R1/5.R2
    (chess.C7, chess.D7, chess.A8),  # 2.3 tied choice (`d7d8` and `d7d6`)
]


# ---------------------------------------------------------------------------
# Controls 1..10
# ---------------------------------------------------------------------------

def control_1_positive_clean_match() -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as td:
        gp, bi, ps = build_mini_fixture(CORE_STARTS, td)
        s_all = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=CORE_STARTS, is_full_domain=False,
            summary_path=os.path.join(td, "sum.json"),
            states_jsonl_path=os.path.join(td, "states_all.jsonl"),
            states_mode="all", progress_every=0,
        )
        s_mm = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=CORE_STARTS, is_full_domain=True,
            states_jsonl_path=os.path.join(td, "states_mm.jsonl"),
            states_mode="mismatches", progress_every=0,
        )
        # Subset must NOT claim complete_equivalence; full_domain=True on exact fixture MUST!
        assert s_all["verdict"]["complete_equivalence"] is False
        assert s_mm["verdict"]["complete_equivalence"] is True
        assert s_all["mismatches"]["total_mismatch_events"] == 0
        assert s_all["coverage"]["author_unvisited_nodes"] == 0
        assert s_all["coverage"]["paired_white_states_examined"] > 20
        assert s_all["coverage"]["paired_black_states_compared"] > 20
        assert s_all["states_jsonl_records_written"] > 40
        assert s_mm["states_jsonl_records_written"] == 0
        return {
            "paired_w": s_all["coverage"]["paired_white_states_examined"],
            "paired_b": s_all["coverage"]["paired_black_states_compared"],
            "auth_nodes": s_all["coverage"]["author_total_nodes"],
            "ind_states": s_all["coverage"]["distinct_ind_states_interned"],
        }


def control_2_missing_and_extra_white_choices() -> dict[str, Any]:
    starts = [(chess.C7, chess.D7, chess.A8)]  # 2.3 has d7d8 and d7d6
    with tempfile.TemporaryDirectory() as td:
        # 2a: Drop choice 1 (one of the two 2.3 White moves) on root node 0
        def drop_white(nodes, edges, ps):
            edges[:] = [e for e in edges if not (e["src"] == 0 and e["choice"] == 1)]
        gp, bi, ps = build_mini_fixture(starts, td, mutate_fn=drop_white)
        s_miss = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_miss["mismatches"]["counts_by_kind"].get("missing_white_choice_in_author", 0) == 1
        assert s_miss["coverage"]["unpaired_ind_variants"] == 1
        assert s_miss["verdict"]["complete_equivalence"] is False
        # Surviving common branch must STILL have been traversed!
        assert s_miss["coverage"]["paired_white_states_examined"] >= 3

        # 2b: Add an extra legal White choice (d7d5) on root node 0
        def add_white(nodes, edges, ps):
            edges.append({
                "src": 0, "choice": 99, "white": "d7d5",
                "black": "a8a7", "target": "0", "label": "2.3 Step the rook off the shared line",
            })
        gp2, bi2, ps2 = build_mini_fixture(starts, td, mutate_fn=add_white)
        s_ext = cmp_mod.run_comparison(
            author_graph_path=gp2, build_identity_path=bi2, independent_per_start_path=ps2,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_ext["mismatches"]["counts_by_kind"].get("extra_white_choice_in_author", 0) == 1
        assert s_ext["coverage"]["unpaired_auth_variants"] == 1
        assert s_ext["verdict"]["complete_equivalence"] is False
        return {"missing_caught": True, "extra_caught": True, "common_branch_still_walked": s_miss["coverage"]["paired_white_states_examined"]}


def control_3_omitted_and_extra_black_replies() -> dict[str, Any]:
    starts = [(chess.E6, chess.D7, chess.A8)]  # 4.R4: e6d6, Black has a8b8 (and wait: check >=2 replies on e6/d7/b8!)
    starts = [(chess.E6, chess.D7, chess.B8)]  # After 4.R4 e6d6, Black on b8 has a8 and c8 (2 legal replies!)
    with tempfile.TemporaryDirectory() as td:
        # 3a: Omit one Black reply on root 0
        def drop_black(nodes, edges, ps):
            dropped = False
            new_e = []
            for e in edges:
                if e["src"] == 0 and not dropped:
                    dropped = True
                    continue
                new_e.append(e)
            edges[:] = new_e
        gp, bi, ps = build_mini_fixture(starts, td, mutate_fn=drop_black)
        s_miss = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_miss["mismatches"]["counts_by_kind"].get("missing_black_reply_in_author", 0) == 1
        assert s_miss["coverage"]["unpaired_ind_replies"] == 1
        assert s_miss["coverage"]["paired_black_replies_compared"] >= 1  # remaining reply still walked!

        # 3b: Add an extra bogus Black reply b8b7 on root 0
        def add_black(nodes, edges, ps):
            e0 = next(e for e in edges if e["src"] == 0)
            edges.append({
                "src": 0, "choice": e0["choice"], "white": e0["white"],
                "black": "b8b7", "target": e0["target"], "label": e0["label"],
            })
        gp2, bi2, ps2 = build_mini_fixture(starts, td, mutate_fn=add_black)
        s_ext = cmp_mod.run_comparison(
            author_graph_path=gp2, build_identity_path=bi2, independent_per_start_path=ps2,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_ext["mismatches"]["counts_by_kind"].get("extra_black_reply_in_author", 0) == 1
        assert s_ext["coverage"]["unpaired_auth_replies"] == 1
        return {"omitted_black_caught": True, "extra_black_caught": True}


def control_4_wrong_successor_board_and_dangling_target() -> dict[str, Any]:
    starts = [(chess.A6, chess.B1, chess.A8)]
    with tempfile.TemporaryDirectory() as td:
        # 4a: Point root 0's edge back to node 0 (wrong successor board!)
        def wrong_board(nodes, edges, ps):
            for e in edges:
                if e["src"] == 0:
                    e["target"] = "0"
        gp, bi, ps = build_mini_fixture(starts, td, mutate_fn=wrong_board)
        s_wb = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_wb["mismatches"]["counts_by_kind"].get("successor_board_mismatch", 0) >= 1

        # 4b: Point root 0's edge to dangling node 999999
        def dangling(nodes, edges, ps):
            for e in edges:
                if e["src"] == 0:
                    e["target"] = "999999"
        gp2, bi2, ps2 = build_mini_fixture(starts, td, mutate_fn=dangling)
        s_dg = cmp_mod.run_comparison(
            author_graph_path=gp2, build_identity_path=bi2, independent_per_start_path=ps2,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_dg["mismatches"]["counts_by_kind"].get("graph_structure_dangling_edge_target", 0) >= 1
        assert s_dg["mismatches"]["counts_by_kind"].get("author_missing_or_dangling_successor", 0) >= 1
        return {"wrong_board_caught": True, "dangling_target_caught": True}


def control_5_wrong_successor_memory_manoeuvres_and_phase4() -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as td:
        # 5a: Corrupt r2_rook_pending: true -> false on 3.2 manoeuvre node
        def bad_r2(nodes, edges, ps):
            hit = False
            for n in nodes:
                if "r2_rook_pending: true" in n["mem"]:
                    n["mem"] = n["mem"].replace("r2_rook_pending: true", "r2_rook_pending: false")
                    hit = True
            assert hit
        gp, bi, ps = build_mini_fixture([(chess.D6, chess.C6, chess.A7)], td, mutate_fn=bad_r2)
        s_r2 = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=[(chess.D6, chess.C6, chess.A7)], is_full_domain=True, progress_every=0,
        )
        assert s_r2["mismatches"]["counts_by_kind"].get("successor_memory_mismatch", 0) >= 1
        assert s_r2["mismatches"]["counts_by_kind"].get("memory_mismatch", 0) >= 1

        # 5b: Corrupt quick_from_b1: true -> false on 2.1 Corner task
        def bad_b1(nodes, edges, ps):
            hit = False
            for n in nodes:
                if "quick_from_b1: true" in n["mem"]:
                    n["mem"] = n["mem"].replace("quick_from_b1: true", "quick_from_b1: false")
                    hit = True
            assert hit
        gp2, bi2, ps2 = build_mini_fixture([(chess.A6, chess.B7, chess.A8)], td, mutate_fn=bad_b1)
        s_b1 = cmp_mod.run_comparison(
            author_graph_path=gp2, build_identity_path=bi2, independent_per_start_path=ps2,
            expected_starts=[(chess.A6, chess.B7, chess.A8)], is_full_domain=True, progress_every=0,
        )
        assert s_b1["mismatches"]["counts_by_kind"].get("successor_memory_mismatch", 0) >= 1

        # 5c: Corrupt finish_pending: true -> false on 5.R2 post-wait node
        def bad_fin(nodes, edges, ps):
            hit = False
            for n in nodes:
                if "finish_pending: true" in n["mem"]:
                    n["mem"] = n["mem"].replace("finish_pending: true", "finish_pending: false")
                    hit = True
            assert hit
        gp3, bi3, ps3 = build_mini_fixture([(chess.B6, chess.C7, chess.B8)], td, mutate_fn=bad_fin)
        s_fin = cmp_mod.run_comparison(
            author_graph_path=gp3, build_identity_path=bi3, independent_per_start_path=ps3,
            expected_starts=[(chess.B6, chess.C7, chess.B8)], is_full_domain=True, progress_every=0,
        )
        assert s_fin["mismatches"]["counts_by_kind"].get("successor_memory_mismatch", 0) >= 1

        # 5d: Phase 4 fixed-target memory mismatch via wrapper selector injecting wrong king_lock_sq!
        class BadPhase4LockSelector(cmp_mod.FrozenIndependentSelector):
            name = "bad_p4_lock_ctrl"
            def advance_after_black_reply(self, board_after_black, active_state, cont):
                nst, mm = super().advance_after_black_reply(board_after_black, active_state, cont)
                if nst.phase4_branch == "R" and nst.king_lock_sq == chess.B6:
                    # Corrupt remembered king_lock_sq to C6!
                    nst = kqb.MethodState(
                        mode=nst.mode, phase=nst.phase, rule=nst.rule,
                        phase4_branch="R", rook_lock_sq=nst.rook_lock_sq, king_lock_sq=chess.C6,
                    )
                return nst, mm

        gp4, bi4, ps4 = build_mini_fixture([(chess.E6, chess.D7, chess.A8)], td)
        s_p4 = cmp_mod.run_comparison(
            author_graph_path=gp4, build_identity_path=bi4, independent_per_start_path=ps4,
            expected_starts=[(chess.E6, chess.D7, chess.A8)], is_full_domain=True,
            ind_selector=BadPhase4LockSelector(), progress_every=0,
        )
        assert s_p4["mismatches"]["counts_by_kind"].get("successor_memory_mismatch", 0) >= 1
        assert s_p4["mismatches"]["counts_by_kind"].get("memory_mismatch", 0) >= 1
        return {"r2_caught": True, "quick_b1_caught": True, "finish_caught": True, "phase4_lock_caught": True}


def control_6_domain_roots_unreachable_and_root_L() -> dict[str, Any]:
    starts = [(chess.A6, chess.B1, chess.A8), (chess.B6, chess.C7, chess.B8)]
    with tempfile.TemporaryDirectory() as td:
        # 6a: Missing author root + extra author root + unreachable author node + wrong root L(s)
        def mutate_all(nodes, edges, ps):
            # Mark second root as non-root -> missing_author_root!
            for n in nodes:
                if n["fen"] == mk.make_krk_board(chess.B6, chess.C7, chess.B8).fen():
                    n["is_root"] = False
            # Corrupt first root value by +1 -> root_L_mismatch!
            nodes[0]["value"] = (nodes[0]["value"] or 0) + 1
            # Append an extra root not in expected_starts
            extra_id = len(nodes)
            nodes.append({
                "id": extra_id, "is_root": True, "failed": False, "value": 1,
                "fen": "k7/2R5/1K6/8/8/8/8/8 w - - 0 1",
                "mem": _format_author_play(cmp_mod.AuthorPlay.ordinary()),
            })
            # Append an unreachable orphan node (is_root=False, no incoming edges)
            orphan_id = len(nodes)
            nodes.append({
                "id": orphan_id, "is_root": False, "failed": False, "value": 1,
                "fen": "7k/5R2/6K1/8/8/8/8/8 w - - 0 1",
                "mem": _format_author_play(cmp_mod.AuthorPlay.ordinary()),
            })
        gp, bi, ps = build_mini_fixture(starts, td, mutate_fn=mutate_all)
        s = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        c = s["mismatches"]["counts_by_kind"]
        assert c.get("missing_author_root", 0) == 1
        assert c.get("extra_author_root", 0) == 1
        assert c.get("root_L_mismatch", 0) == 1
        assert c.get("author_unreachable_node", 0) >= 1
        assert s["coverage"]["author_unvisited_nodes"] >= 2
        assert s["verdict"]["complete_equivalence"] is False
        return {"missing_root": 1, "extra_root": 1, "root_L_mismatch": 1, "unreachable_caught": c["author_unreachable_node"]}


def control_7_source_identity_checks() -> dict[str, Any]:
    starts = [(chess.A6, chess.B1, chess.A8)]
    with tempfile.TemporaryDirectory() as td:
        # 7a: Wrong runtime string
        gp, bi, ps = build_mini_fixture(starts, td, mutate_fn=lambda n, e, p: {"build_id_override": {"runtime": "WRONG_RT"}})
        s_rt = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_rt["source_identity"]["verified"] is False
        assert s_rt["mismatches"]["counts_by_kind"].get("source_identity_mismatch", 0) >= 1

        # 7b: Wrong graph_sha256
        gp2, bi2, ps2 = build_mini_fixture(starts, td, mutate_fn=lambda n, e, p: {"build_id_override": {"graph_sha256": "0" * 64}})
        s_sha = cmp_mod.run_comparison(
            author_graph_path=gp2, build_identity_path=bi2, independent_per_start_path=ps2,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_sha["source_identity"]["verified"] is False

        # 7c: Missing source header line
        gp3, bi3, ps3 = build_mini_fixture(starts, td, mutate_fn=lambda n, e, p: {"header_source": None})
        s_ms = cmp_mod.run_comparison(
            author_graph_path=gp3, build_identity_path=bi3, independent_per_start_path=ps3,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_ms["source_identity"]["verified"] is False
        assert s_ms["verdict"]["complete_equivalence"] is False
        return {"wrong_runtime_caught": True, "wrong_sha_caught": True, "missing_source_caught": True}


def control_8_terminal_inconsistencies() -> dict[str, Any]:
    starts = [(chess.B6, chess.C7, chess.A8)]  # 5.R1 immediate checkmate c7c8!
    with tempfile.TemporaryDirectory() as td:
        # 8a: Replace checkmate terminal edge `- -` with a bogus non-terminal edge
        def non_term_mate(nodes, edges, ps):
            edges[0]["black"] = "a8b8"
            edges[0]["target"] = "0"
        gp, bi, ps = build_mini_fixture(starts, td, mutate_fn=non_term_mate)
        s_tm = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_tm["mismatches"]["counts_by_kind"].get("terminal_mismatch", 0) == 1

        # 8b: Flip failed=1 on valid mating root
        def flip_failed(nodes, edges, ps):
            nodes[0]["failed"] = True
        gp2, bi2, ps2 = build_mini_fixture(starts, td, mutate_fn=flip_failed)
        s_fl = cmp_mod.run_comparison(
            author_graph_path=gp2, build_identity_path=bi2, independent_per_start_path=ps2,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s_fl["mismatches"]["counts_by_kind"].get("node_failed_flag_mismatch", 0) == 1
        assert s_fl["mismatches"]["counts_by_kind"].get("author_terminal_inconsistency", 0) == 1

        # 8c: Rook-capture terminal inconsistency (Black captures rook b5b7 -> a8b7, author points to non-null target 0!)
        class HangRookSel(cmp_mod.FrozenIndependentSelector):
            name = "hang_rook_ctrl"
            def evaluate_white_turn(self, board, state):
                cm = kqb.CandidateMove(chess.Move.from_uci("b5b7"), kqb.Continuation("after_black_continue_rule", "to 1.1", target_rule="1.1"))
                return kqb.StepResult(board.fen(), state, state, "1.4", False, (cm,))

        ord_s = _format_author_play(cmp_mod.AuthorPlay.ordinary())
        raw_rc = (
            "source\trc_rt\nmethod\tKRK quarter-board\n"
            f"node\t0\t1\t1\t-\tk7/8/8/1R6/3K4/8/8/8 w - - 0 1\t{ord_s}\n"
            "edge\t0\t0\tb5b7\ta8b7\t0\t1.4 Prepare the connection\n"
        ).encode("utf-8")
        gp3 = os.path.join(td, "rc.tsv")
        with open(gp3, "wb") as f:
            f.write(raw_rc)
        bi3 = os.path.join(td, "rc_bi.json")
        with open(bi3, "w", encoding="utf-8") as f:
            json.dump({"runtime": "rc_rt", "graph_sha256": hashlib.sha256(raw_rc).hexdigest()}, f)
        ps3 = os.path.join(td, "rc_ps.jsonl")
        with open(ps3, "w", encoding="utf-8") as f:
            f.write(json.dumps({"fen": "k7/8/8/1R6/3K4/8/8/8 w - - 0 1", "succeeds_all_branches": False, "L": None}) + "\n")
        s_rc = cmp_mod.run_comparison(
            author_graph_path=gp3, build_identity_path=bi3, independent_per_start_path=ps3,
            expected_starts=[(chess.D4, chess.B5, chess.A8)], is_full_domain=True,
            ind_selector=HangRookSel(), progress_every=0,
        )
        assert s_rc["mismatches"]["counts_by_kind"].get("successor_terminal_mismatch", 0) == 1
        return {"terminal_mismatch_caught": True, "failed_flag_inconsistency_caught": True, "rook_capture_terminal_caught": True}


def control_9_identical_move_different_memory_variants() -> dict[str, Any]:
    """Verify 1-to-1 matching of identical-UCI / different-memory variants (never collapsing to matching[0])."""
    # Start: (b6, c7, b8). Control independent selector emits TWO variants of `c7c6`:
    #   Variant 0 -> manoeuvre 5.R2#2 (matches author finish_pending=true)
    #   Variant 1 -> ordinary continue_rule 5.R1 (matches author ordinary Play)
    # From post-Black (b6, c6, a8):
    #   In 5.R2#2: c6c8# (5.R2(2))
    #   In ordinary (3x2 cage a6..c8): frozen selector runs 3.1 -> c6c7 etc., OR keep both mating in 1 move!
    class DupUciSelector(cmp_mod.FrozenIndependentSelector):
        name = "dup_uci_ctrl"
        def evaluate_white_turn(self, board, state):
            wk, wr, bk = kqb.get_krk_pieces(board)
            if (wk, wr, bk) == (chess.B6, chess.C7, chess.B8):
                c0 = kqb.CandidateMove(
                    move=chess.Move.from_uci("c7c6"),
                    continuation=kqb.Continuation("after_black_manoeuvre", "to 5.R2#2", manoeuvre="5.R2", manoeuvre_step=2),
                )
                c1 = kqb.CandidateMove(
                    move=chess.Move.from_uci("c7c6"),
                    continuation=kqb.Continuation("after_black_continue_rule", "to 2.1", target_rule="2.1"),
                )
                return kqb.StepResult(board.fen(), state, state, "5.R2.1", False, (c0, c1))
            if (wk, wr, bk) == (chess.B6, chess.C6, chess.A8):
                if state.mode == "manoeuvre" and state.manoeuvre == "5.R2":
                    cm = kqb.CandidateMove(chess.Move.from_uci("c6c8"), kqb.Continuation("expect_mate", "That is mate."))
                    return kqb.StepResult(board.fen(), state, state, "5.R2.2", True, (cm,))
                else:
                    cm = kqb.CandidateMove(chess.Move.from_uci("c6c8"), kqb.Continuation("expect_mate", "That is mate."))
                    return kqb.StepResult(board.fen(), state, state, "5.R1", True, (cm,))
            return super().evaluate_white_turn(board, state)

    def write_dup_graph(td: str, variant1_mode: str) -> tuple[str, str, str]:
        # variant1_mode: "match" | "wrong_mem" | "omitted"
        ord_s = _format_author_play(cmp_mod.AuthorPlay.ordinary())
        fin_s = _format_author_play(cmp_mod.AuthorPlay(False, 0, False, True, False))
        bad_s = _format_author_play(cmp_mod.AuthorPlay(False, 0, True, False, False))  # r2_rook_pending=true!
        lines = [
            "source\tdup_rt",
            "method\tKRK quarter-board",
            f"node\t0\t1\t0\t2\t1k6/2R5/1K6/8/8/8/8/8 w - - 0 1\t{ord_s}",
            "edge\t0\t0\tc7c6\tb8a8\t1\t5.R2 Rook waiting move",
        ]
        if variant1_mode in ("match", "wrong_mem"):
            lines.append("edge\t0\t1\tc7c6\tb8a8\t2\t5.R2 Rook waiting move")
        lines.extend([
            f"node\t1\t0\t0\t1\tk7/8/1KR5/8/8/8/8/8 w - - 0 1\t{fin_s}",
            "edge\t1\t0\tc6c8\t-\t-\t5.R2(2) Rank mate",
        ])
        if variant1_mode == "match":
            lines.extend([
                f"node\t2\t0\t0\t1\tk7/8/1KR5/8/8/8/8/8 w - - 0 1\t{ord_s}",
                "edge\t2\t0\tc6c8\t-\t-\t5.R1 Mate",
            ])
        elif variant1_mode == "wrong_mem":
            lines.extend([
                f"node\t2\t0\t0\t1\tk7/8/1KR5/8/8/8/8/8 w - - 0 1\t{bad_s}",
                "edge\t2\t0\tc6c8\t-\t-\t5.R1 Mate",
            ])
        raw = ("\n".join(lines) + "\n").encode("utf-8")
        gp = os.path.join(td, f"dup_{variant1_mode}.tsv")
        with open(gp, "wb") as f:
            f.write(raw)
        bi = os.path.join(td, f"bi_{variant1_mode}.json")
        with open(bi, "w", encoding="utf-8") as f:
            json.dump({"runtime": "dup_rt", "graph_sha256": hashlib.sha256(raw).hexdigest()}, f)
        ps = os.path.join(td, f"ps_{variant1_mode}.jsonl")
        with open(ps, "w", encoding="utf-8") as f:
            f.write(json.dumps({"fen": "1k6/2R5/1K6/8/8/8/8/8 w - - 0 1", "succeeds_all_branches": True, "L": 2}) + "\n")
        return gp, bi, ps

    starts = [(chess.B6, chess.C7, chess.B8)]
    sel = DupUciSelector()
    with tempfile.TemporaryDirectory() as td:
        # 9a: Both identical-UCI variants match 1-to-1!
        gp, bi, ps = write_dup_graph(td, "match")
        s_ok = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=starts, is_full_domain=True, ind_selector=sel, progress_every=0,
        )
        # Note: node 2 has ind_state=continue_rule(3.1) on 3x3 cage (a6..c8), board_phase=3 -> semantic memory matches ordinary!
        assert s_ok["verdict"]["complete_equivalence"] is True, f"Expected match in 9a, got {s_ok['mismatches']}"
        assert s_ok["coverage"]["paired_white_variants_compared"] == 4  # 2 at root + 1 at node1 + 1 at node2

        # 9b: Second identical-UCI variant has WRONG memory (r2_rook_pending instead of ordinary)!
        gp2, bi2, ps2 = write_dup_graph(td, "wrong_mem")
        s_bad = cmp_mod.run_comparison(
            author_graph_path=gp2, build_identity_path=bi2, independent_per_start_path=ps2,
            expected_starts=starts, is_full_domain=True, ind_selector=sel, progress_every=0,
        )
        assert s_bad["mismatches"]["counts_by_kind"].get("successor_memory_mismatch", 0) == 1
        assert s_bad["mismatches"]["counts_by_kind"].get("memory_mismatch", 0) == 1
        assert s_bad["verdict"]["complete_equivalence"] is False

        # 9c: Author omits second identical-UCI variant!
        gp3, bi3, ps3 = write_dup_graph(td, "omitted")
        s_om = cmp_mod.run_comparison(
            author_graph_path=gp3, build_identity_path=bi3, independent_per_start_path=ps3,
            expected_starts=starts, is_full_domain=True, ind_selector=sel, progress_every=0,
        )
        assert s_om["mismatches"]["counts_by_kind"].get("unmatched_duplicate_uci_variant_ind", 0) == 1
        assert s_om["coverage"]["unpaired_ind_variants"] == 1
        return {"both_matched": True, "wrong_mem_on_dup_caught": True, "omitted_dup_caught": True}


def control_10_coverage_continues_past_label_mismatch() -> dict[str, Any]:
    starts = [(chess.E6, chess.D7, chess.A8)]
    with tempfile.TemporaryDirectory() as td:
        def wrong_label(nodes, edges, ps):
            for e in edges:
                if e["src"] == 0:
                    e["label"] = "4.R3 King backward step to force shrinking"
        gp, bi, ps = build_mini_fixture(starts, td, mutate_fn=wrong_label)
        s = cmp_mod.run_comparison(
            author_graph_path=gp, build_identity_path=bi, independent_per_start_path=ps,
            expected_starts=starts, is_full_domain=True, progress_every=0,
        )
        assert s["mismatches"]["counts_by_kind"].get("rule_label_mismatch", 0) == 1
        assert s["coverage"]["author_unvisited_nodes"] == 0, "Must keep traversing descendants after label mismatch!"
        assert s["coverage"]["paired_white_states_examined"] == s["coverage"]["author_total_nodes"]
        assert s["verdict"]["complete_equivalence"] is False
        return {"label_mismatch_caught": True, "full_descendants_traversed": s["coverage"]["paired_white_states_examined"]}


def main() -> None:
    controls = [
        ("Control 1: Positive clean match (Corner 1.1/2.1, 3.2, Phase 4.R/4.F fixed locks, 5.R2/5.F2, 2.3)", control_1_positive_clean_match),
        ("Control 2: Missing & extra White choices (still traverses common branch)", control_2_missing_and_extra_white_choices),
        ("Control 3: Omitted & extra Black replies (still traverses remaining replies)", control_3_omitted_and_extra_black_replies),
        ("Control 4: Wrong successor board & dangling edge target", control_4_wrong_successor_board_and_dangling_target),
        ("Control 5: Wrong successor memory (3.2, Corner 2.1 origin, 5.R2, Phase 4 fixed locks)", control_5_wrong_successor_memory_manoeuvres_and_phase4),
        ("Control 6: Missing/extra roots, unreachable author node, and root L(s) mismatch", control_6_domain_roots_unreachable_and_root_L),
        ("Control 7: Wrong runtime ID, wrong graph SHA-256, and missing source header", control_7_source_identity_checks),
        ("Control 8: Terminal inconsistencies (mate vs non-terminal & failed flag mismatch)", control_8_terminal_inconsistencies),
        ("Control 9: Identical-move / different-memory variants (match, wrong mem, omitted)", control_9_identical_move_different_memory_variants),
        ("Control 10: Coverage continues through descendants after rule-label discrepancy", control_10_coverage_continues_past_label_mismatch),
    ]
    print("=== Running Author-Comparison Control Suite ===")
    for label, fn in controls:
        res = fn()
        print(f"[PASS] {label} -> {res}")
    print(f"=== ALL {len(controls)} COMPARISON CONTROLS PASSED ===")


if __name__ == "__main__":
    main()
