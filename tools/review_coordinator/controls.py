#!/usr/bin/env python3
"""Controls of the coordinator's gates and of the driver's control flow. No reviewer account, no network, no chess.

Part one runs gates.py on deliberately faulty results. Part two runs the real drive() of run_review.py in a
temporary folder with the reviewer account, the CLI and the two computations replaced by local stand-ins,
and plays the faults Codex's audit of 2026-12-02 named: a normal CLI end without the stage's deliverables,
a changed frozen file, an access concern, a corrected selector, a restart. Part three checks what depends on
the reviewer CLI (reviewer_cli.py): the command lines, the reading of the streams and, for the Codex CLI, the
reading of its session files. Part four runs the driver under Codex settings with three stages.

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
import config
import coordinator_run
import gates
import reviewer_cli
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

    def __init__(self, tmp, behaviour, **settings):
        self.tmp = Path(tmp)
        self.behaviour = behaviour
        self.cfg = Config(root=str(self.tmp / 'root'), method='m', piece='R', workspace=str(self.tmp / 'reviewer' / 'workspace'),
                          run_folder=str(self.tmp / 'reviewer' / 'run'), packet=str(self.tmp / 'packet'), programs='', program_sha256={},
                          graph='', graph_sha256='', graph_method='KRK half-board', source_identity='id', cli='none', **settings)
        self.out = Path(self.cfg.root, 'm', self.cfg.reviewer)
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
        if stage in self.behaviour.__dict__.get('killed', ()):
            raise SystemExit(99)                 # the driver is killed while the CLI runs: no stream, no launch record, no turn
        event = {'type': 'tool_call', 'command': self.behaviour.__dict__.get('command', {}).get(stage, 'python3 selector.py')}
        Path(run.out, f'{tag}-stream.jsonl').write_text(json.dumps(event) + '\n' + json.dumps({'type': 'end', 'stopReason': 'end_turn'}) + '\n')
        normal = stage not in self.behaviour.__dict__.get('abnormal', ())
        before = []
        if self.cfg.reviewer == 'codex':         # what the Codex CLI records of a request in its session file
            recorded = self.behaviour.__dict__.get('recorded', {}).get(stage, {})
            store = self.sessions / 'rollout-stand-in.jsonl'
            before = sorted({json.loads(line)['payload'].get('turn_id') for line in store.read_text().splitlines()
                             if json.loads(line)['type'] == 'turn_context'}) if store.is_file() else []
            rows = session_rows(recorded.get('model', self.cfg.model), recorded.get('effort', self.cfg.effort), recorded.get('tools', LOCAL_TOOLS),
                                turn=f'turn-{len(self.launches)}', response=recorded.get('response', True))
            self.sessions.mkdir(parents=True, exist_ok=True)
            with open(store, 'a') as stream:
                stream.write(''.join(json.dumps(row) + '\n' for row in rows[0 if not before else 1:]))
            if stage in self.behaviour.__dict__.get('killed_after_record', ()):
                raise SystemExit(99)             # the driver is killed after the CLI recorded the request: no launch record
        Path(run.out, f'{tag}-launch.json').write_text(json.dumps({
            'tag': tag, 'started': f'{len(self.launches):04d}', 'exit': 0 if normal else 1, 'ended normally': normal, 'prompt': prompt,
            'session': 'stand-in', 'stream session': 'stand-in', 'recorded turns before': before}))
        return (0, True) if normal else (1, False)

    def result(self, cfg, name, files):
        folder = Path(cfg.root, cfg.method, name)
        write(folder, files)
        gates.write_sums(folder)
        return folder

    def drive(self):
        return self.patched(lambda: run_review.drive(self.cfg))

    def freeze(self, stage):
        return self.patched(lambda: run_review.freeze_reviewed(self.cfg, stage, 'read by the coordinator'))

    def patched(self, action):
        patches = {
            (run_review.time, 'sleep'): lambda seconds: None,
            (run_review, 'launch'): self.launch,
            (run_review, 'verify_packet'): lambda run: write(run.inputs, {n: n for n in ('prompt.md', 'instructions.md', 'selector-interface.md')}),
            (run_review, 'ensure_proxy'): lambda run: None,
            (run_review, 'sandbox_selftest'): lambda run: None,
            (run_review, 'account_check'): lambda run: None,
            (reviewer_cli.Grok, 'session_store'): str(self.sessions),
            (reviewer_cli.Codex, 'session_store'): str(self.sessions),
            (account, 'entries'): lambda folder: sorted(os.listdir(folder)) if os.path.isdir(folder) else None,
            (account, 'files'): local_files,
            (account, 'read'): lambda path: Path(path).read_bytes(),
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
                action()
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
        return (self.out / f'{stage}-frozen' / 'SHA256SUMS').is_file()


GOOD = {
    'stage1': {'reading.md': TEXT, 'selector.py': SELECTOR + '# ' + TEXT, 'games.md': TEXT, 'usability.md': TEXT, 'access.md': TEXT},
    'stage2': {'measurement.md': TEXT, 'access-stage2.md': TEXT},
    'stage3': {'comparison.md': TEXT, 'access-stage3.md': TEXT},
    'stage4': {'explanations-review.md': TEXT, 'companion-review.md': TEXT, 'access-stage4.md': TEXT},
}


def flow_controls(tmp):
    def stand(behaviour):
        return Stand(tempfile.mkdtemp(dir=tmp), behaviour)

    control('flow: the Grok settings run four stages in the folder "grok"', stand(lambda stage, attempt: {}).out.name == 'grok')

    run = stand(lambda stage, attempt: GOOD[stage])
    code = run.drive()
    control('flow: complete deliverables at every stage reach four freezes', code == 0 and all(run.frozen(s) for s in gates.STAGES) and len(run.launches) == 4)
    control('flow: every freeze verifies against its hashes', all(gates.verify_sums(run.out / f'{s}-frozen') == [] for s in gates.STAGES))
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
    control('flow: the partial work of the stopped stage is kept', len(list(run.out.glob('stage2-candidate-*'))) == 3)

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
    (run.out / 'stage1-access-reviewed.txt').write_text('read by the coordinator\n')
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
    frozen = run.out / 'stage2-frozen'
    os.chmod(frozen / 'workspace', 0o755)
    os.chmod(frozen / 'workspace' / 'measurement.md', 0o644)
    (frozen / 'workspace' / 'measurement.md').write_text('edited after the freeze')
    control('flow: a freeze edited afterwards is refused at the next start', run.drive() == 1)


# ---------------------------------------------------------------- what depends on the reviewer CLI

LOCAL_TOOLS = [{'type': 'namespace', 'name': 'functions', 'tools': [
                   {'type': 'custom', 'name': 'exec', 'description': 'Runs code.\n\n### `apply_patch`\n\n### `exec_command`\n\n### `write_stdin`\n'},
                   {'type': 'function', 'name': 'wait'}]},
               {'type': 'namespace', 'name': 'clock', 'tools': [{'type': 'function', 'name': 'sleep'}]}]
CONNECTOR = {'type': 'namespace', 'name': 'mcp__codex_apps__github', 'tools': [{'type': 'function', 'name': 'fetch_file'}]}


def session_rows(model, effort, tools, turn='turn-1', session='stand-in', response=True):
    """The rows of a Codex session file that the driver reads: session, offered tools, turn settings, response."""
    return [{'type': 'session_meta', 'payload': {'id': session}},
            {'type': 'response_item', 'payload': {'type': 'additional_tools', 'role': 'developer', 'tools': tools}},
            {'type': 'turn_context', 'payload': {'turn_id': turn, 'model': model, 'effort': effort}},
            *([{'type': 'token_usage_record', 'payload': {'turn_id': turn, 'model': model}}] if response else [])]


def local_files(folder):
    return sorted(str(path) for path in Path(folder).rglob('*') if path.is_file()) if os.path.isdir(folder) else []


def cli_controls(tmp):
    base = dict(root='r', method='m', piece='R', workspace='/Users/reviewer/w', run_folder='/Users/reviewer/c', packet='p', programs='',
                program_sha256={}, graph='', graph_sha256='', graph_method='', source_identity='id')

    def ends(cli, events):
        stream = cli.stream()
        for event in events:
            stream.see(event)
        return stream

    grok = reviewer_cli.of(Config(cli='/opt/homebrew/bin/grok', **base))
    control('Grok: the command line is the one of the three reviews of 2026-12-02',
            grok.command('P', 'S', False) == [
                '/opt/homebrew/bin/grok', '-m', 'grok-4.7', '-p', 'P', '--effort', 'high', '--always-approve', '--disable-web-search',
                '--sandbox', 'off', '--tools',
                'run_terminal_cmd,read_file,write,search_replace,list_dir,grep,todo_write,get_task_output,wait_tasks,kill_task',
                '--output-format', 'streaming-json', '-s', 'S']
            and grok.command('P', 'S', True)[-2:] == ['-r', 'S'])
    control('Grok: an end event with end_turn is a normal end',
            ends(grok, [{'type': 'tool_call'}, {'type': 'end', 'stopReason': 'end_turn', 'usage': {'total': 1}}]).normal)
    control('Grok: another stop reason is no normal end', not ends(grok, [{'type': 'end', 'stopReason': 'max_tokens'}]).normal)
    control('Grok: a stream without an end event is no normal end', not ends(grok, [{'type': 'tool_call'}]).normal)
    control('Grok: no session file is read, so nothing is recorded or refused', grok.recorded() == ([], []) and not grok.records)

    codex = reviewer_cli.of(Config(cli='/x/codex', reviewer='codex', model='gpt-6.2-sol', effort='high', stages=3, **base))
    first, later = codex.command('P', None, False), codex.command('P', 'S', True)
    off = [first[index + 1] for index, value in enumerate(first) if value == '--disable']
    control('Codex: every request names the model and the effort',
            all(line[line.index('-m') + 1] == 'gpt-6.2-sol' and 'model_reasoning_effort="high"' in line for line in (first, later)))
    control('Codex: every request switches off apps, plugins, browser and computer use, memories and sub-agents',
            {'apps', 'plugins', 'remote_plugin', 'browser_use', 'browser_use_external', 'browser_use_full_cdp_access', 'in_app_browser',
             'browser_annotation_api', 'computer_use', 'memories', 'multi_agent'} <= set(off)
            and off == [later[index + 1] for index, value in enumerate(later) if value == '--disable'])
    control('Codex: every request switches off web search, the tools that start other agents and the update check',
            all('web_search="disabled"' in line and 'features.multi_agent_v2.disable_native_tools=true' in line
                and 'check_for_update_on_startup=false' in line for line in (first, later)))
    control('Codex: every request leaves the user\'s configuration file unread and runs with the CLI\'s own sandbox off',
            all('--ignore-user-config' in line and '--dangerously-bypass-approvals-and-sandbox' in line for line in (first, later)))
    control('Codex: the first request starts a session, a later one continues the named session',
            first[1] == 'exec' and 'resume' not in first and first[-2:] == ['--', 'P']
            and later[1:3] == ['exec', 'resume'] and later[-3:] == ['--', 'S', 'P'])
    refused = False
    try:
        reviewer_cli.of(Config(cli='/x/codex', reviewer='codex', model='gpt-6.2-astra', **base))
    except SystemExit:
        refused = True
    control('Codex: an Astra model in the settings is refused', refused)
    done = ends(codex, [{'type': 'thread.started', 'thread_id': 'T'}, {'type': 'turn.started'}, {'type': 'item.completed', 'item': {}},
                        {'type': 'turn.completed', 'usage': {'input_tokens': 1}}])
    control('Codex: a completed turn is a normal end, and the session\'s id is read from the stream',
            done.normal and done.session == 'T' and done.started and done.results()['usage'] == {'input_tokens': 1})
    control('Codex: a failed turn is no normal end',
            not ends(codex, [{'type': 'turn.started'}, {'type': 'turn.failed', 'error': {'message': 'usage limit'}}]).normal)
    control('Codex: a stream that stops inside a turn is no normal end',
            not ends(codex, [{'type': 'thread.started', 'thread_id': 'T'}, {'type': 'turn.started'}, {'type': 'item.started', 'item': {}}]).normal)
    control('Codex: a turn completed earlier does not cover a later turn that did not end',
            not ends(codex, [{'type': 'turn.started'}, {'type': 'turn.completed'}, {'type': 'turn.started'}]).normal)

    def recorded(*sessions, broken='', **check):
        store = Path(tempfile.mkdtemp(dir=tmp))
        for number, rows in enumerate(sessions):
            (store / f'rollout-{number}.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows) + broken)
        saved = account.files, account.read, reviewer_cli.Codex.session_store
        account.files, account.read, reviewer_cli.Codex.session_store = local_files, (lambda path: Path(path).read_bytes()), str(store)
        try:
            return codex.recorded(**check)[1]
        finally:
            account.files, account.read, reviewer_cli.Codex.session_store = saved

    good = session_rows('gpt-6.2-sol', 'high', LOCAL_TOOLS)
    control('Codex record: the model, the effort and the local tools of the settings raise no problem', recorded(good) == [])
    control('Codex record: a line the CLI is still writing is passed over', recorded(good, broken='{"type": "turn_con') == [])
    control('Codex record: a turn with another model is a problem', bool(recorded(session_rows('gpt-6.2-astra', 'high', LOCAL_TOOLS))))
    control('Codex record: a response from another model is a problem',
            bool(recorded(good + [{'type': 'token_usage_record', 'payload': {'model': 'gpt-6.1-sol'}}])))
    control('Codex record: another effort is a problem', bool(recorded(session_rows('gpt-6.2-sol', 'xhigh', LOCAL_TOOLS))))
    control('Codex record: an offered connector is a problem', bool(recorded(session_rows('gpt-6.2-sol', 'high', LOCAL_TOOLS + [CONNECTOR]))))
    control('Codex record: offered tools that start other agents are a problem',
            bool(recorded(session_rows('gpt-6.2-sol', 'high', LOCAL_TOOLS + [{'type': 'namespace', 'name': 'collaboration', 'tools': [{'name': 'spawn_agent'}]}]))))
    nested = json.loads(json.dumps(LOCAL_TOOLS))
    nested[0]['tools'][0]['description'] += '\n### `request_plugin_install`\n'
    control('Codex record: a nested tool beyond the local ones is a problem', bool(recorded(session_rows('gpt-6.2-sol', 'high', nested))))
    listed = {'type': 'response_item', 'payload': {'type': 'message', 'role': 'developer', 'content': [{'text': 'Deferred tool namespaces:\n- mcp__codex_apps__github'}]}}
    control('Codex record: connectors listed in the instructions are a problem', bool(recorded(good + [listed])))
    control('Codex record: a web search among the response items is a problem',
            bool(recorded(good + [{'type': 'response_item', 'payload': {'type': 'web_search_call'}}])))
    second = [{'type': 'session_meta', 'payload': {'id': 'another'}}] + good[1:]
    control('Codex record: a second session in the store is a problem', bool(recorded(good, second)))
    final = dict(session='stand-in', before=(), final=True)
    control('Codex record: a complete record of the launched session and its new turn passes the final check', recorded(good, **final) == [])
    only_settings = [{'type': 'turn_context', 'payload': {'turn_id': 'turn-1', 'model': 'gpt-6.2-sol', 'effort': 'high'}}]
    control('Codex record: turn settings alone fail the final check: no session, no response, no tools (Codex C1)',
            len(recorded(only_settings, **final)) >= 3)
    control('Codex record: turn settings alone are no problem while the request still runs', recorded(only_settings) == [])
    control('Codex record: an empty session store fails the final check', bool(recorded(**final)))
    control('Codex record: a request that added no turn fails the final check (Codex C1)',
            bool(recorded(good, session='stand-in', before=('turn-1',), final=True)))
    control('Codex record: an added turn without a response fails the final check (Codex C1)',
            bool(recorded(session_rows('gpt-6.2-sol', 'high', LOCAL_TOOLS, response=False), **final)))
    control('Codex record: one answered turn of the stage is enough for a freeze by hand',
            recorded(good + session_rows('gpt-6.2-sol', 'high', LOCAL_TOOLS, turn='turn-2', response=False)[2:], **final, answered='one') == [])
    control('Codex record: a session other than the launched one is a problem (Codex C1)',
            bool(recorded(good, session='another')) and bool(recorded(good, **{**final, 'session': 'another'})))
    control('Codex record: an unknown launched session fails the final check', bool(recorded(good, **{**final, 'session': None})))
    nameless = [{**row, 'payload': {key: value for key, value in row['payload'].items() if key != 'turn_id'}} for row in good]
    control('Codex record: a turn and a response without turn ids fail the final check (Codex C1a)', bool(recorded(nameless, **final)))
    empty = [{**row, 'payload': {**row['payload'], 'turn_id': ''}} if 'turn_id' in row['payload'] else row for row in good]
    control('Codex record: empty turn ids fail the final check (Codex C1a)', bool(recorded(empty, **final)))
    control('Codex record: records without turn ids are passed over while the request still runs', recorded(nameless) == [])
    wrong = [{**row, 'payload': {**row['payload'], 'model': 'gpt-6.2-astra'}} if 'model' in row['payload'] else row for row in nameless]
    control('Codex record: another model is a problem also without a turn id', bool(recorded(wrong)))

    def loads(**changes):
        entries = {'root': 'r', 'method': 'm', 'piece': 'R', 'workspace': '/Users/reviewer/w', 'run_folder': '/Users/reviewer/c', 'packet': 'p',
                   'programs': '', 'program_sha256': {}, 'graph': '', 'graph_sha256': '', 'graph_method': '', 'source_identity': 'id', 'cli': 'c'}
        path = Path(tempfile.mkdtemp(dir=tmp), 'settings.json')
        path.write_text(json.dumps({**entries, **changes}))
        try:
            return config.load(path)[0]
        except SystemExit:
            return None

    control('settings: without the new entries a file means the Grok CLI, grok-4.7, effort high and four stages',
            (lambda found: (found.reviewer, found.model, found.effort, found.stages))(loads()) == ('grok', 'grok-4.7', 'high', 4))
    control('settings: the Codex CLI with three stages loads', loads(reviewer='codex', model='gpt-6.2-sol', stages=3) is not None)
    control('settings: an unknown reviewer CLI is refused', loads(reviewer='other') is None)
    control('settings: a review of two or of five stages is refused', loads(stages=2) is None and loads(stages=5) is None)


def codex_flow_controls(tmp):
    def stand(behaviour):
        return Stand(tempfile.mkdtemp(dir=tmp), behaviour, reviewer='codex', model='gpt-6.2-sol', effort='high', stages=3)

    def behaving(**recorded):
        behaviour = lambda stage, attempt: GOOD[stage]
        behaviour.recorded = recorded
        return behaviour

    run = stand(lambda stage, attempt: GOOD[stage])
    code = run.drive()
    control('flow, Codex with three stages: complete deliverables reach three freezes, and no fourth stage is given',
            code == 0 and all(run.frozen(s) for s in gates.STAGES[:3]) and not run.frozen('stage4') and len(run.launches) == 3
            and not run.in_workspace('04-explanations-and-companion.md') and run.out.name == 'codex')
    control('flow, Codex: every freeze verifies and holds the CLI\'s record of model and tools',
            all(gates.verify_sums(run.out / f'{s}-frozen') == [] and (run.out / f'{s}-frozen' / f'{s}-recorded.txt').is_file() for s in gates.STAGES[:3]))
    before = len(run.launches)
    control('flow, Codex: a restart after completion sends no request', run.drive() == 0 and len(run.launches) == before)

    run = stand(behaving(stage1={'model': 'gpt-6.2-astra'}))
    code = run.drive()
    control('flow, Codex: a session file that records another model stops the run before anything is frozen',
            code == 13 and not run.frozen('stage1') and not run.in_workspace('02-measure.md') and len(run.launches) == 1)

    run = stand(behaving(stage2={'effort': 'low'}))
    code = run.drive()
    control('flow, Codex: another effort at stage two stops before the comparison and the author\'s source',
            code == 13 and run.frozen('stage1') and not run.frozen('stage2') and not run.in_workspace('03-author-source.zip')
            and not Path(run.cfg.root, 'm', 'paired-original').exists())

    run = stand(behaving(stage2={'tools': LOCAL_TOOLS + [CONNECTOR]}))
    code = run.drive()
    control('flow, Codex: an offered connector at stage two stops before the comparison and the author\'s source',
            code == 13 and run.frozen('stage1') and not run.frozen('stage2') and not run.in_workspace('03-author-source.zip'))

    run = stand(behaving(stage1={'model': 'gpt-6.2-astra'}))
    run.drive()
    launches = len(run.launches)
    control('flow, Codex: after a wrong-model stop a restart sends no request and stops again (Codex C2)',
            run.drive() == 13 and len(run.launches) == launches and not run.frozen('stage1'))
    control('flow, Codex: after a wrong-model stop the stage cannot be frozen by hand, though its deliverables are complete (Codex C2)',
            run.freeze('stage1') == 13 and not run.frozen('stage1')
            and (run.out / 'stage1-candidate-1').is_dir() is False)

    run = stand(behaving(stage1={'response': False}))
    code = run.drive()
    control('flow, Codex: a normal end without the request\'s response record stops before anything is frozen (Codex C1)',
            code == 13 and not run.frozen('stage1') and not run.in_workspace('02-measure.md'))
    control('flow, Codex: that stop also holds at a restart', run.drive() == 13 and len(run.launches) == 1)

    interrupted = lambda stage, attempt: GOOD[stage]
    interrupted.abnormal = ('stage1',)
    run = stand(interrupted)
    code = run.drive()
    control('flow, Codex: four interrupted requests with complete deliverables stop with exit 8 and freeze nothing',
            code == 8 and not run.frozen('stage1') and len(run.launches) == 4)
    control('flow, Codex: such a stage with verified settings can still be frozen by hand',
            run.freeze('stage1') == 0 and run.frozen('stage1') and (run.out / 'stage1-frozen' / 'stage1-manual-freeze-recorded.txt').is_file())

    interrupted = lambda stage, attempt: GOOD[stage]
    interrupted.abnormal, interrupted.recorded = ('stage1',), {'stage1': {'response': False}}
    run = stand(interrupted)
    run.drive()
    control('flow, Codex: a stage whose requests left no response record cannot be frozen by hand, with exit 14 (Codex C2a)',
            run.freeze('stage1') == 14 and not run.frozen('stage1') and not (run.out / run_review.FAILED_SETTINGS).exists())
    launches = len(run.launches)
    interrupted.abnormal, interrupted.recorded = (), {}
    control('flow, Codex: after exit 14 a restart resumes the stage, and its complete record lets the run go on (Codex C2a)',
            run.drive() == 0 and len(run.launches) == launches + 3 and all(run.frozen(s) for s in gates.STAGES[:3]))

    killed = lambda stage, attempt: GOOD[stage]
    killed.killed = ('stage2',)
    run = stand(killed)
    run.drive()
    control('flow, Codex: the baseline of a stage is saved before its first request is sent (Codex C1b)',
            json.loads((run.out / 'stage2-baseline.json').read_text())['recorded turns before'] == ['turn-1']
            and not list(run.out.glob('stage2*-launch.json')))
    control('flow, Codex: a stage killed before its request left a turn cannot be frozen by hand with an earlier stage\'s turn (Codex C1b)',
            run.freeze('stage2') == 14 and not run.frozen('stage2'))
    (run.out / 'stage2-baseline.json').unlink()
    control('flow, Codex: a stage without a saved baseline cannot be frozen by hand (Codex C1b)', run.freeze('stage2') == 14 and not run.frozen('stage2'))
    control('flow, Codex: a started stage without a saved baseline is not resumed', run.drive() == 1 and not run.frozen('stage2'))

    for first in ('restart', 'freeze by hand'):
        killed = lambda stage, attempt: GOOD[stage]
        killed.killed_after_record, killed.recorded = ('stage1',), {'stage1': {'model': 'gpt-6.2-astra'}}
        run = stand(killed)
        run.drive()
        launches = len(run.launches)
        code = run.drive() if first == 'restart' else run.freeze('stage1')
        control(f'flow, Codex: a wrong model recorded before the driver was killed stops a {first} with exit 13 (Codex C2b)',
                code == 13 and len(run.launches) == launches and not run.frozen('stage1')
                and (run.out / run_review.FAILED_SETTINGS).is_file() and not list(run.out.glob('stage1*-launch.json')))
        control(f'flow, Codex: after that {first} the other way on is closed too',
                (run.freeze('stage1') if first == 'restart' else run.drive()) == 13 and len(run.launches) == launches)

    run = stand(lambda stage, attempt: {} if stage == 'stage2' else GOOD[stage])
    code = run.drive()
    control('flow, Codex: a normal end without the blind assessment never reaches the author\'s source',
            code == 8 and run.frozen('stage1') and not run.frozen('stage2') and not run.in_workspace('03-author-source.zip')
            and not run.in_workspace('comparison'))

    run = stand(lambda stage, attempt: {**GOOD[stage], 'selector.py': SELECTOR + '# changed'} if stage == 'stage2' else GOOD[stage])
    code = run.drive()
    control('flow, Codex: a selector changed after its freeze stops the run before the comparison',
            code == 9 and not run.frozen('stage2') and not run.in_workspace('03-author-source.zip'))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        gate_controls(tmp)
        flow_controls(tmp)
        cli_controls(tmp)
        codex_flow_controls(tmp)
        for base, folders, names in os.walk(tmp):          # frozen folders are read-only
            for name in folders + names:
                os.chmod(os.path.join(base, name), 0o755)
    print(f'{len(PASSED)} controls passed, {len(FAILED)} failed')
    return 1 if FAILED else 0


if __name__ == '__main__':
    sys.exit(main())
