#!/bin/zsh
# usage: pre_run_check.sh  -- prints the state of the reviewer account before a launch
E=(/usr/bin/env -i HOME=/Users/reviewer USER=reviewer LOGNAME=reviewer SHELL=/bin/zsh LANG=en_US.UTF-8 PATH=/Users/reviewer/.cargo/bin:/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin)
cd /tmp
echo "check started: $(date -u +%FT%TZ)"
echo "reviewer cannot list /Users/claudecode: $(sudo -n -u reviewer /bin/ls /Users/claudecode 2>&1 | head -1)"
echo "grok sessions dir: $(sudo -n -u reviewer /bin/ls -A /Users/reviewer/.grok/sessions 2>&1 | tr '\n' ' ')"
echo "grok memtrace dir: $(sudo -n -u reviewer /bin/ls -A /Users/reviewer/.grok/memtrace 2>&1 | tr '\n' ' ')"
echo "grok memory clear (--all): $(sudo -n -u reviewer "${E[@]}" /opt/homebrew/bin/grok memory clear --all 2>&1 | tr '\n' ' ')"
echo "grok log unified.jsonl: $(sudo -n -u reviewer /usr/bin/wc -c < /Users/reviewer/.grok/logs/unified.jsonl 2>&1) bytes"
echo "reviewer files in /tmp and /var/tmp: $(sudo -n -u reviewer /usr/bin/find /private/tmp /private/var/tmp -user reviewer 2>/dev/null | wc -l)"
T=$(sudo -n -u reviewer /usr/bin/getconf DARWIN_USER_TEMP_DIR)
echo "reviewer's own temp folder $T: $(sudo -n -u reviewer /usr/bin/find $T -type f 2>/dev/null | wc -l) files"
echo "top-level entries of reviewer: $(sudo -n -u reviewer /bin/ls -A /Users/reviewer | tr '\n' ' ')"
for d in gate-2026-12-02 coordinator-2026-12-02 gate-2026-12-01 gate-2026-11-26 gate-2026-11-18 high-level knight-follow knight-push krk-half krk-quarter round2 round3; do echo "  files under /Users/reviewer/$d: $(sudo -n -u reviewer /usr/bin/find /Users/reviewer/$d -type f 2>/dev/null | wc -l)"; done
echo "method-content scan (regular files; home, /tmp, /var/tmp, own temp; without Library, .rustup, .cargo/registry, .grok/bundled, .grok/docs, .codex/cache, .codex/plugins):"
sudo -n -u reviewer /bin/zsh -c '/usr/bin/find /Users/reviewer /private/tmp /private/var/tmp '"$T"' \( -path "*/Library" -o -path "*/.rustup" -o -path "*/.cargo/registry" -o -path "*/.grok/bundled" -o -path "*/.grok/docs" -o -path "*/.codex/cache" -o -path "*/.codex/plugins" \) -prune -o -type f -print0 2>/dev/null | /usr/bin/xargs -0 /usr/bin/grep -Il -E "krk_daniel|kqk_daniel|half\.rs|quarter\.rs|knight_follow|knight_push|knight distance|target cage|quarter cage|cage lock square|waiting move target|King approach square|shrink target|support mating square|King-free edge line|Rare corner start|rook cage lock|one-line quarter" 2>/dev/null | head -40'
echo "(end content scan)"
echo "name scan (krk|kqk|half-board|quarter-board|knight.follow, any case; home without Library):"
sudo -n -u reviewer /bin/zsh -c '/usr/bin/find /Users/reviewer -path "*/Library" -prune -o -type f -print0 2>/dev/null | /usr/bin/xargs -0 /usr/bin/grep -Iil -E "krk|kqk|half-board|quarter-board|knight.follow" 2>/dev/null | head -40'
echo "(end name scan)"
echo "grok: $(sudo -n -u reviewer "${E[@]}" /opt/homebrew/bin/grok --version 2>&1 | head -1)"
echo "grok models: $(sudo -n -u reviewer "${E[@]}" /opt/homebrew/bin/grok models 2>&1 | tr '\n' ' ')"
echo "grok sessions dir after sign-in check: $(sudo -n -u reviewer /bin/ls -A /Users/reviewer/.grok/sessions 2>&1 | tr '\n' ' ')"
echo "check ended: $(date -u +%FT%TZ)"
