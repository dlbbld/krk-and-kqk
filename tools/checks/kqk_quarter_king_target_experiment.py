"""Isolated KRK-style king-target manoeuvre in KQK quarter-board.

Pinned to the retained base below. Production instructions and source are never
edited. Prepare each source tree, build it separately, then measure. The patch
is retained permanently; measurement reconstructs it again and compares every
runtime file with the measured tree before writing a receipt.
"""
import argparse
from collections import Counter, defaultdict, deque
import difflib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import chess

ROOT = Path(__file__).resolve().parents[2]
BASE = 'ddcd7f85b92efd5b7b0421c85d3352c9c9f3f10b'
EVIDENCE = ROOT / 'decisions/evidence/kqk-quarter-king-target-2026-10-31'
WORK = ROOT / 'target/kqk-quarter-king-target-2026-10-31'
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'tools/checks')]
from acyclic_board_history import controls, repetition_groups


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def patched_source(variant):
    before = git('show', BASE + ':src/kqk/quarter.rs').decode().replace('\r\n', '\n')
    if variant == 'baseline':
        return before, before
    after = before

    def change(old, new):
        nonlocal after
        assert after.count(old) == 1, old
        after = after.replace(old, new)

    change('    M2,\n}', '    M2,\n    KingTarget,\n    QueenRestore,\n}')
    change('pub const RULES: [Rule; 15]', 'pub const RULES: [Rule; 17]')
    change('    Rule::M2,\n];', '    Rule::M2,\n    Rule::KingTarget,\n    Rule::QueenRestore,\n];')
    change('            Self::M2 => "5.2 Mate",',
           '            Self::M2 => "5.2 Mate",\n'
           '            Self::KingTarget => "3.K Step onto a queen shrink target (experiment)",\n'
           '            Self::QueenRestore => "3.Q Restore the quarter cage (experiment)",')
    change('    /// Play has ended in mate.\n    Done,',
           '    /// EXPERIMENT: the king stepped onto a shrink target; restore next.\n'
           '    RestoreQuarter,\n    /// Play has ended in mate.\n    Done,')
    change('            Next::Done => return Vec::new(),', '''            Next::RestoreQuarter => {
                let mut legal = Vec::new();
                white_moves(king, queen, black, &mut legal);
                return legal.into_iter().filter(|&(k, q)| {
                    k == king && q != queen && adjacent(king, q)
                        && cage(k, q, black) && same_side(queen, q, black)
                        RESTORATION_AXIS
                }).map(|movement| {
                    let (files, ranks) = dimensions(movement.1, black);
                    // As in KRK, determine the continuation after the restoring
                    // piece move, and follow it after Black replies.
                    let next = if files == 1 || ranks == 1 {
                        Next::Proceed(4)
                    } else {
                        Next::R1
                    };
                    Action { movement, rule: Rule::QueenRestore, next }
                }).collect();
            }
            Next::Done => return Vec::new(),'''.replace('                        RESTORATION_AXIS',
                '                        && (file_of(q) == file_of(queen) || rank_of(q) == rank_of(queen))'
                if variant.startswith('orthogonal') else ''))
    change('        Rule::M2 => Next::Done,',
           '        Rule::M2 => Next::Done,\n'
           '        Rule::KingTarget => Next::RestoreQuarter,\n'
           '        Rule::QueenRestore => unreachable!("restoration owns its continuation"),')
    change('    let c = Cage::new(queen, black).unwrap();\n    let distances = target_distances(queen, black);',
           '''    // EXPERIMENT: after both existing queen rules fail, try the
    // KRK-style king arrival before the existing king approach/support rules.
    let targets = shrink_targets(queen, black);
    let arrivals: Vec<_> = legal.iter().copied()
        .filter(|&(k, q)| q == queen && targets.contains(&k)).collect();
    if !arrivals.is_empty() {
        return (Rule::KingTarget, arrivals);
    }
    let c = Cage::new(queen, black).unwrap();
    let distances = target_distances(queen, black);''')
    if variant.endswith('-exclusion'):
        change('q == queen && targets.contains(&k)',
               'q == queen && targets.contains(&k) && !king_step_corner_trap(queen, black)')
        change('/// R2--R4 within the merged phase. The caller retries R1 after Black replies.',
               '''// SEPARATE PROPOSED CORRECTION, NOT ADOPTED: use the existing
// support rule when the king arrival would close this edge-corner trap.
fn king_step_corner_trap(queen: u8, black: u8) -> bool {
    [0, 7, 56, 63].into_iter().any(|corner| {
        (rank_of(queen) == rank_of(corner)
            && (file_of(queen) - file_of(corner)).abs() == 2
            && file_of(black) == file_of(corner)
            && (rank_of(black) - rank_of(corner)).abs() == 1)
        || (file_of(queen) == file_of(corner)
            && (rank_of(queen) - rank_of(corner)).abs() == 2
            && rank_of(black) == rank_of(corner)
            && (file_of(black) - file_of(corner)).abs() == 1)
    })
}

/// R2--R4 within the merged phase. The caller retries R1 after Black replies.''')
    if variant.endswith('-edge-opposition'):
        change('q == queen && targets.contains(&k)',
               'q == queen && targets.contains(&k) && !edge_opposition(k, black)')
        change('/// R2--R4 within the merged phase. The caller retries R1 after Black replies.',
               '''// Daniel's replacement proposal: do not step onto a target
// into king opposition when Black is on an edge. Keep the existing support
// instruction if no eligible target step remains. No corner-shape exclusion.
fn edge_opposition(king: u8, black: u8) -> bool {
    let edge = [0, 7].contains(&file_of(black)) || [0, 7].contains(&rank_of(black));
    edge && ((file_of(king) == file_of(black)
        && (rank_of(king) - rank_of(black)).abs() == 2)
        || (rank_of(king) == rank_of(black)
            && (file_of(king) - file_of(black)).abs() == 2))
}

/// R2--R4 within the merged phase. The caller retries R1 after Black replies.''')
    return before, after


