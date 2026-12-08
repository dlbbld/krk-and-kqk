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

# The graph names the step. The book also gives the formal corner case.
# White's king stays on the original edge through all three rook moves.
for (node, move), label in labels.items():
    if label.startswith(('1.1(', '2.1(')):
        wk = chess.Board(nodes[node]['fen']).king(chess.WHITE)
        case = 'A' if chess.square_file(wk) in (0, 7) else 'B'
        labels[node, move] = label.replace('(', f'.{case}(', 1)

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


FIGURE = re.compile(r'<figure ([^>]*)>(.*?)</figure>', re.S)
RULE_LINK = re.compile(r'<a href="#([^"]+)">([^<>]+)</a>')
PHASE_CHAPTERS = {'connect', 'build', 'chapter-play', 'chapter-target', 'finish'}
RULE_CHAPTERS = PHASE_CHAPTERS | {'chapter-game', 'chapter-appendix', 'chapter-longest'}
guide = re.search(r'<article\b[^>]*\bid="guide"[^>]*>(.*?)</article>', text, re.S)
lessons = text[:guide.start()]
instruction_labels = {}
for prefix, passage in (('lesson', lessons), ('guide', guide[1])):
    instruction_labels.update(re.findall(
        rf'<(?:p|li) id="({prefix}-[^"]+)"><strong>([^<>]+)\.</strong>', passage))
# A lesson link can land above a rule to include its prerequisite (3.2 and 3.3).
for target, block in re.findall(r'<div class="method-excerpt" id="(lesson-[^"]+)">(.*?)</div>', lessons, re.S):
    title = re.search(r'<p><strong>([^<>]+)\.</strong>', block)
    if title:
        instruction_labels[target] = title[1]


def attributes(tag):
    return dict(re.findall(r'data-([a-z]+)="([^"]*)"', tag))


def caption_heading(body):
    title = re.search(r'<figcaption>\s*<b>(.*?)</b>', body, re.S)
    return title[1] if title else ''


PRACTICE_BLOCKS = {1: ['The rare corner start mate', 'Connecting the pieces']}  # phase -> parts


def check_practice_topics(chapter):
    phases = re.findall(r'<h3 id="guide-phase-\d+">([^<]+)</h3>', guide[1])
    topics = re.findall(r'<section id="practice-[^"]+"><h3>([^<]+)</h3>(.*?)</section>', chapter, re.S)
    report([title for title, _ in topics] == phases, 'practice follows the five formal phases in order')
    for phase, (title, section) in enumerate(topics, 1):
        # Each block of questions is followed directly by its own answers. A phase without parts heads
        # them Questions and Answers; a part heads them Questions · part and Answers · part.
        blocks = re.findall(r'(.*?)<details\b[^>]*><summary><h4>Answers(?: · ([^<]+))?</h4></summary>(.*?)</details>',
                            section, re.S)
        names = [name for _, name, _ in blocks]
        headings = [re.findall(r'<h4\b[^>]*>([^<]+)</h4>', q) for q, _, _ in blocks]
        report(names == PRACTICE_BLOCKS.get(phase, [''])
               and headings == [['Questions · ' + name if name else 'Questions'] for name in names]
               and all(re.findall(r'<a id="q([^"]+)"', q) == re.findall(r'<a id="a([^"]+)"', a) for q, _, a in blocks),
               f'{title}: each block of questions is followed by its answers ({", ".join(names) or "no parts"})')
        questions, answers = ''.join(q for q, _, _ in blocks), ''.join(a for _, _, a in blocks)
        question_ids = re.findall(r'<a id="q([^"]+)"', questions)
        ids = [f'{phase}-{i}' for i in range(1, len(question_ids) + 1)]
        report(bool(ids) and question_ids == ids and re.findall(r'<a id="a([^"]+)"', answers) == ids,
               f'{title}: questions and answers are numbered from {phase}.1')
        for anchor in ids:
            number = anchor.replace('-', '.')
            report(f'id="q{anchor}" href="#a{anchor}"' in questions and f'>Q{number}</a>' in questions
                   and f'id="a{anchor}" href="#q{anchor}"' in answers and f'>A{number}</a>' in answers,
                   f'Q{number} and A{number} link to each other')


def correct_rule_link(heading, label, prefix):
    link = RULE_LINK.fullmatch(heading)
    if not link or html.unescape(link[2]) != label:
        return False
    number, name = label.split(' ', 1)
    rule, _, step = number.rstrip(')').partition('(')
    target = prefix + '-' + rule.lower().replace('.', '-')
    if step and rule in ('1.1.A', '2.1.A', '1.1.B', '2.1.B'):
        orientation = 'file' if rule.endswith('.A') else 'rank'
        action = {'Prepare rook waiting move': 'prepare', 'Rook waiting move': 'wait'}.get(name)
        if not action:
            action = 'direct' if step == '1' else 'mate'
        target = f'{prefix}-corner-{orientation}-{action}'
    elif step:
        actions = ('king', 'rook') if rule == '3.2' else ('wait', 'mate')
        target += '-' + actions[int(step) - 1]
    return link[1] == target and instruction_labels.get(target) == (name if step else label)


