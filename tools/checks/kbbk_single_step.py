#!/usr/bin/env python3
"""Compare the retained KBBK experiment with the adopted controller.

Run with Python, python-chess, Git and stable Rust. Both builds use temporary
directories, independently of the current checkout and its Cargo targets.
"""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
BASE = '9e3d9f741358e716ecd0681ed8251b469f1b6277'
ADOPTED = 'a45475ea8a39021e27dca8ef56794940cd8c2e9f'
DATA = ROOT / 'decisions/evidence/kbbk-single-step-2026-12-21'
PATCH_LF = 'e9c4cea484a517543a80e1c12cb357cfbdf6a569d4ff0fc222415ec6140be92b'
EXE = '.exe' if os.name == 'nt' else ''
FILES = (
    'kbbk/Cargo.toml', 'kbbk/Cargo.lock', 'kbbk/src/lib.rs',
    'kbbk/src/position.rs', 'kbbk/src/controller.rs', 'kbbk/src/audit.rs',
    'kbbk/src/bin/kbbk_daniel.rs', 'tools/kbbk_validate.py',
)


def rebuild(work, commit, source, patch=None):
    for name in FILES:
        dest = work / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(subprocess.check_output(['git', 'show', f'{commit}:{name}'], cwd=ROOT))
    if patch is not None:
        subprocess.run(['git', 'apply', '--no-index', '--whitespace=error', '-'],
                       cwd=work, input=patch, check=True)
    subprocess.run(['cargo', 'build', '--release', '--locked', '--offline',
                    '--target-dir', str(work / 'target')], cwd=work / 'kbbk', check=True)
    binary = work / 'target/release' / ('kbbk_daniel' + EXE)
    if subprocess.check_output([binary, 'build-id'], text=True).strip() != source:
        sys.exit(f'Unexpected KBBK runtime identity for {work.name}')
    audit = subprocess.check_output([binary, 'audit'], text=True)
    # The validator also recomputes the runtime digest from the extracted files.
    subprocess.run([sys.executable, str(work / 'tools/kbbk_validate.py'),
                    '--binary', str(binary)], cwd=work, check=True)
    return audit


def main():
    patch = (DATA / 'experiment.patch').read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(patch).hexdigest() != PATCH_LF:
        sys.exit('Unexpected single-step patch (SHA-256 of LF bytes)')
    with tempfile.TemporaryDirectory(prefix='kbbk-single-step-') as tmp:
        work = Path(tmp)
        trial = rebuild(work / 'trial', BASE, '2d7e7edde429ae3b', patch)
        recorded = f'base\t{BASE}\npatch_sha256_lf\t{PATCH_LF}\n' + trial
        if recorded != (DATA / 'audit.tsv').read_text(encoding='utf-8'):
            sys.exit('Experimental audit differs from the original result')
        adopted = rebuild(work / 'adopted', ADOPTED, 'cf3aa160c00cebc3')
        if trial.splitlines()[1:] != adopted.splitlines()[1:]:
            sys.exit('Adopted and experimental audit results differ')
        if adopted != (DATA / 'adopted.tsv').read_text(encoding='utf-8'):
            sys.exit('Adopted audit differs from the retained result')
        boards = [(work / name / 'kbbk/src/position.rs').read_bytes() for name in ('trial', 'adopted')]
        if boards[0] != boards[1]:
            sys.exit('Board modules differ')
        driver = Path(__file__).with_name('kbbk_single_step_compare.rs')
        (work / 'compare.rs').write_bytes(driver.read_bytes())
        subprocess.run(['rustc', '--edition=2024', '-O', 'compare.rs'], cwd=work, check=True)
        subprocess.run([work / ('compare' + EXE)], cwd=work, check=True)
        print(adopted, end='')


if __name__ == '__main__':
    main()
