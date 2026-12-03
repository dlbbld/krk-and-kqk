"""Count maximum-length move histories before and after board symmetries.

Input is the three production graph exports. A move history includes its start
and every played move, but no internal rule, choice index or method memory.
"""
import argparse
from array import array
from collections import Counter, defaultdict
from functools import cache
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

import chess
import chess.pgn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import checked_graph_source


EXAMPLES_COMMIT = 'e54744832962f9fae8e297b599a1bd1a591e4b58'


def board_squares(board, piece):
    assert len(board.piece_map()) == 3
    heavy, = board.pieces(piece, chess.WHITE)
    return board.king(chess.WHITE), heavy, board.king(chess.BLACK)


def legal_starts(piece):
    """Independently place the two white pieces, then every legal black king."""
    starts = set()
    board = chess.Board.empty()
    for king in chess.SQUARES:
        for heavy in chess.SQUARES:
            if heavy == king:
                continue
            board.set_piece_at(king, chess.Piece(chess.KING, chess.WHITE))
            board.set_piece_at(heavy, chess.Piece(piece, chess.WHITE))
            forbidden = (board.occupied | board.attacks_mask(king) | board.attacks_mask(heavy))
            for black in chess.scan_forward(chess.BB_ALL & ~forbidden):
                starts.add((king, heavy, black))
            board.clear_board()
    return starts


def transform(square, index):
    x, y = chess.square_file(square), chess.square_rank(square)
    if index >= 4:
        x = 7 - x
    for _ in range(index % 4):
        x, y = 7 - y, x
    return chess.square(x, y)


MAPS = [tuple(transform(square, i) for square in chess.SQUARES) for i in range(8)]


@cache
def transform_move(uci, index):
    if uci == '-':
        return '-'
    move = chess.Move.from_uci(uci)
    mapping = MAPS[index]
    return chess.Move(mapping[move.from_square], mapping[move.to_square]).uci()


class Graph:
    def __init__(self, stream, method, piece):
        self.stream = stream
        headers = stream.readline() + stream.readline()
        self.source = checked_graph_source(headers.decode(), method)
        digest = hashlib.sha256(headers)
        self.values = bytearray()
        self.offsets = array('Q')
        starts = legal_starts(piece)
        self.start_count = len(starts)
        self.maximum = 0
        self.peaks = {}
        offset = len(headers)
        for line in stream:
            digest.update(line)
            offset += len(line)
            if line.startswith(b'node\t'):
                _, node, root, failed, value, fen, _ = line.split(b'\t')
                node, value = int(node), int(value)
                assert node == len(self.values) and failed == b'0' and value > 0
                self.offsets.append(offset)
                self.values.append(value)
                if root == b'1':
                    assert fen.endswith(b' w - - 0 1')
                    squares = board_squares(chess.Board(fen.decode()), piece)
                    starts.remove(squares)  # A duplicate or illegal root fails here.
                    if value > self.maximum:
                        self.maximum = value
                        self.peaks.clear()
                    if value == self.maximum:
                        self.peaks[squares] = node
                else:
                    assert root == b'0'
        assert not starts, 'missing legal starting positions'
        self.digest = digest.hexdigest()
        # Check the maximum recurrence on every node, also those outside the
        # maximum-length games. Every edge must drop to a lower distance.
        stream.seek(len(headers))
        best = bytearray(len(self.values))
        for line in stream:
            if line.startswith(b'node\t'):
                node = int(line.split(b'\t', 2)[1])
            else:
                kind, parent, _, _, reply, child, _ = line.split(b'\t')
                assert kind == b'edge' and int(parent) == node
                assert (reply == b'-') == (child == b'-')
                length = 1 if child == b'-' else 1 + self.values[int(child)]
                best[node] = max(best[node], length)
        assert best == self.values, 'incorrect longest-path distance'

    @cache
    def moves(self, node):
        """Return every maximizing edge. Keep different memories for now."""
        self.stream.seek(self.offsets[node])
        edges = []
        for line in self.stream:
            if not line.startswith(b'edge\t'):
                break
            _, _, _, white, black, child, _ = line.split(b'\t')
            child = None if child == b'-' else int(child)
            remaining = 0 if child is None else self.values[child]
            if remaining + 1 == self.values[node]:
                edges.append((white.decode(), black.decode(), child))
        return edges


