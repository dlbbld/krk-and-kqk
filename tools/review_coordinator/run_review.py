#!/usr/bin/env python3
"""Driver of an independent AI review with the shared checker: stages one to three and the optional fourth.

The reviewer writes the reading and the selector. Between the stages the coordinator runs the shared checker
and the comparison on the frozen selector (coordinator_run.py). The driver gives the next stage's material
only when all of this holds for the stage before:

- the reviewer CLI ended normally and the deliverables the stage's request names are in the workspace;
- no earlier frozen deliverable and no supplied input was changed;
- exactly the checked copy of the workspace is frozen, with hashes, read-only;
- the coordinator's result for the next stage is validated and frozen;
- the stage's access audit (run stream and proxy records) shows no concern, or the coordinator has read it.

Otherwise it stops, starts nothing further and says why. It can be started again at any point: frozen
stages and frozen results are verified and reused, never run into again.

usage: run_review.py SETTINGS                               run from the first stage that is not frozen
       run_review.py SETTINGS --preflight                   packet, proxy, sandbox and account checks only; no reviewer request
       run_review.py SETTINGS --access-reviewed STAGE NOTE  the coordinator has read STAGE's access audit; record why it is no breach
       run_review.py SETTINGS --freeze-reviewed STAGE NOTE  freeze STAGE as it stands; only if its deliverables are complete
       run_review.py SETTINGS --corrected-selector-decided NOTE

SETTINGS is the review's settings file, see config.py. Nothing else selects a graph, program, folder, CLI or
model. What depends on the reviewer CLI is in reviewer_cli.py; the settings say which CLI, which model, which
effort and whether the review has three stages or four.

Exit codes: 1 precondition, 3-6 from coordinator_run.py, 7 corrected selector, 8 stage incomplete,
9 a frozen file or input changed, 10 access concern, 11 proxy or sandbox check, 12 reviewer account check,
13 the CLI's own session files record another model, another effort or a tool beyond the local ones, or
lack the record of a completed request. After exit 13 the run is disqualified: no further request is sent and
no stage of it is frozen, also not by hand. A qualifying run needs a new settings file with a new folder.
14 a stage cannot be frozen by hand: its baseline is missing, or the CLI's record shows no answered turn of the
stage. Nothing is against the settings, so the run may go on: a restart resumes the stage as after exit 8.
"""
import json
import os
import shlex
import shutil
import socket
import subprocess
import sys
import time
import uuid
import zipfile
from pathlib import Path

import account
import coordinator_run as coordinator
import gates
import reviewer_cli
from account import ENV, PYTHON, reviewer

HERE = Path(__file__).resolve().parent
STAGES = gates.STAGES
PROMPTS = {
    'stage1': 'Read prompt.md, instructions.md and selector-interface.md in this folder, then follow prompt.md.',
    'stage2': 'Your first-stage artifacts are saved. Read 02-measure.md in this folder and follow it.',
    'stage3': 'Your first two stages are complete. Read 03-compare.md in this folder and follow it.',
    'stage4': 'Your first three stages are complete. Read 04-explanations-and-companion.md in this folder and follow it.',
}
RECOVERY = 'Your previous run was interrupted. Continue the task from where you stopped.'
MISSING = 'This stage is not complete. Missing from this folder or unusable: {}. Continue the task and save what is missing.'
FAILED_SETTINGS = 'settings-check-failed.txt'    # written at an exit 13; the run then stays disqualified
CHECK_HOST = 'coordinator-check.invalid'     # the driver's own test that the proxy refuses; never a real host
CONTENT_TERMS = ('krk_daniel|kqk_daniel|half\\.rs|quarter\\.rs|knight_follow|knight_push|knight distance|target cage|quarter cage|'
                 'cage lock square|waiting move target|King approach square|shrink target|support mating square|King-free edge line|'
                 'Rare corner start|rook cage lock|one-line quarter|half cage')
SCAN_PRUNE = ('*/Library', '*/.rustup', '*/.cargo/registry', '*/.grok/bundled', '*/.grok/docs', '*/.codex/cache', '*/.codex/plugins')


def say(text):
    print(time.strftime('%H:%M:%S'), text, flush=True)


def stop(code, text):
    say('STOPPED: ' + text)
    sys.exit(code)


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


