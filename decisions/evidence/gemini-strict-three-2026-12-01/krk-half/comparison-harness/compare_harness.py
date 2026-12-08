#!/usr/bin/env python3
"""Independent Stage-3 comparison harness for KRK half-board (`03-compare.md`).

Compares the frozen Stage-1 `selector.py` against the author's exported graph
(`/work/author-graph.tsv`, generated from `src/krk/half.rs` via `print_graph`
in `src/bin/support/measurement.rs`) without modifying `selector.py`.

Checks:
  1. Exact equality of legal starting position sets (`roots`)
  2. Per-start longest mating line `L(s)` on every starting position
  3. Complete co-inductive paired-state product traversal from every start across
     all reachable White-to-move and Black-to-move paired states:
       - Permitted White move sets (`uci`)
       - Canonical selecting rule identifiers (plus tracking raw label formatting)
       - Immediate terminal outcomes (checkmate vs. stalemate/illegal)
       - Legal Black reply sets (`uci` and rook-capture flags)
       - Paired successor memories audited by their complete future behaviour
"""

from __future__ import annotations

from array import array
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import resource
import sys
import time
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

import chess
from selector import (
    Candidate,
    MethodMemory,
    SelectionResult,
    select_candidates as frozen_select_candidates,
)
from measure_harness import (
    FAIL_CYCLE,
    FAIL_FIFTY_MOVE,
    FAIL_GAP,
    FAIL_ILLEGAL_MOVE,
    FAIL_ROOK_LOST,
    FAIL_STALEMATE,
    FAIL_THREEFOLD_REP,
    NO_EDGE,
    TERM_CHECKMATE,
    TERM_GAP,
    TERM_ILLEGAL_MOVE,
    TERM_NONE,
    TERM_ROOK_LOST,
    TERM_STALEMATE,
    TURN_BLACK,
    TURN_WHITE,
    board_from_key,
    build_reachable_graph,
    build_reverse_csr,
    compute_dag_topo_and_dp,
    decode_move_uci,
    detect_dag_board_repetitions,
    encode_move_u16,
    enumerate_all_legal_krk_starts,
    fen_from_key,
    find_cycle_sccs,
    pack_board,
    parse_fen_to_bkey,
    reverse_bfs,
    rss_mib,
    sha256_file,
    unpack_board,
    utc_now_iso,
)


def canonicalize_rule_id(label: str) -> str:
    """Extract canonical rule/step code from either implementation's rule label.

    Examples:
      - Independent `"0.1.1"` -> `"0.1.1"`
      - Author `"0.1(1) Prepare rook waiting move"` -> `"0.1.1"`
      - Independent `"2.R5.1"` -> `"2.R5.1"`
      - Author `"2.R5(1) Rook waiting move"` -> `"2.R5.1"`
      - Author `"2.R1 Tighten the rank cage"` -> `"2.R1"`
    """
    head = label.strip().split()[0]
    return head.replace("(", ".").replace(")", "")


def encode_uci_u16(uci: str) -> int:
    if uci == "-":
        return 0xFFFF
    m = chess.Move.from_uci(uci)
    return encode_move_u16(m.from_square, m.to_square)


# ---------------------------------------------------------------------------
# Streaming Compact CSR Loader for `/work/author-graph.tsv` (`print_graph`)
# ---------------------------------------------------------------------------


@dataclass
class AuthorGraph:
    """Compact representation of `author-graph.tsv` emitted by `print_graph`."""

    source_build_id: str
    method_name: str
    memories: List[str]
    rule_labels: List[str]
    node_bkey: array          # 'I': White-to-move packed board key per author node
    node_mem_id: array        # 'H': index into `memories`
    node_is_root: bytearray   # 1 if root start, else 0
    node_failed: bytearray    # 1 if failed, else 0
    node_value: array         # 'h': L(node) >= 1, or -1 if '-'
    edge_offsets: array       # 'I': length num_nodes + 1
    edge_choice: array        # 'B': choice group index within node
    edge_white_move: array    # 'H': encoded White move u16
    edge_black_move: array    # 'H': encoded Black reply u16, or 0xFFFF for '-'
    edge_target: array        # 'I': target author node id, or NO_EDGE for '-'
    edge_rule_id: array       # 'B': index into `rule_labels`
    root_bkey_to_nid: Dict[int, int]


