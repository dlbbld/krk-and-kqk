# Shared settings of the Grok KRK half-board review of 2026-12-02 (instruction-first, shared checker, with the optional fourth stage).
# REHEARSAL_* variables exist only for the rehearsal of the coordinator steps before launch; a review run sets none of them.
R=${REHEARSAL_ROOT:-/Users/claudecode/review-krk-half-2026-12-02}
M=krk-half
PIECE=R
P=$R/packets/$M                      # coordinator packet; only its stage files ever reach the reviewer
X=$R/$M/inputs                       # verified copies of the packet files
OUT=$R/$M/grok                       # launch records, streams and freezes
PROGRAMS=/Users/claudecode/review-krk-half-2026-12-02/programs   # the three coordinator programs at the packet's commit
G=${REHEARSAL_GRAPH:-/Users/claudecode/review-krk-half-2026-12-02/preflight/krk-half-graph.tsv}   # the author's graph
W=/Users/reviewer/gate-2026-12-02/grok/$M                        # the reviewer's workspace: the only folder Grok works in
C=${REHEARSAL_ACCOUNT_FOLDER:-/Users/reviewer/coordinator-2026-12-02/$M}   # where the coordinator runs the reviewer's selector; never Grok's folder
E=(/usr/bin/env -i HOME=/Users/reviewer USER=reviewer LOGNAME=reviewer SHELL=/bin/zsh LANG=en_US.UTF-8 PATH=/Users/reviewer/.cargo/bin:/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin)
PY=/usr/local/bin/python3            # Python 3.12.8 with python-chess 1.11.1, the same for reviewer and coordinator
NONET='(version 1)(allow default)(deny network*)'
