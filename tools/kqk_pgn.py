#!/usr/bin/env python3
"""Turn kqk_daniel's `game` mode output into checked, headered PGN.

Every line comes from `kqk_daniel game`, which plays Daniel's candidate KQK
method against Black's worst-case defense (by the exact DTM table computed
from scratch — no tablebase read or needed).  This script does not invent or
retype a single move: it only replays the UCI moves kqk_daniel already chose,
through python-chess, so every move is checked for legality and the final
position is checked for checkmate before anything is printed.

Usage, matching tools/krk_pgn.py's convention:

    printf '8/8/8/8/8/8/2k2K2/6Q1 w - - 0 1\\n' \\
        | ./target/release/kqk_daniel game | .venv/bin/python tools/kqk_pgn.py
"""
import hashlib
import os
import subprocess
import sys

import chess
import chess.pgn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "target", "release", "kqk_daniel")

# Fixed order: the material-independent board primitives, then the complete
# queen engine and method.  No KRK-specific module is part of this identity.
KQK_SOURCES = (os.path.join("src", "board.rs"),
               os.path.join("src", "bin", "kqk_daniel.rs"))


def source_digest():
    """This checkout's KQK source digest, recomputed here.

    The same FNV-1a over canonical LF bytes that `build_id()` performs in the
    binary, done independently so a published identity is not a child's
    self-report.  Until 2026-09-30 `build_id()` returned the PACKAGE VERSION, so
    every build of every commit claimed the same identity and the method
    document's example game had gone stale without anything noticing.
    """
    for root in (ROOT, os.getcwd()):
        try:
            data = b"".join(open(os.path.join(root, rel), "rb").read()
                            for rel in KQK_SOURCES)
        except OSError:
            continue
        h = 0xCBF29CE484222325
        for b in data.replace(b"\r\n", b"\n"):
            h ^= b
            h = (h * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
        return f"{h:016x}"
    return None


def artifact_identity():
    """What executable and what source produced this evidence.

    `source:` is VERIFIED — recomputed above and required to equal what the
    binary reports.  `binary-sha256:` is an OBSERVATION of the executable and is
    verified against nothing, and the header says which is which rather than
    implying the hash proves provenance.  Mirrors tools/krk_pgn.py.
    """
    want = source_digest()
    if want is None:
        sys.exit("kqk_pgn.py: cannot find its source files to verify the source id")
    got = subprocess.run([BIN, "build"], capture_output=True, text=True).stdout.strip()
    if got != want:
        sys.exit(f"kqk_pgn.py: the binary reports source id {got!r} but this "
                 f"checkout computes {want!r} — rebuild before publishing")
    sha = hashlib.sha256(open(BIN, "rb").read()).hexdigest()[:16]
    return want, sha


def build_game(fen: str, uci_moves: list[str]) -> chess.pgn.Game:
    board = chess.Board(fen)
    game = chess.pgn.Game()
    game.headers["Event"] = "KQK candidate method (Daniel's cage + knight-distance rule)"
    game.headers["Site"] = "kqk_daniel, exhaustive fixpoint audit"
    game.headers["Variant"] = "From Position"
    game.headers["SetUp"] = "1"
    game.headers["FEN"] = fen
    game.headers["Result"] = "*"
    node = game
    for u in uci_moves:
        mv = chess.Move.from_uci(u)
        if mv not in board.legal_moves:
            raise ValueError(f"ILLEGAL move {u} at {board.fen()}")
        node = node.add_variation(mv)
        board.push(mv)
    if not board.is_checkmate():
        raise ValueError(f"final position is NOT checkmate: {board.fen()}")
    game.headers["Result"] = "1-0"
    return game


def stamp(game, ident):
    """The provenance headers a published game carries."""
    src, sha = ident
    game.headers["White"] = "the KQK cage-and-knight-distance method"
    game.headers["Black"] = "the defence that holds out longest"
    game.headers["Annotator"] = (
        "kqk_daniel source:%s (verified) binary-sha256:%s (observed, unverified)"
        % (src, sha))
    game.headers["Opening"] = "flags: (none) | control flags: (none) | env: (none)"
    return game


def main() -> None:
    ident = artifact_identity()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        fen, moves_part = line.split(" | ")
        uci_moves = moves_part.split()
        game = stamp(build_game(fen, uci_moves), ident)
        exporter = chess.pgn.StringExporter(headers=True, variations=False, comments=False)
        print(game.accept(exporter))
        print()


if __name__ == "__main__":
    main()
