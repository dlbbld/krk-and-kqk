#!/usr/bin/env python3
"""Run current Rust checks, replay guards and independent method graph checks.

This program executes harnesses and measurements. Run only when authorised.
Historical reports and PGNs are evidence of their recorded revisions.
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(args):
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    run(['cargo', 'test', '--all-targets'])
    run(['cargo', 'build', '--release', '--bins'])
    # Discover the complete suite so new checker controls are not silently
    # omitted from the documented verification command.
    run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py'])
    for program, flags in [('krk', ['--half']), ('krk', ['--half-optimized']), ('krk', ['--quarter']), ('kqk', []), ('kqk', ['--half']), ('kqk', ['--quarter']), ('kqk_knight_push', [])]:
        run([sys.executable, f'tools/{program}_validate.py', *flags, '--graph', '--n', '400'])
    print('Current source checks, rejection controls, full graph replay and sample games passed.')


if __name__ == '__main__':
    main()
