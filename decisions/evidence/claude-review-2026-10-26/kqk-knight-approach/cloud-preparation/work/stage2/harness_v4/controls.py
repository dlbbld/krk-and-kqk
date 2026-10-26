"""Harness controls (v4). Tests the harness, not the method.
Run: python3 stage2/harness_v4/controls.py   (writes stage2/harness_v4/controls_result.txt)
Exit status 0 only if every control passes.
"""
import io
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import engine as E                                   # noqa: E402
from engine import Graph, FAILURE_MASK, flag_names   # noqa: E402
from naive_oracle import naive                       # noqa: E402
import toy_games                                     # noqa: E402
import count_starts                                  # noqa: E402
from kqk_adapter import KQKAdapter                   # noqa: E402
import play                                          # noqa: E402  (frozen src/play.py, for game lines)

OUT = io.StringIO()
FAILS = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.write(s + "\n")


def check(name, ok, detail=""):
    say(f"[{'PASS' if ok else 'FAIL'}] {name}{' — ' + detail if detail else ''}")
    if not ok:
        FAILS.append(name)


def build(adapter):
    g = Graph(adapter, log=lambda *a: None)
    g.build()
    g.analyse()
    return g


def toy_controls():
    say("== Toy-game controls (engine and independent naive oracle) ==")
    for name, (game, starts, expect) in toy_games.CONTROLS.items():
        ad = toy_games.ToyAdapter(game, starts)
        g = build(ad)
        res = {g.keys[s]: (f, L) for s, f, L, w in g.start_results()}
        for st, (fails, need_fail, need_L, need_audit) in expect.items():
            f, L = res[st]
            ok = (bool(f & FAILURE_MASK) == fails and (f & need_fail) == need_fail
                  and (f & need_audit) == need_audit and (L == (need_L if need_L is not None else -1)))
            check(f"engine {name} [{st}]", ok, f"flags={flag_names(f)} L={L}")
            nv = naive(ad, st)
            nf = nv["flags"]
            need_n = need_fail
            if need_fail & E.F_CYCLE:      # a memory cycle shows as a third occurrence on a real line
                need_n = (need_fail & ~E.F_CYCLE) | (nf & (E.F_THREEFOLD | E.F_FIFTY))
            okn = (bool(nf & FAILURE_MASK) == fails and (nf & need_n) == need_n and need_n != 0 or not fails) \
                and (nf & need_audit) == need_audit and (nv["L"] == need_L)
            check(f"naive  {name} [{st}]", okn, f"flags={flag_names(nf)} L={nv['L']}")


def count_control():
    say("== Start-count derivation ==")
    total, adj, chk, legal = count_starts.count_independent()
    b = count_starts.count_frozen_mechanics()
    check("start count: independent ray code = frozen mechanics = arithmetic",
          legal == b == total - adj - chk and total == 64 * 63 * 62,
          f"placements {total}, adjacent kings {adj}, Black in check {chk}, legal {legal}, frozen {b}")
    return legal


GAMES = [("8/8/8/4k3/8/8/8/3QK3 w - - 0 1", "first", "center"),
         ("8/8/2k5/8/8/5K2/8/Q7 w - - 0 1", "far", "corner"),
         ("k7/8/1Q6/1K6/8/8/8/8 w - - 0 1", "first", "center"),
         ("8/8/8/8/8/1k6/8/K1Q5 w - - 0 1", "first", "away"),
         ("8/8/8/8/8/6K1/7Q/5k2 w - - 0 1", "first", "center")]


