#!/usr/bin/env python3
"""independent_check.py - stage-two SUPPLEMENTARY full-domain re-check (separate identity).

It is not the harness, and it does not replace the coordinator's full-v4 run. It shares only the
unchanged frozen selector (krk_method.candidates) and python-chess with that run. Everything else
is written separately with different algorithms:
  * starts: ray-based enumeration (not the harness's geometric or is_valid() counters);
  * state graph: own builder, state = (WK, WR, BK, side to move) x method Memory;
  * cycles: iterative three-colour DFS (the harness uses Tarjan SCC);
  * repetition on actual board history, both sides to move, across distinct memory states:
    for every board held by >= 2 states, every ordered pair (u, w) is tested by a forward DFS
    from u pruned only by "longest remaining path in plies" (a node x can reach w != x only if
    hgt(x) > hgt(w)); the harness uses topological order, interval labels and memory order;
  * per-start figures by memoised DP; per-start rows written for a row-by-row comparison
    with full-v4/starts.csv.gz.
It also counts how often the unresolved first-reading points (reading.md F1-F18) are actually
reached under the frozen reading. Those counts show where another reading could matter. They are
not results for another reading. The one exception is an edge filter for the F8 alternative
(B1 "smallest" taken over both kinds together), whose candidate sets are exact subsets of the
frozen B1 sets. That filter is labelled as a separate reanalysis.

Run:  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/mechanics python3 stage2-analysis/scripts/independent_check.py
"""
import collections
import gzip
import hashlib
import json
import re
import sys
import time

import chess

sys.path.insert(0, "/work")
import krk_method as km  # noqa: E402  frozen selector, unchanged

OUTDIR = "/work/stage2-analysis/results"
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


log("script sha256", sha(__file__))
log("krk_method.py sha256", sha("/work/krk_method.py"))
log("python-chess", chess.__version__, chess.__file__, sha(chess.__file__))

# ---------------------------------------------------------------- board codes
def pack(wk, wr, bk, white):
    return (wk << 13) | (wr << 7) | (bk << 1) | (1 if white else 0)


def unpack(c):
    return (c >> 13) & 63, (c >> 7) & 63, (c >> 1) & 63, c & 1


def board_of(c):
    wk, wr, bk, w = unpack(c)
    b = chess.Board.empty()
    b.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    b.set_piece_at(wr, chess.Piece(chess.ROOK, chess.WHITE))
    b.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    b.turn = chess.WHITE if w else chess.BLACK
    return b


def code_of(b):
    return pack(b.king(chess.WHITE), next(iter(b.pieces(chess.ROOK, chess.WHITE))), b.king(chess.BLACK),
                b.turn == chess.WHITE)


# ---------------------------------------------------------------- starts (ray-based)
starts = []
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
            if wr not in (wk, bk) and wr not in checking:
                starts.append(pack(wk, wr, bk, True))
log("starts (ray-based):", len(starts))

# ---------------------------------------------------------------- graph
MATE, MATE_RED, STALE, CAPT, ILLEG = -1, -2, -3, -4, -5
key2id, S_code, S_mem = {}, [], []
mems, mem2i = [], {}
E = []            # per state: list of (child, rule, note, starred, auth)
FLAGS = []        # per state: set of local finding labels
census = collections.Counter()
census_states = collections.defaultdict(list)


def mi(m):
    i = mem2i.get(m)
    if i is None:
        i = mem2i[m] = len(mems)
        mems.append(m)
    return i


def sid(code, m):
    k = (code, m)
    v = key2id.get(k)
    if v is None:
        v = key2id[k] = len(S_code)
        S_code.append(code)
        S_mem.append(m)
        E.append(None)
        FLAGS.append(set())
    return v


