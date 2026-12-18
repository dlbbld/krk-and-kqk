"""Lichess tablebase client with JSON cache and throttling (FENs only)."""
import json, os, subprocess, time, urllib.parse, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "lichess_cache.json")
_cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
_last = [0.0]


def _key(fen):
    # cache by first four FEN fields (board, side, castling, ep)
    return " ".join(fen.split()[:4])


def probe(fen):
    k = _key(fen)
    if k in _cache:
        return _cache[k]
    url = "https://tablebase.lichess.ovh/standard?fen=" + urllib.parse.quote(k + " 0 1")
    delay = 2.0
    while True:
        wait = 0.55 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        p = subprocess.run(["curl", "-s", "-A", "tb-verify-script", "-w", "\n%{http_code}", url],
                           capture_output=True, text=True, timeout=60)
        body, code = p.stdout.rsplit("\n", 1)
        if code == "429":
            time.sleep(delay)
            delay = min(delay * 2, 60)
            continue
        if code != "200":
            raise RuntimeError(f"HTTP {code} for {k}: {body[:200]}")
        data = json.loads(body)
        break
    _cache[k] = data
    with open(CACHE, "w") as f:
        json.dump(_cache, f)
    return data


def wmoves_white_to_move(d):
    """Lichess dtm (plies, side to move = White, winning => positive odd) -> White moves incl. mate."""
    assert d is not None and d > 0 and d % 2 == 1, d
    return (d + 1) // 2


def wmoves_black_to_move(d):
    """Black to move, losing: Lichess dtm negative even plies (-0 at mate) -> remaining White moves."""
    assert d is not None and d <= 0 and d % 2 == 0, d
    return -d // 2
