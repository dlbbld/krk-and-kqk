#!/usr/bin/env python3
"""Check the boards, game scores, counts and move-count claims of the book's HTML.

Written for the review of the book's HTML at d6ff4d13 and brought up to the
chapter revision at 6b0e0ae0, which has sections and no page numbers, and to
the edition at 6d10a0a7 (mean, and the 20-against-10 comparison). Every board with a
White arrow is compared with the complete set of moves the program permits
in that position and state; Black's replies are checked with python-chess.
The four game scores are followed move by move: every White move must be
permitted and every main-line Black reply must be a longest defence. The
boards and the score that show the earlier method are compared with the
earlier method's own graph.

Run from the repository root:
    target/release/krk_daniel --half graph > /tmp/half-graph.tsv
    python3 review-process/review/krk_half_method_book_html_check.py \\
        docs/methods/illustrated/krk-half-board-method-book.html /tmp/half-graph.tsv [EARLIER.tsv]

EARLIER.tsv is the same graph export from the earlier method: build commit
e17384b026dc40841afead8103995a4635c69dd0 in a separate folder (its build-id is
584796f78a4b951f) and run its `krk_daniel --half graph`. Without it the
earlier-method boards and the 47-move score are not checked.
"""
import collections, io, re, sys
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
 'start': {2: 'rank', 3: 'rank'}, 'opposition': {1: 'rank'}, 'mate': {1: 'rank'},
 'rook': {1: 'rank', 3: 'rank', 4: 'rank'}, 'approach': {1: 'rank', 2: 'rank', 3: 'rank', 4: 'rank', 5: 'rank'},
 'approach-why': {2: 'rank', 3: 'rank', 4: 'rank'}, 'approach-edge': {1: 'rank'},
 'trap': {1: 'rank', 3: 'rank', 4: 'rank-reply'},
 'early-check': {5: 'rank', 6: 'rank'},      # board 1 shows the earlier method's move
 'game': {1: 'start', 3: 'rank', 4: 'rank', 5: 'rank', 6: 'rank'}, 'last': {i: 'rank' for i in range(1, 7)},
 'finish': {2: 'rank'}, 'build': {1: 'start', 2: 'start', 3: 'start', 4: 'start'},
 'edge': {1: 'start', 3: 'none', 4: 'none', 5: 'none'}, 'four': {1: 'none', 3: 'none'},
 'zero': {1: 'start', 2: 'corner2', 4: 'start', 5: 'corner2'},
 'file': {1: 'file', 4: 'file', 5: 'file'},
 'file-start': {1: 'start', 3: 'file', 4: 'file', 5: 'file', 6: 'file'}, 'file-edge': {i: 'file' for i in range(1, 7)},
 'file-finish': {2: 'file'},
 # the worked answers carry boards since d4305108
 'practice-answers': {1: 'rank', 2: 'file', 3: 'start', 5: 'rank-reply', 6: 'start'},
 'test-answers': {2: 'rank', 3: 'rank', 4: 'rank', 6: 'rank', 8: 'rank-reply'},
}
OLD = {('early-check', 1): 'rank', ('longest', 1): 'rank'}

def boards(html):
    for page, (sid, body) in enumerate(re.findall(r'<section id="([\w-]+)"(.*?)</section>', html, re.S), 1):
        for i, f in enumerate(re.findall(r'<figure ([^>]*)>', body), 1):
            yield page, sid, i, dict(re.findall(r'data-(\w+)(?:="([^"]*)")?', f))

