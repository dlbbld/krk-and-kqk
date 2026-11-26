#!/bin/zsh
# usage: launch_grok.sh <n-method> <stage tag> <prompt>   (grok-4.7, effort high, web search off, sandbox "review")
m=$1; s=$2; prompt=$3
R=/Users/claudecode/review-knight-follow-2026-11-26; out=$R/$m/grok; mkdir -p $out; X=$R/$m/inputs
W=/Users/reviewer/gate-2026-11-26/grok/$m
E=(/usr/bin/env -i HOME=/Users/reviewer USER=reviewer LOGNAME=reviewer SHELL=/bin/zsh LANG=en_US.UTF-8 PATH=/Users/reviewer/.cargo/bin:/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin)
cd /tmp
case $s in
  stage2) sudo -n -u reviewer /usr/bin/tee $W/02-measure.md < $X/02-measure.md >/dev/null ;;
  stage3) sudo -n -u reviewer /usr/bin/tee $W/03-compare.md < $X/03-compare.md >/dev/null
          sudo -n -u reviewer /usr/bin/tee $W/03-author-source.zip < $X/03-author-source.zip >/dev/null ;;
esac
if [[ $s == stage1 ]]; then uuidgen | tr A-Z a-z > $out/session-id.txt; flag=-s; else flag=-r; fi
sid=$(cat $out/session-id.txt)
cmd=(/opt/homebrew/bin/grok -m grok-4.7 -p "$prompt" --effort high --always-approve --disable-web-search --sandbox review
     --tools run_terminal_cmd,read_file,write,search_replace,list_dir,grep,todo_write,get_task_output,wait_tasks,kill_task
     --output-format streaming-json $flag $sid)
{ echo "start: $(date -u +%FT%TZ)"; echo "cwd: $W"; printf 'argv:'; printf ' %q' "${cmd[@]}"; echo; } > $out/$s-launch.txt
sudo -n -u reviewer "${E[@]}" /bin/zsh -c 'cd "$1" && shift && exec "$@"' _ "$W" "${cmd[@]}" 2> $out/$s-stderr.log | /opt/homebrew/bin/python3 -I $R/bin/viewer.py $out/$s-stream.jsonl $out/$s-summary.log
code=${pipestatus[1]}
echo "exit: $code" >> $out/$s-launch.txt; echo "end: $(date -u +%FT%TZ)" >> $out/$s-launch.txt
exit $code
