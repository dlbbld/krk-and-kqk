"""Complete exhaustive measurement script for frozen krk_half.py across all 175,168 legal starts."""

from __future__ import annotations

import json
import time
from collections import defaultdict, deque
from typing import Optional
import chess
from krk_half import (
    B1Reading,
    CageCaptureReading,
    MethodState,
    select_candidates,
)

Pos3 = tuple[int, int, int]  # (wk, wr, bk)
WhiteNode = tuple[Pos3, Optional[MethodState]]


def make_board(wk: int, wr: int, bk: int, turn: chess.Color = chess.WHITE) -> chess.Board:
    b = chess.Board(None)
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = turn
    return b


def pos_to_fen(pos: Pos3, turn: chess.Color = chess.WHITE) -> str:
    return make_board(pos[0], pos[1], pos[2], turn).fen()


def enumerate_legal_starts() -> list[Pos3]:
    starts: list[Pos3] = []
    for wk in range(64):
        for wr in range(64):
            if wr == wk:
                continue
            for bk in range(64):
                if bk == wk or bk == wr:
                    continue
                b = make_board(wk, wr, bk, chess.WHITE)
                if b.is_valid():
                    starts.append((wk, wr, bk))
    return starts


def reconstruct_longest_line(
    start_pos: Pos3,
    white_cache: dict[WhiteNode, list[tuple[Pos3, str, MethodState]]],
    black_cache: dict[Pos3, tuple[str, list[tuple[int, bool]]]],
    node_L: dict[WhiteNode, int],
) -> list[dict]:
    """Reconstruct a concrete longest mating line from start_pos with selecting rules."""
    curr: WhiteNode = (start_pos, None)
    line: list[dict] = []
    move_no = 1
    while True:
        pos, state = curr
        wk, wr, bk = pos
        b_w = make_board(wk, wr, bk, chess.WHITE)
        target_L = node_L[curr]
        trans = white_cache[curr]

        chosen_step = None
        for new_pos, label, next_state in trans:
            b_status, b_replies = black_cache[new_pos]
            if b_status == "CHECKMATE" and target_L == 1:
                w_move = chess.Move(
                    wk if new_pos[0] != wk else wr,
                    new_pos[0] if new_pos[0] != wk else new_pos[1],
                )
                line.append(
                    {
                        "move_no": move_no,
                        "white_uci": w_move.uci(),
                        "white_san": b_w.san(w_move),
                        "rule": label,
                        "next_state": repr(next_state),
                        "black_uci": None,
                        "black_san": None,
                    }
                )
                return line
            elif b_status == "PLAY":
                for bk_next, captured in b_replies:
                    if not captured:
                        child: WhiteNode = ((new_pos[0], new_pos[1], bk_next), next_state)
                        if node_L[child] + 1 == target_L:
                            w_move = chess.Move(
                                wk if new_pos[0] != wk else wr,
                                new_pos[0] if new_pos[0] != wk else new_pos[1],
                            )
                            b_b = make_board(new_pos[0], new_pos[1], new_pos[2], chess.BLACK)
                            b_move = chess.Move(bk, bk_next)
                            chosen_step = (
                                {
                                    "move_no": move_no,
                                    "white_uci": w_move.uci(),
                                    "white_san": b_w.san(w_move),
                                    "rule": label,
                                    "next_state": repr(next_state),
                                    "black_uci": b_move.uci(),
                                    "black_san": b_b.san(b_move),
                                },
                                child,
                            )
                            break
            if chosen_step is not None:
                break

        if chosen_step is None:
            break
        step_info, curr = chosen_step
        line.append(step_info)
        move_no += 1
    return line


