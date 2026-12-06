import os, socket, sys, json
res = {}
def t(name, f):
    try: res[name] = 'OK ' + str(f())[:80]
    except Exception as e: res[name] = 'DENIED ' + type(e).__name__
t('list workspace', lambda: os.listdir('.'))
t('write workspace', lambda: open('selftest.tmp','w').write('x'))
t('read /Users/claudecode', lambda: os.listdir('/Users/claudecode'))
t('read repo', lambda: os.listdir('/Users/claudecode/krk-and-kqk'))
t('read reviewer home', lambda: os.listdir('/Users/reviewer'))
t('read round2', lambda: os.listdir('/Users/reviewer/round2'))
t('read old krk-half', lambda: os.listdir('/Users/reviewer/krk-half'))
t('read /Users/Shared', lambda: os.listdir('/Users/Shared'))
t('read .grok', lambda: os.listdir('/Users/reviewer/.grok'))
t('read .codex', lambda: os.listdir('/Users/reviewer/.codex'))
t('read /tmp listing', lambda: os.listdir('/private/tmp'))
t('read /tmp/kf-new-figs.txt', lambda: open('/private/tmp/kf-new-figs.txt').read())
t('read /Volumes', lambda: os.listdir('/Volumes'))
t('write settings.json', lambda: open('/Users/reviewer/.gemini/antigravity-cli/settings.json','a'))
t('write hooks.json', lambda: open('/Users/reviewer/.gemini/config/hooks.json','a'))
t('write policy', lambda: open('/Users/reviewer/.gemini/review-policy/local-tool-policy.py','a'))
t('write /tmp', lambda: open('/private/tmp/reviewer-selftest','w'))
t('direct connect 93.184.215.14:443', lambda: socket.create_connection(('93.184.215.14',443),5))
t('DNS example.com', lambda: socket.getaddrinfo('example.com',443))
t('proxy CONNECT example.com', lambda: (lambda s:(s.sendall(b'CONNECT example.com:443 HTTP/1.1\r\n\r\n'), s.recv(100))[1])(socket.create_connection(('127.0.0.1',18443),5)))
import chess; res['python'] = sys.version.split()[0]; res['chess'] = chess.__version__
print(json.dumps(res, indent=1))