def mating_sequence_labels(chapter):
    """Follow the prescribed moves from the example's start, retaining method memory."""
    expected = {}
    groups = re.finditer(r'<div class="grid (corner|wait-mate)-sequence">(.*?)</div>', chapter, re.S)
    for group in groups:
        figures = list(FIGURE.finditer(group[2]))
        show_reply = group[1] == 'wait-mate'
        turns = ['white', 'black' if show_reply else 'white', 'mate']
        if [attributes(fig[1]).get('turn') for fig in figures] != turns:
            report(False, f'{group[1]}: expected the boards in {", ".join(turns)} order')
            continue
        position = board(attributes(figures[0][1])['pos'])
        current = start_node(position)
        white_steps = [figures[0], figures[2]] if show_reply else figures
        for figure in white_steps:
            if len(edges[current]) != 1:
                report(False, f'{group[1]}: a single White move is prescribed at each step')
                break
            move, replies = next(iter(edges[current].items()))
            expected[group.start(2) + figure.start()] = labels[current, move]
            displayed = board(attributes(figure[1])['pos']).board_fen()
            before = position.board_fen()
            notation = position.san(chess.Move.from_uci(move))
            position.push_uci(move)
            if figure is figures[-1]:
                report(position.is_checkmate() and position.board_fen() == displayed
                       and f'<span class="notation">{notation}</span>' in figure[2],
                       f'{group[1]}: the last board shows the prescribed {notation} and the resulting mate')
                break
            if not (before == displayed and len(replies) == 1):
                report(False, f'{group[1]}: the waiting move follows the forced line from the starting board')
                break
            reply, current = next(iter(replies.items()))
            if show_reply:
                reply_board = attributes(figures[1][1])
                report(board(reply_board['pos']).board_fen() == position.board_fen()
                       and reply_board.get('replies') == reply,
                       f'{group[1]}: the middle board shows the forced reply to {notation}')
            position.push_uci(reply)
    return expected


print('source', source)
print('== boards')
white_boards = reply_boards = total = 0
for chapter in re.split(r'(?=<article\b)', text):
    chapter_heading = re.match(r'<article\b[^>]*aria-labelledby="([^"]+)"', chapter)
    name = chapter_heading[1] if chapter_heading else 'introduction'
    prefix = 'lesson' if name in PHASE_CHAPTERS else 'guide'
    if name == 'chapter-test':
        check_practice_topics(chapter)
    sequence_labels = mating_sequence_labels(chapter)
    for i, figure in enumerate(FIGURE.finditer(chapter), 1):
        a, body = attributes(figure[1]), figure[2]
        if 'pos' not in a:
            continue
        total += 1
        tag = '%s board %d (%s)' % (name, i, a['pos'])
        wk, rk, bk = (chess.parse_square(s) for s in a['pos'].split())
        heading = caption_heading(body)
        if figure.start() in sequence_labels:
            label = sequence_labels[figure.start()]
            report(correct_rule_link(heading, label, prefix), f'{tag}: the illustrated manoeuvre gives {label}')
        elif name in RULE_CHAPTERS and not a.get('moves'):
            report(bool(heading) and '<a ' not in heading and not re.match(r'\d+\.[RF]?\d+', heading),
                   f'{tag}: the position has a descriptive heading')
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
            if name == 'chapter-test':
                # An answer links its rule or step label to the playing instructions.
                link = RULE_LINK.fullmatch(heading)
                heading = html.unescape(link[2]) if link else ''
                answer_phase = re.search(r'<a id="a(\d+)-\d+"', body)
                report(answer_phase and heading.startswith(answer_phase[1] + '.')
                       and any(all(heading == labels[n, m] for m in shown) for n in hits),
                       f'{tag}: the answer gives the full rule or step label for its phase and move')
                report(bool(link) and any(all(correct_rule_link(link[0], labels[n, m], prefix) for m in shown) for n in hits),
                       f'{tag}: the answer links that label to its {prefix} instruction')
                if heading.startswith(('1.1.', '2.1.')):
                    case = 'A' if F(wk) in (0, 7) else 'B'
                    cases = re.findall(r'\b[12]\.1(?:\.([AB]))?\(\d+\)', body)
                    report(cases and all(c == case for c in cases),
                           f'{tag}: every rare corner step in the answer gives case {case}')
            elif name in RULE_CHAPTERS or RULE_LINK.fullmatch(heading):
                report(any(all(correct_rule_link(heading, labels[n, m], prefix) for m in shown) for n in hits),
                       f'{tag}: the caption links the exact move label to its {prefix} instruction')
            else:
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
            shaded = {chess.parse_square(s) for s in a['control'].split()}
            # Amber shows White's control; a shaded rook line includes the rook's own square (Daniel, 2026-12-08).
            report(shaded <= attacked | {rk}, '%s: every amber square is attacked by White or holds the rook' % tag)
            if a.get('turn') == 'mate':
                same_rank = chess.square_rank(rk) == chess.square_rank(bk)
                line = {s for s in chess.SQUARES if (chess.square_rank(s) == chess.square_rank(rk) if same_rank else chess.square_file(s) == chess.square_file(rk))}
                report(line <= shaded, '%s: the whole mating line is amber, the rook square included' % tag)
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
            # The first ring is labelled R, the second K: the rook's lock lies inside the cage.
            inside = [min(F(rk), cx) <= F(chess.parse_square(s)) <= max(F(rk), cx)
                      and min(R(rk), cy) <= R(chess.parse_square(s)) <= max(R(rk), cy) for s in a['locks'].split()]
            report(inside == [True, False], '%s: the first plum ring (R) is the rook cage lock square, the second (K) the king\'s' % tag)