def game_line_controls(strict):
    say(f"== Frozen games contained in the single-start graphs ({'strict-star' if strict else 'default'}) ==")
    rates = []
    for fen, w, b in GAMES:
        ad = KQKAdapter(strict_star=strict, start_positions=[(fen, None, ("start",))])
        t = time.time()
        g = build(ad)
        dt = time.time() - t
        rates.append((g.n, dt))
        v, ok, why = g.starts[0], True, ""
        game = play.play(fen, w, b, 75, strict_star=strict)
        for r in game["rows"]:
            if "gap" in r:
                ok = ok and g.cnt[v] == 0 and bool(g.own[v] & E.F_GAP)
                break
            if g.rule[v] != r["rule"]:
                ok, why = False, f"rule {g.rule[v]} != {r['rule']} at {r['fen']}"
                break
            o, k = g.off[v], g.cnt[v]
            sans = [ad.edge_text(g.keys[v], g.label[o + j]) for j in range(k)]
            if sorted(sans) != sorted(r["cands"]):
                ok, why = False, f"candidates {sans} != {r['cands']}"
                break
            j = sans.index(r["move"])
            c = g.child[o + j]
            if "black" not in r:
                ok = ok and c == E.MATE
                break
            o2, k2 = g.off[c], g.cnt[c]
            bs = [ad.edge_text(g.keys[c], g.label[o2 + x]) for x in range(k2)]
            v = g.child[o2 + bs.index(r["black"])]
        s, f, L, wn = g.start_results()[0]
        check(f"game line in graph: {fen}", ok,
              why or f"{g.n} nodes in {dt:.2f}s; start flags {flag_names(f)}, L={L}")
    return rates


SMALL_STARTS = ["8/8/8/8/8/6K1/7Q/5k2 w - - 0 1", "8/8/8/8/8/8/8/k1K1Q3 w - - 0 1",
                "8/8/8/8/8/1QK5/8/k7 w - - 0 1", "8/8/8/8/4K3/8/3Q4/k7 w - - 0 1",
                "k7/8/1Q6/1K6/8/8/8/8 w - - 0 1", "7k/8/8/6Q1/8/8/8/K7 w - - 0 1"]


def naive_vs_engine(strict):
    say(f"== Naive oracle vs engine on small real starts ({'strict-star' if strict else 'default'}) ==")
    for fen in SMALL_STARTS:
        ad = KQKAdapter(strict_star=strict, start_positions=[(fen, None, ("start",))])
        g = build(ad)
        s, f, L, wn = g.start_results()[0]
        nv = naive(ad, g.keys[s], budget=3_000_000)
        if nv is None:
            say(f"[SKIP] {fen}: naive budget exceeded (engine flags {flag_names(f)}, L={L})")
            continue
        nf = nv["flags"]
        same_fail = bool(f & FAILURE_MASK) == bool(nf & FAILURE_MASK)
        same_L = (L if L >= 0 else None) == nv["L"]
        audit = E.F_DEEPRED | E.F_STAR | E.F_EXIT | E.F_MATECLAIM | E.F_INFO | E.F_SECOND
        same_audit = (f & audit) == (nf & audit) if not (f & FAILURE_MASK) else True
        check(f"naive == engine: {fen}", same_fail and same_L and same_audit,
              f"engine {flag_names(f)} L={L}; naive {flag_names(nf)} L={nv['L']} ({nv['calls']} calls)")


MEMORY_CASES = [  # positions.md cases with hand-set memory: flags the engine must surface
    ("P9 DEEP RED", "1Q6/8/8/8/8/K7/8/k7 w - - 0 1", "P1", ("rule", "C1"), False, E.F_DEEPRED),
    ("P13 queen lost", "8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1", "P2", ("rule", "K1"), False, E.F_QUEEN_LOST),
    ("P8 gap M1", "8/8/8/8/8/6K1/7Q/5k2 w - - 0 1", "P2", ("rule", "K1"), False, E.F_GAP),
    ("P7 gap K1..K3", "8/8/8/4Q3/5K2/3k4/8/8 w - - 0 1", "P2", ("rule", "K1"), False, E.F_GAP | E.F_INFO),
    ("P1 F1 two moves", "8/8/8/8/5Q2/7K/8/k7 w - - 0 1", "P3", ("rule", "F1"), False, E.F_STAR),
    ("P3 F1 none (default)", "8/8/6Q1/8/8/7K/8/k7 w - - 0 1", "P3", ("rule", "F1"), False, E.F_STAR),
    ("P3 F1 none (strict)", "8/8/6Q1/8/8/7K/8/k7 w - - 0 1", "P3", ("rule", "F1"), True, E.F_STAR | E.F_GAP),
    ("P4 exit state + gap", "8/8/8/3Q4/8/8/8/k2K4 w - - 0 1", "P3", ("rule", "F1"), False, E.F_EXIT | E.F_GAP),
]


