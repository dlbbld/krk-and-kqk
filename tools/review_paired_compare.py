#!/usr/bin/env python3
"""State-by-state comparison of a frozen selector with the author's exported graph.

Used by the instruction-first review after the blind result is frozen
(docs/instruction-litmus-test.md). The coordinator runs it; the reviewer does
not write a comparing program.

The two sides remember differently, so states are paired by play, not by
memory layout: every start is paired with the author's node for that start;
from a paired state, the same White move followed by the same Black reply
leads to the next paired state on both sides. At every paired state the
program compares the permitted White moves, the rule number of each shared
move, the manoeuvre step, the legal Black replies, the stated ending and
whether the game ends. It contains no rule of any mating method.

Where one side or both give several continuations for the same move under
the same rule, the continuations are paired by what follows from them, in
any order and whatever each side remembers: each continuation of one side
needs a continuation of the other side from which all later play is equal.

The verdict "complete equivalence" requires more than no difference: at least
one start paired, every node of the author's graph paired, and, when the
starts are checked, the graph's starts equal to the expected starts. The
result states which of these were established.

Usage:
    review_paired_compare.py --selector FILE --piece R|Q --graph GRAPH.tsv --output RESULT.json
        [--blind-summary SUMMARY.json] [--max-work N]
        [--states STATES.jsonl] [--differences DIFFERENCES.jsonl] [--starts FILE]

--states writes one record per paired state with both sides' permitted moves
and rule numbers; --differences writes every difference, not only the
examples kept in the result. The graph's starts are compared with every legal
start, or with the FENs in --starts. Exit 0 means equivalence, exit 1 a
completed comparison without equivalence. An incomplete blind run or an
exhausted comparison budget produces an inconclusive JSON result and exit 2.
Each forward pair, uncached recursive pair and alternative match costs one unit.
"""
from contextlib import ExitStack
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
import time

import chess

from review_checker import (PIECES, SELECTOR_EXCEPTION, SelectorFailure, all_starts, call_selector,
                            load_selector, make_board, read_starts, squares)

EXAMPLES = 5


def rule_and_step(label):
    """'3.2(2) Shrink with rook' gives ('3.2', 2); '3.1 Shrink' gives ('3.1', None)."""
    word = label.split()[0]
    match = re.fullmatch(r'(.*)\((\d+)\)', word)
    return (match.group(1), int(match.group(2))) if match else (word, None)


def read_graph(path):
    headers, nodes, edges = {}, {}, defaultdict(lambda: defaultdict(lambda: [None, None, {}]))
    with open(path) as stream:
        for raw in stream:
            fields = raw.rstrip('\n').split('\t')
            if fields[0] == 'node':
                _, index, root, failed, value, fen, memory = fields
                nodes[int(index)] = (root == '1', fen, memory)
            elif fields[0] == 'edge':
                _, parent, choice, white, black, target, label = fields
                entry = edges[int(parent)][int(choice)]
                entry[0], entry[1] = white, label
                entry[2][black] = None if target == '-' else int(target)
            elif len(fields) == 2:
                headers[fields[0]] = fields[1]
    return headers, nodes, edges


KINDS = ('expected starts missing from the graph', 'starts of the graph that are not expected',
         SELECTOR_EXCEPTION, 'selector reports a gap', 'selector result that cannot be read',
         'White move sets that differ', 'rule numbers that differ on a shared move',
         'continuations of one move under one rule that differ', 'manoeuvre steps that differ',
         'Black reply sets or game endings that differ', 'game ends where the selector expects a reply',
         'selector states mate where the game continues', 'selector states mate at stalemate', 'reply without a successor')


DEFAULT_MAX_WORK = 1_000_000


class ComparisonLimit(Exception):
    """The coordinator's comparison budget was exhausted."""


def inconclusive(reason):
    return {'comparison complete': False, 'reason': reason,
            'complete equivalence on every paired state': False}


def compare(selector, piece, graph, states=None, differences=None, starts=None, max_work=DEFAULT_MAX_WORK):
    """Return an explicit inconclusive result if the traversal exceeds max_work."""
    remaining = max_work

    def reserve(amount=1):
        nonlocal remaining
        if amount > remaining:
            raise ComparisonLimit(f'comparison work limit {max_work} exceeded')
        remaining -= amount

    try:
        return _compare(selector, piece, graph, states, differences, starts, reserve)
    except ComparisonLimit as error:
        return inconclusive(str(error))


