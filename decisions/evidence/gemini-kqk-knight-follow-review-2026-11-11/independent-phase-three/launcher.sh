#!/usr/bin/env bash
set -euo pipefail
umask 077
run_name=$1
model=$2
prompt_file=$3
base=/var/tmp/kqk-knight-follow-7cba5bc-coordinator
review_stage=/var/tmp/kqk-knight-follow-7cba5bc-isolated
case "$run_name" in
  probe*|reading*|implementation*|measurement*|comparison*) ;;
  *) printf 'Invalid run name\n' >&2; exit 2;;
esac
case "$model" in
  gemini-4-argon-high|gemini-3.8-flash-high) ;;
  *) printf 'Model outside the verified high-effort inventory\n' >&2; exit 2;;
esac
run_dir="$base/live-$run_name"
mkdir "$run_dir"
chmod 0700 "$run_dir"
install -d -o kqkreview -g kqkreview -m 0700 "$run_dir/profile" "$run_dir/work"
auth_path=.gemini/antigravity-cli/antigravity-oauth-token
install -d -o kqkreview -g kqkreview -m 0700 "$run_dir/profile/.gemini" "$run_dir/profile/.gemini/antigravity-cli"
install -o kqkreview -g kqkreview -m 0600 "/home/kqkreview/$auth_path" "$run_dir/profile/$auth_path"
if [[ "$run_name" != probe ]]; then
  agent_dir="$run_dir/profile/.gemini/config/agents"
  install -d -o kqkreview -g kqkreview -m 0700 "$run_dir/profile/.gemini/config" "$agent_dir"
  install -m 0444 "$base/isolated-reviewer.md" "$agent_dir/isolated-reviewer.md"
  agent_flag=(--agent isolated-reviewer)
else
  agent_flag=()
fi
install -m 0644 -o root -g root "$(readlink -f /etc/resolv.conf)" "$run_dir/resolv.conf"
install -m 0644 -o root -g root /etc/ssl/certs/ca-certificates.crt "$run_dir/ca-certificates.crt"
chmod 0711 "$run_dir" "$base"
settings='{"permissions":{"allow":["read_file(/review)","write_file(/review)"],"deny":["command(*)","run_command(*)","search_web(*)","unsandboxed(*)","read_url(*)","execute_url(*)","download_url(*)","mcp(*)","read_file(/profile)","read_file(/usr)","read_file(/proc)","read_file(/etc)","read_file(/dev)","read_file(/tmp)"]}}'
mounts=()
case "$run_name" in
  probe*) install -m 0444 "$base/probe-input.txt" "$run_dir/work/probe-input.txt" ;;
  reading*|implementation*|measurement*|comparison*)
    mounts+=(--ro-bind "$review_stage/initial/instructions.md" /review/instructions.md)
    mounts+=(--ro-bind "$review_stage/initial/prompt.md" /review/prompt.md)
    extra="$base/inputs-$run_name"
    if [[ -d "$extra" ]]; then
      for path in "$extra"/*; do
        [[ -f "$path" && ! -L "$path" ]] || exit 2
        mounts+=(--ro-bind "$path" "/review/${path##*/}")
      done
    fi
    ;;

esac
printf '%s\n' "$settings" > "$run_dir/settings.json"
date --iso-8601=seconds > "$run_dir/start.txt"
set +e
runuser -u kqkreview -- /usr/bin/bwrap \
  --unshare-all --share-net --die-with-parent --new-session --clearenv \
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --proc /proc --dev /dev --tmpfs /tmp \
  --ro-bind "$base/agy" /agy \
  --ro-bind "$run_dir/resolv.conf" /etc/resolv.conf \
  --ro-bind "$run_dir/ca-certificates.crt" /etc/ssl/certs/ca-certificates.crt \
  --bind "$run_dir/profile" /profile --bind "$run_dir/work" /review "${mounts[@]}" \
  --chdir /review --setenv PATH /usr/bin:/bin --setenv LANG C.UTF-8 \
  --setenv HOME /profile --setenv USER kqkreview \
  /agy "${agent_flag[@]}" --new-project --mode accept-edits --disable-slash-commands --model "$model" --effort high \
    --settings "$settings" --output-format stream-json --print "$(cat "$prompt_file")" \
  > "$run_dir/stream.private.jsonl" 2> "$run_dir/stderr.private.log"
result=$?
set -e
date --iso-8601=seconds > "$run_dir/end.txt"
printf '%s\n' "$result" > "$run_dir/exit.txt"
printf '%s completed with exit %s\n' "$run_name" "$result"
exit "$result"