def check_boards(html, cur, old):
    n_white = n_black = 0
    for page, sid, i, d in boards(html):
        wk, rook, bk = d['pos'].split()
        tag = '%s board %d (%s)' % (sid, i, d['pos'])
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
            continue
        shown = set((d.get('moves', '') + ' ' + d.get('alternatives', '')).split())
        if not shown: continue
        g, kind, which = cur, MODE.get(sid, {}).get(i), 'current'
        if (sid, i) in OLD: g, kind, which = old, OLD[(sid, i)], 'earlier'
        if g is None:
            print('skip  ' + tag + ': earlier method, no earlier graph given'); continue
        if kind is None:
            report(False, tag + ': no state assigned'); continue
        b = board(wk, rook, bk)
        if sid == 'build' and i in (3, 4):          # the same start, drawn once per direction
            kind = 'start'
        n = find(g, b, kind)
        prog = set(g['edges'][n])
        n_white += 1
        labs = '/'.join(sorted({g['labels'][(n, m)] for m in prog}))
        report(shown == prog, '%s: %s method permits %s [%s]; book shows %s' % (tag, which, sorted(prog), labs, sorted(shown)))
        if 'unsafe' in d:
            b2 = b.copy(); b2.push_uci(d['unsafe'])
            report(any(m.to_square == chess.parse_square(d['unsafe'][2:]) for m in b2.legal_moves), tag + ': crossed move %s loses the rook' % d['unsafe'])
        if 'approach' in d and kind in ('rank', 'file', 'start'):
            # the ringed square is where the program's king walk ends if Black passes
            pass
    print('boards with White arrows compared: %d; Black reply checks: %d' % (n_white, n_black))

# ---- 2. game scores ----------------------------------------------------
def follow(g, game, first_kind, name, want_value):
    """Every White move permitted, every main-line Black reply a longest defence."""
    b = game.board(); n = find(g, b, first_kind)
    report(g['nodes'][n]['value'] == want_value, '%s: the program gives %d White moves from the start (book: %d)' % (name, g['nodes'][n]['value'], want_value))
    ok_white = ok_black = True; moves = 0
    node = game
    while node.variations:
        w = node.variations[0]; moves += 1
        if w.move.uci() not in g['edges'][n]: ok_white = False; print('      not permitted:', b.fullmove_number, w.move.uci(), sorted(g['edges'][n])); break
        replies = g['edges'][n][w.move.uci()]
        b.push(w.move)
        if not w.variations: break
        r = w.variations[0]
        best = max(g['nodes'][t]['value'] for t in replies.values())
        t = replies[r.move.uci()]
        if g['nodes'][t]['value'] != best: ok_black = False; print('      not a longest reply:', b.fullmove_number, r.move.uci(), g['nodes'][t]['value'], best)
        if g['nodes'][t]['value'] != want_value - moves: ok_black = False
        b.push(r.move); n = t; node = r
    report(ok_white, '%s: all %d White moves are permitted by the program' % (name, moves))
    report(ok_black, '%s: every main-line Black reply is a longest defence' % name)
    report(b.is_checkmate(), '%s: ends in checkmate' % name)

def variations(g, game, first_kind, name):
    """Each variation: White moves permitted; report its length from the branch point."""
    out = []
    def walk(node, n, b):
        # node: position with White to move; n graph node
        if not node.variations: return
        w = node.variations[0]
        assert w.move.uci() in g['edges'][n], (name, w.move.uci())
        replies = g['edges'][n][w.move.uci()]
        b2 = b.copy(); b2.push(w.move)
        for r in w.variations:
            t = replies[r.move.uci()]
            b3 = b2.copy(); b3.push(r.move)
            out.append((b2.fullmove_number, r.move.uci(), g['nodes'][t]['value'], w.variations.index(r) == 0))
            walk(r, t, b3)
    walk(game, find(g, game.board(), first_kind), game.board())
    return out

