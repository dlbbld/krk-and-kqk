"""Rebuild and certify the random-play expectations using Python 3.10+ and g++."""

import argparse
from array import array
from dataclasses import dataclass
from fractions import Fraction
from math import lcm
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile


@dataclass
class Graph:
    labels: array
    offsets: array
    children: array

    def moves(self, row):
        return self.children[self.offsets[row]:self.offsets[row + 1]]


def read_graph(stream):
    def integers():
        count, = struct.unpack("=I", stream.read(4))
        data = array("i")
        data.fromfile(stream, count)
        return data

    graph = Graph(integers(), integers(), integers())
    assert len(graph.offsets) == len(graph.labels) + 1
    assert graph.offsets[0] == 0 and graph.offsets[-1] == len(graph.children)
    return graph


def from_digits(digits):
    value = 0
    for digit in digits:
        assert digit < 2**57
        value = (value << 57) + digit
    return value


def certify(path):
    with path.open("rb") as stream:
        start, = struct.unpack("=I", stream.read(4))
        white = read_graph(stream)
        black = read_graph(stream)
        h = [from_digits(row) for row in struct.iter_unpack("=QQQQ", stream.read())]

    scale = 2**224
    assert len(h) == len(white.labels) and max(h) < scale
    assert min(white.children) >= 0 and max(white.children) < len(black.labels)
    assert min(black.children) >= 0 and max(black.children) < len(white.labels)

    # Keep the Black averages exact with a shared denominator. A Black
    # node with no reply is checkmate, where h = scale and V = 0.
    common = lcm(*range(1, 9))
    replies = []
    for i in range(len(black.labels)):
        moves = black.moves(i)
        if moves:
            assert len(moves) <= 8
            replies.append(sum(h[j] for j in moves) * (common // len(moves)))
        else:
            replies.append(scale * common)

    # For V = scale - h, the expected decrease in V is E[h(next)] - h(i).
    # Compare by cross multiplication, reducing fractions only at new extrema.
    small, large = Fraction(scale), Fraction(0)
    for i, value in enumerate(h):
        moves = white.moves(i)
        assert 1 <= len(moves) <= 36
        denominator = len(moves) * common
        numerator = sum(replies[j] for j in moves) - value * denominator
        if numerator <= 0:
            raise ValueError(f"Nonpositive drift at row {i}")
        if numerator * small.denominator < small.numerator * denominator:
            small = Fraction(numerator, denominator)
        if numerator * large.denominator > large.numerator * denominator:
            large = Fraction(numerator, denominator)

    initial = scale - h[start]
    lower, upper = initial / large, initial / small
    print(f"Exact lower bound {lower}")
    print(f"Exact upper bound {upper}")
    factor = 10**18
    prefix = lower * factor // 1
    if prefix != upper * factor // 1:
        raise ValueError("The bounds do not certify 18 decimal places")
    print(f"Certified prefix {prefix // factor}.{prefix % factor:018d}", flush=True)


def main():
    games = ("KQK", "KRK", "KBNK", "KBBK", "KRRK", "KRRK-safe")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", nargs="?", choices=games)
    parser.add_argument("--mates", action="store_true",
                        help="count checkmate positions and symmetry classes without scoring")
    args = parser.parse_args()
    if not __debug__ or array("i").itemsize != 4:
        sys.exit("Run with assertions enabled and 32-bit C int.")
    env = os.environ.copy()
    env.setdefault("OMP_NUM_THREADS", "6")
    with tempfile.TemporaryDirectory() as directory:
        binary = Path(directory) / "random-measure"
        output = Path(directory) / "witness.bin"
        source = Path(__file__).with_suffix(".cpp")
        subprocess.run(["g++", "-std=c++17", "-O3", "-fopenmp", str(source), "-o", str(binary)],
                       check=True)
        for name in ([args.game] if args.game else games):
            target = "--mates" if args.mates else str(output)
            subprocess.run([str(binary), name, target], check=True, env=env)
            if not args.mates:
                certify(output)


if __name__ == "__main__":
    main()
