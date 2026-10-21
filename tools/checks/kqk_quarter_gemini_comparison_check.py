"""Complete Gemini's quarter comparison across every reached memory state.

Reuse the pinned raw-author-graph reader, never the Grok selector. Preserve
Gemini's full dictionary, pair concrete successors, and join root lengths by
FEN/placement. This is a receiver comparison, not a new blind review.
"""
import argparse
from collections import Counter, deque
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import time

import chess
import chess.pgn
import kqk_quarter_grok_comparison_check as graph_reader

SOURCE = '0483a3392ff78b035981da00fe24013ff6faf3e7c3a52daf2b617c28cf331ed3'
HARNESS = '28749d78fab9bb63f6ae8db9dbeaf0a94f03f0b63c986b553742b2304719e655'
READER = 'c41b0bcf9ce4d446d7677f2fd69cabf0ef89855a85264e7485b4b3df1c1b684b'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name, path, expected):
    assert sha(path) == expected
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def memory_tag(state):
    mode = state['mode']
    if mode == 'start': return 'Proceed(0)'
    if mode == 'proceed_phase': return f"Proceed({state['target_phase']})"
    if mode == 'after_B2': return 'AfterB2'
    if mode == 'after_R1': return 'AfterR1'
    if mode == 'done': return 'Done'
    assert mode == 'continue_rule'
    rule = state['target_rule']
    return ('Z4:' + chess.square_name(state['original_corner']) if rule == 'Z4'
            else ('M' if rule == 'M1' else rule))


def position_key(board):
    queens = board.pieces_mask(chess.QUEEN, chess.WHITE)
    assert queens.bit_count() == 1 and board.turn == chess.WHITE
    return board.king(chess.WHITE) | ((queens.bit_length()-1) << 6) | (board.king(chess.BLACK) << 12)


def target_matches(nodes, positions, target, position, tag):
    assert target is not None and 0 <= target < len(nodes)
    assert positions[target] == position and nodes[target][1] == tag


