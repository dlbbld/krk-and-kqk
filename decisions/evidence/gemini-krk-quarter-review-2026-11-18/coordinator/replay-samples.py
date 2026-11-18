import subprocess,sys
program="import generate_games as g; from pathlib import Path; actual=g.format_games_md(); expected=Path('games.md').read_text(); assert actual==expected; print('All five generated sample games reproduce the frozen report exactly.')"
subprocess.run([sys.executable,'target/independent-krk-quarter-gemini-2026-11-18/execute-frozen.py','sample-replay','independent-implementation','-c',program],check=True)
