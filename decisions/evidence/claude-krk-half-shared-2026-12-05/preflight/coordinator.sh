#!/usr/bin/env bash
set -euo pipefail

repo=$(git rev-parse --show-toplevel)
packet="$repo/target/claude-krk-half-2026-12-05"
run=/tmp/claude-krk-half-d10c686d-2026-12-05
workspace=/mnt/c/Users/ClaudeCode/AppData/Local/Temp/claude-krk-half-2026-12-05-stage-workspace
venv=/root/claude-krk-half-20261205-venv
source_commit=d10c686dd9c6eecfe97698f1930fc01ef740e329
source_identity=443117dacc17f82e

sandbox() {
    bwrap --unshare-all --die-with-parent --new-session \
        --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib \
        --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp \
        --ro-bind "$venv" /venv --clearenv --setenv PATH /usr/bin \
        --setenv PYTHONDONTWRITEBYTECODE 1 --setenv PYTHONHASHSEED 0 \
        --chdir /tmp "$@"
}

freeze() {
    local folder=$1
    if test -e "$folder/SHA256SUMS"; then
        echo "Already frozen: $folder" >&2
        exit 1
    fi
    (
        cd "$folder"
        find . -type f ! -name SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum > SHA256SUMS
        sha256sum -c --status SHA256SUMS
    )
    chmod -R a-w "$folder"
}

verify() {
    (cd "$1" && sha256sum -c --status SHA256SUMS)
}

prepare() {
    umask 077
    mkdir "$run"
    mkdir "$run/programs"
    local program
    for program in review_checker review_paired_compare review_board_compare; do
        git show "$source_commit:tools/${program}.py" > "$run/programs/${program}.py"
    done
    (
        cd "$run/programs"
        sha256sum -c --status <<'HASHES'
f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c  review_checker.py
e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7  review_paired_compare.py
c676155828a31141bcd5f5c5be592fc0ed12808f38156398f7ed9fe22c93f504  review_board_compare.py
HASHES
    )
    freeze "$run/programs"
    echo "$run"
}

freeze_first() {
    mkdir "$run/first"
    local file
    for file in reading.md selector.py games.md usability.md access.md; do
        test -s "$workspace/$file"
    done
    if find "$workspace" -type l | read -r found; then
        echo "Unexpected symbolic link in reviewer workspace: $found" >&2
        exit 1
    fi
    cp -r "$workspace/." "$run/first/"
    cp "$packet"/stage1*.md "$run/first/"
    cp "$packet"/stage1*.jsonl "$run/first/"
    for file in "$packet"/stage1*.stderr; do
        if test -f "$file"; then cp "$file" "$run/first/"; fi
    done
    for file in "$packet"/stage1*.stdout; do
        if test -f "$file"; then cp "$file" "$run/first/"; fi
    done
    freeze "$run/first"
}

blind() {
    local selector=$1
    local output=$2
    local status=0
    verify "$run/first"
    verify "$run/programs"
    mkdir "$output"
    sandbox --ro-bind "$run/programs" /programs --ro-bind "$run/first" /first \
        --bind "$output" /output -- /venv/bin/python -u /programs/review_checker.py \
        --selector "/first/$selector" --piece R --output /output/results \
        > "$output/checker.stdout" 2> "$output/checker.stderr" || status=$?
    printf '%s\n' "$status" > "$output/exit-code"
    PYTHONPATH="$repo/tools/review_coordinator" "$venv/bin/python" -c '
import sys
from pathlib import Path
from gates import check_blind, sha256
folder, code, selector, checker = sys.argv[1:]
state, problems = check_blind(Path(folder), int(code), sha256(selector), sha256(checker), "R")
print(state)
for problem in problems:
    print(problem)
' "$output/results" "$status" "$run/first/$selector" "$run/programs/review_checker.py" | tee "$output/gate"
    freeze "$output"
}

