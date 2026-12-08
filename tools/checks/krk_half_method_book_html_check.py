#!/usr/bin/env python3
"""Check the boards, game scores, counts and move-count claims of the book's HTML.

Written for the review of the book's HTML at d6ff4d13 and brought up to the
chapter revision at 6b0e0ae0, which has sections and no page numbers, and to
the edition at 6d10a0a7 (mean, and the 20-against-10 comparison). Every board with a
White arrow is compared with the complete set of moves the program permits
in that position and state; Black's replies are checked with python-chess.
The game scores are followed move by move: every White move must be
permitted and its annotation must use the rule name from that method version.
Black must play a longest defence from move 9 of the teaching
games and throughout the current and earlier longest-defence scores. The
boards and the score that show the earlier method are compared with the
earlier method's own graph.
Practice questions are paired with answers by exercise label. The answer's
declared state selects the graph node for checking its arrows and printed SAN.

Run from the repository root:
    target/release/krk_daniel --half graph > /tmp/half-graph.tsv
    python3 tools/checks/krk_half_method_book_html_check.py \\
        docs/methods/book/krk-half-board-method-book.html /tmp/half-graph.tsv [EARLIER.tsv]

EARLIER.tsv is the same graph export from the earlier method: build commit
e17384b026dc40841afead8103995a4635c69dd0 in a separate folder (its build-id is
584796f78a4b951f) and run its `krk_daniel --half graph`. Without it the
earlier-method boards and the 47-move score are not checked.
"""
import collections, io, re, sys
from html.parser import HTMLParser
from pathlib import Path
import chess, chess.pgn

def load(path):
    nodes, edges, by_fen = {}, collections.defaultdict(lambda: collections.defaultdict(dict)), collections.defaultdict(list)
    labels = {}
    for line in open(path):
        p = line.rstrip('\n').split('\t')
        if p[0] == 'node':
            nodes[p[1]] = dict(root=p[2] == '1', value=int(p[4]), fen=p[5], memory=p[6])
            by_fen[p[5].split()[0]].append(p[1])
        elif p[0] == 'edge':
            edges[p[1]][p[3]][p[4]] = p[5]; labels[(p[1], p[3])] = p[6]
        elif p[0] == 'source': source = p[1]
    return dict(nodes=nodes, edges=edges, by_fen=by_fen, labels=labels, source=source)

def board(wk, rook, bk, white=True):
    b = chess.Board(None)
    for sq, pc in ((wk, 'K'), (rook, 'R'), (bk, 'k')): b.set_piece_at(chess.parse_square(sq), chess.Piece.from_symbol(pc))
    b.turn = white
    assert b.is_valid(), (wk, rook, bk)
    return b

KIND = {'rank': ('Reduce', 'Some(Rank)'), 'file': ('Reduce', 'Some(File)'), 'none': ('Build', 'None'),
        'rank-reply': ('PushReply', 'Some(Rank)'), 'file-reply': ('PushReply', 'Some(File)'),
        'rank-finish': ('PushFinish', 'Some(Rank)'), 'file-finish': ('PushFinish', 'Some(File)'),
        'corner2': ('TrapWait', 'None'), 'corner3': ('TrapMate', 'None'), 'choose': ('Reduce', 'None')}
def find(g, b, kind):
    """The graph node for this position in the given state ('start' = a new game)."""
    hits = []
    for n in g['by_fen'][b.board_fen()]:
        nd = g['nodes'][n]
        if kind == 'start':
            if nd['root']: hits.append(n)
        else:
            ph, ax = KIND[kind]
            if 'phase: %s ' % ph in nd['memory'] and 'axis: %s,' % ax in nd['memory']: hits.append(n)
    if not hits and kind in ('rank', 'file'):     # a one-cage position is also a start in that direction
        hits = [n for n in g['by_fen'][b.board_fen()] if g['nodes'][n]['root'] and KIND[kind][1] in g['nodes'][n]['memory']]
    assert len(hits) == 1, (b.board_fen(), kind, hits)
    return hits[0]

bad = 0
def report(ok, text):
    global bad
    bad += not ok
    print(('ok    ' if ok else 'DIFF  ') + text)

# ---- 1. every board -----------------------------------------------------
MODE = {  # section -> state of each White-to-move board that carries arrows (by board number)
 'start': {2: 'rank', 3: 'rank'},
 'game': {1: 'start', 2: 'none', 3: 'none', 4: 'none'},
 'game-checks': {1: 'choose', 2: 'rank'}, 'game-sixth': {1: 'rank-reply', 2: 'rank'},
 'last': {i: 'rank' for i in range(1, 5)}, 'finish': {i: 'rank' for i in range(1, 8)},
 'build': {1: 'start', 2: 'start'},
 'direction-examples': {2: 'start', 3: 'start'},
 'edge': {1: 'start', 3: 'none'}, 'corner-route': {1: 'none', 2: 'none'}, 'four': {1: 'none', 3: 'none'},
 'zero': {1: 'start', 2: 'corner2', 7: 'start', 8: 'corner2'},
 'zero-rank': {1: 'start', 2: 'corner2', 7: 'start', 8: 'corner2'},
 'file-start': {1: 'start', 2: 'none', 3: 'none', 4: 'none'},
 'file-checks': {1: 'choose', 2: 'file'}, 'file-f': {1: 'file-reply', 2: 'file'},
 'file-edge': {i: 'file' for i in range(1, 5)}, 'file-finish': {i: 'file' for i in range(1, 8)},
}
RANK_LESSONS = {'rook', 'far-edge', 'evade', 'opposition', 'mate', 'trap', 'early-check', 'approach', 'approach-why',
                'approach-inward', 'approach-edge'}
