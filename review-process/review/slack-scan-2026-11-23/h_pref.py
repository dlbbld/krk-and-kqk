import sys, collections
from pref import *
g = G(sys.argv[1])
# per-move labels
ml = collections.defaultdict(dict)
for line in open(sys.argv[1]):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'edge': ml[f[1]][f[3]] = f[6].split()[0]
print('KRK half-board, adopted: mean %.4f longest %d' % g.base)
cheb = lambda a, b: max(abs(F(a)-F(b)), abs(R(a)-R(b)))
def dest(m): return sq(m[2:])
def rank_depth(r, b): return (8 - R(r)) if R(b) > R(r) else (R(r) + 1)
def file_depth(r, b): return (8 - F(r)) if F(b) > F(r) else (F(r) + 1)
def has_rank(k, r, b): return (R(k)-R(r))*(R(b)-R(r)) < 0
def has_file(k, r, b): return (F(k)-F(r))*(F(b)-F(r)) < 0
def mk(*keys):
    def p(k, r, b, moves):
        for key in keys: moves = keep_min(moves, lambda m: key(k, r, b, m))
        return moves
    return p
def depth_after(k, r, b, m):
    t = dest(m); d = []
    if has_rank(k, t, b): d.append(rank_depth(t, b))
    if has_file(k, t, b): d.append(file_depth(t, b))
    return min(d) if d else 99
def is_rank(k, r, b, m): return 0 if has_rank(k, dest(m), b) and not has_file(k, dest(m), b) else (1 if has_rank(k, dest(m), b) else 2)
far_b = lambda k, r, b, m: -cheb(dest(m), b)
near_k = lambda k, r, b, m: cheb(dest(m), k)
both = lambda k, r, b, m: 0 if (has_rank(k, dest(m), b) and has_file(k, dest(m), b)) else 1
kdist_line = lambda k, r, b, m: (abs(R(k)-R(dest(m))) if has_rank(k, dest(m), b) else abs(F(k)-F(dest(m))))
print('rule 1.1, half cage now')
g.report('1.1 best pick', {'1.1': 'best'})
for name, keys in [('smaller depth of the two', [depth_after]), ('farthest from Black', [far_b]), ('nearest to our king', [near_k]),
                   ('smaller depth, then farthest from Black', [depth_after, far_b]), ('smaller depth, then nearest our king', [depth_after, near_k]),
                   ('a square that makes both cages', [both]), ('both cages, then smaller depth', [both, depth_after]),
                   ('our king nearest the rook line', [kdist_line]), ('smaller depth, then king nearest the line', [depth_after, kdist_line]),
                   ('king nearest the line, then smaller depth', [kdist_line, depth_after])]:
    g.report('1.1 ' + name, {'1.1': mk(*keys)})
# direction choice at the start of phase two
choice_labels = [l for l in set(g.labels.values()) if l.startswith('CHOICE')]
def direction(pick):
    def p(n_moves_labels):
        return None
    return p
class Dir:
    def __init__(self, f): self.f = f
def run_dir(name, f):
    # f(k, r, b) -> 'R' or 'F' or None (no preference)
    prefs = {}
    def make(label):
        def p(k, r, b, moves):
            want = f(k, r, b)
            if want is None: return moves
            # find the node's move labels by any node with these moves: labels differ per move
            return [m for m in moves if cur[0][m][2] == want] or moves
        return p
    V = {}
    for n in g.order:
        es = g.edges[n]; moves = list(es)
        if g.labels[n].startswith('CHOICE'):
            k, r, b = g.nodes[n][2]; want = f(k, r, b)
            if want: moves = [m for m in moves if ml[n][m][2] == want] or moves
        V[n] = max(1 + max((0 if t == '-' else V[t]) for t in es[m]) for m in moves)
    vals = [V[n] for n in g.roots]; m = sum(vals)/len(vals)
    print(f'  direction: {name:51} mean {m:8.4f} (saves {g.base[0]-m:7.4f})  longest {max(vals)}')
print('direction when both half cages exist')
g.report('best direction', {l: 'best' for l in choice_labels})
run_dir('always rank play', lambda k, r, b: 'R')
run_dir('always file play', lambda k, r, b: 'F')
run_dir('smaller depth (rank if equal)', lambda k, r, b: 'R' if rank_depth(r, b) <= file_depth(r, b) else 'F')
run_dir('smaller depth (no preference if equal)', lambda k, r, b: None if rank_depth(r, b) == file_depth(r, b) else ('R' if rank_depth(r, b) < file_depth(r, b) else 'F'))
run_dir('larger depth', lambda k, r, b: None if rank_depth(r, b) == file_depth(r, b) else ('F' if rank_depth(r, b) < file_depth(r, b) else 'R'))
run_dir('our king nearer the rook line', lambda k, r, b: None if abs(R(k)-R(r)) == abs(F(k)-F(r)) else ('R' if abs(R(k)-R(r)) < abs(F(k)-F(r)) else 'F'))
run_dir('Black nearer its edge', lambda k, r, b: (lambda dr, df: None if dr == df else ('R' if dr < df else 'F'))((7-R(b)) if R(b) > R(r) else R(b), (7-F(b)) if F(b) > F(r) else F(b)))
run_dir('Black next to the rook line', lambda k, r, b: (lambda a, c: None if a == c else ('R' if a < c else 'F'))(abs(R(b)-R(r)), abs(F(b)-F(r))))
print('rule 1.2')
g.report('1.2 best pick', {'1.2': 'best'})
g.report('1.2 a corner', {'1.2': mk(lambda k, r, b, m: 0 if dest(m) in (0, 7, 56, 63) else 1)})
g.report('1.2 farthest from Black', {'1.2': mk(far_b)})
g.report('1.2 nearest our king', {'1.2': mk(near_k)})
g.report('all free choices best', {l: 'best' for l in choice_labels + ['1.1', '1.2', '1.3', '1.4']})
print('combined')
P11 = mk(depth_after)
def run_both(name, f, p11):
    V = {}
    for n in g.order:
        es = g.edges[n]; moves = list(es)
        k, r, b = g.nodes[n][2]
        if g.labels[n].startswith('CHOICE'):
            want = f(k, r, b)
            if want: moves = [m for m in moves if ml[n][m][2] == want] or moves
        elif g.labels[n] == '1.1' and len(moves) > 1 and p11: moves = p11(k, r, b, moves)
        V[n] = max(1 + max((0 if t == '-' else V[t]) for t in es[m]) for m in moves)
    vals = [V[n] for n in g.roots]; m = sum(vals)/len(vals)
    base = [g.nodes[n][1] for n in g.roots]
    print(f'  {name:62} mean {m:8.4f} (saves {g.base[0]-m:7.4f})  longest {max(vals)}  starts shorter {sum(a<b for a,b in zip(vals,base))}')
sd = lambda k, r, b: None if rank_depth(r, b) == file_depth(r, b) else ('R' if rank_depth(r, b) < file_depth(r, b) else 'F')
run_both('1.1 smaller depth', lambda k, r, b: None, P11)
run_both('direction: smaller depth', sd, None)
run_both('1.1 smaller depth + direction smaller depth', sd, P11)
