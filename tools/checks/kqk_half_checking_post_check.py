"""Check the non-knight checking alternative in half-board FR4/FF4.

When the ordinary checking square is knight-distant from any corner, move
diagonally to the same checking line one square farther from Black instead.
Bounded availability and reply check; not a new whole-method verification.
"""
import argparse
from collections import Counter
import hashlib
import json
import subprocess
from pathlib import Path

import chess

from kqk_half_implementation_check import (
    DEPENDENCIES, ROOT, SOURCE_FILES, graph, run, source_digest,
)

SELF = 'tools/checks/kqk_half_checking_post_check.py'


def corner_knight(q):
    return any(sorted((abs(q % 8 - c % 8), abs(q // 8 - c // 8))) == [1, 2]
               for c in (chess.A1, chess.H1, chess.A8, chess.H8))


def alternative_check(board, ordinary, rule):
    b = board.king(False)
    q = ordinary.from_square
    d = ordinary.to_square
    if rule == 'FR4':
        target = chess.square(d % 8 + (1 if d % 8 > b % 8 else -1), b // 8)
    else:
        target = chess.square(b % 8, d // 8 + (1 if d // 8 > b // 8 else -1))
    return chess.Move(q, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-dir', type=Path, default=ROOT / 'target/wsl-tests/release')
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-half-checking-post.json')
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    hashes = {}
    for p in dict.fromkeys((*SOURCE_FILES, *DEPENDENCIES, SELF)):
        data = (ROOT / p).read_bytes().replace(b'\r\n', b'\n')
        assert data == subprocess.check_output(['git', 'show', f'{commit}:{p}'], cwd=ROOT).replace(b'\r\n', b'\n')
        if p not in SOURCE_FILES:
            hashes[p] = hashlib.sha256(data).hexdigest()
    identity = source_digest()
    assert identity == '97db85163ea3b397', 'Research pinned to the retained half-board corner-condition build.'
    assert run(args.binary_dir, 'kqk_daniel', ['--half'], 'build-id').strip() == identity
    destination = ROOT / 'target/kqk-half-checking-post.tsv'
    payload = graph(args.binary_dir, 'kqk_daniel', ['--half'], identity, destination)
    nodes, choices = {}, set()
    for row in destination.open():
        f = row.rstrip('\n').split('\t')
        if f[0] == 'node':
            nodes[f[1]] = f[5]
        elif f[0] == 'edge' and f[6].split()[0] in ('FR4', 'FF4'):
            choices.add((f[1], f[3], f[6].split()[0]))
    checked, changed, penultimate, old_corner_replies = Counter(), Counter(), Counter(), Counter()
    for node, uci, rule in sorted(choices):
        board = chess.Board(nodes[node])
        k, b = board.king(True), board.king(False)
        ordinary = chess.Move.from_uci(uci)
        checked[rule] += 1
        if not corner_knight(ordinary.to_square):
            continue
        old = board.copy(stack=False)
        old.push(ordinary)
        old_corner_replies[rule] += sum(m.to_square in (0, 7, 56, 63)
                                      and sorted((abs(ordinary.to_square % 8 - m.to_square % 8),
                                                  abs(ordinary.to_square // 8 - m.to_square // 8))) == [1, 2]
                                      for m in old.legal_moves)
        candidate = alternative_check(board, ordinary, rule)
        assert candidate in board.legal_moves
        assert abs(candidate.to_square % 8 - candidate.from_square % 8) == 1
        assert abs(candidate.to_square // 8 - candidate.from_square // 8) == 1
        assert not corner_knight(candidate.to_square)
        assert chess.square_distance(candidate.to_square, b) == chess.square_distance(ordinary.to_square, b) + 1
        assert chess.square_distance(candidate.to_square, b) >= 3
        board.push(candidate)
        assert board.is_check()
        for reply in board.legal_moves:
            assert not board.is_capture(reply)
            d, nb = candidate.to_square, reply.to_square
            axis = (k // 8, d // 8, nb // 8) if rule == 'FR4' else (k % 8, d % 8, nb % 8)
            assert min(axis[0], axis[2]) < axis[1] < max(axis[0], axis[2])
        changed[rule] += 1
        penultimate[rule] += (b // 8 in (1, 6) if rule == 'FR4' else b % 8 in (1, 6))
    example = chess.Board('1k1K4/8/2Q5/8/8/8/8/8 w - - 0 1')
    candidate = chess.Move.from_uci('c6b5')
    assert candidate == alternative_check(example, chess.Move.from_uci('c6b6'), 'FF4')
    example.push(candidate)
    replies = list(example.legal_moves)
    assert {m.uci() for m in replies} == {'b8a8', 'b8a7'}
    for reply in replies:
        line = example.copy(stack=False)
        line.push(reply)
        move = chess.Move.from_uci('d8c7')
        assert move in line.legal_moves
        line.push(move)
        for defence in line.legal_moves:
            mate = line.copy(stack=False)
            mate.push(defence)
            move = chess.Move.from_uci('b5b7')
            assert move in mate.legal_moves
            mate.push(move)
            assert mate.is_checkmate()
    result = dict(code_and_checker_commit=commit, runtime_source_identity=identity,
                  checker_and_dependency_sha256_lf=hashes, execution='Windows Python; Ubuntu/WSL baseline export',
                  half_graph_payload_sha256=payload, checking_choices_checked=dict(checked),
                  knight_corner_checking_posts_with_safe_alternative=dict(changed),
                  alternatives_on_penultimate_checking_line=dict(penultimate),
                  ordinary_corner_knight_reply_edges=dict(old_corner_replies),
                  alternative_has_no_corner_knight_post=True,
                  example=dict(fen='1k1K4/8/2Q5/8/8/8/8/8 w - - 0 1',
                               alternative='Qb5+', black_replies=['Ka8', 'Ka7'], finish='Kc7, then Qb7#'))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
