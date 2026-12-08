#!/bin/zsh
# usage: watch_stage.sh <stage>  -- exit when that stage is frozen, the driver ends, or the reviewer's output and workspace stay unchanged for 45 minutes
R=/Users/claudecode/review-kqk-knight-follow-2026-12-02; s=$1; last=""; idle=0
while true; do
  grep -q "kqk-knight-follow $s frozen" $R/run_review.log && { echo "FROZEN $s"; tail -3 $R/run_review.log; exit 0; }
  kill -0 $(cat $R/driver.pid) 2>/dev/null || { sleep 5; grep -q "kqk-knight-follow $s frozen" $R/run_review.log && continue; echo "DRIVER ENDED"; tail -5 $R/run_review.log; exit 1; }
  cd /tmp
  sig="$(cat $R/kqk-knight-follow/grok/*-stream.jsonl 2>/dev/null | wc -c) $(sudo -n -u reviewer /bin/zsh -c '/bin/ls -lR /Users/reviewer/gate-2026-12-02/grok/kqk-knight-follow 2>/dev/null | /usr/bin/grep -v target | /usr/bin/cksum')"
  if [[ "$sig" == "$last" ]]; then idle=$((idle+1)); else idle=0; last="$sig"; fi
  [[ $idle -ge 45 ]] && { echo "NO CHANGE for 45 minutes"; tail -3 $R/kqk-knight-follow/grok/*-summary.log | cut -c1-200; exit 2; }
  sleep 60
done