def note_census(v, b, mem, cands):
    """Counts of reached situations relevant to unresolved first-reading points (frozen reading)."""
    wk, wr, bk = km.pieces(b)
    rules = [c.rule for c in cands]
    if mem.phase == "one" and mem.next_rule == "B1" and km.half_cage_exists(b):
        census_states["F1 B1 reached via 'continue with B1' while a half cage already exists"].append(v)
    if "B1" in rules:
        kinds = collections.defaultdict(set)
        for c in cands:
            for part in c.note.split("; "):
                m = re.match(r"smallest (rank|file) cage, depth (\d+)", part)
                kinds[m.group(1)].add(int(m.group(2)))
            if "rank" in c.note and "file" in c.note:
                census_states["F9 B1 candidate counted as both a rank and a file cage"].append(v)
        if len(kinds) == 2:
            census_states["F8 B1 with both kinds available"].append(v)
            if min(kinds["rank"]) != min(kinds["file"]):
                census_states["F8 B1 both kinds, per-kind minima differ (overall-minimum reading would drop moves)"].append(v)
        if mem.phase == "start":
            census_states["B1 at the start (no phase-zero, no cage)"].append(v)
    for r in ("B2", "B3", "B4"):
        if r in rules:
            census_states[f"{r} supplies the move"].append(v)
            if r == "B4":
                census_states["B4 reached with the rook in a corner (F3/F4 path)"].append(v) if wr in km.CORNERS else \
                    census_states["B4 reached with the rook NOT in a corner"].append(v)
    dirs = {c.memory_after.direction for c in cands if c.memory_after.phase == "two" and mem.phase != "two"}
    if len(dirs) == 2:
        census_states["F11 phase-two entry with both directions offered"].append(v)
        if mem.phase == "one":
            census_states["F10 phase-two entry after B1 with both directions offered"].append(v)
    for c in cands:
        if c.rule in ("FR6", "FF6") and "inward" in c.note:
            census_states["F7 FR6/FF6 'already on that file: one square inward'"].append(v)
            break
    # F5 indicator: a square rejected only because it is next to the black king is guarded by our king
    adj_guarded = lambda t: km.bk_attacks(t, bk) and km.wk_guards(t, wk)
    if mem.phase == "two" or any(c.rule[:2] in ("FR", "FF") for c in cands):
        for c in cands:
            if c.rule[:2] not in ("FR", "FF"):
                continue
            d = "rank" if c.rule.startswith("FR") else "file"
            d0 = km.cage_depth(wr, bk, wk, d)
            frozen_min = min((km.cage_depth(m.to_square, bk, wk, d) for m in km.rook_moves(b, wr)
                              if km.cage_depth(m.to_square, bk, wk, d) is not None
                              and km.cage_depth(m.to_square, bk, wk, d) < d0 and not km.bk_attacks(m.to_square, bk)),
                             default=None)
            alt = [km.cage_depth(m.to_square, bk, wk, d) for m in km.rook_moves(b, wr)
                   if km.cage_depth(m.to_square, bk, wk, d) is not None and km.cage_depth(m.to_square, bk, wk, d) < d0
                   and adj_guarded(m.to_square)]
            if alt and (frozen_min is None or min(alt) < frozen_min):
                census_states["F5 indicator: FR1/FF1 would differ if a king-guarded square were not 'attacked'"].append(v)
                break
    if any(r in ("B2", "B3", "B4") for r in rules):
        empties = km.empty_edge_lines(bk, wk)
        for m in km.rook_moves(b, wr):
            t = m.to_square
            if adj_guarded(t) and ((km.edge_lines_of(t) & empties) or t in km.CORNERS):
                census_states["F5 indicator: a B2/B3/B4 destination rejected as attacked is guarded by our king"].append(v)
                break
    if mem.phase == "two" and any(c.rule in ("FR5", "FF5") for c in cands):
        census["FR5/FF5 king-approach moves (state count)"] += 1


