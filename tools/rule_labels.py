"""Public phase/rule numbers and stable internal identifiers for all six methods.

Controllers keep their enum variants; older evidence keeps its original labels.
Current readers can translate at their input boundary without changing their
independently written rule predicates or any historical source pin.
"""
import re


def series(prefix, phase, count, direction='', first=1):
    return {f'{prefix}{i}': f'{phase}.{direction}{i}' for i in range(first, count + 1)}


MAPS = {
    'krk-half': {'Z1': '0.1', 'Z1.1': '0.1(1)', 'Z1.2': '0.1(2)', 'Z1.3': '0.1(3)',
                 **series('B', 1, 4),
                 **series('FR', 2, 4, 'R', 0), **series('FF', 2, 4, 'F', 0),
                 'FR5': '2.R6', 'FR6': '2.R7', 'FF5': '2.F6', 'FF6': '2.F7',
                 'FR7': '2.R5', 'FR7.1': '2.R5(1)', 'FR7.2': '2.R5(2)', 'FR7.3': '2.R5(3)',
                 'FF7': '2.F5', 'FF7.1': '2.F5(1)', 'FF7.2': '2.F5(2)', 'FF7.3': '2.F5(3)'},
    'krk-quarter': {**series('C', 1, 4), **series('B', 2, 4), **series('R', 3, 4),
                    'R2.2': '3.2(2)',
                    **series('FR', 4, 5, 'R'), **series('FF', 4, 5, 'F'),
                    **series('MR', 5, 2, 'R'), **series('MF', 5, 2, 'F'),
                    'MR2.2': '5.R2(2)', 'MF2.2': '5.F2(2)'},
    'kqk-half': {**series('B', 1, 4),
                 **series('FR', 2, 8, 'R'), **series('FF', 2, 8, 'F')},
    'kqk-quarter': {**series('B', 1, 4), 'A1': '2.1', **series('R', 3, 2),
                    'R5': '3.3', 'R5.2': '3.3(2)', 'R3': '3.4', 'R4': '3.5',
                    **series('L', 4, 4), **series('M', 5, 2)},
    'kqk-knight-follow': {**series('C', 1, 3), 'A1': '2.1',
                            **series('F', 3, 6), **series('M', 4, 2)},
    'kqk-knight-push': {**series('C', 1, 3), 'A1': '2.1',
                        **series('FR', 3, 5, 'R'), **series('FF', 3, 5, 'F'),
                        **series('L', 4, 4), **series('M', 5, 2)},
}
RUNTIME_FILES = {
    'src/krk/half.rs': 'krk-half', 'src/krk/quarter.rs': 'krk-quarter',
    'src/kqk/half.rs': 'kqk-half', 'src/kqk/quarter.rs': 'kqk-quarter',
    'src/kqk/knight_follow.rs': 'kqk-knight-follow',
    'src/kqk/knight_push.rs': 'kqk-knight-push',
}
ALIASES = {
    'half': 'krk-half', 'half-optimized': 'krk-half', 'krk-half-optimized': 'krk-half',
    'quarter': 'krk-quarter', 'queen-half': 'kqk-half', 'queen-quarter': 'kqk-quarter',
    'queen': 'kqk-knight-follow', 'queen-push': 'kqk-knight-push',
    'knight-push': 'kqk-knight-push', 'knight-follow': 'kqk-knight-follow',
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
        # Documents before 2026-10-31 call Knight Follow "knight approach".
        heading = text.splitlines()[0].lower().replace('knight approach', 'knight follow')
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
        text = relabel_source(text, RUNTIME_FILES[path])
        if path == 'src/kqk/quarter.rs':
            # Daniel's 2026-10-31 target-name change affects public titles only.
            text = text.replace('"3.3 Approach a shrink target"',
                                '"3.3 Approach a queen shrink target"')
            text = text.replace('"3.4 Keep supporting a shrink target"',
                                '"3.4 Keep supporting a queen shrink target"')
            text = text.replace('"3.4 Approach a shrink target"',
                                '"3.4 Approach a queen shrink target"')
            text = text.replace('"3.5 Keep supporting a shrink target"',
                                '"3.5 Keep supporting a queen shrink target"')
            text = text.replace('"3.3 Approach a queen shrink target"',
                                '"3.4 Approach a queen shrink target"')
            text = text.replace('"3.4 Keep supporting a queen shrink target"',
                                '"3.5 Keep supporting a queen shrink target"')
        return text
    if path == 'src/bin/support/cli.rs':
        return text.replace(
            '    println!("krk_daniel --half half-moves none|rank|file: resume at B1, FR1 or FF1 respectively");',
            '    println!(\n'
            '        "krk_daniel --half half-moves none|rank|file: resume at 1.1, 2.R1 or 2.F1 respectively"\n'
            '    );')
    return text


# Files renamed on the current branch, for reading older commits.
FORMER_PATHS = {
    'docs/methods/kqk-knight-follow-method.md': 'docs/methods/kqk-knight-approach-method.md',
    'src/kqk/knight_follow.rs': 'src/kqk/knight_approach.rs',
}


def path_at(commit, path):
    """The path a file had at `commit`: its former name if the current one is absent."""
    import subprocess
    from pathlib import Path as _Path
    root = _Path(__file__).resolve().parents[1]
    present = subprocess.run(['git', 'cat-file', '-e', f'{commit}:{path}'], cwd=root,
                             capture_output=True).returncode == 0
    return path if present or path not in FORMER_PATHS else FORMER_PATHS[path]
