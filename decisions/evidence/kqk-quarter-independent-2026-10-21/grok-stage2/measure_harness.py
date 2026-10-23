"""Measurement harness for the frozen KQK selector.

Version 2. Version 1, SHA-256 DDE95DDB2195A4982C5F46FEFF9C6CD72879266E193928286897C4C26D23F879,
is measure_harness-v1.py. That run aborted in the queen-capture comparison
(python-chess Move.to_square) after the graph had been measured, and it wrote
no summary. Its log is measure-run-v1.log. This file is the rerun.

The selector in kqk.py is imported and not modified. python-chess is used
only to cross-check legality, move sets, and the library's fifty-move flags.
It does not choose method moves.
"""
from __future__ import annotations

import array
import hashlib
import json
import sys
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path

import chess

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kqk
from kqk import (
    Position,
    black_destinations,
    black_in_check,
    chebyshev,
    is_checkmate,
    is_stalemate,
    legal_white_moves,
    select,
)

ROOT = Path(__file__).resolve().parent
LOG_PATH = ROOT / "measure-run.log"
SUMMARY_PATH = ROOT / "measure-summary.json"
FRESH = (None, ("none",))

INPUTS = {
    "kqk.py": ROOT / "kqk.py",
    "reading.md": ROOT / "reading.md",
    "access.md": ROOT / "access.md",
    "instructions.md": Path(r"C:\temp\grok-kqk-quarter-board\instructions.md"),
    "prompt.md": Path(r"C:\temp\grok-kqk-quarter-board\prompt.md"),
    "02-measure.md": Path(r"C:\temp\kqk-quarter-review-2026-10-21\02-measure.md"),
    "02-grok-mechanics.md": Path(r"C:\temp\kqk-quarter-review-2026-10-21\02-grok-mechanics.md"),
    "measure_harness.py": Path(__file__),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


class Log:
    def __init__(self, path: Path):
        self.path = path
        self.handle = open(path, "w", encoding="utf-8", newline="\n")

    def __call__(self, text: str):
        print(text, flush=True)
        self.handle.write(text + "\n")
        self.handle.flush()

    def close(self):
        self.handle.close()


def sq(i: int):
    return (i % 8, i // 8)


def pack(w: int, q: int, b: int) -> int:
    return w | (q << 6) | (b << 12)


def unpack(p: int):
    return p & 63, (p >> 6) & 63, (p >> 12) & 63


def pos_of(p: int) -> Position:
    w, q, b = unpack(p)
    return Position(sq(w), sq(q), sq(b))


def state_from_key(key):
    corner, nk = key
    kind = nk[0]
    if kind == "none":
        nxt = None
    elif kind == "scan":
        nxt = {"op": "scan", "phase": nk[1]}
    elif kind == "rule":
        nxt = {"op": "rule", "rule": nk[1]}
    else:
        nxt = {"op": kind}
    return {"original_corner": corner, "next": nxt}


def state_key(state):
    corner = state.get("original_corner")
    nxt = state.get("next")
    if not nxt:
        nk = ("none",)
    elif nxt.get("op") == "scan":
        nk = ("scan", int(nxt["phase"]))
    elif nxt.get("op") == "rule":
        nk = ("rule", str(nxt["rule"]))
    else:
        nk = (str(nxt.get("op")),)
    return (corner, nk)


def eval_node(key):
    p, mem = key
    pos = pos_of(p)
    try:
        decision = select(pos, state_from_key(mem))
    except Exception as exc:
        return ("X", f"{type(exc).__name__}: {exc}")
    if not decision.candidates:
        return ("E",)
    legal = {m.uci for m in legal_white_moves(pos)}
    moves = []
    for cand in decision.candidates:
        uci = cand.uci
        child_mem = state_key(cand.state)
        if uci not in legal:
            moves.append(("I", cand.rule, uci))
            continue
        after = Position(
            cand.move.to if cand.move.piece == "K" else pos.white,
            cand.move.to if cand.move.piece == "Q" else pos.queen,
            pos.black,
        )
        bp = pack(
            after.white[0] + 8 * after.white[1],
            after.queen[0] + 8 * after.queen[1],
            after.black[0] + 8 * after.black[1],
        )
        if is_checkmate(after):
            moves.append(("M", cand.rule, uci, bp))
            continue
        if is_stalemate(after):
            moves.append(("S", cand.rule, uci, bp))
            continue
        replies = []
        for dest in black_destinations(after):
            di = dest[0] + 8 * dest[1]
            if dest == after.queen:
                replies.append((di, -1, None))
            else:
                replies.append((di, pack(after.white[0] + 8 * after.white[1], after.queen[0] + 8 * after.queen[1], di), child_mem))
        if not replies:
            moves.append(("Z", cand.rule, uci, bp))
            continue
        moves.append(("B", cand.rule, uci, bp, tuple(replies)))
    return ("OK", tuple(moves))


def eval_batch(chunk):
    return [(key, eval_node(key)) for key in chunk]


def method_legal_starts():
    starts = []
    for w in range(64):
        W = sq(w)
        for q in range(64):
            if q == w:
                continue
            Q = sq(q)
            for b in range(64):
                if b == w or b == q:
                    continue
                B = sq(b)
                if chebyshev(W, B) <= 1:
                    continue
                if black_in_check(Position(W, Q, B)):
                    continue
                starts.append(pack(w, q, b))
    return starts


def empty_board(w, q, b, white_to_move: bool):
    board = chess.Board.empty()
    board.set_piece_at(w, chess.Piece.from_symbol("K"))
    board.set_piece_at(q, chess.Piece.from_symbol("Q"))
    board.set_piece_at(b, chess.Piece.from_symbol("k"))
    board.turn = chess.WHITE if white_to_move else chess.BLACK
    board.castling_rights = 0
    board.ep_square = None
    board.halfmove_clock = 0
    board.fullmove_number = 1
    return board


# --- small-graph engine: controls test this, not the method -----------------

def general_eval(nodes: dict, start):
    """Every branch must mate. Repetition is path-local on board id, not node id.

    `used` is the number of White moves already completed. Arrival at used >= 50
    is the fifty-move draw before White's 51st move. A mate branch at used == 49
    is White's 50th move.
    """
    failures = set()
    witness = []

    def dfs(node, used, wcount, bcount, line):
        board, branches = nodes[node]
        wcount[board] = wcount.get(board, 0) + 1
        try:
            if wcount[board] >= 3:
                failures.add("repetition")
                if not witness:
                    witness.append(("repetition", "white", board, list(line)))
                return False, None
            if used >= 50:
                failures.add("fifty_move")
                if not witness:
                    witness.append(("fifty_move", used, list(line)))
                return False, None
            if not branches:
                failures.add("no_candidate")
                if not witness:
                    witness.append(("no_candidate", list(line)))
                return False, None
            all_ok = True
            best = 0
            for br in branches:
                kind = br[0]
                step = line + [(node, kind)]
                if kind == "mate":
                    best = max(best, used + 1)
                elif kind == "stalemate":
                    failures.add("stalemate")
                    all_ok = False
                    if not witness:
                        witness.append(("stalemate", list(step)))
                elif kind == "illegal":
                    failures.add("illegal_move")
                    all_ok = False
                    if not witness:
                        witness.append(("illegal_move", list(step)))
                elif kind == "cont":
                    bboard, replies = br[1], br[2]
                    bcount[bboard] = bcount.get(bboard, 0) + 1
                    try:
                        if bcount[bboard] >= 3:
                            failures.add("repetition")
                            all_ok = False
                            if not witness:
                                witness.append(("repetition", "black", bboard, list(step)))
                        else:
                            branch_ok = True
                            branch_best = 0
                            for reply, child in replies:
                                if child is None:
                                    failures.add("queen_loss")
                                    branch_ok = False
                                    if not witness:
                                        witness.append(("queen_loss", list(step)))
                                else:
                                    ok, length = dfs(child, used + 1, wcount, bcount, step + [("black", reply)])
                                    if not ok:
                                        branch_ok = False
                                    elif length is not None:
                                        branch_best = max(branch_best, length)
                            if branch_ok:
                                best = max(best, branch_best)
                            else:
                                all_ok = False
                    finally:
                        bcount[bboard] -= 1
                        if bcount[bboard] == 0:
                            del bcount[bboard]
                else:
                    raise RuntimeError(f"unknown branch {kind}")
            if not all_ok:
                return False, None
            return True, best
        finally:
            wcount[board] -= 1
            if wcount[board] == 0:
                del wcount[board]

    ok, length = dfs(start, 0, {}, {}, [])
    return {"ok": ok, "L": length if ok else None, "failures": sorted(failures), "witness": witness}


def assert_control(log, name, got, ok, failures, length):
    if got["ok"] != ok or set(got["failures"]) != set(failures) or got["L"] != length:
        log(f"CONTROL FAIL {name} got {got}")
        raise SystemExit(2)
    log(f"control ok {name} L={got['L']} failures={got['failures']}")


def chain_white(children, boards):
    """Longest same-board chain in a DAG. boards[v] is the white repetition key."""
    n = len(children)
    indeg = [0] * n
    for ch in children:
        for w in ch:
            indeg[w] += 1
    topo = []
    dq = deque(i for i in range(n) if indeg[i] == 0)
    work = indeg[:]
    while dq:
        v = dq.popleft()
        topo.append(v)
        for w in children[v]:
            work[w] -= 1
            if work[w] == 0:
                dq.append(w)
    if len(topo) != n:
        return None  # cycle
    rank = [0] * n
    for i, v in enumerate(topo):
        rank[v] = i
    by = defaultdict(list)
    for v, b in enumerate(boards):
        by[b].append(v)
    worst = 1
    example = None
    stamp = [0] * n
    sid = 0
    for board, nodes in by.items():
        if len(nodes) < 2:
            continue
        nodes = sorted(nodes, key=lambda v: rank[v])
        k = len(nodes)
        last = rank[nodes[-1]]
        reach = [0] * k
        for i, src in enumerate(nodes[:-1]):
            want = {nodes[j]: 1 << j for j in range(i + 1, k)}
            need = 0
            for bit in want.values():
                need |= bit
            sid += 1
            stack = [src]
            stamp[src] = sid
            found = 0
            while stack and found != need:
                v = stack.pop()
                for w in children[v]:
                    if rank[w] > last or stamp[w] == sid:
                        continue
                    stamp[w] = sid
                    bit = want.get(w)
                    if bit:
                        found |= bit
                    stack.append(w)
            reach[i] = found
        best = [1] * k
        for i in range(k - 1, -1, -1):
            bits = reach[i]
            while bits:
                lsb = bits & -bits
                j = lsb.bit_length() - 1
                bits ^= lsb
                if 1 + best[j] > best[i]:
                    best[i] = 1 + best[j]
        chain = max(best)
        if chain > worst:
            worst = chain
            example = board
    return worst, example


def run_controls(log):
    # 1. mate in one
    assert_control(
        log, "mate_in_one",
        general_eval({0: ("S", [("mate",)])}, 0),
        True, [], 1,
    )
    # 2. a mating choice does not hide queen loss
    assert_control(
        log, "queen_loss_beside_mate",
        general_eval({0: ("S", [("mate",), ("cont", "b", (("x", None),))])}, 0),
        False, ["queen_loss"], None,
    )
    # 3. stalemate beside mate
    assert_control(
        log, "stalemate_beside_mate",
        general_eval({0: ("S", [("mate",), ("stalemate",)])}, 0),
        False, ["stalemate"], None,
    )
    # 4. entered phase with no candidate
    assert_control(
        log, "no_candidate",
        general_eval({0: ("S", [])}, 0),
        False, ["no_candidate"], None,
    )
    # 5. illegal instructed move
    assert_control(
        log, "illegal_move",
        general_eval({0: ("S", [("illegal",)])}, 0),
        False, ["illegal_move"], None,
    )
    # 6. second white visit, different memory node, then mate
    assert_control(
        log, "white_second_visit_mates",
        general_eval({
            0: ("X", [("cont", "b0", (("r", 1),))]),
            1: ("X", [("mate",)]),
        }, 0),
        True, [], 2,
    )
    # 7. third white visit is a draw even though that node could mate
    third = general_eval({
        0: ("X", [("cont", "b0", (("r", 1),))]),
        1: ("X", [("cont", "b1", (("r", 2),))]),
        2: ("X", [("mate",)]),
    }, 0)
    assert_control(log, "white_third_visit_draw", third, False, ["repetition"], None)
    if not third["witness"] or third["witness"][0][1] != "white":
        log(f"CONTROL FAIL white witness {third['witness']}")
        raise SystemExit(2)
    # 8. black board twice, then mate
    assert_control(
        log, "black_second_visit_mates",
        general_eval({
            0: ("W0", [("cont", "B", (("r", 1),))]),
            1: ("W1", [("cont", "B", (("r", 2),))]),
            2: ("W2", [("mate",)]),
        }, 0),
        True, [], 3,
    )
    # 9. black board a third time, before the side replies
    black_third = general_eval({
        0: ("W0", [("cont", "B", (("r", 1),))]),
        1: ("W1", [("cont", "B", (("r", 2),))]),
        2: ("W2", [("cont", "B", (("r", 3),))]),
        3: ("W3", [("mate",)]),
    }, 0)
    assert_control(log, "black_third_visit_draw", black_third, False, ["repetition"], None)
    if not black_third["witness"] or black_third["witness"][0][1] != "black":
        log(f"CONTROL FAIL black witness {black_third['witness']}")
        raise SystemExit(2)
    # 10. siblings each visit a board twice; counts must not merge
    assert_control(
        log, "siblings_not_merged",
        general_eval({
            0: ("S", [
                ("cont", "bL", (("r", 1),)),
                ("cont", "bR", (("r", 3),)),
            ]),
            1: ("A", [("cont", "cL", (("r", 2),))]),
            2: ("A", [("mate",)]),
            3: ("A", [("cont", "cR", (("r", 4),))]),
            4: ("A", [("mate",)]),
        }, 0),
        True, [], 3,
    )
    # 11. self-loop is a repetition, and the search returns
    loop = general_eval({0: ("X", [("cont", "b", (("r", 0),))])}, 0)
    assert_control(log, "self_loop_repetition", loop, False, ["repetition"], None)
    # 12. distinct-board cycle repeats a white board on the third lap
    cyc = {}
    boards = ["A", "B", "C"]
    for i in range(6):
        cyc[i] = (boards[i % 3], [("cont", f"p{i}", (("r", i + 1),))])
    cyc[6] = ("A", [("mate",)])
    assert_control(log, "board_cycle_repetition", general_eval(cyc, 0), False, ["repetition"], None)
    # 13. White's 50th move mates (clock 98 -> 99)
    mate50 = {}
    for i in range(49):
        mate50[i] = (f"W{i}", [("cont", f"B{i}", (("r", i + 1),))])
    mate50[49] = ("W49", [("mate",)])
    assert_control(log, "white50_mate", general_eval(mate50, 0), True, [], 50)
    # 14. after Black's 50th reply the draw is available before move 51
    draw51 = {}
    for i in range(50):
        draw51[i] = (f"W{i}", [("cont", f"B{i}", (("r", i + 1),))])
    draw51[50] = ("W50", [("mate",)])
    got51 = general_eval(draw51, 0)
    assert_control(log, "white51_fifty_move", got51, False, ["fifty_move"], None)
    # 15. chain detector: a real third visit versus siblings
    children = [[1], [2], [3], [], [5], []]
    # nodes: 0 start, 1 A, 2 A, 3 A mate-node, and sibling branch is separate below
    boards_w = ["S", "A", "A", "A", "S2", "Z"]
    # fix children to a clean line 0->1->2->3 all after 0, boards S,A,A,A
    children = [[1], [2], [3], []]
    boards_w = ["S", "A", "A", "A"]
    found = chain_white(children, boards_w)
    if found != (3, "A"):
        log(f"CONTROL FAIL chain third {found}")
        raise SystemExit(2)
    log("control ok chain_detector_third")
    # siblings: 0 -> 1 -> 2 and 0 -> 3 -> 4, board A on 1,2,3,4
    children = [[1, 3], [2], [], [4], []]
    boards_w = ["S", "A", "A", "A", "A"]
    found = chain_white(children, boards_w)
    if found is None or found[0] != 2:
        log(f"CONTROL FAIL chain siblings {found}")
        raise SystemExit(2)
    log("control ok chain_detector_siblings")
    log("controls passed")


def chess_clock_observation():
    """Record python-chess's own fifty-move flags. Does not select method moves."""
    quiet = chess.Board("8/8/8/4k3/8/8/8/K6Q w - - 98 50")
    before = {
        "fen": quiet.fen(),
        "is_checkmate": quiet.is_checkmate(),
        "is_fifty_moves": quiet.is_fifty_moves(),
        "can_claim_fifty_moves": quiet.can_claim_fifty_moves(),
    }
    move = next(m for m in quiet.legal_moves if not quiet.is_zeroing(m) and not quiet.gives_check(m))
    quiet.push(move)
    after_white50 = {
        "fen": quiet.fen(),
        "halfmove_clock": quiet.halfmove_clock,
        "is_checkmate": quiet.is_checkmate(),
        "is_fifty_moves": quiet.is_fifty_moves(),
        "can_claim_fifty_moves": quiet.can_claim_fifty_moves(),
        "outcome": str(quiet.outcome(claim_draw=True)),
    }
    # A known mate delivered with the clock going 98 -> 99.
    mate = chess.Board("7k/5KQ1/8/8/8/8/8/8 w - - 98 50")
    mate.push_uci("g7g8")
    mate_at_99 = {
        "fen": mate.fen(),
        "halfmove_clock": mate.halfmove_clock,
        "is_checkmate": mate.is_checkmate(),
        "is_fifty_moves": mate.is_fifty_moves(),
        "outcome": str(mate.outcome()),
    }
    pending = chess.Board("8/8/8/4k3/8/8/8/K6Q w - - 100 51")
    at_100 = {
        "fen": pending.fen(),
        "is_checkmate": pending.is_checkmate(),
        "is_stalemate": pending.is_stalemate(),
        "is_fifty_moves": pending.is_fifty_moves(),
        "can_claim_fifty_moves": pending.can_claim_fifty_moves(),
        "outcome_without_claim": str(pending.outcome(claim_draw=False)),
        "outcome_with_claim": str(pending.outcome(claim_draw=True)),
    }
    return {"quiet_at_98": before, "after_nonmate_white_move": after_white50, "mate_clock_99": mate_at_99, "white_to_move_clock_100": at_100}


def build_graph(starts, log):
    import concurrent.futures

    graph = {}
    pending = [(p, FRESH) for p in starts]
    scheduled = set(pending)
    t1 = time.perf_counter()
    batch = 400
    round_i = 0
    with concurrent.futures.ProcessPoolExecutor(max_workers=10) as ex:
        while pending:
            round_i += 1
            todo = pending
            pending = []
            futs = [ex.submit(eval_batch, todo[i : i + batch]) for i in range(0, len(todo), batch)]
            for fut in concurrent.futures.as_completed(futs):
                for key, payload in fut.result():
                    graph[key] = payload
                    if payload[0] != "OK":
                        continue
                    for mv in payload[1]:
                        if mv[0] != "B":
                            continue
                        for _di, cp, cmem in mv[4]:
                            if cp < 0 or cmem is None:
                                continue
                            child = (cp, cmem)
                            if child not in scheduled:
                                scheduled.add(child)
                                pending.append(child)
            log(f"graph round {round_i} evaluated {len(todo)} pending {len(pending)} nodes {len(graph)} {time.perf_counter()-t1:.1f}s")
    log(f"graph nodes {len(graph)} build_s {time.perf_counter()-t1:.1f}")
    return graph


def analyse(starts, graph, log):
    keys = list(graph)
    idx = {k: i for i, k in enumerate(keys)}
    n = len(keys)
    children = [[] for _ in range(n)]
    direct = defaultdict(set)
    rules = defaultdict(int)
    white_moves = 0
    black_replies = 0
    mate_edges = 0
    queen_loss_edges = 0
    pos_mems = defaultdict(set)
    for key, payload in graph.items():
        i = idx[key]
        pos_mems[key[0]].add(key[1])
        kind = payload[0]
        if kind == "E":
            direct["no_candidate"].add(i)
            continue
        if kind == "X":
            direct["selector_exception"].add(i)
            continue
        for mv in payload[1]:
            white_moves += 1
            rules[mv[1]] += 1
            tag = mv[0]
            if tag == "I":
                direct["illegal_move"].add(i)
            elif tag == "S":
                direct["stalemate"].add(i)
            elif tag == "Z":
                direct["no_black_reply"].add(i)
            elif tag == "M":
                mate_edges += 1
            elif tag == "B":
                for di, cp, cmem in mv[4]:
                    black_replies += 1
                    if cp < 0:
                        queen_loss_edges += 1
                        direct["queen_loss"].add(i)
                    else:
                        children[i].append(idx[(cp, cmem)])
    uniq = [list(dict.fromkeys(ch)) for ch in children]
    indeg = [0] * n
    for ch in uniq:
        for w in ch:
            indeg[w] += 1
    topo = []
    dq = deque(i for i in range(n) if indeg[i] == 0)
    work = indeg[:]
    while dq:
        v = dq.popleft()
        topo.append(v)
        for w in uniq[v]:
            work[w] -= 1
            if work[w] == 0:
                dq.append(w)
    acyclic = len(topo) == n
    log(f"topo {len(topo)}/{n} acyclic {acyclic} mate_edges {mate_edges} queen_loss_edges {queen_loss_edges}")
    log(f"white_moves {white_moves} black_replies {black_replies} rules {dict(rules)}")
    for name, nodes in direct.items():
        log(f"direct {name} {len(nodes)}")

    rank = [0] * n
    for i, v in enumerate(topo):
        rank[v] = i

    # White same-placement chains. A chain of 3 would be a threefold on one path.
    white_worst = 1
    white_ge3 = 0
    white_example = None
    if acyclic:
        stamp = array.array("I", [0]) * n
        sid = 0
        by_pos = defaultdict(list)
        for i, key in enumerate(keys):
            by_pos[key[0]].append(i)
        danger = [(p, nodes) for p, nodes in by_pos.items() if len(nodes) >= 3]
        for pos, nodes in danger:
            nodes_sorted = sorted(set(nodes), key=lambda v: rank[v])
            k = len(nodes_sorted)
            last = rank[nodes_sorted[-1]]
            reach = [0] * k
            for i, src in enumerate(nodes_sorted[:-1]):
                want = {nodes_sorted[j]: 1 << j for j in range(i + 1, k)}
                need = 0
                for bit in want.values():
                    need |= bit
                sid += 1
                if sid == 0xFFFFFFFF:
                    for t in range(n):
                        stamp[t] = 0
                    sid = 1
                stack = [src]
                stamp[src] = sid
                found = 0
                while stack and found != need:
                    v = stack.pop()
                    for w in uniq[v]:
                        if rank[w] > last or stamp[w] == sid:
                            continue
                        stamp[w] = sid
                        bit = want.get(w)
                        if bit:
                            found |= bit
                        stack.append(w)
                reach[i] = found
            best = [1] * k
            for i in range(k - 1, -1, -1):
                bits = reach[i]
                while bits:
                    lsb = bits & -bits
                    j = lsb.bit_length() - 1
                    bits ^= lsb
                    if 1 + best[j] > best[i]:
                        best[i] = 1 + best[j]
            chain = max(best) if best else 1
            if chain > white_worst:
                white_worst = chain
                white_example = pos
            if chain >= 3:
                white_ge3 += 1
        log(f"white_chain worst {white_worst} ge3 {white_ge3} positions_with_3plus_mem {len(danger)}")

        # Black-to-move chains. Parents that play a move to the same black board.
        merged = defaultdict(lambda: defaultdict(set))
        for key, payload in graph.items():
            if payload[0] != "OK":
                continue
            i = idx[key]
            for mv in payload[1]:
                if mv[0] != "B":
                    continue
                kids = [idx[(cp, cmem)] for _di, cp, cmem in mv[4] if cp >= 0]
                merged[mv[3]][i].update(kids)
        black_worst = 1
        black_ge3 = 0
        black_examined = 0
        for _bpos, parent_map in merged.items():
            if len(parent_map) < 3:
                continue
            black_examined += 1
            items = sorted(parent_map.items(), key=lambda kv: rank[kv[0]])
            k = len(items)
            last = rank[items[-1][0]]
            reach = [0] * k
            for i in range(k - 1):
                want = {items[j][0]: 1 << j for j in range(i + 1, k)}
                need = 0
                for bit in want.values():
                    need |= bit
                sid += 1
                if sid == 0xFFFFFFFF:
                    for t in range(n):
                        stamp[t] = 0
                    sid = 1
                stack = list(items[i][1])
                for c in stack:
                    stamp[c] = sid
                found = 0
                while stack and found != need:
                    v = stack.pop()
                    bit = want.get(v)
                    if bit:
                        found |= bit
                        if found == need:
                            break
                    for w in uniq[v]:
                        if rank[w] > last or stamp[w] == sid:
                            continue
                        stamp[w] = sid
                        stack.append(w)
                reach[i] = found
            best = [1] * k
            for i in range(k - 1, -1, -1):
                bits = reach[i]
                while bits:
                    lsb = bits & -bits
                    j = lsb.bit_length() - 1
                    bits ^= lsb
                    if 1 + best[j] > best[i]:
                        best[i] = 1 + best[j]
            chain = max(best) if best else 1
            if chain > black_worst:
                black_worst = chain
            if chain >= 3:
                black_ge3 += 1
        log(f"black_chain worst {black_worst} ge3 {black_ge3} examined {black_examined}")
    else:
        white_worst = black_worst = None
        white_ge3 = black_ge3 = None

    # Length DP. L[v] is the longest mating continuation from v, in White moves.
    L = [-1] * n
    choice = [None] * n
    if acyclic and not direct and queen_loss_edges == 0:
        for v in reversed(topo):
            payload = graph[keys[v]]
            all_ok = payload[0] == "OK" and bool(payload[1])
            best = 0
            best_c = None
            if payload[0] == "OK":
                for mv in payload[1]:
                    if mv[0] == "M":
                        val = 1
                        cand = (mv[1], mv[2], None, None)
                    elif mv[0] == "B":
                        val = 0
                        cand = None
                        branch_ok = True
                        for di, cp, cmem in mv[4]:
                            if cp < 0:
                                branch_ok = False
                                break
                            child = idx[(cp, cmem)]
                            if L[child] < 0:
                                branch_ok = False
                                break
                            if 1 + L[child] > val:
                                val = 1 + L[child]
                                cand = (mv[1], mv[2], di, child)
                        if not branch_ok or cand is None:
                            all_ok = False
                            continue
                    else:
                        all_ok = False
                        continue
                    if val > best:
                        best = val
                        best_c = cand
            else:
                all_ok = False
            if all_ok and best >= 1:
                L[v] = best
                choice[v] = best_c
        start_ids = [idx[(p, FRESH)] for p in starts]
        lengths = [L[i] for i in start_ids]
        failed = sum(1 for x in lengths if x < 0)
        log(f"start_fail {failed} minL {min(lengths)} maxL {max(lengths)} sumL {sum(x for x in lengths if x > 0)}")
    else:
        start_ids = [idx[(p, FRESH)] for p in starts if (p, FRESH) in idx]
        lengths = [-1] * len(start_ids)
        failed = len(start_ids)

    repetition_possible = (not acyclic) or (white_ge3 or 0) > 0 or (black_ge3 or 0) > 0
    fifty_possible = (not acyclic) or any(x > 50 for x in lengths)
    draw_checks_complete = acyclic and white_worst is not None and white_worst < 3 and black_worst < 3
    all_succeed = failed == 0 and draw_checks_complete and not fifty_possible and queen_loss_edges == 0 and not direct

    histogram = defaultdict(int)
    for x in lengths:
        if x > 0:
            histogram[x] += 1

    line = None
    if all_succeed:
        best_fen = None
        best_id = None
        for p, i in zip(starts, start_ids):
            if L[i] != max(lengths):
                continue
            fen = pos_of(p).fen()
            if best_fen is None or fen < best_fen:
                best_fen = fen
                best_id = i
        moves = []
        v = best_id
        guard = 0
        while v is not None and guard < 80:
            rule, uci, reply, child = choice[v]
            black = None if reply is None else kqk.name(sq(keys[v][0] & 63))  # placeholder replaced below
            moves.append((rule, uci, reply, child))
            v = child
            guard += 1
        # Replay through the frozen selector and build SAN.
        start_pos = None
        for p, i in zip(starts, start_ids):
            if i == best_id:
                start_pos = p
                break
        replay = replay_line(start_pos, moves, idx, keys)
        line = replay
        if replay["white_moves"] != max(lengths) or not replay["final_checkmate"]:
            log(f"REPLAY MISMATCH {replay}")
            raise SystemExit(3)

    return {
        "nodes": n,
        "acyclic": acyclic,
        "unique_positions": len(pos_mems),
        "mem_hist": _hist(pos_mems),
        "white_moves": white_moves,
        "black_replies": black_replies,
        "mate_edges": mate_edges,
        "queen_loss_edges": queen_loss_edges,
        "direct_failures": {name: len(nodes) for name, nodes in sorted(direct.items())},
        "white_chain_worst": white_worst,
        "white_chain_ge3": white_ge3,
        "black_chain_worst": black_worst,
        "black_chain_ge3": black_ge3,
        "repetition_possible": repetition_possible,
        "fifty_move_possible": fifty_possible,
        "draw_checks_complete": draw_checks_complete,
        "all_succeed": all_succeed,
        "failed_starts": failed,
        "lengths": lengths,
        "histogram": {str(k): histogram[k] for k in sorted(histogram)},
        "line": line,
        "max_L": max(lengths) if all_succeed else None,
        "sum_L": sum(lengths) if all_succeed else None,
    }


def _hist(pos_mems):
    hist = defaultdict(int)
    for mems in pos_mems.values():
        hist[len(mems)] += 1
    return {str(k): hist[k] for k in sorted(hist)}


def replay_line(start_pos, moves, idx, keys):
    pos = pos_of(start_pos)
    state = state_from_key(FRESH)
    board = chess.Board(pos.fen())
    san_parts = []
    rules = []
    ply_pairs = []
    for n, (rule, uci, reply, _child) in enumerate(moves, start=1):
        decision = select(pos, state)
        match = [c for c in decision.candidates if c.uci == uci and c.rule == rule]
        if len(match) != 1:
            raise RuntimeError(f"replay missing {uci} {rule} at {pos.fen()} state {state}")
        cand = match[0]
        move = chess.Move.from_uci(uci)
        san = board.san(move)
        board.push(move)
        pos = Position(
            cand.move.to if cand.move.piece == "K" else pos.white,
            cand.move.to if cand.move.piece == "Q" else pos.queen,
            pos.black,
        )
        state = cand.state
        black_uci = None
        black_san = None
        if reply is not None:
            origin = pos.black
            dest = sq(reply)
            black_uci = kqk.name(origin) + kqk.name(dest)
            if dest not in black_destinations(pos) and dest != pos.queen:
                raise RuntimeError(f"replay black illegal {black_uci}")
            bmove = chess.Move.from_uci(black_uci)
            black_san = board.san(bmove)
            board.push(bmove)
            if dest == pos.queen:
                raise RuntimeError("replay queen loss on the longest line")
            pos = Position(pos.white, pos.queen, dest)
        rules.append(rule)
        ply_pairs.append({"n": n, "rule": rule, "white_uci": uci, "white_san": san, "black_uci": black_uci, "black_san": black_san})
        san_parts.append(f"{n}. {san} {{{rule}}}" + (f" {black_san}" if black_san else ""))
    final_mate = is_checkmate(pos) and board.is_checkmate()
    fen = pos_of(start_pos).fen()
    pgn = "\n".join([
        '[Event "KQK quarter-board longest permitted line"]',
        '[Site "measure_harness.py"]',
        '[Date "2026.10.21"]',
        '[White "Frozen method, longest branch"]',
        '[Black "Legal reply on that branch"]',
        '[Result "1-0"]',
        '[SetUp "1"]',
        f'[FEN "{fen}"]',
        "",
        " ".join(san_parts) + " 1-0",
    ])
    return {
        "fen": fen,
        "white_moves": len(moves),
        "final_checkmate": final_mate,
        "final_fen": board.fen(),
        "rules": rules,
        "plies": ply_pairs,
        "pgn": pgn,
    }


def compare_mechanics(starts, graph, log):
    """Cross-check placements and move sets with python-chess. No method selection."""
    disagreements = []
    black_invalid = 0

    def add(kind, fen, ours, theirs):
        if len(disagreements) < 30:
            disagreements.append({"kind": kind, "fen": fen, "method": ours, "python_chess": theirs})

    placements = 0
    both_legal = 0
    method_only = 0
    chess_only = 0
    start_set = set(starts)
    t0 = time.perf_counter()
    for w in range(64):
        for q in range(64):
            if q == w:
                continue
            for b in range(64):
                if b == w or b == q:
                    continue
                placements += 1
                p = pack(w, q, b)
                ours = p in start_set
                board = empty_board(w, q, b, True)
                theirs = board.is_valid()
                if ours and theirs:
                    both_legal += 1
                elif ours and not theirs:
                    method_only += 1
                    add("white_validity", board.fen(), True, False)
                elif theirs and not ours:
                    chess_only += 1
                    add("white_validity", board.fen(), False, True)
    log(f"domain placements {placements} both_legal {both_legal} method_only {method_only} chess_only {chess_only} {time.perf_counter()-t0:.1f}s")

    # White legal-move sets on every method start.
    white_compared = 0
    white_mismatch = 0
    t1 = time.perf_counter()
    for p in starts:
        w, q, b = unpack(p)
        pos = pos_of(p)
        ours = sorted(m.uci for m in legal_white_moves(pos))
        board = empty_board(w, q, b, True)
        theirs = sorted(m.uci() for m in board.legal_moves)
        white_compared += 1
        if ours != theirs:
            white_mismatch += 1
            add("white_moves", board.fen(), ours, theirs)
    log(f"white_move_sets {white_compared} mismatches {white_mismatch} {time.perf_counter()-t1:.1f}s")

    # Every legal black-to-move placement: kings not adjacent, distinct squares.
    black_compared = 0
    black_mismatch = 0
    check_both = 0
    check_mismatch = 0
    mate_both = 0
    mate_mismatch = 0
    stale_both = 0
    stale_mismatch = 0
    capture_both = 0
    capture_mismatch = 0
    t2 = time.perf_counter()
    for w in range(64):
        W = sq(w)
        for q in range(64):
            if q == w:
                continue
            Q = sq(q)
            for b in range(64):
                if b == w or b == q:
                    continue
                B = sq(b)
                if chebyshev(W, B) <= 1:
                    continue
                pos = Position(W, Q, B)
                board = empty_board(w, q, b, False)
                if not board.is_valid():
                    black_invalid += 1
                    add("black_validity", board.fen(), "expected_valid", False)
                    continue
                ours_sq = black_destinations(pos)
                ours = sorted(kqk.name(B) + kqk.name(dest) for dest in ours_sq)
                theirs = sorted(m.uci() for m in board.legal_moves)
                black_compared += 1
                if ours != theirs:
                    black_mismatch += 1
                    add("black_moves", board.fen(), ours, theirs)
                ours_check = black_in_check(pos) or chebyshev(W, B) <= 1
                theirs_check = board.is_check()
                if ours_check != theirs_check:
                    check_mismatch += 1
                    add("black_in_check", board.fen(), ours_check, theirs_check)
                elif ours_check:
                    check_both += 1
                ours_mate = is_checkmate(pos)
                theirs_mate = board.is_checkmate()
                if ours_mate != theirs_mate:
                    mate_mismatch += 1
                    add("checkmate", board.fen(), ours_mate, theirs_mate)
                elif ours_mate:
                    mate_both += 1
                ours_stale = is_stalemate(pos)
                theirs_stale = board.is_stalemate()
                if ours_stale != theirs_stale:
                    stale_mismatch += 1
                    add("stalemate", board.fen(), ours_stale, theirs_stale)
                elif ours_stale:
                    stale_both += 1
                ours_cap = any(dest == Q for dest in ours_sq)
                theirs_cap = any(board.is_capture(m) and m.to_square == q for m in board.legal_moves)
                if ours_cap != theirs_cap:
                    capture_mismatch += 1
                    add("queen_capture", board.fen(), ours_cap, theirs_cap)
                elif ours_cap:
                    capture_both += 1
    log(
        f"black_to_move {black_compared} move_mismatch {black_mismatch} "
        f"check {check_both} check_mismatch {check_mismatch} "
        f"mate {mate_both} mate_mismatch {mate_mismatch} "
        f"stalemate {stale_both} stale_mismatch {stale_mismatch} "
        f"queen_capture {capture_both} capture_mismatch {capture_mismatch} "
        f"{time.perf_counter()-t2:.1f}s"
    )

    # Graph coverage: every black board reached by a measured move was in the scan.
    graph_black = set()
    graph_checks = 0
    for payload in graph.values():
        if payload[0] != "OK":
            continue
        for mv in payload[1]:
            if mv[0] in ("M", "S", "B", "Z"):
                graph_black.add(mv[3])
                bp = pos_of(mv[3])
                if black_in_check(bp):
                    graph_checks += 1
    log(f"graph_black_positions {len(graph_black)} graph_black_in_check_edges {graph_checks}")
    return {
        "placements_distinct": placements,
        "white_validity_both_legal": both_legal,
        "white_validity_method_only": method_only,
        "white_validity_chess_only": chess_only,
        "white_move_sets_compared": white_compared,
        "white_move_mismatches": white_mismatch,
        "black_to_move_compared": black_compared,
        "black_move_mismatches": black_mismatch,
        "check_positions_agreed": check_both,
        "check_mismatches": check_mismatch,
        "checkmate_positions_agreed": mate_both,
        "checkmate_mismatches": mate_mismatch,
        "stalemate_positions_agreed": stale_both,
        "stalemate_mismatches": stale_mismatch,
        "queen_capture_positions_agreed": capture_both,
        "queen_capture_mismatches": capture_mismatch,
        "graph_black_positions": len(graph_black),
        "graph_check_edges": graph_checks,
        "disagreement_examples": disagreements,
        "black_to_move_invalid": black_invalid,
        "disagreement_count": (
            method_only + chess_only + white_mismatch + black_mismatch
            + check_mismatch + mate_mismatch + stale_mismatch + capture_mismatch
            + black_invalid
        ),
    }


def main():
    log = Log(LOG_PATH)
    started = datetime.now(timezone.utc).astimezone()
    t_all = time.perf_counter()
    log(f"start {started.isoformat()} python {sys.version.split()[0]} python-chess {chess.__version__}")
    try:
        run_controls(log)
        clock = chess_clock_observation()
        log("python-chess clock observation " + json.dumps(clock))
        hashes = {name: sha256_file(path) for name, path in INPUTS.items()}
        for name, digest in hashes.items():
            log(f"sha256 {name} {digest}")
        t0 = time.perf_counter()
        starts = method_legal_starts()
        log(f"method_legal_starts {len(starts)} {time.perf_counter()-t0:.2f}s")
        graph = build_graph(starts, log)
        measured = analyse(starts, graph, log)
        mechanics = compare_mechanics(starts, graph, log)
        ended = datetime.now(timezone.utc).astimezone()
        lengths = measured.pop("lengths")
        summary = {
            "started": started.isoformat(),
            "ended": ended.isoformat(),
            "elapsed_s": round(time.perf_counter() - t_all, 3),
            "python": sys.version.split()[0],
            "python_chess": chess.__version__,
            "hashes": hashes,
            "legal_starts_method": len(starts),
            "legal_starts_both": mechanics["white_validity_both_legal"],
            "nodes": measured["nodes"],
            "all_succeed": measured["all_succeed"],
            "failed_starts": measured["failed_starts"],
            "max_L": measured["max_L"],
            "sum_L": measured["sum_L"],
            "mean_L": None if not measured["all_succeed"] else measured["sum_L"] / len(starts),
            "histogram": measured["histogram"],
            "draw_checks_complete": measured["draw_checks_complete"],
            "repetition_possible": measured["repetition_possible"],
            "fifty_move_possible": measured["fifty_move_possible"],
            "white_chain_worst": measured["white_chain_worst"],
            "black_chain_worst": measured["black_chain_worst"],
            "white_chain_ge3": measured["white_chain_ge3"],
            "black_chain_ge3": measured["black_chain_ge3"],
            "queen_loss_edges": measured["queen_loss_edges"],
            "direct_failures": measured["direct_failures"],
            "mate_edges": measured["mate_edges"],
            "acyclic": measured["acyclic"],
            "line": measured["line"],
            "mechanics": mechanics,
            "chess_clock": clock,
            "exit_status": 0 if mechanics["disagreement_count"] == 0 and measured["all_succeed"] else 4,
        }
        # The length list is large; the histogram is the distribution.
        del lengths
        SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        log(f"end {ended.isoformat()} exit {summary['exit_status']} summary {SUMMARY_PATH}")
        log.close()
        return summary["exit_status"]
    except SystemExit as exc:
        log(f"exit {exc.code}")
        log.close()
        return int(exc.code)
    except Exception as exc:
        log(f"ERROR {type(exc).__name__}: {exc}")
        log.close()
        raise


if __name__ == "__main__":
    raise SystemExit(main())
