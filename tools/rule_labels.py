"""Public phase/rule numbers and stable internal identifiers for all six methods.

Controllers keep their enum variants; older evidence keeps its original labels.
Current readers can translate at their input boundary without changing their
independently written rule predicates or any historical source pin.
"""
import re


def series(prefix, phase, count, direction='', first=1):
    return {f'{prefix}{i}': f'{phase}.{direction}{i}' for i in range(first, count + 1)}


MAPS = {
    # Phase zero (order revised 2026-11-16): Z1 is the trap with the kings sharing a rank,
    # Z2 with the kings sharing a file; each is a three-move manoeuvre.
    # 2.R5/2.F5 (FR7/FF7): the check is the rule's own move; FR7.2/FR7.3 are
    # the two moves of its manoeuvre, numbered (1) and (2) in the text.
    'krk-half': {'Z1': '0.2', 'Z1.1': '0.2(1)', 'Z1.2': '0.2(2)', 'Z1.3': '0.2(3)',
                 'Z2': '0.1', 'Z2.1': '0.1(1)', 'Z2.2': '0.1(2)', 'Z2.3': '0.1(3)',
                 **series('B', 1, 4),
                 **series('FR', 2, 4, 'R', 0), **series('FF', 2, 4, 'F', 0),
                 'FR5': '2.R6', 'FR6': '2.R7', 'FF5': '2.F6', 'FF6': '2.F7',
                 'FR7': '2.R5', 'FR7.2': '2.R5(1)', 'FR7.3': '2.R5(2)',
                 'FF7': '2.F5', 'FF7.2': '2.F5(1)', 'FF7.3': '2.F5(2)'},
    # Phase four (2026-11-14): one shrink rule 4.R1/4.F1 covers the controller's
    # FR1 and FR2 (FF1 and FF2); FR2/FF2 no longer appear as labels.
    # Rare corner start mate (2026-11-17, named so since 2026-11-29): every move
    # selected under 1.1 or 2.1 is a named step of it, C1.1-C1.3 and B1.1-B1.3;
    # 1.1 and 2.1 themselves label no move.
    # Phase three (2026-11-29): the approach (R4) is rule 3.3 and the king
    # waiting move (R3) is rule 3.4.
    'krk-quarter': {**series('C', 1, 4), 'B1': '2.1', 'B2': '2.2', 'B4': '2.3', **series('R', 3, 2),
                    'R4': '3.3', 'R3': '3.4',
                    'C1.1': '1.1(1)', 'C1.2': '1.1(2)', 'C1.3': '1.1(3)',
                    'B1.1': '2.1(1)', 'B1.2': '2.1(2)', 'B1.3': '2.1(3)',
                    'R2.2': '3.2(2)',
                    'FR1': '4.R1', 'FR3': '4.R2', 'FR4': '4.R3', 'FR5': '4.R4',
                    'FF1': '4.F1', 'FF3': '4.F2', 'FF4': '4.F3', 'FF5': '4.F4',
                    **series('MR', 5, 2, 'R'), **series('MF', 5, 2, 'F'),
                    'MR2.2': '5.R2(2)', 'MF2.2': '5.F2(2)'},
    'kqk-half': {**series('B', 1, 4),
                 **series('FR', 2, 8, 'R'), **series('FF', 2, 8, 'F')},
    'kqk-quarter': {**series('B', 1, 4), 'A1': '2.1', **series('R', 3, 2),
                    'R5': '3.3', 'R5.2': '3.3(2)', 'R3': '3.4', 'R4': '3.5',
                    **series('L', 4, 4), **series('M', 5, 2)},
    # 2026-11-25: phase zero 0.1 (Z1) returned as the corner mate; phase two
    # has 2.1 (A1) and 2.2 (A2) in place of the one shrink rule.
    # 2026-11-28: 1.2 Reach the edge, 1.3 and 1.4 for the corners (C2-C4);
    # phase four is 4.1 Mate (M2) and the king's walk 4.2-4.4 (M1, M3, M4).
    'kqk-knight-follow': {'Z1': '0.1', **series('C', 1, 4), **series('A', 2, 2),
                            **series('F', 3, 5),
                            'M2': '4.1', 'M1': '4.2', 'M3': '4.3', 'M4': '4.4'},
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


# Checkers written before the corner mating task's steps had public numbers
# know its first move by the calling rule and its later moves as 'Quick'.
TASK_STEPS = {'krk-quarter': {'C1.1': 'C1', 'B1.1': 'B1', 'C1.2': 'Quick', 'C1.3': 'Quick',
                              'B1.2': 'Quick', 'B1.3': 'Quick'}}


def legacy(method, label):
    inverse = {new: old for old, new in MAPS[key(method)].items()}
    old = inverse.get(label, label)
    return TASK_STEPS.get(key(method), {}).get(old, old)


def translate(text, method, *, to_legacy=False, protect_squares=False):
    """Translate complete rule tokens in one method's prose, not filenames.

    Square names after king/queen/rook are coordinates, not rule references.
    Callers must supply a method; identical legacy labels differ by method.
    """
    mapping = MAPS[key(method)]
    if to_legacy:
        steps = TASK_STEPS.get(key(method), {})
        mapping = {new: steps.get(old, old) for old, new in mapping.items()}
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