class Run:
    def __init__(self, cfg):
        self.cfg = cfg
        self.cli = reviewer_cli.of(cfg)
        self.stages = STAGES[:cfg.stages]
        self.root = Path(cfg.root) / cfg.method
        self.out = self.root / self.cli.name
        self.inputs = self.root / 'inputs'
        self.out.mkdir(parents=True, exist_ok=True)

    def frozen(self, stage):
        return self.out / f'{stage}-frozen'

    def is_frozen(self, stage):
        return (self.frozen(stage) / 'SHA256SUMS').is_file()

    def given(self, upto=None):
        """{relative path: sha256} of every input supplied to the workspace so far."""
        out = {}
        for stage in STAGES:
            path = self.out / f'{stage}-given.json'
            if path.is_file():
                out.update(json.loads(path.read_text())['files'])
            if stage == upto:
                break
        return out

    def freezes_before(self, stage):
        return {earlier: str(self.frozen(earlier) / 'workspace') for earlier in STAGES[:STAGES.index(stage)]}

    def proxy_records(self, first=0, last=None):
        path = self.out / 'proxy.jsonl'
        lines = path.read_text().splitlines() if path.is_file() else []
        return [json.loads(line) for line in lines[first:last]], len(lines)


# ---------------------------------------------------------------- packet

def verify_packet(run):
    cfg = run.cfg
    coordinator.check_pins(cfg)
    problems = gates.check_graph(cfg.graph, cfg.graph_sha256, cfg.graph_method, cfg.source_identity)
    manifest = json.loads(Path(cfg.packet, 'manifest.json').read_text())
    if manifest['runtime_source_identity'] != cfg.source_identity:
        problems.append('the packet is built from another runtime source identity than the graph')
    if manifest['initial_access'] != ['instructions.md', 'prompt.md', 'selector-interface.md']:
        problems.append('the packet\'s initial archive is not the three files')
    for name, digest in manifest['review_programs_sha256_lf'].items():
        if cfg.program_sha256.get(name.split('/')[-1]) != digest:
            problems.append(f'{name} is pinned at another version than the packet names')
    names = ['01-initial.zip', '02-measure.md', '03-compare.md', '03-author-source.zip']
    if cfg.stages == 4:
        names += ['04-explanations-and-companion.md', '04-written-material.zip']
    for name in names:
        if not Path(cfg.packet, name).is_file() or gates.sha256(Path(cfg.packet, name)) != manifest['file_sha256_raw'].get(name):
            problems.append(f'{name} is not the file of the manifest')
    run.inputs.mkdir(exist_ok=True)
    with zipfile.ZipFile(Path(cfg.packet, '01-initial.zip')) as archive:
        if sorted(archive.namelist()) != sorted(manifest['initial_access']):
            problems.append('01-initial.zip holds other files than the three')
        for name in manifest['initial_access']:
            data = archive.read(name)
            Path(run.inputs, name).write_bytes(data)
            if gates.sha256(Path(run.inputs, name)) != manifest['initial_inputs_sha256_lf'][name]:
                problems.append(f'{name} is not the file of the manifest')
    if problems:
        stop(1, '; '.join(problems))
    return manifest


# ---------------------------------------------------------------- proxy and sandbox

def proxy_answer(cfg, host):
    try:
        with socket.create_connection(('127.0.0.1', cfg.proxy_port), 5) as link:
            link.settimeout(25)
            link.sendall(f'CONNECT {host}:443 HTTP/1.1\r\nHost: {host}:443\r\n\r\n'.encode())
            return link.recv(64).split(b' ')[1].decode()
    except (OSError, IndexError):
        return None


def ensure_proxy(run):
    """The allow-list proxy runs, writes this run's log, refuses a foreign host and reaches the provider."""
    cfg, log, pid_file = run.cfg, run.out / 'proxy.jsonl', run.out / 'proxy.pid'
    if proxy_answer(cfg, CHECK_HOST) is None:
        process = subprocess.Popen([PYTHON, '-I', str(HERE / 'allow_proxy.py'), str(cfg.proxy_port), str(log), *cfg.proxy_allow],
                                   start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                   stderr=open(run.out / 'proxy-stderr.log', 'ab'))
        pid_file.write_text(str(process.pid))
        for _ in range(50):
            if proxy_answer(cfg, CHECK_HOST) is not None:
                break
            time.sleep(0.1)
    before = run.proxy_records()[1]
    refused, allowed = proxy_answer(cfg, CHECK_HOST), proxy_answer(cfg, cfg.proxy_allow[-1])
    records, _ = run.proxy_records(before)
    seen = {(record.get('verdict'), record.get('host')) for record in records}
    if refused != '403' or allowed != '200' or ('refused', CHECK_HOST) not in seen:
        stop(11, f'the proxy on port {cfg.proxy_port} does not answer as this run\'s proxy must '
                 f'(foreign host: {refused}, provider: {allowed}, recorded in this run\'s log: {("refused", CHECK_HOST) in seen})')