class Histories:
    def __init__(self, graph):
        self.graph = graph

    @cache
    def continuations(self, states):
        # A state is paired with the map from its board to the common frame.
        # Merge all successors compatible with the SAME observed move pair.
        options = defaultdict(set)
        for node, mapping in states:
            for white, black, child in self.graph.moves(node):
                move = (transform_move(white, mapping), transform_move(black, mapping))
                successors = options[move]
                if child is not None:
                    successors.add((child, mapping))
        return {move: tuple(sorted(children)) for move, children in sorted(options.items())}

    @cache
    def count(self, states, fixed_by=0):
        if not states:  # White has played the mating move.
            return 1
        total = 0
        for (white, black), children in self.continuations(states).items():
            if fixed_by and (transform_move(white, fixed_by) != white
                             or transform_move(black, fixed_by) != black):
                continue
            total += self.count(children, fixed_by)
        return total

    def example(self, states, last=False):
        """First or last actual history in lexicographic UCI move-pair order."""
        line = []
        while states:
            options = self.continuations(states)
            move = max(options) if last else min(options)
            line.extend(x for x in move if x != '-')
            states = options[move]
        return line


def summarize(path, method):
    piece = chess.QUEEN if method == 'queen' else chess.ROOK
    with path.open('rb') as stream:
        graph = Graph(stream, method, piece)
        histories = Histories(graph)
        groups = defaultdict(list)
        for squares, node in graph.peaks.items():
            images = [tuple(mapping[sq] for sq in squares) for mapping in MAPS]
            representative = min(images)
            for index, image in enumerate(images):
                if image == representative:
                    groups[representative].append((node, index))
        histogram = Counter()
        orbit_histogram = Counter()
        start_classes = []
        named_games = symmetry_classes = 0
        for representative, images in sorted(groups.items()):
            states = tuple(sorted(images))
            stabilizer = [i for i, mapping in enumerate(MAPS)
                          if tuple(mapping[sq] for sq in representative) == representative]
            fixed_counts = [histories.count(states, i) for i in stabilizer]
            sizes = [histories.count(((node, 0),)) for node in sorted({n for n, _ in images})]
            # Each transformed language is a subset of their union. Equal
            # cardinalities prove all transformed starts permit the same lines.
            assert len(sizes) * len(stabilizer) == 8 and all(n == fixed_counts[0] for n in sizes)
            assert sum(fixed_counts) % len(stabilizer) == 0
            classes = sum(fixed_counts) // len(stabilizer)  # Burnside
            symmetry_classes += classes
            start_classes.append(dict(squares=' '.join(chess.square_name(s) for s in representative),
                                      named_starts=len(sizes), games_per_start=sizes[0],
                                      games_up_to_symmetry=classes))
            histogram.update(sizes)
            orbit_histogram[len(sizes)] += 1
            named_games += sum(sizes)
        pgn_name = {'half': 'krk-half', 'quarter': 'krk-quarter', 'queen': 'kqk-knight-follow'}[method]
        pgn_path = f'docs/methods/examples/{pgn_name}-illustrated-longest.pgn'
        score = subprocess.check_output(['git', 'show', f'{EXAMPLES_COMMIT}:{pgn_path}'], cwd=ROOT)
        published = chess.pgn.read_game(io.StringIO(score.decode('utf-8')))
        board = published.board()
        squares = board_squares(board, piece)
        assert sum(tuple(m[s] for s in squares) == squares for m in MAPS) == 1
        start = ((graph.peaks[squares], 0),)
        # Replay the published example through the exact maximizing moves.
        state = start
        plies = [m.uci() for m in published.mainline_moves()]
        assert not published.errors and len(plies) == graph.maximum * 2 - 1
        for pair in zip(plies[::2], plies[1::2] + ['-'], strict=True):
            state = histories.continuations(state)[pair]
        assert not state and published.end().board().is_checkmate()
        lines = [histories.example(start, last=last) for last in (False, True)]
        assert lines[0] != lines[1]
        examples = []
        for line in lines:
            moves = [chess.Move.from_uci(uci) for uci in line]
            examples.append(board.variation_san(moves))
            final = board.copy()
            for move in moves:
                assert move in final.legal_moves
                final.push(move)
            assert len(line) == graph.maximum * 2 - 1 and final.is_checkmate()
        result = dict(source=graph.source, graph_sha256=graph.digest, legal_starts=graph.start_count,
                      maximum_white_moves=graph.maximum, maximum_starts=len(graph.peaks),
                      maximum_start_orbits=len(groups), start_orbits_by_size=dict(sorted(orbit_histogram.items())),
                      named_starts_by_game_count=dict(sorted(histogram.items())), named_games=named_games,
                      games_up_to_symmetry=symmetry_classes, example_fen=board.fen(),
                      games_from_example=histories.count(start), examples=examples,
                      start_classes=start_classes)
        histories.count.cache_clear()
        histories.continuations.cache_clear()
        graph.moves.cache_clear()
        return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for method in ('half', 'quarter', 'queen'):
        parser.add_argument(method, type=Path)
    args = parser.parse_args()
    print(json.dumps({method: summarize(path, method) for method, path in vars(args).items()}, indent=2))
