"""Compare a Lean method model with the project's exported graph by play.

Experiment, not project evidence. Usage, from this directory, for Knight
Follow:

    lake build KnightFollowDump     (writes kf-table.bin and kf-edges.txt)
    ../target/release/kqk_daniel --knight-follow graph > kf-graph.txt
    python compare_reachable.py kf-graph.txt kf-table.bin kf-edges.txt

For KRK half-board, use `lake build Dump`, `krk_daniel --half graph`,
table.bin and edges.txt.

No state labels are used. Each legal start of the graph is paired with the
Lean start state on the same board. A pair must agree in its move count and
in its set of (White move, Black reply). The states after each such move and
reply form the next pairs, until every pair reachable from a start has been
compared. A graph node may thus be paired with several Lean states, and a
Lean state with several nodes.

After a comparison without differences, negative controls follow: one move
count and one edge are altered in memory, for a start state and for a state
reached later. Each alteration must be reported as a difference.
"""
import sys
from collections import defaultdict


def position(fen):
    squares = {}
    for row_index, row in enumerate(fen.split()[0].split('/')):
        file = 0
        for ch in row:
            if ch.isdigit():
                file += int(ch)
            else:
                squares['P' if ch in 'RQ' else ch] = file + 8 * (7 - row_index)
                file += 1
    assert fen.split()[1] == 'w'
    return squares['K'] + 64 * squares['k'] + 4096 * squares['P']


def square(name):
    return 'abcdefgh'.index(name[0]) + 8 * (int(name[1]) - 1)


def add_edge(edges, parent, action, child):
    if action in edges[parent]:
        raise ValueError(f'duplicate move and reply at {parent}: {action}')
    edges[parent][action] = child


def read_graph(graph):
    board, value, starts = {}, {}, []
    theirs = defaultdict(dict)
    for line in open(graph):
        c = line.rstrip('\n').split('\t')
        if c[0] == 'node':
            node = int(c[1])
            board[node] = position(c[5])
            value[node] = int(c[4])
            if c[2] == '1':
                starts.append(node)
        elif c[0] == 'edge':
            white = (square(c[3][:2]), square(c[3][2:4]))
            if c[4] == '-':
                add_edge(theirs, int(c[1]), white + (None, None), None)
            else:
                key = white + (square(c[4][:2]), square(c[4][2:4]))
                add_edge(theirs, int(c[1]), key, int(c[5]))
    return board, value, starts, theirs


def read_lean(edges):
    mine = defaultdict(dict)
    for line in open(edges):
        state, a, b, c, d, nxt = line.split()
        if c == '-':
            add_edge(mine, int(state), (int(a), int(b), None, None), None)
        else:
            add_edge(mine, int(state), (int(a), int(b), int(c), int(d)), int(nxt))
    return mine


def compare(board, value, starts, theirs, counts, mine):
    """Walk all pairs from the starts. Return the pairs and the differences."""
    todo = [(node, board[node]) for node in starts]
    seen = set(todo)
    differences = []
    edges = 0
    while todo:
        node, state = todo.pop()
        want, have = theirs.get(node, {}), mine.get(state, {})
        edges += len(want)
        if counts[state] != value[node]:
            differences.append(('move count', node, state))
        if want.keys() != have.keys():
            differences.append(('moves or replies', node, state))
            continue
        for key, nxt in want.items():
            if (nxt is None) != (have[key] is None):
                differences.append(('mate', node, state))
            elif nxt is not None:
                if board[nxt] != have[key] % 262144:
                    differences.append(('next board', node, state))
                pair = (nxt, have[key])
                if pair not in seen:
                    seen.add(pair)
                    todo.append(pair)
    return seen, edges, differences


def negative_controls(board, value, starts, theirs, counts, mine, pairs):
    start = next(s for n, s in sorted(pairs) if s < 262144 and len(mine.get(s, {})) > 1)
    later = next(s for n, s in sorted(pairs) if s >= 262144 and len(mine.get(s, {})) > 1)
    reported = tried = 0
    for state in (start, later):
        altered = bytearray(counts)
        altered[state] -= 1
        tried += 1
        reported += bool(compare(board, value, starts, theirs, altered, mine)[2])
        fewer = dict(mine)
        fewer[state] = dict(sorted(mine[state].items(), key=str)[1:])
        tried += 1
        reported += bool(compare(board, value, starts, theirs, counts, fewer)[2])
    print(f'negative controls at Lean states {start} and {later}: '
          f'{reported} of {tried} alterations reported')
    return reported == tried


def check_starts(board, starts, counts):
    # The first memory block holds all start boards. 254 and 255 are sentinels.
    placements = 64 ** 3
    numbered = {i for i, value in enumerate(counts[:placements]) if value < 254}
    roots = {board[node] for node in starts}
    if len(counts) < placements or roots != numbered or len(roots) != len(starts):
        raise ValueError('Rust roots and numbered Lean start boards differ')


def main(graph, table, edges):
    counts = open(table, 'rb').read()
    board, value, starts, theirs = read_graph(graph)
    check_starts(board, starts, counts)
    mine = read_lean(edges)
    pairs, edge_total, differences = compare(board, value, starts, theirs, counts, mine)
    for kind, node, state in differences[:10]:
        print(f'DIFFERENT {kind} at node {node}, Lean state {state}')
    nodes = {n for n, _ in pairs}
    print(f'graph: nodes {len(value)}, of them starts {len(starts)}, '
          f'edges {sum(len(e) for e in theirs.values())}')
    print(f'longest line over starts: {max(value[n] for n in starts)}, '
          f'sum {sum(value[n] for n in starts)}')
    print(f'pairs compared {len(pairs)}, with {edge_total} edges')
    print(f'graph nodes in a pair: {len(nodes)}; Lean states in a pair: {len({s for _, s in pairs})}')
    print(f'differences: {len(differences)}')
    if differences or len(nodes) != len(value):
        return 1
    return 0 if negative_controls(board, value, starts, theirs, counts, mine, pairs) else 1


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:4]))
