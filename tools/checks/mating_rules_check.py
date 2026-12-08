#!/usr/bin/env python3
"""Only an instruction whose text announces mate may deliver mate.

For each of the three methods the instruction part of the method document is
read rule by rule and manoeuvre step by manoeuvre step. A text announces mate
without condition (": mate", "This is mate", "That is mate") or under a
condition ("... is mate", "If this move gives checkmate"). Every White choice
of an exported graph is then looked up by its rule number and title:

- every label of the graph must be a rule or step of the document;
- a choice that ends the game must carry a label whose text announces mate;
- a choice whose text announces mate without condition must end the game.

The graph verifier (tools/method_graph.py) establishes that an ending
without a Black reply is checkmate; this check adds which rules may end it.
Knight Follow also has tools/checks/kqk_terminal_choices_check.py, which
replays every checking choice.

Usage: mating_rules_check.py METHOD graph.tsv [--json receipt.json]
METHOD is krk-half, krk-quarter or kqk-knight-follow.
"""
import collections
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
DOCUMENT = {'krk-half': 'docs/methods/krk-half-board-method.md',
            'krk-quarter': 'docs/methods/krk-quarter-board-method.md',
            'kqk-knight-follow': 'docs/methods/kqk-knight-follow-method.md'}
# A manoeuvre printed in a section of its own belongs to the rules that call it.
SECTION = {'Rare corner start mate': ('1.1', '2.1')}

RULE = re.compile(r'- \*\*(\d\.\S+) (.+?)\.\*\*\s*(.*)')
STEP = re.compile(r'\s*(\d+)\. \*\*(.+?)\.\*\*\s*(.*)')
ALWAYS = re.compile(r': mate\b|\bThis is mate\b|\bThat is mate\b')
SOMETIMES = re.compile(r'\bis mate\b|\bgives checkmate\b')


def instructions(method, text=None):
    """{(number, title): text} for every rule and every manoeuvre step."""
    if text is None:
        text = (ROOT / DOCUMENT[method]).read_text(encoding='utf-8')
    start, end = text.index('\n## Playing instructions'), text.index('\n## Explanations')
    entries, parents, current = collections.defaultdict(str), (), None
    for line in text[start:end].splitlines():
        if line.startswith('#'):
            title = line.lstrip('# ').strip()
            called = re.search(r'\((\d\.\S+)\)$', title)
            if called:
                parents = (called.group(1),)
            elif title in SECTION:
                parents = SECTION[title]
            elif not line.startswith('####'):
                parents = ()
            current = None
            continue
        rule, step = RULE.match(line), STEP.match(line)
        if rule:
            parents, current = (rule.group(1),), [(rule.group(1), rule.group(2))]
            rest = rule.group(3)
        elif step and parents:
            current = [(f'{parent}({step.group(1)})', step.group(2)) for parent in parents]
            rest = step.group(3)
        elif line.startswith('**Note'):
            current, rest = None, ''
        else:
            rest = line.strip()
        for key in current or ():
            entries[key] += ' ' + rest
    return dict(entries)


def announcement(text):
    return 'always' if ALWAYS.search(text) else 'sometimes' if SOMETIMES.search(text) else 'never'


def audit(method, lines, document=None):
    """Return the receipt; receipt['problems'] is empty when the graph agrees with the text."""
    announced = {key: announcement(text) for key, text in instructions(method, document).items()}
    choices = {}
    for line in lines:
        f = line.rstrip('\n').split('\t')
        if f[0] != 'edge':
            continue
        number, _, title = f[6].partition(' ')
        key = (f[1], f[2])
        assert choices.setdefault(key, [(number, title), False])[0] == (number, title), key
        choices[key][1] |= f[4] == '-'
    counts = collections.defaultdict(lambda: [0, 0])
    for label, mate in choices.values():
        counts[label][mate] += 1
    problems = []
    for label, (replies, mates) in sorted(counts.items()):
        kind = announced.get(label)
        name = ' '.join(label)
        if kind is None:
            problems.append(f'{name}: not a rule or step of the document')
        elif mates and kind == 'never':
            problems.append(f'{name}: {mates} choices mate, but the text announces no mate')
        elif replies and kind == 'always':
            problems.append(f'{name}: the text announces mate, but {replies} choices leave a reply')
    return {'method': method,
            'instructions that announce mate': {' '.join(k): v for k, v in sorted(announced.items()) if v != 'never'},
            'choices': len(choices),
            'mating choices by instruction': {' '.join(k): v[1] for k, v in sorted(counts.items()) if v[1]},
            'problems': problems}


def main():
    method, graph = sys.argv[1], sys.argv[2]
    with open(graph, encoding='utf-8') as stream:
        receipt = audit(method, stream)
    assert receipt['choices'] and receipt['mating choices by instruction']
    text = json.dumps(receipt, indent=1)
    if '--json' in sys.argv:
        Path(sys.argv[sys.argv.index('--json') + 1]).write_text(text + '\n', encoding='utf-8')
    print(text)
    return 1 if receipt['problems'] else 0


if __name__ == '__main__':
    sys.exit(main())
