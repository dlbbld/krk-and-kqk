"""Generate the instruction examples through krk_pgn.py --half-board-examples.

All ordinary White moves come from the current half-moves interface. After B1,
select a direction from the cages present after Black's reply; thereafter carry
the held axis from move to move. Black's replies are legal illustrative choices,
not a claimed longest defence. Z1 and Z2 (phase zero: kings sharing a rank, a file) are
taken whole from the game interface: three rook moves and Black's two forced replies.
Every game is replayed by the existing PGN validator and must end in checkmate.
"""
import io
import json
import os
from pathlib import Path
import re
import subprocess

import chess
import chess.pgn
from krk_multi_pgn import build
from rule_labels import translate

ROOT = Path(__file__).resolve().parents[1]
BIN = Path(os.environ.get('METHOD_BINARY_DIR', ROOT / 'target/release')) / ('krk_multi.exe' if os.name == 'nt' else 'krk_multi')


def example(key, title, position, hold=0, first=None, note='', heading=None):
    """heading: the document heading this example is printed under, when it shares one with another example."""
    return dict(id=key, title=title, heading=heading, fen=position+' w - - 0 1', hold=hold,
                first=first, note=note)


def transpose(spec):
    result = dict(spec)
    def square(s):
        return chess.square(chess.square_rank(s), chess.square_file(s))
    old = chess.Board(spec['fen'])
    board = chess.Board(None)
    for s, piece in old.piece_map().items():
        board.set_piece_at(square(s), piece)
    result['fen'] = board.fen()
    result['id'] = spec['id'].replace('fr', 'ff').replace('-rank', '-@axis@').replace('-file', '-rank').replace('-@axis@', '-file')
    result['title'] = spec['title'].replace('FR', 'FF').replace('rank', '@axis@').replace('file', 'rank').replace('@axis@', 'file')
    result['hold'] = {0:0, 1:2, 2:1}[spec['hold']]
    if spec['first']:
        mv = chess.Move.from_uci(spec['first'])
        result['first'] = chess.Move(square(mv.from_square), square(mv.to_square)).uci()
    return result


B1_TIED = 'B1: choose the smallest rank cage or the smallest file cage'


