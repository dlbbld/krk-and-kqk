"""Investigate moving KRK half-board's startup treatment into phase one.

All changes are isolated experiments reconstructed from BASE. The adopted
controller and instructions are never edited. B0 uses the user's clarified
opposite-empty-edge move, not the old sequence's one-line first move.
"""
import argparse
from collections import Counter, defaultdict
import difflib
import gc
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import method_tools as mt
import method_graph
import live_checks

BASE = 'c65ce4dac2c7c1405ae5d0000c984951100cc3c0'
SELF = 'tools/checks/krk_half_phase_one_startup_check.py'
VARIANTS = ('no-zero', 'local-guards', 'b0-edge')
WORK = ROOT / 'target/krk-half-phase-one-options'


def blob(name):
    return subprocess.check_output(['git', 'show', BASE + ':' + name], cwd=ROOT).replace(b'\r\n', b'\n')


def replace_once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def variant_source(variant):
    text = blob('src/krk/half.rs').decode()
    text = replace_once(text, 'quick: quick_orientation(king, rook, black).map(|o| (o, 0)),', 'quick: None,')
    if variant == 'local-guards':
        text = replace_once(text,
            '.filter(|&(_, next_rook)| rook_safe(next_rook, black, king))',
            '.filter(|&(_, next_rook)| rook_safe(next_rook, black, king)\n'
            '            && !phase_one_stalemate(king, next_rook, black))')
        text = replace_once(text,
            'empty_edge(next_rook, king, black) && !adjacent(next_rook, black)',
            'empty_edge(next_rook, king, black) && !adjacent(next_rook, black)\n'
            '                    && !phase_one_stalemate(king, next_rook, black)')
        text += '''
// Experimental local exclusions in B1 and B2 only, before minimum/availability.
fn phase_one_stalemate(king: u8, rook: u8, black: u8) -> bool {
    let mut replies = Vec::new();
    crate::core::black_moves(king, rook, black, &mut replies);
    replies.is_empty() && !crate::core::rook_hits(rook, black, king)
}
'''
    elif variant == 'b0-edge':
        text = replace_once(text, '    ZB1,\n    B1,', '    ZB1,\n    B0,\n    B1,')
        text = replace_once(text, '            Self::B1 =>',
            '            Self::B0 => "B0 Reach the opposite empty edge line",\n            Self::B1 =>')
        text = replace_once(text, 'enum Phase {\n    Build,\n    Reduce,',
            'enum Phase {\n    Build,\n    BuildAfterB0,\n    Reduce,')
        text = replace_once(text, '''        if self.phase == Phase::Build {
            return prepare(king, rook, black);
        }''', '''        if self.phase == Phase::Build
            && let Some(orientation) = quick_orientation(king, rook, black)
        {
            let rank = rank_of(corner_frame(orientation, rook));
            let movement = (king, from_corner_frame(orientation, square_at(7, rank)));
            return actions(
                legal_moves(king, rook, black).into_iter().filter(|&m| m == movement),
                Rule::B0,
                None,
            );
        }
        if matches!(self.phase, Phase::Build | Phase::BuildAfterB0) {
            return prepare(king, rook, black);
        }''')
        text = replace_once(text, '            Rule::B2 | Rule::B3 | Rule::B4 => Phase::Build,',
            '            Rule::B0 => Phase::BuildAfterB0,\n            Rule::B2 | Rule::B3 | Rule::B4 => Phase::Build,')
    else:
        assert variant == 'no-zero'
    return text.encode()


def digest(half):
    value = 0xcbf29ce484222325
    for name in mt.SOURCE_FILES:
        for byte in half if name == 'src/krk/half.rs' else blob(name):
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    return f'{value:016x}'


