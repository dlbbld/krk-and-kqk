#!/usr/bin/env python3
"""Check the boards, the three game scores and the figures of the KRK quarter-board method book.

Written for the review of the book's HTML at d4305108. Every board with White
arrows is compared with the complete set of moves the program permits in that
position; boards with blue arrows are compared with Black's legal replies;
the scores are followed move by move through the program's graph; the green
and plum rings are compared with the squares the book's own text defines.

Run from the repository root:
    target/release/krk_daniel --quarter graph > /tmp/q-graph.tsv
    python3 tools/checks/krk_quarter_book_html_check.py \\
        docs/methods/book/krk-quarter-board-method-book.html /tmp/q-graph.tsv
"""
import collections, html, io, os, re, sys
import chess, chess.pgn
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from krk_quarter_book_procedure import cage, sq, F, R

nodes, edges, labels, by_fen, source = {}, collections.defaultdict(lambda: collections.defaultdict(dict)), {}, collections.defaultdict(list), '?'
for line in open(sys.argv[2]):
    p = line.rstrip('\n').split('\t')
    if p[0] == 'node':
        nodes[p[1]] = dict(root=p[2] == '1', value=int(p[4]), fen=p[5], memory=p[6])
        by_fen[p[5].split()[0]].append(p[1])
    elif p[0] == 'edge':
        edges[p[1]][p[3]][p[4]] = p[5]
        labels[(p[1], p[3])] = p[6]
    elif p[0] == 'source':
        source = p[1]
with open(sys.argv[1], encoding='utf-8') as book:
    text = book.read()
bad = 0


def report(ok, line):
    global bad
    bad += not ok
    print(('ok    ' if ok else 'DIFF  ') + line)


def board(pos, white=True):
    wk, r, bk = pos.split()
    b = chess.Board(None)
    for s, pc in ((wk, 'K'), (r, 'R'), (bk, 'k')):
        b.set_piece_at(chess.parse_square(s), chess.Piece.from_symbol(pc))
    b.turn = white
    return b


def start_node(b):
    return next(n for n in by_fen[b.board_fen()] if nodes[n]['root'])