def memory_controls():
    say("== Hand-set memory cases from positions.md are surfaced ==")
    for name, fen, phase, mode, strict, need in MEMORY_CASES:
        ad = KQKAdapter(strict_star=strict, start_positions=[(fen, phase, mode)])
        g = build(ad)
        s, f, L, wn = g.start_results()[0]
        check(f"memory case {name}", (f & need) == need, f"flags {flag_names(f)}")


def witness_controls():
    say("== Witness extraction ==")
    game, starts, _ = toy_games.CONTROLS["third_occurrence_black_turn_distinct_memories"]
    ad = toy_games.ToyAdapter(game, starts)
    g = build(ad)
    tf = [v for v in range(g.n) if g.own[v] & E.F_THREEFOLD]
    edges = g.threefold_witness(tf[0])
    boards = [ad.board(g.keys[tf[0]])] + [ad.board(g.keys[g.child[e]]) for e in edges]
    check("threefold witness shows the board three times", boards.count(boards[0]) == 3, str(boards))
    game, starts, _ = toy_games.CONTROLS["memory_cycle_with_exit"]
    ad = toy_games.ToyAdapter(game, starts)
    g = build(ad)
    cyc = g.cycle_witness(g.starts[0])
    check("cycle witness returns to its node", cyc is not None and g.child[cyc[-1]] == g.starts[0], str(cyc))
    game, starts, _ = toy_games.CONTROLS["success_with_ties"]
    ad = toy_games.ToyAdapter(game, starts)
    g = build(ad)
    ln = g.longest_mating_line(g.starts[0])
    check("longest line has L White moves", sum(1 for e in ln if g.side[g.esrc[e]] == 0) == 3, str(ln))


SMOKE = ["8/8/8/4k3/8/8/8/3QK3 w - - 0 1", "1Q6/8/8/8/8/K7/8/k7 w - - 0 1@P1@rule:C1",
         "8/8/8/8/8/5K2/6Q1/4k3 w - - 0 1@P2@rule:K1", "8/8/6Q1/8/8/7K/8/k7 w - - 0 1@P3@rule:F1"]
RUNNER_EXPECT = {
    "default": {"DEEP RED | C1", "queen lost | K3", "one-move claim | F1", "memory cycle | F4"},
    "strict-star": {"DEEP RED | C1", "queen lost | K3", "one-move claim | F1", "instruction gap | F1"},
}


def runner_controls():
    """v3: run the measurement runner itself on hand-set smoke starts; check its categories."""
    import json
    import subprocess
    import tempfile
    say("== Measurement runner categorisation (smoke starts, temporary directory) ==")
    for interp, need in RUNNER_EXPECT.items():
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "r")
            cmd = [sys.executable, os.path.join(HERE, "run_measurement.py"), "--interpretation", interp,
                   "--out", out] + [x for f in SMOKE for x in ("--start-fen", f)]
            rc = subprocess.run(cmd, capture_output=True, text=True).returncode
            s = json.load(open(os.path.join(out, "summary.json")))
            keys = set(s["starts_per_category_and_rule"])
            bad = [k for k in keys if k.startswith("one-move claim |") and k.split("| ")[1] not in
                   ("ZB1", "K3", "F1", "F2", "M2")]
            check(f"runner categories ({interp})", rc == 0 and need <= keys and not bad,
                  f"exit {rc}; missing {sorted(need - keys)}; non-(*) one-move labels {bad}")


if __name__ == "__main__":
    t0 = time.time()
    say(f"harness v4 controls, {time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    toy_controls()
    witness_controls()
    count_control()
    rates = game_line_controls(False) + game_line_controls(True)
    naive_vs_engine(False)
    naive_vs_engine(True)
    memory_controls()
    runner_controls()
    n = sum(r[0] for r in rates)
    t = sum(r[1] for r in rates)
    say(f"== Timing (control graphs only): {n} nodes in {t:.1f}s = {n / max(t, 1e-9):.0f} nodes/s ==")
    say(f"RESULT: {'ALL CONTROLS PASSED' if not FAILS else 'FAILED: ' + ', '.join(FAILS)} "
        f"({time.time() - t0:.1f}s)")
    with open(os.path.join(HERE, "controls_result.txt"), "w") as fh:
        fh.write(OUT.getvalue())
    sys.exit(0 if not FAILS else 1)