def main():
    html = open(sys.argv[1], encoding='utf-8').read()
    cur = load(sys.argv[2]); old = load(sys.argv[3]) if len(sys.argv) > 3 else None
    print('current graph source identity:', cur['source'], '| earlier:', old and old['source'])
    print('\n== boards'); check_boards(html, cur, old)
    scores = dict(re.findall(r'<pre id="([\w-]+)">(.*?)</pre>', html, re.S))
    games = {k: chess.pgn.read_game(io.StringIO(v.replace('&amp;', '&'))) for k, v in scores.items()}
    print('\n== game scores')
    follow(cur, games['rank-pgn'], 'start', 'rank game', 13)
    follow(cur, games['file-pgn'], 'start', 'file game', 13)
    follow(cur, games['pgn'], 'start', '37-move game', 37)
    if old: follow(old, games['old-pgn'], 'start', '47-move game (earlier method)', 47)
    for key in ('rank-pgn', 'file-pgn'):
        for move, reply, value, main in variations(cur, games[key], 'start', key):
            if not main or (move, key) in ((9, 'rank-pgn'), (11, 'rank-pgn'), (9, 'file-pgn'), (11, 'file-pgn'), (5, 'rank-pgn'), (1, 'rank-pgn'), (5, 'file-pgn'), (1, 'file-pgn')):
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

    print('\n== practice and final test: the printed answers')
    ANSWERS = [  # name, state, White king, rook, Black king, the complete permitted set
     ('practice A Ra5', 'rank', 'h1', 'a2', 'e6', ['a2a5']),
     ('practice B Ke4', 'file', 'f3', 'd8', 'c3', ['f3e4']),
     ('practice C Rh3, Rg1 or Rg8', 'start', 'f3', 'g3', 'd2', ['g3h3', 'g3g1', 'g3g8']),
     ('practice D Ra6+', 'rank', 'e4', 'a5', 'e6', ['a5a6']),
     ('practice E Rb5', 'rank-reply', 'f3', 'a5', 'h4', ['a5b5']),
     ('practice E Rh5#', 'rank-finish', 'f3', 'b5', 'h3', ['b5h5']),
     ('practice F Rf6', 'start', 'h3', 'g6', 'h1', ['g6f6']),
     ('practice F Rf7', 'corner2', 'h3', 'f6', 'g1', ['f6f7']),
     ('practice F Rf1#', 'corner3', 'h3', 'f7', 'h1', ['f7f1']),
     ('test A Ra7+', 'rank', 'd5', 'a6', 'd7', ['a6a7']),
     ('test B Ra6', 'rank', 'e5', 'd6', 'e7', ['d6a6']),
     ('test C Kc4', 'rank', 'b3', 'h5', 'f6', ['b3c4']),
     ('test D Ra5', 'rank', 'e4', 'h5', 'f6', ['h5a5']),
     ('test E ...Ke6 Ra6+', 'rank', 'e4', 'a5', 'e6', ['a5a6']),
     ('test E ...Ke7 Ra6', 'rank', 'e4', 'a5', 'e7', ['a5a6']),
     ('test E ...Kf7 Ra6', 'rank', 'e4', 'a5', 'f7', ['a5a6']),
     ('test E ...Kg7 Ra6', 'rank', 'e4', 'a5', 'g7', ['a5a6']),
     ('test E ...Kg6 Kf4', 'rank', 'e4', 'a5', 'g6', ['e4f4']),
     ('test F Kc4', 'rank', 'd4', 'h5', 'b6', ['d4c4']),
     ('test F then ...Ka6 Rh6+', 'rank', 'c4', 'h5', 'a6', ['h5h6']),
    ]
    for nm, kind, wk, rook, bk, want in ANSWERS:
        got = sorted(cur['edges'][find(cur, board(wk, rook, bk), kind)])
        report(got == sorted(want), '%s: program permits %s' % (nm, got))
    b = board('e4', 'a5', 'f6', white=False)
    report(sorted(m.uci()[2:] for m in b.legal_moves) == ['e6', 'e7', 'f7', 'g6', 'g7'], 'test E: Black has exactly the five moves named')
    b = board('d5', 'a7', 'd7', white=False)
    report(sorted(m.uci()[2:] for m in b.legal_moves) == ['c8', 'd8', 'e8'], 'test A: after Ra7+ only ...Kc8, ...Kd8, ...Ke8')
    print('\n== single claims')
    def val(wk, rook, bk, kind, g=cur): return g['nodes'][find(g, board(wk, rook, bk), kind)]['value']
    report(val('c3', 'b3', 'e2', 'start') == 25, 'test I: Kc3 Rb3 vs Ke2 is mate by move 25 at the latest')
    # file-finish exercise: the last board of section 'four', Kc3 Rd1 vs Kf2 with Black to move, played out in file play
    b = board('c3', 'd1', 'f2', white=False); after = {}
    for m in b.legal_moves:
        b2 = b.copy(); b2.push(m); after[m.uci()[2:]] = find(cur, b2, 'choose')
    vals = {sq: cur['nodes'][n]['value'] for sq, n in after.items()}
    report(max(vals.values()) == 18 and [sq for sq in vals if vals[sq] == 18] == ['e2'], 'file-finish exercise: after 4.Rd1 at most 18 more moves, only after ...Ke2 %s' % sorted(vals.items()))
    report(sorted(cur['edges'][after['e2']]) == ['d1d8'], 'file-finish exercise: after ...Ke2 the program permits only Rd8 (the rook is attacked)')
    seen, stack, axes = set(), list(after.values()), set()
    while stack:
        n = stack.pop()
        if n in seen or n == '-': continue
        seen.add(n)
        if n not in after.values(): axes.add(cur['nodes'][n]['memory'].split('axis: ')[1].split(',')[0])
        for bs in cur['edges'][n].values(): stack.extend(bs.values())
    report(axes == {'Some(File)'}, 'file-finish exercise: every position after the direction is chosen is file play (%d positions)' % len(seen))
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
    v = after_black('d5', 'h6', 'c7', 'rank'); top = sorted(k for k in v if v[k] == max(v.values()))
    report(top == ['b7', 'd7', 'd8'], 'game box: after 5.Kd5 the longest defences are ...Kb7, ...Kd7, ...Kd8 %s' % sorted(v.items()))
    report(permits('d5', 'h6', 'b7', 'rank') == ['d5c5'] and permits('d5', 'h6', 'd7', 'rank') == ['h6h7'] and permits('d5', 'h6', 'd8', 'rank') == ['h6h7'], 'game box: 5...Kb7 6.Kc5; 5...Kd7 6.Rh7+; 5...Kd8 6.Rh7')
    b = board('f6', 'b7', 'h8'); ok = True
    for w, forced in (('b7b8', 'h8h7'), ('b8a8', 'h7h6'), ('a8h8', None)):
        b.push_uci(w); ok &= [m.uci() for m in b.legal_moves] == ([forced] if forced else [])
        if forced: b.push_uci(forced)
    report(ok and b.is_checkmate(), 'finish box: 12.Rb8+ Kh7 13.Ra8 Kh6 14.Rh8# is forced and mate, one move more than 12.Kg6 Kg8 13.Rb8#')
    report(permits('c4', 'h6', 'a5', 'rank-reply') == ['h6g6'] and permits('c4', 'g6', 'a4', 'rank-finish') == ['g6a6'], 'early-check board 4: after Rh6+ Ka5 mate in two by Rg6 Ka4 Ra6#')
    got = {bk: (permits('b5', 'h6', bk, 'rank'), cur['labels'][(find(cur, board('b5', 'h6', bk), 'rank'), 'h6h7')]) for bk in ('b7', 'a8', 'b8')}
    report(all(x[0] == ['h6h7'] for x in got.values()), 'early-check board 5: after Kb5 every reply is answered by Rh7 %s' % got)
    got = {bk: (permits('c5', 'h6', bk, 'rank'), cur['labels'][(find(cur, board('c5', 'h6', bk), 'rank'), 'h6h7')]) for bk in ('c7', 'a7', 'a8', 'b8', 'c8')}
    report(all(x[0] == ['h6h7'] for x in got.values()) and 'opposition' in got['c7'][1] and 'trap' in got['a7'][1], 'early-check board 6: after Kc5 every reply is answered by Rh7 %s' % got)
    # early-check comparison, see the review text
    for g, nm in ((cur, 'current'), (old, 'earlier')):
        if not g: continue
        print('      %s method: Kc4 Rh5 vs Ka6 (early-check) %d' % (nm, val('c4', 'h5', 'a6', 'rank', g)))
        for bk in ('b6', 'a7', 'b7'):
            print('         after Kb4 and ...K%s: %d more' % (bk, val('b4', 'h5', bk, 'rank', g)))
    print('\ndifferences:', bad)

main()
