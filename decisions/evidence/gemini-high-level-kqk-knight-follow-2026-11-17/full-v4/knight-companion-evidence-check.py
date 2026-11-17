"""Coordinator replay/label and SVG placement checks using only reviewer inputs."""
from pathlib import Path
import json,re,xml.etree.ElementTree as ET
import chess,chess.pgn
from kqk_knight_follow import get_permitted_moves,resolve_black_transition,get_quarter_cage
root=Path('/work/companion')
games={}; checkpoints=set();white_plies=0;labels=set()
for p in sorted((root/'games').glob('*.pgn')):
    with p.open() as f:g=chess.pgn.read_game(f)
    b=g.board();state='START';before=[];after=[]
    for node in g.mainline():
        m=node.move;assert m in b.legal_moves
        if b.turn==chess.WHITE:
            before.append(b.copy(stack=False))
            rule,permitted=get_permitted_moves(b,state)
            assert m in [mv for mv,_ in permitted]
            label=re.search(r'\[%rule ([^\]]+)\]',node.comment)
            assert label and label.group(1)==rule,(p.name,node.ply(),rule,node.comment)
            labels.add(rule);white_plies+=1
            state=next(s for mv,s in permitted if mv==m)
            b.push(m);after.append(b.copy(stack=False))
            if b.is_checkmate():checkpoints.add(b.board_fen())
        else:
            b.push(m);state=resolve_black_transition(state,b)
            checkpoints.add(b.board_fen())
    assert b.is_checkmate()
    games[p.stem]=(before,after)
rows=[]
piece_symbols={'#white-king':'K','#white-queen':'Q','#black-king':'k'}
for p in sorted((root/'images').glob('*.svg')):
    tree=ET.parse(p).getroot()
    squares={}
    for e in tree:
        if e.tag.endswith('rect') and e.get('class','').startswith('square '):
            sq=e.get('class').split()[-1]
            squares[(float(e.get('x')),float(e.get('y')))]=sq
    b=chess.Board(None)
    for e in tree:
        if not e.tag.endswith('use'):continue
        href=e.get('href') or e.get('{http://www.w3.org/1999/xlink}href')
        if href not in piece_symbols:continue
        xy=tuple(map(float,re.findall(r'-?\d+(?:\.\d+)?',e.get('transform'))))
        assert xy in squares,(p.name,xy)
        b.set_piece_at(chess.parse_square(squares[xy]),chess.Piece.from_symbol(piece_symbols[href]))
    assert len(b.piece_map())==3,p.name
    if p.stem.startswith('overview-'):
        assert b.board_fen() in checkpoints,p.name
        display='game checkpoint after Black reply or mate'
    else:
        stem,num=p.stem.rsplit('-',1);i=int(num)-1
        before,after=games[stem]
        expected=after[i] if after[i].is_checkmate() and len(before)>1 else before[i]
        assert b.board_fen()==expected.board_fen(),(p.name,b.board_fen(),expected.board_fen())
        display='after mate' if expected is after[i] else 'before White move'
    rows.append({'file':p.name,'placement':b.board_fen(),'display':display})
print(json.dumps({'games_replayed':len(games),'white_moves_and_rule_labels_checked':white_plies,
    'rules_covered':sorted(labels),'svg_piece_placements_checked':len(rows),'diagrams':rows,
    'scope':'PGN legality, independent permitted moves/memory, rule labels, mate; SVG pieces and diagram timing. No raster rendering or complete arrow/shading audit claimed.'},indent=2))