def reconstruct(destination, variant, *, prepare=False):
    assert not destination.exists(), 'Choose a fresh reconstruction directory'
    destination.mkdir(parents=True)
    data = git('archive', '--format=zip', BASE, 'src', 'Cargo.toml', 'Cargo.lock',
               'tools/method_tools.py', 'tools/method_graph.py')
    with zipfile.ZipFile(io.BytesIO(data)) as stream:
        stream.extractall(destination)
    if variant != 'baseline':
        patch = EVIDENCE / (variant + '.patch')
        if prepare:
            before, after = patched_source(variant)
            delta = ''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                         fromfile='a/src/kqk/quarter.rs', tofile='b/src/kqk/quarter.rs'))
            EVIDENCE.mkdir(parents=True, exist_ok=True)
            if patch.exists():
                assert patch.read_text(encoding='utf-8') == delta, 'retained patch differs'
            else:
                patch.write_text(delta, encoding='utf-8', newline='\n')
        subprocess.run(['git', 'apply', '--directory=' + destination.relative_to(ROOT).as_posix(), '-'],
                       input=patch.read_bytes().replace(b'\r\n', b'\n'), cwd=ROOT, check=True)


def pieces(board):
    return board.king(True), next(iter(board.pieces(chess.QUEEN, True))), board.king(False)


def valid_cage(k, q, b):
    qx, qy, bx, by = q % 8, q // 8, b % 8, b // 8
    if qx == bx or qy == by:
        return False
    corner = (0 if bx < qx else 7, 0 if by < qy else 7)
    inside = min(qx, corner[0]) <= k % 8 <= max(qx, corner[0]) and min(qy, corner[1]) <= k // 8 <= max(qy, corner[1])
    area = (abs(qx - corner[0]) + 1) * (abs(qy - corner[1]) + 1)
    return not inside and area != 6


