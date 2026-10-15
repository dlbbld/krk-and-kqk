"""Research the proposed half-board corner startup finish; no controller edits.

At a corner-knight position shift the queen one square farther from the corner
along its longer coordinate: Qc7-d7 or Qb6-b5 against Ka8. Enumerate all legal
starts. For valid final cages, consult the existing cage-knight finish graph.
Also inspect the current half-board graph for later entries into this shape.
This is a bounded proposal check, not a verification of an adopted new method.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

import chess

from kqk_half_implementation_check import (
    DEPENDENCIES, ROOT, SOURCE_FILES, graph, run, source_digest,
)

SELF = 'tools/checks/kqk_half_corner_finish_check.py'
EXPECTED_SOURCE = '97db85163ea3b397'
CORNERS = (chess.A1, chess.H1, chess.A8, chess.H8)


def pieces(board):
    return board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)


def corner_knight(q, b):
    return b in CORNERS and sorted((abs(q % 8 - b % 8), abs(q // 8 - b // 8))) == [1, 2]


def outside(k, q, b):
    xs = range(q % 8 + 1) if b % 8 < q % 8 else range(q % 8, 8)
    ys = range(q // 8 + 1) if b // 8 < q // 8 else range(q // 8, 8)
    return not (k % 8 in xs and k // 8 in ys)


def shift(board):
    k, q, b = pieces(board)
    dx, dy = q % 8 - b % 8, q // 8 - b // 8
    nq = chess.square(q % 8 + ((1 if dx > 0 else -1) if abs(dx) == 2 else 0),
                      q // 8 + ((1 if dy > 0 else -1) if abs(dy) == 2 else 0))
    move = chess.Move(q, nq)
    if move not in board.legal_moves:
        assert nq == k
        return 'queen destination occupied by our king', move, None
    board = board.copy(stack=False)
    board.push(move)
    if board.is_stalemate():
        return 'queen shift stalemates', move, None
    replies = list(board.legal_moves)
    assert len(replies) == 1 and not board.is_capture(replies[0]) and not board.is_check()
    board.push(replies[0])
    # With White fixed, Black can return only to the original corner.
    back = board.copy(stack=False)
    back.turn = chess.BLACK
    assert [m.to_square for m in back.legal_moves] == [b]
    category = 'valid final cage' if outside(k, nq, b) else 'our king on the final cage wall'
    return category, move, board


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT / 'target/wsl-tests/release')
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-half-corner-finish.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for relative in dict.fromkeys((*SOURCE_FILES, *DEPENDENCIES, SELF)):
        data = (ROOT / relative).read_bytes().replace(b'\r\n', b'\n')
        retained = subprocess.check_output(['git', 'show', f'{commit}:{relative}'], cwd=ROOT)
        assert data == retained.replace(b'\r\n', b'\n'), relative
        if relative not in SOURCE_FILES:
            hashes[relative] = hashlib.sha256(data).hexdigest()
    identity = source_digest()
    assert identity == EXPECTED_SOURCE, 'Research pinned to the retained corner-condition build.'
    assert run(args.binary_dir, 'kqk_daniel', ['--half'], 'build-id').strip() == identity
    starts, final_positions = Counter(), set()
    for b in CORNERS:
        for q in chess.SQUARES:
            if not corner_knight(q, b):
                continue
            for k in chess.SQUARES:
                board = chess.Board(None)
                for s, p in ((k, chess.Piece(chess.KING, True)), (q, chess.Piece(chess.QUEEN, True)),
                             (b, chess.Piece(chess.KING, False))):
                    board.set_piece_at(s, p)
                if not board.is_valid() or pieces(board) != (k, q, b):
                    continue
                category, _, after = shift(board)
                starts[category] += 1
                if category == 'valid final cage':
                    final_positions.add(after.board_fen())
    assert sum(starts.values()) == 472
    folder = ROOT / 'target/kqk-half-corner-finish'
    folder.mkdir(parents=True, exist_ok=True)
    half, finish = folder / 'half.tsv', folder / 'finish.tsv'
    half_hash = graph(args.binary_dir, 'kqk_daniel', ['--half'], identity, half)
    finish_hash = graph(args.binary_dir, 'kqk_daniel', ['--cage-knight'], identity, finish)
    nodes, patterns, root_patterns, labels = {}, set(), set(), {}
    for row in half.open():
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            nodes[f[1]] = f[5]
            if corner_knight(*pieces(chess.Board(f[5]))[1:]):
                patterns.add(f[1])
                if f[2] == '1':
                    root_patterns.add(f[1])
        elif f[0] == 'edge':
            labels.setdefault(f[1], set()).add(f[6].split()[0])
    incoming, king_risk = Counter(), Counter()
    for row in half.open():
        f = row.rstrip('\n').split('\t')
        if f[0] == 'edge' and f[5] in patterns:
            incoming[f[6].split()[0]] += 1
            if labels[f[5]] & {'FR6', 'FF6'}:
                king_risk[f[6].split()[0]] += 1
    values, entry_labels, matching_roots = [], {}, set()
    for row in finish.open():
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node' and f[2] == '1' and chess.Board(f[5]).board_fen() in final_positions:
            assert f[3] == '0' and f[4] != '-'
            values.append(int(f[4]))
            matching_roots.add(f[1])
    assert len(values) == len(final_positions) == starts['valid final cage']
    for row in finish.open():
        f = row.rstrip('\n').split('\t')
        if f[0] == 'edge' and f[1] in matching_roots:
            label = f[6].split()[0]
            assert label in ('T1', 'T2', 'T3', 'M1')
            entry_labels[label] = entry_labels.get(label, 0) + 1
    examples = []
    for fen in ('k1K5/2Q5/8/8/8/8/8/8 w - - 0 1',
                'k7/2QK4/8/8/8/8/8/8 w - - 0 1',
                'k2K4/2Q5/8/8/8/8/8/8 w - - 0 1'):
        board = chess.Board(fen)
        assert board.is_valid()
        category, move, _ = shift(board)
        mates = []
        for m in board.legal_moves:
            child = board.copy(stack=False)
            child.push(m)
            if child.is_checkmate():
                mates.append(m.uci())
        examples.append(dict(fen=fen, proposed_move=move.uci(), result=category, mates_in_one=mates))
    board = chess.Board('1k1K4/8/2Q5/8/8/8/8/8 w - - 0 1')
    for uci in ('c6b6', 'b8a8', 'd8c7'):
        move = chess.Move.from_uci(uci)
        assert move in board.legal_moves
        board.push(move)
    assert board.is_stalemate()
    result = dict(code_and_checker_commit=commit, runtime_source_identity=identity,
                  checker_and_dependency_sha256_lf=hashes, execution='Windows Python; Ubuntu/WSL binaries',
                  startup_positions=sum(starts.values()), startup_shift_results=dict(starts), examples=examples,
                  half_graph_payload_sha256=half_hash, finish_graph_payload_sha256=finish_hash,
                  baseline_pattern_states=len(patterns), baseline_pattern_roots=len(root_patterns),
                  baseline_incoming_pattern_edges=dict(incoming),
                  baseline_incoming_pattern_edges_needing_king_restriction=dict(king_risk),
                  ordinary_play_counterexample=dict(fen='1k1K4/8/2Q5/8/8/8/8/8 w - - 0 1',
                                                    line='Qb6+ Ka8 Kc7 stalemate', rule='FF4, then unsafe FF5'),
                  valid_entries_using_existing_finish=dict(entries=len(values), maximum_white_moves_including_shift=1+max(values),
                                                          first_rule_reply_edges=entry_labels))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