print('boards: %d; with White arrows: %d; with Black replies: %d' % (total, white_boards, reply_boards))


def check_game_diagrams(chapter, expected, event):
    figures = []
    for tag, body in FIGURE.findall(chapter):
        figure = attributes(tag)
        figure['heading'] = caption_heading(body)
        figures.append(figure)
    if 'longest' in event:
        expected = expected[:1]
        report(len(figures) == 1, f'{event}: the opening board illustrates the first move')
    else:
        report(len(figures) == len(expected), f'{event}: one board per White move followed by the final position')
    for number, (figure, (fen, turn, chosen, label)) in enumerate(zip(figures, expected), 1):
        matches = (board(figure['pos']).board_fen() == fen and figure.get('turn') == turn
                   and figure.get('chosen') == chosen)
        if chosen:
            matches = matches and chosen in figure.get('moves', '').split()
            report(correct_rule_link(figure['heading'], label, 'guide'),
                   f'{event}: board {number} links to {label} on the played line')
        report(matches, f'{event}: board {number} matches the score and its played move')


print('== game scores')
for pre in re.finditer(r'<pre[^>]*>(.*?)</pre>', text, re.S):
    game = chess.pgn.read_game(io.StringIO(html.unescape(pre.group(1))))
    b = game.board()
    n, moves, longest = start_node(b), 0, True
    start_value = nodes[n]['value']
    node = game
    ev = game.headers['Event'].split(' - ')[-1]
    expected = []
    while node.variations:
        node = node.variations[0]
        wm = node.move.uci()
        moves += 1
        permitted = wm in edges[n]
        report(permitted, '%s %d.%s is permitted (%s)' % (ev, moves, b.san(node.move), labels.get((n, wm), '-')))
        if not permitted:
            break
        expected.append((b.board_fen(), 'white', wm, labels[n, wm]))
        name = labels[n, wm]
        report(node.comment.startswith(name + '.'), f'{ev} {moves}.{b.san(node.move)} names {name}')
        b.push(node.move)
        if not node.variations:
            report(b.is_checkmate(), '%s: ends in mate after %d White moves; the start is worth %d' % (ev, moves, start_value))
            expected.append((b.board_fen(), 'mate', None, None))
            break
        best = max(nodes[t]['value'] for t in edges[n][wm].values() if t != '-')
        prev_n, prev_m = n, wm
        for var in node.variations[1:]:      # a variation on Black's move: the reply and White's answer
            reply, ans = var.move.uci(), var.variations[0].move.uci()
            reply_node = edges[n][wm][reply]
            report(ans in edges[reply_node], '%s: variation %d...%s %s is permitted' % (ev, moves, reply, ans))
            if ans in edges[reply_node]:
                name = labels[reply_node, ans]
                report(var.variations[0].comment.startswith(name + '.'),
                       f'{ev}: the variation after {moves}...{reply} names {name}')
        nxt_node = node.variations[0]
        reply = nxt_node.move.uci()
        longest &= nodes[edges[n][wm][reply]]['value'] == best
        n_next = edges[n][wm][reply]
        b.push(nxt_node.move)
        node = nxt_node
        n = n_next
    chapter = text[text.rindex('<article ', 0, pre.start()):pre.start()]
    check_game_diagrams(chapter, expected, ev)
    if 'longest' in ev:
        report(longest and moves == start_value == 36, 'longest defence: every Black reply keeps the longest continuation; 36 moves')
    else:
        report(longest, '%s: Black chooses a longest defence against each White move shown' % ev)

print('== figures')
roots = [n for n, d in nodes.items() if d['root']]
vals = [nodes[n]['value'] for n in roots]
report(len(roots) == 175168 and max(vals) == 36 and round(sum(vals) / len(vals), 2) == 24.91,
       'starts %d, longest %d, mean %.4f (book: 175,168, 36, 24.91)' % (len(roots), max(vals), sum(vals) / len(vals)))
report('The maximum was <a href="#chapter-longest"><strong>%d White moves</strong></a>' % max(vals) in text,
       'Why the method works links the maximum to the chapter A longest defence')
report('<a href="#chapter-longest">See the game in the book.</a>' in text,
       'How long does mate take? links the chapter A longest defence')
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
