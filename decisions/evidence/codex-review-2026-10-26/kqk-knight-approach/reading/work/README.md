# First-reading artifacts

Read `reading.md`, `games.md`, `usability.md`, and `access.md`.

Independent source is in `method.py`; it returns the full first-supplying rule's candidate set, an explicit instruction gap, or an ordinary terminal result. It never selects a fallback move.

```sh
python3 /work/method.py 'k7/8/8/8/3Q4/8/8/7K w - - 0 1'
python3 /work/local_checks.py
python3 /work/verify.py
```

`local_checks.py` reproduces five selected complete games and nine individual probes, writing `games.md` and `checks.json`. `verify.py` checks hand-calculated candidate sets, selected continuation/lookup boundaries, and the saved game replays. `check_summary.txt` is the local driver output; `validation.txt` records verification.

Only the first-reading stage was performed. No exhaustive measurement or universal success/compliance claim is included. The two supplied inputs were not modified.
