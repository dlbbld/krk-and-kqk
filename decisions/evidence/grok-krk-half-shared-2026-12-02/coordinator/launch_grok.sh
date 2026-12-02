#!/bin/zsh
# usage: launch_grok.sh <stage tag> <prompt>   (grok-4.7, effort high, web search off, sandbox "review"; one session for all stages)
. ${0:A:h}/common.sh
s=$1; prompt=$2; mkdir -p $OUT
cd /tmp
if [[ $s == stage1 ]]; then uuidgen | tr A-Z a-z > $OUT/session-id.txt; flag=-s; else flag=-r; fi
sid=$(cat $OUT/session-id.txt)
cmd=(/opt/homebrew/bin/grok -m grok-4.7 -p "$prompt" --effort high --always-approve --disable-web-search --sandbox review
     --tools run_terminal_cmd,read_file,write,search_replace,list_dir,grep,todo_write,get_task_output,wait_tasks,kill_task
     --output-format streaming-json $flag $sid)
{ echo "start: $(date -u +%FT%TZ)"; echo "cwd: $W"; printf 'argv:'; printf ' %q' "${cmd[@]}"; echo; } > $OUT/$s-launch.txt
sudo -n -u reviewer "${E[@]}" /bin/zsh -c 'cd "$1" && shift && exec "$@"' _ "$W" "${cmd[@]}" 2> $OUT/$s-stderr.log | $PY -I $R/bin/viewer.py $OUT/$s-stream.jsonl $OUT/$s-summary.log
code=${pipestatus[1]}
echo "exit: $code" >> $OUT/$s-launch.txt; echo "end: $(date -u +%FT%TZ)" >> $OUT/$s-launch.txt
exit $code
