import sys
from pref import *
exec(open('kf_pref.py').read().split("print('rule 1.1")[0])
def kq(k, q, b, m): return cheb(sq(m[2:]), q)
def diag(k, q, b, m): a, c = sq(m[:2]), sq(m[2:]); return 0 if abs(F(a)-F(c)) == abs(R(a)-R(c)) else 1
def short(k, q, b, m): a, c = sq(m[:2]), sq(m[2:]); return cheb(a, c)
for name, keys in [('smallest cage', [size]), ('diagonal queen move if possible', [diag]), ('straight queen move if possible', [lambda *a: -diag(*a)]),
                   ('shortest queen move', [short]), ('Black nearest the corner... (same corner, n/a)', [bdist]),
                   ('shortest side smallest', [shortside]), ('longest side smallest', [lambda k,q,b,m: max(cage(sq(m[2:]), b)[2:])])]:
    g.report('3.4 ' + name, {'3.4': mk(*keys)})
S11 = mk(size); S34 = mk(size); W = mk(kq)
g.report('1.1 smallest + 3.4 smallest', {'1.1': S11, '3.4': S34})
g.report('1.1 smallest + 3.4 smallest + 3.6 nearest queen', {'1.1': S11, '3.4': S34, '3.6': W})
g.report('1.1 smallest,corner near king + 3.4 smallest + 3.6 nearest queen', {'1.1': mk(size, kcorner), '3.4': S34, '3.6': W})
g.report('1.1 best + 3.4 best + 3.6 best', {'1.1': 'best', '3.4': 'best', '3.6': 'best'})
# how many nodes still have a choice after the tie-break
import collections
left = collections.Counter()
for n in g.nodes:
    l = g.labels.get(n)
    if l in ('1.1', '3.4', '3.6') and len(g.edges[n]) > 1:
        k, q, b = g.nodes[n][2]
        p = {'1.1': S11, '3.4': S34, '3.6': W}[l]
        left[(l, len(p(k, q, b, list(g.edges[n]))) > 1)] += 1
print(sorted(left.items()))
