import sys
from pref import *
src = open('q_pref.py').read().split("print('rule 1.4")[0]
exec(src)
man_b = lambda k, r, b, m: man(dest(m), b)
P14 = mk(cage_area_any); P13 = mk(short); P12 = mk(size); P23 = mk(lambda k, r, b, m: abs(2*F(dest(m))-7)+abs(2*R(dest(m))-7))
P34 = mk(lambda k, r, b, m: (lambda c: 0 if ((F(dest(m)) == F(r)) == (c[3] <= c[2])) else 1)(cage(r, b)))
for name, keys in [('smallest rectangle, then nearest our king', [cage_area_any, near_k]), ('smallest rectangle, then shortest move', [cage_area_any, short]),
                   ('nearest to Black (files+ranks)', [man_b]), ('Black off the rook lines, then nearest Black', [lambda k,r,b,m: 0 if cage_area_any(k,r,b,m)<99 else 1, near_b]),
                   ('narrowest rectangle', [lambda k,r,b,m: 99 if cage_area_any(k,r,b,m)==99 else min(cage(dest(m),b)[2:])]),
                   ('narrowest, then smallest rectangle', [lambda k,r,b,m: 99 if cage_area_any(k,r,b,m)==99 else min(cage(dest(m),b)[2:]), cage_area_any])]:
    g.report('1.4 ' + name, {'1.4': mk(*keys)})
for name, keys in [('smallest rectangle then shortest', [cage_area_any, short]), ('shortest then smallest rectangle', [short, cage_area_any]),
                   ('nearest Black files+ranks', [man_b]), ('farthest Black files+ranks', [neg(man_b)]),
                   ('towards the board centre', [lambda k, r, b, m: abs(2*F(dest(m))-7)+abs(2*R(dest(m))-7)])]:
    g.report('1.3 ' + name, {'1.3': mk(*keys)})
g.report('1.4 smallest rectangle + 1.2/2.2 smallest cage', {'1.4': P14, '1.2': P12, '2.2': P12})
g.report('... + 1.3 shortest rook move', {'1.4': P14, '1.2': P12, '2.2': P12, '1.3': P13})
g.report('... + 2.3 towards the centre', {'1.4': P14, '1.2': P12, '2.2': P12, '1.3': P13, '2.3': P23})
g.report('... + 3.4 short side', {'1.4': P14, '1.2': P12, '2.2': P12, '1.3': P13, '2.3': P23, '3.4': P34})