print('source', source)
print('== boards')
white_boards = reply_boards = total = 0
for sec in re.split(r'(?=<section[^>]*id=")', text):
    name = re.search(r'id="([^"]+)"', sec[:200])
    name = name.group(1) if name else '-'
    for i, (fig, body) in enumerate(re.findall(r'<figure ([^>]*)>(.*?)</figure>', sec, re.S), 1):
        a = dict(re.findall(r'data-([a-z]+)="([^"]*)"', fig))
        if 'pos' not in a:
            continue
        total += 1
        tag = '%s board %d (%s)' % (name, i, a['pos'])
        wk, rk, bk = (chess.parse_square(s) for s in a['pos'].split())
        if a.get('moves'):
            b = board(a['pos'])
            shown = set(a['moves'].split())
            hits = [n for n in by_fen[b.board_fen()] if set(edges[n]) == shown]
            every = sorted({('/'.join(sorted({labels[(n, m)] for m in edges[n]})), ' '.join(sorted(edges[n]))) for n in by_fen[b.board_fen()]})
            white_boards += 1
            report(bool(hits), '%s: book shows %s; program %s' % (tag, ' '.join(sorted(shown)), '; '.join('[%s] %s' % e for e in every)))
            if 'rule' in a:
                expected = a['rule']
                hits = [n for n in hits if all(labels[n, m].split()[0] == expected for m in shown)]
                report(bool(hits), f'{tag}: the illustrated moves follow rule {expected}')
            caption = re.search(r'<figcaption>(.*?)</figcaption>', body, re.S)
            names = set(re.findall(r'<(?:b|em)>([^<]+)</(?:b|em)>', caption[1])) if caption else set()
            report(any(all(labels[n, m].split(' ', 1)[1] in names for m in shown) for n in hits),
                   f'{tag}: the caption names the White move’s rule')
        if a.get('replies'):
            b = board(a['pos'], white=False)
            reply_boards += 1
            report({m.uci() for m in b.legal_moves} == set(a['replies'].split()), '%s: the blue arrows are all legal replies' % tag)
        if a.get('turn') == 'mate':
            b = board(a['pos'], white=False)
            report(b.is_checkmate(), '%s: the position is mate' % tag)
            closed = {chess.parse_square(s) for s in a.get('closed', '').split()}
            ring = set(b.attacks(bk)) | {bk}
            report(closed == ring, '%s: the outlined squares are the king and all its neighbours' % tag)
        if a.get('control'):
            b = board(a['pos'], white=a.get('turn') != 'black' and a.get('turn') != 'mate')
            attacked = {s for s in chess.SQUARES if b.is_attacked_by(chess.WHITE, s)}
            report({chess.parse_square(s) for s in a['control'].split()} <= attacked, '%s: every amber control square is attacked by White' % tag)
        c = cage(wk, rk, bk)
        if 'candidate' in a:
            corner = chess.parse_square(a['candidate'])
            cx, cy = F(corner), R(corner)
            files = range(min(cx, F(rk)), max(cx, F(rk)) + 1)
            ranks = range(min(cy, R(rk)), max(cy, R(rk)) + 1)
            king_inside = F(wk) in files and R(wk) in ranks
            black_inside = F(bk) in files and R(bk) in ranks and F(bk) != F(rk) and R(bk) != R(rk)
            two_by_two = len(files) == 2 and len(ranks) == 2
            reason = {'king-inside': king_inside and not two_by_two,
                      'two-by-two': two_by_two and not king_inside}.get(a.get('example'), False)
            report(cx in (0, 7) and cy in (0, 7) and black_inside and c is None and reason,
                   f'{tag}: the outlined rectangle fails the cage test ({a.get("example")})')
        if a.get('corner'):
            sx, sy = (1 if F(bk) > F(rk) else -1), (1 if R(bk) > R(rk) else -1)
            towards = chess.square_name(sq(7 if sx > 0 else 0, 7 if sy > 0 else 0))
            small = c is None and abs(F(rk) - (7 if sx > 0 else 0)) == 1 and abs(R(rk) - (7 if sy > 0 else 0)) == 1
            report(towards == a['corner'] and (c is not None or small), '%s: the shaded rectangle points to %s%s' % (
                tag, a['corner'], '' if c else ' (two by two, not a valid cage)'))
        if a.get('targets'):
            want = {chess.square_name(sq(F(rk) + c['sx'], R(rk))), chess.square_name(sq(F(rk), R(rk) + c['sy']))}
            report(want == set(a['targets'].split()), '%s: the green rings are the two rook neighbours towards the corner' % tag)
        if a.get('locks') and c is not None:
            cx, cy = c['corner']
            want = {chess.square_name(sq(cx - 2 * c['sx'], cy - c['sy'])), chess.square_name(sq(cx - c['sx'], cy - 2 * c['sy']))}
            report(want == set(a['locks'].split()), '%s: the plum rings are the two knight squares from the corner' % tag)
print('boards: %d; with White arrows: %d; with Black replies: %d' % (total, white_boards, reply_boards))


def check_teaching_diagrams(chapter, game, event):
    figures = []
    for tag, body in re.findall(r'<figure ([^>]*)>(.*?)</figure>', chapter, re.S):
        figure = dict(re.findall(r'data-([a-z]+)="([^"]*)"', tag))
        title = re.search(r'<figcaption><b>([^<]+)</b>', body)
        figure['title'] = html.unescape(title[1]) if title else ''
        figures.append(figure)
    if event == 'file finish':
        # The comparison beside the final board starts with Black already in the corner.
        comparison = figures.pop() if figures and figures[-1].get('example') == 'corner-mate' else {}
        expected_comparison = dict(pos='c7 b6 a8', turn='white', corner='a8', locks='b6 c7',
                                   rule='5.F1', moves='b6a6', chosen='b6a6')
        report(all(comparison.get(key) == value for key, value in expected_comparison.items()),
               'file finish: the separate target cage shows direct mate from b6 with Black on a8')
    expected = []
    position = game.board()
    for move_node in game.mainline():
        move = move_node.move
        if position.turn == chess.WHITE:
            expected.append((position.board_fen(), 'white', move.uci(), move_node.comment))
        position.push(move)
    expected.append((position.board_fen(), 'mate', None, None))
    report(len(figures) == len(expected), f'{event}: one board per White move followed by the final position')
    for number, (figure, (fen, turn, chosen, comment)) in enumerate(zip(figures, expected), 1):
        matches = (board(figure['pos']).board_fen() == fen and figure.get('turn') == turn
                   and figure.get('chosen') == chosen)
        if chosen:
            matches = matches and chosen in figure.get('moves', '').split()
            report(comment.startswith(figure['title'] + '.'),
                   f'{event}: board {number} and the PGN use the same rule name')
        report(matches, f'{event}: board {number} matches the score and its played move')


