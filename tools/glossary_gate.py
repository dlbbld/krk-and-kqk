"""Check the shared definition inventory, its scope metadata and exported inputs.

This is a text/dependency gate, not a proof of semantic equivalence. Review must
register new technical terms and check the positions in which rules use them.
"""
import json
from pathlib import Path
import re

from make_instruction_litmus import METHODS, instruction_excerpt

ROOT = Path(__file__).resolve().parents[1]
ENTRY = re.compile(r'(?ms)^## ([^\n]+)\n(.*?)(?=^## |\Z)')
HEADING = re.compile(r'(?m)^\*\*([^*\n]+)\.\*\*')


def normal(text):
    return ' '.join(text.replace('**', '').split())


def pattern(form):
    # Hyphenation and wrapping are typography, not another technical name.
    words = form.lower().split()
    if words[-1].endswith('s'):
        words[-1] = words[-1][:-1]
    return re.compile(r'(?<![\w-])' + r'[\s-]+'.join(map(re.escape, words)) + r's?(?!\w)', re.I)


def read_glossary(text, inventory=None):
    if inventory is None:
        inventory = json.loads((ROOT / 'tools/glossary_inventory.json').read_text(encoding='utf-8'))
    entries = {}
    sections = {m[1]: m[2].strip() for m in ENTRY.finditer(text)}
    for meta in inventory:
        # A short name used in both groups has a group-qualified heading.
        body = sections.get(meta.get('heading', meta['name']), '')
        title = re.match(r'\*\*(.+?)\.\*\*', body)
        if not title or title[1] != meta['name']:
            raise ValueError('glossary entry missing or renamed: ' + meta['name'])
        key = meta['id']
        if key in entries:
            raise ValueError('duplicate glossary id: ' + key)
        if len(re.split(r'\n\s*\n', body)) != meta['paragraphs']:
            raise ValueError('definition paragraph inventory differs: ' + key)
        variants = {}
        for method, variant in meta.get('method_definitions', {}).items():
            definition = sections.get(variant['heading'], '')
            if not definition.startswith('**' + meta['name'] + '.**'):
                raise ValueError('missing method definition: ' + variant['heading'])
            if len(re.split(r'\n\s*\n', definition)) != variant['paragraphs']:
                raise ValueError('method definition paragraph inventory differs: ' + key)
            variants[method] = dict(variant, definition=definition)
        entries[key] = dict(meta, definition=body, method_definitions=variants)
    unregistered = [name for name, body in sections.items()
                    if body.startswith('**') and name not in ({e.get('heading', e['name']) for e in inventory} | {v['heading'] for e in inventory for v in e.get('method_definitions', {}).values()})]
    if unregistered:
        raise ValueError('unregistered glossary definitions: ' + ', '.join(unregistered))
    if not entries:
        raise ValueError('empty glossary inventory')
    return entries


def rows(text):
    result = []
    words = text.replace('## How to follow the instructions', '## How to play').replace('## Definitions', '## The words').split('## The words', 1)[-1].split('## How to play', 1)[0]
    for line in words.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) == 4 and all(re.fullmatch('[a-h][1-8]', c) for c in cells):
            result.append(tuple(cells))
    return result


def master_rows(glossary_text, method_key):
    """The finishing table a queen method must carry, and whether it is the method's own.

    A method with a section 'Queen finishing table (<method>)' uses that table;
    every other queen method uses the shared one.
    """
    sections = {m[1]: m[2] for m in ENTRY.finditer(glossary_text)}
    own = sections.get(f'Queen finishing table ({method_key})')
    if own is not None:
        return rows(own), True
    return rows(sections.get('Shared queen finishing table', '')), False