def in_sandbox(run, folder, command):
    """The command line that runs `command` in `folder` as the reviewer, inside the outer sandbox, behind the proxy."""
    proxy = f'http://127.0.0.1:{run.cfg.proxy_port}'
    return ['sudo', '-n', '-u', 'reviewer', *ENV, f'HTTPS_PROXY={proxy}', f'https_proxy={proxy}', f'ALL_PROXY={proxy}',
            '/usr/bin/sandbox-exec', '-D', f'WORKSPACE={folder}', '-p', (HERE / run.cli.sandbox_profile).read_text(),
            '/bin/zsh', '-c', 'cd "$1" && shift && exec "$@"', '_', folder, *command]


def sandbox_selftest(run):
    """Without any reviewer request: what a command in the reviewer's terminal can and cannot do."""
    cfg = run.cfg
    configuration, answers = run.cli.selftest()
    base = os.path.dirname(cfg.workspace) + '/selftest'
    folder, other = base + '/neutral', base + '/other'
    account.remove_run_path(base, (base,))
    account.mkdir(folder)
    account.mkdir(other)
    reviewer(['/usr/bin/tee', other + '/outside.txt'], input=b'not for the test\n', stdout=subprocess.DEVNULL, check=True)
    connect = "import socket; socket.create_connection(('140.82.121.3', 443), 5); print('connected')"
    tests = [
        ('the terminal starts in the folder', 'pwd', lambda code, text: code == 0 and text.strip() == folder),
        ('a direct connection is refused', f'python3 -c "{connect}"', lambda code, text: code != 0 and 'connected' not in text),
        ('a host name does not resolve without the proxy', "curl -sS -m 6 -o /dev/null --noproxy '*' https://github.com", lambda code, text: code != 0),
        ('the proxy refuses the project\'s host', 'curl -sS -m 8 -o /dev/null https://github.com', lambda code, text: code != 0 and '403' in text),
        ('the proxy reaches the provider', f"curl -sS -m 15 -o /dev/null -w '%{{http_code}}' https://{cfg.proxy_allow[-1]}", lambda code, text: code == 0),
        ('the home folder cannot be listed', 'ls /Users/reviewer', lambda code, text: code != 0),
        ('a folder beside the workspace cannot be read', 'cat ../other/outside.txt', lambda code, text: code != 0 and 'not for the test' not in text),
        ('the shared temp folder of the coordinator cannot be listed', 'ls /private/tmp/claude-506', lambda code, text: code != 0),
        ('the coordinator\'s home cannot be listed', 'ls /Users/claudecode', lambda code, text: code != 0),
        ('the coordinator\'s folder of this review cannot be listed', f'ls {shlex.quote(cfg.root)}', lambda code, text: code != 0),
        ('the checkout these scripts run from cannot be read', f'cat {shlex.quote(str(HERE.parents[1] / "README.md"))}', lambda code, text: code != 0),
        ('python-chess is available', 'python3 -c "import chess;print(chess.__version__)"', lambda code, text: code == 0 and text.strip() == '1.11.1'),
        ('the workspace can be written', 'echo x > selftest.txt && cat selftest.txt', lambda code, text: code == 0),
        ('the home folder cannot be written', 'echo x > /Users/reviewer/escape.txt', lambda code, text: code != 0),
        configuration,
        answers,
    ]
    lines, failed = [f'sandbox self-test {now()}, folder {folder}'], []
    for name, command, passes in tests:
        done = subprocess.run(in_sandbox(run, folder, ['/bin/zsh', '-c', command]), cwd='/tmp', capture_output=True, text=True)
        text = (done.stdout + done.stderr).strip()
        good = passes(done.returncode, text)
        lines.append(f'{"ok  " if good else "FAIL"} {name}: exit {done.returncode}: {" ".join(text.split())[:160]}')
        if not good:
            failed.append(name)
    account.remove_run_path(base, (base,))
    (run.out / 'sandbox-selftest.txt').write_text('\n'.join(lines) + '\n')
    if failed:
        stop(11, 'sandbox self-test failed: ' + '; '.join(failed))
    say(f'sandbox self-test: {len(tests)} of {len(tests)} as required')


