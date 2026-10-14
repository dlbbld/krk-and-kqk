"""Scoped refusals before historical drivers read graphs or write evidence."""
from pathlib import Path
import sys


def require_source(actual, expected, name, *, commit=None, checker_commit=None, missing_snapshot=False):
    if actual == expected:
        return
    if missing_snapshot:
        recovery = ('The measured source snapshot is not retained in Git history; '
                    'the recorded identity is not a checkout instruction. Keep the '
                    'historical evidence unchanged. A verified recovered snapshot '
                    'would be needed to reproduce this experiment.')
    elif checker_commit:
        recovery = (f'Use historical source at commit {commit} and the checker and '
                    f'its dependencies at commit {checker_commit}, under their '
                    'original review/ paths. These are separate snapshots.')
    else:
        recovery = f'Use the matching historical source/checker at commit {commit}.'
    raise SystemExit(f'Historical {name}: this source is {actual}, not {expected}. '
                     f'{recovery} For current validation run tests/evidence_harness.py.')


def require_checkout_source(expected, name, **kwargs):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from method_tools import source_digest
    require_source(source_digest(), expected, name, **kwargs)
