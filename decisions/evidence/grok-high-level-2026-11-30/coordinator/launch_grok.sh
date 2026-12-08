#!/bin/zsh
# usage: launch_grok.sh <method> <tag> <prompt>   (grok-4.7, effort high, web search off, sandbox "review")
m=$1; s=$2; prompt=$3
R=/Users/claudecode/review-high-level; out=$R/$m/grok; mkdir -p $out
W=/Users/reviewer/high-level/grok/$m
E=(/usr/bin/env -i HOME=/Users/reviewer USER=reviewer LOGNAME=reviewer SHELL=/bin/zsh LANG=en_US.UTF-8 PATH=/Users/reviewer/.cargo/bin:/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin)
cd /tmp
if [[ $s == run ]]; then uuidgen | tr A-Z a-z > $out/session-id.txt; flag=-s; else flag=-r; fi
sid=$(cat $out/session-id.txt)
cmd=(/opt/homebrew/bin/grok -m grok-4.7 -p "$prompt" --effort high --always-approve --disable-web-search --sandbox review
     --tools run_terminal_cmd,read_file,write,search_replace,list_dir,grep,todo_write,get_task_output,wait_tasks,kill_task
     --output-format streaming-json $flag $sid)
{ echo "start: $(date -u +%FT%TZ)"; echo "cwd: $W"; printf 'argv:'; printf ' %q' "${cmd[@]}"; echo; } > $out/$s-launch.txt
sudo -n -u reviewer "${E[@]}" /bin/zsh -c 'cd "$1" && shift && exec "$@"' _ "$W" "${cmd[@]}" 2> $out/$s-stderr.log | /opt/homebrew/bin/python3 -I $R/bin/viewer.py $out/$s-stream.jsonl $out/$s-summary.log
code=${pipestatus[1]}
echo "exit: $code" >> $out/$s-launch.txt; echo "end: $(date -u +%FT%TZ)" >> $out/$s-launch.txt
exit $code
