#!/bin/zsh
# usage: watch.sh <method> -- exit when the driver ends, or when Grok's output and workspace stay unchanged for 40 minutes
R=/Users/claudecode/review-high-level; m=$1; last=""; idle=0
while true; do
  pgrep -f "bin/run.py $m" >/dev/null || { echo "DRIVER ENDED"; tail -5 $R/run_$m.log; exit 0; }
  cd /tmp
  sig="$(cat $R/$m/grok/*-stream.jsonl 2>/dev/null | wc -c) $(sudo -n -u reviewer /usr/bin/find /Users/reviewer/high-level/grok/$m -type f -newer $R/$m/workspace-inputs.sha256 2>/dev/null | wc -l) $(sudo -n -u reviewer /bin/zsh -c "/bin/ls -l /Users/reviewer/high-level/grok/$m" 2>/dev/null | cksum)"
  if [[ "$sig" == "$last" ]]; then idle=$((idle+1)); else idle=0; last="$sig"; fi
  [[ $idle -ge 40 ]] && { echo "NO CHANGE for 40 minutes"; tail -3 $R/$m/grok/*-summary.log | cut -c1-200; exit 2; }
  sleep 60
done