LESSON_AXIS = {section: 'rank' for section in RANK_LESSONS}
LESSON_AXIS.update({'file-' + section: 'file' for section in RANK_LESSONS})
LESSON_AXIS.update({'rank-rook-wait': 'rank', 'file-rook-wait': 'file'})
for axis, prefix in [('rank', ''), ('file', 'file-')]:
    MODE[prefix + 'trap'] = {4: axis + '-reply'}  # first rook move after Black enters the trap
    MODE[prefix + 'trap-other-side'] = {1: axis, 2: axis + '-reply'}
OLD = {(prefix + 'early-check', i): axis for prefix, axis in [('', 'rank'), ('file-', 'file')] for i in (1, 7)}
# Practice follows the formal phases: each topic carries its phase's title and number.
PRACTICE_TOPICS = ('practice-corner', 'practice-build', 'practice-play')
# Phase two practice is answered part by part: (questions heading, answers id, answers heading).
PRACTICE_BLOCKS = {'practice-play': [('Questions · ' + name, 'practice-play-%s-answers' % key, 'Answers · ' + name)
                                     for key, name in (('rank', 'Rank play'), ('file', 'File play'))]}
PHASE_NUMBER = {topic: number for number, topic in enumerate(PRACTICE_TOPICS)}
METHOD = Path(__file__).resolve().parents[2] / 'docs/methods/krk-half-board-method.md'
PHASE_TITLES = ['Phase %s' % title for title in re.findall(r'(?m)^### Phase (\w+: .+)$', METHOD.read_text(encoding='utf-8'))]

class SectionDiagrams(HTMLParser):
    """Locate every diagram in its nearest named section, including optional explanations."""

    def __init__(self):
        super().__init__()
        self.sections = ['']
        self.counts = collections.Counter()
        self.diagrams = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('article', 'section', 'aside'):
            self.sections.append(attrs.get('id') or attrs.get('aria-labelledby') or self.sections[-1])
        elif tag == 'figure':
            section = self.sections[-1]
            self.counts[section] += 1
            data = {k[5:]: v or '' for k, v in attrs.items() if k.startswith('data-')}
            self.diagrams.append((section, self.counts[section], data))

    def handle_endtag(self, tag):
        if tag in ('article', 'section', 'aside'):
            self.sections.pop()

FIGURE = re.compile(r'<figure ([^>]*)>(.*?)</figure>', re.S)
RULE_LINK = re.compile(r'<a href="#([^"]+)">([^<>]+)</a>')
# Chapters whose boards follow the method: the three phases, both complete games and both longest defences.
RULE_CHAPTERS = {'chapter-begin', 'cage-build', 'cage-play', 'chapter-rank-game', 'chapter-file-game',
                 'chapter-comparison', None}  # None: the opening section with the four example positions
# Lesson captions link to the rule quoted in its lesson, game captions to the playing instructions.
GAME_CHAPTERS = {'chapter-rank-game', 'chapter-file-game'}


def rule_anchor(label, prefix):
    """The anchor of a rule or manoeuvre step such as 2.R5(1) in the lessons or the playing instructions."""
    number = label.split(' ', 1)[0]
    phase, axis, rule, step = re.fullmatch(r'(\d)\.([RF]?)(\d)(?:\((\d)\))?', number).groups()
    if step and phase == '0':
        return f'{prefix}0-{rule}-' + ('prepare', 'wait', 'mate')[int(step) - 1]
    if step:
        return f'{prefix}trap-' + {'R': 'rank', 'F': 'file'}[axis] + '-' + ('wait', 'mate')[int(step) - 1]
    return prefix + number.lower().replace('.', '-')


def figure_captions(html):
    """Caption heading and enclosing chapter of every figure, in document order."""
    articles = [(m.start(), m[1]) for m in re.finditer(r'<article\b[^>]*aria-labelledby="([^"]+)"', html)]
    reference = re.search(r'<article\b[^>]*\bid="reference"[^>]*>(.*?)</article>', html, re.S)[1]
    targets = {}
    for element_id, label in re.findall(r'<(?:p|li) id="(guide-[^"]+)"><strong>([^<>]+)\.</strong>', reference):
        targets[element_id] = label
    for element_id, label in re.findall(r'<(?:p|li) id="(lesson-[^"]+)"><strong>([^<>]+)\.</strong>', html):
        targets[element_id] = label
    result = []
    for figure in FIGURE.finditer(html):
        chapter = None
        for start, name in articles:
            if start < figure.start():
                chapter = name
        heading = re.search(r'<figcaption>\s*<b>(.*?)</b>', figure[2], re.S)
        result.append((chapter, heading[1] if heading else '', dict(re.findall(r'data-([a-z]+)="([^"]*)"', figure[1]))))
    return result, targets