graph() {
    verify "$run/second"
    test "$(git rev-parse HEAD)" = "$source_commit"
    mkdir "$run/author" "$run/author-build"
    git archive "$source_commit" Cargo.toml Cargo.lock src | tar -xf - -C "$run/author-build"
    "$venv/bin/python" - "$packet/manifest.json" "$run/author-build" <<'PY'
import hashlib
import json
from pathlib import Path
import sys

manifest_path, source = map(Path, sys.argv[1:])
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
expected = manifest["comparison_source_sha256_raw"]
actual = {path.relative_to(source).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
          for path in source.rglob("*") if path.is_file()}
assert actual == expected, "Author build source does not match the pinned Git blobs"
PY
    cp "$packet/graph-execution-note.md" "$run/author/"
    PATH="/root/.cargo/bin:$PATH" CARGO_TARGET_DIR="$run/rust" cargo run --quiet --release --locked \
        --manifest-path "$run/author-build/Cargo.toml" --bin krk_daniel -- --half graph \
        > "$run/author/graph.tsv" 2> "$run/author/graph.stderr"
    test "$(sed -n '1p' "$run/author/graph.tsv")" = "$(printf 'source\t%s' "$source_identity")"
    test "$(sed -n '2p' "$run/author/graph.tsv")" = "$(printf 'method\tKRK half-board')"
    freeze "$run/author"
}

paired() {
    verify "$run/first"
    verify "$run/second"
    verify "$run/programs"
    verify "$run/blind"
    verify "$run/author"
    test "$(cat "$run/blind/gate")" = ok
    mkdir "$run/comparison"
    local paired_status=0
    local board_status=0
    sandbox --ro-bind "$run/programs" /programs --ro-bind "$run/first" /first \
        --ro-bind "$run/blind/results" /blind --ro-bind "$run/author" /author \
        --bind "$run/comparison" /output -- /venv/bin/python -u /programs/review_paired_compare.py \
        --selector /first/selector.py --piece R --graph /author/graph.tsv \
        --blind-summary /blind/summary.json --output /output/paired.json \
        --states /output/comparison-states.jsonl --differences /output/differences.jsonl \
        > "$run/comparison/paired.stdout" 2> "$run/comparison/paired.stderr" || paired_status=$?
    printf '%s\n' "$paired_status" > "$run/comparison/paired-exit-code"
    if [[ $paired_status = 0 || $paired_status = 1 ]] &&
        "$venv/bin/python" -c 'import json,sys; assert json.load(open(sys.argv[1]))["comparison complete"] is True' "$run/comparison/paired.json"; then
        "$venv/bin/python" "$run/programs/review_board_compare.py" --graph "$run/author/graph.tsv" \
            --per-start "$run/blind/results/per-start.tsv" --reached "$run/blind/results/reached.tsv" \
            --output "$run/comparison/by-board.json" \
            > "$run/comparison/by-board.stdout" 2> "$run/comparison/by-board.stderr" || board_status=$?
        printf '%s\n' "$board_status" > "$run/comparison/by-board-exit-code"
    else
        board_status=2
    fi
    PYTHONPATH="$repo/tools/review_coordinator" "$venv/bin/python" -c '
import sys
from pathlib import Path
from gates import check_compare, sha256
folder, pair_code, board_code, selector, paired, identity = sys.argv[1:]
state, problems = check_compare(Path(folder), int(pair_code), int(board_code),
                                sha256(selector), sha256(paired), identity, "KRK half-board")
print(state)
for problem in problems:
    print(problem)
' "$run/comparison" "$paired_status" "$board_status" "$run/first/selector.py" \
     "$run/programs/review_paired_compare.py" "$source_identity" | tee "$run/comparison/gate"
    freeze "$run/comparison"
}