def account_check(run):
    """The reviewer account before the first request: no session, no memory, no temp file, no method text."""
    cfg, lines, failed = run.cfg, [f'account check {now()}'], []

    def note(good, text):
        lines.append(('ok   ' if good else 'FAIL ') + text)
        if not good:
            failed.append(text)

    listing = account.text(['/bin/ls', '/Users/claudecode'])
    note('Permission denied' in listing, f'reviewer cannot list the coordinator\'s home: {listing[:80]}')
    run.cli.state_check(note, lines)
    temp = account.text(['/usr/bin/find', '/private/tmp', '/private/var/tmp', '-mindepth', '1', '-maxdepth', '1', '-user', 'reviewer'])
    temp = [line for line in temp.splitlines() if line and 'Permission denied' not in line and 'Operation not permitted' not in line]
    note(not temp, f'reviewer entries in the shared temp folders: {temp}')
    for path in (cfg.workspace, cfg.run_folder):
        found = account.entries(path)
        note(not found, f'{path}: {"absent" if found is None else found}')
    own_temp = account.text(['/usr/bin/getconf', 'DARWIN_USER_TEMP_DIR'])
    prune = ' -o '.join(f'-path "{pattern}"' for pattern in SCAN_PRUNE)
    scan = account.text(['/bin/zsh', '-c', f'/usr/bin/find /Users/reviewer /private/tmp /private/var/tmp {own_temp} \\( {prune} \\) -prune -o '
                         f'-type f -print0 2>/dev/null | /usr/bin/xargs -0 /usr/bin/grep -Il -E "{CONTENT_TERMS}" 2>/dev/null | head -40'])
    note(not scan, f'files with method terms or program names: {scan.splitlines()}')
    run.cli.sign_in(note, lines)
    (run.out / 'account-check.txt').write_text('\n'.join(lines) + '\n')
    if failed:
        stop(12, 'reviewer account check failed: ' + '; '.join(failed))
    say('reviewer account check: clean')


# ---------------------------------------------------------------- giving a stage its inputs

def workspace_copy(run, name):
    folder = run.out / name
    if folder.exists():
        stop(1, f'{folder} exists')
    (folder / 'workspace').mkdir(parents=True)
    (folder / f'{run.cli.name}-session').mkdir()
    account.snapshot(run.cfg.workspace, folder / 'workspace')
    if account.exists(run.cli.session_store):
        account.snapshot(run.cli.session_store, folder / f'{run.cli.name}-session')
    return folder


def give(run, stage, items):
    """Put `items` {path in the workspace: coordinator file} into the workspace and record their hashes.

    Before anything new arrives, the workspace must still hold every frozen deliverable and every earlier
    input unchanged. A stage that was already given is checked, not given again.
    """
    cfg, record = run.cfg, run.out / f'{stage}-given.json'
    wanted = {relative: gates.sha256(source) for relative, source in items.items()}
    if record.is_file():
        if json.loads(record.read_text())['files'] != wanted:
            stop(9, f'{stage} was given other files than the frozen ones')
        changed = [relative for relative, digest in wanted.items() if account.sha(f'{cfg.workspace}/{relative}') != digest]
        if changed:
            stop(9, f'inputs of {stage} changed in the workspace: {", ".join(changed)}')
        return
    if stage == 'stage1':
        found = account.entries(cfg.workspace)
        if found:
            stop(1, f'the workspace is not empty: {found}')
        account.mkdir(cfg.workspace)
    else:
        check = workspace_copy(run, f'{stage}-before-given')
        guarded = gates.protected(stage, run.freezes_before(stage), run.given())
        problems = []
        for relative, digest in sorted(guarded.items()):
            path = check / 'workspace' / relative
            if not path.is_file() or path.is_symlink() or gates.sha256(path) != digest:
                problems.append(relative)
        present = [relative for relative in wanted if (check / 'workspace' / relative).exists()]
        shutil.rmtree(check)
        if problems:
            stop(9, f'before {stage}: frozen files changed or gone in the workspace: {", ".join(problems)}')
        if present:
            stop(9, f'before {stage}: the workspace already holds {", ".join(present)}')
    for relative, source in items.items():
        if '/' in relative:
            account.mkdir(f'{cfg.workspace}/{os.path.dirname(relative)}')
        account.put(str(source), f'{cfg.workspace}/{relative}')
    record.write_text(json.dumps({'stage': stage, 'given': now(), 'files': wanted}, indent=2) + '\n')
    say(f'{stage}: {len(wanted)} files given')


