"""Code-aware audit of the proposed core wording and single king-step errors.

Uses the retained 37-move experimental graph, never the production controller.
The Python phase-two selector expresses the draft directly in board coordinates.
This is development verification, not an independent instruction-first review.
Recovery keeps the held axis; a missing cage is reported, never repaired.
"""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess

import chess
import krk_half_edge_push_experiment as original
import krk_half_edge_push_interior_experiment as interior

ROOT = original.ROOT
DRAFT = 'decisions/drafts/krk-half-edge-push-core.md'
SELF = 'tools/checks/krk_half_edge_push_wording.py'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def coordinates(board, axis):
    k = board.king(chess.WHITE)
    r = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
    b = board.king(chess.BLACK)
    # primary: rank in rank play, file in file play; transverse: the other.
    primary = chess.square_rank if axis == 'R' else chess.square_file
    transverse = chess.square_file if axis == 'R' else chess.square_rank
    square = (lambda t, p: chess.square(t, p)) if axis == 'R' else (lambda t, p: chess.square(p, t))
    return k, r, b, primary, transverse, square


def cage(board, axis):
    k, r, b, p, _, _ = coordinates(board, axis)
    return (p(k) - p(r)) * (p(b) - p(r)) < 0


def phase_two(board, axis, stage='Reduce'):
    """Return the unique move and experimental graph rule, using the draft.

    No fallback from a true condition without a move. Legality is asserted.
    """
    k, r, b, p, t, sq = coordinates(board, axis)
    prefix = '2.' + axis
    if stage == 'PushFinish' or (stage == 'PushReply' and not cage(board, axis)):
        if stage == 'PushFinish':
            target, label = sq(t(b), p(r)), 'EX.' + axis + 'Mate Experimental refusal mate'
        else:
            far = 7 if t(b) == 0 else 0
            target = sq((1 if far == 0 else 6) if t(r) == far else far, p(r))
            label = 'EX.' + axis + 'Wait Experimental refusal wait'
        move = chess.Move(r, target)
    else:
        assert cage(board, axis)
        direction = 1 if p(b) > p(r) else -1
        depth = 7 - p(r) if direction == 1 else p(r)
        rook_moves = [m for m in board.legal_moves if m.from_square == r]
        tightening = [m for m in rook_moves
                      if (p(k) - p(m.to_square)) * (p(b) - p(m.to_square)) < 0
                      and (7 - p(m.to_square) if direction == 1 else p(m.to_square)) < depth
                      and chess.square_distance(m.to_square, b) > 1]
        far = 7 if t(b) <= 3 else 0
        advance = sq(t(r), p(r) + direction)
        if tightening:
            best = min(7 - p(m.to_square) if direction == 1 else p(m.to_square) for m in tightening)
            selected = [m for m in tightening if (7 - p(m.to_square) if direction == 1 else p(m.to_square)) == best]
            assert len(selected) == 1
            move, label = selected[0], prefix + '1 Tighten the half cage'
        elif (p(k) - p(advance)) * (p(b) - p(advance)) < 0 and chess.square_distance(advance, b) == 1:
            move, label = chess.Move(r, sq(far, p(r))), prefix + '2 Tightening square attacked'
        elif chess.square_distance(r, b) == 1:
            move, label = chess.Move(r, sq(far, p(r))), prefix + '3 Evade rook'
        elif t(k) == t(b) and abs(p(k) - p(b)) == 2:
            move, label = chess.Move(r, sq(t(r), p(b))), prefix + '4 Check'
        elif (depth > 1 and abs(p(k) - p(b)) == 2 and p(r) * 2 == p(k) + p(b)
              and ((t(k) == 2 and t(b) <= 1) or (t(k) == 5 and t(b) >= 6))):
            move, label = chess.Move(r, sq(t(r), p(b))), 'EX.' + axis + 'Check Experimental edge push'
        else:
            target = sq(t(b) + (1 if t(b) <= 3 else -1), p(r) - direction)
            if k != target:
                def step(a, z):
                    return a + (z > a) - (z < a)
                move = chess.Move(k, chess.square(step(k % 8, target % 8), step(k // 8, target // 8)))
                label = prefix + '5 King approach'  # old producer label = draft rule 6
            else:
                target_t = (1 if far == 0 else 6) if t(r) == far else far
                move, label = chess.Move(r, sq(target_t, p(r))), prefix + '6 Wait'
    assert move in board.legal_moves, (board.fen(), axis, stage, move, label)
    return move.uci(), label


def negative_controls():
    board = chess.Board('8/8/8/8/8/6k1/R7/5K2 w - - 0 1')
    assert phase_two(board, 'R')[0] == 'a2a3'
    board = chess.Board('k7/7R/2K5/8/8/8/8/8 w - - 0 1')
    assert phase_two(board, 'R')[0] == 'c6b6'  # exclude final depth
    board = chess.Board('8/8/8/8/8/6k1/5R2/5K2 w - - 0 1')
    assert phase_two(board, 'R')[1] == '2.R3 Evade rook'  # evasion before check
    board = chess.Board('8/8/8/8/8/6k1/R7/6K1 w - - 0 1')
    assert phase_two(board, 'R')[1] == '2.R4 Check'  # opposition before check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--graph', type=Path, default=interior.WORK / 'half.tsv')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), 'Do not overwrite receipts'
    negative_controls()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for name in (SELF, DRAFT, original.SELF, interior.SELF, 'tools/method_tools.py'):
        data = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', commit + ':' + name], cwd=ROOT).replace(b'\r\n', b'\n'), name
        hashes[name] = original.sha(data)
    retained = ROOT / 'decisions/evidence/krk-half-edge-push-2026-11-01/interior/results.json'
    expected = json.loads(retained.read_text())
    assert digest(args.graph) == expected['methods']['half']['graph_sha256_raw']
    assert original.identity(interior.source()) == expected['runtime_source_identity']
    # Check every runtime input, not merely the changed module.
    for name in original.mt.SOURCE_FILES:
        assert (interior.WORK / name).read_bytes().replace(b'\r\n', b'\n') == (interior.source() if name == 'src/krk/half.rs' else original.blob(name))
    binary = interior.WORK / 'build/release/krk_daniel'
    assert digest(binary) == expected['binary_sha256_raw']
    assert subprocess.check_output([str(binary), 'build-id'], text=True).strip() == expected['runtime_source_identity']
    roots, values, fens, memories, edges, labels = original.graph_data(args.graph)
    assert len(roots) == 175168 and max(values[i] for i in roots.values()) == 37
    assert all(v is not None for v in values)
    print('Pinned graph/source verified; auditing proposed phase-two selector', flush=True)
    counts = Counter()
    for i, memory in enumerate(memories):
        stage = re.search(r'phase: (\w+)', memory)[1]
        if stage in ('Build', 'BuildFromB1'):
            continue
        board = chess.Board(fens[i])
        match = re.search(r'axis: Some\((Rank|File)\)', memory)
        axes = [match[1][0]] if match else [a for a in 'RF' if cage(board, a)]
        wanted = {phase_two(board, a, stage) for a in axes}
        actual = {(e[0], e[3]) for e in edges[i]}
        assert actual == wanted, (i, fens[i], memory, actual, wanted)
        counts['phase_two_states'] += 1
        counts[stage] += 1
        for white, black, child, label in edges[i]:
            if child is None:
                continue
            axis = label[3] if label.startswith('EX.') else label[2]
            next_stage = 'PushReply' if label.startswith('EX.') and 'Check' in label else 'PushFinish' if label.startswith('EX.') and 'Wait' in label else 'Reduce'
            assert 'axis: Some(' + ('Rank' if axis == 'R' else 'File') + ')' in memories[child]
            assert 'phase: ' + next_stage + ' ' in memories[child]
            if next_stage == 'PushReply':
                after = chess.Board(fens[child])
                if cage(after, axis):
                    assert phase_two(after, axis, next_stage) == phase_two(after, axis)
                else:
                    assert phase_two(after, axis, next_stage)[1].startswith('EX.')
            counts['phase_two_reply_transitions'] += 1
    print('Candidate selector and continuation audit passed; checking one-step errors', flush=True)
    # Longest compliant prefix from ANY legal start. Finite graph values decrease
    # on each ordinary edge, so descending value is a topological order.
    distance = [-1] * len(values)
    previous = [None] * len(values)
    for root in roots.values():
        distance[root] = 0
    for i in sorted(range(len(values)), key=values.__getitem__, reverse=True):
        assert distance[i] >= 0
        for e in edges[i]:
            child = e[2]
            if child is not None:
                assert values[child] < values[i]
                if distance[child] < distance[i] + 1:
                    distance[child], previous[child] = distance[i] + 1, (i, e)

    @lru_cache(maxsize=None)
    def resume(fen, axis):
        # All legal boards are roots. Restrict only the initial direction choice;
        # then retain the actual producer's remembered continuations in children.
        i = roots[fen]
        selected = [e for e in edges[i] if e[3].startswith(('2.' + axis, 'EX.' + axis))]
        assert selected and {phase_two(chess.Board(fen), axis)} == {(e[0], e[3]) for e in selected}
        best = max(selected, key=lambda e: 0 if e[2] is None else values[e[2]])
        return 1 + (0 if best[2] is None else values[best[2]]), best

    errors = Counter()
    maxima = {'remaining_after_error_reply': 0, 'total_including_prefix_and_error': 0, 'extra_over_same_prefix_bound': 0}
    witness = None
    gap = None
    for i, row in enumerate(edges):
        approach = [e for e in row if e[3].endswith(' King approach')]
        if not approach:
            continue
        board = chess.Board(fens[i])
        k = board.king(chess.WHITE)
        for axis in sorted({e[3][2] for e in approach}):
            correct = {e[0] for e in approach if e[3][2] == axis}
            errors['approach_position_axis_pairs'] += 1
            for move in list(board.legal_moves):
                if move.from_square != k or move.uci() in correct:
                    continue
                errors['wrong_king_steps'] += 1
                after = board.copy(stack=False)
                after.push(move)
                replies = list(after.legal_moves)
                assert replies and not after.is_checkmate()
                for reply in replies:
                    errors['wrong_step_reply_pairs'] += 1
                    assert not after.is_capture(reply)
                    child = after.copy(stack=False)
                    child.push(reply)
                    if not cage(child, axis):
                        errors['no_active_cage_reply_pairs'] += 1
                        if gap is None:
                            gap = dict(fen=fens[i], memory=memories[i], axis=axis,
                                       wrong=move.uci(), reply=reply.uci(), after=child.fen(),
                                       required=sorted(correct))
                        continue
                    errors['active_cage_reply_pairs'] += 1
                    fen = child.board_fen() + ' w - - 0 1'
                    bound, best = resume(fen, axis)
                    total = distance[i] + 1 + bound
                    maxima['remaining_after_error_reply'] = max(maxima['remaining_after_error_reply'], bound)
                    maxima['extra_over_same_prefix_bound'] = max(maxima['extra_over_same_prefix_bound'], 1 + bound - values[i])
                    if total > maxima['total_including_prefix_and_error']:
                        maxima['total_including_prefix_and_error'] = total
                        witness = (i, move.uci(), reply.uci(), fen, axis, bound)
    errors['distinct_recovery_board_axis_pairs'] = resume.cache_info().currsize
    assert errors['wrong_step_reply_pairs'] == errors['active_cage_reply_pairs'] + errors['no_active_cage_reply_pairs']
    # Replay the worst total witness WITH its actual prefix and board history.
    i, wrong, reply, fen, axis, bound = witness
    start = i
    prefix = []
    while previous[start] is not None:
        parent, e = previous[start]
        prefix.append(e[:2])
        start = parent
    tokens = [token for pair in reversed(prefix) for token in pair] + [wrong, reply]
    best = resume(fen, axis)[1]
    while True:
        white, black, child, _ = best
        tokens.append(white)
        if black != '-':
            tokens.append(black)
        if child is None:
            break
        best = max(edges[child], key=lambda e: 0 if e[2] is None else values[e[2]])
    game = original.mt.build_game(fens[start], tokens, 'half')
    assert (len(tokens) + 1) // 2 == maxima['total_including_prefix_and_error']
    game.headers['Event'] = 'Experimental single wrong king step; same-axis recovery'
    played = game.board()
    visits = Counter([(played.board_fen(), played.turn)])
    for move in game.mainline_moves():
        played.push(move)
        visits[played.board_fen(), played.turn] += 1
    result = dict(checker_commit=commit, checker_and_candidate_sha256_lf=hashes,
                  producer_base_commit=original.BASE, runtime_source_identity=expected['runtime_source_identity'],
                  graph_sha256_raw=digest(args.graph), retained_results_sha256_raw=digest(retained),
                  source_reconstruction_verified=True, candidate_audit=dict(counts),
                  recovery_scope='Exactly one arbitrary legal non-prescribed king step at a reached core king-approach turn; every legal reply; same held axis; no reset or fallback. Finite recovery suffixes measured only when the active cage survives.',
                  recovery_counts=dict(errors), recovery_maxima=maxima, unsupported_example=gap,
                  worst_witness=dict(error_position=fens[i], memory=memories[i], wrong=wrong, reply=reply,
                                     prefix_white_moves=distance[i], remaining_after_error_reply=bound,
                                     total_white_moves=maxima['total_including_prefix_and_error'],
                                     maximum_same_turn_board_occurrences=max(visits.values()),
                                     final_halfmove_clock=played.halfmove_clock),
                  limits='No all-prefix repetition audit after errors; no guarantee against arbitrary mistakes or repeated mistakes. A finite mating suffix and move budget alone do not establish history-aware recovery. No native Windows executable validation.',
                  environment='Linux/WSL')
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    (args.output / 'worst-single-error.pgn').write_text(str(game) + '\n')
    print(json.dumps(dict(candidate_audit=dict(counts), recovery_counts=dict(errors), recovery_maxima=maxima, unsupported_example=gap), indent=2), flush=True)


if __name__ == '__main__':
    main()