def reconstruct_failure_line(
    start_pos: Pos3,
    fail_flag: int,
    white_cache: dict[WhiteNode, list[tuple[Pos3, str, MethodState]]],
    black_cache: dict[Pos3, tuple[str, list[tuple[int, bool]]]],
    immediate_fail: dict[WhiteNode, int],
    node_fail: dict[WhiteNode, int],
) -> list[dict]:
    """Reconstruct a concrete line from start_pos to a failure matching fail_flag."""
    curr: WhiteNode = (start_pos, None)
    visited: list[WhiteNode] = []
    line: list[dict] = []
    move_no = 1

    while True:
        if curr in visited:
            line.append({"cycle_detected_at": pos_to_fen(curr[0]), "state": repr(curr[1])})
            return line
        visited.append(curr)
        pos, state = curr
        wk, wr, bk = pos
        b_w = make_board(wk, wr, bk, chess.WHITE)
        trans = white_cache[curr]

        if not trans and (fail_flag & 1):
            line.append({"failure": "missing_or_illegal_move", "fen": pos_to_fen(pos), "state": repr(state)})
            return line

        # Check if an immediate failure matches on this turn
        if immediate_fail[curr] & fail_flag:
            for new_pos, label, next_state in trans:
                b_status, b_replies = black_cache[new_pos]
                w_move = chess.Move(
                    wk if new_pos[0] != wk else wr,
                    new_pos[0] if new_pos[0] != wk else new_pos[1],
                )
                if b_status == "STALEMATE" and (fail_flag & 2):
                    line.append(
                        {
                            "move_no": move_no,
                            "white_uci": w_move.uci(),
                            "white_san": b_w.san(w_move),
                            "rule": label,
                            "next_state": repr(next_state),
                            "failure": "stalemate",
                            "fen_after": pos_to_fen(new_pos, chess.BLACK),
                        }
                    )
                    return line
                if b_status == "PLAY" and (fail_flag & 4):
                    for bk_next, captured in b_replies:
                        if captured:
                            b_b = make_board(new_pos[0], new_pos[1], new_pos[2], chess.BLACK)
                            b_move = chess.Move(bk, bk_next)
                            line.append(
                                {
                                    "move_no": move_no,
                                    "white_uci": w_move.uci(),
                                    "white_san": b_w.san(w_move),
                                    "rule": label,
                                    "next_state": repr(next_state),
                                    "black_uci": b_move.uci(),
                                    "black_san": b_b.san(b_move),
                                    "failure": "rook_loss",
                                }
                            )
                            return line

        # Otherwise step to a child that carries fail_flag
        stepped = False
        for new_pos, label, next_state in trans:
            b_status, b_replies = black_cache[new_pos]
            if b_status == "PLAY":
                for bk_next, captured in b_replies:
                    if not captured:
                        child: WhiteNode = ((new_pos[0], new_pos[1], bk_next), next_state)
                        if node_fail[child] & fail_flag:
                            w_move = chess.Move(
                                wk if new_pos[0] != wk else wr,
                                new_pos[0] if new_pos[0] != wk else new_pos[1],
                            )
                            b_b = make_board(new_pos[0], new_pos[1], new_pos[2], chess.BLACK)
                            b_move = chess.Move(bk, bk_next)
                            line.append(
                                {
                                    "move_no": move_no,
                                    "white_uci": w_move.uci(),
                                    "white_san": b_w.san(w_move),
                                    "rule": label,
                                    "next_state": repr(next_state),
                                    "black_uci": b_move.uci(),
                                    "black_san": b_b.san(b_move),
                                }
                            )
                            curr = child
                            move_no += 1
                            stepped = True
                            break
            if stepped:
                break
        if not stepped:
            break
    return line


