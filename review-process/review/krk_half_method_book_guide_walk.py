#!/usr/bin/env python3
"""Play the book's own playing guide from every legal start and compare with the program.

Written for the review of the book's HTML at d6ff4d13. The procedure below is
written from the words of The KRK Half-Board Method Book alone: the corner
lesson (page 17), the playing guide "From any legal starting position"
(page 19) and the file-play wording (page 23). It does not use the method
document or the program source. The program's play graph supplies, for every
reachable position and memory, the complete set of permitted White moves and
every Black reply. The walk starts at all 175,168 starts, compares the move
sets at every step, and checks that the book's next step (build again, choose
a direction, keep the direction, finish the mate trap) is the program's.

Run from the repository root:
    target/release/krk_daniel --half graph > /tmp/half-graph.tsv
    python3 review-process/review/krk_half_method_book_guide_walk.py /tmp/half-graph.tsv
"""
import collections, re, sys

F = 'abcdefgh'
def name(s): return F[s[0]] + str(s[1] + 1)
def parse(fen):
    pos = {}
    for r, row in enumerate(fen.split()[0].split('/')):
        f = 0
        for ch in row:
            if ch.isdigit(): f += int(ch)
            else: pos[ch] = (f, 7 - r); f += 1
    return pos['K'], pos['R'], pos['k']
def sign(x): return (x > 0) - (x < 0)
def adj(a, b): return max(abs(a[0]-b[0]), abs(a[1]-b[1])) == 1
def cage(K, R, k, ax): return (K[ax]-R[ax]) * (k[ax]-R[ax]) < 0
def depth(R, k, ax): return 8 - R[ax] if k[ax] > R[ax] else R[ax] + 1
def rook_dests(K, R, k):
    out = []
    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
        x, y = R[0]+dx, R[1]+dy
        while 0 <= x < 8 and 0 <= y < 8 and (x, y) != K and (x, y) != k:
            out.append((x, y)); x += dx; y += dy
    return out
def mv(a, b): return name(a) + name(b)
def with_axis(sq, ax, value):
    s = list(sq); s[ax] = value; return tuple(s)
CORNERS = [(0,0),(0,7),(7,0),(7,7)]

def corner_pattern(K, R, k):
    """Page 17: Black in a corner, kings in opposition with one square between;
    shared file -> rook on the neighbouring file; shared rank -> neighbouring rank."""
    if k not in CORNERS: return None
    if K[0] == k[0] and abs(K[1]-k[1]) == 2 and abs(R[0]-k[0]) == 1: return 0  # rook leaves along files
    if K[1] == k[1] and abs(K[0]-k[0]) == 2 and abs(R[1]-k[1]) == 1: return 1
    return None

def corner_step(K, R, k, kind, step):
    a = kind            # axis along which the rook steps away in step 1 (0: file index changes)
    b = 1 - kind
    if step == 1:       # "one file (rank) farther from the kings"
        return with_axis(R, a, R[a] + sign(R[a]-K[a]))
    if step == 2:       # "one square along the rook's file away from Black's rank; off the board -> the other way"
        t = R[b] + sign(R[b]-k[b])
        if not 0 <= t < 8: t = R[b] - sign(R[b]-k[b])
        return with_axis(R, b, t)
    return with_axis(R, b, k[b])   # "bring the rook onto Black's rank" / "check on Black's file"

def build(K, R, k, notes):
    dests = rook_dests(K, R, k)
    moves = {}
    for ax in (0, 1):
        best = None
        for d in dests:
            if d[1-ax] != R[1-ax]: continue              # a rank cage is built by moving along the file
            if not cage(K, d, k, ax): continue
            if adj(d, k) and not adj(d, K): continue      # "unattacked square or one your king guards"
            if best is None or depth(d, k, ax) < depth(best, k, ax): best = d
        if best: moves[mv(R, best)] = 'choose'
    if moves: return moves, 'build'
    free = [(a, v) for a in (0, 1) for v in (0, 7) if K[a] != v and k[a] != v]   # king-free edge lines
    if not any(R[a] == v for a, v in free):
        m = {mv(R, d): 'build' for d in dests if any(d[a] == v for a, v in free) and not adj(d, k)}
        if m: return m, 'edge line'
    m = {mv(R, d): 'build' for d in dests if d in CORNERS and not adj(d, k)}
    if not m: notes['no building move'] += 1
    return m, 'corner'

