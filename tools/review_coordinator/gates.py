"""Checks the coordinator makes before anything is frozen or given to the reviewer.

Pure functions on coordinator-side files: no reviewer account, no network, no chess. controls.py runs them
on deliberately faulty inputs.
"""
import ast
import collections
import hashlib
import json
import os
import re
from pathlib import Path

REQUIRED = {
    'stage1': ('reading.md', 'selector.py', 'games.md', 'usability.md', 'access.md'),
    'stage2': ('measurement.md',),
    'stage3': ('comparison.md',),
    'stage4': ('explanations-review.md', 'companion-review.md'),
}
STAGES = ('stage1', 'stage2', 'stage3', 'stage4')
SELECTOR_FUNCTIONS = ('start_memory', 'decide', 'after_reply')
MINIMUM_BYTES = 200
IGNORED_PARTS = ('__pycache__', 'target', '.DS_Store')


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def files(folder):
    """Relative paths of the regular files below a folder; links are not followed."""
    out = []
    for base, folders, names in os.walk(folder):
        folders[:] = [name for name in folders if not os.path.islink(os.path.join(base, name))]
        for name in names:
            path = os.path.join(base, name)
            if os.path.isfile(path) and not os.path.islink(path):
                out.append(os.path.relpath(path, folder).replace(os.sep, '/'))
    return sorted(out)


def read_only(folder):
    """Remove write permission from a frozen folder and everything in it."""
    for base, folders, names in os.walk(folder):
        for name in names + folders:
            path = os.path.join(base, name)
            if not os.path.islink(path):
                os.chmod(path, os.stat(path).st_mode & ~0o222)
    os.chmod(folder, os.stat(folder).st_mode & ~0o222)


def write_sums(folder):
    lines = [f'{sha256(os.path.join(folder, name))}  ./{name}\n' for name in files(folder) if name != 'SHA256SUMS']
    Path(folder, 'SHA256SUMS').write_text(''.join(lines))
    return len(lines)


def verify_sums(folder):
    """Problems of a frozen folder against its SHA256SUMS: missing list, missing file, changed file, added file."""
    listing = Path(folder, 'SHA256SUMS')
    if not listing.is_file():
        return [f'{folder}: no SHA256SUMS']
    problems, listed = [], set()
    for line in listing.read_text().splitlines():
        digest, name = line.split('  ', 1)
        name = name[2:] if name.startswith('./') else name
        listed.add(name)
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            problems.append(f'{name}: missing')
        elif sha256(path) != digest:
            problems.append(f'{name}: changed')
    if not listed:
        problems.append(f'{folder}: empty SHA256SUMS')
    problems += [f'{name}: not in SHA256SUMS' for name in files(folder) if name not in listed and name != 'SHA256SUMS']
    return problems


def load_json(path):
    try:
        return json.loads(Path(path).read_text()), None
    except FileNotFoundError:
        return None, f'{os.path.basename(path)} is missing'
    except (ValueError, UnicodeDecodeError) as error:
        return None, f'{os.path.basename(path)} is not readable JSON ({type(error).__name__})'


