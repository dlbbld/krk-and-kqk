#!/usr/bin/env python3
"""Shared checker for independently written selectors.

Used by the instruction-first review after the reviewer's selector is frozen
(docs/instruction-litmus-test.md). The reviewer does not write a measuring
program; the coordinator runs this one.

The checker knows ordinary chess (through python-chess) and how to walk a
graph. It contains no rule of any mating method. Every White move, every rule
number and every remembered fact comes from the selector under test, through
the interface in docs/litmus/selector-interface.md:

    start_memory(board)        -> memory (any hashable value)
    decide(board, memory)      -> list of options, or {'gap': rule, 'reason': text},
                                  or {'options': [...], 'notes': [text, ...]}
    after_reply(board, token)  -> memory

    option = {'move': uci, 'rule': text, 'step': int or None,
              'one_move': bool, 'expect': 'reply' | 'mate' | 'either',
              'token': opaque value passed to after_reply}

From every start it follows every option and every legal Black reply and
reports, per start, the longest line and every failure on any branch. It never
supplies a missing move and never chooses between options.

A start fails if any line from it can be drawn: a board that occurs a third
time with the same side to move, whatever is remembered, or fifty White moves
without mate. A failure on one reply does not hide a finding on another.

The walk always ends. It goes level by level, does not follow a line beyond
fifty White moves, and stops at --max-states with a failure for every start
that depends on a state it did not examine.

Usage:
    review_checker.py --selector FILE --piece R|Q --output DIR [--starts FILE] [--max-states N]

--starts takes one White-to-move FEN per line; without it every legal start
with White's king, the piece and Black's king is examined. The output folder
receives summary.json, per-start.tsv, reached.tsv and findings.jsonl. The
summary keeps up to five witnesses of each finding; findings.jsonl holds
every one.
"""
import argparse
from collections import defaultdict, deque
from dataclasses import dataclass, field
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import time

import chess

PIECES = {'R': chess.ROOK, 'Q': chess.QUEEN}
THIRD = 'third occurrence of a board'
TOO_LONG = 'longer than fifty moves'
STOPPED = 'exploration stopped at the state limit'
SELECTOR_EXCEPTION = 'selector exception'
FAILURES = ('instruction gap', 'no move', 'illegal move', 'stalemate', 'piece lost',
            'mate stated but not mate', 'bad selector result', 'cycle of board and memory',
            THIRD, TOO_LONG, STOPPED, SELECTOR_EXCEPTION)
AUDITS = ('game ends where a reply is required', 'one-move rule with several moves',
          'inconsistent one-move declaration', 'selector note')
MAX_WITNESSES = 5
MAX_MOVES = 50
MAX_STATES = 5_000_000


@dataclass(frozen=True)
class SelectorFailure:
    """A failed callback has no return value. Keep it distinct from every valid memory."""
    detail: str


def memory_repr(value):
    try:
        return repr(value)
    except Exception:
        return f'<{type(value).__name__} with unreadable repr>'


def error_text(error):
    try:
        return f'{type(error).__name__}: {error}'
    except Exception:
        return type(error).__name__


def call_selector(selector, name, board, *args):
    try:
        result = getattr(selector, name)(board, *args)
    except Exception as error:
        context = {'start_memory': 'no initial memory', 'decide': 'memory', 'after_reply': 'token'}[name]
        if args:
            context += f'={memory_repr(args[0])}'
        return SelectorFailure(f'{name} ({context}) raised {error_text(error)}')
    if name != 'decide':
        try:
            hash(result)
        except Exception as error:
            token = f' (token={memory_repr(args[0])})' if args else ''
            return SelectorFailure(f'{name}{token} returned unusable memory of type {type(result).__name__}: '
                                   f'{error_text(error)}')
    return result


@dataclass
class Decision:
    options: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    gap: str | None = None


