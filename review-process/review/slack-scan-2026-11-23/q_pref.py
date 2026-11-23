import sys
from pref import *
g = G(sys.argv[1])
print('KRK quarter-board, adopted: mean %.4f longest %d' % g.base)
cheb = lambda a, b: max(abs(F(a)-F(b)), abs(R(a)-R(b)))
man = lambda a, b: abs(F(a)-F(b)) + abs(R(a)-R(b))
def dest(m): return sq(m[2:])
def cage(r, b):
    cf = 0 if F(b) < F(r) else 7; cr = 0 if R(b) < R(r) else 7
    return cf, cr, abs(F(r)-cf)+1, abs(R(r)-cr)+1
def mk(*keys):
    def p(k, r, b, moves):
        for key in keys: moves = keep_min(moves, lambda m: key(k, r, b, m))
        return moves
    return p
neg = lambda f: (lambda *a: -f(*a))
# rook-move features (destination t)
size = lambda k, r, b, m: (lambda c: c[2]*c[3])(cage(dest(m), b))
narrow = lambda k, r, b, m: (lambda c: min(c[2], c[3]))(cage(dest(m), b))
near_k = lambda k, r, b, m: cheb(dest(m), k)
near_k_man = lambda k, r, b, m: man(dest(m), k)
far_b = lambda k, r, b, m: -cheb(dest(m), b)
near_b = lambda k, r, b, m: cheb(dest(m), b)
def between(k, r, b, m):   # rook's rank or file strictly between the kings
    t = dest(m)
    return 0 if (min(F(k), F(b)) < F(t) < max(F(k), F(b)) or min(R(k), R(b)) < R(t) < max(R(k), R(b))) else 1
def own_line(k, r, b, m): t = dest(m); return 0 if (F(t) == F(k) or R(t) == R(k)) else 1
def adj_line(k, r, b, m): return 1 - own_line(k, r, b, m)
def short(k, r, b, m): return cheb(sq(m[:2]), dest(m))
def cuts(k, r, b, m):      # after the move Black is off the rook's lines and the rook separates the kings on a line
    t = dest(m)
    return 0 if ((F(k)-F(t))*(F(b)-F(t)) < 0 or (R(k)-R(t))*(R(b)-R(t)) < 0) else 1
def kingside(k, r, b, m):  # both lines of the rook have our king on the far side from Black, i.e. king outside the rectangle
    t = dest(m); cf, cr, w, h = cage(t, b)
    inside = (min(F(t), cf) <= F(k) <= max(F(t), cf)) and (min(R(t), cr) <= R(k) <= max(R(t), cr))
    onl = F(b) == F(t) or R(b) == R(t)
    return 0 if (not inside and not onl) else 1
def cage_area_any(k, r, b, m):
    t = dest(m)
    if F(b) == F(t) or R(b) == R(t): return 99
    c = cage(t, b); return c[2]*c[3]
print('rule 1.4, prepare the connection')
g.report('1.4 best pick', {'1.4': 'best'})
for name, keys in [('nearest to our king', [near_k]), ('nearest to our king (files+ranks)', [near_k_man]), ('farthest from Black', [far_b]), ('nearest to Black', [near_b]),
                   ('a line between the kings', [between]), ('between the kings, then nearest our king', [between, near_k]),
                   ('rook separates the kings', [cuts]), ('separates, then nearest our king', [cuts, near_k]),
                   ('our king already outside the rectangle', [kingside]), ('king outside, then smallest rectangle', [kingside, cage_area_any]),
                   ('king outside, then nearest our king', [kingside, near_k]), ('smallest rectangle', [cage_area_any]),
                   ("our king's own rank or file", [own_line]), ('a neighbouring rank or file', [adj_line]), ('shortest rook move', [short]),
                   ('king outside, smallest rectangle, nearest king', [kingside, cage_area_any, near_k])]:
    g.report('1.4 ' + name, {'1.4': mk(*keys)})
print('rule 1.3, connect')
g.report('1.3 best pick', {'1.3': 'best'})
for name, keys in [('farthest from Black', [far_b]), ('nearest to Black', [near_b]), ('separates the kings', [cuts]), ('a line between the kings', [between]),
                   ('diagonal to our king', [lambda k, r, b, m: 0 if man(dest(m), k) == 2 else 1]), ('beside our king (not diagonal)', [lambda k, r, b, m: 0 if man(dest(m), k) == 1 else 1]),
                   ('smallest rectangle', [cage_area_any]), ('shortest rook move', [short])]:
    g.report('1.3 ' + name, {'1.3': mk(*keys)})
print('rule 1.2 and 2.2, build')
g.report('1.2 best pick', {'1.2': 'best'})
for name, keys in [('smallest cage', [size]), ('narrowest cage', [narrow]), ('narrowest, then smallest', [narrow, size]), ('largest cage', [neg(size)])]:
    g.report('1.2 ' + name, {'1.2': mk(*keys)})
    g.report('1.2 and 2.2 ' + name, {'1.2': mk(*keys), '2.2': mk(*keys)})
print('rule 2.3, step off the shared line')
g.report('2.3 best pick', {'2.3': 'best'})
for name, keys in [('towards Black', [near_b]), ('away from Black', [far_b]), ('towards the board centre', [lambda k, r, b, m: abs(2*F(dest(m))-7)+abs(2*R(dest(m))-7)])]:
    g.report('2.3 ' + name, {'2.3': mk(*keys)})
print('rule 3.4, approach (king move)')
g.report('3.4 best pick', {'3.4': 'best'})
for name, keys in [('nearer to Black', [near_b]), ('farther from Black', [far_b]), ("onto the rook's file", [lambda k, r, b, m: 0 if F(dest(m)) == F(r) else 1]),
                   ("onto the rook's rank", [lambda k, r, b, m: 0 if R(dest(m)) == R(r) else 1]),
                   ('on the short side of the cage', [lambda k, r, b, m: (lambda c: 0 if ((F(dest(m)) == F(r)) == (c[3] <= c[2])) else 1)(cage(r, b))]),
                   ('on the long side of the cage', [lambda k, r, b, m: (lambda c: 0 if ((F(dest(m)) == F(r)) == (c[3] > c[2])) else 1)(cage(r, b))])]:
    g.report('3.4 ' + name, {'3.4': mk(*keys)})
g.report('all free choices best', {r: 'best' for r in ['1.2', '1.3', '1.4', '2.2', '2.3', '3.4']})