def _compare(selector, piece, graph, states, differences, starts, reserve):
    """Pair every state reached from every start and return the counts and the differences.

    states and differences are optional text streams: one JSON record per paired
    state, and one per difference. starts are the expected starts as (white king,
    piece, black king) squares; without them the graph's own starts are taken
    and the result says that they were not checked.
    """
    began = time.time()
    headers, nodes, edges = read_graph(graph)
    count = defaultdict(int)
    examples = defaultdict(list)

    def record(kind, fields):
        count[kind] += 1
        if differences is not None:
            differences.write(json.dumps({'kind': kind, **fields}) + '\n')
        if len(examples[kind]) < EXAMPLES:
            examples[kind].append(fields)

    exception_pairs = set()

    def differ(kind, pair, detail):
        if kind == SELECTOR_EXCEPTION:
            # The same pair can be reached by forward play and by several trial matches.
            if pair in exception_pairs:
                return
            exception_pairs.add(pair)
        author_node, key = pair
        record(kind, {'board': nodes[author_node][1], 'author memory': nodes[author_node][2],
                      'selector memory': repr(key[3]), 'detail': detail})

    decided, authors = {}, {}

    def selector_moves(key):
        """('gap' or 'unreadable', text) or ('moves', {move: [option, ...]}) for one selector state."""
        if key not in decided:
            memory = key[3]
            result = (memory if isinstance(memory, SelectorFailure)
                      else call_selector(selector, 'decide', make_board(*key[:3], piece), memory))
            if isinstance(result, SelectorFailure):
                decided[key] = ('exception', result.detail)
                return decided[key]
            if isinstance(result, dict) and 'options' in result:
                result = result['options']
            if isinstance(result, dict):
                decided[key] = ('gap', str(result))
            else:
                try:
                    mine = defaultdict(list)
                    for option in result:
                        if option['expect'] not in ('reply', 'mate', 'either'):
                            raise ValueError(f"expect={option['expect']!r}")
                        if 'token' not in option or 'rule' not in option:
                            raise KeyError('token or rule')
                        mine[chess.Move.from_uci(option['move']).uci()].append(option)
                    decided[key] = ('moves', mine)
                except (KeyError, ValueError, TypeError) as error:
                    decided[key] = ('unreadable', repr(error))
        return decided[key]

    def author_moves(author_node):
        if author_node not in authors:
            author = defaultdict(list)
            for white, label, replies in edges[author_node].values():
                author[white].append((rule_and_step(label), replies))
            authors[author_node] = author
        return authors[author_node]

    def examine(pair):
        """What differs at this pair itself, and which continuations to follow.

        Returns (differences, couples, groups, trace). A couple is (move, author
        entry, selector option). A group is (move, rule, author entries, selector
        options) with several continuations on at least one side.
        """
        author_node, key = pair
        if make_board(*key[:3], piece).board_fen() != nodes[author_node][1].split()[0]:
            raise ValueError('paired states with different boards: the walk is wrong')
        trace = {'board': nodes[author_node][1], 'author memory': nodes[author_node][2], 'selector memory': repr(key[3])}
        author = author_moves(author_node)
        trace['author moves'] = sorted(f'{move}:{rule}' for move, entries in author.items() for (rule, _), _ in entries)
        what, mine = selector_moves(key)
        if what != 'moves':
            trace['selector ' + what] = mine
            kind = {'exception': SELECTOR_EXCEPTION, 'gap': 'selector reports a gap',
                    'unreadable': 'selector result that cannot be read'}[what]
            return [(kind, mine)], [], [], trace
        trace['selector moves'] = sorted(f"{move}:{option['rule']}" for move, options in mine.items() for option in options)
        found, couples, groups = [], [], []
        if set(author) != set(mine):
            found.append(('White move sets that differ',
                          f"author {' '.join(sorted(author))} | selector {' '.join(sorted(mine))}"))
        for move in sorted(set(author) & set(mine)):
            author_rules = sorted({rule for (rule, _), _ in author[move]})
            my_rules = sorted({str(option['rule']) for option in mine[move]})
            if author_rules != my_rules:
                found.append(('rule numbers that differ on a shared move',
                              f'{move}: author {author_rules} | selector {my_rules}'))
            # Pair the continuations of this move: directly when each side has one, else by rule number.
            if len(author[move]) == 1 and len(mine[move]) == 1:
                couples.append((move, author[move][0], mine[move][0]))
                continue
            for rule in sorted(set(author_rules) & set(my_rules)):
                theirs = [entry for entry in author[move] if entry[0][0] == rule]
                ours = [option for option in mine[move] if str(option['rule']) == rule]
                if len(theirs) == 1 and len(ours) == 1:
                    couples.append((move, theirs[0], ours[0]))
                else:
                    groups.append((move, rule, theirs, ours))
        return found, couples, groups, trace

    def follow(pair, move, entry, option):
        """Differences of one continuation of a move, and the pairs after every Black reply."""
        key = pair[1]
        (rule, author_step), replies = entry
        found = []
        step = option.get('step')
        if isinstance(step, str) and step.isdigit():
            step = int(step)
        if rule == str(option['rule']) and author_step != step:
            # A step the author numbers and the selector omits is a difference, and the reverse.
            found.append(('manoeuvre steps that differ', f'{move} {rule}: author step {author_step} | selector step {step}'))
        after = make_board(*key[:3], piece)
        after.push(chess.Move.from_uci(move))
        legal = {reply.uci() for reply in after.legal_moves}
        if ('-' in replies) != (not legal) or set(replies) - {'-'} != legal:
            found.append(('Black reply sets or game endings that differ',
                          f"{move}: author {' '.join(sorted(replies))} | chess {' '.join(sorted(legal)) or 'none'}"))
            return found, []
        if not legal:
            if option['expect'] == 'reply':
                found.append(('game ends where the selector expects a reply', f'{move} {rule}'))
            elif option['expect'] == 'mate' and not after.is_check():
                found.append(('selector states mate at stalemate', f'{move} {rule}'))
            return found, []
        if option['expect'] == 'mate':
            found.append(('selector states mate where the game continues',
                          f"{move} {rule}: Black can play {' '.join(sorted(legal))}"))
            return found, []
        nwk, nwp, _ = squares(after, piece)
        children = []
        for reply in sorted(legal):
            target, to = replies[reply], chess.parse_square(reply[2:4])
            if target is None or to == nwp:
                found.append(('reply without a successor', f'{move} {reply}'))
                continue
            memory = call_selector(selector, 'after_reply', make_board(nwk, nwp, to, piece), option['token'])
            child = (target, (nwk, nwp, to, memory))
            if isinstance(memory, SelectorFailure):
                # A trial match may stop before visiting this child.
                differ(SELECTOR_EXCEPTION, child, memory.detail)
            children.append(child)
        return found, children

    verdict, open_pairs = {}, set()

    def same(pair):
        """All play from this pair is equal on both sides. Used to pair several continuations of one move."""
        if pair in verdict:
            return verdict[pair]
        if pair in open_pairs:
            return False  # Only if the author's graph returns to a state; then nothing is certified.
        reserve()
        open_pairs.add(pair)
        found, couples, groups, _ = examine(pair)
        for kind, detail in found:
            if kind == SELECTOR_EXCEPTION:
                differ(kind, pair, detail)
        equal = not found and all(same_after(pair, move, entry, option) for move, entry, option in couples)
        for move, _, theirs, ours in groups if equal else ():
            table = continuation_table(pair, move, theirs, ours)
            if not all(any(row) for row in table) or not all(any(column) for column in zip(*table)):
                equal = False
                break
        open_pairs.discard(pair)
        verdict[pair] = equal
        return equal

    def same_after(pair, move, entry, option):
        found, children = follow(pair, move, entry, option)
        return not found and all(same(child) for child in children)

    def continuation_table(pair, move, theirs, ours):
        reserve(len(theirs) * len(ours))
        return [[same_after(pair, move, entry, option) for option in ours] for entry in theirs]

    roots = {}
    for index, (root, fen, _) in nodes.items():
        if root:
            roots[squares(chess.Board(fen), piece)] = (index, fen)
    if starts is not None:
        expected = set(starts)
        for place in sorted(expected - set(roots)):
            record('expected starts missing from the graph', {'board': make_board(*place, piece).fen()})
        for place in sorted(set(roots) - expected):
            record('starts of the graph that are not expected', {'board': roots[place][1]})
    seen, todo = set(), []
    reserve(len(roots))
    for index, fen in roots.values():
        board = chess.Board(fen)
        pair = (index, squares(board, piece) + (call_selector(selector, 'start_memory', board),))
        seen.add(pair)
        todo.append(pair)
    count['starts paired'] = len(todo)

    def push(children):
        count['successors paired'] += len(children)
        for child in children:
            if child not in seen:
                reserve()
                seen.add(child)
                todo.append(child)

    sys.setrecursionlimit(max(sys.getrecursionlimit(), 20000))
    while todo:
        pair = todo.pop()
        found, couples, groups, trace = examine(pair)
        if states is not None:
            states.write(json.dumps(trace) + '\n')
        for kind, detail in found:
            differ(kind, pair, detail)
        if 'selector moves' not in trace:
            continue
        count['White move sets compared'] += 1
        count['shared moves compared for rule number'] += len(set(author_moves(pair[0])) & set(selector_moves(pair[1])[1]))
        for move, entry, option in couples:
            count['shared moves compared for manoeuvre step'] += 1
            count['Black reply sets compared'] += 1
            found, children = follow(pair, move, entry, option)
            for kind, detail in found:
                differ(kind, pair, detail)
            push(children)
        for move, rule, theirs, ours in groups:
            count['moves with several continuations under one rule'] += 1
            table = continuation_table(pair, move, theirs, ours)
            for entry, row in zip(theirs, table):
                for option, equal in zip(ours, row):
                    if equal:
                        count['shared moves compared for manoeuvre step'] += 1
                        count['Black reply sets compared'] += 1
                        push(follow(pair, move, entry, option)[1])
            alone = (sum(not any(row) for row in table), sum(not any(column) for column in zip(*table)))
            if any(alone):
                differ('continuations of one move under one rule that differ', pair,
                       f'{move} {rule}: author has {len(theirs)}, of which {alone[0]} without an equal selector '
                       f'continuation; selector has {len(ours)}, of which {alone[1]} without an equal author continuation')
    paired_nodes = {a for a, _ in seen}
    no_difference = not any(count[name] for name in KINDS)
    every_node = len(paired_nodes) == len(nodes)
    return {
        'comparison complete': True,
        'graph': {'source': headers.get('source'), 'method': headers.get('method'), 'nodes': len(nodes)},
        'compared': {name: count[name] for name in ('starts paired', 'White move sets compared',
                                                    'shared moves compared for rule number',
                                                    'shared moves compared for manoeuvre step',
                                                    'Black reply sets compared', 'successors paired',
                                                    'moves with several continuations under one rule')},
        'paired states': len(seen),
        'author nodes paired': len(paired_nodes),
        'author nodes not reached by pairing': len(nodes) - len(paired_nodes),
        'selector states paired': len({k for _, k in seen}),
        'differences': {name: count[name] for name in KINDS},
        'examples': {name: examples[name] for name in KINDS if examples[name]},
        'established': {
            'no difference on any paired state': no_difference,
            'at least one start paired': bool(count['starts paired']),
            'every node of the author graph paired': every_node,
            'starts of the graph equal the expected starts': None if starts is None else not (
                count['expected starts missing from the graph'] or count['starts of the graph that are not expected']),
            'expected starts': None if starts is None else len(set(starts)),
        },
        # No difference alone is not enough: nothing paired, or author nodes left out, certifies nothing.
        'complete equivalence on every paired state': no_difference and bool(count['starts paired']) and every_node,
        'seconds': round(time.time() - began, 1),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--selector', required=True)
    parser.add_argument('--piece', choices=sorted(PIECES), required=True)
    parser.add_argument('--graph', required=True)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--states', type=Path)
    parser.add_argument('--differences', type=Path)
    parser.add_argument('--starts', help='expected starts, one White-to-move FEN per line; default: every legal start')
    parser.add_argument('--blind-summary', type=Path, help='require a complete blind run of this selector and piece')
    parser.add_argument('--max-work', type=int, default=DEFAULT_MAX_WORK,
                        help='bound forward pairs, recursive pair checks and alternative matches (default %(default)s)')
    args = parser.parse_args()
    if args.max_work < 1:
        parser.error('--max-work must be positive')
    piece = PIECES[args.piece]
    result = {'program': 'tools/review_paired_compare.py',
              'program_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'selector': str(args.selector),
              'selector_sha256': hashlib.sha256(Path(args.selector).read_bytes()).hexdigest(),
              'max_work': args.max_work}
    reason = None
    if args.blind_summary:
        blind = json.loads(args.blind_summary.read_text())
        if blind.get('selector_sha256') != result['selector_sha256'] or blind.get('piece') != args.piece:
            reason = 'blind summary does not match the selector and piece'
        elif blind.get('exploration complete') is not True:
            reason = 'blind exploration incomplete'
    with ExitStack() as stack:
        streams = [stack.enter_context(path.open('w')) if path else None
                   for path in (args.states, args.differences)]
        if reason:
            result.update(inconclusive(reason))
        else:
            starts = list(read_starts(args.starts, piece) if args.starts else all_starts(piece))
            result.update(compare(load_selector(args.selector), piece, args.graph, *streams,
                                  starts=starts, max_work=args.max_work))
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    if not result['comparison complete']:
        return 2
    return 0 if result['complete equivalence on every paired state'] else 1


if __name__ == '__main__':
    sys.exit(main())
