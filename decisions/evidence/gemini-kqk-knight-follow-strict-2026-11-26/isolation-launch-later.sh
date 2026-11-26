#!/usr/bin/env bash
set -euo pipefail
review_base=/var/tmp/kqk-strict-20261126
review_kind=$1
shift
case "$review_kind" in
  probe|review) ;;
  *) exit 2 ;;
esac
review_run="$review_base/$review_kind"
mounts=(--ro-bind "$review_run/input" /input)
if [[ "$review_kind" == review ]]; then
  mounts+=(--ro-bind "$review_run/input/prompt.md" /work/prompt.md
           --ro-bind "$review_run/input/instructions.md" /work/instructions.md)
fi
for supplied in 02-measure.md 03-compare.md 03-author-source.zip author-graph.tsv author-graph-manifest.json; do
  if [[ -f "$review_run/input/$supplied" ]]; then
    mounts+=(--ro-bind "$review_run/input/$supplied" "/work/$supplied")
  fi
done
exec bwrap --unshare-user --unshare-pid --unshare-ipc --unshare-uts --die-with-parent --new-session \
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/sbin /sbin \
  --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --dir /mnt --dir /etc --ro-bind /etc/ssl /etc/ssl --ro-bind /etc/resolv.conf /etc/resolv.conf \
  --ro-bind /etc/hosts /etc/hosts --ro-bind /etc/nsswitch.conf /etc/nsswitch.conf \
  --ro-bind /etc/passwd /etc/passwd --ro-bind /etc/group /etc/group --ro-bind /etc/ld.so.cache /etc/ld.so.cache \
  --proc /proc --dev /dev --tmpfs /tmp --dir /var/tmp \
  --bind "$review_run/profile" /home/reviewer --bind "$review_run/work" /work \
  "${mounts[@]}" --ro-bind "$review_base/mechanics/chess" /work/chess \
  --ro-bind "$review_base/agy" /agy \
  --ro-bind "$review_base/settings.json" /settings.json \
  --chdir /work --clearenv --setenv HOME /home/reviewer --setenv USER kqkreview \
  --setenv PATH /usr/bin:/bin --setenv LANG C.UTF-8 --setenv TERM dumb \
  --setenv PYTHONPATH /work --setenv PYTHONDONTWRITEBYTECODE 1 "$@"
