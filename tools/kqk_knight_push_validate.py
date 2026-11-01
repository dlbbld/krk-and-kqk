#!/usr/bin/env python3
"""Check the current KQK method through an independent chess library."""
import sys
from method_validate import run

if __name__ == '__main__':
    try:
        run('queen-push')
    except (ValueError, OSError) as error:
        sys.exit(f'kqk_knight_push_validate.py: {error}')
