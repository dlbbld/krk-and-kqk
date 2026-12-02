"""Build the six illustrated companions from their annotated, checked PGNs.

Requires chess, reportlab and svglib. SVGs and Markdown are repository sources;
PDF reading copies go to output/pdf/. This renderer supplies no playing moves.
Run illustrated_guides_check.py separately to check the current controllers.
"""
import argparse
from collections import OrderedDict
import io
import json
import math
from pathlib import Path
import re
from rule_labels import legacy, number, translate
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET

import chess
import chess.pgn
import chess.svg
from reportlab.graphics import renderPDF
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Preformatted
from svglib.svglib import svg2rlg

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / 'docs/methods/illustrated'
PGNS = ROOT / 'docs/methods/examples'
PDFS = ROOT / 'output/pdf'
INK = '#233d43'
ACCENT = '#256d68'
MUTED = '#53656a'
PAPER = '#fffefb'
LOCK_RING = '#be6b76'
RULE = re.compile(r'\[%rule ([\w.()]+)\]')
PHASE = re.compile(r'\[%phase ([\w]+)\]')
META = re.compile(r'\[%[^]]+\]\s*')

SPECS = [
    dict(key='krk-half-board', method='half', title='KRK half-board',
         subtitle='Build a fence, then move it closer. Drive Black to the edge.',
         instruction='krk-half-board-method.md',
         idea='Check first for the rare corner start, where three rook moves mate. Otherwise a rook fence (the rook\'s rank or file, which bounds the half cage) separates the kings. Our king approaches behind it. '
              'A check in king opposition is answered by a retreat into a smaller cage; at the edge, it is mate. '
              'A check with mate trap is answered either by that retreat or, if Black refuses, by the trap mate: a rook waiting move, then mate. '
              'The mate-trap check itself is not the mating move. '
              'The games show how to build the fence, approach with the king, shrink the cage and complete the mate. Tightening, evading and waiting prepare the checks.',
         main=[('krk-half-illustrated-complete-rank', 'Rank play: build, shrink and mate'),
               ('krk-half-illustrated-complete-file', 'File play: build, shrink and mate')],
         show_variations=True,
         phase_zero=[('krk-half-illustrated-trap', '0.1 Kings sharing a file'),
                     ('krk-half-illustrated-phase-zero-file', '0.2 Kings sharing a rank')],
         extras=[('krk-half-illustrated-corner', '1.4: leave an occupied corner for another corner'),
                 ('krk-half-illustrated-two-corners', '1.4: two safe corners, either may be played'),
                 ('krk-half-illustrated-tie-file', '1.1: a tied choice, the smallest file cage'),
                 ('krk-half-illustrated-tie-rank', '1.1: the same position, the smallest rank cage'),
                 ('krk-half-illustrated-both-cages-rank', '2.R1: both half cages exist, rank play chosen'),
                 ('krk-half-illustrated-both-cages-file', '2.F1: the same position, file play chosen')],
         positions=[
             ('Two independent choices', 'With Kc4/Rd1 against Ka6, 1.1 allows Rb1 or Rd5, the smallest file and rank cages respectively. With Ke3/Rc5 against Ka7 both cages already exist. Choose rank play with Rc6 or file play with Rb5 and keep that direction. The short entry cases play each of these four moves on to mate.'),
             ('An attacked rook square', 'With Kb1/Rh1 against Kd2, 1.1 permits Rc1 because our king guards c1. With Kc5/Rb6 against Ka7 in rank play, our king guards the attacked rook, yet 2.R3 still plays Rh6.'),
             ('A corner start on the last rank', 'With Ka3/Rb8 against Ka1, 1.Rc8 Kb1 puts the rook on rank 8. Its waiting step goes back one square to c7. After 2...Ka1, 3.Rc1 is mate. The file-mate game starting with Kc1/Rb2 against Ka1 also shows phase zero taking priority over an existing file cage. In that position Kc2 and every rook move along rank 2 would stalemate Black, and no move mates at once.'),
             ('How far the rook moves', 'With Kb2/Rc3 against Ka7 in rank play, 2.R1 tightens three ranks at once with Rc6. With Kd1/Rb2 against Ke3, 2.R7 waits by moving to the far edge with Ra2. In the game combining both checks, 5.Rd7+ Ka6 6.Rh7 takes the rook to the far edge for the trap mate.'),
         ],
         longest=('krk-half-illustrated-longest', 'The longest defence: 37 White moves'),
         overview_game=1,
         overview=[(3, 'Build the fence', 'First reach the edge, then a corner. Move 3 builds the depth-five cage.'),
                   (5, 'The early mate trap', 'After 5...Kc6 the rank cage has depth four. The refusal 5...Ka4 mates on move 7.'),
                   (15, 'Check at the edge', 'After Black retreats from the trap, further shrinking and king play lead to mate on move 15.')],
         scope='Both games start without a cage and keep the chosen direction after building it. Game 2 exchanges ranks and files in Game 1. The overview checkpoints come from Game 1.',
         mate_note='In a mating diagram Black\'s king stands on the rook\'s rank or file, so there is no half cage. Pale squares show the mating line, and the square of Black’s king is light orange.',
         rule_note='First follow the two phase-zero examples, each shown in three diagrams. The second exchanges ranks and files in the first. The file-mate example is named for the mating line; the kings start on the same rank. The two ordinary games then reach an edge line and a corner before building the cage on move 3. The mate-trap check comes early, on move 5: refusal ends in mate on move 7, while retreat leaves a depth-four cage and the main line continues to move 15. Follow the refusal variation first, then resume the retreating main line. The opposition check comes later, and all seven rules occur. The first two king approach moves are diagonal, then straight.',
         rule_map_note='The map gives the first illustrated occurrence of each rule. For 0.1 and 0.2, the diagram shows the first move of the manoeuvre and the complete line shows all three.',
         step_notation_note='A parenthesized number such as 0.1(1) denotes a numbered step of the manoeuvre in that rule. 2.R5(1) and 2.R5(2), like 2.F5(1) and 2.F5(2), denote the two moves of the trap mate that follows rule 2.R5 or 2.F5.',
         phases='Phase 0, the rare corner start, mates with three rook moves. Phase 1 builds the half cage. Phase 2 selects and keeps rank or file play, shrinks the cage and mates.'),
    dict(key='krk-quarter-board', method='quarter', title='KRK quarter-board',
         subtitle='Connect the pieces. Reduce the rectangle. Prepare mate.',
         instruction='krk-quarter-board-method.md',
         idea='First connect the king and rook: our king guards the rook. This guard is the central feature of the cage play. '
              'Once connected, the pieces stay connected except during the rare corner start mate and on the mating move of phase five. '
              'The rook and two board edges confine Black to a rectangle. '
              'The rectangle is reduced to one line. The pieces then reach their cage lock squares, '
              'leaving Black two neighbouring edge squares. A waiting move forces the corner when necessary; then the rook mates.',
         main=[('krk-quarter-illustrated-complete-rank', 'Rank finish: connect, build and shrink'),
               ('krk-quarter-illustrated-complete-file', 'File finish: the same game transposed')],
         extras=[('krk-quarter-illustrated-c1', 'C1: the rare corner start mate before connection'),
                 ('krk-quarter-illustrated-c1-mate', 'C1: the rare corner start mate\'s single mating move'),
                 ('krk-quarter-illustrated-c1-file', 'C1: the rare corner start mate with the kings sharing a file'),
                 ('krk-quarter-illustrated-c1-rank-mate', 'C1: the single mating move with the kings sharing a rank'),
                 ('krk-quarter-illustrated-b1', 'B1: the rare corner start mate after connection'),
                 ('krk-quarter-illustrated-two-replies', '2.3: two replies lead to different phases'),
                 ('krk-quarter-illustrated-rank', 'C4: prepare the connection'),
                 ('krk-quarter-illustrated-rank', 'C2: connect with a valid quarter cage', 2),
                 ('krk-quarter-illustrated-approach-rank', '3.3: the other approach move, along the file'),
                 ('krk-quarter-illustrated-diagonal', '4.R4: the diagonal king step'),
                 ('krk-quarter-illustrated-mr1', 'MR1: mate at once, one-rank quarter cage'),
                 ('krk-quarter-illustrated-mf1', 'MF1: mate at once, one-file quarter cage')],
         longest=('krk-quarter-illustrated-longest', 'The longest defence: 36 White moves'),
         mate_note='The mated king’s square is light orange.',
         rule_map_note='Every core rule has an illustrated occurrence below. 3.2(2) identifies step 2 inside quarter-board rule 3.2. For the rare corner start mate, the diagram shows the first move and the complete line shows all three.',
         overview=[(1, 'Connect first', 'The king now guards the rook, but there is still no quarter cage.'),
                   (3, 'Build the first cage', 'After 2.Rc6 Ke2 there is still no cage. Then 3.Rc4 Kd3 leaves a valid cage of 24 squares.'),
                   (5, 'Shrink with the rook', 'Black moves away. The rook shrinks the valid cage from 24 to 20 squares while our king stays put.')],
         scope='C1 and B1 start the rare corner start mate: a three-move rook manoeuvre, or a single mating move. No tactical mate search is required. A quarter cage of two times two squares is invalid; ordinary building and shrinking require valid quarter cages.',
         positions=[
             ('Two replies to the same rook move', 'With Kc1/Rd1 against Ka2, play 1.Rd2+ under 2.3. After 1...Ka1, 2.1 starts the corner mate with 2.Rd3 Ka2 3.Re3 Ka1 4.Ra3#. After 1...Kb3 there is already a valid cage, so 2.Rc2 shrinks it under 3.1. In the complete variation, 12.Rc7 finishes a shrink in the target cage and play passes directly to phase five.'),
             ('Corner opposition after preparation', 'With Kc1/Re3 against Ka2, 1.Re2+ Ka1 brings play back to 1.1. Play 2.Re3 Ka2 3.Rf3 Ka1 4.Ra3#. Trying to connect instead with 2.Rb2 would stalemate Black.'),
             ('A phase whose work is already done', 'With Kc2/Re3 against Ka1, 1.Rb3 connects the pieces and builds the target cage. After 1...Ka2, phases three and four are skipped. Under 5.F2, play 2.Rc3 Ka1 3.Ra3#. With Ka1/Rc2 against Kd1, 1.Rb2 Kc1 gives a one-line cage but the pieces still need their lock squares. Phase four begins with 2.Ka2.'),
             ('Shrinking by two squares', 'With Kb1/Ra2 against Kd3, both b2 and c2 are guarded. Rule 3.1 plays Rc2 because it makes the smaller cage. With Kb3/Ra2 against Kd1 Black is already confined to rank 1. Here 4.R1 also plays Rc2, passing over b2.'),
         ],
         step_notation_note='A number in parentheses identifies the step within its manoeuvre. For example, 3.2(2) is the rook move after the king reaches a shrink target.',
         rule_note='Both main games start unconnected and without a quarter cage. Connect on move 1, step the rook off the shared line on move 2, and build a 24-square cage on move 3. Move 5 shows a direct rook shrink after Black moves away; later moves show the king-and-rook manoeuvre and every other reduction and finishing rule. Game 2 exchanges ranks and files in Game 1. Short entry diagrams cover alternative entries and finishes.',
         phases='Phase 1 connects the pieces; phase 2 builds a cage if needed; phase 3 reduces it to one line; phase 4 builds the target cage; phase 5 mates.'),
    dict(key='kqk-knight-follow', method='knight-follow', title='KQK Knight Follow',
         subtitle='Build a cage. Follow at knight distance. Finish.',
         instruction='kqk-knight-follow-method.md',
         idea='First the queen and two board edges confine Black to a valid quarter cage. The queen then moves to knight distance from Black\'s king, if necessary by way of a rank or file next to it. '
              'In phase three, our queen follows Black\'s king at knight distance. If Black moves out of knight distance, the queen moves back to it; '
              'when no queen rule supplies a move, the queen stays in place and our king moves to a square outside the cage. '
              'Following, together with the edge and corner moves, reaches the target cage, where Black is confined to two neighbouring edge squares. '
              'Our king then walks towards the support mating square, and the queen mates.',
         main=[('kqk-knight-follow-illustrated-complete', 'Go to a corner, build, follow, invert and mate')],
         positions=[
             ('An edge move can mate', 'With Kc2/Qd2 against Ka3, 1.Qa5# is one of the edge moves allowed by 1.2.'),
             ('Black’s reply establishes knight distance', 'With Ka1/Qb1 against Kg4, 1.Qd3 under 2.2 puts the queen on the rank next to Black. After 1...Kf4 the queen is at knight distance. Phase three begins with 2.Qe2 under 3.4.'),
             ('Two Follow moves, two continuations', 'With Kd3/Qa4 against Kb6, play 1.Qc4 Ka7. Under 3.4, 2.Qb5 builds the target cage and play continues at 4.1 after Black replies. Choosing 2.Qc6 keeps play in phase three. After 2...Kb8 play 3.Qd7.'),
             ('Same pieces, different phase', 'With Kc3/Qg3 against Ka2, 1.Qb8 Ka1 leads to 2.2. Its five moves are Qb4, Qb5, Qb6, Qb7 and Qh2. Set up Kc3/Qb8 against Ka1 as a fresh start and 0.1 instead plays Qb2#. Compare Kc6/Qc1 against Ka8: our king guards b7 but the queen cannot reach it, so phase zero is skipped.'),
             ('Preparing a cage in three moves', 'In the interior-queen game, with Kd4/Qb6 against Kc2, 1.Qd8 Kc1 2.Qa8 Kc2 3.Qa3 uses 1.2, 1.3 and 1.1 in succession.'),
         ],
         extras=[('kqk-knight-follow-illustrated-corner-mate', '0.1: the corner mate comes first'),
                 ('kqk-knight-follow-illustrated-edge-mate', '1.2: the edge move gives mate'),
                 ('kqk-knight-follow-illustrated-guarded-build', '1.1: a building square next to both kings'),
                 ('kqk-knight-follow-illustrated-edge-line-cage', '1.2: Black\'s reply completes the cage'),
                 ('kqk-knight-follow-illustrated-edge-line-no-cage', '1.2: Black\'s reply leaves no cage', 2),
                 ('kqk-knight-follow-illustrated-another-corner', '1.4: the queen already stands in a corner'),
                 ('kqk-knight-follow-illustrated-adjacent-line', '2.2: a rank or file next to Black\'s king'),
                 ('kqk-knight-follow-illustrated-along-neighbouring-file', '2.2: along the neighbouring file'),
                 ('kqk-knight-follow-illustrated-corner-finish', '3.1: the corner finish where knight distance would stalemate', 2),
                 ('kqk-knight-follow-illustrated-edge-file', '3.3: invert from an edge file'),
                 ('kqk-knight-follow-illustrated-follow-enlarges', '3.4: a following move can enlarge the cage'),
                 ('kqk-knight-follow-illustrated-king-detour', '4.3: walk around the queen')],
         longest=('kqk-knight-follow-illustrated-longest', 'The longest defence: 31 White moves'),
         mate_note='In a mating diagram the mated king\'s square is light orange instead.',
         overview_game=1,
         overview=[(3, 'Build, then knight distance', 'After going to the corner h1, the queen builds the cage, then moves to knight distance.'),
                   (6, 'Keep the queen in place', 'No queen rule supplied a move, so the queen stayed on e3 and Kf2 moved outside the cage. Black has replied, and the queen can follow again.'),
                   (8, 'Reach the target cage', 'After following, inversion from the first rank and a return to knight distance, the queen reaches its cage lock square. King support and mate follow.')],
         scope='These games illustrate the version recorded in their PGN headers. A quarter cage with the queen a knight\'s move from its corner or diagonally next to it is invalid; building and following use valid quarter cages. The overview checkpoints come from the complete game below.',
         rule_note='One complete game shows the corner move of 1.3, construction, the move to knight distance, following, inversion from the first rank on move 5, the king move of 3.5 on move 6 and the return to knight distance on move 8. The king then approaches the support mating square with one diagonal step followed by two straight steps. The short entry cases show the corner mate of phase zero, a building move next to both kings, mate on the edge and both continuations after a reply to 1.2, the corner move of 1.4, two examples of rule 2.2, the corner finish, an inversion from an edge file, a following move that enlarges the cage and the walk around the queen of 4.3. The longest-defence game follows.',
         rule_map_note='Every rule has an illustrated occurrence below.',
         phases='Phase 0 mates at once when Black\'s king is in a corner and the queen can move to the square diagonally next to it, guarded by our king; phase 1 builds the quarter cage; phase 2 brings the queen to knight distance; in phase 3, our queen follows Black\'s king at knight distance until the target cage; in phase 4, our king walks towards the support mating square and the queen mates.'),
]
QUEEN_METHODS = ('knight-follow',)
HALF_METHODS = ('half',)