def expand(v):
    code, m = S_code[v], mems[S_mem[v]]
    b = board_of(code)
    out = []
    if code & 1:
        try:
            cands = km.candidates(b, m)
        except km.InstructionGap as g:
            FLAGS[v].add(f"GAP:{g.rule}")
            if g.rule.startswith(("FR", "FF", "Z")):
                FLAGS[v].add(f"STAR0:{g.rule}")
            E[v] = out
            return
        except Exception as e:  # recorded, never replaced
            FLAGS[v].add(f"ERROR:{type(e).__name__}")
            E[v] = out
            return
        if not cands:
            FLAGS[v].add("EMPTY")
        per = collections.Counter(c.rule for c in cands)
        for c in cands:
            if c.starred and per[c.rule] > 1:
                FLAGS[v].add(f"STARN:{c.rule}")
        note_census(v, b, m, cands)
        for c in cands:
            if c.move not in b.legal_moves:
                FLAGS[v].add(f"ILLEGAL:{c.rule}")
                out.append((ILLEG, c.rule, c.note, c.starred, c.terminal_authorized))
                continue
            b.push(c.move)
            if b.is_checkmate():
                ch = MATE if c.terminal_authorized else MATE_RED
                if not c.terminal_authorized:
                    FLAGS[v].add(f"RED:{c.rule} mate")
            elif b.is_stalemate():
                ch = STALE
                FLAGS[v].add(f"STALEMATE:{c.rule}")
                FLAGS[v].add(f"AUTH_NOT_MATE:{c.rule}" if c.terminal_authorized else f"RED:{c.rule} stalemate")
            else:
                if c.terminal_authorized:
                    FLAGS[v].add(f"AUTH_NOT_MATE:{c.rule}")
                ch = sid(code_of(b), mi(c.memory_after))
            b.pop()
            out.append((ch, c.rule, c.note, c.starred, c.terminal_authorized))
    else:
        nrep = 0
        for mv in b.legal_moves:
            if b.is_capture(mv):
                FLAGS[v].add("ROOKLOSS")
                out.append((CAPT, None, "", False, False))
                continue
            b.push(mv)
            out.append((sid(code_of(b), S_mem[v]), None, "", False, False))
            b.pop()
            nrep += 1
        if m.phase == "zero":
            census[f"phase-zero Black-to-move states with {nrep} legal replies"] += 1
    E[v] = out


m0 = mi(km.Memory())
roots = [sid(c, m0) for c in starts]
v = 0
while v < len(S_code):
    expand(v)
    v += 1
    if v % 100000 == 0:
        log(f"expanded {v:,} / discovered {len(S_code):,}")
N = len(S_code)
NE = sum(len(x) for x in E)
log(f"graph: states {N:,} (white {sum(c & 1 for c in S_code):,}) edges {NE:,} memory values {len(mems)}")

# ---------------------------------------------------------------- three-colour DFS: cycles + post-order
color = bytearray(N)        # 0 white, 1 grey, 2 black
post = []
back_edges = 0
for r in range(N):
    if color[r]:
        continue
    stack = [(r, 0)]
    color[r] = 1
    while stack:
        x, i = stack[-1]
        ed = E[x]
        if i < len(ed):
            stack[-1] = (x, i + 1)
            y = ed[i][0]
            if y < 0:
                continue
            if color[y] == 1:
                back_edges += 1
            elif color[y] == 0:
                color[y] = 1
                stack.append((y, 0))
        else:
            color[x] = 2
            post.append(x)
            stack.pop()
log("back edges (state cycles):", back_edges)
if back_edges:
    log("STATE CYCLE PRESENT: DP figures below are not valid; stopping")
    sys.exit(5)

# ---------------------------------------------------------------- DP (post-order = children first)
NEG = -1
hgt = [0] * N       # longest path in plies to the end of the game (any terminal edge counts 1)
ext = [0] * N       # deepest reachable non-mate position, in plies from this state
L = [NEG] * N       # longest mating line in White moves (frozen reading)
La = [NEG] * N      # same, F8-alternative edge filter
reach_flags = [None] * N
flag_ids = {}


