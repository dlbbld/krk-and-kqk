"""Review explicit exit branches and proposed corner rules; no runtime edits.

The existing review's document-only model supplies independent half-board
instructions and chess mechanics. Instrument only candidate eligibility and
the newly explicit B2 continuation. All generated move sets are compared with
the complete, source-verified Rust graph, including initial positions.
"""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

import kqk_half_document_check as model

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, source_digest
sys.path.insert(0, str(ROOT / 'tools/checks'))
from explicit_continuations_check import run, read_graph

REVIEWED = '92f54fe'
SCRATCH = ROOT / 'target/review-latest'
BINARY = ROOT / 'target/wsl-tests/release'


def pieces(fen):
    board = chess.Board(fen)
    kind = chess.QUEEN if board.queens else chess.ROOK
    return board.king(True), next(iter(board.pieces(kind, True))), board.king(False)


def outside(k, q, b):
    if q % 8 == b % 8 or q // 8 == b // 8:
        return False
    left, right = (0, q % 8) if b % 8 < q % 8 else (q % 8, 7)
    low, high = (0, q // 8) if b // 8 < q // 8 else (q // 8, 7)
    return not (left <= k % 8 <= right and low <= k // 8 <= high)


def dims(q, b):
    return (q % 8 if b % 8 < q % 8 else 7 - q % 8,
            q // 8 if b // 8 < q // 8 else 7 - q // 8)


def quarter_cage(k, r, b):
    return model.adjacent(k, r) and outside(k, r, b)


def quarter_final(k, r, b):
    if not quarter_cage(k, r, b):
        return False
    width, height = dims(r, b)
    cx, cy = (0 if b % 8 < r % 8 else 7), (0 if b // 8 < r // 8 else 7)
    dx, dy = (1 if cx == 0 else -1), (1 if cy == 0 else -1)
    if height == 1:
        return r == chess.square(cx + 2 * dx, cy + dy) and k == chess.square(cx + dx, cy + 2 * dy)
    if width == 1:
        return r == chess.square(cx + dx, cy + 2 * dy) and k == chess.square(cx + 2 * dx, cy + dy)
    return False


def valid_queen_cage(k, q, b):
    w, h = dims(q, b)
    return (outside(k, q, b) and w * h > 2
            and (not model.adjacent(q, b) or model.adjacent(q, k)))


def after_white(position, uci):
    k, q, b = position
    move = chess.Move.from_uci(uci)
    return (move.to_square, q, b) if move.from_square == k else (k, move.to_square, b)


def export(name, binary, flag, identity):
    raw = run(BINARY / binary, flag, 'graph')
    source, fens, labels, edges = read_graph(raw)
    assert source == identity
    path = SCRATCH / (name + '.tsv')
    path.write_text(raw, encoding='utf-8', newline='\n')
    return path, fens, labels, edges, hashlib.sha256(raw.split('\n', 1)[1].encode()).hexdigest()


def condition_checks(identity):
    counts, inverted = Counter(), Counter()
    _, fens, labels, edges, quarter_hash = export('quarter', 'krk_daniel', '--quarter', identity)
    pos = {key: pieces(fen) for key, fen in fens.items()}
    for parent, white, black, target, rule in edges:
        if target == '-':
            continue
        if rule == 'B4':
            branch = quarter_cage(*pos[target])
            allowed = {'R1', 'R2', 'R3', 'R4', 'R5', 'FR1', 'FR2', 'FF1', 'FF2', 'MR1', 'MR2', 'MF1', 'MF2'}
            other = {'B1', 'B2', 'B3', 'B4'}
        elif rule in ('FR2', 'FF2'):
            branch = quarter_final(*after_white(pos[parent], white))
            assert quarter_final(*pos[target]) == branch
            allowed = {'MR1', 'MR2'} if rule == 'FR2' else {'MF1', 'MF2'}
            other = {'FR1', 'FR2'} if rule == 'FR2' else {'FF1', 'FF2'}
        elif rule in ('FR1', 'FF1'):
            assert not quarter_final(*after_white(pos[parent], white))
            assert not quarter_final(*pos[target])
            counts['quarter_' + rule + '_edges_not_completing_final'] += 1
            continue
        else:
            continue
        actual = labels[target]
        assert actual <= (allowed if branch else other), (rule, parent, target)
        counts['quarter_' + rule + ('_exit' if branch else '_restart')] += 1
        inverted['quarter_' + rule] += not actual <= (other if branch else allowed)
    _, fens, labels, edges, cage_hash = export('cage-knight', 'kqk_daniel', '--cage-knight', identity)
    pos = {key: pieces(fen) for key, fen in fens.items()}
    for parent, white, black, target, rule in edges:
        if target == '-':
            continue
        if rule == 'C2':
            branch = valid_queen_cage(*pos[target])
            yes = {'K1', 'K2', 'K3', 'F1', 'F2', 'F3', 'F4', 'T1', 'T2', 'T3', 'M1'}
            no = {'C1', 'C2', 'C3'}
            assert labels[target] <= (yes if branch else no)
            counts['cage_C2_' + ('exit' if branch else 'restart')] += 1
            inverted['cage_C2'] += not labels[target] <= (no if branch else yes)
        elif rule == 'F1':
            # Check the written two-square final confinement with python-chess.
            k, q, b = pos[target]
            assert valid_queen_cage(k, q, b)
            board = chess.Board(fens[target])
            board.turn = chess.BLACK
            replies = list(board.legal_moves)
            assert len(replies) == 1 and not board.is_capture(replies[0])
            other = replies[0].to_square
            board.push(replies[0])
            board.turn = chess.BLACK
            back = list(board.legal_moves)
            assert len(back) == 1 and back[0].to_square == b
            corner = b if b in model.CORNERS else other
            assert corner in model.CORNERS
            assert abs(b % 8 - other % 8) + abs(b // 8 - other // 8) == 1
            dx, dy = (1 if corner % 8 == 0 else -1), (1 if corner // 8 == 0 else -1)
            band = ({chess.square(corner % 8 + 2 * dx, corner // 8 + i * dy) for i in range(3)}
                    if b % 8 == other % 8 else
                    {chess.square(corner % 8 + i * dx, corner // 8 + 2 * dy) for i in range(3)})
            assert labels[target] <= ({'M1'} if k in band else {'T1', 'T2', 'T3'})
            counts['cage_F1_explicit_exit'] += 1
    return dict(counts), dict(inverted), {'quarter': quarter_hash, 'cage-knight': cage_hash}


def knight(q, b):
    return sorted((abs(q % 8 - b % 8), abs(q // 8 - b // 8))) == [1, 2]


def corner_checks(identity):
    path, _, _, _, payload = export('queen-half', 'kqk_daniel', '--half', identity)
    source, nodes, edges = model.read_graph(path)
    assert source == identity
    global_filter = model.candidates
    white_moves = model.white_moves
    model.stalemate = lru_cache(None)(model.stalemate)
    mismatch = Counter()
    stale_choices = Counter()
    raw_patterns = Counter()
    gaps_count = Counter()
    continuations = Counter()
    examples = {}
    for number, (index, node) in enumerate(nodes.items(), 1):
        k, q, b, axis = node['k'], node['q'], node['b'], node['axis']
        has = any(model.cage_depth(k, q, b, a) is not None for a in (model.RANK, model.FILE))
        memory = axis or ('S' if has else 'B')
        legal = white_moves(k, q, b)
        model.white_moves = lambda *_: legal
        actual = set()
        for e in edges[index]:
            move = chess.Move.from_uci(e['white'])
            result = (move.to_square, q) if move.from_square == k else (k, move.to_square)
            actual.add((e['label'].split()[0], result))
        modes = {
            'global': global_filter,
            'queen_destination_only': lambda kk, qq, bb, moves: [m for m in moves
                if not (m[1] != qq and bb in model.CORNERS and knight(m[1], bb))],
            'resulting_queen_shape': lambda kk, qq, bb, moves: [m for m in moves
                if not (bb in model.CORNERS and knight(m[1], bb))],
            'unfiltered': lambda kk, qq, bb, moves: list(moves),
        }
        acts_by_mode = {}
        for mode, predicate in modes.items():
            model.candidates = predicate
            gaps = []
            acts = model.instructed(k, q, b, memory, gaps, b2_reading='entry')
            mine = {(rule, move) for rule, move, _ in acts}
            acts_by_mode[mode] = mine
            gaps_count[mode] += bool(gaps or not acts)
            mismatch[mode] += mine != actual
            if mode == 'queen_destination_only':
                for rule, move in mine:
                    if model.stalemate(*move, b):
                        stale_choices[rule] += 1
                        examples.setdefault(rule, {'fen': model.fen_of(k, q, b),
                                                  'move': model.move_text(k, q, move)})
            if mode == 'unfiltered':
                for rule, move in mine:
                    if model.stalemate(*move, b):
                        assert b in model.CORNERS and knight(move[1], b)
                        raw_patterns[rule] += 1
        assert acts_by_mode['global'] == actual
        assert acts_by_mode['resulting_queen_shape'] == actual
        # New B2 text checks for a cage after Black replies. Other memory is local.
        for e in edges[index]:
            if e['target'] == '-':
                continue
            child = nodes[int(e['target'])]
            rule = e['label'].split()[0]
            child_has = any(model.cage_depth(child['k'], child['q'], child['b'], a) is not None
                            for a in (model.RANK, model.FILE))
            want = (model.RANK if rule.startswith('FR') else model.FILE if rule.startswith('FF')
                    else 'S' if rule == 'B1' or (rule == 'B2' and child_has) else 'B')
            got = child['axis'] or ('S' if child_has else 'B')
            assert want == got, ('continuation', rule, index, e['target'])
            if rule == 'B2':
                continuations['B2_exit' if child_has else 'B2_restart'] += 1
        if number % 40000 == 0:
            print(f'Queen-half: {number}/{len(nodes)} states checked', flush=True)
    model.candidates = global_filter
    model.white_moves = white_moves
    return {'states': len(nodes), 'roots': sum(n['root'] for n in nodes.values()),
            'graph_payload_sha256': payload, 'move_and_rule_mismatch_states': dict(mismatch),
            'gap_states': dict(gaps_count), 'queen_only_stalemating_choices': dict(stale_choices),
            'unfiltered_stalemating_choices': dict(raw_patterns),
            'queen_only_failure_examples': examples, 'B2_conditional_edges': dict(continuations)}


def main():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    reviewed = subprocess.check_output(['git', 'rev-parse', REVIEWED], cwd=ROOT, text=True).strip()
    for relative in SOURCE_FILES:
        data = (ROOT / relative).read_bytes().replace(b'\r\n', b'\n')
        old = subprocess.check_output(['git', 'show', f'{reviewed}:{relative}'], cwd=ROOT)
        assert data == old.replace(b'\r\n', b'\n')
    identity = source_digest()
    for binary in ('kqk_daniel', 'krk_daniel'):
        assert run(BINARY / binary, 'build-id').strip() == identity
    counts, negatives, hashes = condition_checks(identity)
    print('Changed continuation branches and F1/FR1 checks pass.', flush=True)
    result = {'reviewed_commit': reviewed, 'runtime_source_identity': identity,
              'execution': 'Linux binaries under Ubuntu/WSL; Windows Python review',
              'condition_checks': counts, 'inverted_branch_negative_controls_detected': negatives,
              'other_graph_payloads': hashes, 'queen_half': corner_checks(identity)}
    result['checker_sha256_lf'] = hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    output = SCRATCH / 'conditions-and-corner.json'
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