def load_author_graph_tsv(
    tsv_path: Path,
    log_fn: Callable[[str], None] = print,
) -> AuthorGraph:
    """Stream `author-graph.tsv` into compact CSR arrays (~15 MiB RAM for 1.34M lines)."""
    t0 = time.monotonic()
    memories: List[str] = []
    mem_to_id: Dict[str, int] = {}

    def intern_mem(s: str) -> int:
        mid = mem_to_id.get(s)
        if mid is None:
            mid = len(memories)
            memories.append(s)
            mem_to_id[s] = mid
        return mid

    rule_labels: List[str] = []
    rule_to_id: Dict[str, int] = {}

    def intern_rule(s: str) -> int:
        rid = rule_to_id.get(s)
        if rid is None:
            rid = len(rule_labels)
            rule_labels.append(s)
            rule_to_id[s] = rid
        return rid

    node_bkey = array("I")
    node_mem_id = array("H")
    node_is_root = bytearray()
    node_failed = bytearray()
    node_value = array("h")

    edge_offsets = array("I")
    edge_choice = array("B")
    edge_white_move = array("H")
    edge_black_move = array("H")
    edge_target = array("I")
    edge_rule_id = array("B")

    root_bkey_to_nid: Dict[int, int] = {}
    source_build_id = ""
    method_name = ""
    current_nid = -1

    with tsv_path.open("r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            line = raw.rstrip("\r\n")
            if not line:
                continue
            parts = line.split("\t")
            tag = parts[0]
            if tag == "source":
                source_build_id = parts[1]
            elif tag == "method":
                method_name = parts[1]
            elif tag == "node":
                # node \t index \t is_root \t failed \t value \t fen \t memory
                nid = int(parts[1])
                if nid != len(node_bkey):
                    raise ValueError(
                        f"Line {line_no}: expected sequential node index {len(node_bkey)}, got {nid}"
                    )
                current_nid = nid
                edge_offsets.append(len(edge_white_move))
                is_root = int(parts[2])
                failed = int(parts[3])
                val = -1 if parts[4] == "-" else int(parts[4])
                bkey = parse_fen_to_bkey(parts[5])
                mid = intern_mem(parts[6])

                node_bkey.append(bkey)
                node_mem_id.append(mid)
                node_is_root.append(is_root)
                node_failed.append(failed)
                node_value.append(val)

                if is_root:
                    if bkey in root_bkey_to_nid:
                        raise ValueError(f"Duplicate root FEN in author-graph.tsv: {parts[5]}")
                    root_bkey_to_nid[bkey] = nid
            elif tag == "edge":
                # edge \t node_index \t choice \t white \t black \t target \t rule_label
                enid = int(parts[1])
                if enid != current_nid:
                    raise ValueError(
                        f"Line {line_no}: edge for node {enid} does not follow node {current_nid}"
                    )
                c_idx = int(parts[2])
                w_code = encode_uci_u16(parts[3])
                b_code = encode_uci_u16(parts[4])
                tgt = NO_EDGE if parts[5] == "-" else int(parts[5])
                rid = intern_rule(parts[6])

                edge_choice.append(c_idx)
                edge_white_move.append(w_code)
                edge_black_move.append(b_code)
                edge_target.append(tgt)
                edge_rule_id.append(rid)
            else:
                raise ValueError(f"Line {line_no}: unrecognized record type {tag!r}")

    edge_offsets.append(len(edge_white_move))
    log_fn(
        f"[{utc_now_iso()}] Loaded author graph ({tsv_path}): "
        f"source={source_build_id!r}, method={method_name!r}, "
        f"{len(node_bkey):,} nodes ({len(root_bkey_to_nid):,} roots), "
        f"{len(edge_white_move):,} edges, {len(memories)} memories "
        f"in {time.monotonic() - t0:.2f}s (RSS={rss_mib():.1f} MiB)."
    )
    return AuthorGraph(
        source_build_id=source_build_id,
        method_name=method_name,
        memories=memories,
        rule_labels=rule_labels,
        node_bkey=node_bkey,
        node_mem_id=node_mem_id,
        node_is_root=node_is_root,
        node_failed=node_failed,
        node_value=node_value,
        edge_offsets=edge_offsets,
        edge_choice=edge_choice,
        edge_white_move=edge_white_move,
        edge_black_move=edge_black_move,
        edge_target=edge_target,
        edge_rule_id=edge_rule_id,
        root_bkey_to_nid=root_bkey_to_nid,
    )


# ---------------------------------------------------------------------------
# Author Graph Internal Consistency & Independent L(s) Computation
# ---------------------------------------------------------------------------


def verify_author_graph_values(ag: AuthorGraph) -> int:
    """Independently verify `node_value` (`L(node)`) reported in `author-graph.tsv`."""
    n = len(ag.node_bkey)
    parents: List[List[int]] = [[] for _ in range(n)]
    remaining = array("I", [0]) * n
    longest_child = array("i", [0]) * n
    recomputed = array("h", [-1]) * n
    ready: deque[int] = deque()

    for u in range(n):
        for e in range(ag.edge_offsets[u], ag.edge_offsets[u + 1]):
            tgt = ag.edge_target[e]
            if tgt != NO_EDGE:
                parents[tgt].append(u)
                remaining[u] += 1
        if (not ag.node_failed[u]) and remaining[u] == 0:
            recomputed[u] = 1
            ready.append(u)

    while ready:
        child = ready.popleft()
        val = recomputed[child]
        for p in parents[child]:
            remaining[p] -= 1
            if val > longest_child[p]:
                longest_child[p] = val
            if remaining[p] == 0 and (not ag.node_failed[p]):
                recomputed[p] = longest_child[p] + 1
                ready.append(p)

    mismatches = 0
    for u in range(n):
        if recomputed[u] != ag.node_value[u]:
            mismatches += 1
    return mismatches


def compute_independent_start_values(
    start_bkeys: Sequence[int],
    selector_fn: Callable[[chess.Board, MethodMemory], SelectionResult],
    log_fn: Callable[[str], None] = print,
) -> Dict[int, Optional[int]]:
    """Compute exact `L_ind(s)` (`None` if start fails any branch/draw check) for `start_bkeys`."""
    g = build_reachable_graph(
        start_bkeys=start_bkeys,
        selector_fn=selector_fn,
        checkpoint_path=None,
        resume=False,
        log_every_nodes=100000,
        checkpoint_every_white=0,
        log_fn=log_fn,
    )
    num_nodes = len(g.node_bkey)
    rev = build_reverse_csr(g)
    cycle_seeds, _ = find_cycle_sccs(g)
    can_reach_cycle, _ = reverse_bfs(num_nodes, rev, cycle_seeds)
    dag_topo, topo_rank, max_noncapture_plies, _ = compute_dag_topo_and_dp(g, can_reach_cycle)
    _, rep3_triples = detect_dag_board_repetitions(
        g, can_reach_cycle, dag_topo, topo_rank, max_noncapture_plies, log_fn=log_fn
    )
    rep3_dag_seeds = {vi for vi, _, _ in rep3_triples}

    gap_seeds = [u for u in range(num_nodes) if g.node_term[u] == TERM_GAP]
    illegal_seeds = [g.illegal_move_node_id] if g.illegal_move_node_id is not None else []
    stalemate_seeds = [u for u in range(num_nodes) if g.node_term[u] == TERM_STALEMATE]
    rook_lost_seeds = [g.rook_lost_node_id] if g.rook_lost_node_id is not None else []

    reached_gap, _ = reverse_bfs(num_nodes, rev, gap_seeds)
    reached_illegal, _ = reverse_bfs(num_nodes, rev, illegal_seeds)
    reached_stalemate, _ = reverse_bfs(num_nodes, rev, stalemate_seeds)
    reached_rook_lost, _ = reverse_bfs(num_nodes, rev, rook_lost_seeds)
    reached_threefold, _ = reverse_bfs(num_nodes, rev, list(set(cycle_seeds) | rep3_dag_seeds))

    out: Dict[int, Optional[int]] = {}
    for bkey, snid in zip(start_bkeys, g.start_node_ids):
        failed = (
            bool(reached_gap[snid])
            or bool(reached_illegal[snid])
            or bool(reached_stalemate[snid])
            or bool(reached_rook_lost[snid])
            or bool(can_reach_cycle[snid])
            or bool(reached_threefold[snid])
            or (max_noncapture_plies[snid] >= 100)
        )
        out[bkey] = None if failed else ((max_noncapture_plies[snid] + 1) // 2)
    return out


# ---------------------------------------------------------------------------
# Paired-State Product Graph Traversal & Co-Inductive Equivalence Audit
# ---------------------------------------------------------------------------

LMISMATCH_WHITE_MOVES = 1 << 0
LMISMATCH_RULE_CODES = 1 << 1
LMISMATCH_TERMINAL = 1 << 2
LMISMATCH_BLACK_REPLIES = 1 << 3

AUTH_MEM_TERMINAL_MATE = 0xFFFE
AUTH_MEM_TERMINAL_FAIL = 0xFFFD
AUTH_MEM_CAPTURE_ONLY = 0xFFFC


def extract_author_node_choices(
    ag: AuthorGraph,
    auth_nid: int,
) -> List[Tuple[int, str, str, int, List[Tuple[int, int]]]]:
    """Group `auth_nid`'s edges by `choice` index.

    Returns list of `(w_move_u16, raw_rule_label, canon_rule_code, auth_after_mem_id, replies)`
    where `replies` is `[(b_move_u16, target_nid_or_NO_EDGE), ...]`.
    For terminal White moves (`black == '-'`), `replies` is `[]` and `auth_after_mem_id` is
    `AUTH_MEM_TERMINAL_MATE` (if `node_failed == 0`) or `AUTH_MEM_TERMINAL_FAIL`.
    """
    e_start = ag.edge_offsets[auth_nid]
    e_end = ag.edge_offsets[auth_nid + 1]
    if e_start == e_end:
        return []

    grouped: Dict[int, Tuple[int, str, List[Tuple[int, int]]]] = {}
    order: List[int] = []
    for e in range(e_start, e_end):
        c_idx = ag.edge_choice[e]
        w_code = ag.edge_white_move[e]
        b_code = ag.edge_black_move[e]
        tgt = ag.edge_target[e]
        rlbl = ag.rule_labels[ag.edge_rule_id[e]]
        if c_idx not in grouped:
            grouped[c_idx] = (w_code, rlbl, [])
            order.append(c_idx)
        if b_code != 0xFFFF:
            grouped[c_idx][2].append((b_code, tgt))

    result: List[Tuple[int, str, str, int, List[Tuple[int, int]]]] = []
    for c_idx in order:
        w_code, rlbl, replies = grouped[c_idx]
        canon = canonicalize_rule_id(rlbl)
        if not replies:
            after_mid = AUTH_MEM_TERMINAL_FAIL if ag.node_failed[auth_nid] else AUTH_MEM_TERMINAL_MATE
        else:
            non_cap_targets = [tgt for _bc, tgt in replies if tgt != NO_EDGE]
            if non_cap_targets:
                after_mid = ag.node_mem_id[non_cap_targets[0]]
            else:
                after_mid = AUTH_MEM_CAPTURE_ONLY
        result.append((w_code, rlbl, canon, after_mid, replies))
    return result


def auth_mem_display(ag: AuthorGraph, mid: int) -> str:
    if mid == AUTH_MEM_TERMINAL_MATE:
        return "TERMINAL_CHECKMATE"
    if mid == AUTH_MEM_TERMINAL_FAIL:
        return "TERMINAL_NON_MATE_FAILURE"
    if mid == AUTH_MEM_CAPTURE_ONLY:
        return "ROOK_CAPTURED_ONLY"
    return ag.memories[mid]


def compare_implementations(
    ag: AuthorGraph,
    ind_start_bkeys: Sequence[int],
    out_dir: Path,
    selector_fn: Callable[[chess.Board, MethodMemory], SelectionResult] = frozen_select_candidates,
    frozen_per_start_tsv: Optional[Path] = None,
    mismatches_only_jsonl: bool = False,
    exhaustive_domain: bool = False,
    command_str: str = "",
    regenerate_all_cmd: str = "",
    file_hashes: Optional[Dict[str, str]] = None,
    log_fn: Callable[[str], None] = print,
) -> Dict[str, object]:
    """Perform full root, L(s), and paired-state co-inductive comparison."""
    started_utc = utc_now_iso()
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Verify author graph internal L(node) values
    auth_internal_val_mismatches = verify_author_graph_values(ag)
    log_fn(
        f"[{utc_now_iso()}] Verified author-graph internal DP values "
        f"(internal_mismatches={auth_internal_val_mismatches})."
    )

    # 2. Compute independent L(s) from `selector_fn` and optionally cross-check frozen `per-start.tsv`
    import gc

    ind_L_map = compute_independent_start_values(ind_start_bkeys, selector_fn, log_fn=log_fn)
    gc.collect()

    frozen_tsv_verified = False
    if frozen_per_start_tsv is not None and frozen_per_start_tsv.exists():
        with frozen_per_start_tsv.open("r", encoding="utf-8") as f:
            _hdr = f.readline()
            count_rows = 0
            for ln in f:
                parts = ln.rstrip("\n").split("\t")
                fbk = parse_fen_to_bkey(parts[1])
                succ = int(parts[3]) == 1
                f_val = int(parts[4]) if succ else None
                if fbk in ind_L_map and ind_L_map[fbk] != f_val:
                    raise RuntimeError(
                        f"Frozen per-start.tsv mismatch at {parts[1]}: "
                        f"tsv={f_val} vs recomputed={ind_L_map[fbk]}"
                    )
                count_rows += 1
        frozen_tsv_verified = True
        log_fn(f"[{utc_now_iso()}] Cross-checked {count_rows:,} rows against frozen {frozen_per_start_tsv}.")

    ind_set = set(ind_start_bkeys)
    auth_set = set(ag.root_bkey_to_nid.keys()) if exhaustive_domain else (set(ag.root_bkey_to_nid.keys()) & ind_set)
    if not exhaustive_domain:
        # Still detect if a requested start FEN is missing from `ag.root_bkey_to_nid`
        auth_all_roots = set(ag.root_bkey_to_nid.keys())
        only_ind = sorted(fen_from_key(k) for k in (ind_set - auth_all_roots))
        only_auth: List[str] = []
        common_bkeys = [k for k in ind_start_bkeys if k in auth_all_roots]
    else:
        only_ind = sorted(fen_from_key(k) for k in (ind_set - auth_set))
        only_auth = sorted(fen_from_key(k) for k in (auth_set - ind_set))
        common_bkeys = [k for k in ind_start_bkeys if k in auth_set]

    L_matched = 0
    L_mismatched = 0
    outcome_mismatched = 0
    L_mismatch_samples: List[Dict[str, object]] = []
    ind_sum_L = 0
    auth_sum_L = 0
    ind_max_L = 0
    auth_max_L = 0

    for bkey in common_bkeys:
        li = ind_L_map[bkey]
        anid = ag.root_bkey_to_nid[bkey]
        la = None if (ag.node_failed[anid] or ag.node_value[anid] < 0) else int(ag.node_value[anid])
        if li is not None:
            ind_sum_L += li
            if li > ind_max_L:
                ind_max_L = li
        if la is not None:
            auth_sum_L += la
            if la > auth_max_L:
                auth_max_L = la

        if (li is None) != (la is None):
            outcome_mismatched += 1
        if li == la:
            L_matched += 1
        else:
            L_mismatched += 1
            if len(L_mismatch_samples) < 50:
                L_mismatch_samples.append(
                    {"fen": fen_from_key(bkey), "independent_L": li, "author_L": la}
                )

    # 3. Build Paired-State Product Graph (White & Black paired states)
    ind_memories: List[MethodMemory] = []
    ind_mem_to_id: Dict[MethodMemory, int] = {}

    def intern_ind_mem(m: MethodMemory) -> int:
        mid = ind_mem_to_id.get(m)
        if mid is None:
            mid = len(ind_memories)
            ind_memories.append(m)
            ind_mem_to_id[m] = mid
        return mid

    # Paired state arrays (`pid` in `0 .. num_paired - 1`)
    p_side = bytearray()        # TURN_WHITE or TURN_BLACK
    p_bkey = array("I")         # 20-bit packed board key
    p_ind_mem = array("I")      # index into `ind_memories`
    p_auth_ref = array("I")     # for WHITE: `auth_nid`; for BLACK: `auth_after_mem_id`
    p_local_flags = bytearray() # LMISMATCH_* bitmask
    # For BLACK paired states, also remember one `(auth_nid, choice_pos)` witness to reconstruct author replies
    black_pair_auth_origin: Dict[int, Tuple[int, int]] = {}
    black_pair_expected_sig: Dict[int, Tuple[Tuple[int, int], ...]] = {}

    white_pair_map: Dict[Tuple[int, int], int] = {}          # (ind_mem_id, auth_nid) -> pid
    black_pair_map: Dict[Tuple[int, int, int], List[int]] = defaultdict(list)  # (bkey_b, ind_mid, auth_mid) -> [pid, ...]

    p_adj_temp: List[Tuple[Tuple[int, int, str], ...]] = []  # per pid: tuple of (dst_pid, move_u16, canon_rule_or_BLACK)
    queue: deque[int] = deque()

    def get_or_create_white_pair(bkey_w: int, ind_mid: int, auth_nid: int) -> int:
        key = (ind_mid, auth_nid)
        pid = white_pair_map.get(key)
        if pid is not None:
            return pid
        pid = len(p_side)
        white_pair_map[key] = pid
        p_side.append(TURN_WHITE)
        p_bkey.append(bkey_w)
        p_ind_mem.append(ind_mid)
        p_auth_ref.append(auth_nid)
        p_local_flags.append(0)
        p_adj_temp.append(())
        queue.append(pid)
        return pid

    def get_or_create_black_pair(
        bkey_b: int,
        ind_mid: int,
        auth_mid: int,
        auth_nid: int,
        choice_pos: int,
        auth_replies: List[Tuple[int, int]],
    ) -> int:
        sig = tuple(sorted(auth_replies, key=lambda bt: (decode_move_uci(bt[0]), bt[1])))
        key = (bkey_b, ind_mid, auth_mid)
        for existing_pid in black_pair_map.get(key, ()):
            if black_pair_expected_sig[existing_pid] == sig:
                return existing_pid
        pid = len(p_side)
        black_pair_map[key].append(pid)
        black_pair_auth_origin[pid] = (auth_nid, choice_pos)
        black_pair_expected_sig[pid] = sig
        p_side.append(TURN_BLACK)
        p_bkey.append(bkey_b)
        p_ind_mem.append(ind_mid)
        p_auth_ref.append(auth_mid)
        p_local_flags.append(0)
        p_adj_temp.append(())
        queue.append(pid)
        return pid

    init_ind_mid = intern_ind_mem(MethodMemory("INITIAL", None))
    for bkey in common_bkeys:
        get_or_create_white_pair(bkey, init_ind_mid, ag.root_bkey_to_nid[bkey])

    # Caches during BFS
    ind_white_cache: Dict[Tuple[int, int], Tuple[Optional[str], Tuple[Tuple[int, str, str, int, int, int], ...]]] = {}
    ind_black_cache: Dict[int, Tuple[int, Tuple[Tuple[int, bool, int], ...]]] = {}

    def eval_ind_black(bkey_b: int) -> Tuple[int, Tuple[Tuple[int, bool, int], ...]]:
        cached = ind_black_cache.get(bkey_b)
        if cached is not None:
            return cached
        b = board_from_key(bkey_b)
        if b.is_checkmate():
            res_b = (TERM_CHECKMATE, ())
        elif b.is_stalemate() or b.is_insufficient_material():
            res_b = (TERM_STALEMATE, ())
        else:
            _, wk, wr, _ = unpack_board(bkey_b)
            reps: List[Tuple[int, bool, int]] = []
            for bm in sorted(b.legal_moves, key=lambda m: m.uci()):
                mc = encode_move_u16(bm.from_square, bm.to_square)
                if bm.to_square == wr:
                    reps.append((mc, True, pack_board(TURN_WHITE, wk, 64, bm.to_square)))
                else:
                    reps.append((mc, False, pack_board(TURN_WHITE, wk, wr, bm.to_square)))
            res_b = (TERM_NONE, tuple(reps))
        ind_black_cache[bkey_b] = res_b
        return res_b

    def eval_ind_white(bkey_w: int, ind_mid: int) -> Tuple[Optional[str], Tuple[Tuple[int, str, str, int, int, int], ...]]:
        ckey = (bkey_w, ind_mid)
        cached = ind_white_cache.get(ckey)
        if cached is not None:
            return cached
        board = board_from_key(bkey_w)
        res = selector_fn(board, ind_memories[ind_mid])
        if res.gap is not None:
            out_w = (f"GAP:{res.gap.rule}:{res.gap.reason}", ())
            ind_white_cache[ckey] = out_w
            return out_w
        _, wk, wr, bk = unpack_board(bkey_w)
        legal_set = set(board.legal_moves)
        items: List[Tuple[int, str, str, int, int, int]] = []
        for c in res.candidates:
            mc = encode_move_u16(c.move.from_square, c.move.to_square)
            canon = canonicalize_rule_id(c.rule)
            n_mid = intern_ind_mem(c.next_memory)
            if c.move not in legal_set:
                items.append((mc, c.rule, canon, n_mid, bkey_w, TERM_ILLEGAL_MOVE))
            else:
                n_wk = c.move.to_square if c.move.from_square == wk else wk
                n_wr = c.move.to_square if c.move.from_square == wr else wr
                bkey_b = pack_board(TURN_BLACK, n_wk, n_wr, bk)
                b_term, _ = eval_ind_black(bkey_b)
                items.append((mc, c.rule, canon, n_mid, bkey_b, b_term))
        items.sort(key=lambda x: (decode_move_uci(x[0]), x[2], ind_memories[x[3]].short_label()))
        out_w = (None, tuple(items))
        ind_white_cache[ckey] = out_w
        return out_w

    # Counters during BFS
    white_states_count = 0
    black_states_count = 0
    black_nonterm_states_count = 0
    black_term_states_count = 0

    white_move_set_matches = 0
    white_move_set_mismatches = 0
    white_rule_code_matches = 0
    white_rule_code_mismatches = 0
    white_individual_cands_compared = 0
    raw_rule_exact_matches = 0
    raw_rule_format_diffs = 0
    rule_label_mapping: Dict[str, Set[str]] = defaultdict(set)

    black_reply_set_matches = 0
    black_reply_set_mismatches = 0
    black_individual_replies_compared = 0

    mismatch_samples: Dict[str, List[Dict[str, object]]] = defaultdict(list)

    log_fn(f"[{utc_now_iso()}] Expanding paired-state product graph from {len(common_bkeys):,} common starts...")

    while queue:
        pid = queue.popleft()
        side = p_side[pid]
        bkey = p_bkey[pid]
        ind_mid = p_ind_mem[pid]
        aref = p_auth_ref[pid]

        if side == TURN_WHITE:
            white_states_count += 1
            gap_err, ind_cands = eval_ind_white(bkey, ind_mid)
            auth_choices_raw = extract_author_node_choices(ag, aref)
            auth_choices = sorted(
                enumerate(auth_choices_raw),
                key=lambda iv: (decode_move_uci(iv[1][0]), iv[1][2], auth_mem_display(ag, iv[1][3])),
            )

            lflags = 0
            ind_moves_list = [x[0] for x in ind_cands]
            auth_moves_list = [iv[1][0] for iv in auth_choices]
            if gap_err is not None or ind_moves_list != auth_moves_list:
                lflags |= LMISMATCH_WHITE_MOVES
                white_move_set_mismatches += 1
                if len(mismatch_samples["white_moves"]) < 25:
                    mismatch_samples["white_moves"].append(
                        {
                            "fen": fen_from_key(bkey),
                            "independent_memory": ind_memories[ind_mid].short_label(),
                            "author_memory": ag.memories[ag.node_mem_id[aref]],
                            "independent_moves": [decode_move_uci(m) for m in ind_moves_list],
                            "author_moves": [decode_move_uci(m) for m in auth_moves_list],
                            "gap": gap_err,
                        }
                    )
            else:
                white_move_set_matches += 1

            # Pair candidates: first by exact `(w_code, canon_rule)`, then remaining unique `w_code`
            used_ind: Set[int] = set()
            used_auth: Set[int] = set()
            paired_cands: List[Tuple[int, int]] = []

            for i_idx, ic in enumerate(ind_cands):
                for a_pos_idx, (_orig_c_pos, ac) in enumerate(auth_choices):
                    if a_pos_idx in used_auth:
                        continue
                    if ic[0] == ac[0] and ic[2] == ac[2]:
                        used_ind.add(i_idx)
                        used_auth.add(a_pos_idx)
                        paired_cands.append((i_idx, a_pos_idx))
                        break

            # Fallback pairing by `w_code` alone when rule codes differ
            for i_idx, ic in enumerate(ind_cands):
                if i_idx in used_ind:
                    continue
                for a_pos_idx, (_orig_c_pos, ac) in enumerate(auth_choices):
                    if a_pos_idx in used_auth:
                        continue
                    if ic[0] == ac[0]:
                        used_ind.add(i_idx)
                        used_auth.add(a_pos_idx)
                        paired_cands.append((i_idx, a_pos_idx))
                        break

            rule_ok = (len(used_ind) == len(ind_cands) == len(auth_choices)) and (gap_err is None)
            out_edges: List[Tuple[int, int, str]] = []

            for i_idx, a_pos_idx in paired_cands:
                ic = ind_cands[i_idx]
                orig_c_pos, ac = auth_choices[a_pos_idx]
                w_code, ind_rlbl, ind_canon, next_ind_mid, bkey_b, b_term = ic
                _, auth_rlbl, auth_canon, auth_after_mid, auth_replies = ac

                white_individual_cands_compared += 1
                rule_label_mapping[ind_rlbl].add(auth_rlbl)
                if ind_rlbl == auth_rlbl:
                    raw_rule_exact_matches += 1
                elif ind_canon == auth_canon:
                    raw_rule_format_diffs += 1
                else:
                    rule_ok = False

                # Check terminal agreement before creating Black paired state
                if b_term == TERM_ILLEGAL_MOVE:
                    lflags |= LMISMATCH_TERMINAL
                    continue

                b_pid = get_or_create_black_pair(
                    bkey_b=bkey_b,
                    ind_mid=next_ind_mid,
                    auth_mid=auth_after_mid,
                    auth_nid=aref,
                    choice_pos=orig_c_pos,
                    auth_replies=auth_replies,
                )
                out_edges.append((b_pid, w_code, ind_canon))

            if rule_ok:
                white_rule_code_matches += 1
            else:
                lflags |= LMISMATCH_RULE_CODES
                white_rule_code_mismatches += 1
                if len(mismatch_samples["rule_codes"]) < 25:
                    mismatch_samples["rule_codes"].append(
                        {
                            "fen": fen_from_key(bkey),
                            "independent_memory": ind_memories[ind_mid].short_label(),
                            "author_memory": ag.memories[ag.node_mem_id[aref]],
                            "independent_candidates": [
                                {"uci": decode_move_uci(x[0]), "rule": x[1], "code": x[2]} for x in ind_cands
                            ],
                            "author_candidates": [
                                {"uci": decode_move_uci(iv[1][0]), "rule": iv[1][1], "code": iv[1][2]}
                                for iv in auth_choices
                            ],
                        }
                    )

            p_local_flags[pid] = lflags
            p_adj_temp[pid] = tuple(out_edges)

        else:
            # Black-to-move paired state
            black_states_count += 1
            b_term, ind_replies = eval_ind_black(bkey)
            auth_sig = black_pair_expected_sig[pid]
            lflags = 0

            if len(ind_replies) == 0:
                black_term_states_count += 1
                # Verify terminal classification matches author's terminal marker
                ind_is_mate = (b_term == TERM_CHECKMATE)
                auth_is_mate = (aref == AUTH_MEM_TERMINAL_MATE) and (len(auth_sig) == 0)
                if ind_is_mate != auth_is_mate or len(auth_sig) != 0:
                    lflags |= LMISMATCH_TERMINAL | LMISMATCH_BLACK_REPLIES
                    black_reply_set_mismatches += 1
                    if len(mismatch_samples["terminal_or_black_replies"]) < 25:
                        mismatch_samples["terminal_or_black_replies"].append(
                            {
                                "fen": fen_from_key(bkey),
                                "independent_terminal": "CHECKMATE" if ind_is_mate else "NON_MATE",
                                "author_terminal": auth_mem_display(ag, aref),
                            }
                        )
                else:
                    black_reply_set_matches += 1
                p_local_flags[pid] = lflags
                p_adj_temp[pid] = ()
            else:
                black_nonterm_states_count += 1
                ind_sig = tuple((mc, is_cap) for mc, is_cap, _nbk in ind_replies)
                auth_cap_sig = tuple((mc, tgt == NO_EDGE) for mc, tgt in auth_sig)
                if ind_sig != auth_cap_sig:
                    lflags |= LMISMATCH_BLACK_REPLIES
                    black_reply_set_mismatches += 1
                    if len(mismatch_samples["terminal_or_black_replies"]) < 25:
                        mismatch_samples["terminal_or_black_replies"].append(
                            {
                                "fen": fen_from_key(bkey),
                                "independent_replies": [
                                    {"uci": decode_move_uci(mc), "capture": cap} for mc, cap in ind_sig
                                ],
                                "author_replies": [
                                    {"uci": decode_move_uci(mc), "capture": cap} for mc, cap in auth_cap_sig
                                ],
                            }
                        )
                else:
                    black_reply_set_matches += 1

                auth_by_move = {mc: tgt for mc, tgt in auth_sig}
                out_edges_b: List[Tuple[int, int, str]] = []
                for mc, is_cap, next_w_bkey in ind_replies:
                    black_individual_replies_compared += 1
                    if is_cap:
                        continue
                    tgt_auth_nid = auth_by_move.get(mc, NO_EDGE)
                    if tgt_auth_nid == NO_EDGE:
                        continue
                    if ag.node_bkey[tgt_auth_nid] != next_w_bkey:
                        lflags |= LMISMATCH_BLACK_REPLIES
                        continue
                    w_pid = get_or_create_white_pair(next_w_bkey, ind_mid, tgt_auth_nid)
                    out_edges_b.append((w_pid, mc, "BLACK_REPLY"))

                p_local_flags[pid] = lflags
                p_adj_temp[pid] = tuple(out_edges_b)

    # 4. Propagate `future_behaviour_mismatch` via reverse BFS over the paired product graph
    num_paired = len(p_side)
    log_fn(
        f"[{utc_now_iso()}] Paired product graph complete: {num_paired:,} paired states "
        f"({white_states_count:,} White, {black_states_count:,} Black; RSS={rss_mib():.1f} MiB). "
        f"Auditing future successor behaviour..."
    )

    rev_adj: List[List[int]] = [[] for _ in range(num_paired)]
    for u in range(num_paired):
        for dst_pid, _mc, _rl in p_adj_temp[u]:
            rev_adj[dst_pid].append(u)

    future_mismatch = bytearray(num_paired)
    rq: deque[int] = deque()
    for u in range(num_paired):
        if p_local_flags[u] != 0:
            future_mismatch[u] = 1
            rq.append(u)

    while rq:
        v = rq.popleft()
        for u in rev_adj[v]:
            if not future_mismatch[u]:
                future_mismatch[u] = 1
                rq.append(u)

    del rev_adj

    # 5. Stream `comparison-states.jsonl` and tally successor-memory equivalence statistics
    states_jsonl_path = out_dir / "comparison-states.jsonl"
    w2b_succ_total = 0
    w2b_succ_future_mismatched = 0
    b2w_succ_total = 0
    b2w_succ_future_mismatched = 0
    coupling_stats: Dict[Tuple[str, str, str], List[int]] = defaultdict(lambda: [0, 0, 0])
    jsonl_records_written = 0

    log_fn(
        f"[{utc_now_iso()}] Streaming paired-state comparison records to {states_jsonl_path} "
        f"(mismatches_only={mismatches_only_jsonl})..."
    )

    with states_jsonl_path.open("w", encoding="utf-8") as jf:
        for pid in range(num_paired):
            side = p_side[pid]
            bkey = p_bkey[pid]
            ind_mid = p_ind_mem[pid]
            aref = p_auth_ref[pid]
            loc_ok = (p_local_flags[pid] == 0)
            fut_ok = (future_mismatch[pid] == 0)
            all_ok = loc_ok and fut_ok

            ind_m_str = ind_memories[ind_mid].short_label()
            auth_m_str = ag.memories[ag.node_mem_id[aref]] if side == TURN_WHITE else auth_mem_display(ag, aref)
            side_tok = "w" if side == TURN_WHITE else "b"

            cst = coupling_stats[(side_tok, ind_m_str, auth_m_str)]
            cst[0] += 1
            if fut_ok:
                cst[1] += 1
            else:
                cst[2] += 1

            edges_out = p_adj_temp[pid]
            if side == TURN_WHITE:
                for dst_pid, _mc, _rl in edges_out:
                    w2b_succ_total += 1
                    if future_mismatch[dst_pid]:
                        w2b_succ_future_mismatched += 1
            else:
                for dst_pid, _mc, _rl in edges_out:
                    b2w_succ_total += 1
                    if future_mismatch[dst_pid]:
                        b2w_succ_future_mismatched += 1

            if mismatches_only_jsonl and all_ok:
                continue

            if side == TURN_WHITE:
                gap_err, ind_cands = eval_ind_white(bkey, ind_mid)
                auth_choices_raw = extract_author_node_choices(ag, aref)
                auth_choices_sorted = sorted(
                    auth_choices_raw,
                    key=lambda ac: (decode_move_uci(ac[0]), ac[2], auth_mem_display(ag, ac[3])),
                )
                rec = {
                    "paired_state_id": pid,
                    "fen": fen_from_key(bkey),
                    "side_to_move": "w",
                    "independent_memory": ind_m_str,
                    "author_memory": auth_m_str,
                    "independent_candidates": [
                        {
                            "uci": decode_move_uci(x[0]),
                            "rule_raw": x[1],
                            "rule_code": x[2],
                            "next_memory": ind_memories[x[3]].short_label(),
                        }
                        for x in ind_cands
                    ],
                    "author_candidates": [
                        {
                            "uci": decode_move_uci(ac[0]),
                            "rule_raw": ac[1],
                            "rule_code": ac[2],
                            "next_memory": auth_mem_display(ag, ac[3]),
                        }
                        for ac in auth_choices_sorted
                    ],
                    "paired_successors": [
                        {
                            "white_uci": decode_move_uci(mc),
                            "rule_code": rl,
                            "paired_state_id": dst_pid,
                            "independent_next_memory": ind_memories[p_ind_mem[dst_pid]].short_label(),
                            "author_next_memory": auth_mem_display(ag, p_auth_ref[dst_pid]),
                            "future_behaviour_matched": not bool(future_mismatch[dst_pid]),
                        }
                        for dst_pid, mc, rl in edges_out
                    ],
                    "white_moves_matched": not bool(p_local_flags[pid] & LMISMATCH_WHITE_MOVES),
                    "rule_codes_matched": not bool(p_local_flags[pid] & LMISMATCH_RULE_CODES),
                    "local_matched": loc_ok,
                    "future_behaviour_matched": fut_ok,
                    "matched": all_ok,
                }
                if gap_err is not None:
                    rec["independent_gap"] = gap_err
            else:
                _b_term, ind_replies = eval_ind_black(bkey)
                auth_sig = black_pair_expected_sig[pid]
                rec = {
                    "paired_state_id": pid,
                    "fen": fen_from_key(bkey),
                    "side_to_move": "b",
                    "independent_memory": ind_m_str,
                    "author_memory": auth_m_str,
                    "independent_legal_replies": [
                        {"uci": decode_move_uci(mc), "rook_captured": is_cap}
                        for mc, is_cap, _nbk in ind_replies
                    ],
                    "author_legal_replies": [
                        {"uci": decode_move_uci(mc), "rook_captured": (tgt == NO_EDGE)}
                        for mc, tgt in auth_sig
                    ],
                    "paired_successors": [
                        {
                            "black_uci": decode_move_uci(mc),
                            "paired_state_id": dst_pid,
                            "independent_next_memory": ind_memories[p_ind_mem[dst_pid]].short_label(),
                            "author_next_memory": ag.memories[ag.node_mem_id[p_auth_ref[dst_pid]]],
                            "future_behaviour_matched": not bool(future_mismatch[dst_pid]),
                        }
                        for dst_pid, mc, _rl in edges_out
                    ],
                    "black_replies_matched": not bool(p_local_flags[pid] & (LMISMATCH_BLACK_REPLIES | LMISMATCH_TERMINAL)),
                    "local_matched": loc_ok,
                    "future_behaviour_matched": fut_ok,
                    "matched": all_ok,
                }
            jf.write(json.dumps(rec, separators=(",", ":")) + "\n")
            jsonl_records_written += 1

    locally_mismatched_states = sum(1 for u in range(num_paired) if p_local_flags[u] != 0)
    future_mismatched_states = sum(1 for u in range(num_paired) if future_mismatch[u] != 0)
    total_succ_compared = w2b_succ_total + b2w_succ_total
    total_succ_mismatched = w2b_succ_future_mismatched + b2w_succ_future_mismatched

    start_sets_identical = (len(only_ind) == 0) and (len(only_auth) == 0)
    all_L_identical = (L_mismatched == 0) and (outcome_mismatched == 0)
    all_w_moves_identical = (white_move_set_mismatches == 0)
    all_rules_identical = (white_rule_code_mismatches == 0)
    all_b_replies_identical = (black_reply_set_mismatches == 0)
    all_succ_equivalent = (total_succ_mismatched == 0) and (future_mismatched_states == 0)

    complete_equiv = (
        exhaustive_domain
        and start_sets_identical
        and all_L_identical
        and all_w_moves_identical
        and all_rules_identical
        and all_b_replies_identical
        and all_succ_equivalent
    )

    completed_utc = utc_now_iso()
    summary: Dict[str, object] = {
        "schema_version": "1.0",
        "started_at_utc": started_utc,
        "completed_at_utc": completed_utc,
        "command": command_str,
        "cwd": os.getcwd(),
        "peak_rss_mib": round(rss_mib(), 2),
        "sha256_hashes": file_hashes or {},
        "author_export_header": {
            "source_build_id": ag.source_build_id,
            "method_name": ag.method_name,
            "author_total_nodes": len(ag.node_bkey),
            "author_total_edges": len(ag.edge_white_move),
            "author_internal_dp_value_mismatches": auth_internal_val_mismatches,
        },
        "frozen_stage2_per_start_cross_checked": frozen_tsv_verified,
        "states_jsonl_output": {
            "path": str(states_jsonl_path),
            "mode": "mismatches_only" if mismatches_only_jsonl else "all_reachable_paired_states",
            "records_written": jsonl_records_written,
            "regenerate_all_records_command": regenerate_all_cmd,
        },
        "starts": {
            "exhaustive_domain": exhaustive_domain,
            "independent_legal_starts": len(ind_start_bkeys),
            "author_root_starts": len(ag.root_bkey_to_nid) if exhaustive_domain else len(common_bkeys),
            "common_starts": len(common_bkeys),
            "starts_only_in_independent": len(only_ind),
            "starts_only_in_author": len(only_auth),
            "per_start_L_compared": len(common_bkeys),
            "per_start_L_matched": L_matched,
            "per_start_L_mismatched": L_mismatched,
            "per_start_outcome_mismatched": outcome_mismatched,
            "independent_sum_L": ind_sum_L,
            "author_sum_L": auth_sum_L,
            "independent_max_L": ind_max_L,
            "author_max_L": auth_max_L,
        },
        "paired_states": {
            "total_paired_states": num_paired,
            "white_paired_states": white_states_count,
            "black_paired_states": black_states_count,
            "black_nonterminal_paired_states": black_nonterm_states_count,
            "black_terminal_paired_states": black_term_states_count,
            "paired_states_locally_matched": num_paired - locally_mismatched_states,
            "paired_states_locally_mismatched": locally_mismatched_states,
            "paired_states_future_behaviour_matched": num_paired - future_mismatched_states,
            "paired_states_future_behaviour_mismatched": future_mismatched_states,
        },
        "white_candidate_comparisons": {
            "white_candidate_sets_compared": white_states_count,
            "white_candidate_sets_move_matched": white_move_set_matches,
            "white_candidate_sets_move_mismatched": white_move_set_mismatches,
            "white_candidate_sets_canonical_rule_matched": white_rule_code_matches,
            "white_candidate_sets_canonical_rule_mismatched": white_rule_code_mismatches,
            "white_individual_candidates_compared": white_individual_cands_compared,
            "raw_rule_label_exact_matches": raw_rule_exact_matches,
            "raw_rule_label_format_only_differences": raw_rule_format_diffs,
            "observed_rule_label_correspondence": {
                k: sorted(v) for k, v in sorted(rule_label_mapping.items())
            },
        },
        "black_reply_comparisons": {
            "black_reply_sets_compared": black_states_count,
            "black_reply_sets_matched": black_reply_set_matches,
            "black_reply_sets_mismatched": black_reply_set_mismatches,
            "black_individual_replies_compared": black_individual_replies_compared,
        },
        "successor_memory_comparisons": {
            "white_to_black_successor_memories_compared": w2b_succ_total,
            "white_to_black_successor_memories_future_matched": w2b_succ_total - w2b_succ_future_mismatched,
            "white_to_black_successor_memories_future_mismatched": w2b_succ_future_mismatched,
            "black_to_white_successor_memories_compared": b2w_succ_total,
            "black_to_white_successor_memories_future_matched": b2w_succ_total - b2w_succ_future_mismatched,
            "black_to_white_successor_memories_future_mismatched": b2w_succ_future_mismatched,
            "total_successor_memory_transitions_compared": total_succ_compared,
            "total_successor_memory_transitions_future_matched": total_succ_compared - total_succ_mismatched,
            "total_successor_memory_transitions_future_mismatched": total_succ_mismatched,
            "observed_memory_couplings": [
                {
                    "side_to_move": k[0],
                    "independent_memory": k[1],
                    "author_memory": k[2],
                    "paired_state_count": vals[0],
                    "future_matched_count": vals[1],
                    "future_mismatched_count": vals[2],
                }
                for k, vals in sorted(coupling_stats.items())
            ],
        },
        "mismatches": {
            "starts_only_in_independent": only_ind[:50],
            "starts_only_in_author": only_auth[:50],
            "per_start_L_mismatches": L_mismatch_samples,
            "white_move_mismatches": mismatch_samples["white_moves"],
            "rule_code_mismatches": mismatch_samples["rule_codes"],
            "terminal_or_black_reply_mismatches": mismatch_samples["terminal_or_black_replies"],
        },
        "equivalence_verdict": {
            "exhaustive_domain": exhaustive_domain,
            "start_sets_identical": start_sets_identical,
            "all_per_start_L_identical": all_L_identical,
            "all_white_candidate_moves_identical": all_w_moves_identical,
            "all_canonical_rule_ids_identical": all_rules_identical,
            "all_black_legal_replies_identical": all_b_replies_identical,
            "all_successor_memories_behaviourally_equivalent": all_succ_equivalent,
            "complete_equivalence_established": complete_equiv,
        },
    }

    summary_path = out_dir / "comparison-summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    log_fn(
        f"[{utc_now_iso()}] Wrote {summary_path} and {jsonl_records_written:,} JSONL records "
        f"(complete_equivalence_established={complete_equiv}, RSS={rss_mib():.1f} MiB)."
    )
    return summary


def collect_stage3_hashes(work_dir: Path, author_tsv: Path) -> Dict[str, str]:
    tracked = [
        "instructions.md",
        "03-compare.md",
        "reading.md",
        "selector.py",
        "measure_harness.py",
        "compare_harness.py",
        "run-compare.sh",
    ]
    out: Dict[str, str] = {}
    for rel in tracked:
        p = work_dir / rel
        if p.exists():
            out[rel] = sha256_file(p)
    if author_tsv.exists():
        out[author_tsv.name] = sha256_file(author_tsv)
    half_rs = work_dir / "author-source" / "src" / "krk" / "half.rs"
    if half_rs.exists():
        out["author-source/src/krk/half.rs"] = sha256_file(half_rs)
    meas_rs = work_dir / "author-source" / "src" / "bin" / "support" / "measurement.rs"
    if meas_rs.exists():
        out["author-source/src/bin/support/measurement.rs"] = sha256_file(meas_rs)
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Stage-3 paired-state comparison harness (`selector.py` vs `author-graph.tsv`)."
    )
    parser.add_argument(
        "--author-graph",
        type=Path,
        default=Path("/work/author-graph.tsv"),
        help="Path to `author-graph.tsv` exported by `print_graph`.",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--all-starts",
        action="store_true",
        help="Compare over all independently enumerated legal KRK starts.",
    )
    group.add_argument(
        "--fens-file",
        type=Path,
        help="Compare only over start FENs listed in this file (bounded control mode).",
    )
    parser.add_argument(
        "--verify-frozen-per-start",
        type=Path,
        default=None,
        help="Optional path to Stage-2 `per-start.tsv` to cross-verify `L_ind(s)`.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("/work/comparison-results"),
        help="Output directory for `comparison-summary.json` and `comparison-states.jsonl`.",
    )
    parser.add_argument(
        "--mismatches-only",
        action="store_true",
        help="Write only mismatching records to `comparison-states.jsonl`.",
    )
    args = parser.parse_args(argv)

    work_dir = Path("/work")
    hashes = collect_stage3_hashes(work_dir, args.author_graph)
    cmd_str = " ".join([sys.executable, *sys.argv])
    regen_cmd = (
        f"python3 /work/compare_harness.py --author-graph {args.author_graph} "
        f"{'--all-starts' if args.all_starts else f'--fens-file {args.fens_file}'} "
        f"--out-dir {args.out_dir}"
    )

    ag = load_author_graph_tsv(args.author_graph, log_fn=print)
    if args.all_starts:
        starts = enumerate_all_legal_krk_starts()
        exhaustive = True
    else:
        raw_lines = [
            ln.strip()
            for ln in args.fens_file.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        starts = [parse_fen_to_bkey(fn) for fn in raw_lines]
        exhaustive = False

    compare_implementations(
        ag=ag,
        ind_start_bkeys=starts,
        out_dir=args.out_dir,
        selector_fn=frozen_select_candidates,
        frozen_per_start_tsv=args.verify_frozen_per_start,
        mismatches_only_jsonl=args.mismatches_only,
        exhaustive_domain=exhaustive,
        command_str=cmd_str,
        regenerate_all_cmd=regen_cmd,
        file_hashes=hashes,
        log_fn=print,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