def specifications():
    q = example('z1-rank', 'Z1: kings sharing a rank', '8/8/8/8/8/8/5R2/k1K5', first='f2f3', note="Step 1 moves the rook along its file, one square further from the kings' rank.")
    file_q = transpose(q)
    file_q['id'] = 'z1-file'
    file_q['title'] = 'Z2: kings sharing a file'
    file_q['note'] = "Step 1 moves the rook along its rank, one square further from the kings' file."
    out = [q, file_q]
    out += [
        # The two B1 games start from one position, so the method document prints them as one example.
        example('b1-rank', 'B1: choose the smallest rank cage', '8/8/k7/8/2K5/8/8/3R4', first='d1d5', heading=B1_TIED, note='This starting position offers a smallest cage on each axis. This game chooses the rank cage; the next example chooses the file cage from the same start.'),
        example('b1-file', 'B1: choose the smallest file cage', '8/8/k7/8/2K5/8/8/3R4', first='d1b1', heading=B1_TIED, note='This is the other permitted B1 choice from the preceding starting position. B1 does not require comparing the two depths to choose the smaller axis.'),
        example('b1-protected', 'B1: an attacked but guarded half cage square', '8/8/8/8/8/8/3k4/1K5R', first='h1c1', note='The rook arrives on a square attacked by the black king, but our king guards it. B1 permits this because the rook cannot be captured.'),
        example('b2', 'B2: reach the edge', '8/8/8/8/8/1R6/4k3/2K5', first='b3a3', note='Neither a cage nor a cage-making move is available. The rook is still in the interior. The first move illustrates one of the permitted choices.'),
        example('b3-edge', 'B3: from the edge to a corner', '2k5/8/8/8/8/3K4/8/3R4', first='d1a1', note='The rook already stands on the edge, but it cannot make a cage. Choose a reachable corner where the black king does not attack the rook.'),
        example('b4-corner', 'B4: the rook is already on a corner', '8/8/8/8/8/8/8/2k1K2R', first='h1h8', note='Already being on a corner does not mean waiting in place: the rook moves to another permitted corner.'),
    ]
    rank = [
        example('fr1-tighten', 'FR1: tighten as much as possible', '8/8/3k4/8/8/8/7R/K7', 1, 'h2h5', 'The first move takes the greatest available tightening, not just a one-square advance. Such a large first tightening can occur in a starting position.'),
        example('fr2', 'FR2: the tightening square is attacked', '8/8/8/8/2k5/8/1R6/K7', 1, 'b2h2', 'The rook is not currently attacked, but its one-square tightening destination is. The first move relocates the rook to the farther end of its current fence line.'),
        example('fr3', 'FR3: evade even when our king guards the rook', '8/8/8/8/8/2k5/1R6/K7', 1, 'b2h2', 'The rook is currently attacked and guarded. Being guarded does not cancel the Evade instruction.'),
        example('fr4-check', 'FR4: check before the final edge', '8/3k4/R7/3K4/8/8/8/8', 1, 'a6a7', 'The kings are in the required opposition with the fence between them. The first check is not yet mate; continue the instructions after Black replies.'),
        example('fr4-mate', 'FR4: the final check is mate', '3k4/R7/3K4/8/8/8/8/8', 1, 'a7a8', 'Here the same checking instruction reaches the edge and ends the game. No separate optional mate-in-one rule is needed.'),
        example('fr5-rank', 'FR5: already on the target rank', '8/2k5/R7/1K6/8/8/8/8', 1, 'b5c5', 'Our king is already on the target line parallel to the fence, so it approaches along that line.'),
        example('fr5-file', 'FR5: already on the target file', '8/2k5/R7/8/8/3K4/8/8', 1, 'd3d4', 'Our king is already on the target line perpendicular to the fence, so it approaches along that line.'),
        example('fr5-diagonal', 'FR5: on neither target line', '8/2k5/R7/8/8/5K2/8/8', 1, 'f3e4', 'Our king is on neither of the two lines through the target, so the first step is diagonal towards it. Determine the target again after Black replies.'),
        example('fr5-otherhalf', 'FR5: the target on the other half of the board', '8/5k2/7R/6K1/8/8/8/8', 1, 'g5f5', 'The black king is in the other half of the board, so the target is on the other side of the black king. The approach rule itself is unchanged.'),
        example('fr6-side', 'FR6: wait on our king\'s side', '8/8/8/8/8/4k3/1R6/3K4', 1, 'b2a2', 'Our king is on the target. The rook goes to the edge furthest from Black.'),
        example('fr6-inward', 'FR6: already on the farthest square', '8/8/8/8/8/4k3/R7/3K4', 1, 'a2b2', 'Our king is on the target and the rook is already at the farthest permitted end. Its present square is not a move: use the next square in.'),
        example('fr6-whole', 'FR6: wait using the whole rank', '8/8/8/8/8/4k3/7R/3K4', 1, 'h2a2', 'The rook is on the opposite edge and crosses our king\'s file to reach the edge furthest from Black.'),
        # 2.R5/2.F5 Check with mate trap (FR7/FF7 internally), added 2026-11-14.
        example('fr7-check', 'FR7: check with mate trap', '8/8/8/k7/7R/2K5/8/8', 1, 'h4h5', 'The rank cage has depth five. Black\'s king is two ranks from ours with the rook\'s rank between them, and our king is on file c with Black on file a.'),
    ]
    specs = out + rank + [transpose(s) for s in rank]
    for spec in specs:
        if spec['id'] == 'ff7-check':  # the note names ranks and files
            spec['note'] = ("The file cage has depth five. Black's king is two files from ours with the "
                            "rook's file between them, and our king is on rank 3 with Black on rank 1.")
    for spec in specs:
        spec['title'] = translate(spec['title'], 'krk-half')
        if spec['heading']:
            spec['heading'] = translate(spec['heading'], 'krk-half')
        spec['note'] = translate(spec['note'], 'krk-half')
    return specs


def coords(board):
    return (board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK))


def cage_depth(board, axis):
    k,r,b = coords(board)
    get = chess.square_rank if axis == 1 else chess.square_file
    k,r,b = map(get, (k,r,b))
    return None if (k-r)*(b-r) >= 0 else (8-r if b > r else r+1)


