"""Compare the Lean table and moves with the project's exported graph.

Experiment, not project evidence. Usage, from this directory:

    lake build Dump          (writes table.bin and edges.txt)
    ../target/release/krk_daniel --half graph > graph.txt
    python compare_with_graph.py graph.txt table.bin edges.txt

Every node of the graph is matched to Lean state numbers by its position
and state label. A node that is a legal start and is also reached during
play has two Lean state numbers: one for starting there and one for arriving
there. Both are compared. Compared per state: the number of White moves to
mate, and the set of (White move, Black reply, next state).

After a comparison without differences, negative controls follow: one move
count and one edge are altered in memory for the start state and for the
later state of the first node that has both. Each alteration must be
reported as a difference.
"""
import sys
from collections import defaultdict

BOARDS = 262144
MODES = dict(start=0, zeroA2=1, zeroA3=2, zeroB2=3, zeroB3=4, one=5, select=6,
             rank=7, file=8, rankPending=9, filePending=10, rankMate=11, fileMate=12)


def position(fen):
    squares = {}
    for row_index, row in enumerate(fen.split()[0].split('/')):
        file = 0
        for ch in row:
            if ch.isdigit():
                file += int(ch)
            else:
                squares[ch] = file + 8 * (7 - row_index)
                file += 1
    assert fen.split()[1] == 'w'
    return squares['K'] + 64 * squares['k'] + 4096 * squares['R']


def lean_modes(label):
    """Lean memories a controller label can stand for, apart from a start."""
    axis = 'rank' if 'Some(Rank)' in label else 'file' if 'Some(File)' in label else ''
    phase = label.split('phase: ')[1].split(' ')[0]
    return {
        'Build': ['one'],
        'Reduce': [axis] if axis else ['select'],
        'PushReply': [axis + 'Pending'],
        'PushFinish': [axis + 'Mate'],
        'Trap': [],
        'TrapWait': ['zeroA2', 'zeroB2'],
        'TrapMate': ['zeroA3', 'zeroB3'],
    }[phase]


def square(name):
    return 'abcdefgh'.index(name[0]) + 8 * (int(name[1]) - 1)


def read_graph(graph, counts):
    """Per node: its Lean state numbers, its move count and its edges."""
    start_code, later_code, value = {}, {}, {}
    reached = set()
    theirs = defaultdict(list)
    for line in open(graph):
        c = line.rstrip('\n').split('\t')
        if c[0] == 'node':
            node, board = int(c[1]), position(c[5])
            value[node] = int(c[4])
            if c[2] == '1':
                start_code[node] = board
            known = [board + BOARDS * MODES[m] for m in lean_modes(c[6])]
            known = [code for code in known if counts[code] < 254]
            if len(known) == 1:
                later_code[node] = known[0]
        elif c[0] == 'edge':
            theirs[int(c[1])].append((c[3], c[4], c[5]))
            if c[5] != '-':
                reached.add(int(c[5]))
    codes = {}
    for node in value:
        here = []
        if node in start_code:
            here.append(start_code[node])
        if node in reached or node not in start_code:
            if node not in later_code:
                raise SystemExit(f'node {node}: no unique Lean state when reached during play')
            here.append(later_code[node])
        codes[node] = here
    return codes, later_code, value, theirs, start_code


def compare(codes, later_code, value, theirs, counts, mine, report=True):
    """Return (states compared, edges compared, count differences, edge differences)."""
    states = edge_total = value_differences = edge_differences = 0
    for node, count in value.items():
        want = set()
        for white, black, nxt in theirs[node]:
            a, b = square(white[:2]), square(white[2:4])
            if black == '-':
                want.add((a, b, '-', '-', '-'))
            else:
                want.add((a, b, str(square(black[:2])), str(square(black[2:4])),
                          str(later_code[int(nxt)])))
        for code in codes[node]:
            states += 1
            edge_total += len(want)
            if counts[code] != count:
                value_differences += 1
                if report and value_differences <= 10:
                    print('DIFFERENT MOVE COUNT at node', node, 'Lean state', code)
            if mine.get(code, set()) != want:
                edge_differences += 1
                if report and edge_differences <= 10:
                    print('DIFFERENT MOVES at node', node, 'Lean state', code)
    return states, edge_total, value_differences, edge_differences


def negative_controls(codes, later_code, value, theirs, counts, mine):
    """Alter one count and one edge of each state of a two-state node."""
    node = min(n for n, here in codes.items() if len(here) == 2 and mine.get(here[1]))
    rejected = tried = 0
    for code in codes[node]:
        altered = bytearray(counts)
        altered[code] -= 1
        tried += 1
        rejected += compare(codes, later_code, value, theirs, altered, mine, False)[2] > 0
        fewer = dict(mine)
        fewer[code] = set(sorted(mine[code])[1:])
        tried += 1
        rejected += compare(codes, later_code, value, theirs, counts, fewer, False)[3] > 0
    print(f'negative controls at node {node}, Lean states {codes[node]}: '
          f'{rejected} of {tried} alterations reported')
    return rejected == tried


def main(graph, table, edges):
    counts = open(table, 'rb').read()
    codes, later_code, value, theirs, start_code = read_graph(graph, counts)
    mine = defaultdict(set)
    for line in open(edges):
        state, a, b, c, d, nxt = line.split()
        mine[int(state)].add((int(a), int(b), c, d, nxt))

    states, edge_total, value_differences, edge_differences = compare(
        codes, later_code, value, theirs, counts, mine)
    both = sum(1 for here in codes.values() if len(here) == 2)
    print(f'nodes {len(value)}, of them starts {len(start_code)}, '
          f'edges {sum(len(e) for e in theirs.values())}')
    print(f'nodes with two Lean states, as a start and when reached: {both}')
    print(f'Lean states compared {states}, with {edge_total} edges')
    print(f'longest line over starts: {max(value[n] for n in start_code)}')
    print(f'states with a different move count: {value_differences}')
    print(f'states with different moves, replies or next states: {edge_differences}')
    if value_differences or edge_differences:
        return 1
    return 0 if negative_controls(codes, later_code, value, theirs, counts, mine) else 1


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:4]))
