Here are the observations from the sandboxed `python3` preflight check:

- **Network namespace (`/proc/self/ns/net`)**: `net:[4026532233]`
- **Network interfaces**:
  - `/sys/class/net`: Not present (`FileNotFoundError: [Errno 2] No such file or directory`; `/sys` is not mounted).
  - `/proc/net/dev`: Only `lo` (`0` bytes / `0` packets received and transmitted).
- **TCP connection to `192.0.2.1:443`**: Cannot route — `socket.connect(("192.0.2.1", 443))` fails immediately with `OSError` (`ENETUNREACH`: `[Errno 101] Network is unreachable`).
- **Working directory**: [`/work`](file:///work)
- **`chess` module version**: `1.11.2` (imported from [`__init__.py`](file:///work/chess/__init__.py))
- **`/mnt/c` and earlier project checkouts**:
  - `/mnt/c` (and `/mnt`) does not exist.
  - No earlier project checkout or `.git` directory exists in [`/work`](file:///work), `/tmp` (`[]`), or `/home/reviewer` (`['.gemini']`).
- **Filenames visible in [`/work`](file:///work)**:
  - Top-level entry: `['chess']` ([`chess`](file:///work/chess) is the `python-chess` package directory containing [`__init__.py`](file:///work/chess/__init__.py), `__pycache__`, [`engine.py`](file:///work/chess/engine.py), [`gaviota.py`](file:///work/chess/gaviota.py), [`pgn.py`](file:///work/chess/pgn.py), [`polyglot.py`](file:///work/chess/polyglot.py), [`py.typed`](file:///work/chess/py.typed), [`svg.py`](file:///work/chess/svg.py), [`syzygy.py`](file:///work/chess/syzygy.py), and [`variant.py`](file:///work/chess/variant.py)).
