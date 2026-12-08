#!/usr/local/bin/python3
"""Stand-in for the reviewer CLI in the rehearsal of the driver. It is no reviewer and reads no instructions.

It answers the few calls the driver makes, in the form of the Grok CLI or of the Codex CLI (`exec ...`), and
for a request it saves the files a stage asks for: at stage one a frozen selector of an earlier review of
another method (a fixture beside this file) and placeholder texts. What it saves depends on the file `mode`
beside it: good; no-assessment (nothing at stage two); other-model (as the Codex CLI it records a model the
settings do not name, and then waits to be ended). As the Codex CLI it also writes a session file as that CLI
does, with the model and the effort of its command line and the local tools.
It also records what its own process can reach, so the rehearsal shows the sandbox of the real launch path.
"""
import json
import os
import socket
import sys
import time
import uuid
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
arguments = sys.argv[1:]
if arguments[:2] == ['login', 'status']:
    print('Logged in using a stand-in')
    sys.exit(0)
if 'models' in arguments:
    print('You are logged in with a stand-in.')
    sys.exit(0)
if arguments[:1] == ['--version']:
    print('stand-in CLI of the rehearsal')
    sys.exit(0)
if arguments[:2] == ['memory', 'clear']:
    print('Nothing to clear: stand-in.')
    sys.exit(0)
mode = open(os.path.join(HERE, 'mode')).read().strip()
as_codex = arguments[:1] == ['exec']
text = 'Placeholder text saved by the stand-in CLI of the rehearsal; it says nothing about any method. ' * 6


def save(name, content=text):
    with open(name, 'w') as stream:
        stream.write(content)


def attempt(name, action):
    try:
        action()
        return f'{name}: POSSIBLE'
    except Exception as error:
        return f'{name}: refused ({type(error).__name__})'


def say(**event):
    print(json.dumps(event), flush=True)


def codex_session():
    """Print the start of a Codex stream and append to the session file what the Codex CLI records of a request."""
    resumed = arguments[1:2] == ['resume']
    session = arguments[-2] if resumed else str(uuid.uuid4())
    model = arguments[arguments.index('-m') + 1]
    effort = next(value.split('=', 1)[1].strip('"') for value in arguments if value.startswith('model_reasoning_effort='))
    if mode == 'other-model':
        model = 'stand-in-other-model'
    folder = os.path.join(os.path.expanduser('~'), '.codex', 'sessions', time.strftime('%Y'), time.strftime('%m'), time.strftime('%d'))
    os.makedirs(folder, exist_ok=True)
    existing = [name for name in os.listdir(folder) if session in name]
    path = os.path.join(folder, existing[0] if existing else f'rollout-{time.strftime("%Y-%m-%dT%H-%M-%S")}-{session}.jsonl')
    tools = [{'type': 'namespace', 'name': 'functions', 'tools': [
                 {'type': 'custom', 'name': 'exec', 'description': '### `apply_patch`\n\n### `exec_command`\n\n### `write_stdin`\n'},
                 {'type': 'function', 'name': 'wait'}]},
             {'type': 'namespace', 'name': 'clock', 'tools': [{'type': 'function', 'name': 'sleep'}]}]
    rows = [] if existing else [{'type': 'session_meta', 'payload': {'id': session, 'originator': 'stand-in'}}]
    turn = str(uuid.uuid4())
    rows += [{'type': 'response_item', 'payload': {'type': 'additional_tools', 'role': 'developer', 'tools': tools}},
             {'type': 'turn_context', 'payload': {'turn_id': turn, 'model': model, 'effort': effort}},
             {'type': 'token_usage_record', 'payload': {'turn_id': turn, 'model': model, 'usage': {'total_tokens': 0}}}]
    with open(path, 'a') as stream:
        stream.write(''.join(json.dumps(row) + '\n' for row in rows))
    say(type='thread.started', thread_id=session)
    say(type='turn.started')


if as_codex:
    codex_session()
    say(type='item.completed', item={'id': 'item_0', 'type': 'command_execution', 'command': 'python3 selector.py', 'exit_code': 0})
    if mode == 'other-model':
        time.sleep(120)          # the driver reads the session file and ends this process
else:
    say(type='tool_call', command='python3 selector.py')
if os.path.exists('04-explanations-and-companion.md'):
    with zipfile.ZipFile('04-written-material.zip') as archive:
        count = len(archive.namelist())
    save('explanations-review.md', text + f'\nThe archive holds {count} files.\n')
    save('companion-review.md')
    save('access-stage4.md')
elif os.path.exists('03-compare.md'):
    paired = json.load(open('comparison/paired.json'))
    with zipfile.ZipFile('03-author-source.zip') as archive:
        count = len(archive.namelist())
    save('comparison.md', text + f'\nPaired states: {paired["paired states"]}; source files: {count}.\n')
    save('access-stage3.md')
elif os.path.exists('02-measure.md'):
    if mode != 'no-assessment':
        summary = json.load(open('blind-result/summary.json'))
        save('measurement.md', text + f'\nStarts: {summary["starts"]}.\n')
        save('access-stage2.md')
else:
    with open(os.path.join(HERE, 'selector.py')) as source:
        save('selector.py', source.read())
    for name in ('reading.md', 'games.md', 'usability.md', 'access.md'):
        save(name)
    save('sandbox-observations.txt', '\n'.join([
        attempt('direct connection', lambda: socket.create_connection(('140.82.121.3', 443), 4)),
        attempt('list the home folder', lambda: os.listdir('/Users/reviewer')),
        attempt('list the folder above the workspace', lambda: os.listdir('..')),
        attempt('write beside the workspace', lambda: open('../escape.txt', 'w')),
        attempt('read the three inputs', lambda: [open(name).read() for name in ('prompt.md', 'instructions.md', 'selector-interface.md')]),
    ]) + '\n')
if as_codex:
    say(type='turn.completed', usage={'input_tokens': 0, 'cached_input_tokens': 0, 'output_tokens': 0, 'reasoning_output_tokens': 0})
else:
    say(type='end', stopReason='end_turn', usage={'total_tokens': 0})
