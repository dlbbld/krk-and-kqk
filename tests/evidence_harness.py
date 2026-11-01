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
    run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_method_tools.py'])
    run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_half_board_examples.py'])
    run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_doc_gates.py'])
    run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_check_libraries.py'])
    for program, flags in [('krk', ['--half']), ('krk', ['--half-optimized']), ('krk', ['--quarter']), ('kqk', []), ('kqk', ['--half']), ('kqk', ['--quarter']), ('kqk_knight_push', [])]:
        run([sys.executable, f'tools/{program}_validate.py', *flags, '--graph', '--n', '400'])
    print('Current source checks, rejection controls, full graph replay and sample games passed.')


if __name__ == '__main__':
    main()
