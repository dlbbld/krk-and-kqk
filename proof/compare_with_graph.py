"""Compare the Lean table and moves with the project's exported graph.

Experiment, not project evidence. Usage, from this directory:

    lake build Dump          (writes table.bin and edges.txt)
    ../target/release/krk_daniel --half graph > graph.txt
    python compare_with_graph.py graph.txt table.bin edges.txt

Every node of the graph is matched to a Lean state number by its position
and state label. Compared per node: the number of White moves to mate, and
the set of (White move, Black reply, next state).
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


def main(graph, table, edges):
    counts = open(table, 'rb').read()
    start_code, later_code, value = {}, {}, {}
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
            elif c[2] != '1':
                raise SystemExit(f'node {node}: no unique Lean state for {c[6]}')
        elif c[0] == 'edge':
            theirs[int(c[1])].append((c[3], c[4], c[5]))

    mine = defaultdict(set)
    for line in open(edges):
        state, a, b, c, d, nxt = line.split()
        mine[int(state)].add((int(a), int(b), c, d, nxt))

    value_differences = edge_differences = edge_total = 0
    for node, count in value.items():
        code = start_code.get(node, later_code.get(node))
        if counts[code] != count:
            value_differences += 1
        want = set()
        for white, black, nxt in theirs[node]:
            a, b = square(white[:2]), square(white[2:4])
            if black == '-':
                want.add((a, b, '-', '-', '-'))
            else:
                want.add((a, b, str(square(black[:2])), str(square(black[2:4])),
                          str(later_code[int(nxt)])))
        edge_total += len(want)
        if mine.get(code, set()) != want:
            edge_differences += 1
            if edge_differences <= 10:
                print('DIFFERENT MOVES at node', node)
    starts = len(start_code)
    print(f'nodes {len(value)}, of them starts {starts}, edges {edge_total}')
    print(f'longest line over starts: {max(value[n] for n in start_code)}')
    print(f'nodes with a different move count: {value_differences}')
    print(f'nodes with different moves, replies or next states: {edge_differences}')
    return 1 if value_differences or edge_differences else 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:4]))