def check_blind(folder, exit_code, selector_sha, checker_sha, piece):
    """('ok' | 'inconclusive' | 'error', reasons) for a blind result copied back from the checker run."""
    if exit_code not in (0, 1):
        return 'error', [f'the checker exited {exit_code}; 0 and 1 are its only results']
    summary, problem = load_json(os.path.join(folder, 'summary.json'))
    if problem:
        return 'error', [problem]
    reasons = []
    for name in ('per-start.tsv', 'reached.tsv', 'findings.jsonl'):
        if not os.path.isfile(os.path.join(folder, name)):
            reasons.append(f'{name} is missing')
    for key in ('starts', 'exploration complete', 'selector_sha256', 'checker_sha256', 'piece',
                'starts that mate under every option and reply', 'findings recorded in findings.jsonl'):
        if not isinstance(summary, dict) or key not in summary:
            reasons.append(f'summary.json lacks "{key}"')
    if reasons:
        return 'error', reasons
    if summary['selector_sha256'] != selector_sha:
        reasons.append('summary.json names another selector than the frozen one')
    if summary['checker_sha256'] != checker_sha:
        reasons.append('summary.json names another checker than the pinned one')
    if summary['piece'] != piece:
        reasons.append('summary.json names another piece')
    if not isinstance(summary['starts'], int) or summary['starts'] <= 0:
        reasons.append('summary.json reports no start')
    with open(os.path.join(folder, 'findings.jsonl')) as stream:
        if sum(1 for line in stream if line.strip()) != summary['findings recorded in findings.jsonl']:
            reasons.append('findings.jsonl does not hold the number of findings summary.json states')
    if reasons:
        return 'error', reasons
    if summary['exploration complete'] is not True:
        return 'inconclusive', ['the blind walk is incomplete']
    return 'ok', []


def check_compare(folder, paired_exit, board_exit, selector_sha, compare_sha, graph_source, graph_method):
    """('ok' | 'inconclusive' | 'error', reasons). A completed disagreement is 'ok': the reviewer assesses it."""
    paired, problem = load_json(os.path.join(folder, 'paired.json'))
    if problem:
        return 'error', [problem + f' (paired comparison exited {paired_exit})']
    if paired_exit not in (0, 1, 2):
        return 'error', [f'the paired comparison exited {paired_exit}; 0, 1 and 2 are its only results']
    reasons = []
    for key in ('comparison complete', 'selector_sha256', 'program_sha256'):
        if not isinstance(paired, dict) or key not in paired:
            reasons.append(f'paired.json lacks "{key}"')
    if reasons:
        return 'error', reasons
    if paired['selector_sha256'] != selector_sha:
        reasons.append('paired.json names another selector than the frozen one')
    if paired['program_sha256'] != compare_sha:
        reasons.append('paired.json names another comparison program than the pinned one')
    if reasons:
        return 'error', reasons
    if paired_exit == 2 or paired['comparison complete'] is not True:
        if paired_exit != 2 or paired['comparison complete'] is True:
            return 'error', ['the paired comparison\'s exit and its "comparison complete" contradict each other']
        return 'inconclusive', ['the paired comparison did not complete: ' + str(paired.get('reason', 'no reason given'))]
    for key in ('complete equivalence on every paired state', 'established', 'differences', 'graph'):
        if key not in paired:
            reasons.append(f'paired.json lacks "{key}"')
    if reasons:
        return 'error', reasons
    graph = paired['graph'] if isinstance(paired['graph'], dict) else {}
    if graph.get('source') != graph_source or graph.get('method') != graph_method:
        reasons.append(f'paired.json compared with another graph: {graph.get("method")}, {graph.get("source")}')
    if (paired_exit == 0) != (paired['complete equivalence on every paired state'] is True):
        reasons.append('the paired comparison\'s exit and its verdict contradict each other')
    if not os.path.isfile(os.path.join(folder, 'differences.jsonl')):
        reasons.append('differences.jsonl is missing')
    if board_exit not in (0, 1):
        reasons.append(f'the board comparison exited {board_exit}; 0 and 1 are its only results')
    board, problem = load_json(os.path.join(folder, 'by-board.json'))
    if problem:
        reasons.append(problem)
    elif not isinstance(board, dict) or not isinstance(board.get('passed'), bool):
        reasons.append('by-board.json has no verdict')
    elif board_exit in (0, 1) and (board_exit == 0) != board['passed']:
        reasons.append('the board comparison\'s exit and its verdict contradict each other')
    return ('error', reasons) if reasons else ('ok', [])


