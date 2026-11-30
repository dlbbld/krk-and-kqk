#!/bin/zsh
# usage: between_hl.sh <key>
# After a frozen high-level run: check the freeze against the live workspace and the packet,
# archive the reviewer's temp files and Grok state, then empty the reviewer account for the next run.
set -e
m=$1; R=/Users/claudecode/review-high-level; F=$R/$m/grok/frozen; A=$R/$m/grok-after-run-archive
W=/Users/reviewer/high-level/grok/$m; O=$R/$m/after-run-check.txt
[ -f $F/SHA256SUMS ] || { echo "missing freeze: $F"; exit 1; }
[ -e $O ] && { echo "already cleaned: $O"; exit 1; }
mkdir -p $A; cd /tmp
live=$(sudo -n -u reviewer /bin/zsh -c "cd $W && /usr/bin/find . -type f -not -path '*/target/*' -not -path '*/__pycache__/*' | sort | xargs /usr/bin/shasum -a 256")
frozen=$(cd $F/workspace && find . -type f | sort | xargs shasum -a 256)
[[ "$live" == "$frozen" ]] || { echo "frozen workspace differs from live workspace; nothing removed"; exit 1; }
changed=$(cd $F/workspace && shasum -a 256 -c $R/$m/workspace-inputs.sha256 2>/dev/null | grep -v ': OK$' || true)
{
  echo "after-run cleanup: $(date -u +%FT%TZ)"
  echo "frozen workspace equals the live workspace (all files except target/ and __pycache__, by SHA-256): $(echo "$frozen" | wc -l | tr -d ' ') files"
  echo "packet inputs changed in the frozen workspace: ${changed:-none}"
} > $O
T=$(sudo -n -u reviewer /usr/bin/getconf DARWIN_USER_TEMP_DIR)
sudo -n -u reviewer /bin/zsh -c "/usr/bin/find /private/tmp /private/var/tmp $T -user reviewer -mindepth 1 2>/dev/null" > $A/reviewer-tmp-list.txt || true
sudo -n -u reviewer /usr/bin/tar -czf - -T - < $A/reviewer-tmp-list.txt > $A/reviewer-tmp.tgz 2>/dev/null || true
if [ -s $A/reviewer-tmp-list.txt ] && ! tar -tzf $A/reviewer-tmp.tgz >/dev/null 2>&1; then echo "temp archive failed; nothing removed"; exit 1; fi
sudo -n -u reviewer /bin/zsh -c 'cd /Users/reviewer && /usr/bin/tar -czf - .grok/sessions .grok/memtrace .grok/logs 2>/dev/null' > $A/grok-state.tgz || true
{
  echo "reviewer temp entries archived to grok-after-run-archive/reviewer-tmp.tgz: $(wc -l < $A/reviewer-tmp-list.txt | tr -d ' ') (list in reviewer-tmp-list.txt)"
  echo "Grok sessions, memtrace and logs archived to grok-after-run-archive/grok-state.tgz"
} >> $O
sudo -n -u reviewer /bin/rm -rf $W
sudo -n -u reviewer /bin/zsh -c 'cd /Users/reviewer && /bin/rm -rf .grok/sessions .grok/memtrace; : > .grok/logs/unified.jsonl'
for d in /private/tmp /private/var/tmp; do sudo -n -u reviewer /usr/bin/find $d -mindepth 1 -maxdepth 1 -user reviewer -exec /bin/rm -rf {} + 2>/dev/null || true; done
sudo -n -u reviewer /usr/bin/find $T -mindepth 1 -maxdepth 1 -user reviewer -exec /bin/rm -rf {} + 2>/dev/null || true
{
  echo "removed: reviewer workspace, Grok session files and memtrace, reviewer temp files; Grok log emptied"
  echo "grok memory clear (--all): $(sudo -n -u reviewer /usr/bin/env -i HOME=/Users/reviewer PATH=/usr/bin:/bin /opt/homebrew/bin/grok memory clear --all 2>&1 | tr '\n' ' ')"
  echo "files under /Users/reviewer/high-level: $(sudo -n -u reviewer /usr/bin/find /Users/reviewer/high-level -type f 2>/dev/null | wc -l | tr -d ' ')"
  echo "grok sessions dir: $(sudo -n -u reviewer /bin/ls -A /Users/reviewer/.grok/sessions 2>&1 | tr '\n' ' ')"
  echo "reviewer files in /tmp, /var/tmp and own temp: $(sudo -n -u reviewer /bin/zsh -c "/usr/bin/find /private/tmp /private/var/tmp $T -user reviewer -mindepth 1 2>/dev/null" | wc -l | tr -d ' ')"
} >> $O
cat $O