def query(games, env):
    # step is the 2.R5/2.F5 Check with mate trap step to resume at (None outside it);
    # without a cage, only steps 2 and 3 continue the held direction.
    for hold, step in ((h,st) for h in (0,1,2) for st in (None,2,3)):
        batch = [g for g in games if not g['board'].is_checkmate() and g['hold'] == hold
                 and g.get('step') == step]
        if not batch:
            continue
        if hold and step is None:
            assert all(cage_depth(g['board'],hold) is not None for g in batch), 'An example lost its held cage'
        fens = [g['board'].fen() for g in batch]
        state = {0:'none',1:'rank',2:'file'}[hold] + (f'-step{step}' if step else '')
        result = subprocess.run([str(BIN), '--half', 'half-moves', state], input='\n'.join(fens)+'\n', text=True, capture_output=True, check=True, cwd=ROOT, env=env)
        lines = result.stdout.splitlines()
        assert len(lines) == len(batch)
        for g,fen,line in zip(batch,fens,lines):
            assert line.startswith(fen+' |')
            options=[]
            for token in line.rsplit('|',1)[1].split():
                move, axis, *after = token.split(':')
                options.append((chess.Move.from_uci(move), int(axis), int(after[0]) if after else None))
            assert options, ('no move',g['id'],fen)
            g['options']=sorted(options,key=lambda x:(x[0].uci(),x[1],x[2] or 0))


def check_first(g, mv, newhold):
    board=g['board']; rule=g['id'].split('-')[0]
    k,r,b=coords(board)
    old=board.copy(); after=board.copy(); after.push(mv)
    if rule == 'z1':
        # Step 1: one square further from the kings' shared edge line.
        assert b in (chess.A1, chess.H1, chess.A8, chess.H8)
        assert mv.from_square == r and newhold == 0
        for same, across in ((chess.square_rank, chess.square_file),
                             (chess.square_file, chess.square_rank)):
            if same(k) == same(b) and abs(across(k) - across(b)) == 2:
                assert abs(same(r) - same(k)) == 1
                assert across(mv.to_square) == across(r)
                assert same(mv.to_square) - same(r) == same(r) - same(k)
                return
        raise AssertionError(('not the stalemate prevention shape', g['id']))
    if rule.startswith('b'):
        assert cage_depth(old,1) is None and cage_depth(old,2) is None
        if rule=='b1': assert any(cage_depth(after,a) is not None for a in (1,2))
        else:
            assert all(cage_depth(after,a) is None for a in (1,2))
            get=(chess.square_file,chess.square_rank)
            empty_edge=any(f(r) in (0,7) and f(k)!=f(r) and f(b)!=f(r) for f in get)
            assert empty_edge == (rule in ('b3', 'b4'))
            in_corner = r in (chess.A1, chess.H1, chess.A8, chess.H8)
            assert in_corner == (rule == 'b4')
        return
    axis=g['hold']
    c=chess.square_rank if axis==1 else chess.square_file
    d=chess.square_file if axis==1 else chess.square_rank
    n=int(rule[-1])
    if n==1:
        assert newhold==axis and cage_depth(after,axis)<cage_depth(old,axis)
        return
    attacked=chess.square_distance(r,b)==1
    if n==2:
        advance=r+(8 if axis==1 else 1)*(1 if c(b)>c(r) else -1)
        assert not attacked and abs(c(b)-c(r))>1 and chess.square_distance(advance,b)==1
    if n==3:
        assert attacked and chess.square_distance(r,k)==1
    if n==4:
        assert d(k)==d(b) and abs(c(k)-c(b))==2
        assert after.is_checkmate()==g['id'].endswith('mate')
    if n==7:
        # Check with mate trap: depth above two, kings two lines apart with the
        # rook's line between, our king on the c/f line with Black beyond it.
        assert cage_depth(old,axis)>2 and abs(c(k)-c(b))==2 and (c(k)-c(r))*(c(b)-c(r))<0
        assert (d(k)==2 and d(b) in (0,1)) or (d(k)==5 and d(b) in (6,7))
        assert mv.from_square==r and d(mv.to_square)==d(r) and c(mv.to_square)==c(b)
        assert after.is_check() and not after.is_checkmate()
        return
    if n in (5,6):
        direction=1 if c(b)>c(r) else -1
        target_c=c(r)-direction
        target_d=d(b)+(1 if d(b)<=3 else -1)
        target=chess.square(target_d,target_c) if axis==1 else chess.square(target_c,target_d)
        assert (k==target)==(n==6)
        if n==5:
            mode=g['id'].split('-')[1]
            if mode=='rank': assert chess.square_rank(k)==chess.square_rank(target)
            elif mode=='file': assert chess.square_file(k)==chess.square_file(target)
            elif mode=='diagonal': assert c(k)!=c(target) and d(k)!=d(target)
            elif mode=='otherhalf': assert d(b)>=4