def check_graph(path, expected_sha, expected_method, expected_source):
    reasons = []
    if not os.path.isfile(path):
        return [f'{path} is missing']
    with open(path) as stream:
        head = [stream.readline().rstrip('\n').split('\t') for _ in range(2)]
    if head[0] != ['source', expected_source]:
        reasons.append(f'the graph\'s source header is {head[0]}, expected {expected_source}')
    if head[1] != ['method', expected_method]:
        reasons.append(f'the graph\'s method header is {head[1]}, expected {expected_method}')
    if sha256(path) != expected_sha:
        reasons.append('the graph\'s SHA-256 is not the pinned one')
    return reasons


def selector_problem(path):
    try:
        tree = ast.parse(Path(path).read_text())
    except (SyntaxError, ValueError, UnicodeDecodeError) as error:
        return f'does not parse as Python ({type(error).__name__})'
    defined = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)}
    lacking = [name for name in SELECTOR_FUNCTIONS if name not in defined]
    return f'does not define {", ".join(lacking)}' if lacking else None


def kept(name):
    return not any(part in IGNORED_PARTS or part.endswith('.pyc') for part in Path(name).parts)


def protected(stage, freezes, given):
    """Files of earlier stages that must be unchanged at `stage`: deliverables, selectors, access records, inputs.

    freezes: {earlier stage: its frozen workspace folder}; given: {relative path: sha256} of every input supplied so far.
    """
    out = dict(given)
    for earlier, folder in freezes.items():
        for name in files(folder):
            base = os.path.basename(name)
            if kept(name) and (name in REQUIRED[earlier] or re.fullmatch(r'selector.*\.py', base) or 'access' in base.lower()):
                out.setdefault(name, sha256(os.path.join(folder, name)))
    return out


def check_deliverables(stage, candidate, freezes, given):
    """(missing, violations, notes) for a copy of the reviewer's workspace taken after `stage` ended.

    missing: what the stage's request asks for and the copy lacks; the session is resumed for these.
    violations: an earlier frozen deliverable or a supplied input is changed or gone; the driver stops.
    notes: other earlier files that changed; recorded, no stop.
    """
    missing, violations, notes = [], [], []
    for name in REQUIRED[stage]:
        path = os.path.join(candidate, name)
        if not os.path.isfile(path) or os.path.islink(path):
            missing.append(name)
        elif os.path.getsize(path) < MINIMUM_BYTES:
            missing.append(f'{name} (only {os.path.getsize(path)} bytes)')
        elif name == 'selector.py' and selector_problem(path):
            missing.append(f'{name} ({selector_problem(path)})')
    if stage != 'stage1':
        earlier = set()
        for folder in freezes.values():
            earlier.update(files(folder))
        new = [name for name in files(candidate) if kept(name) and name not in earlier and name not in given
               and 'access' in os.path.basename(name).lower() and os.path.getsize(os.path.join(candidate, name)) >= 100]
        if not new:
            missing.append('a dated access addendum for this stage, as a new file with "access" in its name')
    for name, digest in sorted(protected(stage, freezes, given).items()):
        path = os.path.join(candidate, name)
        if not os.path.isfile(path) or os.path.islink(path):
            violations.append(f'{name}: gone')
        elif sha256(path) != digest:
            violations.append(f'{name}: changed since it was frozen or supplied')
    guarded = protected(stage, freezes, given)
    for earlier, folder in freezes.items():
        for name in files(folder):
            path = os.path.join(candidate, name)
            if kept(name) and name not in guarded and (not os.path.isfile(path) or sha256(path) != sha256(os.path.join(folder, name))):
                notes.append(f'{name}: working file of {earlier} changed or removed')
    return missing, violations, sorted(set(notes))


URL = re.compile(r'https?://[^\s"\'\\)>\]]+')
PATH = re.compile(r'(?<![\w.])(/(?:Users|private|tmp|var|Library|opt|usr|etc|Volumes|Applications|System|bin|home)(?:/[^\s"\'\\:,;)(\]`*<>|]*)?)')
LOCAL_HOSTS = ('localhost', '127.0.0.1', '[::1]')


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


