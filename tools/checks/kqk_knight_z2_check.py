"""Compare startup Z2 against the retained pre-Z2 controller, including all play.

The baseline source is pinned; its executable must report that tree's identity.
Compare semantic nodes and edges rather than graph numbering. Independently
derive the Z2 pictures and check their mating moves with python-chess. This
is an implementation check, not a blinded review or a human usability test.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import chess

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, artifact_identity, executable

BASE_COMMIT = '6219c9fd8f8fa62a4c43354794a1ece93eca425b'


def digest_tree(commit):
    value = 0xcbf29ce484222325
    for name in SOURCE_FILES:
        data = subprocess.check_output(['git', 'show', f'{commit}:{name}'], cwd=ROOT)
        for byte in data.replace(b'\r\n', b'\n'):
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    return f'{value:016x}'


def derive_z2():
    expected = {}
    overlap = 0
    for black in (chess.A1, chess.A8, chess.H1, chess.H8):
        bf, br = chess.square_file(black), chess.square_rank(black)
        target = chess.square(1 if bf == 0 else 6, 1 if br == 0 else 6)
        for queen in chess.SQUARES:
            df = abs(chess.square_file(queen) - bf)
            dr = abs(chess.square_rank(queen) - br)
            if sorted((df, dr)) != [1, 2]:
                continue
            for king in chess.SQUARES:
                if len({king, queen, black}) != 3 or chess.square_distance(king, target) != 1:
                    continue
                board = chess.Board(None)
                for square, piece in ((king, chess.Piece(chess.KING, chess.WHITE)),
                                      (queen, chess.Piece(chess.QUEEN, chess.WHITE)),
                                      (black, chess.Piece(chess.KING, chess.BLACK))):
                    board.set_piece_at(square, piece)
                if not board.is_valid():
                    continue
                kf, kr = chess.square_file(king), chess.square_rank(king)
                opposition = ((kf == bf and abs(kr - br) == 2)
                              or (kr == br and abs(kf - bf) == 2))
                move = chess.Move(queen, target)
                assert move in board.legal_moves
                fen = board.fen()
                board.push(move)
                assert board.is_checkmate(), fen
                if opposition:
                    overlap += 1
                else:
                    expected[fen] = move.uci()
    assert len(expected) == 16 and overlap == 16
    return expected, overlap


def capture(binary, path, identity):
    actual = subprocess.check_output([str(binary), 'build-id'], text=True).strip()
    assert actual == identity, (actual, identity)
    with path.open('wb') as output:
        subprocess.run([str(binary), '--knight-approach', 'graph'], stdout=output, check=True)
    with path.open(encoding='utf-8') as stream:
        assert stream.readline().strip() == 'source\t' + identity
        assert stream.readline().strip() == 'method\tKQK knight approach method'
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(path):
    nodes, by_key, incoming = [], {}, Counter()
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                assert int(f[1]) == len(nodes)
                key = (f[5], f[6])
                assert key not in by_key and f[3] == '0' and f[4] != '-'
                row = {'key': key, 'root': f[2] == '1', 'value': int(f[4])}
                nodes.append(row)
                by_key[key] = row
            elif f[0] == 'edge' and f[5] != '-':
                incoming[int(f[5])] += 1
    current, edges = None, set()

    def finish():
        if current is None:
            return
        row = nodes[current]
        row['incoming_edges'] = incoming[current]
        row['edge_count'] = len(edges)
        row['edges_sha256'] = hashlib.sha256(
            json.dumps(sorted(edges), separators=(',', ':')).encode()).hexdigest()
        row['only_z2_mate'] = (
            len(edges) == 1
            and next(iter(edges))[3] == 'Z2 Guarded corner mate'
            and next(iter(edges))[1:3] == ('-', ('-', '-')))

    with path.open(encoding='utf-8') as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                finish()
                current, edges = int(f[1]), set()
            elif f[0] == 'edge':
                assert int(f[1]) == current
                target = nodes[int(f[5])]['key'] if f[5] != '-' else ('-', '-')
                edges.add((f[3], f[4], target, f[6]))
        finish()
    return nodes, by_key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before-binary', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), 'Refusing to overwrite a receipt'
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    checker = Path(__file__).relative_to(ROOT).as_posix()
    for name in (*SOURCE_FILES, checker, 'tools/method_tools.py'):
        data = subprocess.check_output(['git', 'show', f'{commit}:{name}'], cwd=ROOT)
        assert data.replace(b'\r\n', b'\n') == (ROOT / name).read_bytes().replace(b'\r\n', b'\n'), name
    source, binary_sha = artifact_identity('queen')
    before_source = digest_tree(BASE_COMMIT)
    scratch = ROOT / 'target/kqk-knight-z2'
    scratch.mkdir(exist_ok=True)
    before_path, after_path = scratch / 'before.tsv', scratch / 'after.tsv'
    before_graph_sha = capture(args.before_binary, before_path, before_source)
    after_graph_sha = capture(executable('queen'), after_path, source)
    before_nodes, before = inspect(before_path)
    after_nodes, after = inspect(after_path)
    expected, overlap = derive_z2()
    removed, added = set(before) - set(after), set(after) - set(before)
    assert len(removed) == len(added) == 16
    assert {fen for fen, memory in removed} == set(expected)
    assert {fen for fen, memory in added} == set(expected)
    for key in removed:
        assert before[key]['root'] and before[key]['incoming_edges'] == 0
        assert key[1] == 'Queen(Play { phase: BuildCage })'
    for key in added:
        row = after[key]
        assert row['root'] and row['value'] == 1 and row['incoming_edges'] == 0
        assert key[1] == 'Queen(Play { phase: QuickKnightMate })'
        assert row['only_z2_mate']
        edge = {(expected[key[0]], '-', ('-', '-'), 'Z2 Guarded corner mate')}
        assert row['edges_sha256'] == hashlib.sha256(json.dumps(sorted(edge), separators=(',', ':')).encode()).hexdigest()
    for key in set(before) & set(after):
        # Replacing the old startup choices removes their incoming edges
        # at later nodes, without changing those nodes' own play.
        for field in ('root', 'value', 'edge_count', 'edges_sha256', 'only_z2_mate'):
            assert before[key][field] == after[key][field], (key, field)
    roots = [row for row in after_nodes if row['root']]
    assert len(roots) == 144508 and len(before_nodes) == len(after_nodes) == 193772
    result = dict(commit=commit, runtime_source_identity=source, binary_sha256=binary_sha,
                  checker_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                  python_chess_version=chess.__version__, baseline_commit=BASE_COMMIT,
                  baseline_runtime_identity=before_source,
                  baseline_binary_sha256=hashlib.sha256(args.before_binary.read_bytes()).hexdigest(),
                  before_graph_sha256=before_graph_sha, after_graph_sha256=after_graph_sha,
                  source_graph_line_endings='LF', states=len(after_nodes), legal_starts=len(roots),
                  unchanged_semantic_states=len(set(before) & set(after)), changed_starting_states=16,
                  z1_priority_overlaps=overlap, z2_pictures=expected,
                  all_starts_mate=True, maximum=max(row['value'] for row in roots),
                  sum_longest_lengths=sum(row['value'] for row in roots),
                  all_other_nodes_outgoing_edges_memories_values_identical=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(result, indent=2, sort_keys=True) + '\n').encode())
    print(f"Z2: 16 startup mates; {result['unchanged_semantic_states']} other states unchanged; all 144508 starts mate.")


if __name__ == '__main__':
    main()