def read_option(option):
    move = chess.Move.from_uci(option['move'])
    rule = option['rule']
    step = option.get('step')
    if type(rule) not in (str, int):
        raise TypeError(f'rule must be text or a number, got {type(rule).__name__}')
    if step is not None and type(step) is not int and not (type(step) is str and step.isdecimal()):
        raise TypeError(f'step must be a number or None, got {type(step).__name__}')
    if type(step) is str:
        int(step)  # Also check that the paired comparator can read this decimal.
    expect = option['expect']
    if type(expect) is not str or expect not in ('reply', 'mate', 'either'):
        raise ValueError('expect must be reply, mate or either')
    mark = option.get('one_move', False)
    if type(mark) is not bool:
        raise TypeError(f'one_move must be a boolean, got {type(mark).__name__}')
    return {'move': move, 'rule': str(rule), 'step': step, 'one_move': mark,
            'expect': expect, 'token': option['token']}


def read_decision(result):
    """Read only selector-owned data under these guards. Keep usable sibling options."""
    decision = Decision()
    try:
        if isinstance(result, dict):
            if 'options' not in result:
                decision.gap = f"{result['gap']}: {result.get('reason', '')}"
                return decision
            try:
                notes = result.get('notes', ())
                if isinstance(notes, (str, bytes, dict)):
                    raise TypeError('expected a sequence of notes')
                for note in notes:
                    if not isinstance(note, str):
                        raise TypeError(f'expected text, got {type(note).__name__}')
                    decision.notes.append(str(note))
            except Exception as error:
                decision.errors.append(f'decide notes: {error_text(error)}')
            result = result['options']
        if isinstance(result, (str, bytes, dict)):
            raise TypeError('expected a sequence of options')
        for i, option in enumerate(result, 1):
            try:
                decision.options.append(read_option(option))
            except Exception as error:
                decision.errors.append(f'decide option {i}: {error_text(error)}')
    except Exception as error:
        decision.errors.append(f'decide result ({type(result).__name__}): {error_text(error)}')
    return decision


