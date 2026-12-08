#!/usr/bin/env python3
"""Check the boards, the two game scores and the figures of the Knight Follow method book.

Written for the review of the book's HTML at 22b86bd7 and brought up to the
edition at fe3e240d (corner mate first, 31 moves). Every board with White
arrows is compared with the complete set of moves the program permits in that
position; boards with blue arrows are compared with Black's legal replies;
both scores are followed move by move through the program's graph; the
figures printed in the book are compared with the graph's.

The four boards under "Why is the inversion necessary?" show play with the
two edge inversions left out, which the adopted method never plays. They are
checked as one line instead: every move is legal and the fourth reply
restores the first board. The count of starts quoted there comes from a
patched build and is not checked here.

Run from the repository root:
    target/release/kqk_daniel --knight-follow graph > /tmp/kf-graph.tsv
    python3 tools/checks/kqk_knight_follow_book_html_check.py \\
        docs/methods/book/kqk-knight-follow-method-book.html /tmp/kf-graph.tsv
"""
import collections, html, io, re, sys
from pathlib import Path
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


NO_INVERSION = re.search(r'<aside[^>]*id="why-invert".*?</aside>', text, re.S)

print('source', source)
print('== boards')
white_boards = reply_boards = 0
wrong_outlines = []
for sec in re.split(r'(?=<(?:section|article)[^>]*(?:id|aria-labelledby)=")', text):
    name = re.search(r'(?:id|aria-labelledby)="([^"]+)"', sec[:200])
    name = name.group(1) if name else '-'
    for i, fig in enumerate(re.finditer(r'<figure ([^>]*)>', sec), 1):
        a = dict(re.findall(r'data-([a-z]+)="([^"]*)"', fig.group(1)))
        if 'pos' not in a:
            continue
        tag = '%s board %d (%s)' % (name, i, a['pos'])
        _, queen, black = map(chess.parse_square, a['pos'].split())
        distance = bool(chess.BB_KNIGHT_ATTACKS[black] & chess.BB_SQUARES[queen])
        question = sec.startswith('<a class="exercise-number" id="q', fig.end())
        if ('data-at-knight' in fig.group(1)) != (distance and not question):
            wrong_outlines.append(tag)
        if NO_INVERSION and NO_INVERSION.start() <= text.index(sec) + fig.start() < NO_INVERSION.end():
            continue    # checked as one line below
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
            queen = a['pos'].split()[1]
            lock, *support = a['locks'].split()
            moved = {m[2:] for m in a.get('moves', '').split()}
            report(lock == queen or lock in moved, '%s: the first ring is the queen square or the square she moves to' % tag)
            # Both rings are always shown: the queen's lock (Q) and our king's support mating square (K).
            expected = {'a1': 'c3', 'a8': 'c6', 'h1': 'f3', 'h8': 'f6'}.get(a.get('corner'))
            report(support == [expected], '%s: the second ring is the support mating square of this corner' % tag)
print('boards with White arrows: %d; boards with Black replies: %d' % (white_boards, reply_boards))
report(not wrong_outlines, 'queen outlines match knight distance outside the practice questions'
       + (': ' + ', '.join(wrong_outlines) if wrong_outlines else ''))

print('== captions')
# In the phase lessons and the complete game, a board that shows White playing a method move
# names that move's rule as one link: in a lesson to the rule quoted there, in the game to the
# rule in the playing instructions. Other boards there, including the line without the
# inversions, have descriptive headings.
RULE_CHAPTERS = {'corner-mate', 'build', 'approach', 'follow', 'finish', 'game', 'chapter-longest',
                 None, 'why-the-method-works', 'test'}  # None: the opening with the four example positions
# The complete game and the practice answers link to the playing instructions; every other board to the lesson.
GUIDE_CHAPTERS = {'game', 'test', 'chapter-longest'}
reference = re.search(r'<article\b[^>]*aria-labelledby="guide"[^>]*>(.*?)</article>', text, re.S)[1]
targets = dict(re.findall(r'<p id="(guide-[^"]+)"><strong>([^<>]+)\.</strong>', reference))
targets.update(re.findall(r'<p id="(lesson-[^"]+)"><strong>([^<>]+)\.</strong>', text))
articles = [(m.start(), m[1]) for m in re.finditer(r'<article\b[^>]*aria-labelledby="([^"]+)"', text)]
# The complete game fixes the phase of every board: follow its score through the graph.
teaching = chess.pgn.read_game(io.StringIO(html.unescape(
    re.search(r'<article\b[^>]*aria-labelledby="game"[^>]*>.*?<pre>(.*?)</pre>', text, re.S)[1])))
played_labels = {}
position = teaching.board()
current, = [n for n in by_fen[position.board_fen()] if nodes[n]['root']]
for ply in teaching.mainline():
    if position.turn == chess.WHITE:
        white_move = ply.move.uci()
        played_labels[(position.board_fen(), white_move)] = labels[(current, white_move)]
    else:
        current = edges[current][white_move][ply.move.uci()]
    position.push(ply.move)