def arrivals(board, variant=None):
    k, q, b = pieces(board)
    targets = []
    if (q % 8 if b % 8 < q % 8 else 7 - q % 8) > 1:
        targets.append(q + (1 if b % 8 > q % 8 else -1))
    if (q // 8 if b // 8 < q // 8 else 7 - q // 8) > 1:
        targets.append(q + (8 if b // 8 > q // 8 else -8))
    return {m.uci() for m in board.legal_moves if m.from_square == k and m.to_square in targets
            and not (variant and variant.endswith('-edge-opposition') and edge_opposition(m.to_square, b))}


def edge_opposition(k, b):
    return (b % 8 in (0, 7) or b // 8 in (0, 7)) and (
        k % 8 == b % 8 and abs(k // 8-b // 8) == 2
        or k // 8 == b // 8 and abs(k % 8-b % 8) == 2)


def corner_trap(board):
    _, q, b = pieces(board)
    for c in (chess.A1, chess.H1, chess.A8, chess.H8):
        qx, qy, bx, by, cx, cy = q % 8, q // 8, b % 8, b // 8, c % 8, c // 8
        if (qy == cy and abs(qx-cx) == 2 and bx == cx and abs(by-cy) == 1
                or qx == cx and abs(qy-cy) == 2 and by == cy and abs(bx-cx) == 1):
            return True
    return False


def restorations(board, variant):
    k, q, b = pieces(board)
    result = set()
    for move in board.legal_moves:
        t = move.to_square
        if move.from_square != q or chess.square_distance(k, t) != 1 or not valid_cage(k, t, b):
            continue
        if (q % 8 - b % 8) * (t % 8 - b % 8) <= 0 or (q // 8 - b // 8) * (t // 8 - b // 8) <= 0:
            continue
        if variant.startswith('orthogonal') and q % 8 != t % 8 and q // 8 != t // 8:
            continue
        result.add(move.uci())
    return result


def analyze(path, variant):
    nodes, edges, roots = [], [], {}
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            f = line.rstrip('\n').split('\t')
            if f[0] == 'node':
                assert int(f[1]) == len(nodes)
                nodes.append((f[5], f[6], None if f[4] == '-' else int(f[4]), f[3] == '1'))
                edges.append([])
                if f[2] == '1': roots[f[5]] = int(f[1])
            elif f[0] == 'edge':
                edges[int(f[1])].append((f[3], f[4], None if f[5] == '-' else int(f[5]), f[6]))
    counts = Counter()
    children = [set() for _ in nodes]
    wg, bg = defaultdict(dict), defaultdict(dict)
    first_bad = None
    early_mates = []
    example = None
    for i, (fen, memory, length, failed) in enumerate(nodes):
        board = chess.Board(fen)
        k, q, b = pieces(board)
        wg[k, q, b][i] = children[i]
        choices = {(white, label) for white, _, _, label in edges[i]}
        labels = {label.split()[0] for _, label in choices}
        if failed and first_bad is None: first_bad = i
        if '3.K' in labels:
            actual = {white for white, label in choices if label.startswith('3.K ')}
            assert actual == arrivals(board, variant), (fen, actual, arrivals(board, variant))
            counts['king_arrival_states'] += 1
            counts['king_arrival_choices'] += len(actual)
            if example is None: example = i
        elif labels & {'3.3', '3.4'} and variant != 'baseline':
            if variant.endswith('-exclusion') and corner_trap(board):
                counts['corner_exclusion_source_states'] += 1
            elif variant.endswith('-edge-opposition'):
                assert not arrivals(board, variant), (fen, 'missed eligible king arrival')
                rejected = arrivals(board) - arrivals(board, variant)
                counts['edge_opposition_rejected_king_steps'] += len(rejected)
                counts['edge_opposition_rejected_source_states'] += bool(rejected)
            else:
                assert not arrivals(board), (fen, 'missed king arrival')
        if 'RestoreQuarter' in memory:
            actual = {white for white, _ in choices}
            expected = restorations(board, variant)
            assert actual == expected, (fen, actual, expected)
            assert labels <= {'3.Q'}, (fen, labels)
            counts['pending_restoration_states'] += 1
            counts['restoration_choices'] += len(expected)
            counts['restoration_states_with_' + str(len(expected)) + '_choices'] += 1
        for white, reply, child, label in edges[i]:
            after = board.copy(stack=False)
            after.push_uci(white)
            nk, nq, _ = pieces(after)
            occurrences = bg[nk, nq, b].setdefault(i, set())
            if child is not None:
                children[i].add(child)
                occurrences.add(child)
                if label.startswith('3.K '):
                    assert 'RestoreQuarter' in nodes[child][1], (fen, 'lost compulsory queen step')
                elif label.startswith('3.Q '):
                    width = nq % 8 if b % 8 < nq % 8 else 7 - nq % 8
                    height = nq // 8 if b // 8 < nq // 8 else 7 - nq // 8
                    next_text = 'Proceed(4)' if 1 in (width, height) else 'next: R1'
                    assert next_text in nodes[child][1], (fen, next_text, nodes[child][1])
            if reply == '-' and label.startswith(('3.K ', '3.Q ')):
                terminal = 'checkmate' if after.is_checkmate() else 'stalemate'
                counts['new_rule_terminal_' + terminal] += 1
                if terminal == 'checkmate': early_mates.append(dict(fen=fen, move=white, rule=label))
    lengths = [nodes[i][2] for i in roots.values() if nodes[i][2] is not None]
    history = None
    if all(n[2] is not None for n in nodes):
        order = sorted(range(len(nodes)), key=lambda i: -nodes[i][2])
        history = dict(controls=controls(), white=repetition_groups(children, wg, order),
                       black=repetition_groups(children, bg, order))
    summary = dict(starts=len(roots), universally_mating_starts=len(lengths),
                   failing_starts=len(roots)-len(lengths), states=len(nodes),
                   local_failing_states=sum(n[3] for n in nodes),
                   maximum_over_mating_starts_only=max(lengths, default=None),
                   mean_over_mating_starts_only=sum(lengths)/len(lengths) if lengths else None,
                   counts=dict(counts), history=history,
                   premature_mate_instruction_mismatches=early_mates,
                   first_local_failure=None if first_bad is None else
                       dict(fen=nodes[first_bad][0], memory=nodes[first_bad][1],
                            choices=edges[first_bad]),
                   first_king_arrival=None if example is None else
                       dict(fen=nodes[example][0], memory=nodes[example][1], choices=edges[example]))
    return {fen: nodes[i][2] for fen, i in roots.items()}, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--variant', choices=['baseline', 'orthogonal', 'queen',
                                             'orthogonal-exclusion', 'orthogonal-edge-opposition'], required=True)
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--reuse', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    work = WORK / args.variant
    source = work / 'source'
    if args.prepare:
        reconstruct(source, args.variant, prepare=True)
        print(source)
        return
    # Use the retained base's verifier, with its source root set to the exact
    # reconstructed tree. No project controller participates in Python replay.
    sys.path.insert(0, str(source / 'tools'))
    import method_tools as mt
    import method_graph as mg
    assert mt.ROOT == source
    identity = mt.source_digest()
    binary = work / 'build/release/kqk_daniel'
    assert subprocess.check_output([binary, 'build-id'], text=True).strip() == identity
    with tempfile.TemporaryDirectory(prefix='reconstruction-', dir=WORK) as temporary:
        other = Path(temporary) / 'source'
        reconstruct(other, args.variant)
        for name in mt.SOURCE_FILES:
            assert (source/name).read_bytes().replace(b'\r\n', b'\n') == (other/name).read_bytes().replace(b'\r\n', b'\n'), name
            assert (ROOT/name).read_bytes().replace(b'\r\n', b'\n') == git('show', BASE+':'+name).replace(b'\r\n', b'\n'), ('production changed', name)
    graph = work / 'graph.tsv'
    if not args.reuse:
        with graph.open('w', encoding='utf-8') as stream:
            subprocess.run([binary, '--quarter', 'graph'], stdout=stream, check=True)
    print(args.variant + ': independent complete graph replay started', flush=True)
    with graph.open(encoding='utf-8') as stream:
        replay = mg.verify(stream, 'queen-quarter')
    print(args.variant + ': independently replayed ' + str(replay), flush=True)
    roots, summary = analyze(graph, args.variant)
    assert replay == (summary['starts'], summary['universally_mating_starts'], summary['maximum_over_mating_starts_only'])
    receipt = dict(base_commit=BASE, variant=args.variant, adopted=False,
                   runtime_source=identity, reconstructed_runtime_source=identity,
                   checker_sha256_lf=sha(Path(__file__).read_bytes().replace(b'\r\n', b'\n')),
                   binary_sha256=sha(binary.read_bytes()), graph_sha256_lf=sha(graph.read_bytes()),
                   execution='Ubuntu/WSL', independent_replay=replay, summary=summary)
    if args.variant != 'baseline':
        patch = EVIDENCE / (args.variant + '.patch')
        receipt['patch_sha256_lf'] = sha(patch.read_bytes().replace(b'\r\n', b'\n'))
        baseline_path = WORK / 'baseline/roots.json'
        baseline = json.loads(baseline_path.read_text(encoding='utf-8'))
        assert set(baseline) == set(roots)
        counts = Counter('failing' if value is None else 'shorter' if value < baseline[fen]
                         else 'same' if value == baseline[fen] else 'longer' for fen, value in roots.items())
        receipt['versus_baseline_per_start_longest'] = dict(counts)
    (work/'roots.json').write_text(json.dumps(roots) + '\n', encoding='utf-8')
    output = args.output or work/'results.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(receipt, indent=2), flush=True)


if __name__ == '__main__':
    main()
