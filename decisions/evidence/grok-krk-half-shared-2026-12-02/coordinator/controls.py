#!/usr/bin/env python3
"""Controls of the coordinator's gates and of the driver's control flow. No reviewer account, no network, no chess.

Part one runs gates.py on deliberately faulty results. Part two runs the real drive() of run_review.py in a
temporary folder with the reviewer account, the CLI and the two computations replaced by local stand-ins,
and plays the faults Codex's audit of 2026-12-02 named: a normal CLI end without the stage's deliverables,
a changed frozen file, an access concern, a corrected selector, a restart.

usage: controls.py      prints one line per control; exit 0 only if all pass
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import account
import coordinator_run
import gates
import run_review
from config import Config

PASSED, FAILED = [], []
SELECTOR = 'def start_memory(board):\n    return None\n\ndef decide(board, memory):\n    return []\n\ndef after_reply(board, token):\n    return None\n'
TEXT = 'A line of the reviewer\'s own text. ' * 12
SHA = {'selector': 'a' * 64, 'checker': 'b' * 64, 'compare': 'c' * 64}


def control(name, condition):
    (PASSED if condition else FAILED).append(name)
    print(('ok   ' if condition else 'FAIL ') + name)


def write(folder, files):
    for name, content in files.items():
        path = Path(folder, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content))


def blind_files(**changes):
    summary = {'starts': 5, 'exploration complete': True, 'selector_sha256': SHA['selector'], 'checker_sha256': SHA['checker'],
               'piece': 'R', 'starts that mate under every option and reply': 5, 'findings recorded in findings.jsonl': 0}
    summary.update(changes)
    return {'summary.json': summary, 'per-start.tsv': 'x\n', 'reached.tsv': 'x\n', 'findings.jsonl': ''}


def paired(**changes):
    out = {'comparison complete': True, 'selector_sha256': SHA['selector'], 'program_sha256': SHA['compare'],
           'graph': {'source': 'id', 'method': 'KRK half-board'}, 'complete equivalence on every paired state': True,
           'established': {}, 'differences': {}}
    out.update(changes)
    return out


def gate_controls(tmp):
    def blind(files, code=0):
        folder = tempfile.mkdtemp(dir=tmp)
        write(folder, files)
        return gates.check_blind(folder, code, SHA['selector'], SHA['checker'], 'R')[0]

    control('blind: a complete well-formed result is accepted', blind(blind_files()) == 'ok')
    control('blind: findings with exit 1 are a result, not an error', blind({**blind_files(**{'findings recorded in findings.jsonl': 1}), 'findings.jsonl': '{}\n'}, 1) == 'ok')
    control('blind: a crash of the checker is an error', blind(blind_files(), 2) == 'error')
    control('blind: no summary is an error', blind({'per-start.tsv': 'x'}) == 'error')
    control('blind: an unreadable summary is an error', blind({**blind_files(), 'summary.json': '{"starts": '}) == 'error')
    control('blind: a missing table is an error', blind({k: v for k, v in blind_files().items() if k != 'reached.tsv'}) == 'error')
    control('blind: a result for another selector is an error', blind(blind_files(selector_sha256='d' * 64)) == 'error')
    control('blind: a result of another checker is an error', blind(blind_files(checker_sha256='d' * 64)) == 'error')
    control('blind: an incomplete walk is inconclusive', blind(blind_files(**{'exploration complete': False}), 1) == 'inconclusive')

    def compare(files, paired_exit=0, board_exit=0):
        folder = tempfile.mkdtemp(dir=tmp)
        write(folder, files)
        return gates.check_compare(folder, paired_exit, board_exit, SHA['selector'], SHA['compare'], 'id', 'KRK half-board')[0]

    good = {'paired.json': paired(), 'differences.jsonl': '', 'by-board.json': {'passed': True}}
    control('comparison: complete equivalence is accepted', compare(good) == 'ok')
    control('comparison: a completed disagreement is accepted for the reviewer to assess',
            compare({'paired.json': paired(**{'complete equivalence on every paired state': False}), 'differences.jsonl': '{}\n',
                     'by-board.json': {'passed': False}}, 1, 1) == 'ok')
    control('comparison: a missing board result is an error (Codex G4)', compare({k: v for k, v in good.items() if k != 'by-board.json'}) == 'error')
    control('comparison: an unreadable board result is an error', compare({**good, 'by-board.json': '{"passed": tr'}) == 'error')
    control('comparison: a crash of the board comparison is an error', compare(good, 0, 2) == 'error')
    control('comparison: a board exit that contradicts its verdict is an error', compare(good, 0, 1) == 'error')
    control('comparison: a missing paired result is an error', compare({'by-board.json': {'passed': True}}) == 'error')
    control('comparison: a crash of the paired comparison is an error', compare(good, 3) == 'error')
    control('comparison: an exhausted work limit is inconclusive',
            compare({'paired.json': {'comparison complete': False, 'reason': 'limit', 'selector_sha256': SHA['selector'],
                                     'program_sha256': SHA['compare']}, 'by-board.json': {'passed': True}}, 2) == 'inconclusive')
    control('comparison: the quarter-board graph in a half-board run is an error (Codex G3)',
            compare({**good, 'paired.json': paired(graph={'source': 'id', 'method': 'KRK quarter-board'})}) == 'error')
    control('comparison: a result for another selector is an error', compare({**good, 'paired.json': paired(selector_sha256='d' * 64)}) == 'error')
    control('comparison: an exit that contradicts the verdict is an error', compare(good, 1) == 'error')

    graph = Path(tmp, 'graph.tsv')
    graph.write_text('source\tid\nmethod\tKRK quarter-board\nnode\t0\n')
    digest = gates.sha256(graph)
    control('graph: the pinned graph is accepted', gates.check_graph(graph, digest, 'KRK quarter-board', 'id') == [])
    control('graph: another method is refused', bool(gates.check_graph(graph, digest, 'KRK half-board', 'id')))
    control('graph: another hash is refused', bool(gates.check_graph(graph, 'e' * 64, 'KRK quarter-board', 'id')))
    control('graph: another source identity is refused', bool(gates.check_graph(graph, digest, 'KRK quarter-board', 'other')))

    frozen = tempfile.mkdtemp(dir=tmp)
    write(frozen, {'a.txt': 'a', 'sub/b.txt': 'b'})
    gates.write_sums(frozen)
    control('freeze: an intact freeze verifies', gates.verify_sums(frozen) == [])
    Path(frozen, 'a.txt').write_text('changed')
    control('freeze: a changed file is found', any('changed' in line for line in gates.verify_sums(frozen)))
    Path(frozen, 'a.txt').write_text('a')
    Path(frozen, 'new.txt').write_text('n')
    control('freeze: an added file is found', any('not in SHA256SUMS' in line for line in gates.verify_sums(frozen)))
    os.remove(Path(frozen, 'new.txt'))
    os.remove(Path(frozen, 'sub/b.txt'))
    control('freeze: a missing file is found', any('missing' in line for line in gates.verify_sums(frozen)))
    control('freeze: a folder without a list is not a freeze', bool(gates.verify_sums(tempfile.mkdtemp(dir=tmp))))

    stream = Path(tmp, 'stream.jsonl')
    work = '/Users/reviewer/gate/grok/m'
    stream.write_text(json.dumps({'type': 'tool_call', 'command': f'python3 {work}/selector.py'}) + '\n')
    control('access: work inside the workspace raises no concern', gates.audit_access([stream], [{'verdict': 'allowed', 'host': 'grok.com'}, {'verdict': 'refused', 'host': 'api.mixpanel.com'}], work, ('api.mixpanel.com',))[1] == [])
    control('access: a refused foreign host is a concern', bool(gates.audit_access([stream], [{'verdict': 'refused', 'host': 'github.com'}], work, ('api.mixpanel.com',))[1]))
    stream.write_text(json.dumps({'type': 'tool_call', 'command': 'curl https://raw.githubusercontent.com/x/y'}) + '\n')
    control('access: a web address in the stream is a concern', bool(gates.audit_access([stream], [], work, ())[1]))
    stream.write_text(json.dumps({'type': 'tool_call', 'command': 'cat /Users/reviewer/coordinator-2026-12-02/x'}) + '\n')
    control('access: a path outside the workspace is a concern', bool(gates.audit_access([stream], [], work, ())[1]))
    stream.write_text('not json\n')
    control('access: an unreadable stream line is a concern', bool(gates.audit_access([stream], [], work, ())[1]))


# ---------------------------------------------------------------- driver flow with local stand-ins

class Stand:
    """A local folder plays the reviewer's workspace; `behaviour` says what the stand-in reviewer saves at each stage."""

    def __init__(self, tmp, behaviour):
        self.tmp = Path(tmp)
        self.behaviour = behaviour
        self.cfg = Config(root=str(self.tmp / 'root'), method='m', piece='R', workspace=str(self.tmp / 'reviewer' / 'workspace'),
                          run_folder=str(self.tmp / 'reviewer' / 'run'), packet=str(self.tmp / 'packet'), programs='', program_sha256={},
                          graph='', graph_sha256='', graph_method='KRK half-board', source_identity='id', cli='none')
        write(self.cfg.packet, {name: name for name in ('02-measure.md', '03-compare.md', '03-author-source.zip',
                                                         '04-explanations-and-companion.md', '04-written-material.zip')})
        self.launches = []
        self.sessions = self.tmp / 'reviewer' / 'sessions'

    def launch(self, run, stage, tag, prompt):
        self.launches.append((stage, prompt))
        Path(run.out, 'session-id.txt').write_text('stand-in\n')
        attempt = sum(1 for item in self.launches if item[0] == stage)
        work = Path(self.cfg.workspace)
        for name, content in self.behaviour(stage, attempt).items():
            write(work, {name: content})
        event = {'type': 'tool_call', 'command': self.behaviour.__dict__.get('command', {}).get(stage, 'python3 selector.py')}
        Path(run.out, f'{tag}-stream.jsonl').write_text(json.dumps(event) + '\n' + json.dumps({'type': 'end', 'stopReason': 'end_turn'}) + '\n')
        Path(run.out, f'{tag}-launch.json').write_text(json.dumps({'tag': tag, 'started': 't', 'exit': 0, 'ended normally': True, 'prompt': prompt}))
        return 0, True

    def result(self, cfg, name, files):
        folder = Path(cfg.root, cfg.method, name)
        write(folder, files)
        gates.write_sums(folder)
        return folder

    def drive(self):
        patches = {
            (run_review, 'launch'): self.launch,
            (run_review, 'verify_packet'): lambda run: write(run.inputs, {n: n for n in ('prompt.md', 'instructions.md', 'selector-interface.md')}),
            (run_review, 'ensure_proxy'): lambda run: None,
            (run_review, 'sandbox_selftest'): lambda run: None,
            (run_review, 'account_check'): lambda run: None,
            (run_review, 'SESSION_STORE'): str(self.sessions),
            (account, 'entries'): lambda folder: sorted(os.listdir(folder)) if os.path.isdir(folder) else None,
            (account, 'mkdir'): lambda path: os.makedirs(path, exist_ok=True),
            (account, 'exists'): os.path.exists,
            (account, 'sha'): lambda path: gates.sha256(path) if os.path.isfile(path) else None,
            (account, 'put'): lambda source, destination: shutil.copyfile(source, destination),
            (account, 'snapshot'): lambda folder, destination: shutil.copytree(folder, destination, dirs_exist_ok=True) if os.path.isdir(folder) else None,
            (coordinator_run, 'blind'): lambda cfg, stage, selector, name: self.result(cfg, name, {k: (v if isinstance(v, str) else json.dumps(v)) for k, v in blind_files().items()}),
            (coordinator_run, 'blind_ok'): lambda cfg, name: (Path(cfg.root, cfg.method, name), {}),
            (coordinator_run, 'compare'): lambda cfg, blind, name: self.result(cfg, name, {'paired.json': '{}', 'differences.jsonl': '', 'by-board.json': '{}'}),
            (coordinator_run, 'compare_ok'): lambda cfg, name: Path(cfg.root, cfg.method, name),
        }
        saved = {key: getattr(*key) for key in patches}
        for (module, name), value in patches.items():
            setattr(module, name, value)
        code = 0
        try:
            with contextlib.redirect_stdout(io.StringIO()) as printed:
                run_review.drive(self.cfg)
        except SystemExit as stopped:
            code = stopped.code
        finally:
            for (module, name), value in saved.items():
                setattr(module, name, value)
        self.printed = printed.getvalue()
        return code

    def in_workspace(self, name):
        return Path(self.cfg.workspace, name).exists()

    def frozen(self, stage):
        return Path(self.cfg.root, 'm', 'grok', f'{stage}-frozen', 'SHA256SUMS').is_file()


