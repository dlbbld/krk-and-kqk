#!/usr/bin/env python3
"""Revised complete state-graph comparator (v2) with supplemental frozen-selector audit.

Preserves `/work/comparison.py` untouched. Extends the paired traversal to audit the
UNCHANGED frozen independent selector (`/work/krk_quarter_board.py`) at every distinct
reached independent `(board, canonical_method_state)` state:
  - collects every non-empty `step.diagnostics` entry with FEN, memory, candidates,
    and a reproducible reaching witness line from a legal start;
  - explicitly counts every reached `3.4` state with candidate cardinality 0, 1, 2,
    or >2, retaining full witness details for any `3.4` state with cardinality != 2;
  - retains per-rule invocation counts and candidate-cardinality distributions across
    all rules to substantiate reachability;
  - reports behavioral equivalence (independent vs. author) and the supplemental
    independent instruction-audit verdict SEPARATELY so matching implementations
    never mask a wording or instruction-obligation failure.
"""

from __future__ import annotations

import argparse
from collections import Counter, OrderedDict, deque
from datetime import datetime, timezone
import json
import os
import resource
import sys
import time
from typing import Any

import chess

import comparison as base_cmp
import krk_quarter_board as kqb
import measure_krk as mk


def _reconstruct_reaching_line(
    target_pk: tuple[int, int, int],
    parent_map: dict[tuple[int, int, int], tuple[tuple[int, int, int], str, str] | None],
) -> dict[str, Any]:
    """Reconstruct a concrete reaching line from a legal start to `target_pk`."""
    rev_steps: list[tuple[tuple[int, int, int], str, str]] = []
    cur = target_pk
    while True:
        par = parent_map.get(cur)
        if par is None:
            break
        prev_pk, w_uci, b_uci = par
        rev_steps.append((prev_pk, w_uci, b_uci))
        cur = prev_pk
    rev_steps.reverse()

    start_wk, start_wr, start_bk, _ = mk.unpack_board_key(cur[0])
    start_fen = mk.make_krk_board(start_wk, start_wr, start_bk, chess.WHITE).fen()
    moves = [{"white": w, "black": b} for _, w, b in rev_steps]
    return {"start_fen": start_fen, "plies_from_start": 2 * len(moves), "moves": moves}


