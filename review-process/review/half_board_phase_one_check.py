"""KRK half-board phase one with rule 1.2 "Reach the edge", read from the document.

The model below is written from the playing instructions, not from the
program. It is compared with the program's exported graph at every position
where the program is in phase one.

    python3 review-process/review/half_board_phase_one_check.py \
        target/krk-half-graph.tsv [graph of the earlier rule]

With the second graph, the per-start bounds of the two rules are compared.
"""

from collections import Counter, defaultdict
import itertools
import json
import sys

import chess

CORNERS = {chess.A1, chess.H1, chess.A8, chess.H8}
LINES = {'rank': chess.square_rank, 'file': chess.square_file}


def pieces(board):
    rook, = board.pieces(chess.ROOK, chess.WHITE)
    return board.king(chess.WHITE), rook, board.king(chess.BLACK)


def cage_depth(king, rook, black, line):
    """Depth of the rank cage or file cage, or None if there is none."""
    k, r, b = line(king), line(rook), line(black)
    if not min(k, b) < r < max(k, b):
        return None
    return (7 - r + 1) if b > r else (r + 1)


def half_cage(king, rook, black):
    return any(cage_depth(king, rook, black, line) is not None for line in LINES.values())


def on_edge(square):
    return chess.square_rank(square) in (0, 7) or chess.square_file(square) in (0, 7)


def attacked(square, black):
    return chess.square_distance(square, black) == 1


def phase_zero(king, rook, black):
    if black not in CORNERS:
        return False
    for same, other in ((chess.square_file, chess.square_rank), (chess.square_rank, chess.square_file)):
        if same(king) == same(black) and abs(other(king) - other(black)) == 2 \
                and abs(same(rook) - same(king)) == 1:
            return True
    return False


def phase_one(board):
    """Rule number and the set of permitted rook destinations, rules 1.1 to 1.4 in order."""
    king, rook, black = pieces(board)
    targets = [move.to_square for move in board.legal_moves if move.from_square == rook]
    unattacked = [t for t in targets if not attacked(t, black)]
    # 1.1: a square Black's king does not attack or that our king guards.
    safe = [t for t in targets if not attacked(t, black) or chess.square_distance(t, king) == 1]
    made = set()
    for line in LINES.values():
        depths = {t: cage_depth(king, t, black, line) for t in safe}
        depths = {t: d for t, d in depths.items() if d is not None}
        if depths:
            smallest = min(depths.values())
            made |= {t for t, d in depths.items() if d == smallest}
    if made:
        return '1.1', made
    # 1.2: "If the rook is off the edge, move it to any edge square that
    # Black's king does not attack." The rule applies whenever the rook is off
    # the edge; an empty set here would be a rule without a move.
    if not on_edge(rook):
        return '1.2', {t for t in unattacked if on_edge(t)}
    # 1.3: "If the rook is not in a corner, move it to a corner where Black's
    # king does not attack it."
    if rook not in CORNERS:
        return '1.3', {t for t in unattacked if t in CORNERS}
    # 1.4: another corner.
    return '1.4', {t for t in unattacked if t in CORNERS}


def read(path):
    nodes, edges = {}, defaultdict(list)
    with open(path) as stream:
        source = stream.readline().split('\t')[1].strip()
        stream.readline()
        for text in stream:
            fields = text.rstrip('\n').split('\t')
            if fields[0] == 'node':
                nodes[fields[1]] = (fields[2] == '1', int(fields[4]), fields[5], fields[6])
            elif fields[0] == 'edge':
                edges[fields[1]].append((fields[3], fields[4], fields[5], fields[6]))
    return source, nodes, edges


def check_graph(path):
    source, nodes, edges = read(path)
    count = Counter()
    choices = Counter()
    kinds = Counter()
    for node, (root, value, fen, state) in nodes.items():
        board = chess.Board(fen)
        king, rook, black = pieces(board)
        program = {(move, label.split()[0]) for move, _, _, label in edges[node]}
        program_rules = {rule for _, rule in program}
        in_phase_one = any(rule.startswith('1.') for rule in program_rules)
        if root:
            # Entry conditions, read at every legal start.
            expected = '0' if phase_zero(king, rook, black) else \
                '1' if not half_cage(king, rook, black) else '2'
            assert {rule[0] for rule in program_rules} == {expected}, fen
            count[f'starts beginning in phase {expected}'] += 1
        if not in_phase_one:
            continue
        count['positions in phase one'] += 1
        count['of these, a half cage already exists'] += half_cage(king, rook, black)
        rule, targets = phase_one(board)
        assert targets, f'rule {rule} applies but supplies no move: {fen}'
        model = {(chess.Move(rook, t).uci(), rule) for t in targets}
        assert model == program, (fen, sorted(model), sorted(program))
        count[f'positions where {rule} is played'] += 1
        if rule == '1.2':
            choices[len(targets)] += 1
            for target in targets:
                lines = [line for line in LINES.values() if line(target) in (0, 7)]
                free = any(line(target) != line(king) and line(target) != line(black)
                           for line in lines)
                kinds['destinations on an edge line without a king' if free else
                      'destinations only on an edge line that holds a king'] += 1
        # Continuations.
        for move, reply, child, label in edges[node]:
            assert reply != '-', 'phase one does not mate'
            child_board = chess.Board(nodes[child][2])
            child_rules = {l.split()[0] for _, _, _, l in edges[child]}
            if label.startswith('1.1'):
                # "proceed to phase two": its entry condition must hold.
                assert half_cage(*pieces(child_board)), fen
                assert all(r.startswith('2.') for r in child_rules), fen
                count['1.1 moves and replies, half cage afterwards'] += 1
            else:
                # "continue with 1.1"
                assert all(r.startswith('1.') for r in child_rules), fen
                count['1.2, 1.3 and 1.4 moves and replies, play resumes at 1.1'] += 1
    return {'source': source, **dict(sorted(count.items())),
            'choices at 1.2': dict(sorted(choices.items())),
            '1.2 destinations': dict(kinds)}


