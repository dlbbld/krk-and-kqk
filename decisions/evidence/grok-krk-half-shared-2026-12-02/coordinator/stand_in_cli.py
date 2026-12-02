#!/usr/local/bin/python3
"""Stand-in for the reviewer CLI in the rehearsal of the driver. It is no reviewer and reads no instructions.

It answers the few calls the driver makes, and for a request it saves the files a stage asks for: at stage one
a frozen selector of an earlier review of another method (a fixture beside this file) and placeholder texts.
What it saves depends on the file `mode` beside it: good, or no-assessment (nothing at stage two).
It also records what its own process can reach, so the rehearsal shows the sandbox of the real launch path.
"""
import json
import os
import socket
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
arguments = sys.argv[1:]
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


print(json.dumps({'type': 'tool_call', 'command': 'python3 selector.py'}), flush=True)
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
print(json.dumps({'type': 'end', 'stopReason': 'end_turn', 'usage': {'total_tokens': 0}}), flush=True)
