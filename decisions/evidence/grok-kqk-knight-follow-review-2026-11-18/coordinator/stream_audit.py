"""Coordinator's isolation audit of a run stream: every absolute path and every web address that appears
anywhere in the stream (tool calls, tool results, model text), grouped."""
import json, re, sys, collections
W = '/Users/reviewer/gate-2026-11-18/grok/kqk-knight-follow'
kinds = collections.Counter(); paths = collections.Counter(); urls = collections.Counter(); compact = 0
def walk(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
for line in open(sys.argv[1]):
    try: ev = json.loads(line)
    except Exception: kinds['unparsed'] += 1; continue
    kinds[str(ev.get('type')) + ('/' + str(ev.get('subtype')) if isinstance(ev, dict) and 'subtype' in ev else '')] += 1
    for s in walk(ev):
        if 'compact' in s.lower() and len(s) < 300: compact += 1
        for u in re.findall(r'https?://[^\s"\'\\)>\]]+', s): urls[u] += 1
        for p in re.findall(r'(?<![\w.])(/(?:Users|private|tmp|var|Library|opt|usr|etc|Volumes|Applications|System|bin|home)(?:/[^\s"\'\\:,;)(\]`*<>|]*)?)', s):
            if p.startswith(W): p = '<workspace>'
            else:
                p = re.sub(r'^(/Users/reviewer/\.grok/sessions)/.*', r'\1/…', p)
                p = re.sub(r'^(/Library/Frameworks/Python\.framework/.*/site-packages/[^/]+)/.*', r'\1/…', p)
                p = re.sub(r'^(/Library/Frameworks/Python\.framework/Versions/[^/]+/lib/python[^/]+)/(?!site-packages).*', r'\1/(stdlib)…', p)
                p = re.sub(r'^(/Users/reviewer/\.(?:cargo|rustup))/.*', r'\1/…', p)
            paths[p] += 1
print('events', sum(kinds.values()), dict(kinds.most_common(8)))
print('short strings mentioning compaction:', compact)
print('URLS'); [print('  ', n, u) for u, n in urls.most_common()]
print('PATHS'); [print('  ', n, p) for p, n in sorted(paths.items())]
