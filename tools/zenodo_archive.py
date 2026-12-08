#!/usr/bin/env python3
"""Build the Zenodo archive of a release from the tagged Git objects.

Run from the repository root:

    python3 tools/zenodo_archive.py TAG FILE_LIST README OUTPUT_ZIP

for example

    python3 tools/zenodo_archive.py 1.0.0 \\
        decisions/evidence/zenodo-archive-1.0.0/files.txt \\
        decisions/evidence/zenodo-archive-1.0.0/README-ARCHIVE.md \\
        ../krk-and-kqk-1.0.0-archive.zip

Every path in FILE_LIST is read from TAG with `git cat-file`, so the
line-ending settings of the checkout do not matter. README is added as
README-ARCHIVE.md with LF line endings, and a MANIFEST.sha256 of all files is
written. Everything sits under the folder krk-and-kqk-TAG.

The SHA-256 of MANIFEST.sha256 identifies the contents on every platform.
The bytes of the ZIP itself can differ with the zlib version, so compare the
manifest digest, not the ZIP digest, between machines.
"""
import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path


def main():
    tag, list_file, readme, out = sys.argv[1:5]
    paths = [p for p in Path(list_file).read_text(encoding='utf-8').splitlines() if p]
    if len(paths) != len(set(paths)):
        raise SystemExit('the file list names a path twice')
    reader = subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    files = {}
    for path in paths:
        reader.stdin.write(f'{tag}:{path}\n'.encode('utf-8'))
        reader.stdin.flush()
        head = reader.stdout.readline().split()
        if len(head) != 3 or head[1] != b'blob':
            raise SystemExit(f'{path} is not a file at {tag}')
        files[path] = reader.stdout.read(int(head[2]))
        reader.stdout.read(1)
    reader.stdin.close()
    reader.wait()
    files['README-ARCHIVE.md'] = Path(readme).read_bytes().replace(b'\r\n', b'\n')
    manifest = ''.join(f'{hashlib.sha256(files[p]).hexdigest()}  {p}\n' for p in sorted(files)).encode('utf-8')
    files['MANIFEST.sha256'] = manifest
    top = f'krk-and-kqk-{tag}'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(files):
            info = zipfile.ZipInfo(f'{top}/{path}', date_time=(2026, 12, 8, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, files[path], compresslevel=9)
    print(f'{len(files)} files, {sum(len(b) for b in files.values())} bytes unpacked')
    print(f'MANIFEST.sha256 SHA-256 {hashlib.sha256(manifest).hexdigest()}')
    print(f'{out}: {Path(out).stat().st_size} bytes, SHA-256 {hashlib.sha256(Path(out).read_bytes()).hexdigest()}')


if __name__ == '__main__':
    main()