def load_game(stem):
    with (PGNS / (stem+'.pgn')).open(encoding='utf-8') as stream:
        game = chess.pgn.read_game(stream)
    if not game or game.errors:
        raise ValueError(stem)
    return game


def coordinate(s):
    return chess.square_file(s), chess.square_rank(s)


def pieces(board):
    return (board.king(chess.WHITE),
            next(iter(board.pieces(chess.QUEEN if board.queens else chess.ROOK, chess.WHITE))),
            board.king(chess.BLACK))


def quarter_block(board, queen=False, invalid=False):
    """The quarter cage's squares and corner; with `invalid`, also an invalid one."""
    king, piece, black = pieces(board)
    px, py = coordinate(piece); bx, by = coordinate(black)
    if px == bx or py == by:
        return None
    cx, cy = (0 if bx < px else 7), (0 if by < py else 7)
    squares = {chess.square(x,y) for x in range(min(px,cx),max(px,cx)+1)
               for y in range(min(py,cy),max(py,cy)+1)}
    if king in squares or not invalid and (
            queen and sorted((abs(px-cx),abs(py-cy))) == [1,2] or not queen and len(squares)==4):
        return None
    return squares, chess.square(cx,cy)


def shading(board, method, rule):
    rule = legacy(method, rule)
    king, piece, black = pieces(board)
    if method not in HALF_METHODS:
        # The rook quarter-board companion shades the invalid quarter cage of
        # two times two squares as well: its caption speaks of that cage.
        block = quarter_block(board, method in QUEEN_METHODS, invalid=method == 'quarter')
        return block[0] if block else set()
    if rule in ('FR7.2', 'FR7.3', 'FF7.2', 'FF7.3'):
        return set()  # Black refused to cross the checking line, so the half cage is gone.
    get = chess.square_rank if rule.startswith('FR') else chess.square_file if rule.startswith('FF') else None
    if get is None:
        for axis in (chess.square_rank, chess.square_file):
            if (axis(king)-axis(piece))*(axis(black)-axis(piece))<0:
                get=axis;break
    if get is None:return set()
    return {s for s in range(64)
            if (get(s)-get(piece))*(get(black)-get(piece)) > 0
            or method == 'half' and get(s) == get(piece)}


