#!/usr/bin/env python3
"""Coordinator recheck of the companion and explanation edits in a5b62ebe.

usage: check_fixes.py <half|quarter|follow> <author-graph.tsv> <repository>
Reads the author's exported graph and the edited PGNs. Chooses no move.
"""
import sys, re, collections, pathlib
import chess, chess.pgn

which, graph, repo = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
nodes, edges, roots = {}, collections.defaultdict(list), {}
for raw in open(graph):
    f = raw.rstrip('\n').split('\t')
    if f[0] == 'node':
        nodes[int(f[1])] = f[5]
        if f[2] == '1': roots[f[5].split()[0]] = int(f[1])
    elif f[0] == 'edge':
        edges[int(f[1])].append((f[3], f[4], None if f[5] == '-' else int(f[5]), f[6].split()[0].split('(')[0]))


def choices(n):
    out = collections.defaultdict(dict)
    for white, black, target, rule in edges[n]:
        out[(white, rule)][black] = target
    return out


def permitted(n):
    return ' '.join(sorted(f'{w}:{r}' for w, r in choices(n)))


def replay(name):
    """Replay the main line on the graph; return [(ply info)] and report label mismatches."""
    game = chess.pgn.read_game(open(repo / 'docs/methods/examples' / name, encoding='utf-8'))
    board = game.board(); n = roots[board.board_fen()]; out = []; bad = 0; node = game
    while node.variations:
        child = node.variations[0]; mv = child.move
        if board.turn == chess.WHITE:
            rule = re.search(r'%rule ([0-9A-Z.]+)', child.comment).group(1)
            ch = choices(n)
            ok = (mv.uci(), rule) in ch
            bad += not ok
            out.append(dict(no=board.fullmove_number, san=board.san(mv), rule=rule, ok=ok, node=n, before=board.copy(),
                            comment=child.comment, replies=ch.get((mv.uci(), rule), {})))
            pending = ch.get((mv.uci(), rule), {})
        else:
            n = pending.get(mv.uci())
        board.push(mv); node = child
    print(f'{name}: {len(out)} White moves, labels not in graph: {bad}, ends in mate: {board.is_checkmate()}')
    return out


def cages(b):
    wk, bk = b.king(chess.WHITE), b.king(chess.BLACK); r = next(iter(b.pieces(chess.ROOK, chess.WHITE)))
    between = lambda f: min(f(wk), f(bk)) < f(r) < max(f(wk), f(bk))
    return ('file ' if between(chess.square_file) else '') + ('rank' if between(chess.square_rank) else '')


def after_replies(step):
    for reply, target in sorted(step['replies'].items()):
        b = step['before'].copy(); b.push_san(step['san']); b.push_uci(reply)
        print(f'    reply {reply}: cages by geometry [{cages(b).strip()}]; then permitted {permitted(target)}')


if which == 'half':
    g = replay('krk-half-illustrated-corner.pgn')
    print('  corner game, after 2.Rc8:'); after_replies(g[1])
    g = replay('krk-half-illustrated-longest.pgn')
    print('  longest game, after 2.Rb1:'); after_replies(g[1])
    g = replay('krk-half-illustrated-interior-check.pgn')
    print('  interior-check game, after 1.Ra7+:')
    for reply, target in sorted(g[0]['replies'].items()):
        print(f'    reply {reply}: then permitted {permitted(target)}')

if which == 'quarter':
    for name in ['krk-quarter-illustrated-rank.pgn', 'krk-quarter-illustrated-file.pgn',
                 'krk-quarter-illustrated-b3.pgn', 'krk-quarter-illustrated-b4.pgn']:
        for s in replay(name):
            if s['rule'] not in ('4.R4', '4.F4'): continue
            b = s['before']; c = s['comment']
            lock = chess.parse_square(re.search(r'lock square,? (?:is )?([a-h][1-8])', c).group(1))
            k, r = b.king(chess.WHITE), next(iter(b.pieces(chess.ROOK, chess.WHITE)))
            line = chess.square_rank if s['rule'] == '4.R4' else chess.square_file
            branch = 1 if line(k) == line(lock) else 2 if line(k) == line(r) else 3
            says = ('branch 1 wording' if 'already shares' in c else 'branch 2 wording' if 'staying outside the valid quarter cage' in c
                    else 'branch 3 wording' if "onto the rook's rank" in c or "onto the rook's file" in c else 'OTHER WORDING')
            to = re.search(r', to ([a-h][1-8])\.', c)
            dest = b.parse_san(s['san']).to_square
            print(f"    {s['no']}.{s['san']} {s['rule']}: K{chess.square_name(k)} R{chess.square_name(r)} lock {chess.square_name(lock)}; "
                  f"rule branch {branch}; comment: {says}; named destination {'ok' if not to or chess.parse_square(to.group(1)) == dest else 'WRONG'}; "
                  f"graph permits {permitted(s['node'])}")

if which == 'follow':
    n = roots['8/8/1k6/8/Q7/8/8/K7']
    print('start Ka1, Qa4 against Kb6: permitted', permitted(n))
    ch = choices(n)
    n2 = ch[('a4c4', '3.3')]['b6a7']
    print('replies to 1.Qc4:', ' '.join(sorted(ch[('a4c4', '3.3')])))
    print('after 1.Qc4 Ka7:', nodes[n2].split()[0], 'permitted', permitted(n2))
    for mv in ('c4b5', 'c4c6'):
        for reply, target in sorted(choices(n2)[(mv, '3.4')].items()):
            print(f'  2.{mv} {reply}: then permitted {permitted(target) if target is not None else "(game over)"}')
