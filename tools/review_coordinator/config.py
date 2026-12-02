"""Settings of one review run, read from one settings file.

Every entry point takes the path of one settings file as its first argument and uses nothing else: no
environment variable and no further option can select another graph, program, folder or CLI. The driver
writes the file's hash to its log. rehearsal.py builds its own, separate settings from the file it is given.
"""
from dataclasses import dataclass, fields
import hashlib
import json
from pathlib import Path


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
    review: str = ''      # which review this is, in words; used nowhere


def load(path):
    """(settings, sha256 of the file). Unknown and missing entries are refused."""
    data = Path(path).read_bytes()
    entries = json.loads(data)
    known = {field.name for field in fields(Config)}
    if not isinstance(entries, dict) or set(entries) - known:
        raise SystemExit(f'STOPPED: {path} has entries that are no settings: {sorted(set(entries) - known)}')
    for name in ('proxy_allow', 'expected_refusals'):
        if name in entries:
            entries[name] = tuple(entries[name])
    try:
        return Config(**entries), hashlib.sha256(data).hexdigest()
    except TypeError as error:
        raise SystemExit(f'STOPPED: {path} is incomplete: {error}')
