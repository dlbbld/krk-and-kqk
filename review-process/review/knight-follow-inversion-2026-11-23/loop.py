"""Loop positions in the no-inversion experiment graph: permitted moves, and whether White can force mate by choosing well."""
import sys, collections
nodes = {}; edges = collections.defaultdict(list); byfen = collections.defaultdict(list)
for line in open(sys.argv[1]):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'node':
        nodes[f[1]] = (f[2] == '1', f[5], f[6]); byfen[f[5].split(' ')[0]].append(f[1])
    elif f[0] == 'edge': edges[f[1]].append((f[3], f[4], f[5], f[6]))
# White-best-case: node wins if some White move has all Black replies leading to mate or winning nodes.
moves = {}
for n, es in edges.items():
    d = collections.defaultdict(list)
    for mv, reply, to, label in es: d[mv].append((reply, to))
    moves[n] = d
win = set(); changed = True
# iterate to fixpoint (least fixpoint = forced mate in finite moves)
pred = collections.defaultdict(set)
for n, d in moves.items():
    for mv, rs in d.items():
        for reply, to in rs:
            if reply != '-': pred[to].add(n)
def wins(n):
    return any(all(reply == '-' or to in win for reply, to in rs) for rs in moves.get(n, {}).values())
work = [n for n in nodes if wins(n)]
while work:
    n = work.pop()
    if n in win: continue
    if wins(n):
        win.add(n)
        work.extend(p for p in pred[n] if p not in win)
roots = [n for n in nodes if nodes[n][0]]
print('starts', len(roots), 'White can force mate by good choices', sum(n in win for n in roots))
for board in ['8/8/1k6/8/Q7/8/3K4/8', '8/8/8/2k5/Q7/8/2K5/8', '8/8/8/8/3k4/1Q6/2K5/8', '8/8/8/2k5/8/1Q6/3K4/8']:
    for n in byfen[board]:
        print(board, 'node', n, 'root', nodes[n][0], nodes[n][2], 'White can force:', n in win)
        seen = {}
        for mv, reply, to, label in edges[n]: seen.setdefault((mv, label), []).append(reply)
        for (mv, label), rs in seen.items(): print('   ', mv, label, sorted(set(rs)))
