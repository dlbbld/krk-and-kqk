"""Measure queen-safety scope and later corner opposition in the current graph.

This comparison removes safety only in a separate Python model; it does not
alter the adopted method or a Rust source tree. Results default to target/.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import types

import chess
import kqk_model as safe

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import source_digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('graph', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'target/kqk-safety-scope.json')
    args = parser.parse_args()
    source = Path(safe.__file__).read_text(encoding='utf-8')
    first = '    if kingdist(q,b)==1 and kingdist(q,k)!=1:return None\n'
    second = '\n            and (kingdist(m.to_square,b)!=1 or kingdist(m.to_square,k)==1)]'
    assert source.count(first) == source.count(second) == 1
    patched = source.replace(first, '').replace(second, ']')
    loose = types.ModuleType('kqk_model_without_safety')
    exec(compile(patched, 'kqk_model_without_safety', 'exec'), loose.__dict__)
    _, ordinary = safe.proposal_model()
    _, altered = loose.proposal_model()
    aliases = {'ReachKnightDistance': 'PrepareEntry', 'ContinuePreparation': 'PrepareRepeat'}
    totals, changes = Counter(), Counter()
    corner_states = 0
    identity = source_digest()
    checked_identity = False
    states = 0
    with args.graph.open(encoding='utf-8') as stream:
        for row in stream:
            f = row.rstrip('\n').split('\t')
            if f[0] == 'source':
                assert f[1] == identity, 'Graph does not match the checkout source.'
                checked_identity = True
            if f[0] != 'node':
                continue
            assert checked_identity and int(f[1]) == states
            board = chess.Board(f[5])
            k, q, b = board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)
            phase = re.search(r'phase: (\w+)', f[6]).group(1)
            phase = aliases.get(phase, phase)
            label, moves = ordinary['moves_at'](k, q, b, phase)
            other_label, other_moves = altered['moves_at'](k, q, b, phase)
            totals[label] += 1
            if label != other_label or set(moves) != set(other_moves):
                changes[label] += 1
            if label != 'Z1' and safe.corner(b) and safe.kingdist(k, b) == 2 and (
                    k % 8 == b % 8 or k // 8 == b // 8):
                mates = []
                for move in board.legal_moves:
                    after = board.copy(stack=False)
                    after.push(move)
                    if after.is_checkmate():
                        mates.append(move)
                assert mates, 'Later corner opposition has no mate in one.'
                corner_states += 1
            states += 1
    assert checked_identity and states == 193772
    with args.graph.open('rb') as stream:
        graph_hash = hashlib.file_digest(stream, 'sha256').hexdigest()
    result = {'runtime_source': identity, 'states': states,
              'code_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'model_sha256': hashlib.sha256(Path(safe.__file__).read_bytes()).hexdigest(),
              'graph_sha256': graph_hash,
              'rule_states': dict(sorted(totals.items())),
              'changed_rule_or_move_sets': {k: changes[k] for k in sorted(totals)},
              'later_corner_opposition_states_with_mate_in_one': corner_states}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
