"""Code-aware paired trace comparison, pinned to candidate 6255fe1 / c3c95484962c1848.

The independent controller is never reconstructed from author memory. Actual
initialize_state/advance_after_move results flow through a product-graph walk.
Only equivalent default scans and a forced, zero-ply direction choice are
normalized. Distinct move/memory alternatives remain separate.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque
from dataclasses import asdict, dataclass, field, replace
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import time

CANDIDATE = '6255fe187a0732a7cf51142f736231f7d09d9383'
AUTHOR_ID = 'c3c95484962c1848'
AUTHOR_BINARY = 'e977cb955ae2ef328be6f05eeee4a670c975e1f053271d2470b970cd94c732ad'
SELECTORS = {
    'revised': ('selector_revised.py', 'a97e9beec858204f8756dfb8ec3a15cbef1f566e0eeb9094f867c14af1ec2a47'),
    'original': ('selector.py', '88e995a6332f1c48af22c743712a0e9451f85731ca3b33a7d196cac9ff1a1ea4'),
}
INSTRUCTIONS = 'ef657f657acda977c252396d5537e5a15bd202da9ed5aa2f609126884d09fc0c'
chess = None


def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        while block := stream.read(1024 * 1024):
            h.update(block)
    return h.hexdigest()


def board_key(board):
    return board.board_fen() + (' w' if board.turn else ' b')


def state_tuple(state):
    return (state.phase, state.direction, state.next_rule, state.proceed_to_phase)


def sole_direction(board):
    wk, bk = board.king(chess.WHITE), board.king(chess.BLACK)
    rooks = list(board.pieces(chess.ROOK, chess.WHITE))
    if wk is None or bk is None or len(rooks) != 1:
        raise ValueError('KRK material missing')
    rook = rooks[0]
    rank = (wk // 8 - rook // 8) * (bk // 8 - rook // 8) < 0
    file = (wk % 8 - rook % 8) * (bk % 8 - rook % 8) < 0
    if not rank and not file:
        raise ValueError('phase two without a half cage')
    return 'rank' if rank and not file else 'file' if file and not rank else 'either'


def independent_memory(state, board):
    if state.proceed_to_phase is not None:
        raise ValueError('pending phase transition survived Black reply')
    if state.phase == 1:
        if state.direction is not None or state.next_rule not in (None, '1.0', '1.1'):
            raise ValueError('invalid phase-one continuation')
        return 'build1' if state.next_rule == '1.1' else 'build0'
    if state.phase == 2:
        if state.direction is None:
            if state.next_rule is not None:
                raise ValueError('undecided axis with named directional continuation')
            return 'reduce:' + sole_direction(board)
        if state.direction not in ('rank', 'file'):
            raise ValueError('unknown direction')
        expected = '2.R1' if state.direction == 'rank' else '2.F1'
        if state.next_rule not in (None, expected):
            raise ValueError('wrong named directional continuation: ' + str(state.next_rule))
        return 'reduce:' + state.direction
    raise ValueError('unknown independent phase')


def author_memory(text, board):
    match = re.fullmatch(r'Half\(Play \{ axis: (None|Some\((Rank|File)\)), optimized: false, phase: (Build|BuildFromB1|Reduce) \}\)', text)
    if not match:
        raise ValueError('unknown/optimized author memory: ' + text)
    axis, phase = match[2], match[3]
    if phase != 'Reduce':
        if axis is not None:
            raise ValueError('build memory unexpectedly has an axis')
        return 'build1' if phase == 'BuildFromB1' else 'build0'
    return 'reduce:' + (axis.lower() if axis else sole_direction(board))


@dataclass(slots=True)
class Edge:
    choice: int
    white: str
    black: str
    target: int | None
    label: str


@dataclass(slots=True)
class Node:
    fen: str
    memory: str
    root: bool = False
    failed: bool = False
    value: int | None = None
    edges: list = field(default_factory=list)


def read_graph(binary):
    process = subprocess.Popen([str(binary), '--half', 'graph'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    nodes, digest, source = {}, hashlib.sha256(), None
    for raw in process.stdout:
        digest.update(raw)
        parts = raw.decode('utf-8').rstrip('\r\n').split('\t')
        if parts[0] == 'source':
            source = parts[1]
        elif parts[0] == 'method':
            if parts[1] != 'KRK half-board':
                raise ValueError('wrong author method')
        elif parts[0] == 'node':
            index = int(parts[1])
            if index in nodes:
                raise ValueError('duplicate author node')
            nodes[index] = Node(sys.intern(parts[5]), sys.intern(parts[6]), parts[2] == '1', parts[3] == '1', None if parts[4] == '-' else int(parts[4]))
        elif parts[0] == 'edge':
            nodes[int(parts[1])].edges.append(Edge(int(parts[2]), sys.intern(parts[3]), sys.intern(parts[4]), None if parts[5] == '-' else int(parts[5]), sys.intern(parts[6])))
        elif parts != ['']:
            raise ValueError('unrecognized author graph row')
    errors = process.stderr.read().decode('utf-8', 'replace')
    if process.wait() != 0:
        raise RuntimeError('author graph process failed: ' + errors)
    if source != AUTHOR_ID:
        raise ValueError('author graph identity mismatch')
    if any(edge.target is not None and edge.target not in nodes for node in nodes.values() for edge in node.edges):
        raise ValueError('unresolved author successor node')
    return nodes, digest.hexdigest()


class PairComparator:
    def __init__(self, nodes, controller, titles, writer=None):
        self.nodes, self.controller, self.titles = nodes, controller, titles
        self.writer = writer or (lambda row: None)
        self.counts, self.mismatches = Counter(), Counter()

    def issue(self, issues, kind, **details):
        issues.append({'kind': kind, **details})

    def safe_memory(self, state, board, issues, side):
        try:
            return independent_memory(state, board) if side == 'independent' else author_memory(state, board)
        except Exception as error:
            self.issue(issues, side + '_memory_invalid', message=str(error))
            return 'INVALID:' + side + ':' + str(error)

    def describe_author(self, board, node, issues):
        groups = {}
        for edge in node.edges:
            groups.setdefault(edge.choice, []).append(edge)
        result = []
        for index, edges in groups.items():
            first = edges[0]
            if any(e.white != first.white or e.label != first.label for e in edges):
                self.issue(issues, 'author_choice_inconsistent', choice=index)
            rule = first.label.split()[0]
            if self.titles.get(rule) != first.label:
                self.issue(issues, 'author_rule_title_mismatch', rule=rule, label=first.label)
            item = {'index': index, 'move': first.white, 'rule': rule, 'label': first.label, 'replies': [], 'terminal': False, '_edges': edges}
            move = chess.Move.from_uci(first.white)
            after = board.copy(stack=False)
            if move not in after.legal_moves:
                self.issue(issues, 'author_illegal_white_move', move=first.white)
                item['_signature'] = ('ILLEGAL_AUTHOR', index)
                result.append(item)
                continue
            after.push(move)
            item['black_fen'] = after.fen()
            item['terminal'] = after.is_checkmate()
            legal = {m.uci() for m in after.legal_moves}
            actual = [e.black for e in edges if e.black != '-']
            if item['terminal']:
                if len(edges) != 1 or first.black != '-' or first.target is not None:
                    self.issue(issues, 'author_bad_mate_edge', move=first.white)
            else:
                for missing in sorted(legal - set(actual)):
                    self.issue(issues, 'missing_black_reply', move=first.white, reply=missing)
                for extra in sorted(set(actual) - legal):
                    self.issue(issues, 'extra_black_reply', move=first.white, reply=extra)
                if len(actual) != len(set(actual)):
                    self.issue(issues, 'duplicate_black_reply', move=first.white)
                if not legal:
                    self.issue(issues, 'author_nonmate_terminal', move=first.white)
            memories = set()
            for edge in edges:
                if edge.black == '-':
                    if not item['terminal']:
                        self.issue(issues, 'author_false_terminal', move=first.white)
                    continue
                if edge.black not in legal or edge.target is None or edge.target not in self.nodes:
                    self.issue(issues, 'author_missing_or_invalid_target', move=first.white, reply=edge.black)
                    continue
                child_board = after.copy(stack=False)
                child_board.push_uci(edge.black)
                child = self.nodes[edge.target]
                if board_key(child_board) != board_key(chess.Board(child.fen)):
                    self.issue(issues, 'successor_board_mismatch', move=first.white, reply=edge.black, target=edge.target)
                canonical = self.safe_memory(child.memory, child_board, issues, 'author')
                memories.add(child.memory)
                item['replies'].append({'move': edge.black, 'target': edge.target, 'memory': child.memory, 'canonical': canonical, 'fen': child_board.fen()})
            # The committed exporter carries choice.memory unchanged over Black's
            # replies (measurement.rs:320-325). Check that invariant, not infer it.
            if len(memories) > 1:
                self.issue(issues, 'author_after_white_memory_inconsistent', choice=index)
            item['after_white_memory'] = next(iter(memories)) if memories else 'TerminalNoSuccessor' if item['terminal'] else None
            item['_signature'] = (first.white, rule, item['terminal'], tuple(sorted((r['move'], r['canonical']) for r in item['replies'])))
            result.append(item)
        return result

    def describe_independent(self, board, state, issues):
        try:
            candidates = self.controller.select_candidates(board.copy(stack=False), state)
        except Exception as error:
            self.issue(issues, 'independent_candidate_exception', message=str(error), rule=getattr(error, 'rule', None))
            return []
        if not candidates:
            self.issue(issues, 'independent_no_candidate')
        result = []
        for index, candidate in enumerate(candidates):
            item = {'index': index, 'move': candidate.move.uci(), 'rule': candidate.rule, 'next_memory': asdict(candidate.next_state), 'replies': [], 'terminal': False, '_candidate': candidate}
            after = board.copy(stack=False)
            if candidate.move not in after.legal_moves:
                self.issue(issues, 'independent_illegal_white_move', move=item['move'])
                item['_signature'] = ('ILLEGAL_INDEPENDENT', index)
                result.append(item)
                continue
            after.push(candidate.move)
            item['black_fen'], item['terminal'] = after.fen(), after.is_checkmate()
            if not item['terminal'] and not list(after.legal_moves):
                self.issue(issues, 'independent_nonmate_terminal', move=item['move'])
            for reply in after.legal_moves:
                child_board = after.copy(stack=False)
                child_board.push(reply)
                try:
                    # API convention is the position BEFORE White's move.
                    next_state = self.controller.advance_after_move(board.copy(stack=False), candidate, reply)
                    canonical = self.safe_memory(next_state, child_board, issues, 'independent')
                except Exception as error:
                    self.issue(issues, 'independent_advance_exception', move=item['move'], reply=reply.uci(), message=str(error))
                    next_state, canonical = None, 'INVALID:advance'
                if not child_board.pieces(chess.ROOK, chess.WHITE):
                    self.issue(issues, 'independent_rook_loss', move=item['move'], reply=reply.uci())
                item['replies'].append({'move': reply.uci(), 'memory': asdict(next_state) if next_state else None, 'canonical': canonical, 'fen': child_board.fen(), '_state': next_state})
            item['_signature'] = (item['move'], candidate.rule, item['terminal'], tuple(sorted((r['move'], r['canonical']) for r in item['replies'])))
            result.append(item)
        return result

    @staticmethod
    def public(value):
        if isinstance(value, dict):
            return {k: PairComparator.public(v) for k, v in value.items() if not k.startswith('_')}
        if isinstance(value, list):
            return [PairComparator.public(v) for v in value]
        return value

    def inspect_pair(self, index, state, pair_id=0, is_initial=False):
        node, issues, children = self.nodes[index], [], []
        board = chess.Board(node.fen)
        self.counts['white_pairs'] += 1
        self.counts['candidate_set_comparisons'] += 1
        if is_initial:
            self.counts['root_initial_memory_comparisons'] += 1
        if node.failed:
            self.issue(issues, 'author_failed_state')
        auth_mem = self.safe_memory(node.memory, board, issues, 'author')
        ind_mem = self.safe_memory(state, board, issues, 'independent')
        if auth_mem != ind_mem:
            self.issue(issues, 'current_memory_mismatch', author=auth_mem, independent=ind_mem)
        author = self.describe_author(board, node, issues)
        independent = self.describe_independent(board, state, issues)
        self.counts['raw_author_candidates'] += len(author)
        self.counts['raw_independent_candidates'] += len(independent)
        author_moves, independent_moves = {c['move'] for c in author}, {c['move'] for c in independent}
        for move in sorted(author_moves - independent_moves):
            self.issue(issues, 'missing_white_move', move=move)
        for move in sorted(independent_moves - author_moves):
            self.issue(issues, 'extra_white_move', move=move)
        for move in author_moves & independent_moves:
            ar = {c['rule'] for c in author if c['move'] == move}
            ir = {c['rule'] for c in independent if c['move'] == move}
            self.counts['selecting_rule_comparisons'] += 1
            if ar != ir:
                self.issue(issues, 'selecting_rule_mismatch', move=move, author=sorted(ar), independent=sorted(ir))

        by_author, by_independent = {}, {}
        for item in author:
            by_author.setdefault(item['_signature'], []).append(item)
        for item in independent:
            by_independent.setdefault(item['_signature'], []).append(item)
        for signature in by_author.keys() - by_independent.keys():
            self.issue(issues, 'missing_candidate_context', signature=signature)
        for signature in by_independent.keys() - by_author.keys():
            self.issue(issues, 'extra_candidate_context', signature=signature)

        for signature in by_author.keys() & by_independent.keys():
            # Identical semantic duplicates can be coalesced for set equality;
            # every actual raw memory alternative still enters the pair walk.
            for ac in by_author[signature]:
                for ic in by_independent[signature]:
                    self.counts['black_pairs'] += 1
                    black_id = f'{pair_id}:b:{ac["index"]}:{ic["index"]}'
                    author_replies = {r['move']: r for r in ac['replies']}
                    independent_replies = {r['move']: r for r in ic['replies']}
                    successors = []
                    for reply in sorted(author_replies):
                        ar, ir = author_replies[reply], independent_replies[reply]
                        self.counts['black_reply_comparisons'] += 1
                        self.counts['successor_memory_comparisons'] += 1
                        children.append((ar['target'], ir['_state'], ic['move'], reply))
                        successors.append({'black_move': reply, 'author_target': ar['target'], 'author_memory': ar['memory'], 'independent_memory': ir['memory'], 'normalized_memory': ar['canonical'], 'matched': ar['canonical'] == ir['canonical']})
                    if ac['terminal']:
                        self.counts['terminal_black_pairs'] += 1
                    self.writer({'pair_id': black_id, 'parent_white_pair': pair_id, 'fen': ac['black_fen'], 'turn': 'b', 'white_move': ac['move'], 'selecting_rule': ac['rule'], 'author_memory': ac['after_white_memory'], 'independent_memory': ic['next_memory'], 'terminal_mate': ac['terminal'], 'author_replies': sorted(author_replies), 'independent_replies': sorted(independent_replies), 'successors': successors, 'matched': True})

        # Unmatched contexts are reported, not repaired or followed by adopting
        # the other controller's move. A divergence verdict needs no such repair.
        self.counts['unpaired_author_contexts'] += sum(len(v) for k, v in by_author.items() if k not in by_independent)
        self.counts['unpaired_independent_contexts'] += sum(len(v) for k, v in by_independent.items() if k not in by_author)
        row = {'pair_id': pair_id, 'author_state_id': index, 'fen': node.fen, 'turn': 'w', 'is_initial': is_initial, 'author_memory': node.memory, 'independent_memory': asdict(state), 'normalized_author_memory': auth_mem, 'normalized_independent_memory': ind_mem, 'author_candidates': self.public(author), 'independent_candidates': self.public(independent), 'mismatches': issues, 'matched': not issues}
        for issue in issues:
            self.mismatches[issue['kind']] += 1
        self.writer(row)
        return row, children

    def walk(self, roots, expected_roots, expected_lengths=None, limit=None):
        root_boards = {board_key(chess.Board(self.nodes[i].fen)): i for i in roots}
        if len(root_boards) != len(roots) or set(root_boards) != set(expected_roots):
            raise ValueError('author root universe differs from frozen independent universe')
        queue, known, author_covered = deque(), {}, set()
        for index in roots:
            board = chess.Board(self.nodes[index].fen)
            state = self.controller.initialize_state(board.copy(stack=False))
            key = (index, state_tuple(state))
            known[key] = len(known)
            queue.append((index, state, True))
            if expected_lengths is not None:
                self.counts['root_longest_comparisons'] += 1
                if self.nodes[index].value != expected_lengths[board_key(board)]:
                    self.mismatches['root_longest_mismatch'] += 1
                    self.writer({'turn': 'root_statistic', 'fen': board.fen(), 'matched': False, 'author_longest': self.nodes[index].value, 'independent_longest': expected_lengths[board_key(board)]})
        processed = 0
        while queue:
            index, state, initial = queue.popleft()
            pair_id = known[(index, state_tuple(state))]
            row, successors = self.inspect_pair(index, state, pair_id, initial)
            author_covered.add(index)
            for child, next_state, white, black in successors:
                key = (child, state_tuple(next_state))
                if key not in known:
                    known[key] = len(known)
                    queue.append((child, next_state, False))
            processed += 1
            if processed % 25000 == 0:
                print(json.dumps({'white_pairs_processed': processed, 'queued': len(queue), 'author_states_covered': len(author_covered), 'mismatches': dict(self.mismatches)}), flush=True)
            if limit is not None and processed >= limit:
                break
        exhausted = not queue
        return {'queue_exhausted': exhausted, 'roots': len(roots), 'known_white_pairs': len(known), 'author_states_covered': len(author_covered), 'author_states_total': len(self.nodes), 'all_author_states_covered': len(author_covered) == len(self.nodes), 'counts': dict(self.counts), 'mismatch_counts': dict(self.mismatches), 'complete_equivalence': exhausted and len(author_covered) == len(self.nodes) and not self.mismatches}


RULE_TITLES = {
    '1.0': '1.0 Stalemate trap', '1.1': '1.1 Half cage now',
    '1.2': '1.2 Enter an empty edge line', '1.3': '1.3 Go to a corner',
    '1.4': '1.4 Go to another corner',
    **{f'2.{axis}{n}': f'2.{axis}{n} {title}' for axis in ('R', 'F')
       for n, title in enumerate(('', 'Tighten the half cage',
                                  'Tightening square attacked', 'Evade rook',
                                  'Check', 'King approach', 'Wait')) if n},
}


def load_controller(work, mode):
    name, digest = SELECTORS[mode]
    if file_hash(work / name) != digest:
        raise ValueError('independent source identity mismatch')
    spec = importlib.util.spec_from_file_location('paired_selector_' + mode, work / name)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_roots(path):
    opener = gzip.open if path.suffix == '.gz' else open
    lengths = {}
    with opener(path, 'rt', encoding='utf-8') as stream:
        header = json.loads(next(stream))
        if header['source_hashes']['selector_revised.py'] != SELECTORS['revised'][1] or header['source_hashes']['instructions.md'] != INSTRUCTIONS:
            raise ValueError('wrong independent measurement provenance')
        for line in stream:
            row = json.loads(line)
            board = chess.Board(row['start_fen'])
            key = board_key(board)
            if key in lengths or not board.is_valid() or board.turn != chess.WHITE:
                raise ValueError('duplicate/invalid independent root')
            if not row['is_success'] or not isinstance(row['longest_line'], int):
                raise ValueError('not the completed successful independent result')
            lengths[key] = row['longest_line']
    if len(lengths) != 175168 or sum(lengths.values()) != 3851008 or max(lengths.values()) != 47:
        raise ValueError('independent frozen result totals differ')
    return lengths


def controls(controller):
    """Synthetic ordinary-chess fixtures exercise the comparator, not KRK rules."""
    from types import SimpleNamespace
    from copy import deepcopy
    State, Candidate = controller.MethodState, controller.Candidate
    build0 = 'Half(Play { axis: None, optimized: false, phase: Build })'
    build1 = 'Half(Play { axis: None, optimized: false, phase: BuildFromB1 })'
    rank = 'Half(Play { axis: Some(Rank), optimized: false, phase: Reduce })'
    titles = {**RULE_TITLES, 'prepare': 'prepare prepare', 'mate': 'mate mate'}
    passed = []

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        passed.append(name)

    # Two actual chess plies followed by mate. Every Black reply is represented.
    b = chess.Board('8/k1K5/6R1/8/8/8/8/8 w - - 0 1')
    after = b.copy(); after.push_uci('g6h6')
    check('fixture_has_one_black_reply', [m.uci() for m in after.legal_moves] == ['a7a8'])
    after.push_uci('a7a8')
    mate = after.copy(); mate.push_uci('h6a6')
    check('fixture_finishes_in_mate', mate.is_checkmate())
    nodes = {0: Node(b.fen(), build0, True, value=2, edges=[Edge(0, 'g6h6', 'a7a8', 1, 'prepare prepare')]),
             1: Node(after.fen(), build1, value=1, edges=[Edge(0, 'h6a6', '-', None, 'mate mate')])}

    def select(board, state):
        if board_key(board) == board_key(b):
            return [Candidate(chess.Move.from_uci('g6h6'), 'prepare', State(1, next_rule='1.1'))]
        if state != State(1, next_rule='1.1'):
            raise AssertionError('actual successor memory was not propagated')
        return [Candidate(chess.Move.from_uci('h6a6'), 'mate', State(1, next_rule='1.1'), True)]

    def advance(board, candidate, reply):
        if board_key(board) != board_key(b) or board.turn != chess.WHITE:
            raise AssertionError('advance API received a post-White board')
        return candidate.next_state

    fake = SimpleNamespace(initialize_state=lambda board: State(1, next_rule='1.0'), select_candidates=select, advance_after_move=advance)
    c = PairComparator(nodes, fake, titles)
    result = c.walk([0], {board_key(b)}, {board_key(b): 2})
    check('actual_initialization_and_advancement', result['complete_equivalence'])
    check('black_states_and_terminal_states_counted', c.counts['black_pairs'] == 2 and c.counts['black_reply_comparisons'] == 1 and c.counts['terminal_black_pairs'] == 1)
    limited = PairComparator(nodes, fake, titles).walk([0], {board_key(b)}, limit=1)
    check('bounded_walk_never_certifies_complete', not limited['complete_equivalence'])
    c = PairComparator(nodes, fake, titles)
    result = c.walk([0], {board_key(b)}, {board_key(b): 1})
    check('equal_moves_wrong_root_length_detected', c.mismatches['root_longest_mismatch'] == 1 and not result['complete_equivalence'])
    wrong_init = SimpleNamespace(**{**vars(fake), 'initialize_state': lambda board: State(1, next_rule='1.1')})
    c = PairComparator(nodes, wrong_init, titles); c.walk([0], {board_key(b)})
    check('wrong_initial_memory_detected', c.mismatches['current_memory_mismatch'] == 1)

    def root_issue(changed_nodes=None, changed_select=None):
        f = SimpleNamespace(**{**vars(fake), 'select_candidates': changed_select or select})
        c = PairComparator(changed_nodes or nodes, f, titles)
        row, _ = c.inspect_pair(0, State(1, next_rule='1.0'))
        return {i['kind'] for i in row['mismatches']}

    check('missing_white_candidate_detected', 'missing_white_move' in root_issue(changed_select=lambda *_: []))
    check('wrong_label_same_move_detected', 'selecting_rule_mismatch' in root_issue(changed_select=lambda *_: [Candidate(chess.Move.from_uci('g6h6'), 'mate', State(1, next_rule='1.1'))]))
    check('equal_length_different_move_detected', 'extra_white_move' in root_issue(changed_select=lambda *_: [Candidate(chess.Move.from_uci('g6f6'), 'prepare', State(1, next_rule='1.1'))]))
    check('same_move_distinct_successor_memory_not_collapsed', 'extra_candidate_context' in root_issue(changed_select=lambda board, state: select(board, state) + [Candidate(chess.Move.from_uci('g6h6'), 'prepare', State(1, next_rule='1.0'))]))
    check('wrong_named_continuation_rejected', 'independent_memory_invalid' in root_issue(changed_select=lambda *_: [Candidate(chess.Move.from_uci('g6h6'), 'prepare', State(2, 'rank', '2.R2'))]))
    changed = deepcopy(nodes); changed[1].fen = b.fen()
    check('wrong_successor_board_detected', 'successor_board_mismatch' in root_issue(changed))
    changed = deepcopy(nodes); changed[1].memory = 'Unknown'
    check('unknown_successor_memory_rejected', 'author_memory_invalid' in root_issue(changed))
    changed = deepcopy(nodes); changed[0].edges[0].target = None
    check('null_target_after_black_is_failure_not_mate', 'author_missing_or_invalid_target' in root_issue(changed))

    # Omit one real legal reply while retaining the same White move and label.
    multi = chess.Board('8/8/8/4k3/8/8/8/R3K3 w - - 0 1')
    m_after = multi.copy(); m_after.push_uci('a1a4')
    ms = {0: Node(multi.fen(), build0)}
    for i, reply in enumerate(m_after.legal_moves, 1):
        child = m_after.copy(); child.push(reply)
        ms[i] = Node(child.fen(), build1)
        ms[0].edges.append(Edge(0, 'a1a4', reply.uci(), i, 'prepare prepare'))
    check('multi_reply_fixture', len(ms[0].edges) > 1)
    mf = SimpleNamespace(select_candidates=lambda *_: [Candidate(chess.Move.from_uci('a1a4'), 'prepare', State(1, next_rule='1.1'))], advance_after_move=lambda board, candidate, reply: candidate.next_state)
    baseline, _ = PairComparator(ms, mf, titles).inspect_pair(0, State(1, next_rule='1.0'))
    check('multi_reply_baseline', baseline['matched'])
    ms[0].edges.pop()
    row, _ = PairComparator(ms, mf, titles).inspect_pair(0, State(1, next_rule='1.0'))
    check('omitted_black_reply_detected', any(i['kind'] == 'missing_black_reply' for i in row['mismatches']))

    # Exercise the real independent selector at an unambiguous mating root.
    actual = chess.Board('4k3/R7/4K3/8/8/8/8/8 w - - 0 1')
    real_nodes = {0: Node(actual.fen(), rank, True, value=1, edges=[Edge(0, 'a7a8', '-', None, RULE_TITLES['2.R4'])])}
    real = PairComparator(real_nodes, controller, RULE_TITLES).walk([0], {board_key(actual)}, {board_key(actual): 1})
    check('real_selector_mate_and_forced_axis_normalization', real['complete_equivalence'])
    return {'passed': len(passed), 'failed': 0, 'controls': passed}


def main():
    global chess
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, default=Path('/work'))
    parser.add_argument('--mode', choices=SELECTORS, default='revised')
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--full', action='store_true')
    parser.add_argument('--limit', type=int)
    parser.add_argument('--roots', type=Path, help='Frozen complete independent JSONL, optionally gzip')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--all-states', action='store_true', help='Emit every pair instead of only mismatches')
    args = parser.parse_args()
    if args.controls == args.full or (args.full and args.roots is None):
        parser.error('choose --controls, or --full with --roots')
    sys.path.insert(0, str(args.work))
    import chess as chess_module
    chess = chess_module
    controller = load_controller(args.work, args.mode)
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.time()
    identity = {'candidate_commit': CANDIDATE, 'author_runtime_source': AUTHOR_ID,
                'mode': args.mode, 'selector_sha256_raw': SELECTORS[args.mode][1],
                'checker_sha256_raw': file_hash(Path(__file__)), 'checker_line_endings': 'LF',
                'coordinator_technical_instrumentation': True, 'independent_AI_reviewer': False}
    if args.controls:
        result = {**identity, **controls(controller)}
        (args.output / 'controls.json').write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps(result), flush=True)
        return
    if file_hash(args.work / 'instructions.md') != INSTRUCTIONS or file_hash(args.work / 'author-krk-daniel') != AUTHOR_BINARY:
        raise ValueError('frozen author binary/instruction identity differs')
    build = subprocess.check_output([str(args.work / 'author-krk-daniel'), 'build-id'], text=True).strip()
    if build != AUTHOR_ID:
        raise ValueError('actual author build-id differs: ' + build)
    lengths = load_roots(args.roots)
    nodes, graph_hash = read_graph(args.work / 'author-krk-daniel')
    roots = [i for i, n in nodes.items() if n.root]
    rows_written, state_digest = 0, hashlib.sha256()
    output_file = args.output / 'comparison-states.jsonl'
    with output_file.open('wb') as stream:
        def writer(row):
            nonlocal rows_written
            if args.all_states or not row.get('matched', False):
                raw = (json.dumps(row, sort_keys=True, separators=(',', ':')) + '\n').encode()
                stream.write(raw); state_digest.update(raw); rows_written += 1
        comparator = PairComparator(nodes, controller, RULE_TITLES, writer)
        result = comparator.walk(roots, lengths, lengths if args.mode == 'revised' else None, args.limit)
    command = [sys.executable, str(Path(__file__).resolve()), '--work', str(args.work), '--mode', args.mode, '--full', '--roots', str(args.roots), '--output', str(args.output) + '-all-states', '--all-states']
    if args.limit is not None:
        command.extend(['--limit', str(args.limit)])
    result.update(identity)
    result.update({'author_binary_sha256_raw': AUTHOR_BINARY, 'graph_sha256_raw': graph_hash,
                   'independent_measurement_sha256_raw': file_hash(args.roots),
                   'all_legal_roots_checked': result['roots'] == len(lengths),
                   'states_output_policy': 'all paired states' if args.all_states else 'every mismatch; matched states counted but omitted',
                   'states_rows': rows_written, 'states_sha256_raw': state_digest.hexdigest(),
                   'regenerate_all_states_argv': command,
                   'normalization': 'default scan = named first rule; undecided direction = forced sole cage; no other memory erased',
                   'black_memory_comparison': 'raw pending states retained; exact legal reply set and canonical actual post-reply memory compared',
                   'divergence_scope': 'all roots; only matching candidate contexts are paired further; unmatched branches are retained as differences, never repaired',
                   'per_root_length_comparison': 'complete revised independent result' if args.mode == 'revised' else 'not available for failed original selector; revised lengths NOT used',
                   'elapsed_seconds': time.time() - started})
    (args.output / 'comparison-summary.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
