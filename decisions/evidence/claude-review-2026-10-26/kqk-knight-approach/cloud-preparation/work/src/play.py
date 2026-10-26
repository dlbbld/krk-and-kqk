"""Run the literal KQK knight-approach method.

Examples (run from the repository root):
  python3 src/play.py --fen "8/8/8/4k3/8/8/8/K6Q w - - 0 1"
  python3 src/play.py --fen "..." --white far --black center --md
  python3 src/play.py --select "8/8/8/8/8/8/1k6/3Q1K2 w - - 0 1" --mode rule:F1 --phase P3

White's choice among tied candidates and Black's replies are policies chosen
by the reviewer, never by the method. See games.md for which policies were used.
"""

import argparse
import random
import sys

import kqk_mechanics as M
import kqk_method as K
from kqk_mechanics import name, cheb

CENTER = (3.5, 3.5)


def center_dist(s):
    return max(abs(s[0] - CENTER[0]), abs(s[1] - CENTER[1]))


# ------------------------------------------------------------ White tie policy

def make_white_policy(spec):
    """Chooses among the method's candidates only. Never adds or removes one."""
    if spec == "first":
        return lambda p, d: d.candidates[0], "first candidate in alphabetical order of destination"
    if spec == "last":
        return lambda p, d: d.candidates[-1], "last candidate in alphabetical order of destination"
    if spec.startswith("random:"):
        rng = random.Random(int(spec.split(":")[1]))
        return lambda p, d: rng.choice(d.candidates), f"uniform random (seed {spec.split(':')[1]})"
    if spec == "far":
        def far(p, d):
            # Adversarial to the method's progress: king moves as far from Black's king as allowed.
            return max(d.candidates, key=lambda m: (cheb(m.to, p.bk), name(m.to)))
        return far, "candidate farthest (king distance) from Black's king; ties by destination name"
    if spec == "near":
        def near(p, d):
            return min(d.candidates, key=lambda m: (cheb(m.to, p.bk), name(m.to)))
        return near, "candidate nearest (king distance) to Black's king; ties by destination name"
    raise ValueError(spec)


# ------------------------------------------------------------ Black reply policy

def make_black_policy(spec):
    script = None
    base = spec
    if spec.startswith("script:"):
        body = spec.split(":", 1)[1]
        parts = body.split("|")
        script = [x.strip() for x in parts[0].split(",") if x.strip()]
        base = parts[1] if len(parts) > 1 else "center"
    rng = random.Random(int(base.split(":")[1])) if base.startswith("random:") else None

    def mobility(p_after_white, to):
        nxt = M.apply_black(p_after_white, to)
        if nxt.wq is None:
            return 99
        # squares Black's king could use next turn if White passed (rough freedom measure)
        return len(M.black_king_destinations(M.Pos(nxt.wk, nxt.wq, nxt.bk, False)))

    def choose(p, ply_index):
        moves = sorted(M.black_king_destinations(p), key=name)
        if p.wq in moves:
            return p.wq, "captures the unprotected queen"
        if script and ply_index < len(script):
            want = M.sq(script[ply_index].lstrip("K"))
            if want in moves:
                return want, "scripted reply"
            raise ValueError(f"scripted reply {script[ply_index]} illegal in {p.fen()}")
        if base == "center":
            best = min(moves, key=lambda s: (center_dist(s), -mobility(p, s), name(s)))
            return best, "nearest the centre, then most freedom"
        if base == "corner":
            best = min(moves, key=lambda s: (min(cheb(s, c) for c in M.CORNERS), name(s)))
            return best, "nearest a corner"
        if base == "away":
            best = max(moves, key=lambda s: (cheb(s, p.wk), -center_dist(s), name(s)))
            return best, "farthest from White's king, then nearest centre"
        if base == "edge":
            # stay on/near the edge but away from corners: tests edge play
            best = min(moves, key=lambda s: (min(s[0], 7 - s[0], s[1], 7 - s[1]),
                                             -min(cheb(s, c) for c in M.CORNERS), name(s)))
            return best, "on the edge, as far from corners as possible"
        if rng:
            return rng.choice(moves), "uniform random"
        raise ValueError(spec)

    return choose


# ------------------------------------------------------------------ game loop

