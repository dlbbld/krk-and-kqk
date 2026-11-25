#!/usr/bin/env python3
"""Test the statements of "Why does the queen always reach a lock?" over the whole chase.

The chapter (Knight Follow method book, HTML at d4305108) argues with the
Manhattan distance from Black's king to the cage corner. This script takes
every position of the following phase that the program can reach from a legal
start, every White move it permits there and every legal Black reply, and
counts where each statement holds.

Run from the repository root:
    target/release/kqk_daniel --knight-follow graph > /tmp/kf-graph.tsv
    python3 review-process/review/kqk_knight_follow_lock_chapter_check.py /tmp/kf-graph.tsv
"""
import collections, sys
import chess
sys.setrecursionlimit(100000)
F, R = chess.square_file, chess.square_rank

nodes, edges, labels, by_fen = {}, collections.defaultdict(lambda: collections.defaultdict(dict)), {}, collections.defaultdict(list)
for line in open(sys.argv[1]):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'node':
        nodes[p[1]] = (p[2] == '1', int(p[4]), p[5], p[6].split('phase: ')[1].split(' ')[0])
        by_fen[p[5].split()[0]].append(p[1])
    elif p[0] == 'edge':
        edges[p[1]][p[3]][p[4]] = p[5]
        labels[(p[1], p[3])] = p[6]
    elif p[0] == 'source':
        print('source', p[1])


def parts(fen):
    b = chess.Board(fen)
    return b, b.king(chess.WHITE), next(iter(b.pieces(chess.QUEEN, chess.WHITE))), b.king(chess.BLACK)


def corner(q, k):
    return (7 if F(k) > F(q) else 0, 7 if R(k) > R(q) else 0)


def dist(k, c):
    return abs(F(k) - c[0]) + abs(R(k) - c[1])


def knight(q, k):
    return {abs(F(q) - F(k)), abs(R(q) - R(k))} == {1, 2}


def inside(s, q, c):
    return min(F(q), c[0]) <= F(s) <= max(F(q), c[0]) and min(R(q), c[1]) <= R(s) <= max(R(q), c[1])


# every node of the following phase that is reachable from a legal start
reach, todo = set(), [n for n, d in nodes.items() if d[0]]
reach.update(todo)
while todo:
    n = todo.pop()
    for m in edges[n]:
        for t in edges[n][m].values():
            if t != '-' and t not in reach:
                reach.add(t); todo.append(t)
follow = [n for n in reach if nodes[n][3] == 'ReachFinalCage']
print('positions of the following phase reached from the legal starts:', len(follow))

