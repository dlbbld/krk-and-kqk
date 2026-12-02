"""Pinned settings of Grok's KRK quarter-board review of 2026-12-02.

Every entry point of a review run uses LIVE and nothing else: no environment variable and no command-line
option can select another graph, program, folder or CLI. rehearsal.py builds its own, separate settings.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    root: str             # the coordinator's folder for this review
    method: str           # folder name of the method
    piece: str            # R or Q
    workspace: str        # the reviewer's working folder: the only folder the reviewer CLI can read in its home
    run_folder: str       # where the coordinator runs the reviewer's selector, in the reviewer account
    packet: str           # the packet built by tools/prepare_independent_review.py
    programs: str         # the coordinator's three programs, copied from the packet's commit
    program_sha256: dict
    graph: str            # the author's exported graph
    graph_sha256: str
    graph_method: str     # the graph's "method" header
    source_identity: str  # the graph's "source" header and the packet's runtime source identity
    cli: str              # the reviewer CLI
    proxy_port: int = 18443
    proxy_allow: tuple = ('x.ai', 'grok.com')            # the model provider's hosts
    expected_refusals: tuple = ('api.mixpanel.com',)     # the CLI's usage statistics; refused, and no concern


LIVE = Config(
    root='/Users/claudecode/review-krk-quarter-2026-12-02',
    method='krk-quarter',
    piece='R',
    workspace='/Users/reviewer/gate-2026-12-02/grok/krk-quarter',
    run_folder='/Users/reviewer/coordinator-2026-12-02/krk-quarter',
    packet='/Users/claudecode/review-krk-quarter-2026-12-02/packets/krk-quarter',
    programs='/Users/claudecode/review-krk-quarter-2026-12-02/programs',
    program_sha256={
        'review_checker.py': 'f379ab58556ea259924e435280ce9874f08f48a9d75bed2b72c2b7680b7b561c',
        'review_paired_compare.py': 'e922cffd327295e574f919f2e9aa721052d2ede8cc906f4851dba963fdc07ba7',
        'high_level_review_compare.py': '674763c52d649d6779b4892af435787fa647e34c36d8991b4270ef33b4d0679e',
    },
    graph='/Users/claudecode/review-krk-quarter-2026-12-02/preflight/krk-quarter-graph.tsv',
    graph_sha256='822dac9f753971651078f91aac29661d06830546fd42dd225bd7db3688f51912',
    graph_method='KRK quarter-board',
    source_identity='443117dacc17f82e',
    cli='/opt/homebrew/bin/grok',
)
