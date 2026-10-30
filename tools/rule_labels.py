"""Public phase/rule numbers and stable internal identifiers for all six methods.

Controllers keep their enum variants; older evidence keeps its original labels.
Current readers can translate at their input boundary without changing their
independently written rule predicates or any historical source pin.
"""
import re


def series(prefix, phase, count, direction='', first=1):
    return {f'{prefix}{i}': f'{phase}.{direction}{i}' for i in range(first, count + 1)}


MAPS = {
    'krk-half': {**series('B', 1, 4, first=0),
                 **series('FR', 2, 6, 'R', 0), **series('FF', 2, 6, 'F', 0)},
    'krk-quarter': {**series('C', 1, 4), **series('B', 2, 4), **series('R', 3, 4),
                    'R2.2': '3.2(2)',
                    **series('FR', 4, 5, 'R'), **series('FF', 4, 5, 'F'),
                    **series('MR', 5, 2, 'R'), **series('MF', 5, 2, 'F')},
    'kqk-half': {**series('B', 1, 4),
                 **series('FR', 2, 6, 'R'), **series('FF', 2, 6, 'F')},
    'kqk-quarter': {**series('B', 1, 4), 'A1': '2.1', **series('R', 3, 4),
                    **series('L', 4, 4), **series('M', 5, 2)},
    'kqk-knight-approach': {**series('C', 1, 3), 'A1': '2.1',
                            **series('F', 3, 5), **series('M', 4, 2)},
    'kqk-knight-push': {**series('C', 1, 3), 'A1': '2.1',
                        **series('FR', 3, 5, 'R'), **series('FF', 3, 5, 'F'),
                        **series('L', 4, 4), **series('M', 5, 2)},
}
RUNTIME_FILES = {
    'src/krk/half.rs': 'krk-half', 'src/krk/quarter.rs': 'krk-quarter',
    'src/kqk/half.rs': 'kqk-half', 'src/kqk/quarter.rs': 'kqk-quarter',
    'src/kqk/knight_approach.rs': 'kqk-knight-approach',
    'src/kqk/knight_push.rs': 'kqk-knight-push',
}
ALIASES = {
    'half': 'krk-half', 'half-optimized': 'krk-half', 'krk-half-optimized': 'krk-half',
    'quarter': 'krk-quarter', 'queen-half': 'kqk-half', 'queen-quarter': 'kqk-quarter',
    'queen': 'kqk-knight-approach', 'queen-push': 'kqk-knight-push',
    'knight-push': 'kqk-knight-push',
}


def key(method):
    value = str(method).lower().replace(' ', '-').removesuffix('-method.md')
    value = value.removesuffix('-method').removesuffix('-development-draft')
    value = value.replace('-half-board', '-half').replace('-quarter-board', '-quarter')
    value = value.removesuffix('-optional-optimization')
    return ALIASES.get(value, value)


def number(method, label):
    return MAPS[key(method)].get(label, label)


def legacy(method, label):
    inverse = {new: old for old, new in MAPS[key(method)].items()}
    return inverse.get(label, label)


def translate(text, method, *, to_legacy=False, protect_squares=False):
    """Translate complete rule tokens in one method's prose, not filenames.

    Square names after king/queen/rook are coordinates, not rule references.
    Callers must supply a method; identical legacy labels differ by method.
    """
    mapping = MAPS[key(method)]
    if to_legacy:
        mapping = {new: old for old, new in mapping.items()}
    pattern = r'(?<![\w.])(?:' + '|'.join(re.escape(t) for t in sorted(mapping, key=len, reverse=True)) + r')(?![\w])'
    def replace(match):
        if protect_squares and not to_legacy:
            before = text[max(0, match.start() - 24):match.start()]
            if re.search(r'\b(?:king|queen|rook)\s+(?:on\s+)?(?:\*\*)?$', before, re.I):
                return match[0]
        return mapping[match[0]]
    return re.sub(pattern, replace, text)


def legacy_text(text, method):
    return translate(text, method, to_legacy=True)


def legacy_document(text, method=None):
    """Current text for checkers whose internal model uses stable old IDs.

    Text predating numeric labels passes through unchanged. Read the method
    from its first heading when a caller has only the Markdown contents.
    """
    if method is None:
        heading = text.splitlines()[0].lower()
        if 'kqk' in heading:
            method = next(m for m in MAPS if m.startswith('kqk') and
                          m.replace('kqk-', '').replace('-', ' ') in heading.replace('-', ' '))
        else:
            method = 'krk-half' if 'half' in heading else 'krk-quarter'
    return legacy_text(text, method)


def relabel_source(text, method):
    """The only permitted production edit: the ID prefix in label() strings."""
    mapping = MAPS[key(method)]
    return re.sub(r'(Self::\w+ => ")([^ "]+)( )',
                  lambda m: m[1] + mapping.get(m[2], m[2]) + m[3], text)


def relabel_runtime_file(path, text):
    if path in RUNTIME_FILES:
        return relabel_source(text, RUNTIME_FILES[path])
    if path == 'src/bin/support/cli.rs':
        return text.replace(
            '    println!("krk_daniel --half half-moves none|rank|file: resume at B1, FR1 or FF1 respectively");',
            '    println!(\n'
            '        "krk_daniel --half half-moves none|rank|file: resume at 1.1, 2.R1 or 2.F1 respectively"\n'
            '    );')
    return text