give_second() {
    verify "$run/first"
    local source suffix destination
    for source in "$run/blind" "$run"/blind-*; do
        if ! test -d "$source"; then continue; fi
        verify "$source"
        suffix=${source#"$run/blind"}
        destination="$workspace/blind-result$suffix"
        mkdir "$destination"
        cp "$source/results/"{summary.json,per-start.tsv,reached.tsv,findings.jsonl} "$destination/"
    done
    cp "$packet/02-measure.md" "$workspace/"
    (cd "$run/first" && sha256sum selector*.py reading.md instructions.md) > "$workspace/frozen-input-sha256.txt"
}

give_third() {
    verify "$run/first"
    verify "$run/second"
    verify "$run/author"
    verify "$run/comparison"
    test "$(cat "$run/comparison/gate")" = ok
    mkdir "$workspace/comparison"
    cp "$run/comparison/"{paired.json,differences.jsonl,by-board.json} "$workspace/comparison/"
    cp "$packet/"{03-compare.md,03-author-source.zip} "$workspace/"
    "$venv/bin/python" - "$workspace" "$packet/manifest.json" <<'PY'
import hashlib
import json
from pathlib import Path
import sys
import zipfile

workspace, manifest_path = map(Path, sys.argv[1:])
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
archive = workspace / "03-author-source.zip"
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
assert digest == manifest["file_sha256_raw"][archive.name]
with zipfile.ZipFile(archive) as source:
    source.extractall(workspace / "author-source")
(workspace / "author-source-identity.txt").write_text(
    f"Git commit: {manifest['source_commit']}\n"
    f"Runtime source identity: {manifest['runtime_source_identity']}\n"
    f"SHA-256 of {archive.name}: {digest}\n",
    encoding="utf-8",
)
PY
}

freeze_report() {
    local stage=$1 destination source report addendum file
    if [[ $stage = 2 ]]; then
        destination="$run/second"
        source=02-measure.md
        report=measurement.md
    else
        verify "$run/second"
        destination="$run/third"
        source=03-compare.md
        report=comparison.md
    fi
    addendum="access-stage$stage.md"
    verify "$run/first"
    for file in instructions.md selector-interface.md prompt.md reading.md games.md usability.md access.md; do
        cmp "$run/first/$file" "$workspace/$file"
    done
    for file in "$run/first"/selector*.py; do
        cmp "$file" "$workspace/${file##*/}"
    done
    test -s "$workspace/$report"
    test -s "$workspace/$addendum"
    mkdir "$destination"
    cp "$workspace/$report" "$workspace/$addendum" "$workspace/$source" "$destination/"
    cp "$packet"/stage"$stage"*.md "$packet"/stage"$stage"*.jsonl "$destination/"
    for file in "$packet"/stage"$stage"*.stderr; do
        if test -f "$file"; then cp "$file" "$destination/"; fi
    done
    if [[ $stage = 2 ]]; then
        cp "$workspace/"{frozen-input-sha256.txt,approach-witness.txt,witness_checks.py,stage2-witness-results.txt} "$destination/"
        if test -f "$workspace/selector-corrected.py"; then cp "$workspace/selector-corrected.py" "$destination/"; fi
    else
        cmp "$run/second/measurement.md" "$workspace/measurement.md"
        cmp "$run/second/access-stage2.md" "$workspace/access-stage2.md"
        cp "$workspace/author-source-identity.txt" "$destination/"
    fi
    freeze "$destination"
}

case "${1:-}" in
    prepare) prepare ;;
    local-check)
        [[ $2 =~ ^[A-Za-z0-9_.-]+\.py$ ]]
        sandbox --ro-bind "$workspace" /review --chdir /review -- /venv/bin/python -u "$2" "${@:3}"
        ;;
    sample-games)
        mkdir "$run/sample-games"
        cp "$workspace/selector.py" "$workspace/sample_games.py" "$run/sample-games/"
        sandbox --bind "$run/sample-games" /sample --chdir /sample -- /venv/bin/python -u sample_games.py \
            > "$run/sample-games/stdout" 2> "$run/sample-games/stderr"
        cmp "$workspace/selector.py" "$run/sample-games/selector.py"
        cmp "$workspace/sample_games.py" "$run/sample-games/sample_games.py"
        cp "$run/sample-games/stdout" "$workspace/stage1-samples.txt"
        cp "$run/sample-games/stderr" "$packet/stage1-samples.stderr"
        grep '^\*\*Result:\*\*' "$run/sample-games/stdout"
        freeze "$run/sample-games"
        ;;
    freeze-first) freeze_first ;;
    freeze) freeze "$run/$2" ;;
    verify) verify "$run/$2" ;;
    blind) blind "${2:-selector.py}" "$run/${3:-blind}" ;;
    graph) graph ;;
    paired) paired ;;
    give-second) give_second ;;
    give-third) give_third ;;
    freeze-report) [[ $2 = 2 || $2 = 3 ]]; freeze_report "$2" ;;
    *) echo "Unknown action" >&2; exit 2 ;;
esac