def fid(s):
    if s not in flag_ids:
        flag_ids[s] = len(flag_ids)
    return 1 << flag_ids[s]


excluded_F8 = set()
for x in census_states["F8 B1 both kinds, per-kind minima differ (overall-minimum reading would drop moves)"]:
    depths = []
    for (ch, rule, note, st, au) in E[x]:
        ds = [int(d) for d in re.findall(r"depth (\d+)", note)]
        depths.append(min(ds))
    gmin = min(depths)
    for k, dd in enumerate(depths):
        if dd > gmin:
            excluded_F8.add((x, k))
log("F8-alternative filter: B1 edges excluded", len(excluded_F8))

for x in post:
    white = S_code[x] & 1
    fl = 0
    for s in FLAGS[x]:
        fl |= fid(s)
    h = e_ = 0
    l = la = NEG
    for k, (ch, rule, note, st, au) in enumerate(E[x]):
        keep_a = (x, k) not in excluded_F8
        if ch >= 0:
            fl |= reach_flags[ch]
            h = max(h, hgt[ch] + 1)
            e_ = max(e_, ext[ch] + 1)
            if L[ch] >= 0:
                l = max(l, L[ch] + (1 if white else 0))
            if keep_a and La[ch] >= 0:
                la = max(la, La[ch] + (1 if white else 0))
        else:
            h = max(h, 1)
            if ch == STALE:
                e_ = max(e_, 1)
            if ch in (MATE, MATE_RED):
                l = max(l, 1)
                if keep_a:
                    la = max(la, 1)
    hgt[x], ext[x], L[x], La[x], reach_flags[x] = h, e_, l, la, fl
log("DP done")

# ---------------------------------------------------------------- repetition, both sides to move
groups = collections.defaultdict(list)
for x in range(N):
    groups[S_code[x]].append(x)
multi = [g for g in groups.values() if len(g) > 1]
log(f"boards held by >= 2 states: {len(multi):,} (white-to-move {sum(1 for g in multi if S_code[g[0]] & 1):,})")
rep_pairs = []
queries = visited_total = 0
for gi, g in enumerate(multi):
    g = sorted(g, key=lambda x: -hgt[x])
    for i, u in enumerate(g):
        for w in g[i + 1:]:
            if hgt[u] <= hgt[w]:
                continue
            queries += 1
            target_h = hgt[w]
            seen = {u}
            st = [u]
            found = False
            while st and not found:
                x = st.pop()
                for (ch, *_r) in E[x]:
                    if ch == w:
                        found = True
                        break
                    if ch < 0 or ch in seen or hgt[ch] <= target_h:
                        continue
                    seen.add(ch)
                    st.append(ch)
            visited_total += len(seen)
            if found:
                rep_pairs.append((u, w))
    if gi % 20000 == 0:
        log(f"repetition: {gi:,}/{len(multi):,} boards, queries {queries:,}, visited {visited_total:,}, found {len(rep_pairs)}")
log(f"repetition done: pair queries {queries:,} (pairs with equal height need no search), nodes visited {visited_total:,}, "
    f"second-occurrence pairs found {len(rep_pairs)}")
rep_nodes = {u for u, _ in rep_pairs}
third = [(u, w) for u, w in rep_pairs if w in rep_nodes]

# ---------------------------------------------------------------- per start
inv = {b: s for s, b in flag_ids.items()}
FAIL = ("GAP", "EMPTY", "ERROR", "ILLEGAL", "STALEMATE", "ROOKLOSS")
rep_reach = [False] * N
for x in post:
    r_ = x in rep_nodes
    if not r_:
        for (ch, *_r) in E[x]:
            if ch >= 0 and rep_reach[ch]:
                r_ = True
                break
    rep_reach[x] = r_
