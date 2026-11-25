#!/usr/bin/env python3
"""Complete state-graph comparator between the frozen independent KRK selector
(/work/krk_quarter_board.py) and the author's production graph
(/work/author-comparison/author-graph.tsv.gz).

Design guarantees:
1. Imports and calls the frozen `krk_quarter_board.py` unmodified (or a pluggable
   control selector for positive/negative verification tests).
2. Validates the author graph's `source` identity and uncompressed SHA-256 against
   `build-identity.json`, checks structural integrity of every node and edge, and
   verifies exact legal domain completeness against independently enumerated KRK
   White-to-move starts (`175,168`).
3. Traverses every paired reachable state `(board, ind_state, auth_node_id)` from
   every legal start, comparing:
   - current semantic memory (across representations without assuming identical raw
     names or initialization timing),
   - every White candidate variant (preserving duplicate-UCI / different-memory
     variants via 1-to-1 variant matching instead of taking `matching[0]`),
   - semantic rule labels,
   - terminal results (checkmate, stalemate, rook capture, failure flags),
   - every legal Black reply,
   - every successor board and successor semantic memory.
4. Keeps coverage and mismatches distinct: follows all common corresponding
   branches even when a memory or rule-label discrepancy is detected, and reports
   any unpaired variants, unpaired replies, or unvisited/unreachable author nodes
   explicitly.
5. Compares every root's independent `L(s)` (from `per-start-records.jsonl.gz`) to
   its author root value without inferring equivalence from lengths alone.
6. Emits `comparison-summary.json` and `comparison-states.jsonl` (supporting both
   `--states-mode all` and `--states-mode mismatches` with exact regeneration
   command).
"""

from __future__ import annotations

import argparse
from collections import Counter, OrderedDict, deque
from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
import hashlib
import json
import os
import re
import resource
import sys
import time
from typing import Any, Protocol

import chess

import krk_quarter_board as kqb
import measure_krk as mk


def sha256_file(path: str) -> str | None:
    if not path or not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Author memory & rule label normalization (semantic mapping)
# ---------------------------------------------------------------------------

AUTHOR_PLAY_RE = re.compile(
    r"^Quarter\(Play \{\s*"
    r"quick_task: (true|false),\s*"
    r"quick_remaining: (\d+),\s*"
    r"r2_rook_pending: (true|false),\s*"
    r"finish_pending: (true|false),\s*"
    r"quick_from_b1: (true|false)\s*"
    r"\}\)$"
)


@dataclass(frozen=True)
class AuthorPlay:
    quick_task: bool
    quick_remaining: int
    r2_rook_pending: bool
    finish_pending: bool
    quick_from_b1: bool

    @staticmethod
    def ordinary() -> "AuthorPlay":
        return AuthorPlay(False, 0, False, False, False)

    def is_ordinary(self) -> bool:
        return (
            not self.quick_task
            and self.quick_remaining == 0
            and not self.r2_rook_pending
            and not self.finish_pending
            and not self.quick_from_b1
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "quick_task": self.quick_task,
            "quick_remaining": self.quick_remaining,
            "r2_rook_pending": self.r2_rook_pending,
            "finish_pending": self.finish_pending,
            "quick_from_b1": self.quick_from_b1,
        }


def parse_author_play(raw: str) -> AuthorPlay | None:
    m = AUTHOR_PLAY_RE.match(raw.strip())
    if not m:
        return None
    return AuthorPlay(
        quick_task=(m.group(1) == "true"),
        quick_remaining=int(m.group(2)),
        r2_rook_pending=(m.group(3) == "true"),
        finish_pending=(m.group(4) == "true"),
        quick_from_b1=(m.group(5) == "true"),
    )


AUTHOR_LABEL_MAP: dict[str, str] = {
    "1.1(1) Prepare rook waiting move": "1.1(1) Prepare",
    "1.1(1) Rank mate": "1.1(1) Rank mate",
    "1.1(1) File mate": "1.1(1) File mate",
    "1.1(2) Rook waiting move": "1.1(2) Wait",
    "1.1(3) Rank mate": "1.1(3) Rank mate",
    "1.1(3) File mate": "1.1(3) File mate",
    "1.2 Build the quarter cage": "1.2",
    "1.3 Connect": "1.3",
    "1.4 Prepare the connection": "1.4",
    "2.1(1) Prepare rook waiting move": "2.1(1) Prepare",
    "2.1(1) Rank mate": "2.1(1) Rank mate",
    "2.1(1) File mate": "2.1(1) File mate",
    "2.1(2) Rook waiting move": "2.1(2) Wait",
    "2.1(3) Rank mate": "2.1(3) Rank mate",
    "2.1(3) File mate": "2.1(3) File mate",
    "2.2 Build with the rook": "2.2",
    "2.3 Step the rook off the shared line": "2.3",
    "3.1 Shrink": "3.1",
    "3.2 King to shrink target": "3.2(1)",
    "3.2(2) Shrink with rook": "3.2(2)",
    "3.3 King waiting move": "3.3",
    "3.4 Approach": "3.4",
    "4.R1 Approach or reach the rook cage lock square": "4.R1",
    "4.R2 Build the target cage": "4.R2",
    "4.R3 King backward step to force shrinking": "4.R3",
    "4.R4 Approach the king cage lock square": "4.R4",
    "4.F1 Approach or reach the rook cage lock square": "4.F1",
    "4.F2 Build the target cage": "4.F2",
    "4.F3 King backward step to force shrinking": "4.F3",
    "4.F4 Approach the king cage lock square": "4.F4",
    "5.R1 Mate": "5.R1",
    "5.R2 Rook waiting move": "5.R2(1)",
    "5.R2(2) Rank mate": "5.R2(2)",
    "5.F1 Mate": "5.F1",
    "5.F2 Rook waiting move": "5.F2(1)",
    "5.F2(2) File mate": "5.F2(2)",
}


