"""Framework: value of a method when a preference narrows the permitted moves of some rules."""
import sys, collections
from scan import parse_fen, F, R, SQ
def sq(s): return (ord(s[0])-97) + 8*(int(s[1])-1)
class G:
    def __init__(self, path):
        self.nodes = {}; self.edges = collections.defaultdict(lambda: collections.defaultdict(list)); lab = collections.defaultdict(set)
        for line in open(path):
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node': self.nodes[f[1]] = (f[2] == '1', int(f[4]), parse_fen(f[5]), f[6])
            elif f[0] == 'edge':
                self.edges[f[1]][f[3]].append(f[5]); lab[f[1]].add(f[6].split()[0])
        self.labels = {n: (min(l) if len(l) == 1 else 'CHOICE ' + '/'.join(sorted(l))) for n, l in lab.items()}
        self.order = sorted(self.nodes, key=lambda n: self.nodes[n][1])
        self.roots = [n for n in self.nodes if self.nodes[n][0]]
        self.base = self.run({})
    def run(self, prefs, detail=False):
        """prefs: {rule label: function(K, P, B, [uci moves]) -> kept moves, or 'best'}"""
        V = {}; nodes = self.nodes; edges = self.edges; labels = self.labels
        for n in self.order:
            es = edges[n]
            p = prefs.get(labels[n])
            if p == 'best':
                V[n] = min(1 + max((0 if t == '-' else V[t]) for t in ts) for ts in es.values())
                continue
            moves = list(es)
            if p is not None and len(moves) > 1:
                k, q, b = nodes[n][2]
                kept = p(k, q, b, moves)
                assert kept, (nodes[n], moves)
                moves = kept
            V[n] = max(1 + max((0 if t == '-' else V[t]) for t in es[m]) for m in moves)
        vals = [V[n] for n in self.roots]
        if detail: return V
        return sum(vals)/len(vals), max(vals)
    def report(self, name, prefs):
        m, mx = self.run(prefs); bm, bmx = self.base
        print(f'  {name:62} mean {m:8.4f} (saves {bm-m:7.4f})  longest {mx}')
def keep_min(moves, key):
    vals = [(key(m), m) for m in moves]; best = min(v for v, _ in vals)
    return [m for v, m in vals if v == best]
