"""Focused numbering migration check; never exports a complete game graph.

Compare all runtime source with a retained commit, allowing only the declared
display-ID and CLI-help substitutions. Optionally compare pre-edit documents
and PGNs. Check every current instruction number against the CLI label list.
"""
import argparse
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from method_tools import SOURCE_FILES, source_digest
from rule_labels import MAPS, RUNTIME_FILES, relabel_runtime_file, translate


def numbering_note(method):
    note = ('Rule numbers identify the phase and the rule within it: **1.1** is the first\n'
            'rule of phase one. **R** and **F**, where present, identify rank and file play.\n')
    if method == 'krk-half':
        note += 'The existing preliminary and optional rules retain zero: **1.0**, **2.R0** and **2.F0**.\n'
    if method == 'krk-quarter':
        note += '**3.2(2)** identifies step 2 of rule **3.2**, not a separate rule.\n'
    return note


def document(method):
    name = method.replace('-half', '-half-board').replace('-quarter', '-quarter-board')
    return ROOT / 'docs/methods' / (name + '-method.md')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='c97619c33acdf39d0e474543db8fa062bee50ed3')
    parser.add_argument('--binary-dir', type=Path, required=True)
    parser.add_argument('--before-docs', type=Path)
    args = parser.parse_args()
    changed = []
    for name in SOURCE_FILES:
        original = subprocess.check_output(['git', 'show', args.base + ':' + name], cwd=ROOT).decode('utf-8').replace('\r\n', '\n')
        actual = (ROOT / name).read_text(encoding='utf-8')
        assert actual == relabel_runtime_file(name, original), (name, 'change beyond rule labels/help')
        if actual != original:
            changed.append(name)
    # A playing-code edit cannot pass the same comparison.
    sample = 'src/kqk/knight_push.rs'
    actual = (ROOT / sample).read_text(encoding='utf-8')
    assert actual + '\n// invented move change\n' != relabel_runtime_file(sample,
        subprocess.check_output(['git', 'show', args.base + ':' + sample], cwd=ROOT).decode().replace('\r\n', '\n'))
    count = 0
    for method, mapping in MAPS.items():
        assert len(mapping) == len(set(mapping.values())), method
        path = document(method)
        text = path.read_text(encoding='utf-8')
        play = re.split(r'(?m)^## (?:Explanations?|Understanding the method)\b', text)[0]
        bullets = re.findall(r'^- \*\*([\w.()]+) ', play, re.M)
        expected = set(mapping.values()) - ({'3.2(2)'} if method == 'krk-quarter' else set())
        assert set(bullets) == expected and len(bullets) == len(expected), (method, bullets, expected)
        assert not re.search(r'^- \*\*[A-Z]+\d', play, re.M)
        binary = args.binary_dir / ('krk_daniel' if method.startswith('krk') else 'kqk_daniel')
        selector = '--' + method.split('-', 1)[1]
        if method == 'krk-half':
            selector = '--half-optimized'  # includes the two optional switch labels
        assert subprocess.check_output([str(binary), 'build-id'], text=True).strip() == source_digest()
        output = subprocess.check_output([str(binary), selector, 'labels'], text=True)
        labels = [line.split()[0] for line in output.splitlines() if not line.startswith('Quick ')]
        assert len(labels) == len(mapping) and set(labels) == set(mapping.values()), (method, labels)
        assert 'WrongRule' not in labels
        if args.before_docs:
            before = (args.before_docs / (method + '.md')).read_text(encoding='utf-8')
            assert text.replace('\n' + numbering_note(method), '', 1) == translate(before, method, protect_squares=True), (method, 'playing prose changed beyond numbering')
        count += len(labels)
    if args.before_docs:
        for before in args.before_docs.glob('*.pgn'):
            path = ROOT / 'docs/methods/examples' / before.name
            method = next((m for m in MAPS if before.name.startswith(m)), 'krk-half')
            assert path.read_text(encoding='utf-8') == translate(before.read_text(encoding='utf-8'), method, protect_squares=True), before.name
    print(f'PASS: {len(MAPS)} methods, {count} numeric labels; documents and CLI agree.')
    print(f'PASS: runtime differs from {args.base[:12]} only in six label tables and one help string ({len(changed)} files).')
    if args.before_docs:
        print('PASS: all six documents and all existing PGNs differ from the pre-edit copies only by numbering and its explanatory note.')
    print('No move selection, priority, continuation, rule order or method memory changed. No full graph generated.')


if __name__ == '__main__':
    main()