# Knight Follow finishing table since 2026-11-23: one support mating square per
# corner, two diagonal steps from it, for both queen cage lock squares.
KNIGHT_FOLLOW_TABLE = {
    'a8': (('d7', 'c6'), ('b5', 'c6')), 'h8': (('e7', 'f6'), ('g5', 'f6')),
    'a1': (('d2', 'c3'), ('b4', 'c3')), 'h1': (('e2', 'f3'), ('g4', 'f3')),
}


def marked_target(board, method, rule, move=None):
    rule = legacy(method, rule)
    king, piece, black = pieces(board)
    # KRK half-board 2.R6/2.R7 (FR5/FR6): the king approach square.
    if method == 'half' and rule.endswith(('5','6')):
        rank=rule.startswith('FR'); along=chess.square_rank if rank else chess.square_file
        cross=chess.square_file if rank else chess.square_rank
        d=1 if along(black)>along(piece) else -1
        a=along(piece)-d;b=cross(black)+(1 if cross(black)<=3 else -1)
        return chess.square(b,a) if rank else chess.square(a,b)
    if method == 'knight-follow' and rule in ('M1', 'M3', 'M4'):
        # Target cage: the queen stands on a queen cage lock square. Mark the
        # support mating square of that row of Knight Follow's own table.
        for rows in KNIGHT_FOLLOW_TABLE.values():
            for lock,support in rows:
                if chess.parse_square(lock)==piece:return chess.parse_square(support)
    if method == 'quarter':
        block=quarter_block(board)
        if rule == 'R2' and move is not None:
            return move.to_square
        # FR1/FF1 (4.R1/4.F1): the rook cage lock square; FR5/FF5: the king cage lock square.
        if block and rule in ('FR1','FF1','FR5','FF5'):
            _,corner=block;cx,cy=coordinate(corner)
            dx,dy=(1 if cx==0 else -1),(1 if cy==0 else -1)
            rank=rule.startswith('FR')
            if rule.endswith('1'):
                return chess.square(cx+dx*(2 if rank else 1),cy+dy*(1 if rank else 2))
            return chess.square(cx+dx*(1 if rank else 2),cy+dy*(2 if rank else 1))
        if block and rule=='R3':
            px,py=coordinate(piece);bx,by=coordinate(black)
            targets=[chess.square(px,py+(1 if by>py else -1)),
                     chess.square(px+(1 if bx>px else -1),py)]
            return next((s for s in targets if chess.square_distance(king,s)==1
                         and chess.square_distance(black,s)==1),None)
    return None