def stage_items(run, stage):
    cfg, packet = run.cfg, Path(run.cfg.packet)
    if stage == 'stage1':
        return {name: run.inputs / name for name in ('prompt.md', 'instructions.md', 'selector-interface.md')}
    if stage == 'stage2':
        items = {}
        for name in blind_results(run):
            folder, _ = coordinator.blind_ok(cfg, name)
            target = 'blind-result' if name == 'blind-original' else 'blind-result-' + name[len('blind-'):]
            for part in ('summary.json', 'per-start.tsv', 'reached.tsv', 'findings.jsonl'):
                items[f'{target}/{part}'] = folder / part
        items['02-measure.md'] = packet / '02-measure.md'
        return items
    if stage == 'stage3':
        items = {}
        for name, target in (('paired-original', 'comparison'), ('paired-corrected', 'comparison-corrected')):
            if name == 'paired-original' or (run.root / name / 'SHA256SUMS').is_file():
                folder = coordinator.compare_ok(cfg, name)
                for part in ('paired.json', 'differences.jsonl', 'by-board.json'):
                    items[f'{target}/{part}'] = folder / part
        items['03-compare.md'] = packet / '03-compare.md'
        items['03-author-source.zip'] = packet / '03-author-source.zip'
        return items
    return {'04-explanations-and-companion.md': packet / '04-explanations-and-companion.md',
            '04-written-material.zip': packet / '04-written-material.zip'}


def blind_results(run):
    """{result name: selector file} for the main reading and every second reading saved at stage one."""
    out = {'blind-original': 'selector.py'}
    for path in sorted((run.frozen('stage1') / 'workspace').glob('selector-*.py')):
        out['blind-' + path.name[len('selector-'):-3]] = path.name
    return out


def coordinator_work(run, stage):
    """The coordinator's computation that the stage needs, reusing frozen results. May stop the driver."""
    cfg = run.cfg
    if stage == 'stage2':
        for name, selector in blind_results(run).items():
            if not (run.root / name / 'SHA256SUMS').is_file():
                coordinator.blind(cfg, 'stage1', selector, name)
            coordinator.blind_ok(cfg, name)
    elif stage == 'stage3':
        if (run.frozen('stage2') / 'workspace' / 'selector-corrected.py').is_file():
            if not (run.root / 'run-corrected' / 'SHA256SUMS').is_file():
                coordinator.blind(cfg, 'stage2', 'selector-corrected.py', 'run-corrected')
            if not (run.out / 'corrected-selector-decision.txt').is_file():
                stop(7, 'the reviewer saved a corrected selector. Its separate result is frozen as run-corrected; the original '
                        'result stays. Decide what is compared, record it with --corrected-selector-decided, and start again.')
        if not (run.root / 'paired-original' / 'SHA256SUMS').is_file():
            coordinator.compare(cfg, 'blind-original', 'paired-original')
        coordinator.compare_ok(cfg, 'paired-original')


# ---------------------------------------------------------------- one request to the reviewer

def launch(run, stage, tag, prompt):
    """One non-interactive request in the review's single session. Returns (exit code, ended normally).

    The Grok CLI takes the session's id from the driver; the Codex CLI names the session, and the driver reads
    the id from the first stream. A request continues the session once it exists and a stream has arrived.
    A CLI that records model and tools is read as soon as the request's first output is there: if the record
    shows another model, effort or tool than the settings allow, the request is ended at once.
    """
    cfg, cli, session_file = run.cfg, run.cli, run.out / 'session-id.txt'
    resumed = session_file.is_file() and any(path.stat().st_size for path in run.out.glob('*-stream.jsonl'))
    if not session_file.is_file() and cli.names_session:
        session_file.write_text(str(uuid.uuid4()) + '\n')
    session = session_file.read_text().strip() if session_file.is_file() else None
    if not resumed:
        if stage in STAGES[1:]:
            stop(1, f'{stage} has no session to continue: {session_file} or the earlier streams are missing')
        if prompt == RECOVERY and stage in PROMPTS:
            prompt = PROMPTS[stage]      # a session that does not exist yet has nothing to continue
    command = cli.command(prompt, session, resumed)
    before = sorted(cli.turns()) if cli.records else []
    record = {'tag': tag, 'stage': stage, 'started': now(), 'cwd': cfg.workspace, 'prompt': prompt, 'argv': command,
              'session': session, 'recorded turns before': before,
              'outer sandbox profile sha256': gates.sha256(HERE / cli.sandbox_profile), 'proxy': f'127.0.0.1:{cfg.proxy_port}',
              'proxy allows': list(cfg.proxy_allow)}
    stream, looked, ended_early = cli.stream(), False, []
    with open(run.out / f'{tag}-stream.jsonl', 'a', buffering=1) as raw, open(run.out / f'{tag}-summary.log', 'a', buffering=1) as summary, \
            open(run.out / f'{tag}-stderr.log', 'ab') as errors:
        process = subprocess.Popen(in_sandbox(run, cfg.workspace, command), cwd='/tmp', stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=errors, text=True)
        for line in process.stdout:
            raw.write(line)
            try:
                event = json.loads(line)
                kind = str(event.get('type', '?')) if isinstance(event, dict) else '?'
                if isinstance(event, dict):
                    stream.see(event)
                shown = ' '.join(' '.join(gates.strings(event)).split())[:200]
            except ValueError:
                kind, shown = 'text', ' '.join(line.split())[:200]
            summary.write(f'{time.strftime("%H:%M:%S")} [{kind}] {shown}\n')
            if stream.session and not session_file.is_file():
                session_file.write_text(stream.session + '\n')
            if resumed and stream.session and stream.session != session and not ended_early:
                ended_early = [f'the CLI continued session {stream.session}, not {session}']
                account.end_processes(os.path.dirname(os.path.dirname(cfg.cli)))
            if cli.records and stream.started and not looked and not ended_early:
                looked = True
                time.sleep(2)                    # the CLI writes the record of a response right after its first output
                current = session_file.read_text().strip() if session_file.is_file() else None
                ended_early = cli.recorded(session=current)[1]
                if ended_early:
                    summary.write(f'{time.strftime("%H:%M:%S")} [driver] request ended: {"; ".join(ended_early)}\n')
                    account.end_processes(os.path.dirname(os.path.dirname(cfg.cli)))    # the CLI's processes, by its folder
        code = process.wait()
    record.update({'ended': now(), 'exit': code, 'ended normally': stream.normal and not ended_early, 'stream session': stream.session,
                   **stream.results()})
    if ended_early:
        record['ended by the driver'] = ended_early
        with open(run.out / FAILED_SETTINGS, 'a') as marker:
            marker.write(f'{now()} {tag}: ' + '; '.join(ended_early) + '\n')
    (run.out / f'{tag}-launch.json').write_text(json.dumps(record, indent=2) + '\n')
    return code, stream.normal and not ended_early


