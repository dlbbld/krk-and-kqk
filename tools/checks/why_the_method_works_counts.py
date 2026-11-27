"""Count on the program's graphs what the closing chapters of the island books say.

Knight Follow: the cage total (files plus ranks of the quarter cage, the
queen's own file and rank included) under every phase-three move, Black's
replies from knight distance, the stretches in which the total stays the
same, the reasons for a king waiting move, the edge and the smallest cages.

Half-board: why a start needs more than one move to build a cage.

Every statement the chapters make without exception is an assertion here.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from method_tools import checked_graph_source, source_digest

sys.setrecursionlimit(1_000_000)
PHASE_THREE = ('3.1', '3.2', '3.3', '3.4', '3.5')


def file_of(square):
    return square & 7


def rank_of(square):
    return square >> 3


def square(name):
    return (int(name[1]) - 1) * 8 + 'abcdefgh'.index(name[0])


def sign(value):
    return (value > 0) - (value < 0)


def pieces(fen):
    """White king, White queen or rook, Black king."""
    found = {}
    for row_index, row in enumerate(fen.split()[0].split('/')):
        file_index = 0
        for char in row:
            if char.isdigit():
                file_index += int(char)
                continue
            found[char] = (7 - row_index) * 8 + file_index
            file_index += 1
    other, = set(found) - {'K', 'k'}
    return found['K'], found[other], found['k']


def read_graph(path, method):
    with path.open() as stream:
        checked_graph_source(stream.readline() + stream.readline(), method)
    nodes, roots, edges = {}, set(), defaultdict(list)
    with path.open() as stream:
        for line in stream:
            fields = line.rstrip('\n').split('\t')
            if fields[0] == 'node':
                nodes[fields[1]] = pieces(fields[5])
                if fields[2] == '1':
                    roots.add(fields[1])
            elif fields[0] == 'edge':
                child = None if fields[5] == '-' else fields[5]
                reply = None if fields[4] == '-' else fields[4]
                edges[fields[1]].append((fields[3], reply, child, fields[6].split()[0]))
    return nodes, roots, edges


def cage(king, queen, black):
    """Files, ranks and corner of the quarter cage, or None if it is not valid."""
    if file_of(black) == file_of(queen) or rank_of(black) == rank_of(queen):
        return None
    corner_file = 7 if file_of(black) > file_of(queen) else 0
    corner_rank = 7 if rank_of(black) > rank_of(queen) else 0
    low_file, high_file = sorted((file_of(queen), corner_file))
    low_rank, high_rank = sorted((rank_of(queen), corner_rank))
    if low_file <= file_of(king) <= high_file and low_rank <= rank_of(king) <= high_rank:
        return None
    return high_file - low_file + 1, high_rank - low_rank + 1, corner_rank * 8 + corner_file


def offsets(first, second):
    return sorted((abs(file_of(first) - file_of(second)), abs(rank_of(first) - rank_of(second))))


def knight_distance(first, second):
    return offsets(first, second) == [1, 2]


def on_lock(queen, corner):
    return offsets(queen, corner) == [1, 3]


def on_edge(piece):
    return file_of(piece) in (0, 7) or rank_of(piece) in (0, 7)


def in_corner(piece):
    return file_of(piece) in (0, 7) and rank_of(piece) in (0, 7)


def after(position, move):
    king, queen, _ = position
    origin, target = square(move[:2]), square(move[2:4])
    return (target, queen) if origin == king else (king, target)


def knight_follow(path):
    nodes, roots, edges = read_graph(path, 'queen')
    assert len(roots) == 144508
    result = {'legal_starts': len(roots)}

    # The cage total under every phase-three move, each move counted once per position.
    change = defaultdict(Counter)
    totals_after, lock_totals = Counter(), Counter()
    for node, options in edges.items():
        king, queen, black = nodes[node]
        for move, rule in sorted({(o[0], o[3]) for o in options if o[3] in PHASE_THREE}):
            before = cage(king, queen, black)
            new_king, new_queen = after(nodes[node], move)
            files, ranks, corner = cage(new_king, new_queen, black)
            assert rule == '3.1' or knight_distance(new_queen, black)
            name = rule + (' from knight distance' if knight_distance(queen, black) else ' from outside knight distance')
            difference = files + ranks - sum(before[:2])
            assert difference <= 0, 'a phase-three move raised the cage total'
            change[name][str(difference)] += 1
            totals_after[files + ranks] += 1
            if on_lock(new_queen, corner):
                lock_totals[files + ranks] += 1
    assert set(change['3.4 from knight distance']) == {'0'} and set(change['3.5 from knight distance']) == {'0'}
    assert set(lock_totals) == {6}
    result['change_of_cage_total'] = {name: dict(sorted(count.items())) for name, count in sorted(change.items())}
    result['cage_total_after_a_move'] = {'minimum': min(totals_after), 'maximum': max(totals_after)}
    result['moves_onto_a_lock_square_all_with_total_six'] = lock_totals[6]

    # Black to move at knight distance after a phase-three move.
    reply_kinds, replies_at = Counter(), defaultdict(set)
    for node, options in edges.items():
        black = nodes[node][2]
        for move, reply, _, rule in options:
            if rule not in PHASE_THREE or reply is None:
                continue
            king, queen = after(nodes[node], move)
            if not knight_distance(queen, black):
                continue
            corner = cage(king, queen, black)[2]
            destination = square(reply[2:4])
            nearer = tuple(sorted((
                abs(file_of(black) - file_of(corner)) - abs(file_of(destination) - file_of(corner)),
                abs(rank_of(black) - rank_of(corner)) - abs(rank_of(destination) - rank_of(corner)))))
            keeps = knight_distance(queen, destination)
            kind = {((0, 1), False): 'straight step nearer the corner, out of knight distance',
                    ((1, 1), False): 'diagonal step nearer the corner, out of knight distance',
                    ((-1, 1), True): 'diagonal step that keeps knight distance'}[(nearer, keeps)]
            reply_kinds[kind] += 1
            replies_at[king, queen, black].add(destination)
    reply_counts = Counter()
    for (king, queen, black), seen in replies_at.items():
        toward_file, toward_rank = sign(file_of(black) - file_of(queen)), sign(rank_of(black) - rank_of(queen))
        if abs(file_of(black) - file_of(queen)) == 1:
            steps = [(0, toward_rank), (toward_file, toward_rank), (toward_file, -toward_rank)]
        else:
            steps = [(toward_file, 0), (toward_file, toward_rank), (-toward_file, toward_rank)]
        on_board = {(rank_of(black) + dr) * 8 + file_of(black) + df for df, dr in steps
                    if 0 <= file_of(black) + df < 8 and 0 <= rank_of(black) + dr < 8}
        assert seen == on_board, 'our king or something else changed the replies'
        reply_counts[len(seen)] += 1
    result['black_replies_from_knight_distance'] = dict(reply_kinds)
    result['positions_by_number_of_replies'] = {str(k): v for k, v in sorted(reply_counts.items())}

    # Stretches of White moves in which the total stays the same.
    def unchanged(node):
        queen, black = nodes[node][1], nodes[node][2]
        found = {}
        for move, _, child, rule in edges[node]:
            if rule == '3.5' or (rule == '3.4' and knight_distance(queen, black)):
                new_queen = after(nodes[node], move)[1]
                direction = (file_of(new_queen) - file_of(queen), rank_of(new_queen) - rank_of(queen))
                found.setdefault(move, (rule, direction, []))[2].append(child)
        return found.values()

    memo = {}

    def stretch(node):
        if node not in memo:
            longest = waits = 0
            for rule, _, children in unchanged(node):
                below = [stretch(child) for child in children if child is not None]
                longest = max(longest, 1 + max((b[0] for b in below), default=0))
                waits = max(waits, (rule == '3.5') + max((b[1] for b in below), default=0))
            memo[node] = longest, waits
        return memo[node]

    pairs = Counter()
    for node in list(edges):
        stretch(node)
        for rule, direction, children in unchanged(node):
            if rule == '3.4':
                assert sorted(map(abs, direction)) == [1, 1], 'a follow from knight distance is one diagonal step'
            for child in filter(None, children):
                for next_rule, next_direction, next_children in unchanged(child):
                    assert (rule, next_rule) != ('3.5', '3.5'), 'two king waits in a row'
                    if rule == next_rule == '3.4':
                        assert direction == next_direction
                        pairs['follow, follow: same direction'] += 1
                    if (rule, next_rule) == ('3.4', '3.5'):
                        for grandchild in filter(None, next_children):
                            for third_rule, third_direction, _ in unchanged(grandchild):
                                assert third_rule == '3.4' and third_direction == (-direction[0], -direction[1])
                                pairs['follow, wait, follow: reversed'] += 1
    assert max(waits for _, waits in memo.values()) == 1
    result['stretch_with_unchanged_total'] = {
        'longest_in_white_moves': max(length for length, _ in memo.values()),
        'most_king_waits': 1, **pairs}

    # Why the king waits: where the queen would follow to.
    wait_reasons = Counter()
    for node, options in edges.items():
        if not any(o[3] == '3.5' for o in options):
            continue
        king, queen, black = nodes[node]
        side = sign(file_of(black) - file_of(queen)), sign(rank_of(black) - rank_of(queen))
        reasons = set()
        for target in range(64):
            if target == queen or not knight_distance(target, black):
                continue
            if (sign(file_of(black) - file_of(target)), sign(rank_of(black) - rank_of(target))) != side:
                continue
            if not (file_of(target) == file_of(queen) or rank_of(target) == rank_of(queen)
                    or abs(file_of(target) - file_of(queen)) == abs(rank_of(target) - rank_of(queen))):
                continue
            assert target == king or cage(king, target, black) is None
            reasons.add('our king stands on the square the queen would follow to' if target == king
                        else 'our king would be inside the new cage')
        reason, = reasons
        wait_reasons[reason] += 1
    result['positions_with_a_king_wait_by_reason'] = dict(wait_reasons)

    # The edge, the one-line cage and the three-by-three cage.
    inversions = one_line = 0
    smallest = Counter()
    for node, options in edges.items():
        king, queen, black = nodes[node]
        rules = {o[3] for o in options}
        if not rules & set(PHASE_THREE):
            continue
        if knight_distance(queen, black) and on_edge(queen) and not in_corner(black):
            assert rules <= {'3.2', '3.3'}, 'no inversion from the edge'
            inversions += 1
        current = cage(king, queen, black)
        for move, reply, child, rule in options:
            new_king, new_queen = after(nodes[node], move)
            files, ranks, corner = cage(new_king, new_queen, black)
            if current and current[:2] == (3, 3):
                if rule == '3.4':
                    assert on_lock(new_queen, corner)
                    smallest['the follow locks'] += 1
                elif child is not None:
                    assert rule == '3.5'
                    for next_move, _, _, next_rule in edges[child]:
                        assert next_rule == '3.4'
                        next_king, next_queen = after(nodes[child], next_move)
                        assert on_lock(next_queen, cage(next_king, next_queen, nodes[child][2])[2])
                        smallest['one king wait, then the follow locks'] += 1
            if (reply is not None and knight_distance(new_queen, black) and min(files, ranks) == 2
                    and not on_lock(new_queen, corner)):
                for next_move, _, _, next_rule in edges[child]:
                    next_king, next_queen = after(nodes[child], next_move)
                    next_cage = cage(next_king, next_queen, nodes[child][2])
                    assert next_rule == '3.4' and sum(next_cage[:2]) == files + ranks - 1
                one_line += 1
        assert current is None or sum(current[:2]) != 6 or current[:2] == (3, 3) or on_lock(queen, current[2])
    result['positions_queen_on_edge_at_knight_distance_all_inverting'] = inversions
    result['one_line_cage_replies_all_followed_with_total_falling_by_one'] = one_line
    result['three_by_three_cage'] = dict(smallest)

    # The whole of phase three.
    whole = {}

    def chase(node):
        if node not in whole:
            longest = waits = 0
            for _, _, child, rule in edges[node]:
                if rule in PHASE_THREE:
                    below = chase(child) if child is not None else (0, 0)
                    longest, waits = max(longest, 1 + below[0]), max(waits, (rule == '3.5') + below[1])
            whole[node] = longest, waits
        return whole[node]

    for node in list(edges):
        chase(node)
    result['whole_phase_three'] = {'longest_in_white_moves': max(v[0] for v in whole.values()),
                                   'most_king_waits': max(v[1] for v in whole.values())}
    return result


def half_board(path):
    nodes, roots, edges = read_graph(path, 'half')
    assert len(roots) == 175168
    reasons = Counter()
    for node in roots:
        if not {o[3] for o in edges[node]} & {'1.2', '1.3', '1.4'}:
            continue
        king, rook, black = nodes[node]

        def separates(target):
            return (min(rank_of(king), rank_of(black)) < rank_of(target) < max(rank_of(king), rank_of(black))
                    or min(file_of(king), file_of(black)) < file_of(target) < max(file_of(king), file_of(black)))

        def beside(first, second):
            return max(offsets(first, second)) == 1

        reachable = []
        for df, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            file_index, rank_index = file_of(rook) + df, rank_of(rook) + dr
            while 0 <= file_index < 8 and 0 <= rank_index < 8:
                target = rank_index * 8 + file_index
                if target in (king, black):
                    break
                reachable.append(target)
                file_index, rank_index = file_index + df, rank_index + dr
        separating = [target for target in reachable if separates(target)]
        assert all(beside(target, black) and not beside(target, king) for target in separating)
        reasons['the rook reaches a separating line, but only on a square Black attacks and our king does not guard'
                if separating else 'the rook cannot reach a separating line in one move'] += 1
    return {'legal_starts': len(roots), 'starts_needing_a_multi_step_build': sum(reasons.values()),
            'by_reason': dict(reasons)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('queen_graph', type=Path)
    parser.add_argument('half_graph', type=Path)
    args = parser.parse_args()
    results = {'runtime_source': source_digest()}
    for key, graph, measure in [('knight_follow', args.queen_graph, knight_follow),
                                ('half_board', args.half_graph, half_board)]:
        results[key] = measure(graph)
        with graph.open('rb') as stream:
            results[key]['graph_sha256'] = hashlib.file_digest(stream, 'sha256').hexdigest()
    print(json.dumps(results, indent=2))