def all_placements():
    """The same reading on every legal placement, reached or not."""
    count = Counter()
    for king, rook, black in itertools.permutations(chess.SQUARES, 3):
        board = chess.Board(None)
        board.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
        board.set_piece_at(rook, chess.Piece(chess.ROOK, chess.WHITE))
        board.set_piece_at(black, chess.Piece(chess.KING, chess.BLACK))
        if not board.is_valid():
            continue
        count['legal placements'] += 1
        if on_edge(rook):
            continue
        count['rook off the edge'] += 1
        targets = [m.to_square for m in board.legal_moves if m.from_square == rook]
        edge = [t for t in targets if on_edge(t) and not attacked(t, black)]
        count[f'unattacked edge squares in reach: {len(edge)}'] += 1
    return dict(sorted(count.items()))


def compare(before_path, after_path):
    _, before, before_edges = read(before_path)
    _, after, after_edges = read(after_path)
    old = {fen: value for root, value, fen, _ in before.values() if root}
    new = {fen: value for root, value, fen, _ in after.values() if root}
    assert old.keys() == new.keys()

    def measures(values):
        longest = max(values.values())
        return {'starts': len(values), 'longest': longest,
                'starts at the longest': sum(v == longest for v in values.values()),
                'sum': sum(values.values()), 'mean': round(sum(values.values()) / len(values), 9)}
    return {'earlier rule': measures(old), 'adopted rule': measures(new),
            'change of the longest game per start':
                dict(sorted(Counter(new[fen] - old[fen] for fen in old).items())),
            'phase-one positions': positions(before, before_edges, after, after_edges)}


def phase_one_choices(nodes, edges):
    """Per phase-one position: the rule and, per move, the longest game counting that move."""
    found = {}
    for node, (_, _, fen, state) in nodes.items():
        if 'phase: Build' not in state:
            continue
        bounds, rules = defaultdict(int), set()
        for move, _, child, label in edges[node]:
            bounds[move] = max(bounds[move], 1 + nodes[child][1])
            rules.add(label.split()[0])
        rule, = rules
        found[fen] = (rule, dict(bounds))
    return found


def positions(before, before_edges, after, after_edges):
    """Where the two rules permit different moves, position by position."""
    old, new = phase_one_choices(before, before_edges), phase_one_choices(after, after_edges)
    assert old.keys() == new.keys()
    count = Counter()
    for fen, (old_rule, old_moves) in old.items():
        new_rule, new_moves = new[fen]
        count[f'earlier rule plays {old_rule}'] += 1
        count[f'adopted rule plays {new_rule}'] += 1
        if set(old_moves) == set(new_moves):
            assert old_rule == new_rule
            count['same rule and same moves'] += 1
        elif set(old_moves) < set(new_moves):
            # Rook in the interior: every earlier destination stays, more are added.
            assert old_rule == new_rule == '1.2'
            added = set(new_moves) - set(old_moves)
            count['rook in the interior, destinations added'] += 1
            count['  added destinations'] += len(added)
            earlier = [new_moves[move] for move in old_moves]
            assert min(new_moves[move] for move in added) >= min(earlier)
            count['  an added move is longer than every earlier move'] += \
                max(new_moves[move] for move in added) > max(earlier)
        else:
            # Rook on an edge line that holds a king: earlier 1.2, now 1.3.
            assert set(new_moves) < set(old_moves) and (old_rule, new_rule) == ('1.2', '1.3')
            count['rook on an edge line with a king, now 1.3 to a corner'] += 1
            count['  destinations no longer permitted'] += len(set(old_moves) - set(new_moves))
    return dict(count)


def phase_one_length(path):
    """Longest run of White moves in phase one from each phase-one position."""
    _, nodes, edges = read(path)
    memo = {}

    def length(node):
        if node not in memo:
            memo[node] = max((1 + (length(child) if nodes[child][3].find('phase: Build') >= 0 else 0)
                              for _, _, child, label in edges[node] if label.startswith('1.')),
                             default=0)
        return memo[node]
    return dict(sorted(Counter(length(node) for node, value in nodes.items()
                               if 'phase: Build' in value[3]).items()))


def example(path, fen):
    """Permitted moves from a start, each with the longest game counting that move."""
    _, nodes, edges = read(path)
    node, = [n for n, (root, _, f, _) in nodes.items() if root and f == fen]
    bounds = defaultdict(int)
    for move, reply, child, label in edges[node]:
        bounds[(label.split()[0], move)] = max(bounds[(label.split()[0], move)], 1 + nodes[child][1])
    return {f'{rule} {move}': bound for (rule, move), bound in sorted(bounds.items())}


if __name__ == '__main__':
    report = {'in rule order on the graph': check_graph(sys.argv[1]),
              'White moves in phase one, positions per length': phase_one_length(sys.argv[1]),
              'every legal placement': all_placements(),
              'example Kc1 Rb3 against Ke2': example(sys.argv[1], '8/8/8/8/8/1R6/4k3/2K5 w - - 0 1'),
              'example Ka1 Rc6 against Kb3': example(sys.argv[1], '8/8/2R5/8/8/1k6/8/K7 w - - 0 1')}
    if len(sys.argv) > 2:
        report['comparison'] = compare(sys.argv[2], sys.argv[1])
    print(json.dumps(report, indent=2))