def normalize_author_label(raw: str) -> str:
    return AUTHOR_LABEL_MAP.get(raw, f"RAW_AUTH:{raw}")


def normalize_ind_rule(rule_id: str, input_state: kqb.MethodState) -> str:
    direct = {
        "1.2": "1.2", "1.3": "1.3", "1.4": "1.4",
        "2.2": "2.2", "2.3": "2.3",
        "3.1": "3.1", "3.2.1": "3.2(1)", "3.2.2": "3.2(2)", "3.3": "3.3", "3.4": "3.4",
        "4.R1": "4.R1", "4.R2": "4.R2", "4.R3": "4.R3", "4.R4": "4.R4",
        "4.F1": "4.F1", "4.F2": "4.F2", "4.F3": "4.F3", "4.F4": "4.F4",
        "5.R1": "5.R1", "5.R2.1": "5.R2(1)", "5.R2.2": "5.R2(2)",
        "5.F1": "5.F1", "5.F2.1": "5.F2(1)", "5.F2.2": "5.F2(2)",
        "1.1->Corner.A.1": "1.1(1) Prepare",
        "1.1->Corner.B.1": "1.1(1) Prepare",
        "1.1->Corner.A.mate": "1.1(1) Rank mate",
        "1.1->Corner.B.mate": "1.1(1) File mate",
        "2.1->Corner.A.1": "2.1(1) Prepare",
        "2.1->Corner.B.1": "2.1(1) Prepare",
        "2.1->Corner.A.mate": "2.1(1) Rank mate",
        "2.1->Corner.B.mate": "2.1(1) File mate",
    }
    if rule_id in direct:
        return direct[rule_id]
    p = input_state.phase
    prefix = "1.1" if p == 1 else ("2.1" if p == 2 else f"P{p}")
    if rule_id in ("Corner.A.2", "Corner.B.2"):
        return f"{prefix}(2) Wait"
    if rule_id == "Corner.A.3":
        return f"{prefix}(3) Rank mate"
    if rule_id == "Corner.B.3":
        return f"{prefix}(3) File mate"
    return f"RAW_IND:{rule_id}"


# ---------------------------------------------------------------------------
# Semantic memory equivalence across representations
# ---------------------------------------------------------------------------

def board_ordinary_phase_and_p4(board: chess.Board) -> tuple[int, tuple[str, int, int] | None]:
    """Compute the board-implied ordinary phase (1..5) and, if Phase 4, (branch, r_lock, k_lock)."""
    if not kqb.is_connected(board):
        return 1, None
    if kqb.is_target_cage(board):
        return 5, None
    cage = kqb.get_quarter_cage(board)
    if cage is None or not cage.is_valid:
        return 2, None
    if not cage.is_one_line:
        return 3, None
    r_lock, k_lock = cage.lock_squares()
    branch = "R" if cage.is_one_rank else "F"
    return 4, (branch, r_lock, k_lock)


def post_wait_finish_branch(board: chess.Board) -> str | None:
    """Detect whether `board` is in a post-wait Phase 5 mating shape ('R' or 'F')."""
    wk, wr, bk = kqb.get_krk_pieces(board)
    if wr is None or bk not in kqb.CORNERS:
        return None
    cf, cr = chess.square_file(bk), chess.square_rank(bk)
    df = 1 if cf == 0 else -1
    dr = 1 if cr == 0 else -1
    # Rank finish post-wait: WK at (cf + df, cr + 2*dr), R at (cf + 2*df, cr + 2*dr)
    if wk == chess.square(cf + df, cr + 2 * dr) and wr == chess.square(cf + 2 * df, cr + 2 * dr):
        return "R"
    # File finish post-wait: WK at (cf + 2*df, cr + dr), R at (cf + 2*df, cr + 2*dr)
    if wk == chess.square(cf + 2 * df, cr + dr) and wr == chess.square(cf + 2 * df, cr + 2 * dr):
        return "F"
    return None


