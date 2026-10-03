#!/usr/bin/env python3
"""Check the current KRK method through an independent chess library."""
import sys
from method_validate import run

if __name__ == '__main__':
    try:
        run('half')
    except (ValueError, OSError) as error:
        sys.exit(f'krk_validate.py: {error}')
