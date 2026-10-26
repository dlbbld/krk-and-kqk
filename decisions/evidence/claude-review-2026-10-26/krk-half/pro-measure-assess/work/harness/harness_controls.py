#!/usr/bin/env python3
"""harness_controls.py - small controls for krk_harness.py (they test the HARNESS, not the method).

Each control runs the generic graph harness (explore + analyze + summarize) on one start and,
independently, a brute-force path enumerator that walks every permitted line on a real
python-chess move stack (halfmove clock 0 at the start) and uses python-chess's own
is_repetition()/halfmove clock. Results must agree with each other and with hand-derived
expectations. Toy selectors are synthetic methods, NOT the KRK method.

Run:  PYTHONPATH=/mechanics python3 harness/harness_controls.py [--out harness/control_runs/<tag>]
"""
import argparse
import os
import sys
import time

import chess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import krk_harness as H  # noqa: E402
from krk_harness import Cand, SelectorGap, Selector  # noqa: E402

INF = H.INF


def mv(u):
    return chess.Move.from_uci(u)


def rook_sq(b):
    return chess.square_name(next(iter(b.pieces(chess.ROOK, chess.WHITE))))


def bk_sq(b):
    return chess.square_name(b.king(chess.BLACK))


# ---------------------------------------------------------------- toy selectors
def toy_failing_choice(b, m):
    # start k7/8/K7/8/8/8/8/7R: Rh8# (authorised) and Rb1 (stalemate, continuation required)
    if m == "s":
        return [Cand(mv("h1h8"), "T-mate", "end", False, True),
                Cand(mv("h1b1"), "T-wait", "m1", False, False)]
    raise SelectorGap("T-none", "unscripted")


def toy_red_mate(b, m):
    if m == "s":
        return [Cand(mv("h1h8"), "T-check", "m1", False, False)]   # mate, but rule wants a Black reply
    raise SelectorGap("T-none", "unscripted")


def toy_rook_loss(b, m):
    if m == "s":
        return [Cand(mv("b7a7"), "T-hang", "m1", False, False)]
    raise SelectorGap("T-none", "unscripted")


def toy_star_tie(b, m):
    # start k7/8/1K6/8/8/8/8/7R
    if m == "s":
        return [Cand(mv("h1h8"), "T*", "end", True, True),
                Cand(mv("h1h7"), "T*", "s2", True, False)]
    if m == "s2" and rook_sq(b) == "h7" and bk_sq(b) == "b8":
        return [Cand(mv("h7h8"), "T-fin", "end", True, True)]
    raise SelectorGap("T-none", "unscripted")


def toy_gap_starred(b, m):
    raise SelectorGap("T*1", "starred rule supplies no move (synthetic)")


def toy_cycle(b, m):
    r = rook_sq(b)
    return [Cand(mv("a6b6" if r == "a6" else "b6a6"), "T-shuttle", "loop", False, False)]


def make_counter_toy(targets, n_mate):
    """memory = number of White moves made; rook goes to targets[n] on rank 6; Rh6# when n == n_mate."""
    def fn(b, n):
        if n > 200:
            raise SelectorGap("T-none", "counter overflow")
        r = rook_sq(b)
        if n == n_mate:
            if bk_sq(b) != "h8":
                raise SelectorGap("T-mate", "black king not on h8")
            return [Cand(mv(r + "h6"), "T-mate", n + 1, False, True)]
        t = targets(n, r)
        return [Cand(mv(r + t), "T-shuttle", n + 1, False, False)]
    return fn


def shuttle(n, r):
    return "b6" if r == "a6" else "a6"


def bseq(n, r):
    return {0: "b6", 1: "c6", 2: "b6", 3: "d6", 4: "b6"}[n]


def toy_split(b, m):
    # same board reached in different branches with distinct memory: must NOT be a repetition
    r, k = rook_sq(b), bk_sq(b)
    if m == "s":
        return [Cand(mv("a6b6"), "T-split", "A1", False, False), Cand(mv("a6c6"), "T-split", "B1", False, False)]
    if m in ("A1", "B1") and k == "h7":
        return [Cand(mv(r + "d6"), "T-join", m[0] + "2", False, False)]
    if m in ("A2", "B2") and k == "h8":
        return [Cand(mv("d6h6"), "T-mate", "end", False, True)]
    raise SelectorGap("T-none", "unscripted")


def toy(fn, mem0="s", starred=lambda r: "*" in r):
    return Selector("toy", fn, mem0, is_starred_rule=starred, mem_str=str)


