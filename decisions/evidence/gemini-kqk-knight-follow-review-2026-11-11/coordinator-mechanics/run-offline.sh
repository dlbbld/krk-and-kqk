#!/usr/bin/env bash
set -euo pipefail
umask 077
base=/var/tmp/kqk-knight-follow-7cba5bc-coordinator
stage=/var/tmp/kqk-knight-follow-7cba5bc-isolated
run_name=$1
shift
input="$base/offline-input-$run_name"
output="$base/offline-$run_name"
mkdir "$output"
chmod 0711 "$output"
install -d -o kqkreview -g kqkreview -m 0700 "$output/work"
date --iso-8601=seconds > "$output/start.txt"
printf '%s\0' "$@" > "$output/argv.nul"
set +e
runuser -u kqkreview -- /usr/bin/bwrap \
    --unshare-all --die-with-parent --new-session --clearenv \
    --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
    --proc /proc --dev /dev --tmpfs /tmp \
    --ro-bind "$input" /inputs --ro-bind "$stage/mechanics" /mechanics \
    --bind "$output/work" /output --chdir /output \
    --setenv PATH /usr/bin:/bin --setenv LANG C.UTF-8 \
    --setenv PYTHONPATH /mechanics --setenv PYTHONDONTWRITEBYTECODE 1 \
    --setenv PYTHONUNBUFFERED 1 --setenv LC_ALL C.UTF-8 \
    "$@" > "$output/stdout.log" 2> "$output/stderr.log"
result=$?
set -e
date --iso-8601=seconds > "$output/end.txt"
printf '%s\n' "$result" > "$output/exit.txt"
printf '%s completed with exit %s\n' "$run_name" "$result"
exit "$result"