def linked_rule(heading, label, targets, chapter):
    """The heading is one link with the exact label: in a lesson to the rule or step quoted there,
    in a complete game to that rule or step in the playing instructions."""
    link = RULE_LINK.fullmatch(heading.strip())
    prefix = 'guide-' if chapter in GAME_CHAPTERS else 'lesson-'
    if not link or link[2] != label or link[1] != rule_anchor(label, prefix):
        return False
    number, name = label.split(' ', 1)
    return targets.get(link[1]) == (name if '(' in number else label)


def descriptive(heading):
    return bool(heading) and '<a ' not in heading and not re.match(r'\d\.[RF]?\d', heading)


def mating_label(g, previous, mate):
    """The rule of the move that leads from the last White-arrow board to the mate board."""
    n, move, position = previous
    after = position.copy()
    after.push_uci(move)
    if after.board_fen() == mate.board_fen():
        return g['labels'][n, move]
    for reply, target in g['edges'][n][move].items():
        if target == '-':
            continue
        reply_board = after.copy()
        reply_board.push_uci(reply)
        for white in g['edges'][target]:
            final = reply_board.copy()
            final.push_uci(white)
            if final.board_fen() == mate.board_fen():
                return g['labels'][target, white]
    return None


def check_boards(html, cur, old):
    n_white = n_black = n_captions = 0
    parser = SectionDiagrams()
    parser.feed(html)
    captions, targets = figure_captions(html)
    assert [c[2].get('pos') for c in captions] == [d.get('pos') for _, _, d in parser.diagrams]
    previous = None
    for (sid, i, d), (chapter, heading, _) in zip(parser.diagrams, captions):
        if sid in PRACTICE_TOPICS:
            continue  # checked by exercise label, including boards without arrows
        wk, rook, bk = d['pos'].split()
        tag = '%s board %d (%s)' % (sid, i, d['pos'])
        rule_chapter = chapter in RULE_CHAPTERS
        if 'turn' in d:
            b = board(wk, rook, bk, white=False)
            legal = {m.uci() for m in b.legal_moves}
            if 'exits' in d:
                n_black += 1
                report({bk + s for s in d['exits'].split()} == legal, tag + ': the blue arrows are all legal replies')
            for m in d.get('moves', '').split():
                n_black += 1
                report(m in legal, tag + ': reply %s is legal' % m)
            report(b.is_checkmate() == (d['turn'] == 'mate'), tag + ': mate marking')
            report(b.is_stalemate() == (d['turn'] == 'stalemate'), tag + ': stalemate marking')
            if rule_chapter:
                label = mating_label(cur, previous, b) if d['turn'] == 'mate' and previous else None
                n_captions += 1
                if label and '(' in label.split()[0]:
                    report(linked_rule(heading, label, targets, chapter), f'{tag}: the mate completes the manoeuvre and links {label}')
                else:
                    report(descriptive(heading), f'{tag}: the board after a move has a descriptive heading ({heading})')
            continue
        shown = set((d.get('moves', '') + ' ' + d.get('alternatives', '')).split())
        if not shown:
            if rule_chapter:
                n_captions += 1
                report(descriptive(heading), f'{tag}: a board without a White move has a descriptive heading')
            continue
        g, kind, which = cur, MODE.get(sid, {}).get(i, LESSON_AXIS.get(sid)), 'current'
        if (sid, i) in OLD: g, kind, which = old, OLD[(sid, i)], 'earlier'
        if rule_chapter and which == 'earlier':
            n_captions += 1
            report(descriptive(heading), f'{tag}: a move of the earlier method has a descriptive heading')
        if g is None:
            print('skip  ' + tag + ': earlier method, no earlier graph given'); continue
        if kind is None:
            report(False, tag + ': no state assigned'); continue
        b = board(wk, rook, bk)
        n = find(g, b, kind)
        if which == 'current':
            played = d.get('moves', '').split()
            if len(played) == 1:
                previous = (n, played[0], b)
                if rule_chapter:
                    n_captions += 1
                    label = g['labels'][n, played[0]]
                    report(linked_rule(heading, label, targets, chapter), f'{tag}: the caption links the played move to {label}')
            elif rule_chapter:
                report(False, f'{tag}: a lesson or game board shows exactly one played move')
        prog = set(g['edges'][n])
        if sid == 'direction-examples' and i in (2, 3):
            # The two boards show the moves after choosing a direction at the same root.
            prefix = '2.R' if i == 2 else '2.F'
            prog = {m for m in prog if g['labels'][n, m].startswith(prefix)}
        n_white += 1
        labels = {g['labels'][(n, m)] for m in prog}
        labs = '/'.join(sorted(labels))
        report(shown == prog, '%s: %s method permits %s [%s]; book shows %s' % (tag, which, sorted(prog), labs, sorted(shown)))
        if sid in ('rank-rook-wait', 'file-rook-wait'):
            rule = '2.R7' if kind == 'rank' else '2.F7'
            report({label.split()[0] for label in labels} == {rule}, tag + ': the demonstrated rule is ' + rule)
        if 'unsafe' in d:
            b2 = b.copy(); b2.push_uci(d['unsafe'])
            report(any(m.to_square == chess.parse_square(d['unsafe'][2:]) for m in b2.legal_moves), tag + ': crossed move %s loses the rook' % d['unsafe'])
        if 'approach' in d and kind in ('rank', 'file', 'start'):
            # the ringed square is where the program's king walk ends if Black passes
            pass
    print('boards with White arrows compared: %d; Black reply checks: %d; caption headings checked: %d'
          % (n_white, n_black, n_captions))