def check_glossary(glossary_text=None, documents=None, excerpt_builder=instruction_excerpt, inventory=None):
    if glossary_text is None:
        glossary_text = (ROOT / 'docs/glossary.md').read_text(encoding='utf-8')
    if documents is None:
        documents = {m.key: (ROOT / 'docs/methods' / m.source).read_text(encoding='utf-8') for m in METHODS}
    problems = []
    try:
        entries = read_glossary(glossary_text, inventory)
    except (ValueError, KeyError, json.JSONDecodeError) as exc:
        return ['glossary inventory: ' + str(exc)]
    names = {}
    for key, entry in entries.items():
        name = ' '.join(word[:-1] if word.endswith('s') and not word.endswith('ss') else word
                        for word in re.findall(r'[a-z]+', entry['name'].lower()))
        # Terms are unique within each group (KRK, KQK); shared terms in both.
        groups = [entry['group']] if entry.get('group') else ['krk', 'kqk']
        for group in groups:
            if (group, name) in names:
                problems.append(f'duplicate term name: {entry["name"]}')
            names[(group, name)] = key
        if not entry.get('scope') or len(set(entry.get('branches', []))) != len(entry.get('branches', [])):
            problems.append(f'{key}: missing scope or repeated branch')
        if len(entry['methods']) != len(set(entry['methods'])):
            problems.append(f'{key}: duplicate method in inventory')
        if entry.get('chess_source') and not entry.get('relation'):
            problems.append(f'{key}: chess source needs its relation to the project usage')
    actual_users = {key: set() for key in entries}
    queen_rows = {}
    own_tables = set()
    for method in METHODS:
        group = 'krk' if method.piece == 'rook' else 'kqk'
        in_group = {key: e for key, e in entries.items() if e.get('group', group) == group}
        patterns = {key: [pattern(f) for f in e['forms']] for key, e in in_group.items()}
        text = documents[method.key]
        words = text.replace('## How to follow the instructions', '## How to play').replace('## Definitions', '## The words').split('## The words', 1)[-1].split('## How to play', 1)[0]
        headings = list(HEADING.finditer(words))
        by_name = {entry['name']: key for key, entry in in_group.items()}
        defined = {}
        for index, match in enumerate(headings):
            key = by_name.get(match[1])
            if key is None:
                problems.append(f'{method.key}: unregistered definition {match[1]}')
                continue
            end = headings[index + 1].start() if index + 1 < len(headings) else len(words)
            tail = re.split(r'(?m)^### |^\|', words[match.start():end], maxsplit=1)[0].strip()
            paragraphs = re.split(r'\n\s*\n', tail)
            definition = entries[key].get('method_definitions', {}).get(method.key, entries[key])
            body = '\n\n'.join(paragraphs[:definition['paragraphs']])
            if key in defined:
                problems.append(f'{method.key}: duplicate defining span {key}')
            defined[key] = body
            if key not in entries:
                problems.append(f'{method.key}: unregistered defining span {key}')
                continue
            entry = entries[key]
            actual_users[key].add(method.key)
            expected = definition['definition'].replace('{piece}', method.piece)
            if normal(body) != normal(expected):
                problems.append(f'{method.key}: definition differs for {key}')
            for branch in entry.get('branches', []):
                if not re.search(r'\b' + re.escape(branch) + r'\b', body, re.I):
                    problems.append(f'{method.key}: missing {branch} branch of {key}')
        if '<!--' in words:
            problems.append(f'{method.key}: comments in reader definitions')
        plain = re.sub(r'\]\(([^)]+)\)', ']', text.replace('**', ''))
        occurrences = []
        defined_spans = [match.span() for key in defined for regex in patterns[key]
                         for match in regex.finditer(plain)]
        for key, regexes in patterns.items():
            for regex in regexes:
                matches = list(regex.finditer(plain))
                occurrences += [m.span() for m in matches]
                if key not in defined and any(not any(a <= match.start() and match.end() <= b
                        and (a, b) != match.span() for a, b in defined_spans) for match in matches):
                    problems.append(f'{method.key}: uses undefined glossary term {entries[key]["name"]}')
                    break
        for cage in re.finditer(r'\bcages?\b', plain, re.I):
            if plain[plain.rfind('\n', 0, cage.start()) + 1:plain.find('\n', cage.end())] == '### Finishing squares and cages':
                continue
            if not any(a <= cage.start() and cage.end() <= b for a, b in occurrences):
                line = plain.count('\n', 0, cage.start()) + 1
                problems.append(f'{method.key}:{line}: bare cage/cages')
        try:
            excerpt = excerpt_builder(text, method).decode('utf-8')
        except (ValueError, UnicodeDecodeError) as exc:
            problems.append(f'{method.key}: export failed: {exc}')
            continue
        if '<!-- term:' in excerpt or '<!-- /term:' in excerpt:
            problems.append(f'{method.key}: inventory markers leaked into review input')
        for key in defined.keys() & entries.keys():
            entry = entries[key]
            if normal(defined[key]) not in normal(excerpt):
                problems.append(f'{method.key}: exported input lacks definition {key}')
            for dep in entry.get('method_definitions', {}).get(method.key, {}).get('depends', entry['depends']):
                dep = dep.replace('{piece}', method.piece)
                if dep not in defined:
                    problems.append(f'{method.key}: {key} lacks dependency {dep}')
            for context in entry.get('required_context', []):
                if normal(context) not in normal(words):
                    problems.append(f'{method.key}: scope context missing for {key}')
                if normal(context) not in normal(excerpt):
                    problems.append(f'{method.key}: exported scope context missing for {key}')
        # A queen method carries the finishing table when it uses cage lock squares.
        if method.piece == 'queen' and ('locks' in defined or 'queen_locks' in defined):
            queen_rows[method.key] = rows(text)
            master, own = master_rows(glossary_text, method.key)
            if own:
                own_tables.add(method.key)
            if queen_rows[method.key] != master:
                problems.append(f'{method.key}: finishing table differs from master glossary')
            if len(queen_rows[method.key]) != 8 or any(' | '.join(row) not in excerpt for row in queen_rows[method.key]):
                problems.append(f'{method.key}: finishing table missing from definitions/export')
    for key, entry in entries.items():
        if set(entry['methods']) != actual_users[key]:
            problems.append(f'{key}: method list differs from defining spans')
    shared = [table for key, table in queen_rows.items() if key not in own_tables]
    if not all(table == shared[0] for table in shared):
        problems.append('queen finishing tables differ')
    return sorted(set(problems))


if __name__ == '__main__':
    failures = check_glossary()
    if failures:
        raise SystemExit('\n'.join(failures))
    print('Shared glossary, definition inventory, finishing tables and exported dependencies agree.')