def check(selector, harness, nodes, saved):
    positions = [position_key(chess.Board(node[0])) for node in nodes]
    starts = harness.generate_all_legal_starts()
    assert len(starts) == len(saved) == 144508
    saved_by_position = {w | (q << 6) | (b << 12): length for (w,q,b), length in zip(starts,saved)}
    roots = [i for i,n in enumerate(nodes) if n[2]]
    assert len(roots) == 144508 and {positions[i] for i in roots} == saved_by_position.keys()
    assert all(nodes[i][3] == saved_by_position[positions[i]] for i in roots)
    queue = deque((i, (('mode', 'start'),)) for i in roots)
    seen = set(queue); covered = set()
    raw_rules = Counter(); normal_rules = Counter(); duplicate_rules = Counter()
    raw_replies = normal_replies = raw_mates = normal_mates = 0
    while queue:
        index, state_key = queue.popleft()
        fen, tag, root, length, choices = nodes[index]
        state = dict(state_key)
        assert memory_tag(state) == tag
        duplicate = index in covered; covered.add(index)
        board = chess.Board(fen)
        assert board.is_valid()
        rule, candidates, next_state = selector.select_candidates(board, dict(state))
        mine = {(move.uci(), rule): move for move in candidates}
        assert len(mine) == len(candidates) and mine.keys() == choices.keys(), (fen, tag, state_key)
        child_state = tuple(sorted(next_state.items()))
        child_tag = memory_tag(next_state)
        for key, move in mine.items():
            assert move in board.legal_moves
            raw_rules[rule] += 1
            (duplicate_rules if duplicate else normal_rules)[rule] += 1
            replies = choices[key]
            board.push(move)
            if board.is_checkmate():
                assert replies == {None: None}
                raw_mates += 1; normal_mates += not duplicate
                board.pop(); continue
            assert not board.is_stalemate()
            black_moves = list(board.legal_moves)
            assert {m.uci() for m in black_moves} == replies.keys()
            for reply in black_moves:
                board.push(reply)
                target = replies[reply.uci()]
                target_matches(nodes, positions, target, position_key(board), child_tag)
                pair = (target, child_state)
                if pair not in seen:
                    seen.add(pair); queue.append(pair)
                raw_replies += 1; normal_replies += not duplicate
                board.pop()
            board.pop()
        processed = len(seen)-len(queue)
        if processed % 50000 == 0: print('checked paired states', processed, flush=True)
    assert len(covered) == 293128 and len(seen) == 407360
    assert sum(raw_rules.values()) == 804728 and sum(normal_rules.values()) == 638600
    assert raw_mates == 1352 and normal_mates == 1112 and raw_replies == 2569296
    rejected = 0
    for target, p, tag in [(None,positions[0],nodes[0][1]),(-1,positions[0],nodes[0][1]),
                           (0,-1,nodes[0][1]),(0,positions[0],'wrong memory')]:
        try: target_matches(nodes,positions,target,p,tag)
        except AssertionError: rejected += 1
    assert rejected == 4
    root_rows = ''.join(f'{nodes[i][0]}\t{nodes[i][3]}\n' for i in sorted(roots,key=lambda i:nodes[i][0]))
    return {'paired_states':len(seen),'author_nodes_covered':len(covered),
            'duplicate_memory_records':len(seen)-len(covered),
            'raw_white_candidates':sum(raw_rules.values()),'normal_white_candidates':sum(normal_rules.values()),
            'raw_black_replies':raw_replies,'normal_black_replies':normal_replies,
            'raw_mating_edges':raw_mates,'normal_mating_edges':normal_mates,
            'raw_rule_counts':dict(raw_rules),'normal_rule_counts':dict(normal_rules),
            'duplicate_rule_counts':dict(duplicate_rules), 'every_saved_root_L_matches_author':True,
            'per_start_L_rows_sha256_utf8_lf':hashlib.sha256(root_rows.encode()).hexdigest(),
            'invalid_target_controls_rejected':rejected}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(); began=time.time()
    repo=Path(__file__).resolve().parents[2]
    base=repo/'decisions/evidence/kqk-quarter-independent-2026-10-21'
    assert sha(Path(graph_reader.__file__)) == READER
    selector=load('kqk',base/'gemini-stage2/kqk.py',SOURCE)
    harness=load('gemini_quarter_frozen_measure',base/'gemini-stage2/measure.py',HARNESS)
    nodes=graph_reader.read_graph(base/'gemini-stage3')
    saved=json.loads((base/'gemini-stage2/per_start_lengths.json').read_text())
    result=check(selector,harness,nodes,saved)
    assert subprocess.check_output([str(args.exe),'--quarter','build-id'],text=True).strip()==graph_reader.BUILD
    summary=json.loads((base/'gemini-stage2/measurement_summary.json').read_text())
    game=chess.pgn.read_game(io.StringIO(summary['longest_line']['pgn']))
    assert game and not game.errors
    expected=[m.uci() for m in game.mainline_moves()]
    printed=subprocess.check_output([str(args.exe),'--quarter','game',summary['longest_line']['start_fen']],text=True)
    assert printed.split('|',1)[1].split()==expected and len(expected)==73
    result['longest_line']={'white_moves':37,'plies':73,'same_printed_author_sequence':True}
    # Qualify the report's broader "all chess positions" equivalence claim.
    board=chess.Board('8/8/8/8/8/8/4Q3/K5k1 w - - 0 1')
    rule,moves,_=selector.select_candidates(board,{'mode':'continue_rule','target_rule':'L1'})
    assert rule=='L3' and {m.uci() for m in moves}=={'a1b1','a1b2'}
    assert not any(n[0]==board.fen() and n[1]=='L1' for n in nodes)
    blocked=chess.Board('8/8/8/8/k1K1Q3/8/8/8 w - - 0 1')
    assert selector.check_phase_entry(3,blocked)
    assert not selector.select_candidates(blocked,{'mode':'proceed_phase','target_phase':3})[1]
    result['outside_reached_scope']={'already_final_L1_rule':rule,'already_final_L1_moves':[m.uci() for m in moves],
        'no_cage_phase_three_entry':True,'no_cage_phase_three_candidates':0,
        'author_counterparts':'Actual author guards were separately verified in pinned Rust probe 21f0d9c.'}
    sources=[Path(__file__),Path(graph_reader.__file__)]
    result.update({'checker_sources_sha256_raw_utf8_lf':{p.name:sha(p) for p in sources},
        'checker_commit':subprocess.check_output(['git','log','-1','--format=%H','--',str(Path(__file__).relative_to(repo))],cwd=repo,text=True).strip(),
        'selector_sha256_raw':SOURCE,'author_graph_sha256_raw':graph_reader.GRAPH,
        'author_exe_sha256_raw':sha(args.exe),'runtime_source_identity':graph_reader.BUILD,
        'elapsed_seconds':round(time.time()-began,3),'new_blind_review':False,'draw_histories_repeated':False})
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Full reached-state pairing and every root length agree; report qualifications retained.')


if __name__=='__main__':main()
