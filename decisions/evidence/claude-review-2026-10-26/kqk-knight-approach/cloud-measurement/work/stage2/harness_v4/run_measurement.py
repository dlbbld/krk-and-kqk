"""Exhaustive measurement of the frozen first-stage selector (harness v4).

Full run (every legal White-to-move KQK start, method at its start):
  python3 stage2/harness_v4/run_measurement.py --interpretation default --out stage2/results/default
  python3 stage2/harness_v4/run_measurement.py --interpretation strict-star --out stage2/results/strict-star
Smoke test of the pipeline on chosen starts (NOT a measurement):
  python3 ... --interpretation default --out DIR --start-fen "FEN" [--start-fen "FEN@P3@rule:F1" ...]

Writes into --out: identity.json (hashes, command, start time; written BEFORE the
run), run.log, summary.json, per_start.csv, findings/<category>.jsonl (every
flagged position with a witness line), witnesses.md, longest_line.pgn, and
status.json (end time, exit status). An existing --out directory is refused.
"""
import argparse
import csv
import hashlib
import json
import os
import platform
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import engine as E                      # noqa: E402
from engine import Graph, FAILURE_MASK  # noqa: E402
from kqk_adapter import KQKAdapter      # noqa: E402

FROZEN = ["prompt.md", "instructions.md", "reading.md", "src/kqk_mechanics.py", "src/kqk_method.py",
          "src/play.py"]
LIST_CAP = 2000   # v4: max positions listed per capped category (memory cycle, repetitions)
HARNESS = ["engine.py", "kqk_adapter.py", "run_measurement.py", "count_starts.py"]


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def rule_quotes():
    """Exact rule text from instructions.md, keyed by rule id (for witness reports)."""
    text = open(os.path.join(ROOT, "instructions.md")).read().split("\n")
    quotes, cur, buf = {}, None, []
    for line in text:
        s = line.strip()
        if s.startswith("- **") and " " in s[4:]:
            if cur:
                quotes[cur] = " ".join(buf)
            cur, buf = s[4:].split(" ", 1)[0], [s[2:]]
        elif cur and (s == "" or s.startswith("#") or s.startswith("Note:") or s.startswith("**")):
            quotes[cur] = " ".join(buf)
            cur, buf = None, []
        elif cur:
            buf.append(s)
    if cur:
        quotes[cur] = " ".join(buf)
    return quotes