def resolve_ind_effective_ordinary_phase(board: chess.Board, ind_state: kqb.MethodState) -> int | None:
    """Resolve the effective ordinary phase (1..5) that `ind_state` enters on `board`."""
    if ind_state.mode == "continue_rule":
        return ind_state.phase
    if ind_state.mode != "proceed_phase" or ind_state.phase is None:
        return None
    p = ind_state.phase
    while p <= 5:
        if p == 1:
            if not kqb.is_connected(board):
                return 1
            p = 2
        elif p == 2:
            cage = kqb.get_quarter_cage(board)
            if cage is None or cage.is_invalid:
                return 2
            p = 3
        elif p == 3:
            cage = kqb.get_quarter_cage(board)
            if cage is None or not cage.is_one_line:
                return 3
            p = 4
        elif p == 4:
            if not kqb.is_target_cage(board):
                return 4
            p = 5
        elif p == 5:
            if kqb.is_target_cage(board):
                return 5
            p = 6
    return None


def compare_semantic_memory(
    board: chess.Board,
    ind_state: kqb.MethodState,
    auth_play: AuthorPlay | None,
) -> tuple[bool, list[str]]:
    """Compare semantic equivalence of independent `MethodState` and author `AuthorPlay` on `board`.

    Handles representation differences (explicit phase/rule/Phase-4 lock memory vs.
    position-derived ordinary dispatch) while catching every real semantic discrepancy:
    - manoeuvre kind / step / origin-phase mismatch,
    - invalid mutually-exclusive author flags,
    - ordinary effective phase disagreement,
    - Phase 4 fixed lock-square or R/F branch disagreement.
    """
    reasons: list[str] = []
    if auth_play is None:
        return False, ["unparseable_author_memory"]

    # Validate mutual exclusivity of author flags
    active_flags = int(auth_play.quick_task) + int(auth_play.r2_rook_pending) + int(auth_play.finish_pending)
    if active_flags > 1:
        reasons.append(f"invalid_author_memory_flags:multiple_manoeuvres:{auth_play}")
    if auth_play.quick_task and auth_play.quick_remaining not in (1, 2):
        reasons.append(f"invalid_author_memory_flags:quick_remaining={auth_play.quick_remaining}")
    if not auth_play.quick_task and (auth_play.quick_remaining != 0 or auth_play.quick_from_b1):
        reasons.append(f"invalid_author_memory_flags:stale_quick_fields:{auth_play}")

    # Semantic manoeuvre tuple for independent side
    if ind_state.mode == "manoeuvre":
        if ind_state.manoeuvre in ("Corner.A", "Corner.B"):
            ind_sem = ("corner", ind_state.manoeuvre, ind_state.phase, ind_state.manoeuvre_step)
        elif ind_state.manoeuvre == "3.2" and ind_state.manoeuvre_step == 2:
            ind_sem = ("r2_rook",)
        elif ind_state.manoeuvre in ("5.R2", "5.F2") and ind_state.manoeuvre_step == 2:
            ind_sem = ("finish_mate", "R" if ind_state.manoeuvre == "5.R2" else "F")
        else:
            ind_sem = ("unknown_ind_manoeuvre", ind_state.manoeuvre, ind_state.manoeuvre_step)
    elif ind_state.mode in ("proceed_phase", "continue_rule"):
        ind_sem = ("ordinary",)
    else:
        ind_sem = ("other_ind_mode", ind_state.mode)

    # Semantic manoeuvre tuple for author side
    if auth_play.quick_task:
        wk, _, _ = kqb.get_krk_pieces(board)
        auth_corner_branch = "Corner.A" if chess.square_file(wk) in (0, 7) else "Corner.B"
        auth_sem = ("corner", auth_corner_branch, 2 if auth_play.quick_from_b1 else 1, 4 - auth_play.quick_remaining)
    elif auth_play.r2_rook_pending:
        auth_sem = ("r2_rook",)
    elif auth_play.finish_pending:
        auth_sem = ("finish_mate", post_wait_finish_branch(board))
    else:
        auth_sem = ("ordinary",)

    if ind_sem != auth_sem:
        reasons.append(f"manoeuvre_state_mismatch:ind={ind_sem} vs auth={auth_sem}")
        return False, reasons

    if ind_sem == ("ordinary",):
        auth_phase, board_p4 = board_ordinary_phase_and_p4(board)
        ind_phase = resolve_ind_effective_ordinary_phase(board, ind_state)
        if ind_phase != auth_phase:
            reasons.append(f"ordinary_phase_mismatch:ind_phase={ind_phase} vs auth_board_phase={auth_phase}")
        # If independent holds remembered Phase 4 lock squares / branch, verify exact match with board!
        if (
            ind_state.phase4_branch is not None
            or ind_state.rook_lock_sq is not None
            or ind_state.king_lock_sq is not None
        ):
            if board_p4 is None:
                reasons.append(
                    f"phase4_fixed_target_mismatch:ind_has_p4=({ind_state.phase4_branch},"
                    f"{ind_state.rook_lock_sq},{ind_state.king_lock_sq}) but board_phase={auth_phase}"
                )
            else:
                ind_p4 = (ind_state.phase4_branch, ind_state.rook_lock_sq, ind_state.king_lock_sq)
                if ind_p4 != board_p4:
                    reasons.append(f"phase4_fixed_target_mismatch:ind={ind_p4} vs board={board_p4}")
        # If independent continues directly to 5.R1 or 5.F1, verify branch agrees with target cage orientation!
        if ind_state.mode == "continue_rule" and ind_state.rule in ("5.R1", "5.F1"):
            cage = kqb.get_quarter_cage(board)
            expected_b = "R" if (cage is not None and cage.is_one_rank) else ("F" if (cage is not None and cage.is_one_file) else None)
            ind_b = "R" if ind_state.rule == "5.R1" else "F"
            if expected_b != ind_b:
                reasons.append(f"phase5_branch_mismatch:ind={ind_state.rule} vs board_target_branch={expected_b}")

    return len(reasons) == 0, reasons