def generate():
    env=os.environ.copy()
    specs=specifications(); ordinary=[]; finished={}; initial_options={}
    for s in specs:
        board=chess.Board(s['fen']); assert board.is_valid() and board.turn==chess.WHITE, (s['id'],s['fen'],board.status())
        g=dict(s,board=board,uci=[])
        if s['id'].startswith('z1-'):
            move=chess.Move.from_uci(s['first'])
            printed=subprocess.check_output([str(BIN),'--half','moves',s['fen']],text=True)
            label = '0.2(1) Prepare rook waiting move' if s['id']=='z1-rank' else '0.1(1) Prepare rook waiting move'
            assert printed.strip()==s['fen']+' | '+move.uci()+' | '+label
            initial_options[s['id']]=[dict(uci=move.uci(),san=board.san(move),hold=0)]
            check_first(g,move,0)
            # Phase zero cannot be resumed from a position alone: take its
            # three rook moves and Black's forced replies from one game line.
            printed=subprocess.check_output([str(BIN),'--half','game',s['fen']],text=True)
            start,line=printed.strip().split(' | ')
            line=[chess.Move.from_uci(x) for x in line.split()]
            assert start==s['fen'] and len(line)==5 and line[0]==move
            for ply,step in enumerate(line):
                assert step in board.legal_moves
                if ply%2: assert len(list(board.legal_moves))==1
                else: assert board.piece_at(step.from_square).piece_type==chess.ROOK
                board.push(step);g['uci'].append(step.uci())
            assert board.is_checkmate()
            g['initial_done']=True;g['first']=None
        ordinary.append(g)
    for turn in range(47):
        active=[g for g in ordinary if not g['board'].is_checkmate()]
        if not active: break
        query(active,env)
        for g in active:
            options=g['options']
            if turn==0 and not g.get('initial_done'):
                initial_options[g['id']] = [
                    dict(uci=move.uci(), san=g['board'].san(move), hold=hold)
                    for move,hold,_ in options]
            if turn==0 and g['first']:
                options=[x for x in options if x[0].uci()==g['first']]
                assert options, ('requested first move not allowed',g['id'],g['fen'],g['first'])
            mv,hold,step=options[0]
            if turn==0 and not g.get('initial_done'): check_first(g,mv,hold)
            board=g['board']; assert mv in board.legal_moves
            board.push(mv); g['uci'].append(mv.uci()); g['hold']=hold; g['step']=step
            # B1 creates a cage but deliberately returns no chosen direction.
            # B2--B4 keep returning to B1, even if Black next creates a cage.
            select_after_reply = not hold and any(
                cage_depth(board, axis) is not None for axis in (1, 2))
            if board.is_checkmate(): continue
            replies=sorted(board.legal_moves,key=lambda x:x.uci())
            assert replies and not board.is_stalemate()
            assert all(board.piece_at(x.to_square)!=chess.Piece(chess.ROOK,chess.WHITE) for x in replies)
            board.push(replies[0]); g['uci'].append(replies[0].uci())
            if select_after_reply:
                axes = [axis for axis in (1, 2)
                        if cage_depth(board, axis) is not None]
                assert axes, ('B1 lost its cage after Black replied', g['id'])
                g['hold'] = axes[0]
    for g in ordinary:
        assert g['board'].is_checkmate(), ('example did not finish',g['id'])
        finished[g['id']]=g['uci']
    result=[]
    for s in specs:
        game=build(s['fen'],finished[s['id']],'mate',s['title'])
        game.headers['Site']='Instruction example; current stateful method; illustrative legal defence'
        game.headers['White']='The half-board instructions'
        game.headers['Black']='Illustrative legal replies, not a longest defence'
        game.headers['StartingAxis']={0:'not chosen',1:'rank',2:'file'}[s['hold']]
        allowed_moves = initial_options[s['id']]
        white_sequence = []
        sans = sorted({option['san'] for option in allowed_moves})
        moves = [f'**{san}**' for san in sans]
        if len(moves) == 1:
            move_description = 'White plays ' + moves[0] + '.'
        else:
            choices = (moves[0] + ' or ' + moves[1] if len(moves) == 2
                       else ', '.join(moves[:-1]) + ', or ' + moves[-1])
            move_description = 'White may play ' + choices + '.'
        if s['id'] in MANOEUVRES:
            move_description = manoeuvre_description(s['fen'], finished[s['id']], MANOEUVRES[s['id']])
        result.append(dict(s,pgn=str(game),white_moves=(len(finished[s['id']])+1)//2,
                           move_description=move_description, allowed_moves=allowed_moves,
                           white_sequence=white_sequence))
    return result


# Examples of a rule that is a manoeuvre print every move of it (Daniel, 2026-12-02):
# the three rook moves of phase zero, and the check with mate trap with its trap mate.
MANOEUVRES = {'z1-rank': None, 'z1-file': None, 'fr7-check': 'rank', 'ff7-check': 'file'}