class PracticeBoards(HTMLParser):
    """Read the questions and their answer disclosures in topic order."""
    def __init__(self):
        super().__init__()
        self.groups = {'Q': {}, 'A': {}}
        self.in_practice = False
        self.topic = None
        self.topics = []
        self.layout = collections.defaultdict(list)
        self.intro_links = set()
        self.ids = collections.Counter()
        self.in_answers = False
        self.grid_ancestry = []
        self.heading = None
        self.in_summary = False
        self.figure = None
        self.capture = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        element_id = attrs.get('id', '')
        if element_id:
            self.ids[element_id] += 1
        if tag == 'article':
            self.in_practice = element_id == 'practice'
        if not self.in_practice:
            if tag == 'a' and re.fullmatch(r'[qa]\d-\d+', element_id):
                report(False, 'exercise number outside the practice chapter: ' + element_id)
            return
        if tag == 'div':
            self.grid_ancestry.append('grid' in attrs.get('class', '').split())
        if tag == 'section':
            self.topic = element_id
            self.topics.append(self.topic)
        if self.topic not in PRACTICE_TOPICS:
            if tag == 'a' and not self.topics:
                self.intro_links.add(attrs.get('href', ''))
            if tag == 'figure':
                report(False, 'practice board outside a numbered topic')
            return
        if tag == 'details':
            self.in_answers = True
            self.layout[self.topic].append(('details', element_id))
        elif tag == 'summary':
            self.in_summary = True
        elif tag in ('h3', 'h4', 'h5'):
            self.heading = (tag, [])
        elif tag == 'figure':
            side = 'A' if self.in_answers else 'Q'
            if not any(self.grid_ancestry):
                report(False, '%s: %s board outside its grid' % (self.topic, side))
            layout = self.layout[self.topic]
            if not layout or layout[-1] != (side, ''):
                layout.append((side, ''))
            self.figure = {k[5:]: v for k, v in attrs.items() if k.startswith('data-')}
            self.figure.update(title='', notation='', continuations=[], links=[])
        elif self.figure is not None and tag == 'b' and not self.figure['title']:
            self.capture = ('b', 'title')
        elif tag == 'a' and self.capture == ('b', 'title'):
            self.figure['links'].append((element_id, attrs.get('href', '')))
        elif self.figure is not None and 'notation' in attrs.get('class', '').split():
            self.capture = (tag, 'notation')
        elif self.figure is not None and tag == 'span' and 'continuation' in attrs.get('class', '').split():
            self.figure['continuations'].append('')
            self.capture = (tag, 'continuations')

    def handle_data(self, text):
        if self.heading:
            self.heading[1].append(text)
        if self.capture and self.capture[1] == 'continuations':
            self.figure['continuations'][-1] += text
        elif self.capture:
            self.figure[self.capture[1]] += text

    def handle_endtag(self, tag):
        if not self.in_practice:
            return
        if tag == 'div' and self.grid_ancestry:
            self.grid_ancestry.pop()
        if tag == 'summary':
            self.in_summary = False
        if self.heading and tag == self.heading[0]:
            # An answers heading sits inside its disclosure's summary, so the PDF bookmarks it.
            self.layout[self.topic].append(('summary ' * self.in_summary + tag, ''.join(self.heading[1]).strip()))
            self.heading = None
        if self.capture and tag == self.capture[0]:
            self.capture = None
        if tag == 'figure' and self.figure is not None:
            side = 'A' if self.in_answers else 'Q'
            items = self.groups[side]
            number = PHASE_NUMBER[self.topic]
            match = re.fullmatch(rf'{side}({number}\.[1-9]\d*)', self.figure['title'].strip())
            if not match or match[1] in items:
                report(False, '%s: misplaced, missing or duplicate exercise label %r' % (self.topic, self.figure['title']))
            else:
                items[match[1]] = self.figure
            self.figure = None
        if tag == 'details' and self.topic in PRACTICE_TOPICS:
            self.layout[self.topic].append(('/details', ''))
            self.in_answers = False
        elif tag == 'section':
            self.topic = None
        elif tag == 'article':
            self.in_practice = False

    def check_layout(self):
        report(self.ids['practice'] == 1 and tuple(self.topics) == PRACTICE_TOPICS,
               'practice: topic sections in order: %s' % self.topics)
        # Each block: its questions heading, its questions, then its answers in a disclosure headed
        # Answers. Phase two has one block per part, so its answers follow each part.
        for topic in PRACTICE_TOPICS:
            title = PHASE_TITLES[PHASE_NUMBER[topic]]
            blocks = PRACTICE_BLOCKS.get(topic, [('Questions', topic + '-answers', 'Answers')])
            expected = [('h3', title)]
            for heading, details_id, answers_heading in blocks:
                expected += [('h4', heading), ('Q', ''), ('details', details_id),
                             ('summary h4', answers_heading), ('A', ''), ('/details', '')]
            ok = self.layout[topic] == expected and all(self.ids[d] == 1 for _, d, _ in blocks)
            report(ok, '%s: the formal phase title, then each block of questions followed by its answers' % topic)


