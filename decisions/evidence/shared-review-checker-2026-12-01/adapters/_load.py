"""Load a frozen reviewer program without running its command line. Coordinator code (pilot 2026-12-01)."""
import importlib.util
import os
from pathlib import Path
import sys


def frozen(name, default):
    """The frozen program: path from the environment variable FROZEN_PROGRAM, else the repository's evidence copy."""
    path = Path(os.environ.get('FROZEN_PROGRAM') or Path(__file__).resolve().parents[4] / default)
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def frozen_from_zip(name, archive, member):
    """As frozen(), for a program kept inside an evidence archive: the member is unpacked to a temporary folder."""
    import tempfile
    import zipfile
    if os.environ.get('FROZEN_PROGRAM'):
        return frozen(name, '')
    folder = Path(tempfile.mkdtemp(prefix='frozen-selector-'))
    with zipfile.ZipFile(Path(__file__).resolve().parents[4] / archive) as source:
        source.extract(member, folder)
    os.environ['FROZEN_PROGRAM'] = str(folder / member)
    try:
        return frozen(name, '')
    finally:
        del os.environ['FROZEN_PROGRAM']
