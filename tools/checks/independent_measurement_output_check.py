"""Check retained independent KRK measurement data without production imports.

Checks the legal-start universe, identities, uniqueness, aggregates, failure
prefixes, every reported audit witness, and the longest PGN. Successful per-start
mate witnesses were replayed by the frozen harness; this checker does not repeat
all of those replays or claim instruction equivalence.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys


def legal_domain_count():
    count = 0
    for wk in range(64):
        kf, kr = wk % 8, wk // 8
        for bk in range(64):
            bf, br = bk % 8, bk // 8
            if max(abs(kf - bf), abs(kr - br)) < 2:
                continue
            for rook in range(64):
                if rook in (wk, bk):
                    continue
                rf, rr = rook % 8, rook // 8
                blocked = ((rf == bf == kf and min(rr, br) < kr < max(rr, br)) or
                           (rr == br == kr and min(rf, bf) < kf < max(rf, bf)))
                if (rf == bf or rr == br) and not blocked:
                    continue
                count += 1
    return count


def check(progress, summary_path, snapshot):
    # Ordinary mechanics from the frozen review snapshot, never project code.
    sys.path.insert(0, str(snapshot / 'work'))
    import chess
    import chess.pgn

    manifest = json.loads((snapshot / 'manifest.json').read_text())
    summary = json.loads(summary_path.read_text())
    expected = {n: manifest['files'][n]['sha256_raw'] for n in summary['source_hashes']}
    assert expected == summary['source_hashes'], 'Summary source identities differ'
    starts = set()
    lengths, plies, failures = Counter(), Counter(), Counter()
    affected = Counter()
    audit_count = 0
    failure_prefixes = 0
    selected_terminal_conditions = Counter()
    domain = legal_domain_count()
    categories = {
        'deep_red_mismatches': 'deep_red_affected_starts',
        'continuation_mismatches': 'continuation_affected_starts',
        'one_move_violations': 'one_move_affected_starts',
        'instruction_gaps': 'instruction_gap_affected_starts',
    }
    opener = gzip.open if progress.suffix == '.gz' else open
    with opener(progress, 'rt', encoding='utf-8') as stream:
        header = json.loads(next(stream))
        assert header['type'] == 'METADATA_HEADER' and header['source_hashes'] == expected
        for line in stream:
            record = json.loads(line)
            fen = record['start_fen']
            assert fen not in starts, ('Duplicate start', fen)
            starts.add(fen)
            board = chess.Board(fen)
            assert board.is_valid() and board.turn == chess.WHITE
            assert board.halfmove_clock == 0 and board.fullmove_number == 1
            assert not board.castling_rights and board.ep_square is None
            assert len(board.piece_map()) == 3
            assert len(board.pieces(chess.KING, chess.WHITE)) == 1
            assert len(board.pieces(chess.ROOK, chess.WHITE)) == 1
            assert len(board.pieces(chess.KING, chess.BLACK)) == 1
            assert record['witness_verified'] is True
            if record['is_success']:
                value = record['longest_line']
                depth = record['max_plies']
                assert isinstance(value, int) and 1 <= value <= 50
                assert depth == 2 * value - 1 == len(record['witness_line'])
                assert not record['failure_reasons'] and record['selected_failure_reason'] is None
                lengths[value] += 1
                plies[depth] += 1
            else:
                assert record['longest_line'] is None and record['max_plies'] is None
                reasons = record['failure_reasons']
                assert reasons and len(reasons) == len(set(reasons))
                failures.update(reasons)
                terminal = board.copy()
                history = Counter({terminal.board_fen() + ' w': 1})
                for uci in record['witness_line']:
                    move = chess.Move.from_uci(uci)
                    assert move in terminal.legal_moves, ('Illegal failure prefix', fen, uci)
                    terminal.push(move)
                    history[terminal.board_fen() + (' w' if terminal.turn else ' b')] += 1
                reason = record['selected_failure_reason']
                assert reason in reasons
                if not terminal.pieces(chess.ROOK, chess.WHITE):
                    selected_terminal_conditions['rook_lost'] += 1
                if terminal.is_insufficient_material():
                    selected_terminal_conditions['insufficient_material'] += 1
                if reason == 'STALEMATE':
                    assert terminal.is_stalemate()
                elif reason == 'FIFTY_MOVE_EXCEEDED':
                    assert terminal.halfmove_clock >= 100 and not terminal.is_checkmate()
                elif reason == 'THREEFOLD_REPETITION':
                    assert max(history.values()) >= 3
                elif reason == 'CYCLE':
                    assert max(history.values()) >= 2
                elif reason == 'ROOK_LOST':
                    assert not terminal.pieces(chess.ROOK, chess.WHITE)
                elif reason == 'ILLEGAL_WHITE_MOVE':
                    assert chess.Move.from_uci(record['rejected_move']) not in terminal.legal_moves
                else:
                    # Preserve selector labels: an entry-gap exception after
                    # rook capture can overlap an ordinary terminal draw. Its
                    # prefix is checked here; label semantics need source review.
                    assert reason in ('INSTRUCTION_GAP', 'NO_CANDIDATE'), reason
                failure_prefixes += 1

            for field, summary_key in categories.items():
                events = record[field]
                affected[summary_key] += bool(events)
                for event in events:
                    point = board.copy()
                    for uci in event['witness_line']:
                        move = chess.Move.from_uci(uci)
                        assert move in point.legal_moves, ('Illegal audit prefix', fen, event)
                        point.push(move)
                    assert point.fen() == event['reconstructed_fen']
                    canonical = point.board_fen() + (' w' if point.turn else ' b')
                    assert canonical == event['canonical_board_key']
                    audit_count += 1

    successes = sum(lengths.values())
    count = len(starts)
    exact_sum = sum(length * frequency for length, frequency in lengths.items())
    assert count == summary['total_examined']
    assert successes == summary['success_count']
    assert count - successes == summary['failure_count']
    assert dict(lengths) == {int(k): v for k, v in summary['longest_line_distribution'].items()}
    assert dict(plies) == {int(k): v for k, v in summary['plies_distribution'].items()}
    assert dict(failures) == summary['failure_distribution']
    assert exact_sum == summary['successful_subset']['longest_line_sum']
    for key in categories.values():
        assert affected[key] == summary[key], key
    assert summary['total_domain_size'] == domain
    if summary['completed']:
        assert count == domain and summary['execution_status'] == 'COMPLETED'
    if summary['completed'] and successes == count:
        assert summary['all_start_max_longest_line'] == max(lengths)
        assert summary['all_start_mean_longest_line'] == exact_sum / count
    else:
        assert summary['all_start_max_longest_line'] is None
        assert summary['all_start_mean_longest_line'] is None

    longest = chess.pgn.read_game(io.StringIO(summary['longest_pgn'])) if successes else None
    if successes:
        assert longest is not None, 'Missing longest PGN'
    if longest:
        assert not longest.errors
        end = longest.end().board()
        moves = list(longest.mainline_moves())
        assert end.is_checkmate() and len(moves) == 2 * max(lengths) - 1
        assert 'MethodMove' not in summary['longest_pgn'], 'Unresolved longest-PGN rule label'
    return {
        'passed': True, 'independently_counted_legal_domain': domain,
        'unique_legal_starts': count, 'successes': successes,
        'exact_sum_of_successful_per_start_longest_lines': exact_sum,
        'audit_witnesses_replayed': audit_count,
        'failure_prefixes_replayed': failure_prefixes,
        'observed_selected_failure_terminal_conditions': dict(selected_terminal_conditions),
        'all_start_max': summary['all_start_max_longest_line'],
        'all_start_mean': summary['all_start_mean_longest_line'],
        'completed': summary['completed'], 'source_hashes': expected,
        'scope': __doc__,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('progress', type=Path)
    parser.add_argument('summary', type=Path)
    parser.add_argument('--snapshot', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    assert not args.output.exists(), 'Never overwrite an earlier check result'
    result = check(args.progress, args.summary, args.snapshot)
    result['checker_sha256_raw'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))