def practice_move_rules(graph, node, move):
    rule = graph['labels'][node, move].split()[0]
    if rule in ('2.R4', '2.F4'):
        return {rule, rule + (' mate' if '-' in graph['edges'][node][move] else ' check')}
    return {rule}


def continuation_rules(graph, node, position, first_move, text):
    """Follow a printed Black reply and the remaining play to White's mate."""
    board = position.copy()
    replies = graph['edges'][node][first_move]
    board.push(chess.Move.from_uci(first_move))
    rules = set()
    # Accept plain SAN, optional correct move numbers, and an ellipsis before Black's move.
    tokens = re.sub(r'(?<=\.)\s+', '', text.strip().replace('…', '...')).split()
    if not tokens or len(tokens) % 2:
        raise ValueError('expected a Black reply and a White move in each pair')
    for token in tokens:
        san = re.sub(r'^(?:\d+\.{1,3}|\.{3})', '', token)
        move = board.parse_san(san)
        canonical = board.san(move)
        dots = '.' if board.turn == chess.WHITE else '...'
        forms = {canonical, f'{board.fullmove_number}{dots}{canonical}'}
        if board.turn == chess.BLACK:
            forms.add('...' + canonical)
        if token not in forms:
            raise ValueError('incorrect move number or SAN: ' + token)
        if board.turn == chess.BLACK:
            node = replies[move.uci()]
        else:
            replies = graph['edges'][node][move.uci()]
            rules.update(practice_move_rules(graph, node, move.uci()))
        board.push(move)
    if not board.is_checkmate() or '-' not in replies:
        raise ValueError("continuation must finish with White's checkmate")
    return rules


def check_practice(html, graph):
    parser = PracticeBoards()
    parser.feed(html)
    parser.close()
    parser.check_layout()
    questions, answers = parser.groups['Q'], parser.groups['A']
    for section, items in parser.groups.items():
        counts = collections.Counter(label.split('.')[0] for label in items)
        expected = [f'{topic}.{item}' for topic in ('0', '1', '2') for item in range(1, counts[topic] + 1)]
        report(list(items) == expected, '%s: consecutive numbering in reading order' % section)
    report(questions.keys() == answers.keys(),
           'practice: each question has a matching answer; unmatched labels %s' % sorted(questions.keys() ^ answers.keys()))
    questions_by_placement = collections.defaultdict(set)
    for label, q in questions.items():
        try:
            questions_by_placement[board(*q['pos'].split()).board_fen()].add(label)
        except (AssertionError, ValueError, KeyError, TypeError) as exc:
            report(False, '%s: invalid question position: %s' % (label, exc))
    repeated = [sorted(labels) for labels in questions_by_placement.values() if len(labels) > 1]
    report(not repeated, 'practice: duplicate question boards: %s' % repeated)
    overlaps = []
    coverage = collections.defaultdict(set)
    for label, q in questions.items():
        cues = {'moves', 'alternatives', 'exits', 'approach', 'cage', 'fences', 'fence', 'control', 'unsafe'} & q.keys()
        report(not cues and not q['notation'] and not q['continuations'], '%s question: no move or board hints' % label)
        if label not in answers:
            continue
        a = answers[label]
        links_ok = len(q['links']) == len(a['links']) == 1
        if links_ok:
            (qid, to_answer), (aid, to_question) = q['links'][0], a['links'][0]
            links_ok = parser.ids[qid] == parser.ids[aid] == 1 and to_answer == '#' + aid and to_question == '#' + qid
        report(links_ok, '%s: question and answer numbers link to each other' % label)
        same = q.get('pos') == a.get('pos') and q.get('turn', 'white') == a.get('turn', 'white') == 'white'
        report(same, '%s: question and answer show the same position with White to move' % label)
        kind = a.get('state')
        if kind not in KIND and kind != 'start':
            report(False, '%s: unknown answer state %r' % (label, kind))
            continue
        phase = int(label.split('.')[0])
        if phase == 0:
            group, valid_state = 'corner', kind in ('start', 'corner2', 'corner3')
        elif phase == 1:
            group, valid_state = 'build', kind in ('start', 'none')
        else:
            group = 'select' if kind in ('start', 'choose') else kind.split('-')[0]
            valid_state = group in ('select', 'rank', 'file')
        report(valid_state, '%s: declared state %s belongs to phase %d' % (label, kind, phase))
        try:
            wk, rook, bk = a['pos'].split()
            position = board(wk, rook, bk)
            node = find(graph, position, kind)
        except (AssertionError, ValueError, KeyError, TypeError) as exc:
            report(False, '%s: invalid answer position or state (%s, %s): %s' % (label, a.get('pos'), kind, exc))
            continue
        allowed = graph['edges'][node]
        arrows = (a.get('moves', '') + ' ' + a.get('alternatives', '')).split()
        arrows_match = sorted(arrows) == sorted(allowed)
        report(arrows_match,
               '%s %s: permitted moves %s; answer arrows %s' % (label, kind, sorted(allowed), arrows))
        expected_san = sorted(position.san(chess.Move.from_uci(move)) for move in allowed)
        notation = a['notation'].strip()
        if a['continuations']:
            # A line with several moves carries move numbers, as in the game scores.
            first = re.fullmatch(r'1\.(\S+)', notation)
            white = a['continuations'][0].split()[1::2]
            numbered = bool(first) and [m.split('.')[0] for m in white] == [str(i) for i in range(2, len(white) + 2)]
            report(numbered, '%s: the line with several moves numbers every White move' % label)
            if first:
                notation = first[1]
        printed = [m for m in re.split(r'[\s,;/·()]+|\bor\b', notation) if m]
        notation_matches = sorted(printed) == expected_san
        report(notation_matches, '%s: printed notation %s; expected %s' % (label, printed, expected_san))
        if not (same and valid_state and arrows_match and notation_matches):
            continue
        rules = []
        for move in arrows:
            if graph['labels'][node, move] not in rules:
                rules.append(graph['labels'][node, move])
        report(all(rule.startswith(f'{phase}.') for rule in rules), '%s: the method plays a rule of phase %d' % (label, phase))
        heading = re.search(r'<a id="a%d-%s"[^>]*>A%s</a></b><figcaption><b>(.*?)</b>' % (phase, label.split('.')[1], label), html, re.S)
        expected_heading = ' or '.join('<a href="#%s">%s</a>' % (rule_anchor(rule, 'guide-'), rule) for rule in rules)
        report(bool(heading) and heading[1] == expected_heading,
               '%s: the answer names and links %s in the playing instructions' % (label, ' or '.join(rules)))
        for move, replies in allowed.items():
            coverage[group].update(practice_move_rules(graph, node, move))
            for reply, successor in replies.items():
                if reply == '-':
                    continue
                placement = graph['nodes'][successor]['fen'].split()[0]
                for other in questions_by_placement.get(placement, set()) - {label}:
                    line = position.variation_san([chess.Move.from_uci(move), chess.Move.from_uci(reply)])
                    overlaps.append('%s -> %s (%s)' % (label, other, line))
        if a['continuations']:
            try:
                if len(allowed) != 1 or len(a['continuations']) != 1:
                    raise ValueError('expected one first move and one continuation')
                rules = continuation_rules(graph, node, position, next(iter(allowed)), a['continuations'][0])
            except (KeyError, ValueError) as exc:
                report(False, '%s: invalid printed continuation: %s' % (label, exc))
            else:
                coverage[group].update(rules)
                report(True, '%s: printed continuation follows the method to checkmate' % label)
        if group == 'select' and all(graph['labels'][node, m].startswith('2.') for m in allowed):
            axes = [axis for i, axis in enumerate(('file', 'rank'))
                    if min(wk[i], bk[i]) < rook[i] < max(wk[i], bk[i])]
            if axes:
                coverage[group].add(' and '.join(axes))
    report(not overlaps, 'practice: questions showing another question after a White move and Black reply: %s' % sorted(overlaps))
    required = {
        'build': {'1.1', '1.2', '1.3', '1.4'},
        'corner': {'0.%d(%d)' % (orientation, step) for orientation in (1, 2) for step in (1, 2, 3)},
    }
    for group, axis in (('rank', 'R'), ('file', 'F')):
        required[group] = {'2.' + axis + step for step in ('1', '2', '3', '4 check', '4 mate', '5', '5(1)', '5(2)', '6', '7')}
    for group, rules in required.items():
        missing = sorted(rules - coverage[group])
        report(not missing, '%s exercises: missing cases %s' % (group, missing))