tally = collections.Counter()
examples = {}
hold = collections.defaultdict(list)       # node -> [(next node, Black's direction, was a king wait)]
wait_reason = collections.Counter()
for n in follow:
    b, wk, q, k = parts(nodes[n][2])
    c0 = corner(q, k)
    at_knight = knight(q, k)
    for m in edges[n]:
        lab = labels[(n, m)].split(' ')[0]
        mv = chess.Move.from_uci(m)
        b2 = b.copy(); b2.push(mv)
        wk2, q2 = b2.king(chess.WHITE), next(iter(b2.pieces(chess.QUEEN, chess.WHITE)))
        c1 = corner(q2, k)
        d0, d1 = dist(k, c0), dist(k, c1)
        queen_move = mv.from_square == q
        if lab[0] == '4':                   # the target cage is already there: the finish, not the chase
            tally['White moves: finish (target cage already present)'] += 1
            continue
        kind = {'3.1': 'lock from the corner', '3.2': 'inversion', '3.3': 'inversion', '3.4': 'restore', '3.5': 'follow', '3.6': 'king wait'}[lab]
        assert (kind == 'king wait') == (not queen_move) and (kind == 'inversion') == (c1 != c0), (nodes[n][2], m, lab)
        tally['White moves: ' + kind] += 1
        if kind == 'inversion':
            tally['inversion: Black is nearer the new corner' if d1 < d0 else 'inversion: Black is NOT nearer the new corner'] += 1
            tally['inversion: Black is 1 or 2 lines from the new edge' if min(abs(F(k) - c1[0]), abs(R(k) - c1[1])) in (1, 2) or True else ''] += 0
        if queen_move and kind != 'lock from the corner':
            tally['queen move ends at knight distance' if knight(q2, k) else 'queen move does NOT end at knight distance'] += 1
        if kind == 'king wait':
            tally['king wait with the queen at knight distance' if at_knight else 'king wait with the queen NOT at knight distance'] += 1
            if at_knight:
                # why is there no follow? the other knight square on the same side of Black's king
                other = [s for s in chess.SQUARES if knight(s, k) and s != q and corner(s, k) == c0]
                why = []
                for s in other:
                    if s == wk: why.append('our king stands on the square')
                    elif chess.Move(q, s) not in b.legal_moves: why.append('the queen cannot reach the square')
                    elif inside(wk, s, c0): why.append('our king would be inside the cage')
                    else: why.append('other')
                if not other: why.append('no such square on the board')
                wait_reason[' / '.join(sorted(why))] += 1
                examples.setdefault('wait: ' + ' / '.join(sorted(why)), nodes[n][2])
        if lab == '3.1':
            continue
        farther = same = 0
        for reply, t in edges[n][m].items():
            if t == '-':
                continue
            k2 = chess.Move.from_uci(reply).to_square
            d2 = dist(k2, c1)
            if d2 > d1:
                farther += 1
                examples.setdefault('farther after ' + kind + (' (queen at knight distance)' if knight(q2, k) else ' (queen not at knight distance)'), (nodes[n][2], m, reply))
            elif d2 == d1:
                same += 1
                if nodes[t][3] == 'ReachFinalCage':
                    hold[n].append((t, (F(k2) - F(k), R(k2) - R(k)), kind == 'king wait', c1 != c0))
        where = kind + (', queen at knight distance' if knight(q2, k) else ', queen not at knight distance')
        tally['%s: some reply goes farther from the corner' % where if farther else '%s: no reply goes farther' % where] += 1
        tally['%s: %d replies hold the distance' % (where, same)] += 1

print('\n== White moves and Black replies')
for key in sorted(tally):
    if key and tally[key]:
        print('   %7d  %s' % (tally[key], key))
print('\n== why the king waits although the queen is at knight distance')
for key, v in wait_reason.most_common():
    print('   %7d  %s      e.g. %s' % (v, key, examples.get('wait: ' + key)))
for key in sorted(examples):
    if key.startswith('farther'):
        print('   example, %s: %s' % (key, examples[key]))

# Runs in which Black holds the same distance to the same corner turn after turn
memo = {}
def run(n, last):
    """Longest run of holding replies from n: (turns, king waits, reversals of Black's direction)."""
    key = (n, last)
    if key in memo:
        return memo[key]
    memo[key] = None                       # a cycle would show up as None
    best = (0, 0, 0)
    for t, d, waited, inverted in hold[n]:
        if inverted:
            continue
        sub = run(t, d)
        assert sub is not None, 'Black could hold the distance for ever'
        cand = (1 + sub[0], waited + sub[1], (last is not None and d != last) + sub[2])
        best = (max(best[0], cand[0]), max(best[1], cand[1]), max(best[2], cand[2]))
    memo[key] = best
    return best

longest = waits = turns = 0
for n in follow:
    r = run(n, None)
    longest, waits, turns = max(longest, r[0]), max(waits, r[1]), max(turns, r[2])
print('\n== runs in which every reply holds the distance to the same corner')
print('   longest run: %d Black moves; most king waits inside one run: %d; most changes of direction inside one run: %d' % (longest, waits, turns))