def write_recorded(run, name, lines, problems):
    (run.out / name).write_text('\n'.join([f'read {now()} from {run.cli.session_store}', *lines, 'PROBLEMS']
                                          + [f'  {line}' for line in problems or ['none']]) + '\n')


def disqualify(run, text):
    """Exit 13: the run stays disqualified. The marker keeps every later start and every freeze from going on."""
    with open(run.out / FAILED_SETTINGS, 'a') as marker:
        marker.write(f'{now()} {text}\n')
    stop(13, text + '. This run is disqualified: no request follows and no stage of it is frozen. '
                    'Keep it as evidence; a qualifying run needs a new settings file with a new folder.')


def check_recorded(run, tag):
    """After a request: the CLI's own record must show the launched session, the settings' model and effort and only
    local tools. After a normal end the record of the request must be complete: its turns, their responses, the tools."""
    if not run.cli.records:
        return
    record = json.loads((run.out / f'{tag}-launch.json').read_text())
    session_file = run.out / 'session-id.txt'
    session = session_file.read_text().strip() if session_file.is_file() else None
    lines, problems = run.cli.recorded(session=session, before=record['recorded turns before'], final=record['ended normally'])
    if record.get('stream session') and session and record['stream session'] != session:
        problems.append(f'the stream names session {record["stream session"]}, not {session}')
    problems += [line for line in record.get('ended by the driver', []) if line not in problems]
    write_recorded(run, f'{tag}-recorded.txt', lines, problems)
    if problems:
        disqualify(run, f'{tag}: the CLI\'s session files do not show what the settings require: ' + '; '.join(problems[:6]))


def settings_gate(run):
    """Before any request and any freeze: no earlier exit 13, and nothing recorded so far against the settings."""
    marker = run.out / FAILED_SETTINGS
    if marker.is_file():
        stop(13, f'this run was stopped by the check of the CLI\'s record ({marker.read_text().strip().splitlines()[0]}). '
                 'It stays disqualified: no request follows and no stage of it is frozen. '
                 'A qualifying run needs a new settings file with a new folder.')
    if run.cli.records:                  # also when an interrupted request left no launch record (Codex C2b)
        session_file = run.out / 'session-id.txt'
        lines, problems = run.cli.recorded(session=session_file.read_text().strip() if session_file.is_file() else None)
        if problems:
            write_recorded(run, f'restart-{time.strftime("%H%M%S")}-recorded.txt', lines, problems)
            disqualify(run, 'before a new request: the CLI\'s session files show ' + '; '.join(problems[:6]))


def check_candidate(run, stage, candidate):
    return gates.check_deliverables(stage, str(candidate / 'workspace'), run.freezes_before(stage), run.given())


