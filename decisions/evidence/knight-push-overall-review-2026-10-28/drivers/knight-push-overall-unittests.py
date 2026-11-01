from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'tools'))
import krk_half_board_examples
krk_half_board_examples.BIN = root / 'target/wsl-tests/release/krk_multi'
suite = unittest.defaultTestLoader.discover(str(root / 'tests'), pattern='test_*.py')
sys.exit(not unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful())