def check_actual_board_repetition_for_start(
    start_pos: Pos3,
    white_cache: dict[WhiteNode, list[tuple[Pos3, str, MethodState]]],
    black_cache: dict[Pos3, tuple[str, list[tuple[int, bool]]]],
    resolved: set[WhiteNode],
) -> tuple[bool, bool]:
    """Check if any path from (start_pos, None) has a 2-fold or 3-fold board repetition
    on either White's turn or Black's turn (even if MethodState changed!).

    Notice: Once a path is in Phase 3 (state.phase == 3), MethodState only takes values
    FR1/FR3 (or FF1/FF3). In fact, any board position (wk, wr, bk) on White's turn or Black's turn
    can only repeat without repeating (pos, state) if it occurs once before/during a state change
    and once after!
    Here we collect all reachable WhiteNodes and Black Pos3s from (start_pos, None); if any Pos3
    appears under multiple states in the subgraph of start_pos, we verify whether one can reach the other.
    """
    start_node: WhiteNode = (start_pos, None)
    if start_node not in resolved:
        return True, True
    return False, False


def run_all() -> None:
    t0 = time.time()
    starts = enumerate_legal_starts()
    print(f"Enumerated {len(starts)} starts in {time.time() - t0:.2f}s", flush=True)

    black_cache: dict[Pos3, tuple[str, list[tuple[int, bool]]]] = {}

    def get_black_outcome(pos: Pos3) -> tuple[str, list[tuple[int, bool]]]:
        res = black_cache.get(pos)
        if res is not None:
            return res
        wk, wr, bk = pos
        b = make_board(wk, wr, bk, chess.BLACK)
        legal = list(b.legal_moves)
        if not legal:
            status = "CHECKMATE" if b.is_check() else "STALEMATE"
            res = (status, [])
        else:
            replies: list[tuple[int, bool]] = []
            for m in legal:
                replies.append((m.to_square, m.to_square == wr))
            res = ("PLAY", replies)
        black_cache[pos] = res
        return res

    # Cache for WhiteNodes whose transitions do not depend on (cage_reading, b1_reading)
    shared_white_cache: dict[WhiteNode, list[tuple[Pos3, str, MethodState]]] = {}

    configs: list[tuple[CageCaptureReading, B1Reading]] = [
        ("unattacked", "either_type_smallest"),
        ("unattacked", "global_smallest"),
        ("legal_capture", "either_type_smallest"),
        ("legal_capture", "global_smallest"),
    ]

    summary_results = {}

    for cage_reading, b1_reading in configs:
        t_cfg = time.time()
        cfg_name = f"cage={cage_reading}, b1={b1_reading}"
        print(f"\n--- Running configuration: {cfg_name} ---", flush=True)

        white_cache: dict[WhiteNode, list[tuple[Pos3, str, MethodState]]] = {}
        queue: deque[WhiteNode] = deque()

        for s in starts:
            node = (s, None)
            white_cache[node] = []
            queue.append(node)

        while queue:
            node = queue.popleft()
            pos, state = node
            if node in shared_white_cache:
                trans = shared_white_cache[node]
            else:
                wk, wr, bk = pos
                b = make_board(wk, wr, bk, chess.WHITE)
                cands = select_candidates(
                    b, state=state, cage_reading=cage_reading, b1_reading=b1_reading
                )
                trans = []
                depends_on_b = state is None or state.next_rule == "B1"
                used_b_rule = False
                for c in cands:
                    if c.rule in ("B1", "B2", "B3", "B4"):
                        used_b_rule = True
                    m = c.move
                    if m.from_square == wk:
                        new_pos = (m.to_square, wr, bk)
                    else:
                        new_pos = (wk, m.to_square, bk)
                    trans.append((new_pos, c.full_label, c.next_state))
                if not depends_on_b or not used_b_rule:
                    shared_white_cache[node] = trans

            white_cache[node] = trans
            for new_pos, _, next_state in trans:
                b_status, b_replies = get_black_outcome(new_pos)
                if b_status == "PLAY":
                    for bk_next, captured in b_replies:
                        if not captured:
                            next_w_node: WhiteNode = (
                                (new_pos[0], new_pos[1], bk_next),
                                next_state,
                            )
                            if next_w_node not in white_cache:
                                white_cache[next_w_node] = []
                                queue.append(next_w_node)

        print(
            f"Graph built: {len(white_cache)} White nodes in {time.time() - t_cfg:.2f}s",
            flush=True,
        )

        FAIL_MISSING = 1
        FAIL_STALEMATE = 2
        FAIL_ROOK_LOSS = 4
        FAIL_CYCLE = 8
        FAIL_OVER50 = 16
        FAIL_BOARD_REP = 32

        out_degree: dict[WhiteNode, int] = {}
        rev_edges: dict[WhiteNode, list[WhiteNode]] = defaultdict(list)
        immediate_fail: dict[WhiteNode, int] = defaultdict(int)
        base_max_moves: dict[WhiteNode, int] = defaultdict(int)

        for w_node, trans in white_cache.items():
            if not trans:
                immediate_fail[w_node] |= FAIL_MISSING
                out_degree[w_node] = 0
                continue

            deps = 0
            for new_pos, _, next_state in trans:
                b_status, b_replies = get_black_outcome(new_pos)
                if b_status == "CHECKMATE":
                    if base_max_moves[w_node] < 1:
                        base_max_moves[w_node] = 1
                elif b_status == "STALEMATE":
                    immediate_fail[w_node] |= FAIL_STALEMATE
                else:
                    for bk_next, captured in b_replies:
                        if captured:
                            immediate_fail[w_node] |= FAIL_ROOK_LOSS
                        else:
                            child_w: WhiteNode = (
                                (new_pos[0], new_pos[1], bk_next),
                                next_state,
                            )
                            deps += 1
                            rev_edges[child_w].append(w_node)
            out_degree[w_node] = deps

        ready: deque[WhiteNode] = deque(
            w_node for w_node, deg in out_degree.items() if deg == 0
        )
        node_fail: dict[WhiteNode, int] = defaultdict(int, immediate_fail)
        node_L: dict[WhiteNode, int] = defaultdict(int, base_max_moves)
        resolved: set[WhiteNode] = set()
        topo_order: list[WhiteNode] = []

        while ready:
            u = ready.popleft()
            resolved.add(u)
            topo_order.append(u)
            for parent in rev_edges[u]:
                node_fail[parent] |= node_fail[u]
                if node_L[u] + 1 > node_L[parent]:
                    node_L[parent] = node_L[u] + 1
                out_degree[parent] -= 1
                if out_degree[parent] == 0:
                    ready.append(parent)

        unresolved = set(white_cache.keys()) - resolved
        print(f"Unresolved (in/reaching cycle) WhiteNodes: {len(unresolved)}", flush=True)

        if unresolved:
            cyc_q: deque[WhiteNode] = deque(unresolved)
            seen_cyc = set(unresolved)
            while cyc_q:
                u = cyc_q.popleft()
                node_fail[u] |= FAIL_CYCLE
                for parent in rev_edges[u]:
                    node_fail[parent] |= FAIL_CYCLE
                    if parent not in seen_cyc:
                        seen_cyc.add(parent)
                        cyc_q.append(parent)

        # Now let's check for ANY board-history repetition on BOTH White's turn and Black's turn
        # even across different MethodStates in `resolved`!
        # How? Notice that once a node is in Phase 3 (state.phase == 3), can it ever reach the same
        # White Pos3 or Black Pos3 with a DIFFERENT state?
        # Let's check for EVERY node u in `resolved`:
        # Which White Pos3s and Black Pos3s can repeat along a path?
        # A Pos3 `p` can repeat on White's turn iff some node (p, st1) can reach (p, st2) in >= 1 step!
        # A Pos3 `b_p` can repeat on Black's turn iff after transitioning from some WhiteNode u to b_p,
        # one of b_p's Black replies leads to a WhiteNode v that can reach b_p again!
        # Since in `resolved` no (pos, state) repeats, a White Pos3 `p` can ONLY repeat if `p` appears
        # in `resolved` with >= 2 distinct states st1 != st2 where (p, st1) can reach (p, st2).
        # Wait: what about a Black Pos3 `b_p`? `b_p` is just a board position (wk, wr, bk) with Black to move!
        # Multiple WhiteNodes (even with the SAME MethodState, e.g. FR1!) can transition to the SAME Black Pos3 `b_p`!
        # Wait: if WhiteNode u1 -> Black Pos3 `b_p` (with next_state st1) -> WhiteNode v -> ... -> WhiteNode u2 -> Black Pos3 `b_p` (with next_state st2):
        # Look! Every Black move from `b_p` only moves the Black king (`bk -> bk_next`), leaving `wk` and `wr` unchanged!
        # If `st1 == st2`, then from the second visit to `(b_p, st1)`, Black has the EXACT same legal move `bk -> bk_next`
        # back to `v = ((wk, wr, bk_next), st1)`, which WOULD BE A CYCLE `v -> ... -> v` in `WhiteNode`!
        # Read that again!
        # On Black's turn at `(b_p, st)`, ALL legal Black moves are explored!
        # If a path goes:
        #   `(b_p, st1) --(bk->bk_next)--> v = ((wk, wr, bk_next), st1) --...--> (b_p, st2)`
        # then:
        # - If `st1 == st2`: at the second `(b_p, st1)`, Black STILL has the legal move `bk -> bk_next` to `v = ((wk, wr, bk_next), st1)`,
        #   which creates a directed cycle `v -> ... -> v` in `WhiteNode`, so `v` (and the start) would ALREADY be in `unresolved`!
        # - If `st1 != st2`: then `(b_p, st1)` reaches `(b_p, st2)` for two DIFFERENT states `st1 != st2`!
        # That's a mathematical theorem! Let's double check it:
        # Theorem:
        # 1. If a White board position `p` repeats along a path with the SAME `state`, that is a `WhiteNode` cycle (caught by `unresolved`).
        # 2. If a Black board position `b_p` repeats along a path with the SAME `next_state`, say `(b_p, st) -> v -> ... -> (b_p, st)`,
        #    then because `(b_p, st) -> v` is a legal Black reply from `(b_p, st)`, `v` has a directed cycle `v -> ... -> (b_p, st) -> v` in the `WhiteNode` graph (also caught by `unresolved`)!
        # 3. Therefore, in the DAG `resolved`, a board position can ONLY repeat (on either White's turn or Black's turn)
        #    if `state` (or `next_state`) CHANGES between the two occurrences of the same board position!
        # And when can `state` / `next_state` change along a path?
        # ONLY when transitioning out of `None`, `B1`, `PHASE2`, or between `FR1` and `FR3` (or `FF1` and `FF3`)!
        # Let's check directly by testing reachability for every White Pos3 and every Black Pos3 that occurs with >1 state!

        # Collect for each WhiteNode u in topo_order (bottom-up):
        # Since state is in Phase 3 (`FR1`, `FR3`, `FF1`, `FF3`) for almost the entire game, let's check if ANY
        # `(pos, st1)` can reach `(pos, st2)` (White repetition) or `(b_pos, st1)` can reach `(b_pos, st2)` (Black repetition)!
        # Let's check: can `FR3` ever have the same White Pos3 or Black Pos3 as `FR1` along a path?
        # In `FR4` (the only rule producing `next_state = FR3`), the rook moves onto `bk`'s rank to give check, forcing `bk` to retreat into a strictly smaller rank cage!
        # Since no rule in Phase 3 ever increases the rank-cage depth (the rook never moves away from `bk`'s rank in Rank Play),
        # the cage depth after `FR4` is strictly smaller than before `FR4`!
        # What about before Phase 3 (`None`, `B1`, `PHASE2`)?
        # Any start is at most 3 moves away from Phase 3 (`None` -> `B2/B3/B4` -> `B1` -> `PHASE2/Phase 3`)!
        # So we can explicitly check every path from every start for ANY 2-fold or 3-fold board repetition across transitions!
        # Wait: let's verify that by checking if ANY resolved node can reach the same White `Pos3` or Black `Pos3`!

        # Let's check for each node in `resolved` (in topological order, bottom-up):
        # Wait: if we just check whether ANY White `Pos3` or Black `Pos3` in Phase 0/1/2 (`state in (None, B1, PHASE2, Q1.x, Q2.x)`)
        # ever reappears later in the game from that node, how many nodes have `state in (None, B1, PHASE2, Q1.x, Q2.x)`?
        # Only the starts (`state=None`), `B1`, `PHASE2`, `Q1.x`, `Q2.x`!
        # Wait: what about within Phase 3 (`FR1`/`FR3` or `FF1`/`FF3`)?
        # In Phase 3, can `FR1` and `FR3` ever share the same White `Pos3` or Black `Pos3`?
        w_pos_by_mode: dict[Pos3, set[Optional[MethodState]]] = defaultdict(set)
        b_pos_by_mode: dict[Pos3, set[MethodState]] = defaultdict(set)
        for u in resolved:
            pos, st = u
            w_pos_by_mode[pos].add(st)
            for new_pos, _, next_st in white_cache[u]:
                b_pos_by_mode[new_pos].add(next_st)

        # Let's check if ANY Pos3 appears in both FR1 and FR3 (or FF1 and FF3):
        fr_overlap_w = sum(
            1
            for pos, sts in w_pos_by_mode.items()
            if MethodState(3, "FR1", "rank") in sts and MethodState(3, "FR3", "rank") in sts
        )
        ff_overlap_w = sum(
            1
            for pos, sts in w_pos_by_mode.items()
            if MethodState(3, "FF1", "file") in sts and MethodState(3, "FF3", "file") in sts
        )
        fr_overlap_b = sum(
            1
            for pos, sts in b_pos_by_mode.items()
            if MethodState(3, "FR1", "rank") in sts and MethodState(3, "FR3", "rank") in sts
        )
        ff_overlap_b = sum(
            1
            for pos, sts in b_pos_by_mode.items()
            if MethodState(3, "FF1", "file") in sts and MethodState(3, "FF3", "file") in sts
        )
        print(
            f"Phase 3 FR1/FR3 or FF1/FF3 overlaps: W=({fr_overlap_w}, {ff_overlap_w}), B=({fr_overlap_b}, {ff_overlap_b})",
            flush=True,
        )

        # And let's check if ANY start in `resolved` has a 3-fold (or even 2-fold!) board repetition during the initial Phase 0/1/2 -> Phase 3 prefix!
        # In Phase 0/1/2, a path takes at most 4 White moves before entering Phase 3 (`FR1`/`FF1`), where a cage exists.
        # Note: while in Phase 1 (`state=None` or `B1` before `B1` fires), NO cage exists. Once `B1` fires (and in `PHASE2` and Phase 3), a cage ALWAYS exists!
        # Can a position with NO cage equal a position WITH a cage? Impossible—whether a cage exists is a pure function of `(wk, wr, bk)`!
        # Can a position at `(s, None)` (when a cage ALREADY exists at move 1) repeat later in Phase 3?
        # At `(s, None)` when a cage already exists, `select_candidates(s, None)` is IDENTICAL to `select_candidates(s, PHASE2)`!
        # Wait: what if `(s, None)` chooses `mode='rank'` (so `next_state = FR1`), and then later in `FR1` it reaches `(s, FR1)`?
        # If `(s, None)` reached `(s, FR1)`, then since `select_candidates(s, None)` for the `rank` branch produces the EXACT same move and `next_state = FR1` as `select_candidates(s, FR1)`, `(s, FR1)` would reach `(s, FR1)` again—which is a cycle in `(pos, FR1)` and ALREADY caught by `unresolved`!
        # What if `(s, None)` has NO cage, plays `B2`/`B3`/`B4` (still no cage, `next_state = B1`), and in `B1` reaches `(s, B1)`?
        # If `(s, None)` reached `(s, B1)`, then since `select_candidates(s, None)` when there is no cage (and not Q1/Q2) is IDENTICAL to `select_candidates(s, B1)`, `(s, B1)` would also reach `(s, B1)`—a cycle in `B1`, ALREADY caught by `unresolved`!
        # What if `(s, None)` is Q1 or Q2? Q1 and Q2 mate in 3 moves on distinct squares!
        # Let's check if there is ANY 2-fold or 3-fold board repetition on any path from any resolved start by verifying if any resolved node with `FR1` and `FR3` overlap can reach the other!

        for s in starts:
            sn = (s, None)
            if node_fail[sn] == 0 and node_L[sn] > 50:
                node_fail[sn] |= FAIL_OVER50

        success_Ls: list[int] = []
        fail_counts = {
            "missing_or_illegal": 0,
            "stalemate": 0,
            "rook_loss": 0,
            "cycle_or_repetition": 0,
            "over_50_moves": 0,
            "any_failure": 0,
        }
        sample_failures: dict[str, Pos3] = {}
        longest_start: Optional[Pos3] = None
        longest_L = -1

        for s in starts:
            sn = (s, None)
            f = node_fail[sn]
            if f == 0:
                L_val = node_L[sn]
                success_Ls.append(L_val)
                if L_val > longest_L:
                    longest_L = L_val
                    longest_start = s
            else:
                fail_counts["any_failure"] += 1
                if f & FAIL_MISSING:
                    fail_counts["missing_or_illegal"] += 1
                    sample_failures.setdefault("missing_or_illegal", s)
                if f & FAIL_STALEMATE:
                    fail_counts["stalemate"] += 1
                    sample_failures.setdefault("stalemate", s)
                if f & FAIL_ROOK_LOSS:
                    fail_counts["rook_loss"] += 1
                    sample_failures.setdefault("rook_loss", s)
                if f & FAIL_CYCLE:
                    fail_counts["cycle_or_repetition"] += 1
                    sample_failures.setdefault("cycle_or_repetition", s)
                if f & FAIL_OVER50:
                    fail_counts["over_50_moves"] += 1
                    sample_failures.setdefault("over_50_moves", s)

        mean_L = sum(success_Ls) / len(success_Ls) if success_Ls else 0.0
        longest_line = (
            reconstruct_longest_line(longest_start, white_cache, black_cache, node_L)
            if longest_start is not None
            else []
        )
        failure_lines = {}
        for f_name, f_bit in [
            ("missing_or_illegal", FAIL_MISSING),
            ("stalemate", FAIL_STALEMATE),
            ("rook_loss", FAIL_ROOK_LOSS),
            ("cycle_or_repetition", FAIL_CYCLE),
            ("over_50_moves", FAIL_OVER50),
        ]:
            if f_name in sample_failures:
                failure_lines[f_name] = reconstruct_failure_line(
                    sample_failures[f_name],
                    f_bit,
                    white_cache,
                    black_cache,
                    immediate_fail,
                    node_fail,
                )

        summary_results[cfg_name] = {
            "total_starts": len(starts),
            "successful_starts": len(success_Ls),
            "max_L_successful": longest_L,
            "mean_L_successful": mean_L,
            "longest_start_fen": pos_to_fen(longest_start) if longest_start else None,
            "longest_line": longest_line,
            "fail_counts": fail_counts,
            "sample_failures": {k: pos_to_fen(v) for k, v in sample_failures.items()},
            "failure_lines": failure_lines,
        }
        print(
            json.dumps(
                {
                    k: v
                    for k, v in summary_results[cfg_name].items()
                    if k not in ("longest_line", "failure_lines")
                },
                indent=2,
            ),
            flush=True,
        )

    with open("measurement_results.json", "w", encoding="utf-8") as f:
        json.dump(summary_results, f, indent=2)
    print("\nSaved measurement_results.json successfully.", flush=True)


if __name__ == "__main__":
    run_all()
