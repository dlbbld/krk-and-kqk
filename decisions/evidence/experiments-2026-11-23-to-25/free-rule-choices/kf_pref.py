import sys
from pref import *
g = G(sys.argv[1])
print('Knight Follow, adopted: mean %.4f longest %d' % g.base)
cheb = lambda a, b: max(abs(F(a)-F(b)), abs(R(a)-R(b)))
def cage(q, b):
    cf = 0 if F(b) < F(q) else 7; cr = 0 if R(b) < R(q) else 7
    return cf, cr, abs(F(q)-cf)+1, abs(R(q)-cr)+1
def size(k, q, b, m): _, _, w, h = cage(sq(m[2:]), b); return w*h
def kdist(k, q, b, m): return 0 if {abs(F(sq(m[2:]))-F(b)), abs(R(sq(m[2:]))-R(b))} == {1, 2} else 1
def bdist(k, q, b, m): cf, cr, _, _ = cage(sq(m[2:]), b); return abs(F(b)-cf)+abs(R(b)-cr)
def kcorner(k, q, b, m): cf, cr, _, _ = cage(sq(m[2:]), b); return cheb(k, cr*8+cf)
def inner(cf, cr): return (5 if cr else 2)*8 + (5 if cf else 2)
def kinner(k, q, b, m): cf, cr, _, _ = cage(sq(m[2:]), b); return cheb(k, inner(cf, cr))
def oneline(k, q, b, m): _, _, w, h = cage(sq(m[2:]), b); return 0 if min(w, h) == 2 else 1
def shortside(k, q, b, m): _, _, w, h = cage(sq(m[2:]), b); return min(w, h)
def mk(*keys):
    def p(k, q, b, moves):
        for key in keys: moves = keep_min(moves, lambda m: key(k, q, b, m))
        return moves
    return p
print('rule 1.1, build (best possible pick: see first line)')
g.report('1.1 best pick', {'1.1': 'best'})
for name, keys in [('smallest cage', [size]), ('knight distance if possible', [kdist]), ('knight distance, then smallest', [kdist, size]),
                   ('Black nearest to the cage corner', [bdist]), ('corner nearest our king', [kcorner]),
                   ('corner nearest our king, then smallest', [kcorner, size]), ('smallest, then corner nearest our king', [size, kcorner]),
                   ('inner square (c6 type) nearest our king', [kinner]), ('inner square nearest, then smallest', [kinner, size]),
                   ('narrowest cage (shortest side)', [shortside]), ('narrowest, then smallest', [shortside, size]),
                   ('Black nearest corner, then corner nearest our king', [bdist, kcorner]),
                   ('corner nearest our king, then Black nearest corner', [kcorner, bdist])]:
    g.report('1.1 ' + name, {'1.1': mk(*keys)})
print('rule 3.4, restore')
g.report('3.4 best pick', {'3.4': 'best'})
def target(k, q, b, m):
    cf, cr, w, h = cage(sq(m[2:]), b); return 0 if (w, h) in ((2, 4), (4, 2)) else 1
for name, keys in [('smallest cage', [size]), ('one-line cage if possible', [oneline]), ('lock if possible', [target]),
                   ('lock, then one-line, then smallest', [target, oneline, size]), ('narrowest, then smallest', [shortside, size]),
                   ('largest cage', [lambda *a: -size(*a)])]:
    g.report('3.4 ' + name, {'3.4': mk(*keys)})
print('rule 3.6, king wait')
g.report('3.6 best pick', {'3.6': 'best'})
def kc(k, q, b, m): cf, cr, _, _ = cage(q, b); return cheb(sq(m[2:]), cr*8+cf)
def ki(k, q, b, m): cf, cr, _, _ = cage(q, b); return cheb(sq(m[2:]), inner(cf, cr))
def kb(k, q, b, m): return cheb(sq(m[2:]), b)
def kq(k, q, b, m): return cheb(sq(m[2:]), q)
for name, keys in [('nearest to the cage corner', [kc]), ('nearest to the inner square', [ki]), ('nearest to Black', [kb]), ('nearest to the queen', [kq]),
                   ('farthest from the queen', [lambda *a: -kq(*a)])]:
    g.report('3.6 ' + name, {'3.6': mk(*keys)})
print('rule 2.1 and 1.2/1.3')
g.report('2.1 best pick', {'2.1': 'best'})
g.report('2.1 knight distance if possible', {'2.1': mk(kdist)})
g.report('all free choices best', {r: 'best' for r in ['1.1', '1.2', '1.3', '2.1', '3.4', '3.6']})
