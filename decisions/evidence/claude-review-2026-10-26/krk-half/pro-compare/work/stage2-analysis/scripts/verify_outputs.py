#!/usr/bin/env python3
"""verify_outputs.py - stage-two supplementary check of the RETAINED full-v4 outputs.

Reads /work/full-v4 (read-only) and does not rerun the harness. It:
  1. counts the legal starts a third way (rays from the black king; not used by the harness),
     and compares that set with the FENs listed in starts.csv.gz;
  2. recomputes success count, max L, mean L, the L distribution and the deepest non-mate ply
     from starts.csv.gz, and compares them with summary.json;
  3. replays the retained longest line on python-chess and, at every White move, asks the
     unchanged frozen selector (krk_method.candidates) for its candidates: the played move
     must be among them with the stated rule, and the method memory is carried along.

Run:  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/mechanics python3 stage2-analysis/scripts/verify_outputs.py
"""
import collections
import gzip
import hashlib
import json
import re
import sys

import chess

sys.path.insert(0, "/work")
import krk_method as km  # noqa: E402  (frozen stage-one selector, unchanged)

OUT = "/work/full-v4"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


print("krk_method.py sha256", sha("/work/krk_method.py"))
print("full-v4 summary.json sha256", sha(OUT + "/summary.json"))
S = json.load(open(OUT + "/summary.json"))

# ---------------------------------------------------------------- 1. third start count
def ray_count():
    starts = set()
    total = 0
    for wk in range(64):
        for bk in range(64):
            if wk == bk or chess.square_distance(wk, bk) <= 1:
                continue
            checking = set()
            bf, br = bk % 8, bk // 8
            for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                f, r = bf + df, br + dr
                while 0 <= f < 8 and 0 <= r < 8:
                    s = r * 8 + f
                    if s == wk:
                        break
                    checking.add(s)
                    f += df
                    r += dr
            for wr in range(64):
                if wr in (wk, bk) or wr in checking:
                    continue
                total += 1
                b = chess.Board.empty()
                b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
                b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
                b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
                starts.add(b.fen())
    return total, starts


n_ray, ray_set = ray_count()
rows = []
with gzip.open(OUT + "/starts.csv.gz", "rt") as f:
    header = f.readline().strip()
    for line in f:
        fen, ok, L, deep, cats = line.rstrip("\n").split(",")
        rows.append((fen, int(ok), int(L) if L else None, deep, cats))
csv_set = {r[0] for r in rows}
print("\n## 1. start domain")
print("ray-based count (third method):", n_ray)
print("harness geometric / python-chess counts:", S["meta"]["start_count_geometric"], S["meta"]["start_count_python_chess"])
print("starts.csv.gz rows:", len(rows), "distinct FENs:", len(csv_set))
print("ray-based set == starts.csv set:", ray_set == csv_set)

# ---------------------------------------------------------------- 2. recompute figures
print("\n## 2. figures recomputed from starts.csv.gz")
nsucc = sum(r[1] for r in rows)
Ls = [r[2] for r in rows if r[1]]
deep = [int(r[3]) for r in rows if r[3] != "inf"]
ninf = sum(1 for r in rows if r[3] == "inf")
noncat = sum(1 for r in rows if r[4])
print("header:", header)
print("success rows:", nsucc, "of", len(rows), "| rows with any category:", noncat)
print("max L:", max(Ls), "| sum L:", sum(Ls), "| mean L:", sum(Ls) / len(Ls))
print("deepest non-mate ply: max", max(deep), "| rows with inf:", ninf)
print("summary.json starts:", json.dumps(S["starts"]))
print("agree with summary.json:",
      nsucc == S["starts"]["succeed_under_every_choice_and_reply"] and max(Ls) == S["starts"]["max_L_all_starts"]
      and sum(Ls) == S["starts"]["success_cohort"]["sum_L"])
hist = collections.Counter(Ls)
print("L distribution (L: starts):", " ".join(f"{k}:{hist[k]}" for k in sorted(hist)))
dh = collections.Counter(deep)
print("deepest non-mate ply distribution, top values:", " ".join(f"{k}:{dh[k]}" for k in sorted(dh)[-6:]))
Lmax = max(Ls)
print(f"starts with L = {Lmax}:", [r[0] for r in rows if r[1] and r[2] == Lmax])
print("starts with L >= 45:", sum(1 for x in Ls if x >= 45))

# ---------------------------------------------------------------- 3. replay longest line
print("\n## 3. replay of the retained longest line with the frozen selector")
pgn = open(OUT + "/longest.pgn").read()
start = re.search(r'\[FEN "([^"]+)"\]', pgn).group(1)
body = pgn.split("\n\n", 1)[1]
toks = re.findall(r"(\d+\.)\s+(\S+)\s+\{([^;]+);\s*([^}]*)\}|(\S+)", body)
board = chess.Board(start)
mem = km.Memory()
problems = []
wmoves = 0
for num, wsan, rule, membefore, bsan in toks:
    if wsan:
        wmoves += 1
        if str(mem) != membefore.strip():
            problems.append(f"move {wmoves}: memory {mem} != annotated {membefore.strip()}")
        cands = km.candidates(board, mem)
        mv = board.parse_san(wsan)
        hit = [c for c in cands if c.move == mv]
        if not hit or hit[0].rule != rule.strip():
            problems.append(f"move {wmoves}: {wsan} [{rule}] not a candidate; candidates {[(c.move.uci(), c.rule) for c in cands]}")
            break
        by_rule = collections.Counter(c.rule for c in cands)
        if any(n > 1 for r_, n in by_rule.items() if r_.startswith(("FR", "FF", "Z"))):
            problems.append(f"move {wmoves}: starred rule with several moves {by_rule}")
        c = hit[0]
        board.push(mv)
        if board.is_checkmate():
            print(f"White move {wmoves} {wsan} [{c.rule}] is checkmate; terminal authorised by the rule text: {c.terminal_authorized}")
        mem = c.memory_after
    elif bsan and not re.match(r"\d+\.$", bsan):
        board.push(board.parse_san(bsan))
print("start:", start)
print("White moves replayed:", wmoves, "| final FEN:", board.fen(), "| checkmate:", board.is_checkmate(),
      "| halfmove clock:", board.halfmove_clock)
# occurrences of each position (board, side to move) along the actual history, start and final included
hist_b = board.copy()
keys = [hist_b._transposition_key()]
while hist_b.move_stack:
    hist_b.pop()
    keys.append(hist_b._transposition_key())
print("positions along the line:", len(keys), "| max occurrences of any position:", max(collections.Counter(keys).values()),
      "| python-chess is_repetition(2) at the end:", board.is_repetition(2))
print("problems:", problems if problems else "none")