# ---- 2. game scores ----------------------------------------------------
def follow(g, game, first_kind, name, length, longest_from=1):
    """Check the full game and the longest-defence claim from its stated move."""
    b = game.board(); n = find(g, b, first_kind)
    ok_white = ok_black = True; moves = 0
    node = game
    while node.variations:
        w = node.variations[0]; moves += 1
        if moves == longest_from:
            remaining = length - moves + 1
            report(g['nodes'][n]['value'] == remaining, '%s: %d White moves remain at move %d' % (name, remaining, moves))
        if w.move.uci() not in g['edges'][n]: ok_white = False; print('      not permitted:', b.fullmove_number, w.move.uci(), sorted(g['edges'][n])); break
        replies = g['edges'][n][w.move.uci()]
        b.push(w.move)
        if not w.variations: break
        r = w.variations[0]
        best = max(g['nodes'][t]['value'] for t in replies.values())
        t = replies[r.move.uci()]
        if moves >= longest_from and g['nodes'][t]['value'] != best: ok_black = False; print('      not a longest reply:', b.fullmove_number, r.move.uci(), g['nodes'][t]['value'], best)
        if moves >= longest_from and g['nodes'][t]['value'] != length - moves: ok_black = False
        b.push(r.move); n = t; node = r
    report(ok_white, '%s: all %d White moves are permitted by the program' % (name, moves))
    report(ok_black, '%s: Black plays a longest defence from move %d' % (name, longest_from))
    report(b.is_checkmate() and moves == length, '%s: ends in checkmate on White move %d' % (name, length))