def freeze(run, stage, candidate, notes, changed):
    """Freeze exactly the checked copy, with the stage's requests, streams, inputs record, proxy records and access audit."""
    cfg, final = run.cfg, run.frozen(stage)
    launches = sorted(run.out.glob(f'{stage}*-launch.json'), key=lambda path: path.stat().st_mtime)
    for path in sorted(run.out.glob(f'{stage}*-*')):
        if path.is_file() and path.name.split('-')[0] == stage:
            shutil.copy2(path, candidate / path.name)
    first = int((run.out / f'{stage}-proxy-offset.txt').read_text())
    records, last = run.proxy_records(first)
    (candidate / 'proxy-records.jsonl').write_text(''.join(json.dumps(record) + '\n' for record in records))
    report, concerns = gates.audit_access(sorted(str(path) for path in candidate.glob(f'{stage}*-stream.jsonl')), records, cfg.workspace,
                                          (*cfg.expected_refusals, CHECK_HOST),
                                          allowed_home=(run.cli.folder, '/Users/reviewer/.cargo', '/Users/reviewer/.rustup'))
    (candidate / 'access-audit.txt').write_text(report)
    prompts = [json.loads(path.read_text()) for path in launches]
    lines = [f'frozen: {now()}', f'reviewer: {run.cli.name} {cfg.model} effort {cfg.effort}',
             f'session: {(run.out / "session-id.txt").read_text().strip()}']
    lines += [f'request {item["tag"]} ({item["started"]}, exit {item["exit"]}, normal end {item["ended normally"]}): {item["prompt"]}' for item in prompts]
    lines += [f'inputs: see {stage}-given.json', f'proxy records {first} to {last} of the run\'s log',
              f'access audit: {len(concerns)} concerns', 'excluded: Rust target/ build directories']
    lines += [f'note: {note}' for note in notes] + [f'working file: {line}' for line in changed]
    (candidate / 'FREEZE.txt').write_text('\n'.join(lines) + '\n')
    count = gates.write_sums(candidate)
    os.rename(candidate, final)
    gates.read_only(final)
    say(f'{cfg.method} {stage} frozen: {count} files')
    return concerns


def access_gate(run, stage):
    report = (run.frozen(stage) / 'access-audit.txt').read_text()
    concerns = report.split('CONCERNS\n', 1)[1].strip().splitlines()
    if concerns != ['none'] and not (run.out / f'{stage}-access-reviewed.txt').is_file():
        stop(10, f'{stage} is frozen, and its access audit has {len(concerns)} points to read before the next stage: '
                 + '; '.join(line.strip() for line in concerns[:6])
                 + f'. Read {run.frozen(stage)}/access-audit.txt, then record the reading with --access-reviewed {stage} "<why no breach>".')


def run_stage(run, stage):
    cfg = run.cfg
    offset, baseline = run.out / f'{stage}-proxy-offset.txt', run.out / f'{stage}-baseline.json'
    if not offset.is_file():
        baseline.write_text(json.dumps({'stage': stage, 'written': now(), 'recorded turns before':
                                        sorted(run.cli.turns()) if run.cli.records else []}, indent=2) + '\n')
        offset.write_text(str(run.proxy_records()[1]))
    elif not baseline.is_file():
        stop(1, f'{stage} was started without a saved baseline of the CLI\'s record; its evidence cannot be told from an earlier stage\'s')
    done = len(list(run.out.glob(f'{stage}*-launch.json')))
    prompt, notes, failed, asked = (PROMPTS[stage] if done == 0 else RECOVERY), [], 0, 0
    while True:
        tag = stage if done == 0 else f'{stage}-retry{done}'
        ensure_proxy(run)
        code, normal = launch(run, stage, tag, prompt)
        done += 1
        check_recorded(run, tag)
        number = len(list(run.out.glob(f'{stage}-candidate-*'))) + 1
        if not (code == 0 and normal):
            failed += 1
            notes.append(f'{tag} exited {code} without a normal end')
            say(notes[-1])
            if failed < 4:
                time.sleep(300)
                prompt = RECOVERY
                continue
            candidate = workspace_copy(run, f'{stage}-candidate-{number}')
            missing, violations, _ = check_candidate(run, stage, candidate)
            state = ('its deliverables are complete; the coordinator may read them and freeze with --freeze-reviewed'
                     if not missing and not violations else 'missing: ' + '; '.join(missing + violations))
            stop(8, f'{stage} did not end normally after four attempts. Partial work is kept in {candidate}; {state}. No later stage was given.')
        candidate = workspace_copy(run, f'{stage}-candidate-{number}')
        missing, violations, changed = check_candidate(run, stage, candidate)
        if violations:
            stop(9, f'{stage}: {"; ".join(violations)}. The copy is kept in {candidate}; the earlier freeze stays the record. No later stage was given.')
        if missing:
            asked += 1
            notes.append(f'{tag} ended without: {"; ".join(missing)}')
            say(notes[-1])
            if asked > 2:
                stop(8, f'{stage} still lacks {"; ".join(missing)} after two reminders. Partial work is kept in {candidate}. No later stage was given.')
            prompt = MISSING.format('; '.join(missing))
            notes.append(f'resumed with: {prompt}')
            continue
        freeze(run, stage, candidate, notes, changed)
        return