def svg_image(board, method, rule='', move=None, after_mate=False, black_reply=None):
    filled={s:('#c0d7d2' if (s%8+s//8)%2==0 else '#e3eeeb') for s in shading(board,method,rule)}
    arrows=[] if after_mate or move is None else [chess.svg.Arrow(move.from_square,move.to_square,color='#bc6525')]
    target=None if after_mate else marked_target(board,method,rule,move)
    if method == 'knight-follow':
        target = None
        mating_move = after_mate
        if not after_mate and move is not None:
            after = board.copy(stack=False)
            after.push(move)
            mating_move = after.is_checkmate()
        block = quarter_block(board, True)
        if not mating_move and block:
            _, corner = block
            queen = pieces(board)[1]
            for lock, support in KNIGHT_FOLLOW_TABLE[chess.square_name(corner)]:
                if queen == chess.parse_square(lock):
                    for square in (lock, support):
                        s = chess.parse_square(square)
                        arrows.append(chess.svg.Arrow(s, s, color=LOCK_RING))
    if method == 'quarter' and rule.startswith(('4.', '5.')):
        target = None
        # Include the position before the rook waiting move: both pieces
        # occupy their lock squares here. Omit the rings from the mate.
        block = quarter_block(board)
        if not after_mate and (rule.startswith('4.') or rule in ('5.R2(1)', '5.F2(1)')) and block:
            _, corner = block
            cx, cy = coordinate(corner)
            dx, dy = (1 if cx == 0 else -1), (1 if cy == 0 else -1)
            for x, y in ((1, 2), (2, 1)):
                lock = chess.square(cx + dx*x, cy + dy*y)
                arrows.append(chess.svg.Arrow(lock, lock, color=LOCK_RING))
    if target is not None:arrows.append(chess.svg.Arrow(target,target,color='#256d68'))
    if after_mate and method in HALF_METHODS:
        # Every half-board mate is a rook check along the line it shares with
        # Black's king. Shade that line, also after phase zero and the trap mate.
        rook, mated = pieces(board)[1], board.king(chess.BLACK)
        same = chess.square_rank if chess.square_rank(rook) == chess.square_rank(mated) else chess.square_file
        filled = {s: ('#c0d7d2' if (s%8+s//8)%2==0 else '#e3eeeb') for s in range(64) if same(s) == same(rook)}
    if after_mate:filled[board.king(chess.BLACK)]='#efc6ae'
    rendered=chess.svg.board(board,orientation=chess.WHITE,arrows=arrows,fill=filled,
         size=400,coordinates=True,colors={'square light':'#f5f2e9','square dark':'#babfb6',
         'margin':'#fffefb','coord':'#394c50','outer border':'#9ca9a7','inner border':'#9ca9a7'},borders=True)
    if black_reply is None or after_mate:
        return rendered
    # Keep the diagram before White's move. The smaller arrow overlays the
    # selected *following* Black reply; both moves come from the same PGN.
    # Preserve the default SVG and conventional xlink prefixes: svglib uses
    # xlink:href to resolve the reusable chess-piece artwork in <defs>.
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
    root=ET.fromstring(rendered)
    ns='{http://www.w3.org/2000/svg}'
    centers={}
    for square in root.findall(ns+'rect'):
        classes=square.get('class','').split()
        if 'square' in classes:
            centers[classes[-1]]=(float(square.get('x'))+float(square.get('width'))/2,
                                  float(square.get('y'))+float(square.get('height'))/2)
    x,y=centers[chess.square_name(black_reply.from_square)]
    hx,hy=centers[chess.square_name(black_reply.to_square)]
    length=math.hypot(hx-x,hy-y);dx,dy=(hx-x)/length,(hy-y)/length
    tip=(hx-6*dx,hy-6*dy);base=(tip[0]-13*dx,tip[1]-13*dy)
    group=ET.SubElement(root,ns+'g',{'class':'black-reply',
        'data-uci':black_reply.uci(),'aria-label':'Black replies '+black_reply.uci()})
    # A light outline keeps the blue line readable across an orange arrow.
    shaft={'x1':str(x+10*dx),'y1':str(y+10*dy),'x2':str(base[0]),'y2':str(base[1]),
           'stroke-linecap':'round'}
    ET.SubElement(group,ns+'line',{**shaft,'stroke':PAPER,'stroke-width':'6.5'})
    ET.SubElement(group,ns+'line',{**shaft,'stroke':'#326aa8','stroke-width':'3.6'})
    points=[tip,(base[0]-6.5*dy,base[1]+6.5*dx),(base[0]+6.5*dy,base[1]-6.5*dx)]
    ET.SubElement(group,ns+'polygon',{'points':' '.join(f'{a},{b}' for a,b in points),
        'fill':'#326aa8','stroke':PAPER,'stroke-width':'0.8','stroke-linejoin':'round'})
    return ET.tostring(root,encoding='unicode')


def after_turn(game, number):
    board=game.board()
    for ply,node in enumerate(game.mainline(),1):
        board.push(node.move)
        if ply==2*number or board.is_game_over():return board
    return board


def start_text(board):
    k,p,b=pieces(board)
    return f'White king {chess.square_name(k)}, '+('queen ' if board.queens else 'rook ')+chess.square_name(p)+f'; Black king {chess.square_name(b)}. White to move.'


def titles(spec):
    text=(ROOT/'docs/methods'/spec['instruction']).read_text(encoding='utf-8')
    result={m[1]:' '.join(m[2].split()) for m in re.finditer(r'\*\*(\d+\.[RF]?\d+) ([^*]+?)\.\*\*',text)}
    if spec['method'] == 'quarter':
        # The instructions name each manoeuvre step (2026-11-17).
        result.update({'3.2(1)':'King to shrink target','3.2(2)':'Shrink with rook',
                       '5.R2(1)':'Rook waiting move','5.F2(1)':'Rook waiting move',
                       '5.R2(2)':'Rank mate','5.F2(2)':'File mate'})
    if spec['method'] == 'half':
        # The instructions name each manoeuvre step (2026-11-17).
        result.update({'0.1(1)':'Prepare rook waiting move','0.1(2)':'Rook waiting move','0.1(3)':'Rank mate',
                       '0.2(1)':'Prepare rook waiting move','0.2(2)':'Rook waiting move','0.2(3)':'File mate'})
        for axis in 'RF':
            result.update({f'2.{axis}5(1)':'Rook waiting move',
                           f'2.{axis}5(2)': 'File mate' if axis == 'R' else 'Rank mate'})
    return result


def card_title(card, method, rule_titles):
    """The rule's or step's name. A step of the quarter-board corner mating
    task is named from the position: the step number alone does not tell a
    rank mate from a file mate, or the single mating move from the manoeuvre."""
    step = re.fullmatch(r'[12]\.1\((\d)\)', card['rule']) if method == 'quarter' else None
    if not step:
        return rule_titles[card['rule']]
    # Kings sharing an edge file: the rook mates on Black's king's rank.
    mate = 'Rank mate' if chess.square_file(card['board'].king(chess.WHITE)) in (0, 7) else 'File mate'
    return 'Rook waiting move' if step[1] == '2' else mate if step[1] == '3' or card['mate'] else 'Prepare rook waiting move'


def cards_for(game, stem, method, rule_titles):
    result=[];board=game.board();nodes=list(game.mainline())
    for i,node in enumerate(nodes):
        move=node.move
        if move not in board.legal_moves:raise ValueError((stem,move))
        if board.turn == chess.WHITE:
            rule=RULE.search(node.comment)[1];phase=PHASE.search(node.comment)[1]
            why=META.sub('',node.comment).strip();san=board.san(move);n=i//2+1
            after=board.copy();after.push(move);mate=after.is_checkmate()
            black=None;black_move=None
            if i+1<len(nodes):
                black_move=nodes[i+1].move;black=after.san(black_move)
            result.append(dict(rule=rule,phase=phase,why=why,san=san,number=n,
                board=after if mate else board.copy(),move=move,mate=mate,black=black,black_move=black_move,
                image=f'{stem}-{n:02d}.svg'))
            result[-1]['title']=card_title(result[-1],method,rule_titles)
        board.push(move)
    if not board.is_checkmate():raise ValueError('incomplete game '+stem)
    return result


def pgn_moves(game):
    return game.accept(chess.pgn.StringExporter(headers=False,variations=False,comments=False,columns=None))


def importable_longest_pgn(game, title):
    """A complete importable game, with rule identifiers as PGN comments."""
    copy = chess.pgn.Game()
    copy.setup(game.board())
    copy.headers.update(Event=title+' - longest defence', Site='?',
                        Date=game.headers.get('Date', '????.??.??'), Round='?',
                        White=game.headers.get('White', 'White'),
                        Black=game.headers.get('Black', 'Black'), Result=game.headers['Result'])
    node = copy
    for original in game.mainline():
        node = node.add_variation(original.move)
        if original.parent.board().turn == chess.WHITE:
            node.comment = RULE.search(original.comment)[1]
    return copy.accept(chess.pgn.StringExporter(headers=True, variations=False, comments=True, columns=88))


def cards_with_variations(game, stem, method, rule_titles):
    """Show complete Black-reply variations immediately after their checking move."""
    cards = cards_for(game, stem, method, rule_titles)
    result = []
    for card, white in zip(cards, list(game.mainline())[::2]):
        result.append(card)
        for index, alternative in enumerate(white.variations[1:], 1):
            # Preserve the shared prefix and original move numbers when rendering.
            prefix = []
            node = white
            while node.parent is not None:
                prefix.append(node)
                node = node.parent
            branch = chess.pgn.Game()
            branch.setup(game.board())
            node = branch
            for original in list(reversed(prefix)) + [alternative] + list(alternative.mainline()):
                node = node.add_variation(original.move)
                node.comment = original.comment
            reply = white.board().san(alternative.move)
            shown = cards_for(branch, f'{stem}-variation-{card["number"]}-{index}', method, rule_titles)[card['number']:]
            for extra in shown:
                extra['variation'] = f'after {card["number"]}... {reply}'
                extra['heading'] = f'Variation: {extra["number"]}. {extra["san"]}'
            result.extend(shown)
            if card['number'] < len(cards):
                following = cards[card['number']]
                following['heading'] = f'Main line: {following["number"]}. {following["san"]}'
    return result


def paragraph(c,text,x,y,width,size=10.2,leading=13.5,color=INK,bold=False,measure=False):
    style=ParagraphStyle('body',fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,
        leading=leading,textColor=colors.HexColor(color),alignment=TA_LEFT,spaceAfter=0)
    p=Paragraph(text,style);_,height=p.wrap(width,800)
    if not measure:
        p.drawOn(c,x,y-height)
    return height


def diagram(c,svg_path,x,y,width):
    drawing=svg2rlg(str(svg_path))
    factor=width/drawing.width;drawing.scale(factor,factor)
    renderPDF.draw(drawing,c,x,y)


def page(c,spec,label,number):
    w,h=A4
    c.setFillColor(colors.HexColor(PAPER));c.rect(0,0,w,h,fill=1,stroke=0)
    c.setFillColor(colors.HexColor(ACCENT));c.setFont('Helvetica-Bold',9)
    c.drawString(36,h-28,spec['title'].upper())
    c.setFont('Helvetica',8);c.setFillColor(colors.HexColor(MUTED));c.drawRightString(w-36,h-28,label)
    c.setStrokeColor(colors.HexColor('#d7dfdc'));c.line(36,33,w-36,33)
    if spec['method'] in ('half', 'quarter', 'knight-follow'):
        c.setFont('Helvetica',6.5)
        c.drawString(36,21,'Method examples, development edition | Artwork: Colin M. L. Burnett / python-chess; credits and PGNs in the repository.')
    else:
        c.setFont('Helvetica',7.5);c.drawString(36,21,'Method examples, development edition')
    c.setFont('Helvetica',7.5)
    c.drawRightString(w-36,21,str(number))


def draw_card(c,card,x,top,width,image_dir,rule_titles,special=False):
    board_size=170 if special else 185
    heading=card.get('heading',f"{card['number']}. {card['san']}")
    c.setFillColor(colors.HexColor(INK));c.setFont('Helvetica-Bold',11)
    c.drawString(x,top,heading)
    label=card.get('rule_label') or card['rule']+' - '+card['title']  # the checkpoint card has no title
    used=paragraph(c,escape(label),x,top-9,width,9.0,11.5,color=ACCENT)
    image_top=top-14-used
    if card['mate']:reply='After White\'s move: checkmate.'
    else:reply='White to move. '+(f"Black replies {card['number']}... {card['black']}." if card['black'] else '')
    reply=card.get('position_note',reply)
    reply_height=paragraph(c,escape(reply),x,top,width,8.7,11.5,bold=True,measure=True)
    explanation_height=paragraph(c,escape(card['why']),x,top,width,9.5,12.5,measure=True)
    line_height=0
    if special:
        line_height=6+paragraph(c,'<b>Complete line:</b> '+escape(card['line']),
                                x,top,width,8.7,11.3,measure=True)
    board_size=min(board_size,330-26-used-reply_height-explanation_height-line_height)
    if board_size<150:
        raise ValueError(('card needs more page space',heading,board_size))
    diagram(c,image_dir/card['image'],x+(width-board_size)/2,image_top-board_size,board_size)
    y=image_top-board_size-7
    used=paragraph(c,escape(reply),x,y,width,8.7,11.5,bold=True);y-=used+5
    used=paragraph(c,escape(card['why']),x,y,width,9.5,12.5);y-=used
    if special:
        y-=6
        used=paragraph(c,'<b>Complete line:</b> '+escape(card['line']),x,y,width,8.7,11.3);y-=used
    if top-y>330:raise ValueError(('card too tall',heading,top-y))
    return top-y


def build(spec):
    spec = dict(spec)
    show_rule_map = spec['method'] not in ('half', 'quarter', 'knight-follow')
    for field in ('idea', 'scope', 'rule_note'):
        if field in spec: spec[field] = translate(spec[field], spec['method'])
    spec['extras'] = [(stem, translate(label, spec['method']), *shown) for stem, label, *shown in spec['extras']]
    spec['overview'] = [(turn, label, translate(caption, spec['method'])) for turn, label, caption in spec['overview']]
    GUIDES.mkdir(parents=True,exist_ok=True);PDFS.mkdir(parents=True,exist_ok=True)
    image_dir=GUIDES/'images'/spec['key'];image_dir.mkdir(parents=True,exist_ok=True)
    rule_titles=titles(spec)
    main=[];extras=[];coverage=OrderedDict();metadata=[]
    phase_zero=[]
    for stem,label in spec.get('phase_zero', []):
        g=load_game(stem);cards=cards_for(g,stem,spec['method'],rule_titles)
        for card in cards:
            card.update(heading=f"{card['number']}. {card['title']}",rule_label=card['san'])
            (image_dir/card['image']).write_text(svg_image(card['board'],spec['method'],card['rule'],card['move'],card['mate'],card['black_move']),encoding='utf-8')
            coverage.setdefault((card['rule'],card['title']),f"{label}, step {card['number']}")
        phase_zero.append((g,stem,label,cards))
        metadata.append({'file':stem+'.pgn','white_moves':len(cards),'role':'phase-zero example; every move illustrated'})
    for i,(stem,label) in enumerate(spec['main'],1):
        g=load_game(stem)
        cards=(cards_with_variations if spec.get('show_variations') else cards_for)(g,stem,spec['method'],rule_titles)
        main.append((g,stem,label,cards))
        for card in cards:
            (image_dir/card['image']).write_text(svg_image(card['board'],spec['method'],card['rule'],card['move'],card['mate'],card['black_move']),encoding='utf-8')
            coverage.setdefault((card['rule'],card['title']),f'Game {i}, '+('variation, ' if card.get('variation') else '')+f'move {card["number"]}')
        metadata.append({'file':stem+'.pgn','white_moves':int(g.headers['WhiteMoveCount']),'role':'main walkthrough'})
    for stem,label,*shown in spec['extras']:
        # The diagram shows the first decision, or the one the spec names.
        g=load_game(stem);cards=cards_for(g,stem,spec['method'],rule_titles)
        shown=shown[0] if shown else 1;card=cards[shown-1]
        before=' '.join(f"{c['number']}. {c['san']} {c['black']}" for c in cards[:shown-1])
        card.update(heading=label,line=pgn_moves(g),before=before)
        if before:
            card.update(position_note=f"After {before}; White to move. Black replies {card['number']}... {card['black']}.")
        if card['mate']:
            # A one-move entry case: show the start with the mating move's arrow.
            card.update(position_note='White to move. '+card['san']+' is checkmate.')
        extras.append(card)
        (image_dir/card['image']).write_text(svg_image(after_turn(g,shown-1) if before else g.board(),spec['method'],card['rule'],card['move'],black_reply=card['black_move']),encoding='utf-8')
        coverage.setdefault((card['rule'],card['title']),label)
        metadata.append({'file':stem+'.pgn','white_moves':int(g.headers['WhiteMoveCount']),'role':'entry case; complete PGN'})
    # The longest permitted game: its first decision as a diagram, and the
    # complete line with the rule of each White move.
    longest=None
    if spec.get('longest'):
        stem,label=spec['longest'];g=load_game(stem);cards=cards_for(g,stem,spec['method'],rule_titles)
        first=cards[0]
        (image_dir/first['image']).write_text(svg_image(g.board(),spec['method'],first['rule'],first['move'],black_reply=first['black_move']),encoding='utf-8')
        line=importable_longest_pgn(g, spec['title'])
        longest=(g,stem,label,first,line)
        metadata.append({'file':stem+'.pgn','white_moves':len(cards),'role':'longest defence; complete PGN'})
    # A one-move entry case is drawn before its mating move (see above).
    one_move_note=' A one-move entry case shows the position before the mating move.' if any(card['mate'] for card in extras) else ''
    # The quarter-board ring also marks the rook target (4.R1, 4.F1); (Markdown, PDF) wording.
    ring_note=(('A green ring marks the shrink target our king reaches under 3.2 or the attacked target that explains why 3.2 was skipped before 3.4. Soft red rings mark both fixed cage lock squares during one-line cage preparation and before the rook waiting move. Mating diagrams have no target rings.',)*2 if spec['method'] == 'quarter' else
               ('A green ring marks the king approach square. On a rook waiting move it shows why the preceding king approach was skipped: our king is already there.',)*2 if spec['method'] == 'half' else
               ('Once the queen reaches its cage lock square, soft red rings mark that square and the king support mating square. The diagram of a mating move has no target rings, whether it shows the position before or after the move.',)*2 if spec['method'] == 'knight-follow' else
               ('A green ring marks the approach or waiting target only when that rule uses it.',
                'A green ring marks the king\'s current approach or waiting target when the selected rule uses it.'))
    mate_note=spec['mate_note']+' ' if spec.get('mate_note') else ''
    overview=[]
    overview_source=main[spec.get('overview_game',1)-1]
    for i,(turn,label,caption) in enumerate(spec['overview'],1):
        board=after_turn(overview_source[0],turn);filename=f'overview-{i}.svg'
        r=next((card['rule'] for card in overview_source[3] if card['number']==turn),'')
        (image_dir/filename).write_text(svg_image(board,spec['method'],r,after_mate=board.is_checkmate()),encoding='utf-8')
        overview.append((filename,label,caption,board))

    # Repository reading copy. Its captions and diagrams use the same data as PDF.
    rel='images/'+spec['key']+'/'
    lines=[f'# {spec["title"]}: method examples','',spec['subtitle'],'',
           f'[Printable PDF](../../../output/pdf/{spec["key"]}-illustrated.pdf) | [Exact playing instructions](../{spec["instruction"]})','',
           spec.get('edition_note', 'Development edition. These examples explain the existing instructions and add no playing rule.'),'',
           '## See the plan','',spec['idea'],'',spec['phases'],'',
           '| '+ ' | '.join(x[1] for x in overview)+' |','| --- | --- | --- |',
           '| '+' | '.join(f'![{x[1]}]({rel+x[0]})' for x in overview)+' |',
           '| '+' | '.join(x[2] for x in overview)+' |','',
           'The overview pictures are checkpoints after Black\'s reply (or at mate). Each walkthrough diagram is before White\'s decision: the orange arrow shows White\'s move, and the smaller blue arrow shows Black\'s following reply. These are successive moves. A mating diagram shows the result after White\'s move, with no reply arrow.'+one_move_note+' Pale shading marks the current cage. '+mate_note+ring_note[0],'',
           spec['scope'],'',spec['rule_note'],'',
           'Read each move with its phase and rule label. The reason describes that move; the linked instruction document supplies the full priority order and all permitted choices. The Black replies are selected illustrations, not longest-defence claims.'+(' The longest defence is shown last.' if longest else ''),'']
    if phase_zero:
        lines += ['## Phase zero examples','',
                  'Check phase zero before building or shrinking a cage. When its entry condition holds, follow the three rook moves to mate. The second example exchanges ranks and files. Its filename refers to the mating file. A PGN’s StartingAxis header records the playing direction at the start.','']
        for g,stem,label,cards in phase_zero:
            lines += ['### '+label,'',start_text(g.board()),'',f'[Complete annotated PGN](../examples/{stem}.pgn)','']
            for card in cards:
                lines += ['#### '+card['heading'],'',f"White plays **{card['san']}**.",'',
                          f"![{label}, step {card['number']}; "+('after checkmate' if card['mate'] else 'White to move')+f"]({rel+card['image']})",'',
                          card['why'],'',('**Checkmate.**' if card['mate'] else f"Black replies **{card['number']}... {card['black']}**."),'']
    for i,(g,stem,label,cards) in enumerate(main,1):
        lines += [f'## Game {i}: {label}','',start_text(g.board()),'',f'[Download the complete annotated PGN](../examples/{stem}.pgn)','',
                  f'This complete game takes {g.headers["WhiteMoveCount"]} White moves in the main line.','']
        for card in cards:
            heading=(f'### Game {i}, variation {card["variation"]}: {card["number"]}. {card["san"]}' if card.get('variation') else f'### Game {i}, move {card["number"]}: {card["san"]}')
            lines += [heading,'',
                f'**Phase {card["phase"]} - {card["rule"]}: {card["title"]}.**','',
                f'![{spec["title"]}, game {i}, move {card["number"]}; '+('after checkmate' if card['mate'] else 'White to move')+f']({rel+card["image"]})','',
                card['why'],'',('**After White\'s move: checkmate.**' if card['mate'] else f'Black replies **{card["number"]}... {card["black"]}**.'),'']
    if extras:
        lines += ['## Short entry cases','',
                  'These cases explain entries that cannot all occur in the same ordinary game. Each diagram shows the first decision'
                  +(', or a later one where the case says so' if any(card['before'] for card in extras) else '')
                  +'; the linked PGN contains the complete continuation to mate.'
                  +(' '+spec['step_notation_note'] if spec.get('step_notation_note') else ''),'']
        for (stem,label,*_),card in zip(spec['extras'],extras):
            shown=f' The diagram shows the position after {card["before"]}.' if card['before'] else ''
            lines += ['### '+label,'',start_text(load_game(stem).board())+shown,'',
                f'![{label}; White to move]({rel+card["image"]})','',card['why'],'',
                '**Complete line:** '+card['line'],'',f'[Annotated PGN](../examples/{stem}.pgn)','']
    if spec.get('positions'):
        lines += ['## Positions to compare', '']
        for title, text in spec['positions']:
            lines += [f'**{title}.** {text}', '']
        linked = {row['file'] for row in metadata}
        prefix = spec['main'][0][0].split('-illustrated-')[0]
        lines += ['### More annotated games', '']
        for path in sorted(PGNS.glob(prefix + '-illustrated-*.pgn')):
            if path.name not in linked:
                event = load_game(path.stem).headers['Event'].split(': ', 1)[-1]
                lines.append(f'- [{event}](../examples/{path.name})')
        lines.append('')
    if longest:
        g,stem,label,first,line=longest
        lines += ['## '+label,'',start_text(g.board()),'',
                  f'![{label}; White to move]({rel+first["image"]})','',first['why'],'',
                  '**Copyable PGN, including the starting position:**','',
                  'The rule for each White move is a comment in curly braces. Copy the complete block, including the headers, into your chess program.','',
                  '```pgn',line,'```','',f'[Fully annotated PGN](../examples/{stem}.pgn)','']
    if show_rule_map:
        lines += ['## Rule map','',
                  spec.get('rule_map_note','Every core rule has an illustrated occurrence below. 3.2(2) identifies step 2 inside quarter-board rule 3.2.')
                  + (' ' + spec['step_notation_note'] if spec.get('step_notation_note') else ''),'',
                  '| Rule | First illustrated occurrence |','| --- | --- |']
        for (rule,title),location in sorted(coverage.items(),key=lambda a:rule_order(a[0][0])):
            lines.append(f'| {rule} - {title} | {location} |')
    source=main[0][0].headers['Source'];commit=main[0][0].headers['SourceCommit']
    if spec['method'] in ('half','knight-follow'):
        provenance = 'Each annotated PGN records its original source commit and runtime identity.'
    else:
        provenance = f'Production source commit: `{commit}`. Runtime source identity: `{source}`.'
    lines += ['', '## Scope and sources','',
              'These are selected legal examples. Rule coverage is not a proof of correctness over all starts. They use White to move with a zero half-move clock. The complete PGNs are checked against the current stateful controllers and an independent chess library.','',
              provenance + ' The diagrams and captions are generated from the PGNs by [the guide builder](../../../tools/build_illustrated_guides.py). See [reproduction and artwork credits](README.md).','']
    (GUIDES/(spec['key']+'.md')).write_text('\n'.join(lines),encoding='utf-8')

    # Printable copy: fixed grids prevent detached captions or split diagrams.
    pdf_path=PDFS/(spec['key']+'-illustrated.pdf')
    c=canvas.Canvas(str(pdf_path),pagesize=A4,invariant=1)
    c.setTitle(spec['title']+' - method examples');c.setSubject('Development examples of the playing instructions')
    w,h=A4;page_no=1
    page(c,spec,'The plan',page_no)
    paragraph(c,escape(spec['title']),36,h-65,w-72,27,31,bold=True)
    paragraph(c,escape(spec['subtitle']),36,h-108,w-72,13,17,color=ACCENT)
    idea_height=paragraph(c,escape(spec['idea']),36,h-148,w-72,11,15)
    top=min(h-267,h-148-idea_height-12);col=(w-72-24)/3
    for i,(filename,label,caption,_) in enumerate(overview):
        x=36+i*(col+12)
        paragraph(c,escape(label),x,top,col,10.5,13,bold=True)
        diagram(c,image_dir/filename,x+(col-145)/2,top-165,145)
        paragraph(c,escape(caption),x,top-178,col,9.5,12.5)
    y=top-255
    y-=paragraph(c,'<b>Follow the pictures</b>',36,y,w-72,13,17)+9
    y-=paragraph(c,escape(spec['phases']),36,y,w-72,10.3,14)+11
    y-=paragraph(c,'Each walkthrough diagram is <b>before White\'s decision</b>. <b>Orange:</b> White\'s move. <b>Thin blue:</b> Black\'s following reply. These are successive moves. The final diagram shows the position <b>after checkmate</b>, with no reply arrow.'+one_move_note,36,y,w-72,10.3,14)+10
    y-=paragraph(c,'Pale shading marks the current cage. '+escape(mate_note)+ring_note[1]+' All boards keep White at the bottom.',36,y,w-72,10.3,14)+10
    y-=paragraph(c,escape(spec['scope']),36,y,w-72,10.3,14)+10
    paragraph(c,'The exact instruction document remains authoritative. These examples introduce its plan and illustrate choices; they add no rule.',36,y,w-72,9.5,13,color=MUTED)
    c.showPage()

    card_width=(w-72-22)/2
    for g,stem,label,cards in phase_zero:
        page_no+=1;page(c,spec,'Phase zero examples',page_no)
        paragraph(c,escape(label),36,h-55,w-72,18,22,bold=True)
        paragraph(c,escape(start_text(g.board())),36,h-87,w-72,10,13,color=MUTED)
        for j,card in enumerate(cards):
            x=36+(j%2)*(card_width+22);top=h-125-(j//2)*337
            draw_card(c,card,x,top,card_width,image_dir,rule_titles)
        c.showPage()
    for game_no,(g,stem,label,cards) in enumerate(main,1):
        for offset in range(0,len(cards),4):
            group=cards[offset:offset+4]
            suffix=' (with variation)' if any(card.get('variation') for card in group) else ''
            page_no+=1;page(c,spec,f'Game {game_no} | moves {min(card["number"] for card in group)}-{max(card["number"] for card in group)}'+suffix,page_no)
            if offset==0:
                paragraph(c,escape(f'Game {game_no}: '+label),36,h-54,w-72,14,17,bold=True)
                paragraph(c,escape(start_text(g.board())),36,h-77,w-72,9,12,color=MUTED)
            for j,card in enumerate(cards[offset:offset+4]):
                x=36+(j%2)*(card_width+22);top=h-(112 if offset==0 else 65)-(j//2)*337
                draw_card(c,card,x,top,card_width,image_dir,rule_titles)
            c.showPage()
    if extras:
        for offset in range(0,len(extras),4):
            page_no+=1;page(c,spec,'Short entry cases',page_no)
            paragraph(c,'Short entry cases',36,h-55,w-72,18,22,bold=True)
            intro=paragraph(c,'The diagram shows the first decision'+(', or a later one where the card says so' if any(card['before'] for card in extras) else '')
                      +'. Each complete line below ends in mate; its full PGN is linked in the repository guide.'
                      +(' '+spec['step_notation_note'] if spec.get('step_notation_note') else ''),36,h-84,w-72,9.5,13,color=MUTED)
            # The first row starts below the introduction, however many lines it takes.
            # The second row starts 330 points below the first, or lower when a
            # tall first-row card needs the room.
            row_top=min(h-127,h-84-intro-22);tallest=0
            for j,card in enumerate(extras[offset:offset+4]):
                if j==2:row_top-=max(330,tallest+18)
                x=36+(j%2)*(card_width+22)
                # Use a short heading; the rule title and caption carry the detail.
                display=dict(card,heading=f"{card['rule']}: "+(f"{card['number']}. " if card['before'] else '')+card['san'])
                tallest=max(tallest,draw_card(c,display,x,row_top,card_width,image_dir,rule_titles,True))
            c.showPage()
    if spec.get('positions'):
        page_no += 1
        page(c, spec, 'Positions to compare', page_no)
        y = h - 62
        y -= paragraph(c, 'Positions to compare', 36, y, w-72, 21, 25, bold=True) + 20
        for title, text in spec['positions']:
            y -= paragraph(c, escape(title), 36, y, w-72, 12, 15, bold=True) + 4
            y -= paragraph(c, escape(text), 36, y, w-72, 10.5, 15) + 18
        if y < 50:
            raise ValueError(('comparison positions exceed page', spec['key']))
        c.showPage()
    if longest:
        g,stem,label,first,line=longest
        page_no+=1;page(c,spec,'The longest defence',page_no)
        y=h-55;y-=paragraph(c,escape(label),36,y,w-72,18,22,bold=True)+6
        y-=paragraph(c,escape(start_text(g.board())),36,y,w-72,9.5,13,color=MUTED)+10
        diagram(c,image_dir/first['image'],36+(w-72-220)/2,y-220,220);y-=232
        y-=paragraph(c,escape(first['why']),36,y,w-72,10.3,14)+12
        y-=paragraph(c,'<b>Copyable PGN, including the starting position</b><br/>Rules are comments in curly braces. Copy the headers and moves together.',36,y,w-72,10,13)+8
        block=Preformatted(line,ParagraphStyle('pgn',fontName='Courier',fontSize=9.5,leading=12.5))
        _,height=block.wrap(w-72,800)
        block.drawOn(c,36,y-height);y-=height
        if y<50:raise ValueError(('longest defence page too tall',spec['key'],y))
        c.showPage()
    if show_rule_map:
        page_no+=1;page(c,spec,'Rule map and sources',page_no)
        y=h-58;y-=paragraph(c,'Rule map',36,y,w-72,22,26,bold=True)+12
        y-=paragraph(c,escape(spec['rule_note']),36,y,w-72,10.5,14)+12
        if spec.get('step_notation_note'):
            y-=paragraph(c,escape(spec['step_notation_note']),36,y,w-72,9,12)+8
        for (rule,title),location in sorted(coverage.items(),key=lambda a:rule_order(a[0][0])):
            label=f'<b>{escape(rule)}</b> - {escape(title)}'
            lh=paragraph(c,label,36,y,265,9,12)
            rh=paragraph(c,escape(location),312,y,w-348,9,12,color=MUTED)
            y-=max(lh,rh)+5
        y-=10
        y-=paragraph(c,'<b>About these examples</b>',36,y,w-72,11,14)+6
        y-=paragraph(c,'Selected permitted choices and legal Black replies end in mate. Coverage of rules is separate from full-domain correctness. White moves first with a zero half-move clock.',36,y,w-72,9,12)+10
        y-=paragraph(c,'Exact instructions: '+escape(spec['instruction'])+'. Annotated games, vector diagrams and reproduction instructions accompany this PDF in the repository.',36,y,w-72,8.8,12)+8
        if spec['method'] in ('half','knight-follow'):
            source_note = provenance
        else:
            source_note = 'Original game source commit: '+commit+'<br/>Original runtime identity: '+source
        y-=paragraph(c,source_note,36,y,w-72,8,11,color=MUTED)+8
        paragraph(c,'Diagrams: python-chess. Piece artwork: Colin M. L. Burnett; see the artwork credits in docs/methods/illustrated/README.md.',36,y,w-72,8,11,color=MUTED)
        if y<70:raise ValueError(('rule map too tall',spec['key'],y))
    c.save()
    return {'method':spec['key'],'pdf_pages':page_no,'illustrated_decisions':sum(len(x[3]) for x in main+phase_zero)+len(extras),
            'illustrated_rules':[f'{rule} {title}' for rule,title in coverage],'games':metadata,'pdf':pdf_path.relative_to(ROOT).as_posix()}


def rule_order(rule):
    if rule == 'Quick': return (9, 0, 0, 0)
    m = re.fullmatch(r'(\d+)\.([RF]?)(\d+)(?:\((\d+)\))?', rule)
    if not m: raise ValueError(rule)
    return (int(m[1]), {'': 0, 'R': 1, 'F': 2}[m[2]], int(m[3]), int(m[4] or 0))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--method',choices=[s['key'] for s in SPECS])
    args=parser.parse_args()
    results=[build(s) for s in SPECS if not args.method or s['key']==args.method]
    for row in results:print(json.dumps(row))
    target=ROOT/'target/illustrated-build';target.mkdir(parents=True,exist_ok=True)
    (target/'summary.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