def manoeuvre_description(fen, uci, cage):
    """The whole manoeuvre in one sentence; `cage` names the cage Black leaves before a trap mate."""
    board, parts = chess.Board(fen), []
    assert len(uci) == 5, 'a manoeuvre example has three White moves'
    for ply, text in enumerate(uci):
        move = chess.Move.from_uci(text)
        parts.append((f'{ply // 2 + 1}.' if ply % 2 == 0 else '') + board.san(move))
        board.push(move)
    assert board.is_checkmate()
    if cage is None:
        return 'White plays **' + ' '.join(parts) + '**.'
    return (f'White plays **{parts[0]}**; after **1...{parts[1]}** Black has left the {cage} cage '
            f'and the trap mate follows: **{" ".join(parts[2:])}**.')


def inline_pgn(pgn):
    """Display a complete game with just its starting FEN and movetext."""
    game = chess.pgn.read_game(io.StringIO(pgn))
    assert game is not None and not game.errors
    moves = game.accept(chess.pgn.StringExporter(
        headers=False, variations=False, comments=False, columns=80))
    return '~~~pgn\n[FEN "' + game.headers['FEN'] + '"]\n\n' + moves.strip() + '\n~~~'


def position_description(spec):
    board = chess.Board(spec['fen'])
    prefix = {0: '', 1: 'Following **rank instructions**. ',
              2: 'Following **file instructions**. '}[spec['hold']]
    pieces = []
    for name, kind, color in [('White king', chess.KING, chess.WHITE),
                              ('White rook', chess.ROOK, chess.WHITE),
                              ('Black king', chess.KING, chess.BLACK)]:
        square, = board.pieces(kind, color)
        pieces.append(f'{name} {chess.square_name(square).upper()}')
    return prefix + ', '.join(pieces) + '.'


def check_published(result, folder, document):
    expected={s['id']+'.pgn' for s in result}
    # Other methods and the separately authored illustrated half-board games
    # are checked by stateful replay, not generated by this 34-example set.
    # The two method-book games are compared with the book by
    # tests/test_krk_half_method_book.py, and the two games of the explanations
    # with the method document by tools/krk_half_explanation_games.py.
    separate=('kqk-', 'krk-quarter-', 'krk-half-illustrated-', 'krk-half-method-book-', 'krk-half-explanation-')
    actual={p.name for p in folder.glob('*.pgn') if not p.name.startswith(separate)}
    if actual!=expected:
        raise SystemExit(f'Example file inventory differs: missing {expected-actual}, extra {actual-expected}')
    text=document.read_text(encoding='utf-8')
    for s in result:
        path=folder/(s['id']+'.pgn')
        if path.read_text(encoding='utf-8').strip()!=s['pgn'].strip():
            raise SystemExit(f'Stale or altered example: {path.name}')
        heading=f"**Example — {s['heading'] or s['title']}**\n"
        if text.count(heading)!=1:
            raise SystemExit(f'Missing or duplicated example heading: {s["id"]}')
        section=re.split(r'\n(?:#{1,6} |\*\*Example — )',text.split(heading,1)[1],maxsplit=1)[0]
        if s['fen'] not in section:
            raise SystemExit(f'Missing starting FEN in method document: {s["id"]}')
        description = position_description(s)
        expected = description + '\n\n[FEN "' + s['fen'] + '"].\n\n' + s['move_description']
        if description not in section:
            raise SystemExit(f'Missing or incorrect position description before FEN: {s["id"]}')
        move_lines = re.findall(r'^White (?:plays|may play) .+$', section, re.MULTILINE)
        if move_lines != [s['move_description']]:
            raise SystemExit(f'Missing or incorrect White move in example: {s["id"]}')
        if expected not in section:
            raise SystemExit(f'Incorrect example order: {s["id"]}')
        if '~~~pgn' in section or '```pgn' in section:
            raise SystemExit(f'Unexpected PGN in move-only example: {s["id"]}')


def main(as_json=False, check=False):
    result=generate()
    assert len(result)==34, 'The instruction-example inventory changed'
    if check:
        check_published(result, ROOT/'docs/methods/examples', ROOT/'docs/methods/krk-half-board-method.md')
        print(f'{len(result)} examples verified: all permitted initial moves, phase zero, positions, and supporting complete games')
        return
    if as_json: print(json.dumps(result,indent=2))
    else: print('\n\n'.join(s['pgn'] for s in result))
