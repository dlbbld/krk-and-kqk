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
move, the manoeuvre step where both sides give one, the legal Black replies,
and whether the game ends. It contains no rule of any mating method.

Usage:
    review_paired_compare.py --selector FILE --piece R|Q --graph GRAPH.tsv --output RESULT.json
        [--states STATES.jsonl] [--differences DIFFERENCES.jsonl]

--states writes one record per paired state with both sides' permitted moves
and rule numbers; --differences writes every difference, not only the
examples kept in the result.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
import time

import chess

from review_checker import PIECES, load_selector, make_board, squares

EXAMPLES = 5


def rule_and_step(label):
    """'3.2(2) Shrink with rook' gives ('3.2', 2); '3.2 King to shrink target' gives ('3.2', None)."""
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


def compare(selector, piece, graph, states=None, differences=None):
    """Pair every state reached from every start and return the counts and the differences.

    states and differences are optional text streams: one JSON record per paired
    state, and one per difference.
    """
    began = time.time()
    headers, nodes, edges = read_graph(graph)
    count = defaultdict(int)
    examples = defaultdict(list)

    def differ(kind, author_node, memory, detail):
        count[kind] += 1
        record = {'kind': kind, 'board': nodes[author_node][1], 'author memory': nodes[author_node][2],
                  'selector memory': repr(memory), 'detail': detail}
        if differences is not None:
            differences.write(json.dumps(record) + '\n')
        if len(examples[kind]) < EXAMPLES:
            examples[kind].append({name: value for name, value in record.items() if name != 'kind'})

    seen, todo = set(), []
    for index, (root, fen, _) in nodes.items():
        if root:
            board = chess.Board(fen)
            pair = (index, squares(board, piece) + (selector.start_memory(board),))
            seen.add(pair)
            todo.append(pair)
    count['starts paired'] = len(todo)
    decided = {}
    while todo:
        author_node, key = todo.pop()
        wk, wp, bk, memory = key
        board = make_board(wk, wp, bk, piece)
        if board.board_fen() != nodes[author_node][1].split()[0]:
            raise ValueError('paired states with different boards: the walk is wrong')
        if key not in decided:
            decided[key] = selector.decide(board, memory)
        result = decided[key]
        if isinstance(result, dict) and 'options' in result:
            result = result['options']
        if isinstance(result, dict):
            differ('selector reports a gap', author_node, memory, str(result))
            continue
        author = defaultdict(list)
        for white, label, replies in edges[author_node].values():
            author[white].append((rule_and_step(label), replies))
        mine = defaultdict(list)
        for option in result:
            mine[option['move']].append(option)
        count['White move sets compared'] += 1
        if states is not None:
            states.write(json.dumps({
                'board': nodes[author_node][1], 'author memory': nodes[author_node][2], 'selector memory': repr(memory),
                'author moves': sorted(f'{move}:{rule}' for move, entries in author.items() for (rule, _), _ in entries),
                'selector moves': sorted(f"{move}:{option['rule']}" for move, options in mine.items() for option in options),
            }) + '\n')
        if set(author) != set(mine):
            differ('White move sets that differ', author_node, memory,
                   f"author {' '.join(sorted(author))} | selector {' '.join(sorted(mine))}")
        for move in set(author) & set(mine):
            count['shared moves compared for rule number'] += 1
            author_rules = sorted({rule for (rule, _), _ in author[move]})
            my_rules = sorted({str(option['rule']) for option in mine[move]})
            same_rules = author_rules == my_rules
            if not same_rules:
                differ('rule numbers that differ on a shared move', author_node, memory,
                       f'{move}: author {author_rules} | selector {my_rules}')
            # Pair the continuations of this move: by rule number, or directly when each side has one.
            if len(author[move]) == 1 and len(mine[move]) == 1:
                couples = [(author[move][0], mine[move][0])]
            else:
                couples = []
                for rule in sorted(set(author_rules) & set(my_rules)):
                    theirs = [entry for entry in author[move] if entry[0][0] == rule]
                    ours = [option for option in mine[move] if str(option['rule']) == rule]
                    if len(theirs) == 1 and len(ours) == 1:
                        couples.append((theirs[0], ours[0]))
                    else:
                        differ('one move under one rule with several continuations (not paired)', author_node, memory,
                               f'{move} {rule}: author {len(theirs)}, selector {len(ours)}')
            for ((rule, author_step), replies), option in couples:
                count['shared moves compared for manoeuvre step'] += 1
                if same_rules and (author_step or 1) != (option.get('step') or 1):
                    differ('manoeuvre steps that differ', author_node, memory,
                           f"{move} {rule}: author step {author_step} | selector step {option.get('step')}")
                after = board.copy(stack=False)
                after.push(chess.Move.from_uci(move))
                legal = {reply.uci() for reply in after.legal_moves}
                count['Black reply sets compared'] += 1
                author_replies = set(replies) - {'-'}
                if ('-' in replies) != (not legal) or author_replies != legal:
                    differ('Black reply sets or game endings that differ', author_node, memory,
                           f"{move}: author {' '.join(sorted(replies))} | chess {' '.join(sorted(legal)) or 'none'}")
                    continue
                if not legal and option['expect'] == 'reply':
                    differ('game ends where the selector expects a reply', author_node, memory, f'{move} {rule}')
                nwk, nwp, _ = squares(after, piece)
                for reply in legal:
                    target = replies[reply]
                    to = chess.parse_square(reply[2:4])
                    if target is None or to == nwp:
                        differ('reply without a successor', author_node, memory, f'{move} {reply}')
                        continue
                    child = (target, (nwk, nwp, to, selector.after_reply(make_board(nwk, nwp, to, piece), option['token'])))
                    count['successors paired'] += 1
                    if child not in seen:
                        seen.add(child)
                        todo.append(child)
    kinds = ('selector reports a gap', 'White move sets that differ', 'rule numbers that differ on a shared move',
             'one move under one rule with several continuations (not paired)', 'manoeuvre steps that differ',
             'Black reply sets or game endings that differ', 'game ends where the selector expects a reply',
             'reply without a successor')
    return {
        'graph': {'source': headers.get('source'), 'method': headers.get('method'), 'nodes': len(nodes)},
        'compared': {name: count[name] for name in ('starts paired', 'White move sets compared',
                                                    'shared moves compared for rule number',
                                                    'shared moves compared for manoeuvre step',
                                                    'Black reply sets compared', 'successors paired')},
        'paired states': len(seen),
        'author nodes paired': len({a for a, _ in seen}),
        'author nodes not reached by pairing': len(nodes) - len({a for a, _ in seen}),
        'selector states paired': len({k for _, k in seen}),
        'differences': {name: count[name] for name in kinds},
        'examples': {name: examples[name] for name in kinds if examples[name]},
        'complete equivalence on every paired state': not any(count[name] for name in kinds),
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
    args = parser.parse_args()
    streams = [open(path, 'w') if path else None for path in (args.states, args.differences)]
    result = {'program': 'tools/review_paired_compare.py',
              'program_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'selector': str(args.selector),
              'selector_sha256': hashlib.sha256(Path(args.selector).read_bytes()).hexdigest(),
              **compare(load_selector(args.selector), PIECES[args.piece], args.graph, *streams)}
    for stream in streams:
        if stream:
            stream.close()
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    return 0 if result['complete equivalence on every paired state'] else 1


if __name__ == '__main__':
    sys.exit(main())