# ---------------------------------------------------------------------------
# Compact Author Graph Loader & Validator
# ---------------------------------------------------------------------------

class AuthorChoice:
    __slots__ = ("choice_idx", "white_uci", "raw_label", "norm_label", "replies")

    def __init__(
        self,
        choice_idx: int,
        white_uci: str,
        raw_label: str,
        replies: tuple[tuple[str | None, int | None], ...],
    ) -> None:
        self.choice_idx = choice_idx
        self.white_uci = white_uci
        self.raw_label = raw_label
        self.norm_label = normalize_author_label(raw_label)
        self.replies = replies


class AuthorNode:
    __slots__ = ("node_id", "is_root", "failed", "value", "fen", "wk", "wr", "bk", "raw_memory", "play", "choices")

    def __init__(
        self,
        node_id: int,
        is_root: bool,
        failed: bool,
        value: int | None,
        fen: str,
        wk: int,
        wr: int | None,
        bk: int,
        raw_memory: str,
        play: AuthorPlay | None,
    ) -> None:
        self.node_id = node_id
        self.is_root = is_root
        self.failed = failed
        self.value = value
        self.fen = fen
        self.wk = wk
        self.wr = wr
        self.bk = bk
        self.raw_memory = raw_memory
        self.play = play
        self.choices: tuple[AuthorChoice, ...] = ()


@dataclass
class LoadedAuthorGraph:
    source_runtime: str | None
    method_name: str | None
    uncompressed_sha256: str
    nodes: dict[int, AuthorNode]
    root_ids_by_bkey: dict[int, list[int]]
    structural_issues: dict[str, list[str]]
    reachable_from_author_roots: set[int]


def _open_maybe_gz(path: str):
    if path.endswith(".gz"):
        return gzip.open(path, "rb")
    return open(path, "rb")


