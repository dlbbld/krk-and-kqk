#!/bin/zsh
# usage: after_review.sh  -- after the last freeze: archive Grok's state and temp files, then clear the reviewer account of this review
set -e
. ${0:A:h}/common.sh
A=$R/$M/grok-after-review-archive; mkdir -p $A
last=$(ls -d $OUT/stage*-frozen | tail -1); [ -f $last/SHA256SUMS ] || { echo "no freeze"; exit 1; }
cd /tmp
T=$(sudo -n -u reviewer /usr/bin/getconf DARWIN_USER_TEMP_DIR)
sudo -n -u reviewer /bin/zsh -c 'cd /Users/reviewer && /usr/bin/tar -czf - .grok/sessions .grok/memtrace .grok/logs 2>/dev/null' > $A/grok-state.tgz || true
sudo -n -u reviewer /bin/zsh -c '/usr/bin/find /private/tmp /private/var/tmp '"$T"' -user reviewer -type f -print0 2>/dev/null | /usr/bin/tar -czf - --null -T - 2>/dev/null' > $A/reviewer-tmp.tgz || true
sudo -n -u reviewer /bin/zsh -c 'cd /Users/reviewer && /bin/rm -rf .grok/sessions .grok/memtrace; : > .grok/logs/unified.jsonl'
sudo -n -u reviewer /usr/bin/env -i HOME=/Users/reviewer PATH=/usr/bin:/bin /opt/homebrew/bin/grok memory clear --all >/dev/null 2>&1 || true
sudo -n -u reviewer /bin/rm -rf /Users/reviewer/gate-2026-12-02 /Users/reviewer/coordinator-2026-12-02
for d in /private/tmp /private/var/tmp; do sudo -n -u reviewer /usr/bin/find $d -mindepth 1 -maxdepth 1 -user reviewer -exec /bin/rm -rf {} + 2>/dev/null || true; done
echo "archived to $A and cleared"