# ---------------------------------------------------------------- brute-force reference
def brute(start_fen, sel, limit=100, budget=2_000_000):
    """Walk every permitted line. Repetition from python-chess's move stack (board.is_repetition),
    fifty from board.halfmove_clock, state cycles from (position, memory) on the current path."""
    board = chess.Board(start_fen)
    cats = set()
    st = {"L": -1, "ext": 0, "calls": 0, "first3": None}
    path = []

    def new_position(ply):
        """bookkeeping for a non-mate position just reached"""
        side = "white-to-move" if board.turn == chess.WHITE else "black-to-move"
        if board.is_repetition(2):
            cats.add(("REP2", side))
        if board.is_repetition(3):
            cats.add(("REP3", side))
            if st["first3"] is None or ply < st["first3"][0]:
                st["first3"] = (ply, side, board.fen())
        if ply > st["ext"]:
            st["ext"] = ply

    def cyc(mem):
        key = (board._transposition_key(), mem)
        if key in path:
            cats.update({("CYCLE", "state"), ("REP2", "white-to-move"), ("REP2", "black-to-move"),
                         ("REP3", "white-to-move"), ("REP3", "black-to-move")})
            st["ext"] = INF
            st["L"] = INF
            return True
        return False

    def white(mem, ply, wm):
        st["calls"] += 1
        if st["calls"] > budget:
            raise RuntimeError("brute budget exceeded")
        if cyc(mem):
            return
        path.append((board._transposition_key(), mem))
        try:
            try:
                cands = list(sel.fn(board.copy(), mem))
            except sel.gap_types as g:
                rule, reason = sel.gap_info(g)
                cats.add(("GAP", str(rule)))
                if sel.is_starred_rule(str(rule)):
                    cats.add(("STAR0", str(rule)))
                return
            except Exception as e:
                cats.add(("ERROR", type(e).__name__))
                return
            if not cands:
                cats.add(("EMPTY", "-"))
                return
            rules = {}
            for c in cands:
                rules.setdefault(c.rule, []).append(c)
            for r, cs in rules.items():
                if any(c.starred for c in cs) and len(cs) > 1:
                    cats.add(("STARN", str(r)))
            for c in cands:
                if c.move not in board.legal_moves:
                    cats.add(("ILLEGAL", str(c.rule)))
                    continue
                board.push(c.move)
                try:
                    if board.is_checkmate():
                        if not c.terminal_authorized:
                            cats.add(("RED", f"{c.rule} mate"))
                        if st["L"] < INF:
                            st["L"] = max(st["L"], wm + 1)
                        continue
                    if board.is_stalemate():
                        cats.add(("STALEMATE", str(c.rule)))
                        cats.add(("AUTH_NOT_MATE", str(c.rule)) if c.terminal_authorized else ("RED", f"{c.rule} stalemate"))
                        st["ext"] = max(st["ext"], ply + 1)
                        continue
                    if c.terminal_authorized:
                        cats.add(("AUTH_NOT_MATE", str(c.rule)))
                    new_position(ply + 1)
                    black(c.memory_after, ply + 1, wm + 1)
                finally:
                    board.pop()
        finally:
            path.pop()

    def black(mem, ply, wm):
        if cyc(mem):
            return
        path.append((board._transposition_key(), mem))
        try:
            for m in list(board.legal_moves):
                if board.is_capture(m):
                    cats.add(("ROOKLOSS", "-"))
                    continue
                board.push(m)
                try:
                    new_position(ply + 1)
                    white(mem, ply + 1, wm)
                finally:
                    board.pop()
        finally:
            path.pop()

    sys.setrecursionlimit(10000)
    white(sel.initial_memory, 0, 0)
    fifty = st["ext"] >= limit
    fail = any(c[0] in H.FAIL_CATS for c in cats) or fifty
    return {"cats": cats, "fifty": fifty, "success": not fail, "L": st["L"], "ext": st["ext"],
            "first_threefold": st["first3"], "calls": st["calls"]}


# ---------------------------------------------------------------- run one control
def run_graph(start_fen, sel, limit=100, out=None, label=""):
    g = H.explore(sel, [H.encode(chess.Board(start_fen))], log=lambda s: None, progress_every=0)
    A = H.analyze(g, fifty_plies=limit, log=lambda s: None)
    r, fl, fifty, ok, L, ex = A.start_rows[0]
    cats = {g.classes[i] for i in range(len(g.classes)) if fl >> i & 1}
    res = {"cats": cats, "fifty": fifty, "success": ok, "L": L, "ext": ex, "g": g, "A": A}
    if out:
        meta = {"label": label, "start": start_fen, "harness_sha256": H.sha256_file(H.__file__)}
        res["S"] = H.summarize(g, A, meta, out, log=lambda s: None)
    return res


RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}{(' - ' + detail) if detail else ''}")


def control(name, start_fen, sel, expect, limit=100, outroot=None):
    print(f"\n## {name}\nstart `{start_fen}` fifty-limit {limit} plies")
    out = os.path.join(outroot, name.split()[0]) if outroot else None
    t = time.time()
    G = run_graph(start_fen, sel, limit, out, name)
    B = brute(start_fen, sel, limit)
    dt = time.time() - t
    fmt = lambda c: sorted(f"{a}:{b}" for a, b in c)
    print(f"  graph : success={G['success']} L={G['L'] if G['L'] < INF else 'inf'} deepest={G['ext'] if G['ext'] < INF else 'inf'} "
          f"fifty={G['fifty']} cats={fmt(G['cats'])} states={G['g'].n} cycles={len(G['A'].cyc_comps)} "
          f"boards-with->1-state={G['A'].boards_multi_state}")
    print(f"  brute : success={B['success']} L={B['L'] if B['L'] < INF else 'inf'} deepest={B['ext'] if B['ext'] < INF else 'inf'} "
          f"fifty={B['fifty']} cats={fmt(B['cats'])} first-threefold={B['first_threefold']} calls={B['calls']}  ({dt:.2f}s)")
    check(f"{name}: graph == brute (categories)", G["cats"] == B["cats"])
    check(f"{name}: graph == brute (success, fifty)", (G["success"], G["fifty"]) == (B["success"], B["fifty"]))
    check(f"{name}: graph == brute (longest mating line, deepest non-mate ply)",
          (G["L"], G["ext"]) == (B["L"], B["ext"]), f"{(G['L'], G['ext'])} vs {(B['L'], B['ext'])}")
    for k, v in expect.items():
        if k == "cats":
            check(f"{name}: expected categories", G["cats"] == v, f"expected {fmt(v)}")
        elif k == "first3":
            check(f"{name}: first claimable threefold at ply/side", B["first_threefold"] and B["first_threefold"][:2] == v,
                  f"expected {v}")
        elif k == "no_state_cycle":
            check(f"{name}: no state cycle (a memory-cycle check alone would miss the repetition)",
                  len(G["A"].cyc_comps) == 0)
        elif k == "multi":
            check(f"{name}: some board has several memory states (negative control exercised)",
                  G["A"].boards_multi_state >= v, f"{G['A'].boards_multi_state}")
        else:
            check(f"{name}: expected {k}={v}", G[k] == v, f"got {G[k]}")
    return G, B


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="directory for per-control harness outputs")
    a = ap.parse_args()
    print(f"# harness controls  {H.now()}")
    print(f"harness {H.__file__} sha256 {H.sha256_file(H.__file__)}")
    print(f"controls {os.path.abspath(__file__)} sha256 {H.sha256_file(os.path.abspath(__file__))}")
    print(f"python-chess {chess.__version__} at {chess.__file__}")
    O = a.out
    W, Bk = "white-to-move", "black-to-move"

    # 1 success with the frozen method (adapter, phase zero, forced) -- harness control only
    sel, h = H.frozen_selector()
    print(f"frozen krk_method.py sha256 {h} (unchanged)")
    control("C01-success-frozen-Z1", "k1K5/1R6/8/8/8/8/8/8 w - - 0 1", sel,
            {"cats": set(), "success": True, "L": 3, "fifty": False}, outroot=O)
    control("C02-success-frozen-Z2", "k7/1R6/K7/8/8/8/8/8 w - - 0 1", sel,
            {"cats": set(), "success": True, "L": 3}, outroot=O)
    # 2 failing choice: one mating branch, one stalemating branch -> start fails
    control("C03-failing-choice-stalemate", "k7/8/K7/8/8/8/8/7R w - - 0 1", toy(toy_failing_choice),
            {"cats": {("STALEMATE", "T-wait"), ("RED", "T-wait stalemate")}, "success": False, "L": 1}, outroot=O)
    control("C04-red-mate-success", "k7/8/K7/8/8/8/8/7R w - - 0 1", toy(toy_red_mate),
            {"cats": {("RED", "T-check mate")}, "success": True, "L": 1}, outroot=O)
    control("C05-rook-loss", "k7/1RK5/8/8/8/8/8/8 w - - 0 1", toy(toy_rook_loss),
            {"cats": {("ROOKLOSS", "-")}, "success": False}, outroot=O)
    # 3 tie under a starred rule: both explored, longest (not shortest) line counted
    control("C06-star-tie-longest", "k7/8/1K6/8/8/8/8/7R w - - 0 1", toy(toy_star_tie),
            {"cats": {("STARN", "T*")}, "success": True, "L": 2}, outroot=O)
    control("C07-starred-gap", "k7/8/1K6/8/8/8/8/7R w - - 0 1", toy(toy_gap_starred),
            {"cats": {("GAP", "T*1"), ("STAR0", "T*1")}, "success": False}, outroot=O)
    # 4 state cycle (memory constant)
    control("C08-state-cycle", "7k/5K2/R7/8/8/8/8/8 w - - 0 1", toy(toy_cycle, "loop"),
            {"cats": {("CYCLE", "state"), ("REP2", W), ("REP2", Bk), ("REP3", W), ("REP3", Bk)},
             "success": False, "fifty": True}, outroot=O)
    # 5 repetition across DISTINCT memory states (counter), no state cycle
    control("C09-twofold-white-only", "7k/5K2/R7/8/8/8/8/8 w - - 0 1", toy(make_counter_toy(shuttle, 2), 0),
            {"cats": {("REP2", W)}, "success": True, "L": 3, "no_state_cycle": True}, outroot=O)
    control("C10-threefold-white", "7k/5K2/R7/8/8/8/8/8 w - - 0 1", toy(make_counter_toy(shuttle, 4), 0),
            {"cats": {("REP2", W), ("REP2", Bk), ("REP3", W)}, "success": False, "L": 5,
             "no_state_cycle": True, "first3": (8, W)}, outroot=O)
    control("C11-twofold-both-turns", "8/5K1k/R7/8/8/8/8/8 w - - 0 1", toy(make_counter_toy(bseq, 3), 0),
            {"cats": {("REP2", W), ("REP2", Bk)}, "success": True, "L": 4, "no_state_cycle": True}, outroot=O)
    control("C12-threefold-black-first", "8/5K1k/R7/8/8/8/8/8 w - - 0 1", toy(make_counter_toy(bseq, 5), 0),
            {"cats": {("REP2", W), ("REP2", Bk), ("REP3", W), ("REP3", Bk)}, "success": False, "L": 6,
             "no_state_cycle": True, "first3": (9, Bk)}, outroot=O)
    # 6 negative control: same board in different branches with distinct memories
    control("C13-same-board-other-branch", "7k/5K2/R7/8/8/8/8/8 w - - 0 1", toy(toy_split),
            {"cats": set(), "success": True, "L": 3, "multi": 2}, outroot=O)
    # 7 fifty-move boundary (parameterised limit, then the real 100-ply limit)
    zfen = "k1K5/1R6/8/8/8/8/8/8 w - - 0 1"
    control("C14-fifty-limit4", zfen, sel, {"fifty": True, "success": False}, limit=4, outroot=O)
    control("C15-fifty-limit5-mate-at-limit", zfen, sel, {"fifty": False, "success": True}, limit=5, outroot=O)
    control("C16-mate-on-white-move-50", "8/5K1k/R7/8/8/8/8/8 w - - 0 1", toy(make_counter_toy(shuttle, 49), 0),
            {"fifty": False, "L": 50, "ext": 98}, outroot=O)
    control("C17-mate-on-white-move-51", "7k/5K2/R7/8/8/8/8/8 w - - 0 1", toy(make_counter_toy(shuttle, 50), 0),
            {"fifty": True, "L": 51, "ext": 100}, outroot=O)
    # 8 frozen adapter on a constructed non-start root (stage-one F2 example): stalemate + RED
    import krk_method as km
    selF = Selector("frozen, root memory continue_at=B1", sel.fn, km.Memory(phase="one", next_rule="B1"),
                    gap_types=sel.gap_types, gap_info=sel.gap_info, is_starred_rule=sel.is_starred_rule)
    control("C18-frozen-adapter-B1-root", "k1K5/7R/8/8/8/8/8/8 w - - 0 1", selF,
            {"cats": {("STALEMATE", "B1"), ("RED", "B1 stalemate")}, "success": False}, outroot=O)

    # 9 witness replay checks on rendered outputs
    if O:
        import json
        print("\n## witness replay checks (rendered findings.json, python-chess on the actual move stack)")
        f = json.load(open(os.path.join(O, "C09-twofold-white-only", "findings.json")))
        e = [x for x in f if x["category"] == "REP2"][0]["instances"][0]["final"]
        check("C09 witness: final position occurs twice, not three times",
              e["is_repetition_2"] and not e["is_repetition_3"] and e["occurrences_of_final_position"] == 2)
        f = json.load(open(os.path.join(O, "C10-threefold-white", "findings.json")))
        e = [x for x in f if x["category"] == "REP3"][0]["instances"][0]["final"]
        check("C10 witness: third occurrence, claimable (White to move)",
              e["is_repetition_3"] and e["can_claim_threefold"] and e["fen"].split()[1] == "w")
        f = json.load(open(os.path.join(O, "C12-threefold-black-first", "findings.json")))
        e = [x for x in f if x["category"] == "REP3" and x["qualifier"] == Bk][0]["instances"][0]["final"]
        check("C12 witness: third occurrence on Black's turn, claimable",
              e["is_repetition_3"] and e["can_claim_threefold"] and e["fen"].split()[1] == "b")
        f = json.load(open(os.path.join(O, "C08-state-cycle", "findings.json")))
        e = [x for x in f if x["category"] == "CYCLE"][0]["instances"][0]
        check("C08 witness: cycle line returns to the same board and memory",
              e["final"]["memory"] == e["memory"] and e["final"]["fen"].split()[:2] == e["state_fen"].split()[:2],
              f"{e['state_fen']} / {e['memory']}")
        s = json.load(open(os.path.join(O, "C17-mate-on-white-move-51", "summary.json")))
        check("C17 fifty witness: python-chess can_claim_fifty at hmc 100",
              s["fifty_witness"]["final"]["halfmove_clock"] >= 100 and s["fifty_witness"]["final"]["can_claim_fifty"])
        s = json.load(open(os.path.join(O, "C06-star-tie-longest", "summary.json")))
        check("C06 longest line rendered with rules", s["longest_line_success_cohort"]["rules"] == ["T*", "T-fin"],
              str(s["longest_line_success_cohort"]["rules"]))

    # 9b robustness: an injected witness failure is recorded, results still written
    if O:
        print("\n## injected witness failure (path search returns None)")
        orig = H.path_between
        H.path_between = lambda *x: None
        try:
            G = run_graph("7k/5K2/R7/8/8/8/8/8 w - - 0 1", toy(make_counter_toy(shuttle, 2), 0), 100,
                          os.path.join(O, "C19-injected-witness-failure"), "C19")
        finally:
            H.path_between = orig
        s = json.load(open(os.path.join(O, "C19-injected-witness-failure", "summary.json")))
        check("C19 witness failure recorded, counts kept", s["witness_errors"] >= 1 and s["witnesses_complete"] is False
              and s["starts"]["examined"] == 1 and s["categories_affected_starts"]["REP2"] == 1)

    # 10 domain counters on a hand-derivable sub-domain (black king on a8): 48*48 + 2*309 = 2922
    print("\n## start-domain counters, sub-domain BK=a8 (hand-derived 2922)")
    A1, A2 = H.starts_geometric(chess.A8), H.starts_python_chess(chess.A8)
    check("count BK=a8 geometric == 2922", len(A1) == 2922, str(len(A1)))
    check("count BK=a8 python-chess == 2922", len(A2) == 2922, str(len(A2)))
    check("count BK=a8 identical sets", set(A1) == set(A2))

    # 11 timing of the frozen selector on stage-one example positions (resource estimate only)
    print("\n## timing (resource estimate only; candidate outputs not recorded)")
    fens = ["8/8/5k2/8/3R4/8/1K6/8 w - - 0 1", "R7/8/8/8/3k4/8/8/7K w - - 0 1", "k7/8/K7/8/8/8/R7/8 w - - 0 1",
            "8/8/8/8/4k3/8/2R5/4K3 w - - 0 1", "k7/8/K7/8/8/8/8/1R6 w - - 0 1"]
    t = time.time()
    n = 0
    for _ in range(200):
        for f_ in fens:
            b = chess.Board(f_)
            try:
                for c in sel.fn(b, sel.initial_memory):
                    b.push(c.move); b.is_checkmate(); b.is_stalemate(); b.pop()
            except Exception:
                pass
            n += 1
    w = (time.time() - t) / n
    t = time.time()
    m = 0
    for _ in range(200):
        for f_ in fens:
            b = chess.Board(f_)
            b.turn = chess.BLACK
            for x in list(b.legal_moves):
                b.push(x); H.encode(b) if len(b.piece_map()) == 3 else None; b.pop()
            m += 1
    bl = (time.time() - t) / m
    print(f"  White state (selector + mate/stalemate tests): {w * 1e6:.0f} us; Black state expansion: {bl * 1e6:.0f} us")

    npass = sum(1 for r in RESULTS if r[1])
    print(f"\n# controls: {npass}/{len(RESULTS)} checks passed  {H.now()}")
    return 0 if npass == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