def play(fen, white="first", black="center", max_white=75, strict_star=False, phase=None, mode=("start",)):
    """phase/mode let a game start from a stated method memory (used only for single-position checks)."""
    p = M.from_fen(fen)
    method = K.Method(strict_star=strict_star)
    method.phase, method.mode = phase, mode
    wpol, wdesc = make_white_policy(white)
    bpol = make_black_policy(black)
    rows, seen = [], {}
    result = None
    n = 0
    while True:
        if n >= max_white:
            result = f"stopped: move cap of {max_white} White moves reached without mate"
            break
        key = (p.wk, p.wq, p.bk, method.phase, method.mode)
        if key in seen and not white.startswith("random") and not black.startswith("random"):
            result = (f"stopped: position and method memory repeat White move {seen[key]} "
                      f"(deterministic policies, so play would cycle forever)")
            break
        seen[key] = n + 1
        try:
            d = method.choose(p)
        except K.InstructionGap as g:
            rows.append({"n": n + 1, "fen": p.fen(), "gap": str(g), "memory": method.memory()})
            result = f"INSTRUCTION-GAP at rule {g.rule}: {g.reason}"
            break
        mv = wpol(p, d)
        san = M.white_san(p, mv)
        pa = M.apply_white(p, mv)
        notes = list(d.star_findings) + method.after_white(d, mv, p, pa)
        row = {"n": n + 1, "fen": p.fen(), "phase": d.phase, "rule": d.rule, "move": san,
               "cands": [M.white_san(p, c) for c in d.candidates], "trace": d.trace,
               "memory_before": d.memory_before, "notes": notes}
        rows.append(row)
        n += 1
        status = M.black_status(pa)
        if status != "play":
            row["memory_after"] = f"phase={method.phase}; pending={K.describe_mode(method.pending)}"
            result = f"{status} after White move {n} ({san}) by rule {d.rule}"
            break
        to, why = bpol(pa, n - 1)
        row["black"] = M.black_san(pa, to)
        row["black_why"] = why
        pb = M.apply_black(pa, to)
        if pb.wq is None:
            result = f"draw: Black captured the queen after White move {n}"
            break
        row["notes"] += method.after_black(pb)
        row["memory_after"] = method.memory()
        p = pb
    return {"fen": fen, "white": white, "white_desc": wdesc, "black": black, "rows": rows,
            "result": result, "white_moves": n, "findings": method.findings}


def to_markdown(g, verbose=True):
    out = [f"Start FEN `{g['fen']}` — White ties: {g['white_desc']}; Black: `{g['black']}`", ""]
    out.append("| # | FEN before White's move | Memory used to select | Move | Rule (phase) | All candidates "
               "| Black | Memory after Black's reply | Notes |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in g["rows"]:
        if "gap" in r:
            out.append(f"| {r['n']} | `{r['fen']}` | {r['memory']} | — | — | — | — | — | **{r['gap']}** |")
            continue
        notes = "; ".join(r["notes"]) if r["notes"] else ""
        out.append(f"| {r['n']} | `{r['fen']}` | {r['memory_before']} | {r['move']} | {r['rule']} ({r['phase']}) | "
                   f"{', '.join(r['cands'])} | {r.get('black', '—')} | {r.get('memory_after', '')} | {notes} |")
    out.append("")
    out.append(f"**Result:** {g['result']}. White moves: {g['white_moves']}.")
    return "\n".join(out)


def to_text(g):
    lines = [f"Start {g['fen']}  white={g['white']} black={g['black']}"]
    for r in g["rows"]:
        if "gap" in r:
            lines.append(f"{r['n']:>3}. {r['fen']}  ** {r['gap']}")
            continue
        lines.append(f"{r['n']:>3}. {r['fen']:<40} {r['move']:<6} [{r['rule']}/{r['phase']}] "
                     f"cands={','.join(r['cands'])}  black={r.get('black', '-')}  mem: {r.get('memory_after', '')}")
        for t in r["trace"]:
            lines.append(f"       . {t}")
        for x in r["notes"]:
            lines.append(f"       !! {x}")
    lines.append(f"RESULT: {g['result']} (White moves {g['white_moves']})")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fen")
    ap.add_argument("--white", default="first")
    ap.add_argument("--black", default="center")
    ap.add_argument("--max", type=int, default=75)
    ap.add_argument("--strict-star", action="store_true")
    ap.add_argument("--md", action="store_true")
    ap.add_argument("--select", help="show the method's candidates for one White-to-move FEN")
    ap.add_argument("--mode", default="start", help="start | proceed:P2 | rule:F1 (method memory)")
    ap.add_argument("--phase", default=None, help="current phase memory for --select, e.g. P3")
    a = ap.parse_args(argv)
    if a.select:
        p = M.from_fen(a.select)
        meth = K.Method(strict_star=a.strict_star)
        meth.phase = a.phase
        meth.mode = ("start",) if a.mode == "start" else tuple(a.mode.split(":"))
        try:
            d = meth.choose(p)
        except K.InstructionGap as g:
            print(g)
            return 2
        print(f"phase {d.phase}, rule {d.rule}: {', '.join(M.white_san(p, c) for c in d.candidates)}")
        for t in d.trace:
            print("  .", t)
        for s in d.star_findings:
            print("  !!", s)
        return 0
    g = play(a.fen, a.white, a.black, a.max, a.strict_star)
    print(to_markdown(g) if a.md else to_text(g))
    return 0


if __name__ == "__main__":
    sys.exit(main())
