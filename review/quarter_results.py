"""Record current and explicitly labelled counterfactual measurements.

Run after building quarter_instruction_audit. Writes evidence under review/;
never changes the playing instructions or production selectors.
"""
import ast
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from quarter_instruction_check import reference


def measurement(flags):
    result = subprocess.run([str(ROOT / "target/release/quarter_instruction_audit"), *flags],
                            check=True, capture_output=True, text=True)
    log = result.stderr
    total, ordinary, mated, failing = map(int, re.search(
        r"legal (\d+); ordinary (\d+); mated (\d+); failing (\d+)", log).groups())
    hist = ast.literal_eval(re.search(r"histogram (\{[^\n]+\})", log).group(1))
    assert sum(hist.values()) == mated
    quick_hist = {1: 952, 2: 684, 3: 188}
    combined = dict(hist)
    for v, n in quick_hist.items():
        combined[v] = combined.get(v, 0)+n
    success = sum(combined.values())
    return dict(total=total, ordinary_starts=ordinary, mating_starts=success,
                failing_starts=failing, percentage=100*success/total,
                mean_among_mating_starts=sum(v*n for v, n in combined.items())/success,
                longest_among_mating_starts=max(combined),
                ordinary_histogram=hist, quick_histogram=quick_hist,
                raw_audit=log), result.stdout


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prefix", default="quarter-corner-check")
    args = parser.parse_args()
    assert re.fullmatch(r"[a-z0-9-]+", args.prefix)
    prefix = ROOT / "review" / args.prefix
    current, witnesses = measurement(["--witnesses"])
    restricted, _ = measurement(["--exclude-stalemate"])
    during_play, _ = measurement(["--quick-during-play"])
    before_cb, _ = measurement(["--corner-before-cb"])
    limited_c, _ = measurement(["--edge-corner-before-c"])
    parent = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True)
    result = dict(date="2026-10-03", instruction_revision="Daniel's limited B corner check",
                  # A Windows-managed worktree may be unreadable to Linux Git.
                  checkout_parent_commit=parent.stdout.strip() if parent.returncode == 0 else None,
                  current=current, counterfactual_exclude_stalemate=restricted,
                  counterfactual_q1_during_play=during_play,
                  counterfactual_corner_before_cb=before_cb,
                  counterfactual_same_limited_check_before_c=limited_c,
                  verification_sources_sha256={p: hashlib.sha256((ROOT/p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                  for p in ["src/bin/krk_multi.rs", "review/quarter_instruction_audit.rs",
                            "review/quarter_instruction_check.py", "review/quarter_line_replay.py"]},
                  instruction_sources_sha256={p: hashlib.sha256((ROOT/p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                  for p in ["src/board.rs", "src/core.rs", "src/quarter.rs", "src/quarter/instructions.rs"]})
    Path(str(prefix)+"-results.json").write_text(json.dumps(result, indent=2)+"\n")
    Path(str(prefix)+"-failing-lines.txt").write_text(witnesses)
    # Pick the shortest independently replayable example for each terminal rule.
    examples = {}
    for row in witnesses.splitlines():
        fen, text, why = map(str.strip, row.split("|"))
        board = chess.Board(fen)
        game = chess.pgn.Game.from_board(board)
        node = game
        for uci in text.split():
            move = chess.Move.from_uci(uci)
            assert move in board.legal_moves
            if board.turn == chess.WHITE:
                k, r, b = board.king(chess.WHITE), next(iter(board.pieces(chess.ROOK, chess.WHITE))), board.king(chess.BLACK)
                terminal_rule = reference(k, r, b)[0]
            node = node.add_variation(move)
            board.push(move)
        assert why == "stalemate" and board.is_stalemate()
        if terminal_rule not in examples or len(text.split()) < examples[terminal_rule][0]:
            game.headers["Event"] = f"Quarter-board allowed line ending in stalemate ({terminal_rule})"
            game.headers["Date"] = "2026.10.03"
            game.headers["Site"] = "Independent queue audit; every White move permitted by the current instructions"
            game.headers["White"] = "The quarter-board instructions"
            game.headers["Black"] = "A permitted defence"
            game.headers["Result"] = "1/2-1/2"
            digest = result["instruction_sources_sha256"]["src/quarter/instructions.rs"]
            game.headers["Annotator"] = f"Quarter instructions SHA256 {digest}; replay verified in python-chess"
            node.comment = "Stalemate. The deciding instruction permits this move."
            examples[terminal_rule] = (len(text.split()), str(game))
    Path(str(prefix)+"-stalemate-examples.pgn").write_text("\n\n".join(examples[r][1] for r in sorted(examples))+"\n")
    for label, row in [("current", current), ("exclude-stalemate counterfactual", restricted),
                       ("Q1-during-play counterfactual", during_play),
                       ("corner-before-C/B counterfactual", before_cb)]:
        print(label, row["mating_starts"], row["failing_starts"],
              f'{row["mean_among_mating_starts"]:.9f}', row["longest_among_mating_starts"])
    print("same limited check before C counterfactual", limited_c["mating_starts"],
          limited_c["failing_starts"], f'{limited_c["mean_among_mating_starts"]:.9f}',
          limited_c["longest_among_mating_starts"])


if __name__ == "__main__":
    main()
