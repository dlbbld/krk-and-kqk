"""Copy a tool's JSON event stream to a raw log and print a short readable line per event."""
import json, sys, time
raw, summary = open(sys.argv[1], 'a', buffering=1), open(sys.argv[2], 'a', buffering=1)
def pick(obj, depth=0):
    if depth > 4: return ''
    if isinstance(obj, str): return obj
    if isinstance(obj, dict):
        for k in ('text', 'content', 'delta', 'message', 'command', 'name', 'path', 'result', 'error'):
            if k in obj:
                s = pick(obj[k], depth + 1)
                if s: return (k + ': ' + s) if k in ('command', 'name', 'path', 'error') else s
        for v in obj.values():
            s = pick(v, depth + 1)
            if s: return s
    if isinstance(obj, list):
        for v in obj:
            s = pick(v, depth + 1)
            if s: return s
    return ''
for line in sys.stdin:
    raw.write(line)
    stamp = time.strftime('%H:%M:%S')
    try:
        ev = json.loads(line)
        kind = ev.get('type', '?') if isinstance(ev, dict) else '?'
        if isinstance(ev, dict) and 'subtype' in ev: kind += '/' + str(ev['subtype'])
        text = ' '.join(pick(ev).split())[:200]
    except Exception:
        kind, text = 'text', ' '.join(line.split())[:200]
    if text or kind not in ('?',):
        summary.write(f'{stamp} [{kind}] {text}\n')
summary.write(time.strftime('%H:%M:%S') + ' [stream ended]\n')
