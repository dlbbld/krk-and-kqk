"""Verify Grok's quarter comparison with concrete successor boards and memory.

Keep the source, comparison and author graph pinned. Walk every pair reached
from fresh roots, preserving the independent original-corner field. Verify
Bellman lengths at every author node; paired transitions then establish the
same L(s) separately at each root, beyond equality of aggregate histograms.
"""
import argparse
from collections import Counter, deque
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import zipfile

SOURCE = 'ce97ad5b379cf8304b9d819f7480d4a0fcae35be77f9ce3d0ef244b3c632ca50'
GRAPH = 'cff7e66ce588ece31f2e3f3f4bc91167fee648659dfcc09ec80dac991409ccf1'
REPORT = 'f3dd7bae9d31f0d415e74fc5622e963c985e5b77365395f03c50604eaeaebc3b'
BUILD = 'cb118d80c3a47924'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def state_key(state):
    nxt = state.get('next')
    if nxt is None:
        return state.get('original_corner'), None
    if nxt['op'] == 'scan':
        op = ('scan', nxt['phase'])
    elif nxt['op'] == 'rule':
        op = ('rule', nxt['rule'])
    else:
        assert nxt['op'] in ['after_B2', 'after_R1']
        op = (nxt['op'],)
    return state.get('original_corner'), op


def state_from(key):
    corner, op = key
    nxt = None if op is None else {'op': op[0]}
    if op and op[0] in ['scan', 'rule']:
        nxt['phase' if op[0] == 'scan' else 'rule'] = op[1]
    return {'original_corner': corner, 'next': nxt}


def normalized(key):
    corner, op = key
    if op is None:
        return 'Proceed(0)'
    if op[0] == 'scan':
        return f'Proceed({op[1]})'
    if op[0] == 'rule':
        return 'Z4:' + corner if op[1] == 'Z4' else ('M' if op[1] == 'M1' else op[1])
    return {'after_B2': 'AfterB2', 'after_R1': 'AfterR1'}[op[0]]