def load_author_graph(path: str) -> LoadedAuthorGraph:
    """Load author-graph.tsv(.gz), compute uncompressed SHA-256, and check structural integrity."""
    h = hashlib.sha256()
    source_runtime: str | None = None
    method_name: str | None = None
    nodes: dict[int, AuthorNode] = {}
    root_ids_by_bkey: dict[int, list[int]] = {}
    raw_edges: dict[int, dict[int, list[tuple[str, str | None, int | None, str]]]] = {}

    issues: dict[str, list[str]] = {
        "malformed_line": [],
        "duplicate_node_id": [],
        "invalid_node_fen": [],
        "unparseable_author_memory": [],
        "dangling_edge_source": [],
        "inconsistent_choice_group": [],
        "dangling_edge_target": [],
    }

    def add_issue(kind: str, detail: str) -> None:
        lst = issues[kind]
        if len(lst) < 50:
            lst.append(detail)

    with _open_maybe_gz(path) as raw_fp:
        for lineno, raw_line in enumerate(raw_fp, start=1):
            h.update(raw_line)
            line = raw_line.decode("utf-8").rstrip("\r\n")
            if not line:
                continue
            parts = line.split("\t")
            tag = parts[0]
            if tag == "source":
                if len(parts) != 2:
                    add_issue("malformed_line", f"line {lineno}: {line}")
                else:
                    source_runtime = parts[1].strip()
            elif tag == "method":
                if len(parts) != 2:
                    add_issue("malformed_line", f"line {lineno}: {line}")
                else:
                    method_name = parts[1].strip()
            elif tag == "node":
                if len(parts) != 7:
                    add_issue("malformed_line", f"line {lineno}: {line}")
                    continue
                nid = int(parts[1])
                is_root = parts[2] == "1"
                failed = parts[3] == "1"
                val = None if parts[4] == "-" else int(parts[4])
                fen = parts[5]
                raw_mem = parts[6]
                if nid in nodes:
                    add_issue("duplicate_node_id", f"node {nid} at line {lineno}")
                play = parse_author_play(raw_mem)
                if play is None:
                    add_issue("unparseable_author_memory", f"node {nid}: {raw_mem}")
                try:
                    b = chess.Board(fen)
                    if not b.is_valid() or b.turn != chess.WHITE or b.castling_rights or b.ep_square is not None:
                        add_issue("invalid_node_fen", f"node {nid}: {fen}")
                    wk, wr, bk = kqb.get_krk_pieces(b)
                    if wr is None:
                        add_issue("invalid_node_fen", f"node {nid} missing rook: {fen}")
                except Exception as exc:
                    add_issue("invalid_node_fen", f"node {nid}: {fen} ({exc})")
                    wk, wr, bk = -1, None, -1
                anode = AuthorNode(nid, is_root, failed, val, fen, wk, wr, bk, raw_mem, play)
                nodes[nid] = anode
                if is_root and wk >= 0 and wr is not None:
                    bkey = mk.pack_board_key(wk, wr, bk, False)
                    root_ids_by_bkey.setdefault(bkey, []).append(nid)
            elif tag == "edge":
                if len(parts) != 7:
                    add_issue("malformed_line", f"line {lineno}: {line}")
                    continue
                src_id = int(parts[1])
                c_idx = int(parts[2])
                w_uci = parts[3]
                b_uci = None if parts[4] == "-" else parts[4]
                tgt_id = None if parts[5] == "-" else int(parts[5])
                label = parts[6]
                raw_edges.setdefault(src_id, {}).setdefault(c_idx, []).append((w_uci, b_uci, tgt_id, label))
            else:
                add_issue("malformed_line", f"line {lineno}: unknown tag {tag}")

    # Finalize choices on nodes and validate edge endpoints
    for src_id, cdict in raw_edges.items():
        if src_id not in nodes:
            add_issue("dangling_edge_source", f"edge references missing src_id={src_id}")
            continue
        choice_list: list[AuthorChoice] = []
        for c_idx in sorted(cdict):
            group = cdict[c_idx]
            w0, _, _, lbl0 = group[0]
            replies: list[tuple[str | None, int | None]] = []
            for w_uci, b_uci, tgt_id, lbl in group:
                if w_uci != w0 or lbl != lbl0:
                    add_issue(
                        "inconsistent_choice_group",
                        f"src={src_id} choice={c_idx}: ({w_uci},{lbl}) != ({w0},{lbl0})",
                    )
                if tgt_id is not None and tgt_id not in nodes:
                    add_issue("dangling_edge_target", f"src={src_id} choice={c_idx} tgt={tgt_id} missing")
                replies.append((b_uci, tgt_id))
            choice_list.append(AuthorChoice(c_idx, w0, lbl0, tuple(replies)))
        nodes[src_id].choices = tuple(choice_list)

    # Compute author-graph-internal reachability from author roots
    reachable: set[int] = set()
    dq: deque[int] = deque()
    for nid, anode in nodes.items():
        if anode.is_root:
            reachable.add(nid)
            dq.append(nid)
    while dq:
        cur = dq.popleft()
        for ch in nodes[cur].choices:
            for _, tgt in ch.replies:
                if tgt is not None and tgt in nodes and tgt not in reachable:
                    reachable.add(tgt)
                    dq.append(tgt)

    return LoadedAuthorGraph(
        source_runtime=source_runtime,
        method_name=method_name,
        uncompressed_sha256=h.hexdigest(),
        nodes=nodes,
        root_ids_by_bkey=root_ids_by_bkey,
        structural_issues=issues,
        reachable_from_author_roots=reachable,
    )


# ---------------------------------------------------------------------------
# Pluggable independent selector interface (frozen selector or control)
# ---------------------------------------------------------------------------

class IndSelectorProtocol(Protocol):
    name: str

    def initial_state(self) -> kqb.MethodState: ...

    def evaluate_white_turn(self, board: chess.Board, state: kqb.MethodState) -> kqb.StepResult: ...

    def advance_after_black_reply(
        self, board_after_black: chess.Board, active_state: kqb.MethodState, cont: kqb.Continuation
    ) -> tuple[kqb.MethodState, tuple[str, ...]]: ...


class FrozenIndependentSelector:
    name = "frozen_krk_quarter_board"

    def initial_state(self) -> kqb.MethodState:
        return kqb.initial_state()

    def evaluate_white_turn(self, board: chess.Board, state: kqb.MethodState) -> kqb.StepResult:
        return kqb.evaluate_white_turn(board, state)

    def advance_after_black_reply(
        self, board_after_black: chess.Board, active_state: kqb.MethodState, cont: kqb.Continuation
    ) -> tuple[kqb.MethodState, tuple[str, ...]]:
        return kqb.advance_after_black_reply(board_after_black, active_state, cont)


# ---------------------------------------------------------------------------
# Variant pairing (preserves identical-move / different-memory variants!)
# ---------------------------------------------------------------------------