def variations(g, game, first_kind, name, numbered=True):
    """Check rule numbers and names throughout the score and collect reply lengths at each branch."""
    out = []
    mismatches = []
    def walk(node, n, b):
        for white in node.variations:
            move = white.move.uci()
            assert move in g['edges'][n], (name, move)
            rule_name = g['labels'][n, move] if numbered else g['labels'][n, move].split(' ', 1)[1]
            if white.comment.rstrip('.') != rule_name:
                mismatches.append((b.fullmove_number, b.san(white.move), white.comment, rule_name))
            replies = g['edges'][n][move]
            after_white = b.copy()
            after_white.push(white.move)
            for index, black in enumerate(white.variations):
                target = replies[black.move.uci()]
                after_black = after_white.copy()
                after_black.push(black.move)
                out.append((b.fullmove_number, black.move.uci(), g['nodes'][target]['value'], index == 0))
                walk(black, target, after_black)
    walk(game, find(g, game.board(), first_kind), game.board())
    report(not mismatches, f'{name}: rule-name differences in PGN annotations: {mismatches}')
    return out

def main():
    html = open(sys.argv[1], encoding='utf-8').read()
    cur = load(sys.argv[2]); old = load(sys.argv[3]) if len(sys.argv) > 3 else None
    print('current graph source identity:', cur['source'], '| earlier:', old and old['source'])
    print('\n== boards'); check_boards(html, cur, old)
    scores = dict(re.findall(r'<pre id="([\w-]+)">(.*?)</pre>', html, re.S))
    games = {k: chess.pgn.read_game(io.StringIO(v.replace('&amp;', '&'))) for k, v in scores.items()}
    print('\n== game scores')
    follow(cur, games['rank-pgn'], 'start', 'rank game', 19, longest_from=9)
    follow(cur, games['file-pgn'], 'start', 'file game', 19, longest_from=9)
    follow(cur, games['pgn'], 'start', '37-move rank game', 37)
    follow(cur, games['longest-file-pgn'], 'start', '37-move file game', 37)
    if old:
        for key in ('old-pgn', 'file-old-pgn'):
            follow(old, games[key], 'start', f'47-move game (earlier method, {key})', 47)
    for key, game in games.items():
        graph = old if key in ('old-pgn', 'file-old-pgn') else cur
        if graph is None:
            continue
        for move, reply, value, main in variations(graph, game, 'start', key, numbered=graph is cur):
            if not main:
                print('      %s after White move %d, reply %s: %d White moves remain%s' % (key, move, reply, value, ' (main line)' if main else ''))
    print('\n== counts over all starts')
    roots = [n for n, nd in cur['nodes'].items() if nd['root']]
    c = collections.Counter()
    for n in roots:
        mem = cur['nodes'][n]['memory']
        if 'phase: Trap ' in mem: c['corner'] += 1
        elif 'phase: Build' in mem:
            labs = {cur['labels'][(n, m)][:3] for m in cur['edges'][n]}
            assert len(labs) == 1
            c['direct build' if labs == {'1.1'} else 'preparation'] += 1
        else:
            b = chess.Board(cur['nodes'][n]['fen'])
            K, R, k = b.king(True), next(iter(b.pieces(chess.ROOK, True))), b.king(False)
            rk = (chess.square_rank(K) - chess.square_rank(R)) * (chess.square_rank(k) - chess.square_rank(R)) < 0
            fl = (chess.square_file(K) - chess.square_file(R)) * (chess.square_file(k) - chess.square_file(R)) < 0
            c['cage play'] += 1; c['cage: rank only' if rk and not fl else 'cage: file only' if fl and not rk else 'cage: both'] += 1
    print('     ', dict(c), 'total', len(roots))
    report((len(roots), c['cage play'], c['direct build'], c['preparation'], c['corner']) == (175168, 87800, 82404, 4908, 56), 'entry: 175,168 = 87,800 cage play + 82,404 direct builds + 4,908 preparations + 56 corner finishes')
    pct = [100 * c[k] / len(roots) for k in ('cage play', 'direct build', 'preparation')]
    report(49.5 < pct[0] < 50.5 and 45 < pct[1] < 50 and 2.5 < pct[2] < 3.5, 'entry: about half %.1f%%, nearly half %.1f%%, about 3%% %.1f%%' % tuple(pct))
    report(c['cage: rank only'] == c['cage: file only'] == 37628, 'file-reference: 37,628 starts call for file play alone, as many for rank play alone')
    report(max(cur['nodes'][n]['value'] for n in roots) == 37, 'longest: longest game of the current method is 37 White moves')
    report('The maximum was <a href="#chapter-comparison"><strong>37 White moves</strong></a>' in html,
           'Why the method works links the maximum to the chapter A longest defence')
    report('<a href="#chapter-comparison">See the game in the book.</a>' in html,
           'How long does mate take? links the chapter A longest defence')
    mean = sum(cur['nodes'][n]['value'] for n in roots) / len(roots)
    report(round(mean, 2) == 18.14, 'start: mean of the longest games over all starts is %.4f (book: 18.14)' % mean)
    # "Why keep the same direction?": Kc2 Rg3 against Ka4
    b = board('c2', 'g3', 'a4'); n = find(cur, b, 'start')
    after = {r: cur['nodes'][t]['value'] for r, t in cur['edges'][n].get('g3g4', {}).items()}
    report(set(cur['edges'][n]) == {'g3g4'} and 'Some(Rank)' in cur['nodes'][n]['memory'] and cur['nodes'][n]['value'] == 20
           and after == {'a4a3': 2, 'a4a5': 19, 'a4b5': 18},
           'build box: the method plays only 1.Rg4+ (rank play), 20 moves at most; then %s' % after)
    b = board('c2', 'b3', 'a4', white=False)
    report([m.uci() for m in b.legal_moves] == ['a4a5'], 'build box: after 1.Rb3 Black has only ...Ka5')
    b = board('c2', 'b3', 'a5'); f = find(cur, b, 'file'); s = find(cur, b, 'start')
    report(cur['nodes'][f]['value'] == 9, 'build box: Kc2 Rb3 against Ka5 in file play needs at most 9 more moves, 10 with Rb3')
    print('      the same position as a new start, where rank play may also be chosen: at most %d' % cur['nodes'][s]['value'])
    if old: report(max(old['nodes'][n]['value'] for n in old['nodes'] if old['nodes'][n]['root']) == 47, 'longest: longest game of the earlier method is 47 White moves')

    print('\n== practice: the printed answers')
    check_practice(html, cur)
    print('\n== single claims')
    # four: every legal reply to 3.Rh1 permits a direct build
    b = board('c3', 'h1', 'e2', white=False); ok = True; seen = []
    for m in b.legal_moves:
        b2 = b.copy(); b2.push(m); n = find(cur, b2, 'none')
        labs = {cur['labels'][(n, x)][:3] for x in cur['edges'][n]}; seen.append((m.uci(), sorted(cur['edges'][n])))
        ok &= labs == {'1.1'}
    report(ok, 'four: each legal reply to 3.Rh1 permits a direct build %s' % seen)
    # ---- claims added in the chapter revision (6b0e0ae0) ----
    def permits(wk, rook, bk, kind): return sorted(cur['edges'][find(cur, board(wk, rook, bk), kind)])
    def after_black(wk, rook, bk, kind):
        """White moves still needed after each legal Black reply, in the given state."""
        b = board(wk, rook, bk, white=False); out = {}
        for m in b.legal_moves:
            b2 = b.copy(); b2.push(m); out[m.uci()[2:]] = cur['nodes'][find(cur, b2, kind)]['value']
        return out
    v = after_black('d4', 'h5', 'c6', 'rank')
    report(v['b6'] == max(v.values()), 'approach-why: ...Kb6 delays mate as long as any reply %s' % sorted(v.items()))
    report(permits('c6', 'h7', 'a8', 'rank') == ['c6b6'] and permits('b6', 'h7', 'b8', 'rank') == ['h7h8'], 'approach-edge: Kb6, then Rh8 after the forced ...Kb8')
    report(permits('c4', 'h6', 'a5', 'rank-reply') == ['h6g6'] and permits('c4', 'g6', 'a4', 'rank-finish') == ['g6a6'], 'early-check board 4: after Rh6+ Ka5 mate in two by Rg6 Ka4 Ra6#')
    got = {bk: (permits('b5', 'h6', bk, 'rank'), cur['labels'][(find(cur, board('b5', 'h6', bk), 'rank'), 'h6h7')]) for bk in ('b7', 'a8', 'b8')}
    report(all(x[0] == ['h6h7'] for x in got.values()), 'early-check board 5: after Kb5 every reply is answered by Rh7 %s' % got)
    got = {bk: (permits('c5', 'h6', bk, 'rank'), cur['labels'][(find(cur, board('c5', 'h6', bk), 'rank'), 'h6h7')]) for bk in ('c7', 'a7', 'a8', 'b8', 'c8')}
    report(all(x[0] == ['h6h7'] for x in got.values()) and 'opposition' in got['c7'][1] and 'trap' in got['a7'][1], 'early-check board 6: after Kc5 every reply is answered by Rh7 %s' % got)
    # Black chases the rook along rank six until the kings face each other.
    b = board('e4', 'h5', 'g6')
    n = find(cur, b, 'rank')
    for white, black in [('Ra5', 'Kf6'), ('Rb5', 'Ke6')]:
        w = b.push_san(white).uci()
        r = b.push_san(black).uci()
        n = cur['edges'][n][w][r]
    check = b.push_san('Rb6+').uci()
    retreats = {'e6d7', 'e6e7', 'e6f7'}
    report(set(cur['edges'][n]) == {check} and set(cur['edges'][n][check]) == retreats
           and b.is_check() and {move.uci() for move in b.legal_moves} == retreats,
           'rook: Ra5 Kf6 Rb5 Ke6 Rb6+ forces Black onto rank seven')
    # early-check comparison, see the review text
    def val(wk, rook, bk, kind, graph):
        return graph['nodes'][find(graph, board(wk, rook, bk), kind)]['value']
    for g, nm in ((cur, 'current'), (old, 'earlier')):
        if not g: continue
        print('      %s method: Kc4 Rh5 vs Ka6 (early-check) %d' % (nm, val('c4', 'h5', 'a6', 'rank', g)))
        for bk in ('b6', 'a7', 'b7'):
            print('         after Kb4 and ...K%s: %d more' % (bk, val('b4', 'h5', bk, 'rank', g)))
    print('\ndifferences:', bad)

if __name__ == '__main__':
    main()
    sys.exit(bool(bad))
