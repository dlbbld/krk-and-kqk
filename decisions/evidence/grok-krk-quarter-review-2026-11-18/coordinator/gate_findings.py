"""Check Grok's stage-one wording findings against the author's graph (coordinator check)."""
import sys, collections
G = sys.argv[1]
F = lambda s: s % 8
R = lambda s: s // 8
def sq(name): return (ord(name[0]) - 97) + 8 * (int(name[1]) - 1)
def name(s): return 'abcdefgh'[F(s)] + str(R(s) + 1)
def dist(a, b): return max(abs(F(a) - F(b)), abs(R(a) - R(b)))
def parse(fen):
    k = r = b = None
    rows = fen.split()[0].split('/')
    for i, row in enumerate(rows):
        f = 0
        for ch in row:
            if ch.isdigit(): f += int(ch); continue
            s = (7 - i) * 8 + f
            if ch == 'K': k = s
            elif ch == 'R': r = s
            elif ch == 'k': b = s
            f += 1
    return k, r, b
CORNERS = (0, 7, 56, 63)
def cages(k, r, b):
    out = []
    for c in CORNERS:
        f0, f1 = sorted((F(c), F(r))); r0, r1 = sorted((R(c), R(r)))
        inside = lambda s: f0 <= F(s) <= f1 and r0 <= R(s) <= r1
        if inside(b) and F(b) != F(r) and R(b) != R(r) and not inside(k):
            out.append((c, f1 - f0 + 1, r1 - r0 + 1))
    return out
def one_line(cg):  # valid and exactly two ranks or two files
    c, w, h = cg
    return not (w == 2 and h == 2) and (w == 2 or h == 2)
def locks(cg, r):
    c, w, h = cg
    f0, f1 = sorted((F(c), F(r))); r0, r1 = sorted((R(c), R(r)))
    inside = lambda s: f0 <= F(s) <= f1 and r0 <= R(s) <= r1
    df = 1 if F(c) == 0 else -1; dr = 1 if R(c) == 0 else -1
    a = (F(c) + 2 * df) + 8 * (R(c) + dr); b2 = (F(c) + df) + 8 * (R(c) + 2 * dr)
    ins = [s for s in (a, b2) if inside(s)]; outs = [s for s in (a, b2) if not inside(s)]
    return (ins[0], outs[0]) if len(ins) == 1 else (None, None)
nodes = {}; moves = collections.defaultdict(lambda: collections.defaultdict(set)); kids = collections.defaultdict(set)
for line in open(G):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'node': nodes[p[1]] = (p[5], p[6])
    elif p[0] == 'edge':
        moves[p[1]][p[3]].add(p[6]); kids[(p[1], p[3])].add((p[4], p[5]))
C = collections.Counter(); W = {}
def note(key, node, extra=''):
    C[key] += 1; W.setdefault(key, f'{nodes[node][0]} {extra}')