checked = 0
for fig in re.finditer(r'<figure ([^>]*)>(.*?)</figure>', text, re.S):
    chapter = None
    for start, name in articles:
        if start < fig.start():
            chapter = name
    if chapter not in RULE_CHAPTERS:
        continue
    a = dict(re.findall(r'data-([a-z]+)="([^"]*)"', fig[1]))
    if chapter == 'test' and 'id="q' in fig[2][:200]:
        continue  # a practice question shows no move
    heading = re.search(r'<figcaption>\s*<b>(.*?)</b>', fig[2], re.S)
    heading = heading[1].strip() if heading else ''
    tag = '%s board (%s)' % (chapter, a['pos'])
    checked += 1
    without_inversion = NO_INVERSION and NO_INVERSION.start() <= fig.start() < NO_INVERSION.end()
    if not a.get('moves') or a.get('turn') != 'white' or without_inversion:
        report(bool(heading) and '<a ' not in heading and not re.match(r'\d\.\d', heading),
               f'{tag}: a board without a White method move has a descriptive heading ({heading})')
        continue
    shown = a['moves'].split()
    played = a.get('chosen') or (shown[0] if len(shown) == 1 else None)
    b = board(a['pos'])
    if chapter == 'game':
        names = {played_labels.get((b.board_fen(), played), 'not on the played line')}
    else:
        # Each state of this position whose permitted moves are exactly the arrows offers a reading;
        # all arrows must share one rule there.
        names = set()
        for n in by_fen[b.board_fen()]:
            rules = {labels[(n, m)] for m in ([played] if played else shown)}
            if set(edges[n]) == set(shown) and len(rules) == 1:
                names |= rules
    link = re.fullmatch(r'<a href="#([^"]+)">([^<>]+)</a>', heading)
    prefix = 'guide-' if chapter in GUIDE_CHAPTERS else 'lesson-'
    ok = bool(link) and link[2] in names and link[1] == prefix + link[2].split()[0].replace('.', '-') \
        and targets.get(link[1]) == link[2]
    report(ok, f'{tag}: the caption links the played move to one of {" / ".join(sorted(names))} ({heading})')
print('caption headings checked: %d' % checked)

print('== play without the inversions')
if NO_INVERSION:
    figs = [dict(re.findall(r'data-([a-z]+)="([^"]*)"', f)) for f in re.findall(r'<figure ([^>]*)>', NO_INVERSION.group(0))]
    line_ok = len(figs) == 4
    for k, a in enumerate(figs):
        b = board(a['pos'])
        move = chess.Move.from_uci(a['moves'])
        after = board(figs[(k + 1) % len(figs)]['pos'])
        legal = move in b.legal_moves
        if legal:
            b.push(move)
            reached = False
            for reply in list(b.legal_moves):
                b.push(reply)
                reached |= b.piece_map() == after.piece_map()
                b.pop()
            legal = reached
        line_ok &= legal
    report(line_ok, 'the four boards form one legal line that returns to the first board with White to move')
else:
    report(False, 'the box "Why is the inversion necessary?" was not found')

print('== game scores')
scores = [html.unescape(pre) for pre in re.findall(r'<pre(?: id="longest-score")?>(.*?)</pre>', text, re.S)]
report(len(scores) == 2, 'teaching game and longest defence are both printed')
for score in scores:
    game = chess.pgn.read_game(io.StringIO(score))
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
        if permitted:
            report(node.comment.strip().startswith(labels[(n, wm)] + '.'),
                   '%s %d: the comment gives the rule number and name %s' % (game.headers['Event'][:30], moves, labels[(n, wm)]))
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
        example = 'docs/methods/examples/kqk-knight-follow-illustrated-longest.pgn'
        with (Path(__file__).resolve().parents[2] / example).open(encoding='utf-8') as stream:
            source_game = chess.pgn.read_game(stream)
        report(game.board() == source_game.board() and list(game.mainline_moves()) == list(source_game.mainline_moves()),
               'the longest defence matches the starting position and every move in the explanations')
        top = max(d['value'] for d in nodes.values() if d['root'])
        report('The maximum was <a href="#chapter-longest"><strong>%d White moves</strong></a>' % top in text,
               'Why the method works links the maximum to the chapter A longest defence')
        report('<a href="#chapter-longest">See the game in the book.</a>' in text,
               'How long does mate take? links the chapter A longest defence')
        report(longest and moves == start_value == top, 'longest defence: every White choice and Black reply keeps the longest continuation; %d moves, the maximum is %d' % (moves, top))