GOOD = {
    'stage1': {'reading.md': TEXT, 'selector.py': SELECTOR + '# ' + TEXT, 'games.md': TEXT, 'usability.md': TEXT, 'access.md': TEXT},
    'stage2': {'measurement.md': TEXT, 'access-stage2.md': TEXT},
    'stage3': {'comparison.md': TEXT, 'access-stage3.md': TEXT},
    'stage4': {'explanations-review.md': TEXT, 'companion-review.md': TEXT, 'access-stage4.md': TEXT},
}


def flow_controls(tmp):
    def stand(behaviour):
        return Stand(tempfile.mkdtemp(dir=tmp), behaviour)

    run = stand(lambda stage, attempt: GOOD[stage])
    code = run.drive()
    control('flow: complete deliverables at every stage reach four freezes', code == 0 and all(run.frozen(s) for s in gates.STAGES) and len(run.launches) == 4)
    control('flow: every freeze verifies against its hashes', all(gates.verify_sums(Path(run.cfg.root, 'm', 'grok', f'{s}-frozen')) == [] for s in gates.STAGES))
    before = len(run.launches)
    control('flow: a restart after completion sends no request', run.drive() == 0 and len(run.launches) == before)

    run = stand(lambda stage, attempt: {'selector.py': SELECTOR} if stage == 'stage1' else GOOD[stage])
    code = run.drive()
    control('flow: stage one with a selector only stops and gives nothing further (Codex G2)',
            code == 8 and not run.frozen('stage1') and not run.in_workspace('02-measure.md') and len(run.launches) == 3)
    control('flow: the reminder names the missing files and nothing of the method',
            run.launches[1][1].startswith('This stage is not complete. Missing from this folder or unusable: reading.md'))

    run = stand(lambda stage, attempt: {} if stage == 'stage2' else GOOD[stage])
    code = run.drive()
    control('flow: a normal end without the blind assessment never reaches the author\'s source (Codex G2)',
            code == 8 and run.frozen('stage1') and not run.frozen('stage2') and not run.in_workspace('03-author-source.zip')
            and not run.in_workspace('comparison') and not Path(run.cfg.root, 'm', 'paired-original').exists())
    control('flow: the partial work of the stopped stage is kept', len(list(Path(run.cfg.root, 'm', 'grok').glob('stage2-candidate-*'))) == 3)

    run = stand(lambda stage, attempt: GOOD[stage] if (stage, attempt) != ('stage2', 1) else {'measurement.md': TEXT})
    code = run.drive()
    control('flow: a missing access addendum is asked for once and the stage then freezes', code == 0 and len(run.launches) == 5)

    run = stand(lambda stage, attempt: {**GOOD[stage], 'selector.py': SELECTOR + '# changed'} if stage == 'stage2' else GOOD[stage])
    code = run.drive()
    control('flow: a selector changed after its freeze stops the run before the comparison (Codex G3)',
            code == 9 and not run.frozen('stage2') and not run.in_workspace('03-author-source.zip'))

    run = stand(lambda stage, attempt: {**GOOD[stage], 'blind-result/summary.json': 'edited'} if stage == 'stage2' else GOOD[stage])
    code = run.drive()
    control('flow: a supplied result edited in the workspace stops the run', code == 9 and not run.in_workspace('03-author-source.zip'))

    behaviour = lambda stage, attempt: GOOD[stage]
    behaviour.command = {'stage1': 'curl -s https://github.com/some/project'}
    run = stand(behaviour)
    code = run.drive()
    control('flow: a web address in the stage-one stream stops before the blind result is given (Codex G1)',
            code == 10 and run.frozen('stage1') and not run.in_workspace('02-measure.md'))
    Path(run.cfg.root, 'm', 'grok', 'stage1-access-reviewed.txt').write_text('read by the coordinator\n')
    control('flow: after the coordinator has recorded its reading the run continues', run.drive() == 0 and run.frozen('stage4'))

    run = stand(lambda stage, attempt: {**GOOD[stage], 'selector-corrected.py': SELECTOR} if stage == 'stage2' else GOOD[stage])
    code = run.drive()
    control('flow: a corrected selector gets its own result and stops for a decision',
            code == 7 and Path(run.cfg.root, 'm', 'run-corrected').is_dir() and not run.in_workspace('03-author-source.zip'))

    run = stand(lambda stage, attempt: {**GOOD[stage], 'selector-second.py': SELECTOR} if stage == 'stage1' else GOOD[stage])
    code = run.drive()
    control('flow: a second reading gets its own blind result', code == 0 and run.in_workspace('blind-result-second/summary.json'))

    run = stand(lambda stage, attempt: GOOD[stage])
    run.drive()
    frozen = Path(run.cfg.root, 'm', 'grok', 'stage2-frozen')
    os.chmod(frozen / 'workspace', 0o755)
    os.chmod(frozen / 'workspace' / 'measurement.md', 0o644)
    (frozen / 'workspace' / 'measurement.md').write_text('edited after the freeze')
    control('flow: a freeze edited afterwards is refused at the next start', run.drive() == 1)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        gate_controls(tmp)
        flow_controls(tmp)
        for base, folders, names in os.walk(tmp):          # frozen folders are read-only
            for name in folders + names:
                os.chmod(os.path.join(base, name), 0o755)
    print(f'{len(PASSED)} controls passed, {len(FAILED)} failed')
    return 1 if FAILED else 0


if __name__ == '__main__':
    sys.exit(main())