def far_end(k, o): return 0 if k[o] >= 4 else 7

def actions(K, R, k, ax, notes):
    o = 1 - ax
    d = sign(k[ax] - R[ax])
    state = 'rank' if ax == 1 else 'file'
    # 1 tighten directly
    best = None
    c = R[ax] + d
    while (k[ax] - c) * d > 0:
        s = with_axis(R, ax, c)
        if not adj(s, k): best = s
        c += d
    if best: return {mv(R, best): state}, '1'
    # 2 one-square advance would tighten but lands under attack
    one = with_axis(R, ax, R[ax] + d)
    if (k[ax] - one[ax]) * d > 0 and adj(one, k):
        t = with_axis(R, o, far_end(k, o))
        if t == R: notes['action 2 with the rook already at the far end'] += 1
        return {mv(R, t): state}, '2'
    # 3 rook attacked
    if adj(R, k):
        t = with_axis(R, o, far_end(k, o))
        if t == R: notes['action 3 with the rook already at the far end'] += 1
        return {mv(R, t): state}, '3'
    # 4 opposition
    if K[o] == k[o] and abs(K[ax]-k[ax]) == 2:
        return {mv(R, with_axis(R, ax, k[ax])): state}, '4'
    # 5 mate trap
    if depth(R, k, ax) > 2 and abs(K[ax]-k[ax]) == 2 and \
       ((K[o] == 2 and k[o] in (0, 1)) or (K[o] == 5 and k[o] in (6, 7))):
        return {mv(R, with_axis(R, ax, k[ax])): 'reply-' + state}, '5'
    # 6 approach
    if abs(k[ax] - R[ax]) != 1: notes['approach reached with Black not next to the fence'] += 1
    t = [0, 0]
    t[ax] = k[ax] - 2 * d
    t[o] = k[o] + 1 if k[o] <= 3 else k[o] - 1
    t = tuple(t)
    if K != t:
        if K[ax] == t[ax]: s = with_axis(K, o, K[o] + sign(t[o]-K[o]))
        elif K[o] == t[o]: s = with_axis(K, ax, K[ax] + sign(t[ax]-K[ax]))
        else: s = (K[0] + sign(t[0]-K[0]), K[1] + sign(t[1]-K[1]))
        return {mv(K, s): state}, '6'
    # 7 wait
    return {mv(R, wait_square(R, k, o)): state}, '7'

def wait_square(R, k, o):
    f = far_end(k, o)
    if R[o] == f: f = 1 if f == 0 else 6
    return with_axis(R, o, f)

def book(K, R, k, state, notes):
    """Return ({move: next state}, label)."""
    if state == 'start':
        kind = corner_pattern(K, R, k)
        if kind is not None:
            return {mv(R, corner_step(K, R, k, kind, 1)): ('corner2', kind)}, 'corner 1'
        state = 'choose' if cage(K, R, k, 0) or cage(K, R, k, 1) else 'build'
    if isinstance(state, tuple):
        step, kind = state
        n = 2 if step == 'corner2' else 3
        return {mv(R, corner_step(K, R, k, kind, n)): ('corner3', kind) if n == 2 else 'done'}, 'corner %d' % n
    if state == 'build':
        if cage(K, R, k, 0) or cage(K, R, k, 1): notes['cage present while still building'] += 1
        return build(K, R, k, notes)
    if state == 'choose':
        moves, labels = {}, []
        for ax, nm in ((1, 'rank'), (0, 'file')):
            if cage(K, R, k, ax):
                m, lab = actions(K, R, k, ax, notes)
                for key, nxt in m.items():
                    if key in moves and moves[key] != nxt: notes['same move in both directions'] += 1; moves[key] = 'either:' + moves[key] + '|' + nxt
                    else: moves[key] = nxt
                labels.append(nm + lab)
        if not moves: notes['choose with no cage'] += 1
        return moves, 'choose ' + '+'.join(labels)
    if state in ('rank', 'file'):
        ax = 1 if state == 'rank' else 0
        if not cage(K, R, k, ax): notes['direction kept but its cage is gone'] += 1
        return actions(K, R, k, ax, notes)
    if state.startswith('reply-'):
        nm = state[6:]; ax = 1 if nm == 'rank' else 0
        if cage(K, R, k, ax): return actions(K, R, k, ax, notes)
        return {mv(R, wait_square(R, k, 1 - ax)): 'finish-' + nm}, 'trap wait'
    if state.startswith('finish-'):
        ax = 1 if state[7:] == 'rank' else 0
        return {mv(R, with_axis(R, 1 - ax, k[1 - ax])): 'done'}, 'trap mate'
    raise ValueError(state)

