"""Experiment of 2026-11-28: KRK quarter-board without rule 1.2, and 2.3 as a two-move manoeuvre.

Not adopted. The graphs come from throw-away builds:

  A  phase one without the present rule 1.2: "Connect" permits every square
     guarded by our king.
  B  as A, but "Connect" never moves to a square that makes an invalid
     (two times two) quarter cage.

    python3 tools/checks/krk_quarter_connect_experiment.py \
        target/krk-quarter-graph.tsv A.tsv B.tsv

The patches are in decisions/evidence/krk-quarter-connect-experiment-2026-11-28/.
Apply each to a separate copy of commit 2079f091, build krk_daniel there and
export `--quarter graph`.

The cage and the manoeuvre are read from the method document and from
Daniel's description of the experiment, not from the program.
"""

from collections import Counter, defaultdict
import json
import sys

import chess

CORNERS = {chess.A1, chess.H1, chess.A8, chess.H8}


def cages(king, rook, black):
    """All quarter cages of a placement as (corner, files, ranks)."""
    found = []
    rf, rr = chess.square_file(rook), chess.square_rank(rook)
    for cf, cr in ((0, 0), (0, 7), (7, 0), (7, 7)):
        files = range(min(rf, cf), max(rf, cf) + 1)
        ranks = range(min(rr, cr), max(rr, cr) + 1)

        def inside(square):
            return chess.square_file(square) in files and chess.square_rank(square) in ranks
        # Black's king on a square of the block that is not on the rook's rank
        # or file; our king outside the whole block.
        if inside(black) and chess.square_file(black) != rf and chess.square_rank(black) != rr \
                and not inside(king):
            found.append((chess.square(cf, cr), len(files), len(ranks)))
    return found


def describe(king, rook, black):
    found = cages(king, rook, black)
    assert len(found) <= 1
    if not found:
        return 'no quarter cage', None
    corner, files, ranks = found[0]
    if files == 2 and ranks == 2:
        return 'invalid quarter cage', (corner, 4)
    return 'valid quarter cage', (corner, files * ranks)


def connected(king, rook):
    return chess.square_distance(king, rook) == 1


def squares(fen):
    board = chess.Board(fen)
    rook, = board.pieces(chess.ROOK, chess.WHITE)
    return board.king(chess.WHITE), rook, board.king(chess.BLACK)


def read(path):
    nodes, edges = {}, defaultdict(list)
    with open(path) as stream:
        source = stream.readline().split('\t')[1].strip()
        stream.readline()
        for text in stream:
            fields = text.rstrip('\n').split('\t')
            if fields[0] == 'node':
                nodes[fields[1]] = (fields[2] == '1', fields[4], fields[5], fields[6])
            elif fields[0] == 'edge':
                edges[fields[1]].append((fields[3], fields[4], fields[5], fields[6]))
    return source, nodes, edges


def valid(king, rook, black):
    return describe(king, rook, black)[0] == 'valid quarter cage'


def corner_opposition(king, black):
    """Black's king in a corner and the kings in opposition."""
    same_file = chess.square_file(king) == chess.square_file(black)
    same_rank = chess.square_rank(king) == chess.square_rank(black)
    return black in CORNERS and (same_file or same_rank) and chess.square_distance(king, black) == 2


def building_moves(board):
    """Rook moves to a square guarded by our king which build a valid quarter cage."""
    king, rook, black = squares(board.fen())
    return {move.uci() for move in board.legal_moves
            if move.from_square == rook and connected(king, move.to_square)
            and valid(king, move.to_square, black)}


def audit(nodes, edges):
    """Starts that mate, bounds, and every line that ends without mate."""
    count = Counter()
    for node, (root, value, fen, _) in nodes.items():
        for move, reply, _, label in edges[node]:
            if reply != '-':
                continue
            board = chess.Board(fen)
            board.push_uci(move)
            if not board.is_checkmate():
                assert board.is_stalemate()
                king, rook, black = squares(board.fen())
                assert describe(king, rook, black)[0] == 'invalid quarter cage'
                count[f'stalemating moves of rule {label.split()[0]}'] += 1
    values = [int(value) for root, value, _, _ in nodes.values() if root and value != '-']
    starts = sum(1 for root, _, _, _ in nodes.values() if root)
    return {'starts': starts, 'starts that mate in every line': len(values),
            'starts with a line that does not mate': starts - len(values),
            'longest game': max(values), 'sum over mating starts': sum(values),
            'mean over mating starts': round(sum(values) / len(values), 4), **dict(count)}


def phase_one(nodes, edges):
    """What the connecting rules do to the cage."""
    count = Counter()
    for node, (_, _, fen, _) in nodes.items():
        rules = {label.split()[0] for _, _, _, label in edges[node]}
        for rule in ('1.2', '1.3'):
            if rule not in rules:
                continue
            king, rook, black = squares(fen)
            count[f'positions where {rule} is played'] += 1
            for move in {move for move, _, _, _ in edges[node]}:
                after = describe(king, chess.parse_square(move[2:]), black)[0]
                count[f'{rule} moves, afterwards {after}'] += 1
    return dict(sorted(count.items()))