def prepare():
    WORK.mkdir(parents=True, exist_ok=True)
    archive = subprocess.check_output(['git', 'archive', '--format=zip', BASE, 'src', 'Cargo.toml', 'Cargo.lock'], cwd=ROOT)
    results = {}
    for variant in VARIANTS:
        folder = WORK / variant
        assert not folder.exists(), 'Refusing to overwrite an experiment tree'
        folder.mkdir()
        with zipfile.ZipFile(io.BytesIO(archive)) as stream:
            assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in stream.namelist())
            stream.extractall(folder)
        half = variant_source(variant)
        (folder / 'src/krk/half.rs').write_bytes(half)
        patch = ''.join(difflib.unified_diff(blob('src/krk/half.rs').decode().splitlines(True),
            half.decode().splitlines(True), fromfile='a/src/krk/half.rs', tofile='b/src/krk/half.rs'))
        (WORK / (variant + '.patch')).write_bytes(patch.encode())
        results[variant] = {'runtime_source_identity': digest(half), 'source_dir': str(folder)}
    (WORK / 'prepared.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps(results, indent=2), flush=True)


def inspect(path, variant, method):
    positions, values, children, roots, labels, memories = [], [], [], [], [], []
    failures, terminal, examples, b0_examples = Counter(), Counter(), {}, []
    b0_edges, b0_children = [], set()
    with path.open() as stream:
        for line in stream:
            row = line.rstrip('\n').split('\t')
            if row[0] == 'node':
                assert int(row[1]) == len(positions)
                positions.append(row[5])
                values.append(None if row[4] == '-' else int(row[4]))
                children.append(set())
                labels.append(set())
                memories.append(row[6])
                if row[2] == '1':
                    roots.append(int(row[1]))
            elif row[0] == 'edge':
                parent, white, black = int(row[1]), row[3], row[4]
                label = row[6].split()[0]
                labels[parent].add(label)
                if row[5] != '-':
                    child = int(row[5])
                    children[parent].add(child)
                else:
                    child = None
                if black == '-':
                    import chess
                    board = chess.Board(positions[parent])
                    board.push_uci(white)
                    kind = 'mate' if board.is_checkmate() else 'stalemate'
                    terminal[label + ':' + kind] += 1
                    if kind != 'mate':
                        failures[label + ':' + kind] += 1
                        examples.setdefault(label + ':' + kind, {'fen': positions[parent], 'white': white, 'memory': memories[parent]})
                if label == 'B0':
                    assert child is not None
                    b0_edges.append((parent, white, black, child))
                    b0_children.add(child)
    counts = Counter()
    for group in labels:
        counts.update(group)
    result = {'nodes': len(positions), 'roots': len(roots), 'selected_rule_states': dict(counts),
              'terminal_choices': dict(terminal), 'local_failure_edges': dict(failures), 'failure_examples': examples}
    if all(value is not None for value in values):
        max_b0 = [0] * len(values)
        for node in sorted(range(len(values)), key=values.__getitem__):
            max_b0[node] = int('B0' in labels[node]) + max((max_b0[c] for c in children[node]), default=0)
        result['maximum_b0_uses_on_one_path'] = max(max_b0[r] for r in roots)
        result['mean_per_start_longest_white_moves'] = sum(values[r] for r in roots) / len(roots)
        result['sum_per_start_longest_white_moves'] = sum(values[r] for r in roots)
        live_checks.GRAPHS = path.parent
        # board_history uses the filename stem as its method identifier only for I/O.
        passed, history = live_checks.board_history(path.stem)
        assert passed
        result['board_history'] = history
    else:
        result['all_start_maximum_and_mean'] = 'undefined: some starts fail'
    if variant == 'b0-edge':
        import chess
        for parent, white, black, child in b0_edges:
            assert labels[child] == {'B1'}, (positions[parent], white, black, labels[child])
            assert 'BuildAfterB0' in memories[child]
            board = chess.Board(positions[parent])
            rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
            k, b = board.king(chess.WHITE), board.king(chess.BLACK)
            m = chess.Move.from_uci(white)
            assert m.from_square == rook
            same_rank = chess.square_rank(k) == chess.square_rank(b)
            if same_rank:
                assert chess.square_file(m.to_square) == chess.square_file(rook)
                assert chess.square_rank(m.to_square) == (7 if chess.square_rank(b) == 0 else 0)
            else:
                assert chess.square_rank(m.to_square) == chess.square_rank(rook)
                assert chess.square_file(m.to_square) == (7 if chess.square_file(b) == 0 else 0)
            board.push(m)
            assert len(list(board.legal_moves)) == 1
            if len(b0_examples) < 1:
                b0_examples.append({'fen': positions[parent], 'white': white, 'black': black})
        assert b0_edges and result['maximum_b0_uses_on_one_path'] == 1
        result['b0_black_reply_edges_checked'] = len(b0_edges)
        result['b0_next_turn_always_b1'] = True
        result['b0_examples'] = b0_examples
    return result


def measure():
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    checker = Path(__file__).read_bytes().replace(b'\r\n', b'\n')
    assert checker == subprocess.check_output(['git', 'show', commit + ':' + SELF], cwd=ROOT).replace(b'\r\n', b'\n')
    result = {'base_commit': BASE, 'checker_commit': commit, 'checker_sha256_lf': hashlib.sha256(checker).hexdigest(),
              'scope': 'Isolated experiments only; no adopted playing rule or production controller changed', 'variants': {}}
    original_root = mt.ROOT
    for variant in VARIANTS:
        folder = WORK / variant
        expected = digest(variant_source(variant))
        for name in mt.SOURCE_FILES:
            assert (folder / name).read_bytes().replace(b'\r\n', b'\n') == (variant_source(variant) if name == 'src/krk/half.rs' else blob(name)), name
        # Independently apply the retained patch and verify the measured identity.
        with tempfile.TemporaryDirectory(prefix='krk-startup-reconstruct-') as temporary:
            restored = Path(temporary)
            (restored / 'src/krk').mkdir(parents=True)
            (restored / 'src/krk/half.rs').write_bytes(blob('src/krk/half.rs'))
            subprocess.run(['git', 'apply', str(WORK / (variant + '.patch'))], cwd=restored, check=True)
            assert (restored / 'src/krk/half.rs').read_bytes() == variant_source(variant)
            assert digest((restored / 'src/krk/half.rs').read_bytes()) == expected
        binary = ROOT / 'target/wsl-tests/krk-phase-one-options' / variant / 'release/krk_daniel'
        assert subprocess.check_output([str(binary), 'build-id'], text=True).strip() == expected
        row = {'runtime_source_identity': expected, 'reconstruction_verified': True,
               'patch_sha256_lf': hashlib.sha256((WORK / (variant + '.patch')).read_bytes()).hexdigest(),
               'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(), 'methods': {}}
        for method in ('half',) if variant == 'no-zero' else ('half', 'half-optimized'):
            graph = folder / (method + '.tsv')
            with graph.open('wb') as stream:
                subprocess.run([str(binary), '--' + method, 'graph'], stdout=stream, check=True)
            mt.ROOT = folder
            with graph.open() as stream:
                total, mates, maximum = method_graph.verify(stream, method)
            mt.ROOT = original_root
            observed = inspect(graph, variant, method)
            observed.update(legal_starts=total, universally_mating_starts=mates,
                            maximum_successful_cohort_white_moves=maximum,
                            graph_sha256=hashlib.sha256(graph.read_bytes()).hexdigest())
            if variant != 'no-zero':
                assert total == mates == 175168
                observed['maximum_white_moves'] = maximum
            row['methods'][method] = observed
            result['variants'][variant] = row
            (WORK / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
            print(variant, method, ':', mates, '/', total, 'mate;', maximum, 'maximum over successful starts', flush=True)
            gc.collect()
    assert checker == Path(__file__).read_bytes().replace(b'\r\n', b'\n')
    print('All isolated experiments recorded.', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    prepare() if args.prepare else measure()


if __name__ == '__main__':
    main()
