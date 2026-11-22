#!/usr/bin/env python3
"""Check the boards, the two game scores and the figures of the Knight Follow method book.

Written for the review of the book's HTML at 22b86bd7; rerun on d4305108. Every board with White
arrows is compared with the complete set of moves the program permits in that
position; boards with blue arrows are compared with Black's legal replies;
both scores are followed move by move through the program's graph.

Run from the repository root:
    target/release/kqk_daniel --knight-follow graph > /tmp/kf-graph.tsv
    python3 review-process/review/kqk_knight_follow_book_html_check.py \\
        docs/methods/illustrated/kqk-knight-follow-method-book.html /tmp/kf-graph.tsv
"""
import collections, html, io, re, sys
import chess, chess.pgn

nodes, edges, labels, by_fen, source = {}, collections.defaultdict(lambda: collections.defaultdict(dict)), {}, collections.defaultdict(list), '?'
for line in open(sys.argv[2]):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'node':
        nodes[p[1]] = dict(root=p[2] == '1', value=int(p[4]), fen=p[5], phase=p[6].split('phase: ')[1].split(' ')[0])
        by_fen[p[5].split()[0]].append(p[1])
    elif p[0] == 'edge':
        edges[p[1]][p[3]][p[4]] = p[5]
        labels[(p[1], p[3])] = p[6]
    elif p[0] == 'source':
        source = p[1]
text = open(sys.argv[1]).read()
bad = 0


def report(ok, line):
    global bad
    bad += not ok
    print(('ok    ' if ok else 'DIFF  ') + line)


def board(pos, white=True):
    wk, q, bk = pos.split()
    b = chess.Board(None)
    for sq, pc in ((wk, 'K'), (q, 'Q'), (bk, 'k')):
        b.set_piece_at(chess.parse_square(sq), chess.Piece.from_symbol(pc))
    b.turn = white
    return b


print('source', source)
print('== boards')
white_boards = reply_boards = 0
for sec in re.split(r'(?=<(?:section|article)[^>]*(?:id|aria-labelledby)=")', text):
    name = re.search(r'(?:id|aria-labelledby)="([^"]+)"', sec[:200])
    name = name.group(1) if name else '-'
    for i, fig in enumerate(re.findall(r'<figure ([^>]*)>', sec), 1):
        a = dict(re.findall(r'data-([a-z]+)="([^"]*)"', fig))
        if 'pos' not in a:
            continue
        tag = '%s board %d (%s)' % (name, i, a['pos'])
        if a.get('moves'):
            b = board(a['pos'])
            shown = set(a['moves'].split())
            hits = [n for n in by_fen[b.board_fen()] if set(edges[n]) == shown]
            every = sorted({(nodes[n]['phase'], ' '.join(sorted(edges[n]))) for n in by_fen[b.board_fen()]})
            white_boards += 1
            report(bool(hits), '%s: book shows %s; program %s' % (tag, ' '.join(sorted(shown)),
                   '; '.join('%s [%s] %s' % (ph, '/'.join(sorted({labels[(n, m)] for n in by_fen[b.board_fen()] if nodes[n]['phase'] == ph for m in edges[n]})), mv) for ph, mv in every)))
            if a.get('chosen'):
                report(a['chosen'] in shown, '%s: the chosen move %s is one of the arrows' % (tag, a['chosen']))
        if a.get('replies'):
            b = board(a['pos'], white=False)
            reply_boards += 1
            report({m.uci() for m in b.legal_moves} == set(a['replies'].split()), '%s: the blue arrows are all legal replies' % tag)
        if a.get('turn') == 'mate':
            b = board(a['pos'], white=False)
            report(b.is_checkmate(), '%s: the position is mate' % tag)
        if a.get('locks'):
            b = board(a['pos'])
            lock = a['locks'].split()[0]
            moved = {m[2:] for m in a.get('moves', '').split()}
            report(lock == a['pos'].split()[1] or lock in moved, '%s: the first ring is the queen square or the square she moves to' % tag)
print('boards with White arrows: %d; boards with Black replies: %d' % (white_boards, reply_boards))

print('== game scores')
for pre in re.findall(r'<pre>(.*?)</pre>', text, re.S):
    game = chess.pgn.read_game(io.StringIO(html.unescape(pre)))
    b = game.board()
    roots = [n for n in by_fen[b.board_fen()] if nodes[n]['root']]
    assert len(roots) == 1
    n, moves, lab, drop, longest = roots[0], 0, [], True, True
    start_value = nodes[n]['value']
    node = game
    while node.variations:
        node = node.variations[0]
        wm = node.move.uci()
        moves += 1
        permitted = wm in edges[n]
        report(permitted, '%s %d.%s is permitted (%s) "%s"' % (game.headers['Event'][:30], moves, b.san(node.move), labels.get((n, wm), '-'), node.comment.strip()))
        if not permitted:
            break
        b.push(node.move)
        if not node.variations:
            report(b.is_checkmate(), 'the score ends in mate after %d White moves; the start is worth %d' % (moves, start_value))
            break
        node = node.variations[0]
        reply = node.move.uci()
        b.push(node.move)
        best = max(nodes[t]['value'] for t in edges[n][wm].values() if t != '-')
        nxt = edges[n][wm][reply]
        longest &= nodes[nxt]['value'] == best and nodes[nxt]['value'] == nodes[n]['value'] - 1
        n = nxt
    if 'longest' in game.headers['Event']:
        report(longest and moves == start_value == 32, 'longest defence: every White choice and Black reply keeps the longest continuation; 32 moves')

print('== figures')
roots = [d['value'] for d in nodes.values() if d['root']]
report(len(roots) == 144508 and max(roots) == 32 and round(sum(roots) / len(roots), 2) == 14.73,
       'starts %d, longest %d, mean %.4f (book: 144,508, 32, 14.73)' % (len(roots), max(roots), sum(roots) / len(roots)))
b = board('b6 d7 a8')
got = sorted((nodes[n]['root'], nodes[n]['phase'], labels[(n, 'd7b7')]) for n in by_fen[b.board_fen()] if 'd7b7' in edges[n])
report(any(r and l.startswith('2.1') for r, ph, l in got) and any(l.startswith('4.2') for r, ph, l in got),
       'Kb6 Qd7 Ka8: Qb7# as the shrink from a fresh start and as the mate in the finish %s' % got)
for wrong in ('c4b3', 'c4c2'):
    b = board('e5 c4 a1')
    b.push_uci(wrong)
    report(b.is_stalemate(), 'Ke5 Qc4 Ka1: %s would be stalemate' % wrong)
b = board('b6 c7 a8', white=False)
report(b.is_stalemate(), 'Kb6 Qc7 Ka8 with Black to move is stalemate (the six-square shape)')
print('\ndifferences:', bad)
