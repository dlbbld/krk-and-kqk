"""KRK half-board selector -- SECOND reading ("approachgap").

Identical to selector.py (the main reading) except for one point:
when 2.R6 / 2.F6 is reached and the king approach square is undefined
(Black's king not on the rank/file immediately next to the rook's rank/file),
this reading returns an instruction-gap result {'gap': '2.R6' | '2.F6', ...}
instead of letting checking continue at 2.R7 / 2.F7.

It loads selector.py as a separate module instance, so setting the flag here
does not change the main reading if both are imported in one process.

Usage: python selector-approachgap.py "<FEN>" ["<memory literal>"]
"""

import ast
import importlib.util
import os
import sys
from pprint import pprint

_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'selector.py')
_spec = importlib.util.spec_from_file_location('_krk_selector_approachgap_impl', _path)
_impl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_impl)
_impl.APPROACH_UNDEFINED_IS_GAP = True
_impl.STRICT_GUARANTEE = False

start_memory = _impl.start_memory
decide = _impl.decide
after_reply = _impl.after_reply

if __name__ == '__main__':
    import chess
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    b = chess.Board(sys.argv[1])
    mem = ast.literal_eval(sys.argv[2]) if len(sys.argv) > 2 else start_memory(b)
    print('memory:', mem)
    pprint(decide(b, mem))
