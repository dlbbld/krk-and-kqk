"""Review Daniel's edge example and the broader half-board approach restriction.

Experiment only: queen destinations exclude knight distance from a cornered
Black king; king approaches exclude an already knight-distant queen and any
edge Black king. No runtime or instruction document is changed.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

import chess
import kqk_half_document_check as model

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'target/review-latest/edge-approach.json'


def knight(q, b):
    return sorted((abs(q % 8 - b % 8), abs(q // 8 - b // 8))) == [1, 2]


def edge(b):
    return b % 8 in (0, 7) or b // 8 in (0, 7)


def eligibility(k, q, b, moves):
    return [mv for mv in moves if not (
        (mv[1] != q and b in model.CORNERS and knight(mv[1], b))
        or (mv[0] != k and edge(b) and knight(q, b)))]


def example(fen, uci):
    board = chess.Board(fen)
    assert board.is_valid()
    k, q, b = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
    actions = [(r, model.move_text(k, q, mv))
               for r, mv, _ in model.instructed(k, q, b, model.RANK, [])]
    move = chess.Move.from_uci(uci)
    assert move in board.legal_moves
    san = board.san(move)
    board.push(move)
    return dict(fen=fen, half_rank_actions=actions, tested_move=san,
                stalemate=board.is_stalemate(), replies=[board.san(m) for m in board.legal_moves])


def main():
    result = {'reviewed_commit': subprocess.check_output(
        ['git', 'rev-parse', '92f54fe'], cwd=ROOT, text=True).strip()}
    result['examples'] = [
        example('4k3/8/3Q4/4K3/8/8/8/8 w - - 0 1', 'e5e6'),
        example('4k3/2Q5/8/8/8/8/8/K7 w - - 0 1', 'a1b2')]
    source, nodes, edges = model.read_graph(ROOT / 'target/review-latest/queen-half.tsv')
    assert source == '0fa00e1aa6006342'
    result['runtime_source_identity'] = source
    safe = Counter()
    for idx, node in nodes.items():
        k, q, b = node['k'], node['q'], node['b']
        if not edge(b) or not knight(q, b):
            continue
        for rule, uci in {(e['label'].split()[0], e['white']) for e in edges[idx]}:
            if rule not in ('FR5', 'FF5'):
                continue
            move = chess.Move.from_uci(uci)
            assert move.from_square == k and not model.stalemate(move.to_square, q, b)
            safe[rule] += 1
    result['safe_current_approach_choices_excluded_by_edge_rule'] = dict(safe)
    print('Examples and current-graph comparison pass; exploring broader edge rule.', flush=True)
    model.candidates = eligibility
    starts, roots, states, transitions, gaps = model.explore('entry')
    model._NODES = states
    stale, captures = Counter(), 0
    for s in states:
        for rule, (nk, nq), _ in transitions[s][0]:
            if model.stalemate(nk, nq, s[2]):
                stale[rule] += 1
        captures += sum(t == 'capture' for _, _, _, t in transitions[s][1])
    values = model.solve(states, transitions)
    mating = [values[states[r]] for r in roots if values[states[r]] is not None]
    result['experimental_edge_rule'] = dict(
        starts=len(starts), states=len(states), gap_states=len(gaps),
        stalemating_choices=dict(stale), capture_edges=captures,
        mating_starts=len(mating), maximum=max(mating) if mating else None,
        failed_examples=[model.fen_of(*states[r][:3]) for r in roots
                         if values[states[r]] is None][:5])
    result['checker_sha256_lf'] = hashlib.sha256(
        Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    OUT.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