class Run:
    def __init__(self, a):
        self.a = a
        self.out = a.out
        os.makedirs(os.path.join(self.out, "findings"))
        self.logf = open(os.path.join(self.out, "run.log"), "w", buffering=1)

    def log(self, *x):
        s = f"[{utc()}] " + " ".join(str(v) for v in x)
        print(s, flush=True)
        self.logf.write(s + "\n")

    # ------------------------------------------------------------ lines
    def render(self, start_node, edges):
        g, ad = self.g, self.ad
        rows, v, ply = [], start_node, 0
        for e in edges:
            assert g.esrc[e] == v
            d = ad.describe(g.keys[v], halfmove=ply, fullmove=1 + ply // 2)
            rows.append({"ply": ply, "fen": d["fen"], "memory": d["memory"],
                         "side": "W" if g.side[v] == 0 else "B",
                         "rule": g.rule[v] if g.side[v] == 0 else None,
                         "move": ad.edge_text(g.keys[v], g.label[e]),
                         "note": g.edge_note.get(e, "")})
            c = g.child[e]
            ply += 1
            if c < 0:
                rows.append({"ply": ply, "terminal": E.TERMINAL_NAMES[c]})
                return rows
            v = c
        d = ad.describe(g.keys[v], halfmove=ply, fullmove=1 + ply // 2)
        rows.append({"ply": ply, "fen": d["fen"], "memory": d["memory"],
                     "side": "W" if g.side[v] == 0 else "B", "node_note": g.node_note.get(v, ""),
                     "rule": g.rule[v] if g.side[v] == 0 else None})
        return rows

    def line_edges_to(self, v):
        path = self.g.line_to(v)
        return path[0][0], [e for _, e in path[1:]]

    # ------------------------------------------------------------ categories
    def categorise(self):
        """(category, rule) keys for every flagged node; used for per-rule start counts."""
        g, ad = self.g, self.ad
        cats = {}
        def add(v, key):
            cats.setdefault(v, set()).add(key)
        for v in range(g.n):
            f = g.own[v]
            if not f:
                continue
            rule = g.rule[v]
            if f & E.F_GAP and g.cnt[v] == 0:
                add(v, ("instruction gap", rule))
            if f & E.F_STAR:
                note = g.node_note.get(v, "")
                if f & E.F_GAP and g.cnt[v] == 0:
                    rs = [rule]   # v3: strict-star gap node; its rule is the (*) rule that applied
                else:
                    rs = sorted(set(x.split()[0] for x in note.split("(*) rule ")[1:])) or [rule]
                for r in rs:
                    add(v, ("one-move claim", r))
            if f & E.F_INFO:
                add(v, ("K1 with queen already at knight distance", "K1"))
            if f & E.F_ERROR:
                add(v, ("harness error", rule))
            if f & E.F_CYCLE:
                add(v, ("memory cycle", rule if g.side[v] == 0 else "(Black node)"))
            if f & E.F_THREEFOLD:
                add(v, ("claimable threefold repetition", "board"))
            if f & E.F_SECOND:
                add(v, ("second board occurrence", "board"))
            o, k = g.off[v], g.cnt[v]
            for j in range(k):
                e, c = o + j, g.child[o + j]
                ef = g.edge_flag.get(e, 0)
                if ef & E.F_DEEPRED:
                    add(v, ("DEEP RED", rule))
                if ef & E.F_MATECLAIM:
                    add(v, ("stated mate not achieved", rule))
                if ef & E.F_EXIT:
                    add(v, ("exit state not met", ad.decode(g.keys[v])[4][0]))
                if c == E.STALEMATE:
                    add(v, ("stalemate", rule))
                if c == E.QUEEN_LOST:
                    add(v, ("queen lost", ad.decode(g.keys[v])[4][2]))
        self.cats = cats
        keys = sorted(set(k for s in cats.values() for k in s), key=str)
        self.catbit = {k: i for i, k in enumerate(keys)}
        own = {v: sum(1 << self.catbit[k] for k in s) for v, s in cats.items()}
        reach = [0] * g.n
        for comp in g.comps:
            x = 0
            for v in comp:
                x |= own.get(v, 0)
                for c in g.children(v):
                    if c >= 0 and g.comp[c] != g.comp[v]:
                        x |= reach[c]
            for v in comp:
                reach[v] = x
        self.catreach = reach

    # ------------------------------------------------------------ main
    def main(self):
        a = self.a
        strict = a.interpretation == "strict-star"
        custom = None
        if a.start_fen:   # smoke tests only: "FEN" or "FEN@PHASE@rule:R" (hand-set method memory)
            custom = []
            for spec in a.start_fen:
                parts = spec.split("@")
                if len(parts) == 1:
                    custom.append((parts[0], None, ("start",)))
                else:
                    custom.append((parts[0], parts[1], tuple(parts[2].split(":"))))
        self.ad = KQKAdapter(strict_star=strict, start_positions=custom)
        self.g = g = Graph(self.ad, log=self.log)
        t0 = time.time()
        g.build()
        self.log(f"build done in {time.time() - t0:.0f}s")
        g.analyse()
        self.log(f"analysis done in {time.time() - t0:.0f}s")
        self.categorise()
        self.log(f"categories: {len(self.catbit)}")
        res = g.start_results()
        self.write_results(res, time.time() - t0)

    def write_results(self, res, elapsed):
        g, ad, out = self.g, self.ad, self.out
        n = len(res)
        succ = [(s, L) for s, f, L, w in res if not (f & FAILURE_MASK)]
        errors = sum(1 for v in range(g.n) if g.own[v] & E.F_ERROR)
        per_bit = {name: sum(1 for _, f, _, _ in res if f & bit) for bit, name in E.FLAG_NAMES.items()}
        per_cat = {}
        for s, f, L, w in res:
            x = self.catreach[s]
            for k, i in self.catbit.items():
                if x >> i & 1:
                    per_cat[k] = per_cat.get(k, 0) + 1
        pos_count = {}
        for v, ks in self.cats.items():
            for k in ks:
                pos_count[k] = pos_count.get(k, 0) + 1
        all_ok = len(succ) == n and errors == 0
        Ls = [L for _, L in succ]
        summary = {
            "interpretation": self.a.interpretation,
            "smoke_test_only": bool(self.a.start_fen),
            "legal_starting_positions_examined": n,
            "starts_mating_under_every_choice_and_reply": len(succ),
            "max_L_all_starts": max(Ls) if all_ok and Ls else None,
            "mean_L_all_starts": (sum(Ls) / len(Ls)) if all_ok and Ls else None,
            "successful_cohort": {"denominator": len(succ), "max_L": max(Ls) if Ls else None,
                                  "mean_L": sum(Ls) / len(Ls) if Ls else None},
            "starts_per_flag": per_bit,
            "starts_per_category_and_rule": {f"{k[0]} | {k[1]}": c for k, c in sorted(per_cat.items(), key=str)},
            "positions_per_category_and_rule": {f"{k[0]} | {k[1]}": c for k, c in sorted(pos_count.items(), key=str)},
            "graph": {"nodes": g.n, "edges": len(g.child), "memory_states": len(ad.mem_table)},
            "checks": {"repetition_on_board_history_both_turns": True, "fifty_move_limit": True,
                       "harness_errors": errors, "complete": errors == 0},
            "elapsed_seconds": round(elapsed, 1),
            "listing_cap_per_category": {"categories": ["memory cycle", "second board occurrence",
                                                        "claimable threefold repetition"], "cap": LIST_CAP},
        }
        with open(os.path.join(out, "summary.json"), "w") as fh:
            json.dump(summary, fh, indent=2)
        self.log("summary written")
        with open(os.path.join(out, "per_start.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["start_fen", "fails", "flags", "L", "max_white_turns"])
            for s, f, L, wn in res:
                w.writerow([ad.describe(g.keys[s])["fen"], int(bool(f & FAILURE_MASK)),
                            ";".join(E.flag_names(f)), L if L >= 0 else "", wn if wn >= 0 else "inf"])
        # every flagged position with a witness line from some start
        files = {}
        depth = [0] * g.n
        for v in range(g.n):
            p = g.parent[v]
            depth[v] = depth[p] + 1 if p >= 0 else 0
        examples = {}
        written = {}
        capped = {"memory cycle", "second board occurrence", "claimable threefold repetition"}
        for v in sorted(self.cats, key=lambda x: depth[x]):
            for k in self.cats[v]:
                if k[0] in capped:   # v4: listing capped (counts stay complete in summary.json)
                    written[k[0]] = written.get(k[0], 0) + 1
                    if written[k[0]] > LIST_CAP:
                        examples.setdefault(k, v)
                        continue
                fname = k[0].replace(" ", "_").replace("(", "").replace(")", "").replace("*", "star")
                fh = files.get(fname)
                if fh is None:
                    fh = files[fname] = open(os.path.join(out, "findings", fname + ".jsonl"), "w")
                s, edges = self.line_edges_to(v)
                d = ad.describe(g.keys[v])
                o, cnt = g.off[v], g.cnt[v]
                fh.write(json.dumps({"category": k[0], "rule": k[1], "fen": d["fen"], "memory": d["memory"],
                                     "selected_rule": g.rule[v], "node_note": g.node_note.get(v, ""),
                                     "moves": [ad.edge_text(g.keys[v], g.label[o + j]) for j in range(cnt)],
                                     "edge_notes": [g.edge_note.get(o + j, "") for j in range(cnt)],
                                     "witness_start": ad.describe(g.keys[s])["fen"],
                                     "witness_line": [ad.edge_text(g.keys[g.esrc[e]], g.label[e]) for e in edges]})
                         + "\n")
                examples.setdefault(k, v)
        for fh in files.values():
            fh.close()
        self.write_witnesses(examples, res, succ)
        self.log(f"results written: {len(self.cats)} flagged positions")

    def write_witnesses(self, examples, res, succ):
        g, ad = self.g, self.ad
        q = rule_quotes()
        md = [f"# Witness lines ({self.a.interpretation})\n",
              "One shortest-discovered example per category and rule. Full lists: findings/*.jsonl.\n"]
        def table(start, edges):
            rows = self.render(start, edges)
            t = ["| ply | FEN before move | memory | rule | move | note |", "| --- | --- | --- | --- | --- | --- |"]
            for r in rows:
                if "terminal" in r:
                    t.append(f"| {r['ply']} | — | — | — | **{r['terminal']}** | |")
                else:
                    t.append(f"| {r['ply']} | `{r['fen']}` | {r['memory']} | {r.get('rule') or ''} | "
                             f"{r.get('move', '(end of witness)')} | {r.get('note') or r.get('node_note', '')} |")
            return "\n".join(t)
        for k, v in sorted(examples.items(), key=str):
            s, edges = self.line_edges_to(v)
            md.append(f"## {k[0]} — {k[1]}\n")
            if k[1] in q:
                md.append(f"> {q[k[1]]}\n")
            extra = []
            if k[0] == "memory cycle":
                cyc = g.cycle_witness(v) or []
                extra = cyc + cyc          # repeat: the board reaches its third occurrence
                md.append("Line to a node on a memory cycle, then the cycle twice (third occurrence of the board "
                          "with the same method memory).\n")
            elif k[0] == "claimable threefold repetition":
                extra = g.threefold_witness(v)
                md.append("Line to the first occurrence, then the path on which the same board (same side to "
                          "move) occurs a second and third time with different method memories.\n")
            md.append(table(s, edges + extra) + "\n")
        fifty = [r for r in res if r[3] > E.FIFTY_WHITE_MOVES]
        if fifty:
            s = fifty[0][0]
            edges, v = [], s
            while g.cnt[v] and len(edges) < 2 * E.FIFTY_WHITE_MOVES:
                o, k = g.off[v], g.cnt[v]
                j = max(range(k), key=lambda j: g.Wn[g.child[o + j]] if g.child[o + j] >= 0 else -1)
                edges.append(o + j)
                v = g.child[o + j]
                if v < 0:
                    break
            md.append("## fifty-move limit\n\nA line on which White reaches its 51st move without mate.\n")
            md.append(table(s, edges) + "\n")
        with open(os.path.join(self.out, "witnesses.md"), "w") as fh:
            fh.write("\n".join(md))
        if succ:
            s, L = max(succ, key=lambda x: (x[1], -x[0]))
            edges = g.longest_mating_line(s)
            rows = self.render(s, edges)
            pgn = [f'[Event "Longest mating line ({self.a.interpretation}, successful cohort)"]',
                   f'[SetUp "1"]', f'[FEN "{rows[0]["fen"]}"]', f'[Result "1-0"]', ""]
            moves = []
            for r in rows:
                if "move" not in r:
                    continue
                if r["side"] == "W":
                    moves.append(f"{r['ply'] // 2 + 1}. {r['move']} {{{r['rule']}}}")
                else:
                    moves.append(r["move"])
            pgn.append(" ".join(moves) + " 1-0")
            with open(os.path.join(self.out, "longest_line.pgn"), "w") as fh:
                fh.write("\n".join(pgn) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--interpretation", choices=["default", "strict-star"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--start-fen", action="append", default=[])
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit(f"refusing to overwrite existing output directory {a.out}")
    r = Run(a)
    ident = {"command": " ".join([sys.executable] + sys.argv), "argv": sys.argv, "start_utc": utc(),
             "python": sys.version, "platform": platform.platform(),
             "frozen_sha256": {f: sha(os.path.join(ROOT, f)) for f in FROZEN},
             "harness_dir": os.path.relpath(HERE, ROOT),
             "harness_sha256": {f: sha(os.path.join(HERE, f)) for f in HARNESS}}
    with open(os.path.join(a.out, "identity.json"), "w") as fh:
        json.dump(ident, fh, indent=2)
    r.log(f"identity recorded; interpretation={a.interpretation}")
    status = {"start_utc": ident["start_utc"]}
    try:
        r.main()
        status.update(exit_status=0)
    except BaseException as e:
        status.update(exit_status=1, error=f"{type(e).__name__}: {e}", traceback=traceback.format_exc())
        r.log("FAILED:", status["error"])
    status["end_utc"] = utc()
    with open(os.path.join(a.out, "status.json"), "w") as fh:
        json.dump(status, fh, indent=2)
    r.log(f"exit status {status['exit_status']}")
    sys.exit(status["exit_status"])


if __name__ == "__main__":
    main()