def parse_memory(text):
    assert text.startswith('QueenQuarter(Play { next: ') and text.endswith(' })')
    value = text[len('QueenQuarter(Play { next: '):-3]
    if value.startswith('Z4'):
        corner = int(re.fullmatch(r'Z4 \{ corner: (\d+) \}', value)[1])
        return 'Z4:' + 'abcdefgh'[corner % 8] + str(corner // 8 + 1)
    assert value in ['B1', 'R1', 'L1', 'M', 'AfterB2', 'AfterR1', 'Done'] or re.fullmatch(r'Proceed\([0-5]\)', value)
    return value


def read_graph(folder):
    nodes = []
    with zipfile.ZipFile(folder / 'author-graph.zip') as archive:
        with archive.open('author-graph.tsv') as stream:
            assert hashlib.file_digest(stream, 'sha256').hexdigest() == GRAPH
        with archive.open('author-graph.tsv') as stream:
            for line in io.TextIOWrapper(stream, encoding='utf-8'):
                f = line.rstrip('\r\n').split('\t')
                if f[0] == 'source':
                    assert f[1] == BUILD
                elif f[0] == 'method':
                    assert f[1] == 'KQK quarter-board development draft'
                elif f[0] == 'node':
                    assert int(f[1]) == len(nodes) and f[3] == '0'
                    nodes.append((f[5], parse_memory(f[6]), f[2] == '1', int(f[4]), {}))
                elif f[0] == 'edge':
                    choices = nodes[int(f[1])][4]
                    uci, rule = f[3], f[6].split()[0]
                    key = (uci, rule)
                    replies = choices.setdefault(key, {})
                    reply = None if f[4] == '-' else f[4]
                    assert reply not in replies
                    replies[reply] = None if f[5] == '-' else int(f[5])
    assert len(nodes) == 293128
    assert len({(n[0], n[1]) for n in nodes}) == len(nodes)
    for fen, mem, root, length, choices in nodes:
        assert choices and mem != 'Done'
        values = []
        for replies in choices.values():
            assert replies
            for reply, target in replies.items():
                if target is None:
                    assert reply is None
                    values.append(1)
                else:
                    assert reply is not None and 0 <= target < len(nodes)
                    assert nodes[target][3] < length
                    values.append(1 + nodes[target][3])
        assert length == max(values)
    return nodes


def target_matches(nodes, target, fen, memory):
    assert target is not None and 0 <= target < len(nodes)
    assert nodes[target][0] == fen and nodes[target][1] == normalized(memory)


def walk(k, nodes):
    roots = [i for i, n in enumerate(nodes) if n[2]]
    assert len(roots) == len({nodes[i][0] for i in roots}) == 144508
    assert all(nodes[i][1] == 'Proceed(0)' for i in roots)
    queue = deque((i, (None, None)) for i in roots)
    seen = set(queue)
    covered = set()
    raw_rules = Counter(); extra_rules = Counter(); normal_rules = Counter()
    raw_mates = normal_mates = corner_states = transitions = 0
    while queue:
        i, memory = queue.popleft()
        fen, mem, root, length, choices = nodes[i]
        assert normalized(memory) == mem
        duplicate = i in covered
        covered.add(i)
        corner_states += memory[0] is not None and not mem.startswith('Z4:')
        pos, side = k.parse_fen(fen)
        assert side == 'w'
        candidates = k.select(pos, state_from(memory)).candidates
        mine = {(c.uci, c.rule): c for c in candidates}
        assert len(mine) == len(candidates) and mine.keys() == choices.keys(), (fen, mem)
        for key, c in mine.items():
            rule = key[1]
            raw_rules[rule] += 1
            (extra_rules if duplicate else normal_rules)[rule] += 1
            after = k.apply_move(pos, c.move)
            replies = choices[key]
            if k.is_checkmate(after):
                assert replies == {None: None}
                raw_mates += 1
                normal_mates += not duplicate
                transitions += 1
                continue
            assert not k.is_stalemate(after)
            destinations = k.black_destinations(after)
            by_uci = {k.name(after.black) + k.name(dest): dest for dest in destinations}
            assert by_uci.keys() == replies.keys()
            child_memory = state_key(c.state)
            for reply, dest in by_uci.items():
                assert dest != after.queen
                child_pos = k.apply_black(after, dest)
                assert child_pos is not None
                target = replies[reply]
                target_matches(nodes, target, child_pos.fen(), child_memory)
                pair = (target, child_memory)
                if pair not in seen:
                    seen.add(pair); queue.append(pair)
                transitions += 1
        checked = len(seen) - len(queue)
        if checked % 50000 == 0:
            print('checked paired states', checked, flush=True)
    assert len(covered) == len(nodes) and len(seen) == 294072
    assert len(seen) - len(covered) == 944 and corner_states == 1008
    assert dict(extra_rules) == {'M1': 2040, 'M2': 16}
    assert sum(raw_rules.values()) == 640656 and sum(normal_rules.values()) == 638600
    assert raw_mates == 1128 and normal_mates == 1112
    hist = Counter(nodes[i][3] for i in roots)
    assert max(hist) == 37 and sum(n*v for n, v in hist.items()) == 2244404
    lines = ''.join(f'{nodes[i][0]}\t{nodes[i][3]}\n' for i in sorted(roots, key=lambda i: nodes[i][0]))
    rejected = 0
    for target, fen, memory in [(None, nodes[0][0], (None, None)),
                                (-1, nodes[0][0], (None, None)),
                                (0, 'wrong FEN', (None, None)),
                                (0, nodes[0][0], (None, ('rule', 'R1')))]:
        try:
            target_matches(nodes, target, fen, memory)
        except AssertionError:
            rejected += 1
    assert rejected == 4
    return {'paired_states': len(seen), 'author_nodes_covered': len(covered),
            'paired_edges': transitions, 'corner_carrying_states': corner_states,
            'duplicate_states': 944, 'duplicate_rules': dict(extra_rules),
            'normal_rule_counts': dict(normal_rules), 'raw_rule_counts': dict(raw_rules),
            'raw_mates': raw_mates, 'normal_mates': normal_mates,
            'histogram': dict(sorted(hist.items())), 'each_root_L_equal_by_paired_transitions': True,
            'per_start_L_rows_sha256_utf8_lf': hashlib.sha256(lines.encode()).hexdigest(),
            'invalid_target_controls_rejected': rejected}


def probe(k, executable):
    output = subprocess.check_output([str(executable)], text=True)
    finals = {}; routes = 0; outcomes = {}
    for line in output.splitlines():
        f = line.split('\t')
        if f[0] == 'source':
            assert f[1] == BUILD
        elif f[0] in ['F', 'R']:
            w, q, b = map(int, f[1:4])
            pos = k.Position((w%8, w//8), (q%8, q//8), (b%8, b//8))
            if f[0] == 'F':
                fin = k.final_info(pos)
                assert fin is not None
                ours = [point[0] + 8*point[1] for point in [fin.lock, fin.support, fin.mate]]
                assert ours == list(map(int, f[4:]))
                finals[pos.fen()] = ours
            else:
                moves = k.rule_R3(pos, k.empty_state())
                mask = sum(1 << (c.move.to[0] + 8*c.move.to[1]) for c in moves)
                assert mask == int(f[4], 16)
                routes += 1
        else:
            outcomes[f[0]] = f[1:]
    legal = final_count = 0
    for w in range(64):
        for q in range(64):
            for b in range(64):
                if len({w, q, b}) < 3:
                    continue
                pos = k.Position((w%8, w//8), (q%8, q//8), (b%8, b//8))
                if k.chebyshev(pos.white, pos.black) <= 1 or k.black_in_check(pos):
                    continue
                legal += 1
                fin = k.final_info(pos)
                assert (fin is not None) == (pos.fen() in finals)
                final_count += fin is not None
    assert legal == 144508 and final_count == 896 and routes == 61824
    assert outcomes == {'L1': ['0'], 'P3': ['false', '0']}
    fen = '8/8/8/8/8/8/4Q3/K5k1 w - - 0 1'
    pos, _ = k.parse_fen(fen)
    decision = k.select(pos, {'original_corner': None, 'next': {'op': 'rule', 'rule': 'L1'}})
    assert {(c.uci, c.rule) for c in decision.candidates} == {('a1b1', 'L3'), ('a1b2', 'L3')}
    blocked, _ = k.parse_fen('8/8/8/8/k1K1Q3/8/8/8 w - - 0 1')
    assert k.entry(3, blocked)[0]
    assert not k.select(blocked, {'original_corner': None, 'next': {'op': 'scan', 'phase': 3}}).candidates
    return {'final_cage_domain': legal, 'final_cages_equal': final_count,
            'two_target_route_filters_equal': routes, 'injected_continuations': outcomes,
            'probe_stdout_sha256_utf8_lf': hashlib.sha256(output.encode()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, required=True)
    parser.add_argument('--probe', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    started = time.time()
    repo = Path(__file__).resolve().parents[2]
    base = repo / 'decisions/evidence/kqk-quarter-independent-2026-10-21'
    source = base / 'grok-stage2/kqk.py'
    assert digest(source) == SOURCE
    spec = importlib.util.spec_from_file_location('grok_quarter_frozen_comparison', source)
    k = importlib.util.module_from_spec(spec); sys.modules[spec.name] = k
    spec.loader.exec_module(k)
    report = base / 'grok-stage3/compare-report.json'
    assert digest(report) == REPORT
    expected = json.loads(report.read_text())
    assert subprocess.check_output([str(args.exe), '--quarter', 'build-id'], text=True).strip() == BUILD
    with tempfile.TemporaryDirectory(prefix='kqk-quarter-graph-') as tmp:
        graph = Path(tmp) / 'graph.tsv'
        with graph.open('wb') as out:
            subprocess.run([str(args.exe), '--quarter', 'graph'], stdout=out, check=True)
        assert digest(graph) == GRAPH
    nodes = read_graph(base / 'grok-stage3')
    assert not any(n[0] == '8/8/8/8/8/8/4Q3/K5k1 w - - 0 1' and n[1] == 'L1' for n in nodes)
    assert not any(n[0] == '8/8/8/8/k1K1Q3/8/8/8 w - - 0 1' and n[1] == 'Proceed(3)' for n in nodes)
    result = walk(k, nodes)
    assert result['raw_rule_counts'] == expected['independent_rule_choices']
    assert result['normal_rule_counts'] == expected['author_rule_choices']
    assert {str(n): v for n, v in result['histogram'].items()} == expected['author_histogram']
    result['direct_library_probes'] = probe(k, args.probe)
    result.update({'graph_sha256_raw': GRAPH, 'source_sha256_raw': SOURCE,
                   'build_id': BUILD, 'fresh_native_author_graph_matches': True,
                   'author_exe_sha256_raw': digest(args.exe), 'probe_exe_sha256_raw': digest(args.probe),
                   'checker_sha256_raw': digest(Path(__file__)),
                   'checker_commit': subprocess.check_output(['git', 'log', '-1', '--format=%H', '--',
                       str(Path(__file__).relative_to(repo))], cwd=repo, text=True).strip(),
                   'elapsed_seconds': round(time.time()-started, 3),
                   'full_draw_history_remeasured': False, 'new_blind_review': False})
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
    print('All reached transitions, lengths and scoped probes agree; saved', args.output)


if __name__ == '__main__':
    main()