def run_comparison_v2(
    *,
    author_graph_path: str,
    build_identity_path: str | None = None,
    independent_per_start_path: str | None = None,
    expected_starts: list[tuple[int, int, int]] | None = None,
    is_full_domain: bool = True,
    ind_selector: base_cmp.IndSelectorProtocol | None = None,
    summary_path: str | None = None,
    states_jsonl_path: str | None = None,
    states_mode: str = "mismatches",
    log_path: str | None = None,
    progress_every: int = 25000,
    max_audit_witnesses: int = 50,
    command_str: str = "",
    regenerate_full_states_cmd: str = "",
) -> dict[str, Any]:
    """Run full paired comparison plus supplemental audit of frozen independent selector."""
    if ind_selector is None:
        ind_selector = base_cmp.FrozenIndependentSelector()
    if expected_starts is None:
        expected_starts = mk.enumerate_legal_krk_starts()

    start_utc = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()

    log_fp = open(log_path, "w", encoding="utf-8") if log_path else None
    states_fp = open(states_jsonl_path, "w", encoding="utf-8") if states_jsonl_path else None

    def emit(msg: str) -> None:
        print(msg, flush=True)
        if log_fp is not None:
            log_fp.write(msg + "\n")
            log_fp.flush()

    try:
        emit(f"[{start_utc}] [comparison_v2] Loading author graph from {author_graph_path}...")
        agraph = base_cmp.load_author_graph(author_graph_path)
        emit(
            f"Loaded author graph: nodes={len(agraph.nodes)}, roots={sum(len(v) for v in agraph.root_ids_by_bkey.values())}, "
            f"source={agraph.source_runtime}, method={agraph.method_name}, uncompressed_sha256={agraph.uncompressed_sha256}"
        )

        # 1. Source identity verification
        source_identity_issues: list[str] = []
        build_id_obj: dict[str, Any] | None = None
        if not agraph.source_runtime:
            source_identity_issues.append("missing_source_runtime_header")
        if agraph.method_name != "KRK quarter-board":
            source_identity_issues.append(f"unexpected_method_name:{agraph.method_name}")
        if build_identity_path is not None:
            if not os.path.exists(build_identity_path):
                source_identity_issues.append(f"missing_build_identity_file:{build_identity_path}")
            else:
                with open(build_identity_path, "r", encoding="utf-8") as bf:
                    build_id_obj = json.load(bf)
                exp_rt = build_id_obj.get("runtime")
                exp_gsha = build_id_obj.get("graph_sha256")
                if not exp_rt or agraph.source_runtime != exp_rt:
                    source_identity_issues.append(
                        f"source_runtime_mismatch:graph={agraph.source_runtime} vs build_identity={exp_rt}"
                    )
                if not exp_gsha or agraph.uncompressed_sha256 != exp_gsha:
                    source_identity_issues.append(
                        f"graph_sha256_mismatch:graph={agraph.uncompressed_sha256} vs build_identity={exp_gsha}"
                    )
        else:
            source_identity_issues.append("build_identity_not_supplied")
        source_identity_verified = len(source_identity_issues) == 0

        # 2. Mismatch tracking
        mismatch_counts: Counter[str] = Counter()
        sample_mismatches: dict[str, list[dict[str, Any]]] = {}

        def record_mismatch(kind: str, detail: dict[str, Any]) -> None:
            mismatch_counts[kind] += 1
            lst = sample_mismatches.setdefault(kind, [])
            if len(lst) < 20:
                lst.append(detail)

        for skind, sdetails in agraph.structural_issues.items():
            for d in sdetails:
                record_mismatch(f"graph_structure_{skind}", {"detail": d})
        for sissue in source_identity_issues:
            record_mismatch("source_identity_mismatch", {"detail": sissue})

        # 3. Legal domain completeness & root correspondence
        expected_bkeys: dict[int, tuple[int, int, int]] = {
            mk.pack_board_key(wk, wr, bk, False): (wk, wr, bk) for wk, wr, bk in expected_starts
        }
        author_root_bkeys = set(agraph.root_ids_by_bkey.keys())

        missing_author_roots = sorted(set(expected_bkeys.keys()) - author_root_bkeys)
        extra_author_roots = sorted(author_root_bkeys - set(expected_bkeys.keys()))
        duplicate_author_roots = [bk for bk, nids in agraph.root_ids_by_bkey.items() if len(nids) > 1]

        for bkey in missing_author_roots:
            wk, wr, bk = expected_bkeys[bkey]
            record_mismatch("missing_author_root", {"fen": mk.make_krk_board(wk, wr, bk).fen()})
        for bkey in extra_author_roots:
            nids = agraph.root_ids_by_bkey[bkey]
            record_mismatch("extra_author_root", {"node_ids": nids, "fen": agraph.nodes[nids[0]].fen})
        for bkey in duplicate_author_roots:
            nids = agraph.root_ids_by_bkey[bkey]
            record_mismatch("duplicate_author_root", {"node_ids": nids, "fen": agraph.nodes[nids[0]].fen})

        # 4. Root L(s) comparison against independent per-start records
        ind_per_start: dict[int, tuple[bool, int | None, str]] = {}
        root_L_stats: dict[str, Any] = {
            "checked": False,
            "roots_compared": 0,
            "roots_matched": 0,
            "roots_mismatched": 0,
            "ind_sum_L": 0,
            "auth_sum_L": 0,
            "ind_max_L": None,
            "auth_max_L": None,
            "ind_succeeding": 0,
            "auth_succeeding": 0,
        }
        if independent_per_start_path is not None:
            emit(f"Loading independent per-start records from {independent_per_start_path}...")
            with base_cmp._open_maybe_gz(independent_per_start_path) as pf:
                for raw_line in pf:
                    rec = json.loads(raw_line.decode("utf-8"))
                    b = chess.Board(rec["fen"])
                    wk, wr, bk = kqb.get_krk_pieces(b)
                    bkey = mk.pack_board_key(wk, wr, bk, False)
                    ind_per_start[bkey] = (bool(rec["succeeds_all_branches"]), rec["L"], rec["fen"])

            root_L_stats["checked"] = True
            missing_ind_roots = set(expected_bkeys.keys()) - set(ind_per_start.keys())
            extra_ind_roots = set(ind_per_start.keys()) - set(expected_bkeys.keys())
            for bkey in sorted(missing_ind_roots):
                wk, wr, bk = expected_bkeys[bkey]
                record_mismatch("missing_independent_per_start_root", {"fen": mk.make_krk_board(wk, wr, bk).fen()})
            for bkey in sorted(extra_ind_roots):
                record_mismatch("extra_independent_per_start_root", {"fen": ind_per_start[bkey][2]})

            for bkey, (wk, wr, bk) in expected_bkeys.items():
                if bkey not in ind_per_start or bkey not in agraph.root_ids_by_bkey:
                    continue
                ind_ok, ind_L, fen = ind_per_start[bkey]
                anode = agraph.nodes[agraph.root_ids_by_bkey[bkey][0]]
                auth_ok = (not anode.failed) and (anode.value is not None)
                auth_L = anode.value if auth_ok else None
                root_L_stats["roots_compared"] += 1
                if ind_ok and ind_L is not None:
                    root_L_stats["ind_succeeding"] += 1
                    root_L_stats["ind_sum_L"] += ind_L
                    if root_L_stats["ind_max_L"] is None or ind_L > root_L_stats["ind_max_L"]:
                        root_L_stats["ind_max_L"] = ind_L
                if auth_ok and auth_L is not None:
                    root_L_stats["auth_succeeding"] += 1
                    root_L_stats["auth_sum_L"] += auth_L
                    if root_L_stats["auth_max_L"] is None or auth_L > root_L_stats["auth_max_L"]:
                        root_L_stats["auth_max_L"] = auth_L
                if ind_ok == auth_ok and ind_L == auth_L:
                    root_L_stats["roots_matched"] += 1
                else:
                    root_L_stats["roots_mismatched"] += 1
                    record_mismatch("root_L_mismatch", {
                        "fen": fen,
                        "ind_succeeds": ind_ok,
                        "ind_L": ind_L,
                        "auth_succeeds": auth_ok,
                        "auth_L": auth_L,
                        "auth_node_id": anode.node_id,
                    })

        # 5. Full paired BFS + Supplemental audit of every distinct reached independent state
        init_ind_state = mk.canonical_method_state(ind_selector.initial_state())
        ind_state_to_id: dict[kqb.MethodState, int] = {init_ind_state: 0}
        id_to_ind_state: list[kqb.MethodState] = [init_ind_state]

        def intern_ind_state(st: kqb.MethodState) -> int:
            cst = mk.canonical_method_state(st)
            sid = ind_state_to_id.get(cst)
            if sid is None:
                sid = len(id_to_ind_state)
                ind_state_to_id[cst] = sid
                id_to_ind_state.append(cst)
            return sid

        ind_eval_cache: OrderedDict[tuple[int, int], tuple[kqb.StepResult, list[base_cmp.IndVariantInfo]]] = OrderedDict()
        max_ind_eval_cache = 50_000

        def get_ind_eval(bkey: int, wk: int, wr: int, bk: int, ind_sid: int) -> tuple[kqb.StepResult, list[base_cmp.IndVariantInfo]]:
            ck = (bkey, ind_sid)
            cached = ind_eval_cache.get(ck)
            if cached is not None:
                ind_eval_cache.move_to_end(ck)
                return cached
            st = id_to_ind_state[ind_sid]
            board = mk.make_krk_board(wk, wr, bk, chess.WHITE)
            step = ind_selector.evaluate_white_turn(board, st)
            legal_w = set(board.legal_moves)
            variants: list[base_cmp.IndVariantInfo] = []
            if step.instruction_gap is None:
                norm_r = base_cmp.normalize_ind_rule(step.selecting_rule, st)
                for idx, cand in enumerate(step.candidates):
                    w_uci = cand.move.uci()
                    if cand.move not in legal_w:
                        variants.append(base_cmp.IndVariantInfo(
                            idx=idx, white_uci=w_uci, raw_rule=step.selecting_rule, norm_rule=norm_r,
                            cont_kind=cand.continuation.kind, cont_desc=cand.continuation.description,
                            illegal=True, is_checkmate=False, is_stalemate=False,
                            post_white_fen=board.fen(), replies={},
                        ))
                        continue
                    bw = board.copy(stack=False)
                    bw.push(cand.move)
                    is_cm = bw.is_checkmate()
                    is_sm = bw.is_stalemate()
                    reps: dict[str, tuple[bool, tuple[int, int, int] | None, kqb.MethodState | None, tuple[str, ...]]] = {}
                    if not is_cm and not is_sm:
                        for bm in bw.legal_moves:
                            bb = bw.copy(stack=False)
                            bb.push(bm)
                            nwk, nwr, nbk = kqb.get_krk_pieces(bb)
                            if nwr is None:
                                reps[bm.uci()] = (True, None, None, ("rook_captured",))
                            else:
                                nst, pmm = ind_selector.advance_after_black_reply(bb, step.active_state, cand.continuation)
                                reps[bm.uci()] = (False, (nwk, nwr, nbk), mk.canonical_method_state(nst), pmm)
                    variants.append(base_cmp.IndVariantInfo(
                        idx=idx, white_uci=w_uci, raw_rule=step.selecting_rule, norm_rule=norm_r,
                        cont_kind=cand.continuation.kind, cont_desc=cand.continuation.description,
                        illegal=False, is_checkmate=is_cm, is_stalemate=is_sm,
                        post_white_fen=bw.fen(), replies=reps,
                    ))
            res_tuple = (step, variants)
            if len(ind_eval_cache) >= max_ind_eval_cache:
                ind_eval_cache.popitem(last=False)
            ind_eval_cache[ck] = res_tuple
            return res_tuple

        visited_paired: set[tuple[int, int, int]] = set()
        parent_map: dict[tuple[int, int, int], tuple[tuple[int, int, int], str, str] | None] = {}
        visited_auth_nodes: set[int] = set()
        visited_ind_nodes: set[tuple[int, int]] = set()
        queue: deque[tuple[int, int, int]] = deque()

        # Supplemental frozen-selector audit accumulators (counted once per distinct reached (bkey, ind_sid)!)
        audited_ind_nodes: set[tuple[int, int]] = set()
        per_rule_invocations: Counter[str] = Counter()
        per_rule_card_dist: dict[str, Counter[int]] = {}
        per_rule_star_claimed: dict[str, bool] = {}
        supplemental_star_violations = 0
        supplemental_instruction_gaps = 0
        states_with_any_diagnostic = 0
        diagnostic_message_counts: Counter[str] = Counter()
        diagnostic_prefix_counts: Counter[str] = Counter()
        diagnostic_witnesses: list[dict[str, Any]] = []

        rule_3_4_buckets: dict[str, int] = {"0": 0, "1": 0, "2": 0, ">2": 0}
        rule_3_4_total = 0
        rule_3_4_non2_witnesses: list[dict[str, Any]] = []

        def audit_ind_state_once(
            pk: tuple[int, int, int],
            fen: str,
            ind_st: kqb.MethodState,
            ind_step: kqb.StepResult,
        ) -> None:
            nonlocal supplemental_star_violations, supplemental_instruction_gaps
            nonlocal states_with_any_diagnostic, rule_3_4_total
            ik = (pk[0], pk[1])
            if ik in audited_ind_nodes:
                return
            audited_ind_nodes.add(ik)

            rid = ind_step.selecting_rule
            ncands = len(ind_step.candidates)
            per_rule_invocations[rid] += 1
            per_rule_card_dist.setdefault(rid, Counter())[ncands] += 1
            per_rule_star_claimed[rid] = ind_step.single_move_claimed

            if ind_step.star_violation:
                supplemental_star_violations += 1
            if ind_step.instruction_gap is not None:
                supplemental_instruction_gaps += 1

            # Audit step.diagnostics
            if ind_step.diagnostics:
                states_with_any_diagnostic += 1
                for dmsg in ind_step.diagnostics:
                    diagnostic_message_counts[dmsg] += 1
                    pref = dmsg.split(":", 1)[0] if ":" in dmsg else dmsg
                    diagnostic_prefix_counts[pref] += 1
                if len(diagnostic_witnesses) < max_audit_witnesses:
                    diagnostic_witnesses.append({
                        "fen": fen,
                        "ind_state": ind_st.summary(),
                        "active_state": ind_step.active_state.summary(),
                        "selecting_rule": rid,
                        "candidates": [c.move.uci() for c in ind_step.candidates],
                        "diagnostics": list(ind_step.diagnostics),
                        "instruction_gap": ind_step.instruction_gap,
                        "reaching_line": _reconstruct_reaching_line(pk, parent_map),
                    })

            # Explicit Rule 3.4 cardinality audit
            if rid == "3.4":
                rule_3_4_total += 1
                if ncands == 0:
                    rule_3_4_buckets["0"] += 1
                elif ncands == 1:
                    rule_3_4_buckets["1"] += 1
                elif ncands == 2:
                    rule_3_4_buckets["2"] += 1
                else:
                    rule_3_4_buckets[">2"] += 1

                if ncands != 2 and len(rule_3_4_non2_witnesses) < max_audit_witnesses:
                    rule_3_4_non2_witnesses.append({
                        "fen": fen,
                        "ind_state": ind_st.summary(),
                        "active_state": ind_step.active_state.summary(),
                        "selecting_rule": rid,
                        "cardinality": ncands,
                        "candidates": [c.move.uci() for c in ind_step.candidates],
                        "diagnostics": list(ind_step.diagnostics),
                        "instruction_gap": ind_step.instruction_gap,
                        "reaching_line": _reconstruct_reaching_line(pk, parent_map),
                    })

        # Seed paired roots
        roots_paired = 0
        for wk, wr, bk in expected_starts:
            bkey = mk.pack_board_key(wk, wr, bk, False)
            root_nids = agraph.root_ids_by_bkey.get(bkey)
            if not root_nids:
                continue
            for auth_nid in root_nids:
                anode = agraph.nodes[auth_nid]
                if anode.play is None or not anode.play.is_ordinary():
                    record_mismatch("non_ordinary_author_root", {
                        "fen": anode.fen, "auth_node_id": auth_nid, "raw_memory": anode.raw_memory,
                    })
                pk = (bkey, 0, auth_nid)
                if pk not in visited_paired:
                    visited_paired.add(pk)
                    parent_map[pk] = None
                    queue.append(pk)
            roots_paired += 1

        paired_white_states_examined = 0
        paired_white_states_matched = 0
        paired_black_states_compared = 0
        paired_black_states_matched = 0
        white_candidate_sets_compared = 0
        ind_white_variants_total = 0
        auth_white_variants_total = 0
        paired_white_variants_compared = 0
        unpaired_ind_variants = 0
        unpaired_auth_variants = 0
        paired_black_replies_compared = 0
        unpaired_ind_replies = 0
        unpaired_auth_replies = 0
        paired_successors_compared = 0
        paired_successors_memory_matched = 0
        terminal_variants_compared = 0
        states_jsonl_written = 0

        def write_state_record(rec: dict[str, Any]) -> None:
            nonlocal states_jsonl_written
            if states_fp is None:
                return
            if states_mode == "all" or not rec["all_matched"]:
                states_fp.write(json.dumps(rec) + "\n")
                states_jsonl_written += 1

        emit(f"Starting full paired BFS + supplemental audit from {roots_paired} paired roots ({len(queue)} initial states)...")

        while queue:
            pk = queue.popleft()
            bkey, ind_sid, auth_nid = pk
            paired_white_states_examined += 1
            visited_auth_nodes.add(auth_nid)
            visited_ind_nodes.add((bkey, ind_sid))

            wk, wr, bk, _ = mk.unpack_board_key(bkey)
            assert wr is not None
            board = mk.make_krk_board(wk, wr, bk, chess.WHITE)
            fen = board.fen()
            ind_st = id_to_ind_state[ind_sid]
            anode = agraph.nodes[auth_nid]

            state_mismatches: list[str] = []

            if anode.wk != wk or anode.wr != wr or anode.bk != bk:
                state_mismatches.append("paired_board_mismatch")
                record_mismatch("paired_board_mismatch", {
                    "expected_fen": fen, "author_fen": anode.fen, "auth_node_id": auth_nid,
                })

            mem_ok, mem_reasons = base_cmp.compare_semantic_memory(board, ind_st, anode.play)
            if not mem_ok:
                state_mismatches.append("memory_mismatch")
                record_mismatch("memory_mismatch", {
                    "fen": fen,
                    "ind_state": ind_st.summary(),
                    "auth_node_id": auth_nid,
                    "auth_memory": anode.raw_memory,
                    "reasons": mem_reasons,
                })

            ind_step, ind_variants = get_ind_eval(bkey, wk, wr, bk, ind_sid)
            # Run supplemental audit on this distinct reached independent state!
            audit_ind_state_once(pk, fen, ind_st, ind_step)

            auth_choices = list(anode.choices)

            if ind_step.instruction_gap is not None:
                state_mismatches.append("ind_instruction_gap")
                record_mismatch("ind_instruction_gap", {
                    "fen": fen, "ind_state": ind_st.summary(), "gap": ind_step.instruction_gap,
                })

            ind_node_failed = (
                ind_step.instruction_gap is not None
                or len(ind_variants) == 0
                or any(
                    iv.illegal
                    or iv.is_stalemate
                    or any(rc for rc, _, _, _ in iv.replies.values())
                    for iv in ind_variants
                )
            )
            if anode.failed != ind_node_failed:
                state_mismatches.append("node_failed_flag_mismatch")
                record_mismatch("node_failed_flag_mismatch", {
                    "fen": fen, "auth_node_id": auth_nid,
                    "auth_failed": anode.failed, "ind_node_failed": ind_node_failed,
                })

            white_candidate_sets_compared += 1
            ind_white_variants_total += len(ind_variants)
            auth_white_variants_total += len(auth_choices)

            legal_w_ucis = {m.uci() for m in board.legal_moves}
            for ac in auth_choices:
                if ac.white_uci not in legal_w_ucis:
                    state_mismatches.append("author_illegal_white_move")
                    record_mismatch("author_illegal_white_move", {
                        "fen": fen, "auth_node_id": auth_nid, "white_move": ac.white_uci,
                    })

            ind_by_uci: dict[str, list[base_cmp.IndVariantInfo]] = {}
            for iv in ind_variants:
                ind_by_uci.setdefault(iv.white_uci, []).append(iv)
            auth_by_uci: dict[str, list[base_cmp.AuthorChoice]] = {}
            for ac in auth_choices:
                auth_by_uci.setdefault(ac.white_uci, []).append(ac)

            all_ucis = sorted(set(ind_by_uci.keys()) | set(auth_by_uci.keys()))
            white_successor_records: list[dict[str, Any]] = []

            for w_uci in all_ucis:
                ilist = ind_by_uci.get(w_uci, [])
                alist = auth_by_uci.get(w_uci, [])
                if not alist:
                    unpaired_ind_variants += len(ilist)
                    state_mismatches.append("missing_white_choice_in_author")
                    for iv in ilist:
                        record_mismatch("missing_white_choice_in_author", {
                            "fen": fen, "white_move": w_uci, "ind_rule": iv.norm_rule,
                            "ind_state": ind_st.summary(), "auth_node_id": auth_nid,
                        })
                    continue
                if not ilist:
                    unpaired_auth_variants += len(alist)
                    state_mismatches.append("extra_white_choice_in_author")
                    for ac in alist:
                        record_mismatch("extra_white_choice_in_author", {
                            "fen": fen, "white_move": w_uci, "auth_label": ac.raw_label,
                            "ind_state": ind_st.summary(), "auth_node_id": auth_nid,
                        })
                    continue

                paired_vars, rem_ind, rem_auth = base_cmp.pair_variants_for_move(ilist, alist, agraph.nodes)
                if rem_ind:
                    unpaired_ind_variants += len(rem_ind)
                    state_mismatches.append("unmatched_duplicate_uci_variant_ind")
                    for iv in rem_ind:
                        record_mismatch("unmatched_duplicate_uci_variant_ind", {
                            "fen": fen, "white_move": w_uci, "ind_rule": iv.norm_rule,
                            "ind_cont": iv.cont_desc, "auth_node_id": auth_nid,
                        })
                if rem_auth:
                    unpaired_auth_variants += len(rem_auth)
                    state_mismatches.append("unmatched_duplicate_uci_variant_auth")
                    for ac in rem_auth:
                        record_mismatch("unmatched_duplicate_uci_variant_auth", {
                            "fen": fen, "white_move": w_uci, "auth_label": ac.raw_label,
                            "auth_choice_idx": ac.choice_idx, "auth_node_id": auth_nid,
                        })

                for iv, ac in paired_vars:
                    paired_white_variants_compared += 1
                    var_mismatches: list[str] = []

                    if iv.norm_rule != ac.norm_label:
                        var_mismatches.append("rule_label_mismatch")
                        record_mismatch("rule_label_mismatch", {
                            "fen": fen, "white_move": w_uci,
                            "ind_rule_raw": iv.raw_rule, "ind_rule_norm": iv.norm_rule,
                            "auth_label_raw": ac.raw_label, "auth_label_norm": ac.norm_label,
                            "ind_state": ind_st.summary(), "auth_node_id": auth_nid,
                        })

                    auth_has_terminal_edge = any(b is None and t is None for b, t in ac.replies)
                    ind_is_terminal = iv.illegal or iv.is_checkmate or iv.is_stalemate

                    if ind_is_terminal or auth_has_terminal_edge:
                        terminal_variants_compared += 1
                        if ind_is_terminal != auth_has_terminal_edge:
                            var_mismatches.append("terminal_mismatch")
                            record_mismatch("terminal_mismatch", {
                                "fen": fen, "white_move": w_uci,
                                "ind_is_terminal": ind_is_terminal, "ind_checkmate": iv.is_checkmate,
                                "ind_stalemate": iv.is_stalemate, "ind_illegal": iv.illegal,
                                "auth_replies": list(ac.replies), "auth_node_id": auth_nid,
                            })
                        else:
                            if iv.is_checkmate:
                                if iv.cont_kind != "expect_mate":
                                    var_mismatches.append("ind_unauthorized_checkmate")
                                    record_mismatch("ind_unauthorized_checkmate", {
                                        "fen": fen, "white_move": w_uci, "ind_rule": iv.raw_rule,
                                    })
                                if anode.failed and len(auth_choices) == 1:
                                    var_mismatches.append("author_terminal_inconsistency")
                                    record_mismatch("author_terminal_inconsistency", {
                                        "fen": fen, "white_move": w_uci, "detail": "checkmate marked failed on single-choice node",
                                    })
                            elif iv.is_stalemate or iv.illegal:
                                if not anode.failed:
                                    var_mismatches.append("author_terminal_inconsistency")
                                    record_mismatch("author_terminal_inconsistency", {
                                        "fen": fen, "white_move": w_uci, "detail": "stalemate/illegal not marked failed in author node",
                                    })
                            if len(ac.replies) != 1:
                                var_mismatches.append("author_terminal_inconsistency")
                                record_mismatch("author_terminal_inconsistency", {
                                    "fen": fen, "white_move": w_uci, "detail": f"terminal choice has {len(ac.replies)} edges",
                                })

                        white_successor_records.append({
                            "white_move": w_uci,
                            "ind_rule": iv.norm_rule,
                            "auth_label": ac.norm_label,
                            "terminal": True,
                            "is_checkmate": iv.is_checkmate,
                            "mismatches": var_mismatches,
                        })
                        state_mismatches.extend(var_mismatches)
                        continue

                    if iv.cont_kind == "expect_mate":
                        var_mismatches.append("ind_mate_claim_failed")
                        record_mismatch("ind_mate_claim_failed", {
                            "fen": fen, "white_move": w_uci, "ind_rule": iv.raw_rule,
                        })

                    paired_black_states_compared += 1
                    black_mismatches: list[str] = []

                    auth_rep_map: dict[str, int | None] = {}
                    for b_uci, tgt_id in ac.replies:
                        if b_uci is None:
                            black_mismatches.append("author_terminal_inconsistency")
                            record_mismatch("author_terminal_inconsistency", {
                                "fen": iv.post_white_fen, "white_move": w_uci, "detail": "null black reply on non-terminal move",
                            })
                            continue
                        if b_uci in auth_rep_map:
                            black_mismatches.append("duplicate_author_black_reply")
                            record_mismatch("duplicate_author_black_reply", {
                                "fen": iv.post_white_fen, "white_move": w_uci, "black_move": b_uci,
                            })
                        auth_rep_map[b_uci] = tgt_id

                    ind_rep_keys = set(iv.replies.keys())
                    auth_rep_keys = set(auth_rep_map.keys())
                    missing_b = sorted(ind_rep_keys - auth_rep_keys)
                    extra_b = sorted(auth_rep_keys - ind_rep_keys)

                    if missing_b:
                        unpaired_ind_replies += len(missing_b)
                        black_mismatches.append("missing_black_reply_in_author")
                        record_mismatch("missing_black_reply_in_author", {
                            "fen_before_white": fen, "white_move": w_uci,
                            "post_white_fen": iv.post_white_fen, "missing_black_replies": missing_b,
                            "auth_node_id": auth_nid,
                        })
                    if extra_b:
                        unpaired_auth_replies += len(extra_b)
                        black_mismatches.append("extra_black_reply_in_author")
                        record_mismatch("extra_black_reply_in_author", {
                            "fen_before_white": fen, "white_move": w_uci,
                            "post_white_fen": iv.post_white_fen, "extra_black_replies": extra_b,
                            "auth_node_id": auth_nid,
                        })

                    reply_succ_records: list[dict[str, Any]] = []
                    for b_uci in sorted(ind_rep_keys & auth_rep_keys):
                        paired_black_replies_compared += 1
                        rook_cap, ntriple, nst, _ = iv.replies[b_uci]
                        tgt_id = auth_rep_map[b_uci]

                        if rook_cap:
                            if tgt_id is not None:
                                black_mismatches.append("successor_terminal_mismatch")
                                record_mismatch("successor_terminal_mismatch", {
                                    "post_white_fen": iv.post_white_fen, "black_move": b_uci,
                                    "detail": "rook capture in ind, non-null target in author", "auth_target": tgt_id,
                                })
                            elif not anode.failed:
                                black_mismatches.append("author_terminal_inconsistency")
                                record_mismatch("author_terminal_inconsistency", {
                                    "post_white_fen": iv.post_white_fen, "black_move": b_uci,
                                    "detail": "rook capture not marked failed in author node",
                                })
                            reply_succ_records.append({
                                "black_move": b_uci, "rook_captured": True, "auth_target": tgt_id,
                            })
                            continue

                        if tgt_id is None or tgt_id not in agraph.nodes:
                            black_mismatches.append("author_missing_or_dangling_successor")
                            record_mismatch("author_missing_or_dangling_successor", {
                                "post_white_fen": iv.post_white_fen, "black_move": b_uci,
                                "auth_target": tgt_id, "auth_node_id": auth_nid,
                            })
                            continue

                        paired_successors_compared += 1
                        assert ntriple is not None and nst is not None
                        nwk, nwr, nbk = ntriple
                        nb = mk.make_krk_board(nwk, nwr, nbk, chess.WHITE)
                        tnode = agraph.nodes[tgt_id]

                        succ_board_ok = (tnode.wk == nwk and tnode.wr == nwr and tnode.bk == nbk)
                        if not succ_board_ok:
                            black_mismatches.append("successor_board_mismatch")
                            record_mismatch("successor_board_mismatch", {
                                "fen_before_white": fen, "white_move": w_uci, "black_move": b_uci,
                                "expected_next_fen": nb.fen(), "author_next_fen": tnode.fen,
                                "auth_target": tgt_id,
                            })

                        succ_mem_ok, succ_mem_reasons = base_cmp.compare_semantic_memory(nb, nst, tnode.play)
                        if succ_mem_ok:
                            paired_successors_memory_matched += 1
                        else:
                            black_mismatches.append("successor_memory_mismatch")
                            record_mismatch("successor_memory_mismatch", {
                                "fen_before_white": fen, "white_move": w_uci, "black_move": b_uci,
                                "next_fen": nb.fen(),
                                "ind_next_state": nst.summary(),
                                "auth_target": tgt_id,
                                "auth_next_memory": tnode.raw_memory,
                                "reasons": succ_mem_reasons,
                            })

                        reply_succ_records.append({
                            "black_move": b_uci,
                            "next_fen": nb.fen(),
                            "ind_next_memory": nst.summary(),
                            "auth_target_id": tgt_id,
                            "auth_next_memory": tnode.raw_memory,
                            "board_matched": succ_board_ok,
                            "memory_matched": succ_mem_ok,
                        })

                        if succ_board_ok:
                            nbkey = mk.pack_board_key(nwk, nwr, nbk, False)
                            nsid = intern_ind_state(nst)
                            npk = (nbkey, nsid, tgt_id)
                            if npk not in visited_paired:
                                visited_paired.add(npk)
                                parent_map[npk] = (pk, w_uci, b_uci)
                                queue.append(npk)

                    black_all_matched = len(black_mismatches) == 0
                    if black_all_matched:
                        paired_black_states_matched += 1
                    write_state_record({
                        "fen": iv.post_white_fen,
                        "side_to_move": "b",
                        "from_white_fen": fen,
                        "white_move": w_uci,
                        "ind_memory_before_white": ind_st.summary(),
                        "ind_continuation": iv.cont_desc,
                        "auth_node_id": auth_nid,
                        "auth_memory_before_white": anode.raw_memory,
                        "ind_legal_replies": sorted(ind_rep_keys),
                        "auth_legal_replies": sorted(auth_rep_keys),
                        "successors": reply_succ_records,
                        "all_matched": black_all_matched,
                        "mismatch_kinds": sorted(set(black_mismatches)),
                    })
                    white_successor_records.append({
                        "white_move": w_uci,
                        "ind_rule": iv.norm_rule,
                        "auth_label": ac.norm_label,
                        "terminal": False,
                        "black_replies_count": len(ind_rep_keys),
                        "black_all_matched": black_all_matched,
                        "mismatches": sorted(set(var_mismatches + black_mismatches)),
                    })
                    state_mismatches.extend(var_mismatches)
                    state_mismatches.extend(black_mismatches)

            white_all_matched = len(state_mismatches) == 0
            if white_all_matched:
                paired_white_states_matched += 1

            write_state_record({
                "fen": fen,
                "side_to_move": "w",
                "ind_memory": ind_st.summary(),
                "auth_node_id": auth_nid,
                "auth_memory": anode.raw_memory,
                "ind_candidates": sorted((iv.white_uci, iv.norm_rule, iv.cont_desc) for iv in ind_variants),
                "auth_candidates": sorted((ac.white_uci, ac.norm_label, ac.choice_idx) for ac in auth_choices),
                "paired_variants": white_successor_records,
                "all_matched": white_all_matched,
                "mismatch_kinds": sorted(set(state_mismatches)),
            })

            if progress_every > 0 and paired_white_states_examined % progress_every == 0:
                dt = time.perf_counter() - t0
                rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
                emit(
                    f"[progress paired_w={paired_white_states_examined} queue={len(queue)}] "
                    f"elapsed={dt:.1f}s auth_nodes={len(visited_auth_nodes)}/{len(agraph.nodes)} "
                    f"mismatches={sum(mismatch_counts.values())} diag_states={states_with_any_diagnostic} "
                    f"r34={rule_3_4_buckets} rss={rss_mb:.1f}MiB"
                )

        # 6. Unvisited / unreachable author nodes
        all_auth_ids = set(agraph.nodes.keys())
        unvisited_auth_ids = sorted(all_auth_ids - visited_auth_nodes)
        unreachable_in_auth = sorted(all_auth_ids - agraph.reachable_from_author_roots)
        reachable_but_unvisited = sorted(agraph.reachable_from_author_roots - visited_auth_nodes)

        for nid in unreachable_in_auth[:20]:
            record_mismatch("author_unreachable_node", {"auth_node_id": nid, "fen": agraph.nodes[nid].fen})
        for nid in reachable_but_unvisited[:20]:
            record_mismatch("author_reachable_unvisited_node", {"auth_node_id": nid, "fen": agraph.nodes[nid].fen})
        if len(unreachable_in_auth) > 20:
            mismatch_counts["author_unreachable_node"] = len(unreachable_in_auth)
        if len(reachable_but_unvisited) > 20:
            mismatch_counts["author_reachable_unvisited_node"] = len(reachable_but_unvisited)

        end_utc = datetime.now(timezone.utc).isoformat()
        elapsed_sec = time.perf_counter() - t0
        rss_mib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0

        legal_domain_complete = (
            len(missing_author_roots) == 0
            and len(extra_author_roots) == 0
            and len(duplicate_author_roots) == 0
            and mismatch_counts.get("non_ordinary_author_root", 0) == 0
            and roots_paired == len(expected_starts)
        )
        root_L_all_matched = (
            root_L_stats["checked"]
            and root_L_stats["roots_compared"] == len(expected_starts)
            and root_L_stats["roots_mismatched"] == 0
            and mismatch_counts.get("missing_independent_per_start_root", 0) == 0
            and mismatch_counts.get("extra_independent_per_start_root", 0) == 0
        )
        total_mismatches = sum(mismatch_counts.values())

        behavioral_equivalence = (
            is_full_domain
            and source_identity_verified
            and legal_domain_complete
            and root_L_all_matched
            and len(unvisited_auth_ids) == 0
            and len(unreachable_in_auth) == 0
            and unpaired_ind_variants == 0
            and unpaired_auth_variants == 0
            and unpaired_ind_replies == 0
            and unpaired_auth_replies == 0
            and total_mismatches == 0
        )

        # Supplemental independent instruction-audit verdict (STRICTLY SEPARATE from behavioral equivalence!)
        rule_3_4_non2_count = rule_3_4_buckets["0"] + rule_3_4_buckets["1"] + rule_3_4_buckets[">2"]
        supplemental_covers_full_ind_graph = (
            is_full_domain
            and legal_domain_complete
            and unpaired_ind_variants == 0
            and unpaired_ind_replies == 0
        )
        supplemental_audit_clean = (
            supplemental_covers_full_ind_graph
            and states_with_any_diagnostic == 0
            and rule_3_4_non2_count == 0
            and supplemental_star_violations == 0
            and supplemental_instruction_gaps == 0
        )

        per_rule_card_serialized = {
            rid: {str(k): cnt for k, cnt in sorted(cmap.items())}
            for rid, cmap in sorted(per_rule_card_dist.items())
        }

        summary: dict[str, Any] = {
            "comparator_version": "comparison_v2",
            "command": command_str,
            "regenerate_full_states_command": regenerate_full_states_cmd,
            "states_jsonl_mode": states_mode,
            "states_jsonl_records_written": states_jsonl_written,
            "start_utc": start_utc,
            "end_utc": end_utc,
            "elapsed_seconds": round(elapsed_sec, 4),
            "peak_rss_mib": round(rss_mib, 2),
            "exit_status": 0,
            "hashes_sha256": {
                "comparison_v2.py": base_cmp.sha256_file(os.path.abspath(__file__)),
                "comparison.py": base_cmp.sha256_file(os.path.abspath(base_cmp.__file__)),
                "krk_quarter_board.py": base_cmp.sha256_file("/work/krk_quarter_board.py"),
                "instructions.md": base_cmp.sha256_file("/work/instructions.md"),
                "author_graph_file": base_cmp.sha256_file(author_graph_path),
                "author_graph_uncompressed": agraph.uncompressed_sha256,
                "build_identity_json": base_cmp.sha256_file(build_identity_path) if build_identity_path else None,
                "independent_per_start": base_cmp.sha256_file(independent_per_start_path) if independent_per_start_path else None,
            },
            "source_identity": {
                "verified": source_identity_verified,
                "graph_source_runtime": agraph.source_runtime,
                "graph_method_name": agraph.method_name,
                "build_identity": build_id_obj,
                "issues": source_identity_issues,
            },
            "domain_and_roots": {
                "is_full_domain": is_full_domain,
                "expected_legal_starts": len(expected_starts),
                "roots_paired": roots_paired,
                "legal_domain_complete": legal_domain_complete,
                "missing_author_roots": len(missing_author_roots),
                "extra_author_roots": len(extra_author_roots),
                "duplicate_author_roots": len(duplicate_author_roots),
            },
            "root_L_comparison": root_L_stats,
            "coverage": {
                "paired_white_states_examined": paired_white_states_examined,
                "paired_white_states_matched": paired_white_states_matched,
                "paired_black_states_compared": paired_black_states_compared,
                "paired_black_states_matched": paired_black_states_matched,
                "white_candidate_sets_compared": white_candidate_sets_compared,
                "ind_white_variants_total": ind_white_variants_total,
                "auth_white_variants_total": auth_white_variants_total,
                "paired_white_variants_compared": paired_white_variants_compared,
                "unpaired_ind_variants": unpaired_ind_variants,
                "unpaired_auth_variants": unpaired_auth_variants,
                "terminal_variants_compared": terminal_variants_compared,
                "paired_black_replies_compared": paired_black_replies_compared,
                "unpaired_ind_replies": unpaired_ind_replies,
                "unpaired_auth_replies": unpaired_auth_replies,
                "paired_successors_compared": paired_successors_compared,
                "paired_successors_memory_matched": paired_successors_memory_matched,
                "distinct_ind_states_interned": len(id_to_ind_state),
                "visited_ind_nodes": len(visited_ind_nodes),
                "author_total_nodes": len(agraph.nodes),
                "author_visited_nodes": len(visited_auth_nodes),
                "author_unvisited_nodes": len(unvisited_auth_ids),
                "author_nodes_reachable_from_author_roots": len(agraph.reachable_from_author_roots),
                "author_nodes_unreachable_in_author_graph": len(unreachable_in_auth),
                "author_nodes_reachable_but_unvisited": len(reachable_but_unvisited),
            },
            "mismatches": {
                "total_mismatch_events": total_mismatches,
                "counts_by_kind": dict(sorted(mismatch_counts.items())),
                "samples_by_kind": sample_mismatches,
            },
            "supplemental_frozen_selector_audit": {
                "note": "Code-aware supplemental audit of the UNCHANGED frozen independent selector collected during comparison_v2 traversal; not present in the original independent measurement-summary.json.",
                "distinct_reached_ind_states_audited": len(audited_ind_nodes),
                "covers_full_independent_reachable_graph": supplemental_covers_full_ind_graph,
                "states_with_any_diagnostic": states_with_any_diagnostic,
                "diagnostic_counts_by_prefix": dict(sorted(diagnostic_prefix_counts.items())),
                "diagnostic_counts_by_message": dict(sorted(diagnostic_message_counts.items())),
                "diagnostic_witnesses": diagnostic_witnesses,
                "rule_3_4_audit": {
                    "total_reached_3_4_states": rule_3_4_total,
                    "cardinality_buckets": rule_3_4_buckets,
                    "cardinality_not_2_count": rule_3_4_non2_count,
                    "non_2_witnesses": rule_3_4_non2_witnesses,
                },
                "supplemental_star_violations": supplemental_star_violations,
                "supplemental_instruction_gaps": supplemental_instruction_gaps,
                "per_rule_invocation_counts": dict(sorted(per_rule_invocations.items())),
                "per_rule_cardinality_distributions": per_rule_card_serialized,
                "per_rule_star_claimed": dict(sorted(per_rule_star_claimed.items())),
            },
            "verdict": {
                "behavioral_equivalence": behavioral_equivalence,
                "complete_equivalence": behavioral_equivalence,
                "root_L_all_matched": root_L_all_matched,
                "supplemental_independent_instruction_audit_clean": supplemental_audit_clean,
                "note": "Behavioral equivalence (independent vs. author) and supplemental frozen-selector instruction audit (step.diagnostics, 3.4 cardinality == 2, reachability) are reported strictly separately; matching implementations do not by themselves settle a wording or instruction-obligation failure.",
            },
        }

        if summary_path is not None:
            with open(summary_path, "w", encoding="utf-8") as sf:
                json.dump(summary, sf, indent=2)
            emit(f"Wrote comparison_v2 summary to {summary_path}")

        emit(
            f"[{end_utc}] [comparison_v2] Finished in {elapsed_sec:.2f}s | "
            f"paired_w={paired_white_states_examined} auth_nodes={len(visited_auth_nodes)}/{len(agraph.nodes)} "
            f"mismatches={total_mismatches} behavioral_eq={behavioral_equivalence} | "
            f"audited_ind={len(audited_ind_nodes)} diag_states={states_with_any_diagnostic} "
            f"r34={rule_3_4_buckets} supp_audit_clean={supplemental_audit_clean}"
        )
        return summary
    finally:
        if log_fp is not None:
            log_fp.close()
        if states_fp is not None:
            states_fp.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Revised paired state-graph comparator (v2) with supplemental frozen-selector audit.")
    parser.add_argument("--author-graph", default="/work/author-comparison/author-graph.tsv.gz")
    parser.add_argument("--build-identity", default="/work/author-comparison/build-identity.json")
    parser.add_argument(
        "--independent-per-start",
        default="/work/independent-results/full-independent/work/per-start-records.jsonl.gz",
    )
    parser.add_argument("--summary", default="/work/comparison-summary-v2.json")
    parser.add_argument("--states-jsonl", default="/work/comparison-states-v2.jsonl")
    parser.add_argument("--states-mode", choices=("mismatches", "all"), default="mismatches")
    parser.add_argument("--log", default="/work/comparison-v2-progress.log")
    parser.add_argument("--progress-every", type=int, default=25000)
    args = parser.parse_args()

    cmd_str = " ".join(sys.argv)
    regen_full = (
        f"python3 /work/comparison_v2.py --author-graph {args.author_graph} "
        f"--build-identity {args.build_identity} "
        f"--independent-per-start {args.independent_per_start} "
        f"--summary {args.summary} --states-jsonl {args.states_jsonl} "
        f"--states-mode all --log {args.log} --progress-every {args.progress_every}"
    )

    run_comparison_v2(
        author_graph_path=args.author_graph,
        build_identity_path=args.build_identity,
        independent_per_start_path=args.independent_per_start,
        expected_starts=None,
        is_full_domain=True,
        summary_path=args.summary,
        states_jsonl_path=args.states_jsonl,
        states_mode=args.states_mode,
        log_path=args.log,
        progress_every=args.progress_every,
        command_str=cmd_str,
        regenerate_full_states_cmd=regen_full,
    )


if __name__ == "__main__":
    main()