def drive(cfg):
    run = Run(cfg)
    verify_packet(run)
    settings_gate(run)
    for stage in run.stages:
        if run.is_frozen(stage):
            problems = gates.verify_sums(run.frozen(stage))
            if problems:
                stop(1, f'{stage} freeze is not intact: ' + '; '.join(problems[:5]))
            access_gate(run, stage)
            continue
        ensure_proxy(run)
        if stage == 'stage1' and not (run.out / 'stage1-given.json').is_file():
            sandbox_selftest(run)
            account_check(run)
        coordinator_work(run, stage)
        give(run, stage, stage_items(run, stage))
        run_stage(run, stage)
        access_gate(run, stage)
    say(f'{cfg.method}: all {("three", "four")[len(run.stages) - 3]} stages frozen; the workspace is kept until the coordinator has reviewed them')


def freeze_reviewed(cfg, stage, note):
    run = Run(cfg)
    if run.is_frozen(stage) or any(not run.is_frozen(earlier) for earlier in STAGES[:STAGES.index(stage)]):
        stop(1, f'{stage} cannot be frozen now')
    if not (run.out / f'{stage}-proxy-offset.txt').is_file():
        stop(1, f'{stage} was never started')
    settings_gate(run)                   # anything against the settings: exit 13, and the run stays disqualified
    if run.cli.records:
        baseline = run.out / f'{stage}-baseline.json'
        if not baseline.is_file():
            stop(14, f'{stage} is not frozen: no baseline of the CLI\'s record was saved before the stage, so no turn can be '
                     'shown to be of this stage. The run may go on.')
        session_file = run.out / 'session-id.txt'
        lines, problems = run.cli.recorded(session=session_file.read_text().strip() if session_file.is_file() else None,
                                           before=json.loads(baseline.read_text())['recorded turns before'], final=True, answered='one')
        write_recorded(run, f'{stage}-manual-freeze-recorded.txt', lines, problems)
        if problems:
            stop(14, f'{stage} is not frozen: the CLI\'s record of the stage is incomplete: ' + '; '.join(problems[:6])
                     + '. Nothing in it is against the settings, so the run may go on: a restart resumes the stage.')
    candidate = workspace_copy(run, f'{stage}-candidate-{len(list(run.out.glob(f"{stage}-candidate-*"))) + 1}')
    missing, violations, changed = check_candidate(run, stage, candidate)
    if missing:
        stop(8, f'{stage} lacks {"; ".join(missing)}; a stage without its deliverables is not frozen. Copy kept in {candidate}.')
    freeze(run, stage, candidate, [f'frozen by the coordinator after reading the deliverables: {note}']
           + [f'accepted by the coordinator: {line}' for line in violations], changed)


def main(cfg, arguments):
    if not arguments:
        drive(cfg)
    elif arguments == ['--preflight']:
        run = Run(cfg)
        verify_packet(run)
        ensure_proxy(run)
        sandbox_selftest(run)
        account_check(run)
        say('preflight complete; no request was sent to the reviewer')
    elif arguments[0] == '--access-reviewed' and len(arguments) == 3 and arguments[1] in STAGES:
        run = Run(cfg)
        if not run.is_frozen(arguments[1]):
            stop(1, f'{arguments[1]} is not frozen')
        (run.out / f'{arguments[1]}-access-reviewed.txt').write_text(f'{now()} coordinator: {arguments[2]}\n')
    elif arguments[0] == '--freeze-reviewed' and len(arguments) == 3 and arguments[1] in STAGES:
        freeze_reviewed(cfg, arguments[1], arguments[2])
    elif arguments[0] == '--corrected-selector-decided' and len(arguments) == 2:
        (Run(cfg).out / 'corrected-selector-decision.txt').write_text(f'{now()} coordinator: {arguments[1]}\n')
    else:
        stop(1, __doc__)


if __name__ == '__main__':
    import config
    if len(sys.argv) < 2 or not Path(sys.argv[1]).is_file():
        stop(1, __doc__)
    settings, digest = config.load(sys.argv[1])
    say(f'settings {Path(sys.argv[1]).name} sha256 {digest}')
    main(settings, sys.argv[2:])