def audit_access(streams, proxy_records, workspace, expected_refusals, allowed_home=('/Users/reviewer/.grok', '/Users/reviewer/.cargo', '/Users/reviewer/.rustup')):
    """(report, concerns) from a stage's run streams and the proxy's records for that stage.

    Every web address and every absolute path anywhere in the streams is listed. A concern is: a web address
    that is not local; a path in a home folder or on another volume outside the workspace and the CLI's own
    folders; a host the proxy refused other than the expected ones; a host the proxy allowed outside the
    provider's; an unreadable line. Concerns stop the driver until the coordinator has read the report.
    """
    kinds, paths, urls, unparsed = collections.Counter(), collections.Counter(), collections.Counter(), 0
    for stream in streams:
        with open(stream) as lines:
            for line in lines:
                try:
                    event = json.loads(line)
                except ValueError:
                    unparsed += 1
                    continue
                kinds[str(event.get('type')) if isinstance(event, dict) else '?'] += 1
                for text in strings(event):
                    for found in URL.findall(text):
                        urls[found] += 1
                    for found in PATH.findall(text):
                        if found == workspace or found.startswith(workspace + '/'):
                            found = '<workspace>'
                        found = re.sub(r'^(/Users/reviewer/\.grok/sessions)/.*', r'\1/…', found)
                        found = re.sub(r'^(/Library/Frameworks/Python\.framework/.*/site-packages/[^/]+)/.*', r'\1/…', found)
                        found = re.sub(r'^(/Library/Frameworks/Python\.framework/Versions/[^/]+/lib/python[^/]+)/(?!site-packages).*', r'\1/(stdlib)…', found)
                        found = re.sub(r'^(/Users/reviewer/\.(?:cargo|rustup))/.*', r'\1/…', found)
                        paths[found] += 1
    hosts = collections.Counter((record.get('verdict'), record.get('host')) for record in proxy_records if 'host' in record)
    other = collections.Counter(record.get('verdict') for record in proxy_records if 'host' not in record)
    concerns = []
    if unparsed:
        concerns.append(f'{unparsed} stream lines are not JSON')
    for found in sorted(urls):
        host = re.sub(r'^https?://', '', found).split('/')[0].split('@')[-1]
        if host.rsplit(':', 1)[0] not in LOCAL_HOSTS and host not in LOCAL_HOSTS:
            concerns.append(f'web address in the stream: {found}')
    for found in sorted(paths):
        if found.startswith(('/Users', '/Volumes', '/home')) and found not in ('/Users', '/Users/reviewer', '/Users/reviewer/'):
            if not any(found == base or found.startswith(base + '/') for base in allowed_home):
                concerns.append(f'path outside the workspace: {found}')
    for (verdict, host), count in sorted(hosts.items(), key=str):
        if verdict == 'refused' and host not in expected_refusals:
            concerns.append(f'the proxy refused {host} ({count} times)')
        if verdict not in ('refused', 'allowed', 'allowed, upstream failed'):
            concerns.append(f'unknown proxy verdict {verdict} for {host}')
    for verdict, count in sorted(other.items(), key=str):
        if verdict != 'started':
            concerns.append(f'the proxy recorded "{verdict}" {count} times')
    report = [f'events: {sum(kinds.values())} {dict(kinds.most_common(8))}', 'WEB ADDRESSES IN THE STREAM']
    report += [f'  {count} {found}' for found, count in urls.most_common()] or ['  none']
    report += ['PATHS IN THE STREAM'] + [f'  {count} {found}' for found, count in sorted(paths.items())]
    report += ['HOSTS AT THE PROXY'] + ([f'  {count} {verdict} {host}' for (verdict, host), count in sorted(hosts.items(), key=str)] or ['  none'])
    report += ['CONCERNS'] + ([f'  {line}' for line in concerns] or ['  none'])
    return '\n'.join(report) + '\n', concerns
