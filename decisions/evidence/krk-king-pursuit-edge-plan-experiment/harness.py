"""Solve a rule set over all KRK starts: like the repo checker, but it reports stuck and cycling states instead of raising."""
import sys, time, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "checks"))
import chess
import krk_king_pursuit_all_starts as k

def all_starts():
    out = []
    for a in chess.SQUARES:
        for b in chess.SQUARES:
            for c in chess.SQUARES:
                if len({a, b, c}) == 3 and chess.square_distance(a, c) > 1 and k.position(a, b, c).is_valid():
                    out.append((a, b, c, None))
    return out

def solve(rule_moves, starts=None):
    starts = starts or all_starts()
    todo, seen, used = list(starts), set(starts), collections.Counter()
    before, waiting, level = collections.defaultdict(list), {}, []
    stuck, unsafe, rules = [], [], {}
    while todo:
        s = todo.pop()
        lab, perm = rule_moves(*s)
        used[lab] += 1; rules[s] = (lab, perm)
        if not perm:
            stuck.append(s); waiting[s] = 1; continue
        av, children = k.moves(*s[:3]), set()
        bad = False
        for kk, r, p in perm:
            rep = av[kk, r]
            if rep is None:
                bad = True; continue
            children |= {(kk, r, x, p) for x in rep}
        if bad:
            unsafe.append(s); waiting[s] = 1; continue
        waiting[s] = len(children)
        for c in children:
            before[c].append(s)
            if c not in seen:
                seen.add(c); todo.append(c)
        if not children:
            level.append(s)
    length, n = {}, 0
    while level:
        n += 1; nxt = []
        for s in level: length[s] = n
        for s in level:
            for e in before[s]:
                waiting[e] -= 1
                if waiting[e] == 0: nxt.append(e)
        level = nxt
    return dict(starts=starts, length=length, used=used, stuck=stuck, unsafe=unsafe, rules=rules, seen=seen)

def report(name, R):
    L = [R["length"][s] for s in R["starts"] if s in R["length"]]
    print(f"{name}: {len(L):,} of {len(R['starts']):,} starts mate; longest {max(L) if L else None}, "
          f"mean {sum(L)/max(1,len(L)):.4f}; stuck {len(R['stuck'])}, unsafe {len(R['unsafe'])}, "
          f"states {len(R['seen']):,}, unsolved states {len(R['seen']) - len(R['length']):,}")
    for r, c in sorted(R["used"].items()): print("   ", r, c)
    for s in R["stuck"][:5]: print("  stuck", k.position(*s[:3]).fen(), s[3])

def fen(s): return k.position(*s[:3]).fen()
