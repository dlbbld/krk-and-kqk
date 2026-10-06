"""Quarter-board Quick candidates versus the existing QSTALE=0 control.

Run: python review/quarter_quick_probe.py
Uses the existing binary; no production source is changed. QSTALE=0 leaves
direct preparation stalemate checks active, so this is NOT total removal.
"""
import os
from pathlib import Path
import re
import sys
import chess

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import krk_graph as G
from q1_extension_check import transform,start


def q2_board(king,orientation):
    b=chess.Board(None)
    for sq,kind,color in [(chess.A1,chess.KING,chess.BLACK),
                          (chess.B2,chess.ROOK,chess.WHITE),
                          (king,chess.KING,chess.WHITE)]:
        b.set_piece_at(transform(sq,orientation),chess.Piece(kind,color))
    b.turn=chess.WHITE
    assert b.is_valid()
    return b


def quick_roots():
    groups={}
    for rank in range(2,9):
        for o in range(8):
            groups[G.idx_of_fen(start(rank,o).fen())]=1
    for king in [chess.B3,chess.C3,chess.C2]:
        for o in range(8):
            b=q2_board(king,o)
            i=G.idx_of_fen(b.fen())
            assert groups.get(i,2)==2
            groups[i]=2
            # Verify both symmetric diagonal routes; the specification may
            # select one explicitly rather than leave that choice free.
            route={chess.B3:['b2d2','d2d1'],
                   chess.C3:['b2c2','c3b3','c2c1'],
                   chess.C2:['b2b4','b4a4']}[king]
            for step,uci in enumerate(route):
                move=chess.Move.from_uci(uci)
                move=chess.Move(transform(move.from_square,o),transform(move.to_square,o))
                assert move in b.legal_moves
                b.push(move)
                replies=list(b.legal_moves)
                if step==len(route)-1:
                    assert b.is_checkmate()
                else:
                    assert len(replies)==1 and not b.is_capture(replies[0])
                    b.push(replies[0])
    assert list(groups.values()).count(1)==56
    assert list(groups.values()).count(2)==12
    # Verify the specification's literal board-rank-first diagonal route,
    # independently of which geometric transform generated the root.
    for i,g in groups.items():
        if g!=2: continue
        wk,wr,bk=i//4096,(i//64)%64,i%64
        kx,ky=G.fxy(wk); rx,ry=G.fxy(wr); bx,by=G.fxy(bk)
        dx=1 if rx>bx else -1
        dy=1 if ry>by else -1
        if kx==rx:
            first=chess.square(rx+2*dx,ry)
            route=[(wr,first),(first,chess.square(rx+2*dx,by))]
        elif ky==ry:
            first=chess.square(rx,ry+2*dy)
            route=[(wr,first),(first,chess.square(bx,ry+2*dy))]
        else:
            first=chess.square(kx,ry)
            route=[(wr,first),(wk,chess.square(rx,ky)),(first,chess.square(kx,by))]
        b=chess.Board(G.fen_of(wk,wr,bk))
        for step,(frm,to) in enumerate(route):
            move=chess.Move(frm,to)
            assert move in b.legal_moves
            b.push(move)
            replies=list(b.legal_moves)
            if step==len(route)-1:
                assert b.is_checkmate()
            else:
                assert len(replies)==1 and not b.is_capture(replies[0])
                b.push(replies[0])
    b=q2_board(chess.C3,0)
    for san in ['Kb3','Kc2']:
        b.push_san(san)
        assert b.is_stalemate()
        b.pop()
    print('Quick sequences: Q1=56 roots; Q2=12 roots, all Q2 sequences verified.',flush=True)
    return groups


def main():
    # EVERY file the controller is now in, not just krk_daniel.rs.  The
    # half-board/quarter-board split of 2026-09-29/30 moved the methods into
    # src/core.rs, src/half.rs and src/quarter.rs, so scraping krk_daniel.rs
    # alone finds ZERO control variables and this loop silently stops stripping
    # anything -- which would let a Q* left in the environment change the policy
    # being measured without saying so.  The specification anticipated exactly
    # this ("do not assume the old file layout is still authoritative").
    sources=[ROOT/'src/bin/krk_daniel.rs',ROOT/'src/lib.rs',ROOT/'src/core.rs',
             ROOT/'src/half.rs',ROOT/'src/quarter.rs']
    env=os.environ.copy()
    stripped=set()
    for path in sources:
        for key in re.findall(r'(?:std::)?env::var\("([A-Z0-9_]+)"\)',
                              path.read_text(encoding='utf-8')):
            env.pop(key,None)
            stripped.add(key)
    assert len(stripped)>50,f'only {len(stripped)} controls found - wrong layout?'
    print(f'stripped {len(stripped)} control variables from the child environment',
          flush=True)
    binary=ROOT/'target/release'/('krk_daniel.exe' if os.name=='nt' else 'krk_daniel')
    groups=quick_roots()
    baseline=None
    for disabled in [False,True]:
        if disabled: env['QSTALE']='0'
        print('Loading action map; QSTALE disabled:',disabled,flush=True)
        amap,problems=G.load_action_map(str(binary),['--quarter'],env)
        assert not problems,problems[:3]
        assert len(amap)==175168
        stales=[0,0,0]
        incoming=[0,0,0]
        incoming_targets=[set(),set(),set()]
        entry_examples={}
        changed=[0,0,0]
        missing=capture=0
        examples=[]
        for i,act in amap.items():
            group=groups.get(i,0)
            if baseline is not None and act!=baseline[i]: changed[group]+=1
            if act is None:
                missing+=1
                continue
            wk,wr,bk=i//4096,(i//64)%64,i%64
            nk,nr=act
            replies=G.black_replies(nk,nr,bk)
            if not replies and not G.rook_hits(nr,bk,nk):
                stales[group]+=1
                b=chess.Board(G.fen_of(wk,wr,bk))
                move=chess.Move(wk,nk) if wk!=nk else chess.Move(wr,nr)
                assert move in b.legal_moves
                san=b.san(move)
                before=b.fen()
                b.push(move)
                assert b.is_stalemate()
                if group==0: examples.append((before,san))
            if any(cr is None for _,cr,_ in replies): capture+=1
            if group==0:
                for ck,cr,cb in replies:
                    if cr is not None:
                        g=groups.get(ck*4096+cr*64+cb,0)
                        if g:
                            incoming[g]+=1
                            incoming_targets[g].add(ck*4096+cr*64+cb)
                            entry_examples.setdefault(g,(G.fen_of(wk,wr,bk),G.fen_of(ck,cr,cb)))
        print(f'CENSUS disabled={disabled} changed={changed} immediate_stalemates={stales} '
              f'incoming_from_ordinary={incoming} missing={missing} capture_possible={capture}',flush=True)
        print('Distinct Quick target roots reached:',list(map(len,incoming_targets)),flush=True)
        for g,pair in entry_examples.items(): print('ENTRY',g,pair,flush=True)
        print('All immediate stalemates independently verified with python-chess.',flush=True)
        for row in examples[:8]: print('OUTSIDE_QUICK',row,flush=True)
        if baseline is None: baseline=amap


if __name__=='__main__':
    main()
