"""Helpers for running a built method binary.

Copied verbatim from `krk_quarter_noncrossing_runtime_check.py`, which keeps its
own copy.
"""
import os
import subprocess


def linux_path(path):
    path = path.resolve()
    return '/mnt/' + str(path)[0].lower() + '/' + str(path)[3:].replace('\\', '/') if os.name == 'nt' else str(path)


def run_binary(binary, mode, **kwargs):
    args = [str(binary), '--quarter', mode]
    if os.name == 'nt':
        args = ['wsl', '-d', 'Ubuntu', '--', linux_path(binary), '--quarter', mode]
    return subprocess.run(args, check=True, **kwargs)
