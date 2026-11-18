#!/bin/zsh
# usage: between_grok.sh <finished n-method>
set -e
m=$1; R=/Users/claudecode/review-krk-half-2026-11-18; A=$R/$m/grok-after-method-archive; mkdir -p $A
[ -f $R/$m/grok/stage3-frozen/SHA256SUMS ] || { echo "missing stage3 freeze"; exit 1; }
cd /tmp
sudo -n -u reviewer /bin/zsh -c 'cd /Users/reviewer && /usr/bin/tar -czf - .grok/sessions .grok/memtrace .grok/logs 2>/dev/null' > $A/grok-state.tgz || true
sudo -n -u reviewer /bin/zsh -c 'cd /Users/reviewer && /bin/rm -rf .grok/sessions .grok/memtrace; : > .grok/logs/unified.jsonl'
sudo -n -u reviewer /usr/bin/env -i HOME=/Users/reviewer PATH=/usr/bin:/bin /opt/homebrew/bin/grok memory clear --all >/dev/null 2>&1 || true
sudo -n -u reviewer /bin/rm -rf /Users/reviewer/gate-2026-11-18/grok/$m
for d in /private/tmp /private/var/tmp; do sudo -n -u reviewer /usr/bin/find $d -mindepth 1 -maxdepth 1 -user reviewer -exec /bin/rm -rf {} + 2>/dev/null || true; done
T=$(sudo -n -u reviewer /usr/bin/getconf DARWIN_USER_TEMP_DIR)
sudo -n -u reviewer /bin/zsh -c '/usr/bin/find /Users/reviewer /private/tmp /private/var/tmp '"$T"' \( -path "*/Library" -o -path "*/.rustup" -o -path "*/.cargo/registry" -o -path "*/.grok/bundled" -o -path "*/.grok/docs" -o -path "*/.codex/cache" -o -path "*/.codex/plugins" \) -prune -o -type f -print0 2>/dev/null | /usr/bin/xargs -0 /usr/bin/grep -Il -E "krk_daniel|kqk_daniel|half\.rs|quarter\.rs|knight_follow|knight_push|knight distance|target cage|quarter cage|cage lock square|waiting move target|King approach square|half cage|king approach square|mate-trap|refusal manoeuvre" 2>/dev/null | head -20' || true
