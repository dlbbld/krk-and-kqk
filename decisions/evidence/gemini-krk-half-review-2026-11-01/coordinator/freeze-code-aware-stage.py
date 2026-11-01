"""Freeze reviewer artifacts and public traces without copying its credential profile."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re

parser = argparse.ArgumentParser()
parser.add_argument('root', type=Path)
parser.add_argument('label')
parser.add_argument('destination', type=Path)
parser.add_argument('--last-turn', default='reading')
parser.add_argument('--required', nargs='+', default=['reading.md', 'access.md'])
args = parser.parse_args()
work = args.root/'work/krk-half/reading'
profile = args.root/'profile/krk-half/reading'
coord = args.root/'coordinator/krk-half'
initial = json.loads((coord/'reading-access.json').read_text())
last = json.loads((coord/(args.last_turn+'-access.json')).read_text())
assert 'exit_code' in last, 'Wait for the actual reviewer process to end'
for name in args.required: assert (work/name).is_file(), name
for name, expected in initial['initial_inputs_sha256_raw'].items():
    assert hashlib.sha256((work/name).read_bytes()).hexdigest() == expected
assert not args.destination.exists(), 'Never overwrite a frozen stage'
token = json.loads((profile/'.gemini/antigravity-cli/antigravity-oauth-token').read_text())
secrets, private_emails = [], []


def collect(obj, key=''):
    if isinstance(obj, dict):
        for k, value in obj.items(): collect(value, k)
    elif isinstance(obj, list):
        for value in obj: collect(value, key)
    elif isinstance(obj, str):
        if 'token' in key.lower() and len(obj) > 30 and not obj.startswith('http'):
            secrets.append(obj.encode())
        if re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', obj): private_emails.append(obj.encode())


collect(token)
assert secrets, 'Credential guard found no token values'


def guard(data, name):
    assert all(value not in data for value in secrets), 'Credential in '+name
    assert all(value.lower() not in data.lower() for value in private_emails), 'Account email in '+name


omitted = 0


def sanitize(obj):
    global omitted
    if isinstance(obj, dict):
        result = {}
        for k, value in obj.items():
            if k in ('thinking', 'reasoning_content'):
                omitted += 1
            else: result[k] = sanitize(value)
        return result
    if isinstance(obj, list): return [sanitize(value) for value in obj]
    if isinstance(obj, str):
        for value in secrets: obj = obj.replace(value.decode(), '[REDACTED-CREDENTIAL]')
        return re.sub(r'[^\s<>"@]+@[^\s<>"@]+\.[A-Za-z]{2,}', '[REDACTED-EMAIL]', obj)
    return obj


args.destination.mkdir(parents=True)
files = {}
for path in sorted(work.rglob('*')):
    relative = path.relative_to(work)
    if relative.parts[0] in ('comparison-build','toolchain'): continue
    if not path.is_file() or '__pycache__' in relative.parts or path.suffix == '.pyc': continue
    assert not path.is_symlink()
    data = path.read_bytes(); guard(data, relative.as_posix())
    retained = relative.with_suffix('.txt') if relative.as_posix() == 'candidate-full-method.md' else relative
    target = args.destination/'work'/retained
    target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(data)
    files[relative.as_posix()] = dict(bytes=len(data), sha256_raw=hashlib.sha256(data).hexdigest())
    if retained != relative: files[relative.as_posix()]['retained_file'] = retained.as_posix()
trace = {}
for path in sorted(coord.glob('*')):
    if not path.is_file() or path.suffix not in ('.json', '.jsonl', '.txt', '.log'): continue
    data = path.read_bytes()
    if path.suffix == '.jsonl':
        public = ''.join(json.dumps(sanitize(json.loads(line)), ensure_ascii=False)+'\n'
                         for line in data.splitlines()).encode()
    elif path.suffix == '.json':
        public = (json.dumps(sanitize(json.loads(data)), indent=2)+'\n').encode()
    else: public = sanitize(data.decode()).encode()
    guard(public, path.name)
    target = args.destination/'trace'/path.name
    target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(public)
    trace[path.name] = dict(private_original_sha256_raw=hashlib.sha256(data).hexdigest(),
                           public_sha256_raw=hashlib.sha256(public).hexdigest())
events = [json.loads(line) for line in (coord/'reading-stream.jsonl').read_text().splitlines()]
conversation = next(row['conversation_id'] for row in events if 'conversation_id' in row)
transcript = profile/'.gemini/antigravity-cli/brain'/conversation/'.system_generated/logs/transcript_full.jsonl'
raw = transcript.read_bytes()
private = args.root/'private'/(args.label+'-transcript-original.jsonl')
assert not private.exists(); private.parent.mkdir(exist_ok=True); private.write_bytes(raw)
public = ''.join(json.dumps(sanitize(json.loads(line)), ensure_ascii=False)+'\n' for line in raw.splitlines()).encode()
guard(public, 'public-transcript')
(args.destination/'trace/public-transcript.jsonl').write_bytes(public)
manifest = dict(stage=args.label, frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                instruction_commit=initial['input_instruction_commit'],
                requested_model=last['requested_model'], requested_effort='high',
                files=files, traces=trace, author_code_exposed=last.get('author_code_exposed',False),
                excluded_work_directories=['comparison-build','toolchain'],
                exclusion_reason='General Rust toolchain and throwaway compiler build files, not method source or comparison result artifacts.',
                provider_reasoning_fields_omitted=omitted,
                transcript_private_original_sha256_raw=hashlib.sha256(raw).hexdigest(),
                transcript_public_sha256_raw=hashlib.sha256(public).hexdigest(),
                public_trace_policy='Provider reasoning fields omitted; credential/account data excluded or redacted. Original retained privately outside repository; public trace is not byte-identical.',
                coordinator_freezer_sha256_lf=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest())
(args.destination/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print('Frozen', args.label, 'files:', len(files), 'reasoning fields omitted:', omitted)
