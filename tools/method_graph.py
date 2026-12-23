"""Independent graph replay and all-successor maximum fixpoint check."""
from collections import Counter, defaultdict, deque
import chess
from method_tools import METHODS, position, source_digest


def graph_data(path):
    """Read a graph export for analysis. The caller checks its source and method."""
    roots, values, positions, memories, edges = {}, [], [], [], []
    labels = Counter()
    with path.open() as stream:
        for line in stream:
            row = line.rstrip('\n').split('\t')
            if row[0] == 'node':
                assert int(row[1]) == len(values)
                values.append(None if row[4] == '-' else int(row[4]))
                positions.append(row[5])
                memories.append(row[6])
                edges.append([])
                if row[2] == '1':
                    roots[row[5]] = int(row[1])
            elif row[0] == 'edge':
                edges[int(row[1])].append((row[3], row[4], None if row[5] == '-' else int(row[5]), row[6]))
                labels[row[6]] += 1
    return roots, values, positions, memories, edges, labels


def verify(stream, method, *, require_complete=True):
    nodes, edges, headers = {}, defaultdict(list), {}
    for raw in stream:
        fields = raw.rstrip('\n').split('\t')
        if fields[0] in ('source', 'method') and len(fields) == 2:
            if fields[0] in headers:
                raise ValueError('duplicate graph header')
            headers[fields[0]] = fields[1]
        elif fields[0] == 'node' and len(fields) == 7:
            _, index, root, failed, value, fen, memory = fields
            index = int(index)
            if index in nodes or root not in ('0', '1') or failed not in ('0', '1'):
                raise ValueError('duplicate or malformed node')
            position(fen, method)
            nodes[index] = (root == '1', failed == '1', None if value == '-' else int(value), fen, memory)
        elif fields[0] == 'edge' and len(fields) == 7:
            _, parent, choice, white, black, target, label = fields
            edges[int(parent)].append((int(choice), white, black, None if target == '-' else int(target), label))
        else:
            raise ValueError(f'malformed graph record: {raw!r}')
    if headers != {'source': source_digest(), 'method': METHODS[method]}:
        raise ValueError('graph identity or method mismatch')
    if not nodes or set(nodes) != set(range(len(nodes))) or set(edges) - set(nodes):
        raise ValueError('missing or noncontiguous graph nodes')
    roots = [row[3] for row in nodes.values() if row[0]]
    if not roots or len(set(roots)) != len(roots):
        raise ValueError('missing or duplicate starting positions')
    expected_roots = 144508 if method == 'queen' else 175168
    if require_complete and len(roots) != expected_roots:
        raise ValueError('graph omits legal starting positions')
    states = [(row[3], row[4]) for row in nodes.values()]
    if len(set(states)) != len(states):
        raise ValueError('duplicate position-and-memory states')
    parents = defaultdict(list)
    remaining, longest, values = {}, {}, {}
    ready = deque()
    for index, (_, failed, _, fen, _) in nodes.items():
        board = position(fen, method)
        choices = defaultdict(list)
        for edge in edges[index]:
            choices[edge[0]].append(edge)
        if set(choices) != set(range(len(choices))):
            raise ValueError('noncontiguous choice indices')
        bad = not choices
        remaining[index] = 0
        longest[index] = 0
        for choice in choices.values():
            whites = {edge[1] for edge in choice}
            labels = {edge[4] for edge in choice}
            if len(whites) != 1 or len(labels) != 1 or not next(iter(labels)):
                raise ValueError('inconsistent move or rule within one choice')
            move = chess.Move.from_uci(next(iter(whites)))
            if move not in board.legal_moves:
                raise ValueError('illegal method move in graph')
            after = board.copy(stack=False)
            after.push(move)
            legal = {reply.uci() for reply in after.legal_moves}
            replies = [edge[2] for edge in choice]
            if legal:
                if set(replies) != legal or len(replies) != len(legal):
                    raise ValueError('missing, duplicate or illegal Black reply')
            elif replies != ['-']:
                raise ValueError('terminal choice must have exactly one terminal edge')
            for _, _, reply, child, _ in choice:
                successor = after.copy(stack=False)
                if reply == '-':
                    if child is not None:
                        raise ValueError('terminal edge has a successor')
                    bad |= not successor.is_checkmate()
                else:
                    reply = chess.Move.from_uci(reply)
                    capture = successor.is_capture(reply)
                    successor.push(reply)
                    if capture:
                        if child is not None:
                            raise ValueError('piece capture has a successor')
                        bad = True
                    else:
                        if child not in nodes or successor.board_fen() != chess.Board(nodes[child][3]).board_fen():
                            raise ValueError('successor position mismatch')
                        parents[child].append(index)
                        remaining[index] += 1
        if failed != bad:
            raise ValueError('incorrect local failure flag')
        if not failed and remaining[index] == 0:
            values[index] = 1
            ready.append(index)
    while ready:
        child = ready.popleft()
        for parent in parents[child]:
            remaining[parent] -= 1
            longest[parent] = max(longest[parent], values[child])
            if remaining[parent] == 0 and not nodes[parent][1]:
                values[parent] = longest[parent] + 1
                ready.append(parent)
    for index, row in nodes.items():
        if values.get(index) != row[2]:
            raise ValueError(f'incorrect longest-line value at node {index}')
    converted = [values[index] for index, row in nodes.items() if row[0] and index in values]
    return len(roots), len(converted), max(converted, default=0)