@dataclass
class IndVariantInfo:
    idx: int
    white_uci: str
    raw_rule: str
    norm_rule: str
    cont_kind: str
    cont_desc: str
    illegal: bool
    is_checkmate: bool
    is_stalemate: bool
    post_white_fen: str
    # b_uci -> (rook_captured, next_triple_or_none, next_state_or_none, post_mm)
    replies: dict[str, tuple[bool, tuple[int, int, int] | None, kqb.MethodState | None, tuple[str, ...]]]


def _variant_match_score(
    ind_v: IndVariantInfo,
    auth_c: AuthorChoice,
    auth_nodes: dict[int, AuthorNode],
) -> tuple[int, int, int, int]:
    """Higher tuple = better semantic alignment between identical-UCI variants."""
    rule_ok = 1 if ind_v.norm_rule == auth_c.norm_label else 0
    # Terminal status check
    auth_term = len(auth_c.replies) == 1 and auth_c.replies[0][0] is None and auth_c.replies[0][1] is None
    ind_term = ind_v.illegal or ind_v.is_checkmate or ind_v.is_stalemate
    term_ok = 1 if auth_term == ind_term else 0
    if ind_term or auth_term:
        return (1 if (rule_ok and term_ok) else 0, term_ok, rule_ok, 0)

    auth_rep_map = {b_uci: tgt for b_uci, tgt in auth_c.replies if b_uci is not None}
    common_b = set(ind_v.replies.keys()) & set(auth_rep_map.keys())
    mem_matches = 0
    all_ok = (len(auth_rep_map) == len(ind_v.replies) == len(common_b)) and (len(auth_c.replies) == len(auth_rep_map))
    for b_uci in common_b:
        rook_cap, ntriple, nst, _ = ind_v.replies[b_uci]
        tgt = auth_rep_map[b_uci]
        if rook_cap:
            if tgt is None:
                mem_matches += 1
            else:
                all_ok = False
        else:
            if tgt is None or tgt not in auth_nodes or ntriple is None or nst is None:
                all_ok = False
            else:
                tn = auth_nodes[tgt]
                nwk, nwr, nbk = ntriple
                board_ok = (tn.wk == nwk and tn.wr == nwr and tn.bk == nbk)
                nb = mk.make_krk_board(nwk, nwr, nbk, chess.WHITE)
                sem_ok, _ = compare_semantic_memory(nb, nst, tn.play)
                if board_ok and sem_ok:
                    mem_matches += 1
                else:
                    all_ok = False
    exact = 1 if (all_ok and rule_ok and term_ok) else 0
    return (exact, mem_matches, rule_ok, len(common_b))


def pair_variants_for_move(
    ind_list: list[IndVariantInfo],
    auth_list: list[AuthorChoice],
    auth_nodes: dict[int, AuthorNode],
) -> tuple[list[tuple[IndVariantInfo, AuthorChoice]], list[IndVariantInfo], list[AuthorChoice]]:
    """1-to-1 matching of variants sharing a UCI move, never collapsing duplicates to [0]."""
    if len(ind_list) == 1 and len(auth_list) == 1:
        return [(ind_list[0], auth_list[0])], [], []

    scored_pairs: list[tuple[tuple[int, int, int, int], int, int]] = []
    for i, iv in enumerate(ind_list):
        for j, ac in enumerate(auth_list):
            scored_pairs.append((_variant_match_score(iv, ac, auth_nodes), i, j))
    # Sort best score first, deterministic tie-break on (i, j)
    scored_pairs.sort(key=lambda x: (-x[0][0], -x[0][1], -x[0][2], -x[0][3], x[1], x[2]))

    used_i: set[int] = set()
    used_j: set[int] = set()
    pairs: list[tuple[IndVariantInfo, AuthorChoice]] = []
    for _, i, j in scored_pairs:
        if i not in used_i and j not in used_j:
            used_i.add(i)
            used_j.add(j)
            pairs.append((ind_list[i], auth_list[j]))

    unpaired_i = [iv for i, iv in enumerate(ind_list) if i not in used_i]
    unpaired_j = [ac for j, ac in enumerate(auth_list) if j not in used_j]
    return pairs, unpaired_i, unpaired_j


# ---------------------------------------------------------------------------
# Main full-graph paired comparison engine
# ---------------------------------------------------------------------------