print('== figures')
start_values = {node['fen'].split()[0]: node['value'] for node in nodes.values() if node['root']}
restart_cost = max(start_values[node['fen'].split()[0]] - node['value'] for node in nodes.values())
report(restart_cost == 1, 'restart tip: a single restart adds at most one White move to the longest remaining game')
roots = [d['value'] for d in nodes.values() if d['root']]
timing = re.search(r'How long does mate take\?</b><p>(.*?)</p>', text, re.S)
figures = re.findall(r'<strong>([\d,.]+)(?: White moves)?</strong>', timing[1]) if timing else []
expected = [f'{len(roots):,}', str(max(roots)), f'{sum(roots) / len(roots):.2f}']
report(figures == expected,
       'starts %d, longest %d, mean %.4f (book: %s)' % (len(roots), max(roots), sum(roots) / len(roots), ', '.join(figures) or 'not found'))
# Practice tip: "Follow moves are the most frequent moves of the method." Count the White moves
# each rule supplies along a longest game from every start. Where a start has several longest
# games, take the fewest and the most moves a rule can get over all of them.
rules = sorted(set(labels.values()))
fewest, most = {r: {} for r in rules}, {r: {} for r in rules}
for n in sorted(nodes, key=lambda n: nodes[n]['value']):
    lines = []
    for wm, replies in edges[n].items():
        rest = [t for t in replies.values() if t != '-']
        if max((nodes[t]['value'] for t in rest), default=0) == nodes[n]['value'] - 1:
            lines.append((labels[(n, wm)], [t for t in rest if nodes[t]['value'] == nodes[n]['value'] - 1]))
    for r in rules:
        fewest[r][n] = min((lab == r) + min((fewest[r][t] for t in nxt), default=0) for lab, nxt in lines)
        most[r][n] = max((lab == r) + max((most[r][t] for t in nxt), default=0) for lab, nxt in lines)
start_nodes = [n for n in nodes if nodes[n]['root']]
low = {r: sum(fewest[r][n] for n in start_nodes) for r in rules}
high = {r: sum(most[r][n] for n in start_nodes) for r in rules}
follow_low, follow_high = low.get('3.4 Follow', 0), high.get('3.4 Follow', 0)
runner_up = max((r for r in rules if r != '3.4 Follow'), key=high.get)
report('Follow moves are the most frequent moves of the method.' in text and follow_low > high[runner_up],
       'practice tip: along a longest game from every start, 3.4 Follow supplies %d to %d of %d White moves (%.1f%% to %.1f%%); the next rule, %s, at most %d'
       % (follow_low, follow_high, sum(roots), 100 * follow_low / sum(roots), 100 * follow_high / sum(roots), runner_up, high[runner_up]))
corner = [n for n in nodes if nodes[n]['root'] and any(labels[(n, m)].startswith('0.1') for m in edges[n])]
report(all(len(edges[n]) == 1 and set(next(iter(edges[n].values())).values()) == {'-'} for n in corner),
       'corner mate first: %d starts, each with one move, and that move is mate' % len(corner))
for wrong in ('c4b3', 'c4c2'):
    b = board('e5 c4 a1')
    b.push_uci(wrong)
    report(b.is_stalemate(), 'Ke5 Qc4 Ka1: %s would be stalemate' % wrong)
b = board('b6 c7 a8', white=False)
report(b.is_stalemate(), 'Kb6 Qc7 Ka8 with Black to move is stalemate (the six-square shape)')
print('== practice')
# Each block of questions is followed directly by its own answers. A phase without parts heads
# them Questions and Answers; a part heads them Questions · part and Answers · part.
PRACTICE_PARTS = {3: ['Follow at knight distance', 'Invert from an edge', 'Reach the queen cage lock square']}
practice = re.search(r'<article\b[^>]*aria-labelledby="test"[^>]*>(.*?)</article>', text, re.S)[1]
phases = re.findall(r'<h3 id="guide-phase-\d+">([^<]+)</h3>', reference)
topics = re.findall(r'<section id="practice-[^"]+"><h3>([^<]+)</h3>(.*?)</section>', practice, re.S)
report([title for title, _ in topics] == phases, 'practice follows the five formal phases in order')
for phase, (title, section) in enumerate(topics):
    blocks = re.findall(r'(.*?)<details\b[^>]*><summary><h4>Answers(?: · ([^<]+))?</h4></summary>(.*?)</details>',
                        section, re.S)
    names = [name for _, name, _ in blocks]
    headings = [re.findall(r'<h4\b[^>]*>([^<]+)</h4>', q) for q, _, _ in blocks]
    ids = [[re.findall(r'id="%s(\d-\d+)"' % side, part) for side, part in (('q', q), ('a', a))] for q, _, a in blocks]
    report(names == PRACTICE_PARTS.get(phase, [''])
           and headings == [['Questions · ' + name if name else 'Questions'] for name in names]
           and all(qs == ans and qs for qs, ans in ids),
           f'{title}: each block of questions is followed by its answers ({", ".join(names) or "no parts"})')
    numbers = [n for qs, _ in ids for n in qs]
    report(numbers == [f'{phase}-{i}' for i in range(1, len(numbers) + 1)],
           f'{title}: questions and answers are numbered from {phase}.1')
print('\ndifferences:', bad)
sys.exit(bool(bad))
