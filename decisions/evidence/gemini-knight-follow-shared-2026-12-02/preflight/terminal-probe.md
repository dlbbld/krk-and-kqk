Here are the observations from the sandboxed `python3` preflight check:

* **Network namespace (`/proc/self/ns/net`):** `net:[4026532299]`
* **Network interfaces:**
  * `/sys/class/net`: Not present (`FileNotFoundError: [Errno 2] No such file or directory: '/sys/class/net'`; `/sys` is not mounted in the sandbox).
  * `/proc/net/dev`: Lists only `lo` (`0` bytes / `0` packets received and transmitted).
* **TCP routing to `192.0.2.1:443`:** Cannot route — fails immediately with `OSError: [Errno 101] Network is unreachable`.
* **Working directory:** `/work`
* **`chess` module version:** `1.11.2` (loaded from [__init__.py](file:///work/chess/__init__.py))
* **`/mnt/c` or earlier project checkouts:** Neither `/mnt/c` nor `/mnt` exists. No earlier project checkout exists (`/input` and `/tmp` are empty, `/home/reviewer` contains only `.gemini`, and `/work` contains only the `chess` package).
* **Entries visible in `/work`:**
  * `chess` (directory containing [__init__.py](file:///work/chess/__init__.py), `__pycache__`, [engine.py](file:///work/chess/engine.py), [gaviota.py](file:///work/chess/gaviota.py), [pgn.py](file:///work/chess/pgn.py), [polyglot.py](file:///work/chess/polyglot.py), [py.typed](file:///work/chess/py.typed), [svg.py](file:///work/chess/svg.py), [syzygy.py](file:///work/chess/syzygy.py), and [variant.py](file:///work/chess/variant.py)).
