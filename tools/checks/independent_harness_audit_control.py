"""Ordinary-chess control for root-relative events in an independent harness.

No production method modules or expected method results are imported. The
synthetic selector makes a two-move mate with an injected continuation label.
Warm the descendant cache from a non-root path, then use that descendant as a
new root. Its event must have the new root's legal witness and exact counters.
"""
import argparse
from dataclasses import asdict
import hashlib
import importlib
import json
from pathlib import Path
import sys


def run(workspace, module_name, class_name):
    sys.path.insert(0, str(workspace))
    chess = importlib.import_module('chess')
    module = importlib.import_module(module_name)
    selector = module.selector
    assert Path(module.__file__).resolve().parent == workspace.resolve()
    assert Path(selector.__file__).resolve().parent == workspace.resolve()
    engine = getattr(module, class_name)(enable_cache=True)
    descendant = chess.Board('k7/2K5/7R/8/8/8/8/8 w - - 0 1')
    warm_root = chess.Board('8/k1K5/6R1/8/8/8/8/8 w - - 0 1')
    original = selector.select_candidates

    def synthetic(board, state=None):
        rook = next(iter(board.pieces(chess.ROOK, chess.WHITE)))
        move = 'h6a6' if rook == chess.H6 else 'g6h6'
        return [selector.Candidate(chess.Move.from_uci(move), '2.R1', state)]

    def verify(start, event):
        board = start.copy()
        for uci in event['witness_line']:
            move = chess.Move.from_uci(uci)
            if move not in board.legal_moves:
                return {'legal': False, 'rejected': uci, 'fen_before_rejected': board.fen()}
            board.push(move)
        return {
            'legal': True, 'actual_fen': board.fen(),
            'recorded_fen': event['reconstructed_fen'],
            'fen_matches': board.fen() == event['reconstructed_fen'],
            'ends_in_mate': board.is_checkmate(),
        }

    try:
        selector.select_candidates = synthetic
        warm = engine.evaluate_start(warm_root)
        hits_before = engine.cache_hits
        cached = engine.evaluate_start(descendant)
        hits = engine.cache_hits - hits_before
        engine.clear_cache()
        engine.enable_cache = False
        fresh = engine.evaluate_start(descendant)
        cached_events = cached.deep_red_mismatches
        fresh_events = fresh.deep_red_mismatches
        checks = [verify(descendant, event) for event in cached_events]
        passed = (
            warm.is_success and cached.is_success and fresh.is_success
            and hits > 0 and len(cached_events) == len(fresh_events) == 1
            and all(check.get('legal') and check.get('fen_matches') and check.get('ends_in_mate') for check in checks)
            and cached_events == fresh_events
        )
        return {
            'passed': passed, 'synthetic_control_not_method_finding': True,
            'harness_sha256_raw': hashlib.sha256((workspace / (module_name + '.py')).read_bytes()).hexdigest(),
            'selector_sha256_raw': hashlib.sha256(Path(selector.__file__).read_bytes()).hexdigest(),
            'selector_source_file': Path(selector.__file__).name,
            'warm_root_fen': warm_root.fen(), 'new_root_fen': descendant.fen(),
            'cache_hits_for_new_root': hits, 'cached_events': cached_events,
            'uncached_events': fresh_events, 'cached_event_verifications': checks,
        }
    finally:
        selector.select_candidates = original


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace', type=Path)
    parser.add_argument('--module', default='harness_v3')
    parser.add_argument('--engine', default='MeasurementEngineV3')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = run(args.workspace.resolve(), args.module, args.engine)
    result['checker_sha256_raw'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))
    sys.exit(0 if result['passed'] else 1)