def compare(current, variant):
    """Per start and per position: what the wider choice costs."""
    _, old_nodes, old_edges = current
    _, new_nodes, new_edges = variant
    old = {fen: int(value) for root, value, fen, _ in old_nodes.values() if root}
    new = {fen: int(value) for root, value, fen, _ in new_nodes.values() if root}
    assert old.keys() == new.keys()
    change = Counter(new[fen] - old[fen] for fen in old)
    count = Counter()
    old_by_fen = {fen: node for node, (_, _, fen, state) in old_nodes.items() if 'quick_task: false' in state
                  and 'r2_rook_pending: false' in state and 'finish_pending: false' in state}
    for node, (_, _, fen, state) in new_nodes.items():
        if fen not in old_by_fen or 'quick_task: false' not in state \
                or 'r2_rook_pending: false' not in state or 'finish_pending: false' not in state:
            continue
        old_node = old_by_fen[fen]
        if not any(label.startswith('1.2') for _, _, _, label in old_edges[old_node]):
            continue
        bounds = defaultdict(int)
        for move, _, child, _ in new_edges[node]:
            bounds[move] = max(bounds[move], 1 + int(new_nodes[child][1]))
        kept = {move for move, _, _, _ in old_edges[old_node]}
        added = set(bounds) - kept
        assert kept <= set(bounds)
        count['positions where the present method plays 1.2'] += 1
        if not added:
            continue
        count['  of these, the experiment permits further connecting moves'] += 1
        count['  further connecting moves'] += len(added)
        rise = max(bounds[move] for move in added) - max(bounds[move] for move in kept)
        count['  a further move is longer than every present move'] += rise > 0
        count['  longest rise, White moves'] = max(count['  longest rise, White moves'], rise)
        count['  a further move is shorter than every present move'] += \
            min(bounds[move] for move in added) < min(bounds[move] for move in kept)
    return {'change of the longest game per start': dict(sorted(change.items())),
            'starts with a longer longest game': sum(v for k, v in change.items() if k > 0),
            'starts with a shorter longest game': sum(v for k, v in change.items() if k < 0),
            **dict(count)}


def phase_two(nodes, edges):
    """2.3 read as the proposed two-move manoeuvre."""
    count = Counter()
    examples = {}
    lengths = Counter()
    memo = {}

    def length(node):
        if node not in memo:
            memo[node] = max((1 + (length(child) if child != '-' and any(
                l.startswith('2.') for _, _, _, l in edges[child]) else 0)
                for _, _, child, label in edges[node] if label.startswith('2.')), default=0)
        return memo[node]
    for node, (_, _, fen, state) in nodes.items():
        labels = {label.split()[0] for _, _, _, label in edges[node]}
        if any(label.startswith('2.') for label in labels) and 'quick_task: false' in state:
            lengths[length(node)] += 1
        if '2.3' not in labels:
            continue
        board = chess.Board(fen)
        king, rook, black = squares(fen)
        count['positions where 2.3 is played'] += 1
        assert chess.square_file(king) == chess.square_file(rook) \
            or chess.square_rank(king) == chess.square_rank(rook)
        # Open wording of step 1: any square diagonally next to our king.
        diagonal = {move.uci() for move in board.legal_moves
                    if move.from_square == rook and chess.square_distance(king, move.to_square) == 1
                    and chess.square_file(king) != chess.square_file(move.to_square)
                    and chess.square_rank(king) != chess.square_rank(move.to_square)}
        program = {move for move, _, _, _ in edges[node]}
        assert diagonal == program, fen
        assert all(chess.square_distance(rook, chess.parse_square(move[2:])) == 1 for move in diagonal)
        count['step 1 moves'] += len(program)
        for move, reply, child, _ in edges[node]:
            after = chess.Board(nodes[child][2])
            a_king, a_rook, a_black = squares(after.fen())
            child_rules = {label.split()[0] for _, _, _, label in edges[child]}
            assert '2.3' not in child_rules, fen
            if valid(a_king, a_rook, a_black):
                key = 'after the reply: a valid quarter cage, phase three'
            elif building_moves(after):
                key = 'after the reply: no valid cage, step 2 builds one'
                assert all(rule.startswith('2.2') for rule in child_rules)
                assert building_moves(after) == {m for m, _, _, _ in edges[child]}
                assert not corner_opposition(a_king, a_black)
            else:
                key = 'after the reply: no valid cage and step 2 has no move'
                assert corner_opposition(a_king, a_black)
                assert all(rule.startswith('2.1') for rule in child_rules)
                examples.setdefault(key, []).append(f'{fen} {move} {reply}')
            count[key] += 1
    return {**dict(sorted(count.items())),
            'White moves in phase two, positions per length': dict(sorted(lengths.items())),
            'continuations where step 2 has no move': examples}


if __name__ == '__main__':
    current, variant_a, variant_b = (read(path) for path in sys.argv[1:4])
    report = {
        'present method': {'source': current[0], **audit(current[1], current[2]),
                           **phase_one(current[1], current[2])},
        'experiment A, Connect to any guarded square': {
            'source': variant_a[0], **audit(variant_a[1], variant_a[2]),
            **phase_one(variant_a[1], variant_a[2])},
        'experiment B, Connect but not into an invalid cage': {
            'source': variant_b[0], **audit(variant_b[1], variant_b[2]),
            **phase_one(variant_b[1], variant_b[2])},
        'B against the present method': compare(current, variant_b),
        '2.3 as a two-move manoeuvre (experiment B)': phase_two(variant_b[1], variant_b[2]),
        '2.3 as a two-move manoeuvre (present method)': phase_two(current[1], current[2]),
    }
    print(json.dumps(report, indent=2))