def compatible(state, memory, root):
    ph = re.search(r'phase: (\w+)', memory).group(1); axm = re.search(r'axis: (\w+(?:\(\w+\))?)', memory).group(1)
    if isinstance(state, tuple): return ph == {'corner2': 'TrapWait', 'corner3': 'TrapMate'}[state[0]]
    if state == 'start': return root
    if state == 'build': return ph == 'Build'
    if state == 'choose': return ph == 'Reduce' and axm == 'None'
    want = 'Some(Rank)' if state.endswith('rank') else 'Some(File)'
    if state in ('rank', 'file'): return ph == 'Reduce' and axm == want
    if state.startswith('reply-'): return ph == 'PushReply' and axm == want
    if state.startswith('finish-'): return ph == 'PushFinish' and axm == want
    return False

def main(path):
    nodes, edges = {}, collections.defaultdict(lambda: collections.defaultdict(list))
    labels = {}
    for line in open(path):
        p = line.rstrip('\n').split('\t')
        if p[0] == 'node': nodes[p[1]] = (p[2] == '1', int(p[4]), p[5], p[6])
        elif p[0] == 'edge':
            edges[p[1]][p[3]].append((p[4], p[5])); labels[(p[1], p[3])] = p[6]
    notes = collections.Counter(); diffs = collections.Counter(); examples = {}
    seen = set(); queue = collections.deque((n, 'start') for n, v in nodes.items() if v[0])
    seen.update(queue)
    decisions = collections.Counter()
    while queue:
        n, state = queue.popleft()
        root, value, fen, memory = nodes[n]
        K, R, k = parse(fen)
        if not compatible(state, memory, root):
            key = 'continuation: book state %s at program memory %s' % (state if not isinstance(state, tuple) else state[0], re.sub(r'optimized: false, ', '', memory))
            diffs[key] += 1; examples.setdefault(key, fen); continue
        moves, label = book(K, R, k, state, notes)
        prog = set(edges[n])
        decisions[label.split()[0] if label.startswith(('choose', 'corner', 'trap')) else label] += 1
        if set(moves) != prog:
            plabs = sorted({labels[(n, m)] for m in prog})
            key = 'moves: book %s vs program %s' % (label, '/'.join(plabs))
            diffs[key] += 1
            examples.setdefault(key, '%s book %s program %s' % (fen, sorted(moves), sorted(prog)))
        for m in prog & set(moves):
            nxt = moves[m]
            for reply, target in edges[n][m]:
                if target == '' or target not in nodes: continue
                if isinstance(nxt, str) and nxt.startswith('either:'):
                    for alt in nxt[7:].split('|'):
                        if compatible(alt, nodes[target][3], nodes[target][0]) and (target, alt) not in seen:
                            seen.add((target, alt)); queue.append((target, alt))
                    continue
                if nxt == 'done': continue
                if (target, nxt) not in seen: seen.add((target, nxt)); queue.append((target, nxt))
    print('positions with a book state visited:', len(seen))
    print('decisions by book step:', dict(sorted(decisions.items())))
    print('notes:', dict(notes))
    print('differences:', sum(diffs.values()))
    for key, count in sorted(diffs.items(), key=lambda x: -x[1]):
        print(' %6d  %s\n         e.g. %s' % (count, key, examples[key]))

if __name__ == '__main__':
    main(sys.argv[1])