rows = []
cat_starts = collections.Counter()
for c, r in zip(starts, roots):
    names = sorted(s for s, bit in flag_ids.items() if reach_flags[r] & bit)
    cats = {n.split(":")[0] for n in names}
    if rep_reach[r]:
        cats.add("REP2")
    if ext[r] >= 100:
        cats.add("FIFTY")
    for k in cats:
        cat_starts[k] += 1
    ok = not (cats & set(FAIL)) and "FIFTY" not in cats and not (third and rep_reach[r])
    rows.append((board_of(c).fen(), int(ok), L[r] if ok else "", ext[r], "|".join(names), La[r]))

succ = [row for row in rows if row[1]]
Ls = [row[2] for row in succ]
Las = [row[5] for row in succ]
os_ = __import__("os")
os_.makedirs(OUTDIR, exist_ok=True)
with gzip.open(f"{OUTDIR}/independent_starts.csv.gz", "wt") as f:
    f.write("fen,success,L,deepest_nonmate_ply,categories,L_F8_overall_minimum_filter\n")
    for row in rows:
        f.write(",".join(str(x) for x in row) + "\n")

# row-by-row comparison with the retained full-v4 per-start file
orig = {}
with gzip.open("/work/full-v4/starts.csv.gz", "rt") as f:
    f.readline()
    for line in f:
        fen, ok, l_, d_, cats = line.rstrip("\n").split(",")
        orig[fen] = (int(ok), int(l_) if l_ else "", int(d_) if d_ != "inf" else d_, cats)
mism = [row[0] for row in rows if orig.get(row[0]) != (row[1], row[2], row[3], row[4])]

summary = {
    "identity": {"script_sha256": sha(__file__), "krk_method_sha256": sha("/work/krk_method.py"),
                 "python_chess": chess.__version__, "python_chess_init_sha256": sha(chess.__file__)},
    "starts": len(starts), "states": N, "white_states": sum(c & 1 for c in S_code), "edges": NE,
    "memory_values": [str(m) for m in mems], "state_cycles_back_edges": back_edges,
    "boards_with_several_states": len(multi), "repetition_pair_queries": queries,
    "second_occurrence_pairs": len(rep_pairs), "third_occurrence_chains": len(third),
    "category_affected_starts": dict(cat_starts),
    "success": len(succ), "max_L": max(Ls) if Ls else None, "sum_L": sum(Ls), "mean_L": sum(Ls) / len(Ls) if Ls else None,
    "max_deepest_nonmate_ply": max(row[3] for row in rows),
    "rowwise_mismatches_vs_full_v4": len(mism), "rowwise_mismatch_examples": mism[:10],
    "F8_overall_minimum_filter": {"excluded_B1_edges": len(excluded_F8), "max_L": max(Las), "sum_L": sum(Las),
                                  "mean_L": sum(Las) / len(Las),
                                  "starts_with_lower_L": sum(1 for a, b2 in zip(Ls, Las) if b2 < a)},
}
# census: affected states and affected starts (starts that can reach such a state)
census_out = {}
for name, vs in sorted(census_states.items()):
    vs = set(vs)
    hit = [False] * N
    for x in post:
        h_ = x in vs
        if not h_:
            for (ch, *_r) in E[x]:
                if ch >= 0 and hit[ch]:
                    h_ = True
                    break
        hit[x] = h_
    ex = min(vs)
    census_out[name] = {"states": len(vs), "affected_starts": sum(1 for r in roots if hit[r]),
                        "example_state_fen": board_of(S_code[ex]).fen(), "example_memory": str(mems[S_mem[ex]])}
census_out.update({k: {"count": n} for k, n in sorted(census.items())})
summary["census_frozen_reading"] = census_out
rule_use = collections.Counter(rule for x in range(N) if S_code[x] & 1 for (ch, rule, *_r) in E[x])
summary["white_edges_by_rule"] = dict(sorted(rule_use.items()))
summary["max_candidates_in_one_white_state"] = max(len(E[x]) for x in range(N) if S_code[x] & 1)
json.dump(summary, open(f"{OUTDIR}/independent_summary.json", "w"), indent=1)
log(json.dumps(summary, indent=1))
log("done")
