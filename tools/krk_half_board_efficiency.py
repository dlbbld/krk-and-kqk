"""Checked maximum-line / one-switch comparison for the human method.

Invoked through krk_pgn.py --half-board-efficiency [--json|--check].
The first line is worst-case under the base method. The second shares its prefix
then takes the first offered rank-depth-six to file-depth-one switch, followed
by worst-case base-method continuation. It is NOT a new all-starts 21-move bound.
"""
import json
import os
import re
import subprocess

import chess

from krk_half_board_examples import ROOT, BIN, cage_depth, query, inline_pgn
from krk_multi_pgn import build

START = '8/8/8/8/8/1k6/8/K1R5 w - - 0 1'


def environment():
    env=os.environ.copy()
    for filename in ('krk_multi.rs','krk_daniel.rs'):
        text=(ROOT/'src/bin'/filename).read_text(encoding='utf-8')
        for key in re.findall(r'(?:std::)?env::var\("([A-Z0-9_]+)"\)',text): env.pop(key,None)
    return env


def run(args, env, fen=None):
    result=subprocess.run([str(BIN)]+args, input=fen+'\n' if fen else None,
                          capture_output=True,text=True,check=True,cwd=ROOT,env=env)
    if result.stderr.strip(): raise RuntimeError(result.stderr)
    return result.stdout


def line(fen,env,forced=None):
    output=run(['prose-worst']+([forced] if forced else []),env,fen)
    records=output.strip().splitlines()
    assert len(records)==1, output
    f,moves,why=[p.strip() for p in records[0].split('|')]
    assert f==fen and not why, output
    result=moves.split()
    if forced: assert result[0]==forced
    return result


def inspect(moves,env,find_switch=False):
    state=dict(id='efficiency',board=chess.Board(START),hold=0)
    switches=0; first_cage=None; candidate=None
    for ply,uci in enumerate(moves):
        board=state['board']; move=chess.Move.from_uci(uci)
        assert move in board.legal_moves, (board.fen(),uci)
        if board.turn==chess.WHITE:
            query([state],env)
            if find_switch and candidate is None and state['hold']==1 and cage_depth(board,1)==6:
                for option,next_hold in state['options']:
                    probe=board.copy(); probe.push(option)
                    if next_hold==2 and cage_depth(probe,2)==1:
                        candidate=dict(ply=ply,fen=board.fen(),uci=option.uci(),white_move=board.fullmove_number)
                        break
            possible=[h for m,h in state['options'] if m==move]
            assert len(possible)==1, ('invalid or ambiguous held-axis move',board.fen(),uci,possible)
            if state['hold'] and possible[0]!=state['hold']: switches+=1
            state['hold']=possible[0]
        board.push(move)
        if first_cage is None and (cage_depth(board,1) is not None or cage_depth(board,2) is not None):
            first_cage=dict(after_white_move=(ply+2)//2,rank_depth=cage_depth(board,1),file_depth=cage_depth(board,2))
    assert board.is_checkmate()
    return dict(switches=switches,first_cage=first_cage,candidate=candidate)


def generate():
    env=environment()
    audit=run(['audit-stateful'],env)
    maximum=int(re.search(r'worst (\d+)',audit).group(1))
    longest=line(START,env)
    original=inspect(longest,env,True)
    assert (len(longest)+1)//2==maximum==47
    assert original['switches']==0
    choice=original['candidate']; assert choice is not None
    prefix=longest[:choice['ply']]
    suffix=line(choice['fen'],env,choice['uci'])
    shortcut=prefix+suffix
    changed=inspect(shortcut,env)
    assert changed['switches']==1
    assert original['first_cage']==changed['first_cage']==dict(after_white_move=2,rank_depth=6,file_depth=None)
    assert choice['white_move']==11 and (len(shortcut)+1)//2==21
    result=[]
    for key,title,moves in (
        ('rank-longest','Maximum line: keep rank play',longest),
        ('one-switch','Same start: one rank-to-file switch',shortcut),
    ):
        game=build(START,moves,'mate',title)
        game.headers['White']='The half-board method; axis held as state'
        game.headers['Black']='Longest permitted resistance; shared prefix then re-optimised continuation'
        game.headers['StartingAxis']='not chosen'
        game.headers['Comparison']='Same first ten White moves and Black replies; different decision on White move eleven'
        for ply,node in enumerate(game.mainline(),1):
            if ply==4: node.comment='Preparation is over: rank cage depth six, excluding the rook fence rank.'
            if ply==choice['ply']: node.comment='Decision point: rank cage depth six. The optional switch can make a file cage of depth one.'
            if key=='one-switch' and ply==choice['ply']+1: node.comment='The only axis switch: rank depth six to file depth one. Continue with the file instructions.'
        result.append(dict(id=key,title=title,fen=START,pgn=str(game),white_moves=(len(moves)+1)//2))
    return dict(games=result,switch=choice,preparation_white_moves=2,
                remaining_without_switch=47-len(prefix)//2,
                remaining_with_switch=(len(suffix)+1)//2,
                saved_white_moves=(len(longest)-len(shortcut))//2)


def main(as_json=False,check=False):
    data=generate()
    if check:
        folder=ROOT/'docs/krk-half-board-efficiency'
        expected={g['id']+'.pgn' for g in data['games']}
        if {p.name for p in folder.glob('*.pgn')}!=expected: raise SystemExit('Efficiency PGN inventory differs')
        doc=(ROOT/'docs/krk-half-board-method.md').read_text(encoding='utf-8')
        for g in data['games']:
            if (folder/(g['id']+'.pgn')).read_text(encoding='utf-8').strip()!=g['pgn'].strip():
                raise SystemExit('Efficiency example is stale: '+g['id'])
            if inline_pgn(g['pgn']) not in doc: raise SystemExit('Missing or altered inline efficiency example')
        if START not in doc or data['switch']['fen'] not in doc: raise SystemExit('Missing comparison starting position')
        print('Verified: maximum 47 White moves; same prefix then one switch on move 11 gives 21; rank depth 6 to file depth 1; no further switches')
    elif as_json: print(json.dumps(data,indent=2))
    else: print('\n\n'.join(g['pgn'] for g in data['games']))