print('== game scores')
for pre in re.finditer(r'<pre[^>]*>(.*?)</pre>', text, re.S):
    game = chess.pgn.read_game(io.StringIO(html.unescape(pre.group(1))))
    b = game.board()
    n, moves, longest = start_node(b), 0, True
    start_value = nodes[n]['value']
    node = game
    ev = game.headers['Event'].split(' - ')[-1]
    if ev in ('rank finish', 'file finish'):
        chapter = text[text.rindex('<article ', 0, pre.start()):pre.start()]
        check_teaching_diagrams(chapter, game, ev)
    while node.variations:
        node = node.variations[0]
        wm = node.move.uci()
        moves += 1
        permitted = wm in edges[n]
        report(permitted, '%s %d.%s is permitted (%s)' % (ev, moves, b.san(node.move), labels.get((n, wm), '-')))
        if not permitted:
            break
        name = labels[n, wm].split(' ', 1)[1]
        report(node.comment.startswith(name + '.'), f'{ev} {moves}.{b.san(node.move)} names {name}')
        b.push(node.move)
        if not node.variations:
            report(b.is_checkmate(), '%s: ends in mate after %d White moves; the start is worth %d' % (ev, moves, start_value))
            break
        best = max(nodes[t]['value'] for t in edges[n][wm].values() if t != '-')
        prev_n, prev_m = n, wm
        for var in node.variations[1:]:      # a variation on Black's move: the reply and White's answer
            reply, ans = var.move.uci(), var.variations[0].move.uci()
            reply_node = edges[n][wm][reply]
            report(ans in edges[reply_node], '%s: variation %d...%s %s is permitted' % (ev, moves, reply, ans))
            if ans in edges[reply_node]:
                name = labels[reply_node, ans].split(' ', 1)[1]
                report(var.variations[0].comment.startswith(name + '.'),
                       f'{ev}: the variation after {moves}...{reply} names {name}')
        nxt_node = node.variations[0]
        reply = nxt_node.move.uci()
        longest &= nodes[edges[n][wm][reply]]['value'] == best
        n_next = edges[n][wm][reply]
        b.push(nxt_node.move)
        node = nxt_node
        n = n_next
    if 'longest' in ev:
        report(longest and moves == start_value == 36, 'longest defence: every Black reply keeps the longest continuation; 36 moves')
    else:
        report(longest, '%s: Black chooses a longest defence against each White move shown' % ev)

print('== figures')
roots = [n for n, d in nodes.items() if d['root']]
vals = [nodes[n]['value'] for n in roots]
report(len(roots) == 175168 and max(vals) == 36 and round(sum(vals) / len(vals), 2) == 24.91,
       'starts %d, longest %d, mean %.4f (book: 175,168, 36, 24.91)' % (len(roots), max(vals), sum(vals) / len(vals)))
first = collections.Counter()
for n in roots:
    lab = sorted({labels[(n, m)] for m in edges[n]})
    first['/'.join(lab)] += 1
print('first job by the program\'s rule label:')
for k, v in sorted(first.items()):
    print('   %7d  %s' % (v, k))
for pos, claim in (('c3 b4 a3', 5), ('c3 d2 c1', 5)):
    v = nodes[start_node(board(pos))]['value']
    report(v == claim, '%s: the method mates within %d White moves (program: %d)' % (pos, claim, v))
print('\ndifferences:', bad)
sys.exit(bool(bad))