for n, mv in moves.items():
    k, r, b = parse(nodes[n][0]); cg = cages(k, r, b)
    labels = {l.split(' ')[0] for ls in mv.values() for l in ls}
    for m, ls in mv.items():
        to = sq(m[2:4]); frm = sq(m[0:2])
        for l in ls:
            num = l.split(' ')[0]
            if num == '2.3':
                C['2.3 edges'] += 1
                if F(r) != F(k) and R(r) != R(k): note('2.3 with rook on neither line', n, m)
            if num == '3.3':
                C['3.3 moves'] += 1
                if F(k) == F(r): want = F(b) + 8 * R(k)
                elif F(k) == F(b): want = F(r) + 8 * R(k)
                elif R(k) == R(r): want = F(k) + 8 * R(b)
                else: want = F(k) + 8 * R(r)
                if dist(k, want) != 1: note('3.3 named square not one step', n, name(want))
                if to != want: note('3.3 author move is not the named square', n, m + ' vs ' + name(want))
            if num == '3.4':
                C['3.4 moves'] += 1
                named = {F(r) + 8 * R(k), F(k) + 8 * R(r)}
                if to not in named: note('3.4 author move is not a named square', n, m)
            if num in ('4.R4', '4.F4'):
                C[num + ' moves'] += 1
                if dist(k, to) != 1: note('4.x4 not one step', n, m)
    if '3.4' in labels:
        C['3.4 boards'] += 1
        named = {F(r) + 8 * R(k), F(k) + 8 * R(r)} - {k}
        played = {sq(m[2:4]) for m, ls in mv.items() if any(l.startswith('3.4') for l in ls)}
        far = [s for s in named if dist(k, s) != 1]
        if far: note('3.4 board: a named square is not one step away', n, ','.join(map(name, far)) + ' played ' + ','.join(map(name, played)))
        if played != {s for s in named if dist(k, s) == 1}: note('3.4 board: played set differs from one-step named squares', n)
        C[f'3.4 boards with {len(played)} move(s)'] += 1
    phase3 = labels & {'3.1', '3.2', '3.3', '3.4'}
    phase4 = {l for l in labels if l.startswith('4.')}
    phase5 = labels & {'5.R1', '5.F1', '5.R2', '5.F2'}
    for tag, hit in (('phase 3 rule board', phase3), ('phase 4 rule board', phase4), ('phase 5 first-step board', phase5)):
        if hit:
            C[tag + 's'] += 1
            if len(cg) != 1: note(tag + f' with {len(cg)} quarter cages', n, str(sorted(hit)))
            elif cg[0][1] == 2 and cg[0][2] == 2: note(tag + ' with an invalid cage', n, str(sorted(hit)))
    if phase4 and len(cg) == 1:
        rl, kl = locks(cg[0], r)
        if not one_line(cg[0]): note('phase 4 board without a one-line cage', n)
        if k == kl: note('phase 4 board with our king on the king cage lock square', n, str(sorted(phase4)))
        if labels & {'4.R4', '4.F4'} and k == kl: note('4.x4 with king on lock', n)
    # exit of phase three: a 3.1 / 3.2(2) move that leaves a one-line cage after White's move
    for m, ls in mv.items():
        for l in ls:
            num = l.split(' ')[0]
            if num in ('3.1', '3.2(2)'):
                k2, r2 = k, sq(m[2:4])
                after = cages(k2, r2, b)
                if len(after) == 1 and one_line(after[0]):
                    for reply, child in kids[(n, m)]:
                        C['replies after a move that leaves phase three'] += 1
                        ck, cr, cb = parse(nodes[child][0]); cc = cages(ck, cr, cb)
                        if not (len(cc) == 1 and one_line(cc[0])): note('no one-line cage after Black reply (phase three exit)', n, m + ' ' + reply)
            if num in ('4.R2', '4.F2'):
                for reply, child in kids[(n, m)]:
                    C['replies after 4.R2/4.F2'] += 1
                    ck, cr, cb = parse(nodes[child][0]); cc = cages(ck, cr, cb)
                    ok = len(cc) == 1 and one_line(cc[0]) and (cr, ck) == locks(cc[0], cr)
                    if not ok: note('no target cage after Black reply (phase four exit)', n, m + ' ' + reply)
            if num in ('1.2', '2.2'):
                for reply, child in kids[(n, m)]:
                    C[f'replies after {num}'] += 1
                    ck, cr, cb = parse(nodes[child][0]); cc = cages(ck, cr, cb)
                    if not (len(cc) == 1 and not (cc[0][1] == 2 and cc[0][2] == 2)): note(f'no valid cage after Black reply to {num}', n, m + ' ' + reply)
print(len(nodes), 'nodes;', len(moves), 'nodes with White moves')
for key in sorted(C): print(f'{C[key]:>9}  {key}' + (f'   e.g. {W[key]}' if key in W else ''))