def load_selector(path):
    """Load the reviewer's file as a module.

    The module is registered before it runs: dataclasses and other standard
    tools look their module up by name, also with postponed annotations.
    """
    path = Path(path).resolve()
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location('selector_under_test', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def make_board(wk, wp, bk, piece, white=True):
    board = chess.Board(None)
    board.set_piece_at(wk, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(wp, chess.Piece(piece, chess.WHITE))
    board.set_piece_at(bk, chess.Piece(chess.KING, chess.BLACK))
    board.turn = chess.WHITE if white else chess.BLACK
    return board


def squares(board, piece):
    return board.king(chess.WHITE), next(iter(board.pieces(piece, chess.WHITE))), board.king(chess.BLACK)


def all_starts(piece):
    for wk in range(64):
        for wp in range(64):
            for bk in range(64):
                if len({wk, wp, bk}) == 3 and make_board(wk, wp, bk, piece).is_valid():
                    yield wk, wp, bk


def read_starts(path, piece):
    for raw in Path(path).read_text().splitlines():
        if not raw.strip():
            continue
        board = chess.Board(raw.strip())
        if board.turn != chess.WHITE or not board.is_valid() or len(board.piece_map()) != 3:
            raise SystemExit(f'not a legal three-piece White-to-move start: {raw!r}')
        yield squares(board, piece)


class Walk:
    """Every (board, memory) reached from the starts, with its options."""

    def __init__(self, selector, piece, max_states=MAX_STATES):
        self.sel, self.piece, self.max_states = selector, piece, max_states
        self.index = {}       # (wk, wp, bk, memory) -> node number
        self.key = []         # node number -> (wk, wp, bk, memory)
        self.edges = []       # node number -> list of edges
        self.local = []       # node number -> bit mask of failures and audit findings found at this node
        self.parent = []      # node number -> (parent node, white uci, black uci) or None
        self.depth = []       # node number -> fewest White moves from a start to this node
        self.witness = defaultdict(list)   # finding -> [(node, detail)], at most MAX_WITNESSES
        self.findings = []    # every (node, finding, detail)
        self.unexamined = 0   # states left unexamined at the state limit
        self.bit = {name: 1 << i for i, name in enumerate(FAILURES + AUDITS)}
        self.fail_mask = sum(self.bit[name] for name in FAILURES)
        self._history = self._lengths = None

    def node(self, key, parent, depth):
        number = self.index.get(key)
        if number is None:
            number = self.index[key] = len(self.key)
            self.key.append(key)
            self.edges.append(None)
            self.local.append(0)
            self.parent.append(parent)
            self.depth.append(depth)
            if isinstance(key[3], SelectorFailure):
                self.note(number, SELECTOR_EXCEPTION, key[3].detail)
            self.todo.append(number)
        return number

    def note(self, number, finding, detail):
        self.local[number] |= self.bit[finding]
        self.findings.append((number, finding, detail))
        if len(self.witness[finding]) < MAX_WITNESSES:
            self.witness[finding].append((number, detail))

    def run(self, starts):
        """Level by level, so that every state has its fewest moves from a start."""
        self.todo = deque()
        self.roots = []
        for wk, wp, bk in starts:
            memory = call_selector(self.sel, 'start_memory', make_board(wk, wp, bk, self.piece))
            self.roots.append(self.node((wk, wp, bk, memory), None, 0))
        while self.todo:
            if len(self.key) > self.max_states:
                self.unexamined = len(self.todo)
                self.note(self.todo[0], STOPPED,
                          f'more than {self.max_states} states; {self.unexamined} states were not examined')
                for number in self.todo:
                    self.edges[number] = []
                    self.local[number] |= self.bit[STOPPED]
                self.todo.clear()
                break
            self.expand(self.todo.popleft())

    def expand(self, number):
        wk, wp, bk, memory = self.key[number]
        edges = self.edges[number] = []
        if isinstance(memory, SelectorFailure):
            return
        if self.depth[number] >= MAX_MOVES:
            # Every line through this state is longer than fifty moves. It is not followed
            # further, so a selector whose memory grows on every move cannot run for ever.
            self.note(number, TOO_LONG, f'{MAX_MOVES} White moves played and no mate')
            return
        board = make_board(wk, wp, bk, self.piece)
        result = call_selector(self.sel, 'decide', board.copy(stack=False), memory)
        if isinstance(result, SelectorFailure):
            self.note(number, SELECTOR_EXCEPTION, result.detail)
            return
        decision = read_decision(result)
        for detail in decision.errors:
            self.note(number, 'bad selector result', detail)
        for note in decision.notes:
            self.note(number, 'selector note', note)
        if decision.gap is not None:
            self.note(number, 'instruction gap', decision.gap)
            return
        if not decision.options and not decision.errors:
            self.note(number, 'no move', 'the selector returned no option and no gap')
            return
        legal = set(board.legal_moves)
        declarations = defaultdict(set)
        group_moves = defaultdict(set)
        for option in decision.options:
            move, rule, step = option['move'], option['rule'], option['step']
            expect, token = option['expect'], option['token']
            uci = move.uci()
            group_moves[(rule, step)].add(uci)
            declarations[(rule, step)].add(option['one_move'])
            if move not in legal:
                self.note(number, 'illegal move', f'{uci} under {rule}')
                edges.append((uci, rule, step, 'fail', (), None))
                continue
            after = board.copy(stack=False)
            after.push(move)
            nwk, nwp, nbk = squares(after, self.piece)
            black_place = (nwk, nwp, nbk)
            replies = list(after.legal_moves)
            if not replies:
                if after.is_check():
                    if expect == 'reply':
                        self.note(number, 'game ends where a reply is required', f'{uci}# under {rule}')
                    edges.append((uci, rule, step, 'mate', (), black_place))
                else:
                    self.note(number, 'stalemate', f'{uci} under {rule}')
                    if expect == 'reply':
                        self.note(number, 'game ends where a reply is required', f'{uci} stalemate under {rule}')
                    if expect == 'mate':
                        self.note(number, 'mate stated but not mate', f'{uci} stalemate under {rule}')
                    edges.append((uci, rule, step, 'fail', (), black_place))
                continue
            if expect == 'mate':
                self.note(number, 'mate stated but not mate', f'{uci} under {rule}')
                edges.append((uci, rule, step, 'fail', (), black_place))
                continue
            children = []
            for reply in replies:
                if reply.to_square == nwp:
                    # The note fails this state. The other replies are still followed,
                    # so that their findings are not hidden by this one.
                    self.note(number, 'piece lost', f'{uci} under {rule}, then {reply.uci()}')
                    continue
                reached = make_board(nwk, nwp, reply.to_square, self.piece)
                child_memory = call_selector(self.sel, 'after_reply', reached, token)
                children.append(self.node((nwk, nwp, reply.to_square, child_memory),
                                          (number, uci, reply.uci()), self.depth[number] + 1))
            edges.append((uci, rule, step, 'play', tuple(children), black_place))
        for (rule, step), moves in group_moves.items():
            flags = declarations[(rule, step)]
            label = rule if step is None else f'{rule} step {step}'
            if len(flags) > 1:
                self.note(number, 'inconsistent one-move declaration', label)
            if True in flags and len(moves) > 1:
                self.note(number, 'one-move rule with several moves', f"{label}: {' '.join(sorted(moves))}")

    def lengths(self):
        """Longest line and inherited findings for every node; detects cycles of board and memory.

        The board history is taken first: a third occurrence of a board fails
        the state where that line begins, and with it every start that reaches it.
        """
        if self._lengths is None:
            self.history()
            self._lengths = self._find_lengths()
        return self._lengths

    def _find_lengths(self):
        count = len(self.key)
        length, mask, state = [None] * count, list(self.local), [0] * count
        has_back_edge = False
        for root in range(count):
            if state[root]:
                continue
            stack = [(root, 0, 0)]
            state[root] = 1
            while stack:
                number, at, child_at = stack[-1]
                edges = self.edges[number]
                descended = False
                while at < len(edges):
                    children = edges[at][4]
                    while child_at < len(children):
                        child = children[child_at]
                        child_at += 1
                        if state[child] == 0:
                            stack[-1] = (number, at, child_at)
                            state[child] = 1
                            stack.append((child, 0, 0))
                            descended = True
                            break
                        if state[child] == 1:
                            has_back_edge = True
                            self.note(number, 'cycle of board and memory', f'{edges[at][0]} returns to an earlier state')
                            mask[number] |= self.bit['cycle of board and memory']
                    if descended:
                        break
                    at, child_at = at + 1, 0
                if descended:
                    continue
                stack.pop()
                best, found = 0, mask[number]
                for uci, rule, step, kind, children, _ in edges:
                    if kind == 'mate':
                        best = max(best, 1)
                    elif kind == 'play':
                        for child in children:
                            found |= mask[child]
                            if length[child] is not None:
                                best = max(best, 1 + length[child])
                if best > MAX_MOVES:
                    found |= self.bit[TOO_LONG]
                    self.note(number, TOO_LONG, f'longest line {best}')
                mask[number] = found
                length[number] = None if found & self.fail_mask else best
                state[number] = 2
        if has_back_edge:
            # A back edge may have read its target's mask before that mask was
            # complete. Propagate each new bit to every predecessor.
            parents = [[] for _ in self.key]
            for parent, edges in enumerate(self.edges):
                for edge in edges:
                    for child in edge[4]:
                        parents[child].append(parent)
            todo = deque(i for i, findings in enumerate(mask) if findings)
            while todo:
                child = todo.popleft()
                for parent in parents[child]:
                    if mask[child] & ~mask[parent]:
                        mask[parent] |= mask[child]
                        if mask[parent] & self.fail_mask:
                            length[parent] = None
                        todo.append(parent)
        return length, mask

    def history(self):
        """The board history; marks every state from which a board can occur a third time."""
        return board_history(self)

    def longest_line(self, number, length):
        """One longest line from this node, with the rule of every White move."""
        moves = []
        while True:
            best = None
            for uci, rule, step, kind, children, _ in self.edges[number]:
                label = rule if step is None else f'{rule}({step})'
                if kind == 'mate':
                    candidate = (1, uci, label, None)
                elif kind == 'play' and children and all(length[c] is not None for c in children):
                    child = max(children, key=lambda c: length[c])
                    candidate = (1 + length[child], uci, label, child)
                else:
                    continue
                if best is None or candidate[0] > best[0]:
                    best = candidate
            if best is None:
                return ' '.join(moves)
            _, uci, label, child = best
            if child is None:
                moves.append(f'{len(moves) + 1}. {uci}# {{{label}}}')
                return ' '.join(moves)
            wk, wp, bk, _ = self.key[number]
            reply = chess.Move(bk, self.key[child][2]).uci()
            moves.append(f'{len(moves) + 1}. {uci} {{{label}}} {reply}')
            number = child

    def line_to(self, number):
        """One line of play from a start to this node."""
        steps = []
        while self.parent[number] is not None:
            number, white, black = self.parent[number]
            steps.append(f'{white} {black}')
        wk, wp, bk, memory = self.key[number]
        fen = make_board(wk, wp, bk, self.piece).fen()
        return fen, ' '.join(f'{i + 1}. {s}' for i, s in enumerate(reversed(steps)))


def strongly_connected(vertices, successors):
    """Tarjan's algorithm without recursion; returns the components with more than one vertex."""
    order, low, on_stack, stack, found = {}, {}, set(), [], []
    counter = 0
    for start in vertices:
        if start in order:
            continue
        work = [(start, iter(successors.get(start, ())))]
        order[start] = low[start] = counter
        counter += 1
        stack.append(start)
        on_stack.add(start)
        while work:
            vertex, it = work[-1]
            advanced = False
            for nxt in it:
                if nxt not in order:
                    order[nxt] = low[nxt] = counter
                    counter += 1
                    stack.append(nxt)
                    on_stack.add(nxt)
                    work.append((nxt, iter(successors.get(nxt, ()))))
                    advanced = True
                    break
                if nxt in on_stack:
                    low[vertex] = min(low[vertex], order[nxt])
            if advanced:
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[vertex])
            if low[vertex] == order[vertex]:
                component = []
                while True:
                    item = stack.pop()
                    on_stack.discard(item)
                    component.append(item)
                    if item == vertex:
                        break
                if len(component) > 1:
                    found.append(component)
    return found


def board_history(walk, has_cycle=None):
    """Most occurrences of one board, with the same side to move, on any single line of play.

    A line may meet the same board with different remembered states, so this is
    not the cycle test of Walk.lengths. Boards are first projected without
    memory: a board can recur only inside a strongly connected component of
    that projection. Inside such components the occurrences are followed
    exactly, on the graph of boards with memory.

    Every state from which one board can occur three times on a line is marked
    as failing: Black could claim a draw there. A cycle of board and memory
    gives unboundedly many occurrences and is marked in the same way.

    The result is computed once per walk. `has_cycle` is no longer used.
    """
    if walk._history is None:
        walk._history = _board_history(walk)
    return walk._history


def _board_history(walk):
    # Vertices: ('w', placement) for White to move, ('b', placement) for Black to move.
    successors = defaultdict(set)
    for number, edges in enumerate(walk.edges):
        wk, wp, bk, _ = walk.key[number]
        white = ('w', (wk, wp, bk))
        for uci, rule, step, kind, children, black_place in edges:
            if kind != 'play':
                continue
            black = ('b', black_place)
            successors[white].add(black)
            for child in children:
                successors[black].add(('w', walk.key[child][:3]))
    vertices = set(successors) | {v for targets in successors.values() for v in targets}
    components = strongly_connected(vertices, successors)
    result = {'boards that can recur in the projection without memory': sum(len(c) for c in components),
              'components': len(components), 'white to move': {'most occurrences on one line': 1},
              'black to move': {'most occurrences on one line': 1},
              'states from which a board can occur a third time': 0}
    if not components:
        return result
    component_of = {v: i for i, c in enumerate(components) for v in c}
    # Occurrences: a White occurrence is a node; a Black occurrence is (node, edge number).
    members = defaultdict(list)
    for number, edges in enumerate(walk.edges):
        white = ('w', walk.key[number][:3])
        if white in component_of:
            members[white].append(('w', number))
        for at, edge in enumerate(edges):
            if edge[3] == 'play' and ('b', edge[5]) in component_of:
                members[('b', edge[5])].append(('b', number, at))

    def vertex_of(occurrence):
        if occurrence[0] == 'w':
            return ('w', walk.key[occurrence[1]][:3])
        return ('b', walk.edges[occurrence[1]][occurrence[2]][5])

    def following(occurrence):
        if occurrence[0] == 'w':
            return [('b', occurrence[1], at) for at, edge in enumerate(walk.edges[occurrence[1]]) if edge[3] == 'play']
        return [('w', child) for child in walk.edges[occurrence[1]][occurrence[2]][4]]

    chain, nexts_of, open_items = {}, {}, set()

    def next_same(start):
        """Occurrences of the same board reachable from start without passing another one."""
        vertex, component = vertex_of(start), component_of[vertex_of(start)]
        seen, todo, hits = set(), following(start), set()
        while todo:
            item = todo.pop()
            if item in seen:
                continue
            seen.add(item)
            here = vertex_of(item)
            if component_of.get(here) != component:
                continue
            if here == vertex:
                hits.add(item)
                continue
            todo.extend(following(item))
        return hits

    def longest(start):
        """(occurrences on the longest line from here, next occurrence); infinite on a cycle of board and memory."""
        todo = [start]
        while todo:
            item = todo[-1]
            if item in chain:
                todo.pop()
                continue
            if item not in nexts_of:
                nexts_of[item] = next_same(item)
                open_items.add(item)
            nexts = nexts_of[item]
            missing = [n for n in nexts if n not in chain and n not in open_items]
            if missing:
                todo.extend(missing)
                continue
            # A next occurrence that is still open lies on this very line: the board returns with the same memory.
            counts = {n: chain[n][0] if n in chain else math.inf for n in nexts}
            chain[item] = (1 + max(counts.values(), default=0), max(nexts, key=counts.get, default=None))
            open_items.discard(item)
            todo.pop()
        return chain[start]

    marked = set()
    for vertex, occurrences in members.items():
        side = 'white to move' if vertex[0] == 'w' else 'black to move'
        board = make_board(*vertex[1], walk.piece, white=vertex[0] == 'w').fen()
        for occurrence in occurrences:
            count, _ = longest(occurrence)
            if count >= 3:
                marked.add(occurrence[1])
                walk.note(occurrence[1], THIRD, f'{board} can occur '
                          + ('without limit' if count == math.inf else f'{count} times') + ' on a line from here')
            best = result[side]['most occurrences on one line']
            if best != 'unbounded (cycle of board and memory)' and count > best:
                trail, item = [], occurrence
                while item is not None and item not in trail and len(trail) < 8:
                    trail.append(item)
                    item = chain[item][1]
                fen, line = walk.line_to(trail[0][1])
                memories = [memory_repr(walk.key[t[1]][3]) for t in trail]
                result[side] = {'most occurrences on one line': 'unbounded (cycle of board and memory)'
                                if count == math.inf else count, 'board': board,
                                'line to the first occurrence': f'{fen} {line}'.strip(),
                                'memory at each occurrence (of the White node before it, for Black to move)': memories}
    result['states from which a board can occur a third time'] = len(marked)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--selector', required=True)
    parser.add_argument('--piece', choices=sorted(PIECES), required=True)
    parser.add_argument('--starts')
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--max-states', type=int, default=MAX_STATES,
                        help='stop with a failure beyond this many states (default %(default)s)')
    args = parser.parse_args()
    piece = PIECES[args.piece]
    began = time.time()
    selector = load_selector(args.selector)
    starts = list(read_starts(args.starts, piece) if args.starts else all_starts(piece))
    walk = Walk(selector, piece, args.max_states)
    walk.run(starts)
    walked = time.time()
    length, mask = walk.lengths()
    history = walk.history()
    args.output.mkdir(parents=True, exist_ok=True)
    values = [length[root] for root in walk.roots]
    good = [v for v in values if v is not None]
    complete = bool(values) and len(good) == len(values)
    affected = {name: sum(1 for root in walk.roots if mask[root] & bit) for name, bit in walk.bit.items()}
    witnesses = {}
    for finding, items in walk.witness.items():
        witnesses[finding] = []
        for number, detail in items:
            fen, line = walk.line_to(number)
            wk, wp, bk, memory = walk.key[number]
            witnesses[finding].append({'board': make_board(wk, wp, bk, piece).fen(), 'memory': memory_repr(memory),
                                       'detail': detail, 'start': fen, 'line': line})
    with open(args.output / 'findings.jsonl', 'w') as stream:
        for number, finding, detail in walk.findings:
            fen, line = walk.line_to(number)
            wk, wp, bk, memory = walk.key[number]
            stream.write(json.dumps({'finding': finding, 'failure': finding in FAILURES,
                                     'board': make_board(wk, wp, bk, piece).fen(), 'memory': memory_repr(memory),
                                     'detail': detail, 'start': fen, 'line': line}) + '\n')
    rules = defaultdict(int)
    reached = defaultdict(set)
    for number, edges in enumerate(walk.edges):
        wk, wp, bk, _ = walk.key[number]
        board_moves = reached[(wk, wp, bk)]
        for uci, rule, step, kind, children, _ in edges:
            rules[rule] += 1
            board_moves.add((uci, rule))
    with open(args.output / 'per-start.tsv', 'w') as stream:
        for root, value in zip(walk.roots, values):
            wk, wp, bk, _ = walk.key[root]
            moves = ' '.join(sorted({edge[0] for edge in walk.edges[root]}))
            stream.write(f"{make_board(wk, wp, bk, piece).fen()}\t{'-' if value is None else value}\t{moves}\n")
    with open(args.output / 'reached.tsv', 'w') as stream:
        for place in sorted(reached):
            stream.write(make_board(*place, piece).fen() + '\t'
                         + ' '.join(f'{u}:{r}' for u, r in sorted(reached[place])) + '\n')
    longest_start = longest_line = None
    if complete and good:
        root = walk.roots[values.index(max(good))]
        longest_start = make_board(*walk.key[root][:3], piece).fen()
        longest_line = walk.longest_line(root, length)
    summary = {
        'checker': 'tools/review_checker.py',
        'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'selector': str(args.selector),
        'selector_sha256': hashlib.sha256(Path(args.selector).read_bytes()).hexdigest(),
        'piece': args.piece,
        'starts': len(values),
        'starts that mate under every option and reply': len(good),
        'maximum': max(good) if complete and good else None,
        'sum of longest lines': sum(good) if complete else None,
        'mean': f'{sum(good) / len(good):.9f}' if complete and good else None,
        'a longest start': longest_start,
        'a longest line (UCI moves, rule in braces)': longest_line,
        'states (board with memory, White to move)': len(walk.key),
        'exploration complete': bool(values) and walk.unexamined == 0,
        'states not examined at the state limit': walk.unexamined,
        'findings recorded in findings.jsonl': len(walk.findings),
        'boards reached with White to move': len(reached),
        'options by rule': dict(sorted(rules.items())),
        'starts affected, by failure': {name: affected[name] for name in FAILURES},
        'starts affected, by audit finding': {name: affected[name] for name in AUDITS},
        'witnesses': witnesses,
        'board history': history,
        'seconds': {'walk': round(walked - began, 1), 'total': round(time.time() - began, 1)},
    }
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if k not in ('witnesses', 'options by rule', 'a longest line (UCI moves, rule in braces)')}, indent=2))
    if not values:
        print('No starting positions were supplied.', file=sys.stderr)
    return 0 if complete and not any(affected[name] for name in AUDITS) else 1


if __name__ == '__main__':
    sys.exit(main())
