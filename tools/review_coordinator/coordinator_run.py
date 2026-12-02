"""The coordinator's two computations on a frozen selector: the blind result and the comparison.

Every run starts from the coordinator's frozen files, copied afresh into an emptied run folder in the
reviewer account and required to arrive byte for byte. Nothing left in that account from an earlier run is
used. The selector is the reviewer's code: it runs under the reviewer account, in a system sandbox without
network, reading only the run folder and writing only the result folder. A result is validated before it
is frozen; a program error is kept under a "failed" name and never frozen or given to the reviewer.

Exit codes: 1 a precondition fails, 3 no selector in the freeze, 4 the blind walk is incomplete,
5 a program error or an unusable result, 6 the comparison did not complete.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import account
import gates
from account import ENV, PYTHON, reviewer

HERE = Path(__file__).resolve().parent
PROGRAMS = ('review_checker.py', 'review_paired_compare.py', 'high_level_review_compare.py')


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def stop(code, text):
    print(time.strftime('%H:%M:%S'), 'STOPPED:', text, flush=True)
    sys.exit(code)


def method_root(cfg):
    return Path(cfg.root) / cfg.method


def freeze_folder(cfg, stage):
    return method_root(cfg) / 'grok' / f'{stage}-frozen'


def require_frozen(folder):
    problems = gates.verify_sums(folder)
    if problems:
        stop(1, f'{folder} is not an intact freeze: ' + '; '.join(problems[:5]))


def check_pins(cfg):
    if set(cfg.program_sha256) != set(PROGRAMS):
        stop(1, 'the settings do not pin exactly the three coordinator programs')
    for name, digest in cfg.program_sha256.items():
        if gates.sha256(Path(cfg.programs) / name) != digest:
            stop(1, f'{name} is not the pinned version')


def clear_run_folder(cfg):
    if account.exists(cfg.run_folder):
        reviewer(['/bin/chmod', '-R', 'u+w', cfg.run_folder], check=True)
    account.remove_run_path(cfg.run_folder, (cfg.run_folder,))


def fresh_run_folder(cfg, inputs):
    """Empty the run folder and fill it from coordinator files only. `inputs` maps a path in the run folder to its source."""
    clear_run_folder(cfg)
    for part in ('in', 'programs', 'out'):
        account.mkdir(f'{cfg.run_folder}/{part}')
    for relative, source in inputs.items():
        account.put(str(source), f'{cfg.run_folder}/{relative}')    # put() requires the same bytes on arrival
    reviewer(['/bin/chmod', '-R', 'a-w', f'{cfg.run_folder}/in', f'{cfg.run_folder}/programs'], check=True)
    return {relative: gates.sha256(source) for relative, source in inputs.items()}


def sandboxed(cfg, arguments, stdout, stderr):
    profile = (HERE / 'checker_sandbox.sb').read_text()
    command = [*ENV, '/usr/bin/sandbox-exec', '-D', f'RUN={cfg.run_folder}', '-D', f'OUT={cfg.run_folder}/out',
               '-D', f'PARENT={os.path.dirname(cfg.run_folder)}', '-p', profile,
               '/bin/zsh', '-c', 'cd "$1" && shift && exec "$@"', '_', cfg.run_folder, PYTHON, '-E', '-s', '-B', *arguments]
    with open(stdout, 'wb') as out, open(stderr, 'wb') as err:
        return reviewer(command, stdout=out, stderr=err).returncode


def inputs_unchanged(cfg, hashes):
    return [relative for relative, digest in hashes.items() if account.sha(f'{cfg.run_folder}/{relative}') != digest]


def python_version():
    return account.text([*ENV, PYTHON, '-E', '-s', '-c', 'import sys,chess;print(sys.version.split()[0], "python-chess", chess.__version__)'])


def finish(staging, final, verdict, reasons, record):
    record.update({'verdict': verdict, 'reasons': reasons, 'ended': now()})
    (staging / 'run.json').write_text(json.dumps(record, indent=2) + '\n')
    if verdict == 'error':
        failed = final.with_name(f'{final.name}-failed-{time.strftime("%H%M%S")}')
        staging.rename(failed)
        stop(5, f'{final.name}: ' + '; '.join(reasons) + f'. Kept, not frozen: {failed}')
    count = gates.write_sums(staging)
    os.rename(staging, final)
    gates.read_only(final)
    print(time.strftime('%H:%M:%S'), f'frozen {final.name}: {count} files, {verdict}', flush=True)


def staging_folder(final):
    if final.exists():
        stop(1, f'{final} exists; an existing result is never run into again')
    staging = final.with_name(final.name + '.staging')
    if staging.exists():
        stop(1, f'{staging} is left over from an interrupted run; look at it and move it away')
    staging.mkdir(parents=True)
    return staging


def blind(cfg, stage, selector_file, name):
    """Run the shared checker on `selector_file` of the freeze of `stage`; freeze the result as `name`."""
    check_pins(cfg)
    freeze = freeze_folder(cfg, stage)
    require_frozen(freeze)
    selector = freeze / 'workspace' / selector_file
    if not selector.is_file() or selector.is_symlink():
        stop(3, f'no {selector_file} in the {stage} freeze')
    final = method_root(cfg) / name
    staging = staging_folder(final)
    record = {'run': 'blind', 'started': now(), 'frozen stage': stage, 'selector file': selector_file,
              'selector sha256': gates.sha256(selector), 'programs sha256': dict(cfg.program_sha256), 'piece': cfg.piece}
    hashes = fresh_run_folder(cfg, {'in/selector.py': selector, **{f'programs/{p}': Path(cfg.programs) / p for p in PROGRAMS}})
    record['python'] = python_version()
    record['exit'] = sandboxed(cfg, ['programs/review_checker.py', '--selector', 'in/selector.py', '--piece', cfg.piece,
                                     '--output', 'out/result'], staging / 'checker-stdout.txt', staging / 'checker-stderr.txt')
    changed = inputs_unchanged(cfg, hashes)
    if account.exists(f'{cfg.run_folder}/out/result'):
        account.snapshot(f'{cfg.run_folder}/out/result', staging)
    clear_run_folder(cfg)
    verdict, reasons = gates.check_blind(staging, record['exit'], record['selector sha256'],
                                         cfg.program_sha256['review_checker.py'], cfg.piece)
    if changed:
        verdict, reasons = 'error', reasons + [f'inputs changed during the run: {", ".join(changed)}']
    finish(staging, final, verdict, reasons, record)
    if verdict == 'inconclusive':
        stop(4, f'{name}: the blind walk is incomplete. The result is frozen and inconclusive; nothing is compared.')
    return final


def blind_ok(cfg, name):
    """A frozen blind result that may be given to the reviewer and compared: intact, validated, complete."""
    folder = method_root(cfg) / name
    require_frozen(folder)
    record = json.loads((folder / 'run.json').read_text())
    verdict, reasons = gates.check_blind(folder, record['exit'], record['selector sha256'],
                                         cfg.program_sha256['review_checker.py'], cfg.piece)
    if verdict != 'ok' or record.get('verdict') != 'ok':
        stop(4, f'{name} is {verdict}: ' + '; '.join(reasons))
    return folder, record


def compare(cfg, blind_name, name):
    """Compare the selector of the frozen blind result `blind_name` with the author's graph; freeze as `name`."""
    check_pins(cfg)
    problems = gates.check_graph(cfg.graph, cfg.graph_sha256, cfg.graph_method, cfg.source_identity)
    if problems:
        stop(1, '; '.join(problems))
    require_frozen(freeze_folder(cfg, 'stage2'))    # the reviewer's blind assessment comes before any comparison
    result, earlier = blind_ok(cfg, blind_name)
    freeze = freeze_folder(cfg, earlier['frozen stage'])
    require_frozen(freeze)
    selector = freeze / 'workspace' / earlier['selector file']
    if gates.sha256(selector) != earlier['selector sha256']:
        stop(1, f'{selector} is not the selector of {blind_name}')
    final = method_root(cfg) / name
    staging = staging_folder(final)
    record = {'run': 'comparison', 'started': now(), 'blind result': blind_name, 'frozen stage': earlier['frozen stage'],
              'selector file': earlier['selector file'], 'selector sha256': earlier['selector sha256'],
              'programs sha256': dict(cfg.program_sha256), 'piece': cfg.piece,
              'graph': {'sha256': cfg.graph_sha256, 'method': cfg.graph_method, 'source': cfg.source_identity}}
    hashes = fresh_run_folder(cfg, {
        'in/selector.py': selector, 'in/summary.json': result / 'summary.json', 'in/per-start.tsv': result / 'per-start.tsv',
        'in/reached.tsv': result / 'reached.tsv', 'in/graph.tsv': cfg.graph, **{f'programs/{p}': Path(cfg.programs) / p for p in PROGRAMS}})
    record['inputs sha256'] = hashes
    record['python'] = python_version()
    record['paired exit'] = sandboxed(cfg, [
        'programs/review_paired_compare.py', '--selector', 'in/selector.py', '--piece', cfg.piece, '--graph', 'in/graph.tsv',
        '--blind-summary', 'in/summary.json', '--output', 'out/paired.json', '--states', 'out/comparison-states.jsonl',
        '--differences', 'out/differences.jsonl'], staging / 'paired-stdout.txt', staging / 'paired-stderr.txt')
    record['by-board exit'] = sandboxed(cfg, [
        'programs/high_level_review_compare.py', '--graph', 'in/graph.tsv', '--per-start', 'in/per-start.tsv',
        '--reached', 'in/reached.tsv', '--output', 'out/by-board.json'], staging / 'by-board-stdout.txt', staging / 'by-board-stderr.txt')
    changed = inputs_unchanged(cfg, hashes)
    account.snapshot(f'{cfg.run_folder}/out', staging)
    clear_run_folder(cfg)                            # the author's graph leaves the reviewer account here
    verdict, reasons = gates.check_compare(staging, record['paired exit'], record['by-board exit'], record['selector sha256'],
                                           cfg.program_sha256['review_paired_compare.py'], cfg.source_identity, cfg.graph_method)
    if changed:
        verdict, reasons = 'error', reasons + [f'inputs changed during the run: {", ".join(changed)}']
    finish(staging, final, verdict, reasons, record)
    if verdict == 'inconclusive':
        stop(6, f'{name}: ' + '; '.join(reasons) + '. The result is frozen and inconclusive; stage three is not given.')
    return final


def compare_ok(cfg, name):
    folder = method_root(cfg) / name
    require_frozen(folder)
    record = json.loads((folder / 'run.json').read_text())
    verdict, reasons = gates.check_compare(folder, record['paired exit'], record['by-board exit'], record['selector sha256'],
                                           cfg.program_sha256['review_paired_compare.py'], cfg.source_identity, cfg.graph_method)
    if verdict != 'ok' or record.get('verdict') != 'ok':
        stop(6, f'{name} is {verdict}: ' + '; '.join(reasons))
    return folder
