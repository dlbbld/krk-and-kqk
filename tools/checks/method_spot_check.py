"""Stage two: bounded production paths, document-model pairing and local safety.

No graph/audit/game CLI command or exhaustive domain loop is used. The probe
links the production library but calls only Play. Existing document models
are reused as code-aware alignment checks, never as a new independent review.
Run under Ubuntu/WSL; compile method_spot_probe.rs against the current library.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'tools/checks')]
from method_tools import SOURCE_FILES, source_digest
from rule_labels import MAPS, number
from example_games_check import method_of
import kqk_knight_document_model as follow
import kqk_knight_push_document_model as push
import kqk_quarter_document_model as quarter
import krk_quarter_instruction_model as rook
from krk_instruction_chess import uci as rook_uci

METHODS = tuple(MAPS) + ('krk-half-optimized',)
SEED = 20261031
TARGETS = ('a1 b1 d2', 'd1 c1 a2', 'b1 b2 c4', 'a1 c2 b4',
           'h4 h5 f8', 'h6 g5 d7', 'g6 f5 c7', 'f6 e5 b7',
           'a1 g8 h6', 'a1 b2 d1', 'd3 c2 e1', 'b2 a1 d8',
           'a3 b8 a1', 'd3 e5 h8', 'c1 c2 a1', 'a1 h1 a4',
           'e6 e2 f8', 'a1 h3 c2', 'c4 g4 a4', 'c4 h4 a3',
           'b1 a1 d2', 'b1 d7 c3', 'c6 f7 d8', 'c4 d1 a6', 'b6 f7 d8')
REGRESSION_TARGETS = ('half_instructions', 'quarter_instructions', 'quarter_quick',
                      'kqk_instructions', 'kqk_half_instructions', 'kqk_quarter_reduction',
                      'kqk_quarter_phases', 'kqk_knight_push_instructions')
DOMAIN_TESTS = (
    'every_king_approach_follows_the_three_written_cases_and_stays_outside',
    'every_connection_preparation_and_reply_allows_the_next_connection',
    'r2_corner_can_be_recovered_from_rook_and_black_after_every_reply',
    'geometric_validity_and_local_c1_a1_safety_are_distinct',
    'guarded_knight_corner_starts_build_a_cage_in_phase_one_where_c1_can_mate',
    'split_inversion_keeps_every_former_candidate_on_both_edge_axes',
    'removed_evade_rules_have_no_condition_in_legal_white_to_move_positions',
    'every_r2_move_preserves_the_geometric_cage_without_a_cage_filter',
    'every_legal_start_supplies_a_move',
)


def board(method, pos):
    k, p, b = pos
    out = chess.Board(None)
    out.set_piece_at(k, chess.Piece(chess.KING, chess.WHITE))
    out.set_piece_at(p, chess.Piece(chess.QUEEN if method.startswith('kqk') else chess.ROOK, chess.WHITE))
    out.set_piece_at(b, chess.Piece(chess.KING, chess.BLACK))
    return out


def transform(s, frame):
    f, r = s % 8, s // 8
    if frame & 1: f, r = r, f
    if frame & 2: f = 7-f
    if frame & 4: r = 7-r
    return f+8*r


def movement(pos, nk, np):
    k, p, _ = pos
    return chess.Move(k, nk) if k != nk else chess.Move(p, np)


def initial_memory(method):
    return ('proceed', 1) if method == 'kqk-quarter' else (('start',) if method == 'krk-quarter' else 'start')


def model_choices(method, pos, memory):
    """Map (public rule, UCI) to the independent model's post-White memory."""
    k, q, b = pos
    if method == 'kqk-knight-follow':
        label, moves, continuation = follow.decide(memory, k, q, b)
        return {(number(method, label), u): follow.after_white(continuation, *(after(pos, u))) for u in moves}
    if method == 'kqk-knight-push':
        return {(number(method, label), u): push.after_white(cont, *(after(pos, u)))
                for label, u, cont in push.decide(memory, k, q, b)}
    if method == 'kqk-quarter':
        gaps = []
        label, moves, cont = quarter.rules_for(memory, k, q, b, gaps)
        assert not gaps, (pos, memory, gaps)
        out = {}
        for nk, nq in moves:
            next_memory = cont
            if cont == ('after-restore',):
                blk = quarter.block(nq, b)
                next_memory = ('proceed', 4) if blk and quarter.one_line(blk) else ('R',)
            out[number(method, label), movement(pos, nk, nq).uci()] = next_memory
        return out
    if method == 'krk-quarter':
        p = tuple((s % 8, s // 8) for s in pos)
        before = rook.GAPS.copy()
        rows = rook.candidates(p, memory)
        assert rook.GAPS == before, (pos, memory, rook.GAPS-before)
        return {(number(method, label), rook_uci(m)): cont for m, label, cont in rows}
    return None  # The half-board methods use bounded instruction regressions instead.


def after(pos, uci):
    k, q, b = pos
    m = chess.Move.from_uci(uci)
    return (m.to_square, q, b) if m.from_square == k else (k, m.to_square, b)


def agreement(actual, expected):
    assert {(a['rule'], a['uci']) for a in actual} == set(expected), (actual, expected)


class Probe:
    def __init__(self, path):
        self.process = subprocess.Popen([str(path)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        text=True, bufsize=1)
        assert self.process.stdout.readline().strip() == 'source\t'+source_digest(), 'stale probe'

    def query(self, method, root, history):
        self.process.stdin.write(method+'\t'+','.join(map(str, root))+'\t'+','.join(history)+'\n')
        self.process.stdin.flush()
        line = self.process.stdout.readline().rstrip('\n')
        assert line, 'probe failed during '+repr((method, root, history))
        count, rows = line.split('\t', 1)
        out = []
        for row in rows.split(';') if rows else []:
            label, k, p, memory = row.split(':', 3)
            out.append(dict(rule=label, k=int(k), p=int(p), memory=memory))
        assert len(out) == int(count)
        return out

    def close(self):
        self.process.stdin.close()
        assert self.process.wait(timeout=10) == 0


def inspect(probe, method, root, history, pos, memory, stats):
    rows = probe.query(method, root, history)
    assert rows, ('no permitted move', method, pos, memory, history)
    expected = model_choices(method, pos, memory)
    bd = board(method, pos)
    assert bd.is_valid(), (method, bd.fen())
    for row in rows:
        m = movement(pos, row['k'], row['p'])
        row['uci'] = m.uci()
        assert m in bd.legal_moves, ('illegal White move', method, bd.fen(), row)
        child = bd.copy()
        child.push(m)
        assert not child.is_stalemate(), ('stalemate', method, bd.fen(), row)
        replies = list(child.legal_moves)
        assert not any(child.is_capture(reply) for reply in replies), ('piece capture', method, bd.fen(), row)
        assert replies or child.is_checkmate(), ('non-mating terminal', child.fen())
        row['replies'] = [m.to_square for m in replies]
        stats['local_choices_checked'] += 1
        stats['legal_black_replies_checked'] += len(replies)
        stats['rule_hits'][row['rule']] += 1
    if expected is not None:
        agreement(rows, expected)
        stats['document_model_positions'] += 1
    stats['positions_checked'] += 1
    return rows, expected


def walk(probe, method, root, rng, stats, pgn=None):
    pos, history, memory = root, [], initial_memory(method)
    seen = Counter()
    game_nodes = list(pgn.mainline()) if pgn else None
    for turn in range(80):
        seen[pos, chess.WHITE] += 1
        assert seen[pos, chess.WHITE] < 3, ('third board occurrence', method, root, history)
        rows, expected = inspect(probe, method, root, history, pos, memory, stats)
        # Explicitly inspect every immediate reply to a king-target step. This
        # verifies the second step even though the ordinary cage entry is lost.
        required = '3.2' if method == 'krk-quarter' else ('3.3' if method == 'kqk-quarter' else None)
        for i, row in enumerate(rows):
            if row['rule'] == required:
                for b in row['replies']:
                    next_memory = expected[row['rule'], row['uci']]
                    continuation, _ = inspect(probe, method, root, history+[f'{i}/{b}'],
                                              (row['k'], row['p'], b), next_memory, stats)
                    assert {a['rule'] for a in continuation} == {required+'(2)'}, continuation
                    stats['compulsory_reply_branches'] += 1
        if pgn:
            white = game_nodes[2*turn]
            choices = [i for i, a in enumerate(rows) if a['uci'] == white.move.uci()]
            tags = re.findall(r'\[%rule ([\w.()]+)\]', white.comment)
            if tags: choices = [i for i in choices if rows[i]['rule'] == tags[0]]
            assert choices, ('example move/label rejected', pgn.headers, turn, white.comment)
            # Distinct next memories for an identical move need an explicit
            # selection rather than silently picking an axis for the player.
            assert len({rows[i]['memory'] for i in choices}) == 1, ('ambiguous PGN continuation', choices)
            index = choices[0]
        else:
            index = rng.randrange(len(rows))
        row = rows[index]
        if not row['replies']:
            if pgn: assert 2*turn+1 == len(game_nodes), 'moves after mate'
            stats['paths_mated'] += 1
            stats['longest_sampled_white_moves'] = max(stats['longest_sampled_white_moves'], turn+1)
            return
        assert 2*turn+1 < 100, ('fifty-move draw claim after White move', method, root, history)
        if pgn:
            assert 2*turn+1 < len(game_nodes), 'example ends before mate'
            b = game_nodes[2*turn+1].move.to_square
            assert b in row['replies']
            assert game_nodes[2*turn+1].move == chess.Move(pos[2], b)
        else:
            b = rng.choice(row['replies'])
        assert 2*turn+2 < 100, ('fifty-move draw claim after Black move', method, root, history)
        black_pos = row['k'], row['p'], pos[2]
        seen[black_pos, chess.BLACK] += 1
        assert seen[black_pos, chess.BLACK] < 3, ('third Black-turn board occurrence', method, root, history)
        if expected is not None: memory = expected[row['rule'], row['uci']]
        history.append(f'{index}/{b}')
        pos = row['k'], row['p'], b
    raise AssertionError(('80-White-move sample cap reached', method, root, history))


def frame_label(method, label, frame):
    if frame & 1:
        label = label.translate(str.maketrans('RF', 'FR'))
        if method == 'kqk-knight-follow': label = {'3.2': '3.3', '3.3': '3.2'}.get(label, label)
    return label


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--probe', type=Path, required=True)
    ap.add_argument('--regressions', action='store_true', help='also run eight bounded Rust regression targets')
    ap.add_argument('--output', type=Path, default=ROOT/'target/stage-two-spot.json')
    args = ap.parse_args()
    quarter.TABLE = quarter.finish_table((ROOT/'docs/methods/kqk-quarter-board-method.md').read_text(encoding='utf-8'))
    probe = Probe(args.probe.resolve())
    result = dict(stage=2, kind='bounded code-aware preparation', seed=SEED,
                  source_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  runtime_source=source_digest(), full_graphs_generated=0,
                  independent_ai_reviews_started=0, max_white_moves_per_path=80, methods={})
    try:
        if args.regressions:
            command = ['cargo', 'test', '--release', '--target-dir', 'target/wsl-tests']
            for name in REGRESSION_TARGETS: command += ['--test', name]
            command += ['--']
            for name in DOMAIN_TESTS: command += ['--skip', name]
            run = subprocess.run(command, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            log = args.output.with_suffix('.rust.log')
            log.parent.mkdir(parents=True, exist_ok=True)
            log.write_text(run.stdout, encoding='utf-8')
            summaries = re.findall(r'test result: ok\. (\d+) passed; 0 failed;.*? (\d+) filtered out;', run.stdout)
            assert run.returncode == 0 and len(summaries) == len(REGRESSION_TARGETS), run.stdout
            result['rust_regressions'] = dict(command=command, passed=sum(int(p) for p, _ in summaries),
                                              filtered_out=sum(int(n) for _, n in summaries), log_sha256_lf=digest(log))
            print('Rust bounded regressions:', result['rust_regressions']['passed'], 'passed', flush=True)
        for method in METHODS:
            stats = dict(positions_checked=0, local_choices_checked=0, legal_black_replies_checked=0,
                         document_model_positions=0, compulsory_reply_branches=0, rule_hits=Counter(),
                         paths_mated=0, longest_sampled_white_moves=0, root_symmetry_comparisons=0, examples_replayed=0)
            rng = random.Random(SEED)
            roots = [tuple(map(chess.parse_square, text.split())) for text in TARGETS]
            # Include each final-table row for all queen methods, with our king
            # one step off support; the document models determine phase entry.
            if method.startswith('kqk'):
                for corner, table in follow.TABLE.items():
                    for lock, support in table:
                        roots.append((support+(-8 if chess.square_rank(support) >= 4 else 8), lock, corner))
            random_roots = []
            while len(random_roots) < 12:
                p = tuple(rng.sample(range(64), 3))
                if board(method, p).is_valid(): random_roots.append(p)
            roots += random_roots
            roots = sorted({p for p in roots if board(method, p).is_valid()})
            stats['base_roots'] = [[chess.square_name(s) for s in p] for p in roots]
            for root in roots:
                baseline = None
                for frame in range(8):
                    p = tuple(transform(s, frame) for s in root)
                    rows = probe.query(method, p, [])
                    actual = Counter((a['rule'], a['k'], a['p']) for a in rows)
                    if baseline is None: baseline = rows
                    else:
                        expected = Counter((frame_label(method, a['rule'], frame), transform(a['k'], frame),
                                            transform(a['p'], frame)) for a in baseline)
                        assert actual == expected, ('root symmetry mismatch', method, root, frame, actual, expected)
                        stats['root_symmetry_comparisons'] += 1
                    walk(probe, method, p, rng, stats)
            for path in sorted((ROOT/'docs/methods/examples').glob('*.pgn')):
                if method_of(path.name) != method: continue
                game = chess.pgn.read_game(path.open(encoding='utf-8'))
                assert not game.errors
                bd = game.board()
                root = bd.king(chess.WHITE), next(iter(bd.pieces(chess.QUEEN if method.startswith('kqk') else chess.ROOK, chess.WHITE))), bd.king(chess.BLACK)
                walk(probe, method, root, rng, stats, game)
                stats['examples_replayed'] += 1
            applicable = set(MAPS['krk-half' if method == 'krk-half-optimized' else method].values())
            if method == 'krk-half': applicable -= {'2.R0', '2.F0'}
            stats['unvisited_public_rules'] = sorted(applicable-set(stats['rule_hits']))
            assert not stats['unvisited_public_rules'], (method, stats['unvisited_public_rules'])
            result['methods'][method] = stats
            print(method, stats['paths_mated'], 'mated paths;', stats['positions_checked'], 'positions;',
                  'unvisited:', stats['unvisited_public_rules'], flush=True)
        # Negative controls exercise the same move/label comparator as pairing.
        controls = 0
        for bad in ([dict(rule='WrongRule', uci='a1a2')], [dict(rule='1.1', uci='a1b1')], []):
            try: agreement(bad, {('1.1', 'a1a2'): 'memory'})
            except AssertionError: controls += 1
        assert controls == 3
        result['negative_controls_rejected'] = controls
        inputs = [Path(__file__), ROOT/'tools/checks/method_spot_probe.rs', Path(follow.__file__),
                  Path(push.__file__), Path(quarter.__file__), Path(rook.__file__),
                  ROOT/'tools/checks/krk_instruction_chess.py', ROOT/'tools/rule_labels.py',
                  ROOT/'tools/checks/example_games_check.py', ROOT/'tools/method_tools.py']
        inputs += [ROOT/p for p in SOURCE_FILES]
        inputs += sorted((ROOT/'docs/methods').glob('*-method.md'))
        inputs += sorted((ROOT/'docs/methods/examples').glob('*.pgn'))
        if args.regressions: inputs += [ROOT/'tests'/(name+'.rs') for name in REGRESSION_TARGETS]
        result['input_sha256_lf'] = {p.relative_to(ROOT).as_posix(): digest(p) for p in inputs}
        result['probe_sha256'] = hashlib.sha256(args.probe.read_bytes()).hexdigest()
        result['python_version'] = sys.version
        result['python_chess_version'] = chess.__version__
        result['passed'] = True
    finally:
        probe.close()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