# longest run with one wait, as an example
def show(n, last, want):
    out = []
    while True:
        best = None
        for t, d, waited, inverted in hold[n]:
            if inverted: continue
            sub = run(t, d)
            cand = (1 + sub[0], waited + sub[1], (last is not None and d != last) + sub[2])
            if best is None or cand[want] > best[0][want] or (cand[want] == best[0][want] and cand[0] > best[0][0]):
                best = (cand, t, d)
        if best is None:
            return out
        out.append(nodes[best[1]][2].split()[0])
        n, last = best[1], best[2]
start = max(follow, key=lambda n: (run(n, None)[2], run(n, None)[0]))
print('   a run with the most changes of direction, from %s:' % nodes[start][2].split()[0])
print('      ' + ' -> '.join(show(start, None, 2)))

print('\n== Black in a corner during the chase')
in_corner = [n for n in follow if (F(parts(nodes[n][2])[3]), R(parts(nodes[n][2])[3])) in ((0, 0), (0, 7), (7, 0), (7, 7))]
kinds = collections.Counter('/'.join(sorted({labels[(n, m)].split(' ')[0] for m in edges[n]})) for n in in_corner)
print('   positions: %d; by the rule the program applies: %s' % (len(in_corner), dict(kinds)))

print('\n== the worked ending: Kd2 Qc4 against Kb6, Black to move')
src = next(n for n in by_fen['8/8/1k6/8/Q7/8/3K4/8'] if nodes[n][3] == 'ReachFinalCage')
lines = []
def walk(n, m, so_far):
    for reply, t in sorted(edges[n][m].items()):
        b = chess.Board(nodes[t][2])
        san_reply = '...K' + reply[2:]
        for m2 in sorted(edges[t]):
            line = so_far + [san_reply, 'Q' + m2[2:] if m2[0:2] == chess.square_name(next(iter(b.pieces(chess.QUEEN, chess.WHITE)))) else 'K' + m2[2:]]
            if m2[2:] in ('b5', 'd7') and line[-1][0] == 'Q':
                lines.append(' '.join(line))
            else:
                walk(t, m2, line)
walk(src, 'a4c4', [])
for l in lines:
    print('   ' + l)
print('   continuations to a lock: %d' % len(lines))

print('\n== the waiting example: Ka8 Qb6 against Kc8')
n = next(n for n in by_fen['K1k5/8/1Q6/8/8/8/8/8'] if nodes[n][3] == 'ReachFinalCage')
line = []
for want_reply in ('c8d7', 'd7e6', 'e6f5', 'f5g4', 'g4h3', 'h3h4'):
    (m,) = edges[n].keys() if len(edges[n]) == 1 else (None,)
    replies = sorted(edges[n][m])
    line.append('%s%s [%s] %s' % ('K' if m[:2] == chess.square_name(parts(nodes[n][2])[1]) else 'Q', m[2:], labels[(n, m)].split(' ')[0], '(only reply) ' * (len(replies) == 1) + '...K' + want_reply[2:]))
    n = edges[n][m][want_reply]
print('   ' + '  '.join(line))

print('\n== the repeating line in "Why keep the corner?" and in the formal instructions')
b = chess.Board('8/8/8/2k5/8/1Q6/3K4/8 w - - 0 1')
first = b.board_fen(); ok = True
for san in 'Qd3 Kb6 Qd5 Kc7 Qb5 Kd6 Qc4 Ke5 Qd3 Kf4 Qh3 Ke5 Qf3 Kd4 Qb3 Kc5'.split():
    mv = b.parse_san(san)
    b.push(mv)
    if san[0] == 'Q':
        ok &= knight(mv.to_square, b.king(chess.BLACK))
print('   every queen move is legal and ends at knight distance: %s; the position repeats with White to move: %s' % (ok, b.board_fen() == first and b.turn))
n = next(n for n in by_fen[first] if nodes[n][3] == 'ReachFinalCage')
print('   Kd2 Qb3 against Kc5 in the following phase: the program permits %s' % {m: labels[(n, m)] for m in edges[n]})