def run_comparison(
    *,
    author_graph_path: str,
    build_identity_path: str | None = None,
    independent_per_start_path: str | None = None,
    expected_starts: list[tuple[int, int, int]] | None = None,
    is_full_domain: bool = True,
    ind_selector: IndSelectorProtocol | None = None,
    summary_path: str | None = None,
    states_jsonl_path: str | None = None,
    states_mode: str = "mismatches",  # "mismatches" | "all"
    log_path: str | None = None,
    progress_every: int = 25000,
    command_str: str = "",
    regenerate_full_states_cmd: str = "",
) -> dict[str, Any]:
    """Compare frozen independent selector against loaded author graph over all paired reachable states."""
    if ind_selector is None:
        ind_selector = FrozenIndependentSelector()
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
        emit(f"[{start_utc}] Loading author graph from {author_graph_path}...")
        agraph = load_author_graph(author_graph_path)
        emit(
            f"Loaded author graph: nodes={len(agraph.nodes)}, roots={sum(len(v) for v in agraph.root_ids_by_bkey.values())}, "
            f"source={agraph.source_runtime}, method={agraph.method_name}, uncompressed_sha256={agraph.uncompressed_sha256}"
        )

        # 1. Source identity & build-identity.json verification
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

        # 2. Structural issues from graph loading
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

        # 4. Root L(s) comparison against independent per-start measurements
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
            with _open_maybe_gz(independent_per_start_path) as pf:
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

        # 5. Full paired state-graph BFS traversal from EVERY legal start!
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

        # Bounded LRU cache for independent evaluations (keeps peak RSS well under 6 GiB!)
        ind_eval_cache: OrderedDict[tuple[int, int], tuple[kqb.StepResult, list[IndVariantInfo]]] = OrderedDict()
        max_ind_eval_cache = 50_000

        def get_ind_eval(bkey: int, wk: int, wr: int, bk: int, ind_sid: int) -> tuple[kqb.StepResult, list[IndVariantInfo]]:
            ck = (bkey, ind_sid)
            cached = ind_eval_cache.get(ck)
            if cached is not None:
                ind_eval_cache.move_to_end(ck)
                return cached
            st = id_to_ind_state[ind_sid]
            board = mk.make_krk_board(wk, wr, bk, chess.WHITE)
            step = ind_selector.evaluate_white_turn(board, st)
            legal_w = set(board.legal_moves)
            variants: list[IndVariantInfo] = []
            if step.instruction_gap is None:
                norm_r = normalize_ind_rule(step.selecting_rule, st)
                for idx, cand in enumerate(step.candidates):
                    w_uci = cand.move.uci()
                    if cand.move not in legal_w:
                        variants.append(IndVariantInfo(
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
                    variants.append(IndVariantInfo(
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
        visited_auth_nodes: set[int] = set()
        visited_ind_nodes: set[tuple[int, int]] = set()
        queue: deque[tuple[int, int, int]] = deque()  # (bkey, ind_sid, auth_nid)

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
                    queue.append(pk)
            roots_paired += 1

        # Exact comparison coverage counters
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

        emit(f"Starting full paired BFS from {roots_paired} paired roots ({len(queue)} initial states)...")

        while queue:
            bkey, ind_sid, auth_nid = queue.popleft()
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

            # A. Verify paired board matches author node board
            if anode.wk != wk or anode.wr != wr or anode.bk != bk:
                state_mismatches.append("paired_board_mismatch")
                record_mismatch("paired_board_mismatch", {
                    "expected_fen": fen, "author_fen": anode.fen, "auth_node_id": auth_nid,
                })

            # B. Compare current semantic memory across representations
            mem_ok, mem_reasons = compare_semantic_memory(board, ind_st, anode.play)
            if not mem_ok:
                state_mismatches.append("memory_mismatch")
                record_mismatch("memory_mismatch", {
                    "fen": fen,
                    "ind_state": ind_st.summary(),
                    "auth_node_id": auth_nid,
                    "auth_memory": anode.raw_memory,
                    "reasons": mem_reasons,
                })

            # C. Evaluate independent selector & collect both sides' White variants
            ind_step, ind_variants = get_ind_eval(bkey, wk, wr, bk, ind_sid)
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

            # Validate author White moves legality on `board`
            legal_w_ucis = {m.uci() for m in board.legal_moves}
            for ac in auth_choices:
                if ac.white_uci not in legal_w_ucis:
                    state_mismatches.append("author_illegal_white_move")
                    record_mismatch("author_illegal_white_move", {
                        "fen": fen, "auth_node_id": auth_nid, "white_move": ac.white_uci,
                    })

            # Group variants by white_uci (preserving all duplicate-UCI / different-memory variants!)
            ind_by_uci: dict[str, list[IndVariantInfo]] = {}
            for iv in ind_variants:
                ind_by_uci.setdefault(iv.white_uci, []).append(iv)
            auth_by_uci: dict[str, list[AuthorChoice]] = {}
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

                paired_vars, rem_ind, rem_auth = pair_variants_for_move(ilist, alist, agraph.nodes)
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

                    # Rule semantic label check
                    if iv.norm_rule != ac.norm_label:
                        var_mismatches.append("rule_label_mismatch")
                        record_mismatch("rule_label_mismatch", {
                            "fen": fen, "white_move": w_uci,
                            "ind_rule_raw": iv.raw_rule, "ind_rule_norm": iv.norm_rule,
                            "auth_label_raw": ac.raw_label, "auth_label_norm": ac.norm_label,
                            "ind_state": ind_st.summary(), "auth_node_id": auth_nid,
                        })

                    # Terminal check after White's move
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
                            # Both terminal: checkmate vs stalemate vs illegal consistency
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

                    # Non-terminal White move: compare ALL legal Black replies and paired successors!
                    if iv.cont_kind == "expect_mate":
                        var_mismatches.append("ind_mate_claim_failed")
                        record_mismatch("ind_mate_claim_failed", {
                            "fen": fen, "white_move": w_uci, "ind_rule": iv.raw_rule,
                        })

                    paired_black_states_compared += 1
                    black_mismatches: list[str] = []

                    # Build author Black reply map (checking for duplicate or malformed replies)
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

                        # Both non-capture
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

                        succ_mem_ok, succ_mem_reasons = compare_semantic_memory(nb, nst, tnode.play)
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

                        # Follow common corresponding branch EVEN IF a memory/label discrepancy occurred!
                        if succ_board_ok:
                            nbkey = mk.pack_board_key(nwk, nwr, nbk, False)
                            nsid = intern_ind_state(nst)
                            npk = (nbkey, nsid, tgt_id)
                            if npk not in visited_paired:
                                visited_paired.add(npk)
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
                    f"mismatches={sum(mismatch_counts.values())} rss={rss_mb:.1f}MiB"
                )

        # 6. Check unvisited / unreachable author nodes!
        all_auth_ids = set(agraph.nodes.keys())
        unvisited_auth_ids = sorted(all_auth_ids - visited_auth_nodes)
        unreachable_in_auth = sorted(all_auth_ids - agraph.reachable_from_author_roots)
        reachable_but_unvisited = sorted(agraph.reachable_from_author_roots - visited_auth_nodes)

        for nid in unreachable_in_auth[:20]:
            record_mismatch("author_unreachable_node", {"auth_node_id": nid, "fen": agraph.nodes[nid].fen})
        for nid in reachable_but_unvisited[:20]:
            record_mismatch("author_reachable_unvisited_node", {"auth_node_id": nid, "fen": agraph.nodes[nid].fen})
        # Record exact total counts (not capped at 20!)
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

        complete_equivalence = (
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

        summary: dict[str, Any] = {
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
                "comparison.py": sha256_file(os.path.abspath(__file__)),
                "krk_quarter_board.py": sha256_file("/work/krk_quarter_board.py"),
                "instructions.md": sha256_file("/work/instructions.md"),
                "author_graph_file": sha256_file(author_graph_path),
                "author_graph_uncompressed": agraph.uncompressed_sha256,
                "build_identity_json": sha256_file(build_identity_path) if build_identity_path else None,
                "independent_per_start": sha256_file(independent_per_start_path) if independent_per_start_path else None,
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
            "verdict": {
                "complete_equivalence": complete_equivalence,
                "root_L_all_matched": root_L_all_matched,
                "note": "Complete equivalence requires full legal domain, verified source identity, all root L(s) matched, 0 unvisited/unreachable author nodes, 0 unpaired variants/replies, and 0 mismatches across all paired states, candidates, replies, terminals, and successor memories.",
            },
        }

        if summary_path is not None:
            with open(summary_path, "w", encoding="utf-8") as sf:
                json.dump(summary, sf, indent=2)
            emit(f"Wrote comparison summary to {summary_path}")

        emit(
            f"[{end_utc}] Finished comparison in {elapsed_sec:.2f}s | "
            f"paired_w={paired_white_states_examined} paired_b={paired_black_states_compared} "
            f"auth_nodes={len(visited_auth_nodes)}/{len(agraph.nodes)} "
            f"mismatches={total_mismatches} complete_equivalence={complete_equivalence}"
        )
        return summary
    finally:
        if log_fp is not None:
            log_fp.close()
        if states_fp is not None:
            states_fp.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Complete paired state-graph comparator for KRK quarter-board.")
    parser.add_argument("--author-graph", default="/work/author-comparison/author-graph.tsv.gz")
    parser.add_argument("--build-identity", default="/work/author-comparison/build-identity.json")
    parser.add_argument(
        "--independent-per-start",
        default="/work/independent-results/full-independent/work/per-start-records.jsonl.gz",
    )
    parser.add_argument("--summary", default="/work/comparison-summary.json")
    parser.add_argument("--states-jsonl", default="/work/comparison-states.jsonl")
    parser.add_argument("--states-mode", choices=("mismatches", "all"), default="mismatches")
    parser.add_argument("--log", default="/work/comparison-progress.log")
    parser.add_argument("--progress-every", type=int, default=25000)
    args = parser.parse_args()

    cmd_str = " ".join(sys.argv)
    regen_full = (
        f"python3 /work/comparison.py --author-graph {args.author_graph} "
        f"--build-identity {args.build_identity} "
        f"--independent-per-start {args.independent_per_start} "
        f"--summary {args.summary} --states-jsonl {args.states_jsonl} "
        f"--states-mode all --log {args.log} --progress-every {args.progress_every}"
    )

    run_comparison(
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
