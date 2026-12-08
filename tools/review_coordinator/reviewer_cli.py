"""What differs between the reviewer CLIs: the command line, the stream it prints, its session store, memory,
sign-in and sandbox profile.

The driver, the closing script and the probe take everything that depends on the CLI from here. The gates
(gates.py) and the coordinator's two computations (coordinator_run.py) are the same for every CLI. A settings
file selects the CLI with `reviewer` and names `model` and `effort`; both go on every command line.
"""
import collections
import json
import re
import subprocess

import account
from account import ENV

HOME = '/Users/reviewer'


class GrokStream:
    """The Grok CLI's streaming JSON: the request ended normally if its `end` event says `end_turn`."""
    session = None      # the driver names the session
    started = False     # this CLI keeps no record to look at while the request runs

    def __init__(self):
        self.last = None

    def see(self, event):
        if event.get('type') == 'end':
            self.last = event

    @property
    def normal(self):
        return bool(self.last) and self.last.get('stopReason') == 'end_turn'

    def results(self):
        return {'usage': (self.last or {}).get('usage'), 'model usage': (self.last or {}).get('modelUsage')}


class Grok:
    """The Grok CLI, with its own sandbox off inside the outer one, as in the three reviews of 2026-12-02."""
    name = 'grok'
    folder = HOME + '/.grok'
    session_store = HOME + '/.grok/sessions'    # copied into every freeze
    sandbox_profile = 'grok_sandbox.sb'
    names_session = True                         # the driver chooses the session's id before the first request
    records = False                              # the CLI keeps no record of model and tools that the driver reads
    TOOLS = 'run_terminal_cmd,read_file,write,search_replace,list_dir,grep,todo_write,get_task_output,wait_tasks,kill_task'

    def __init__(self, cfg):
        self.cfg = cfg

    def command(self, prompt, session, resumed):
        cfg = self.cfg
        return [cfg.cli, '-m', cfg.model, '-p', prompt, '--effort', cfg.effort, '--always-approve', '--disable-web-search',
                '--sandbox', 'off', '--tools', self.TOOLS, '--output-format', 'streaming-json', '-r' if resumed else '-s', session]

    def stream(self):
        return GrokStream()

    def turns(self):
        return set()

    def recorded(self, session=None, before=None, final=False, answered='each'):
        return [], []

    def selftest(self):
        return [('the CLI configuration cannot be written', f'echo x >> {self.folder}/config.toml', lambda code, text: code != 0),
                ('the CLI answers inside the sandbox', f'{self.cfg.cli} --sandbox off models', lambda code, text: code == 0)]

    def state_check(self, note, lines):
        sessions = account.entries(self.session_store)
        note(sessions is None or set(sessions) <= {'session_search.sqlite'}, f'CLI session store: {sessions}')
        memory = account.entries(self.folder + '/memtrace')
        note(not memory, f'CLI memory trace: {memory}')
        cleared = account.text([*ENV, self.cfg.cli, 'memory', 'clear', '--all'])
        lines.append(f'     CLI memory clear: {cleared[:120]}')

    def sign_in(self, note, lines):
        signed = account.text([*ENV, self.cfg.cli, 'models'])
        if 'logged in' not in signed:
            signed = account.text([*ENV, self.cfg.cli, 'models'])    # an expired token is renewed by the first call
        note('logged in' in signed, f'CLI sign-in: {signed.splitlines()[0] if signed else "no answer"}')
        lines.append(f'     CLI version: {account.text([*ENV, self.cfg.cli, "--version"])[:80]}')

    def state(self):
        """Paths below the home folder that the close archives: sessions, memory and logs."""
        return [name for name in ('.grok/sessions', '.grok/memtrace', '.grok/logs') if account.exists(f'{HOME}/{name}')]

    def removed(self, state):
        """The paths the close removes after the archive is read back."""
        return [HOME + '/.grok/sessions', HOME + '/.grok/memtrace']

    def after_removal(self):
        account.reviewer(['/usr/bin/tee', HOME + '/.grok/logs/unified.jsonl'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
        account.reviewer([*ENV, self.cfg.cli, 'memory', 'clear', '--all'], capture_output=True)


class CodexStream:
    """The Codex CLI's JSON lines: a request ended normally if its last turn completed."""

    def __init__(self):
        self.session, self.started, self.completed, self.errors = None, False, None, []

    def see(self, event):
        kind = str(event.get('type'))
        if kind == 'thread.started':
            self.session = event.get('thread_id')
        elif kind == 'turn.started':
            self.completed = None
        elif kind == 'turn.completed':
            self.completed = event
        elif kind in ('turn.failed', 'error'):
            self.errors.append(' '.join(json.dumps(event).split())[:300])
            if kind == 'turn.failed':
                self.completed = None
        elif kind.startswith('item.'):
            self.started = True      # the first output is there: the CLI has recorded this request's model

    @property
    def normal(self):
        return self.completed is not None

    def results(self):
        return {'usage': (self.completed or {}).get('usage'), 'model usage': None, 'stream errors': self.errors[:5]}


class Codex:
    """The Codex CLI, non-interactive, with its own sandbox off inside the outer one.

    Its own sandbox cannot start inside another sandbox, and it leaves the CLI's own network open. Every
    request names the model and the effort and switches off what reaches beyond the working folder: the
    connected apps (among them GitHub and an internet search), plugins, browser and computer use, image
    generation, memories, sub-agents (they can name another model), web search and the update check. The
    user's configuration file is not loaded.
    """
    name = 'codex'
    folder = HOME + '/.codex'
    session_store = HOME + '/.codex/sessions'
    sandbox_profile = 'codex_sandbox.sb'
    names_session = False        # the CLI names the session; the driver reads the id from the first stream
    records = True               # the session files record model, effort and offered tools of every request
    OFF = ('apps', 'plugins', 'remote_plugin', 'plugin_sharing', 'tool_suggest', 'browser_use', 'browser_use_external',
           'browser_use_full_cdp_access', 'in_app_browser', 'browser_annotation_api', 'computer_use', 'image_generation',
           'memories', 'multi_agent')
    SET = ('features.multi_agent_v2.disable_native_tools=true', 'features.multi_agent_v2.expose_spawn_agent_model_overrides=false',
           'web_search="disabled"', 'check_for_update_on_startup=false')
    STATE = ('sessions', 'archived_sessions', 'memories', 'history.jsonl', 'shell_snapshots', 'log')
    # The tools of a request with everything above switched off: commands, file edits, images of local files, the
    # clock, the session's own goal, questions to the user, and the listing of resources of connected servers, of
    # which there are none. All of them stay in the working folder and the CLI's own state. Any other name stops
    # the driver.
    TOP_TOOLS = {'functions.exec', 'functions.wait', 'functions.request_user_input', 'functions.request_user_input_async',
                 'functions.send_message_to_user_async', 'clock.sleep'}
    NESTED_TOOLS = {'apply_patch', 'exec_command', 'write_stdin', 'view_image', 'list_mcp_resources', 'list_mcp_resource_templates',
                    'read_mcp_resource', 'clock__curr_time', 'create_goal', 'get_goal', 'update_goal'}
    FOREIGN_TEXT = ('mcp__codex_apps', 'search_service', 'Deferred tool namespaces')    # in the instructions the CLI sends
    FOREIGN_ITEMS = ('web_search', 'image_generation', 'tool_search', 'mcp', 'computer', 'browser')    # in the items of a response

    def __init__(self, cfg):
        if 'astra' in cfg.model.lower():
            raise SystemExit('STOPPED: the settings name an Astra model; Daniel has excluded Astra for reviews')
        self.cfg = cfg

    def command(self, prompt, session, resumed):
        cfg = self.cfg
        options = ['--json', '--skip-git-repo-check', '--ignore-user-config', '--dangerously-bypass-approvals-and-sandbox',
                   '-m', cfg.model, '-c', f'model_reasoning_effort="{cfg.effort}"']
        for feature in self.OFF:
            options += ['--disable', feature]
        for setting in self.SET:
            options += ['-c', setting]
        return [cfg.cli, 'exec', *(['resume'] if resumed else []), *options, '--', *([session] if resumed else []), prompt]

    def stream(self):
        return CodexStream()

    def read_records(self):
        """Everything the session files record, by turn. The account check before stage one found the store
        absent, so every file in it is of this run."""
        found = {'paths': [path for path in account.files(self.session_store) if path.endswith('.jsonl')], 'sessions': set(),
                 'turns': {}, 'responses': collections.defaultdict(list), 'top': set(), 'nested': set(),
                 'foreign': collections.Counter(), 'limit': None, 'unidentified turns': [], 'unidentified responses': []}
        for path in found['paths']:
            for line in account.read(path).splitlines():
                try:
                    row = json.loads(line)
                except ValueError:
                    continue                      # the line the CLI is writing at this moment
                payload = row.get('payload') if isinstance(row, dict) else None
                if not isinstance(payload, dict):
                    continue
                kind = row.get('type')
                if kind == 'session_meta':
                    found['sessions'].add(str(payload.get('id')))
                elif kind == 'turn_context':
                    settings = (str(payload.get('model')), str(payload.get('effort')))
                    if turn_id(payload):
                        found['turns'][turn_id(payload)] = settings
                    else:
                        found['unidentified turns'].append(settings)
                elif kind == 'token_usage_record':
                    if turn_id(payload):
                        found['responses'][turn_id(payload)].append(str(payload.get('model')))
                    else:
                        found['unidentified responses'].append(str(payload.get('model')))
                elif kind == 'world_state':
                    listed = (payload.get('state') or {}).get('top_level_tools') or {}
                    found['top'].update(name for name, value in listed.items() if '.' in name and value is not None)
                elif kind == 'response_item':
                    item = str(payload.get('type'))
                    if item == 'additional_tools':
                        tools = tool_names(payload.get('tools') or [])
                        found['top'].update(tools[0])
                        found['nested'].update(tools[1])
                        found['tools listed'] = True
                    elif item == 'message' and payload.get('role') == 'developer':
                        text = json.dumps(payload.get('content'))
                        found['foreign'].update(f'"{mark}" in the instructions' for mark in self.FOREIGN_TEXT if mark in text)
                    elif any(word in item for word in self.FOREIGN_ITEMS):
                        found['foreign'][f'response item {item}'] += 1
                elif kind == 'event_msg' and payload.get('type') == 'token_count':
                    primary = (payload.get('rate_limits') or {}).get('primary') or {}
                    if 'used_percent' in primary:
                        found['limit'] = f'{primary["used_percent"]}% of the {primary.get("window_minutes")}-minute allowance used'
        return found

    def turns(self):
        """The ids of the turns the session files record so far."""
        return set(self.read_records()['turns'])

    def recorded(self, session=None, before=None, final=False, answered='each'):
        """(lines, problems): what the CLI's own session files record, checked against the settings.

        Always a problem: a second session, or a session other than `session`; a turn or a response of another
        model or effort than the settings name; a tool offered beyond the local ones; an outside tool's item.
        With `final`, the evidence must also be there: a session file of the session, its list of offered tools,
        and turns added since `before` (the turn ids before the request or the stage). With answered='each'
        every added turn must have a recorded response; with answered='one' at least one must.
        A record still being written is passed over while a request runs (final false).
        """
        cfg, found, problems = self.cfg, self.read_records(), []
        sessions, turns, responses = found['sessions'], found['turns'], found['responses']
        if len(sessions) > 1:
            problems.append(f'the session store holds {len(sessions)} sessions; a review has one')
        if session and sessions and sessions != {session}:
            problems.append(f'the session store holds session {", ".join(sorted(sessions))}, not the launched session {session}')
        for turn, (model, effort) in sorted(turns.items()):
            if model != cfg.model or effort != cfg.effort:
                problems.append(f'turn {turn} is recorded with model {model} and effort {effort}, not {cfg.model} and {cfg.effort}')
        for turn, models in sorted(responses.items()):
            for model in sorted(set(models) - {cfg.model}):
                problems.append(f'{models.count(model)} responses of turn {turn} are recorded from model {model}, not {cfg.model}')
        for model, effort in found['unidentified turns']:
            if model != cfg.model or effort != cfg.effort:
                problems.append(f'a turn without a turn id is recorded with model {model} and effort {effort}, not {cfg.model} and {cfg.effort}')
        for model in found['unidentified responses']:
            if model != cfg.model:
                problems.append(f'a response without a turn id is recorded from model {model}, not {cfg.model}')
        for name in sorted(found['top'] - self.TOP_TOOLS):
            problems.append(f'a tool beyond the local ones was offered: {name}')
        for name in sorted(found['nested'] - self.NESTED_TOOLS):
            problems.append(f'a nested tool beyond the local ones was offered: {name}')
        for name, count in sorted(found['foreign'].items()):
            problems.append(f'{name} ({count} times)')
        added = sorted(set(turns) - set(before or ()))
        if final:
            if not found['paths']:
                problems.append('the session store holds no session file')
            if not sessions:
                problems.append('the session files record no session')
            if session is None:
                problems.append('the launched session is not known')
            if found['unidentified turns'] or found['unidentified responses']:
                problems.append(f'{len(found["unidentified turns"])} turn settings and {len(found["unidentified responses"])} responses '
                                'are recorded without a turn id')
            if not found.get('tools listed'):
                problems.append('the session files record no list of offered tools')
            if not added:
                problems.append('the request added no turn to the session files')
            unanswered = [turn for turn in added if not responses.get(turn)]
            if answered == 'each' and unanswered:
                problems.append(f'no response is recorded for turn {", ".join(unanswered)}')
            if added and answered == 'one' and len(unanswered) == len(added):
                problems.append('no response is recorded for any turn of the stage')
        lines = [f'session files: {len(found["paths"])}, sessions: {", ".join(sorted(sessions)) or "none"}, launched session: {session or "unknown"}',
                 'turn settings recorded: ' + (', '.join(f'{turn} {model} {effort}' for turn, (model, effort) in sorted(turns.items())) or 'none'),
                 'turns added by this request or stage: ' + (', '.join(added) or 'none'),
                 'responses recorded: ' + (', '.join(f'{turn} {"/".join(sorted(set(models)))} x{len(models)}' for turn, models in sorted(responses.items())) or 'none'),
                 'tools offered: ' + (', '.join(sorted(found['top'])) or 'none recorded'),
                 'nested tools offered: ' + (', '.join(sorted(found['nested'])) or 'none recorded'),
                 'after the last response: ' + (found['limit'] or 'no usage record')]
        return lines, problems

    def selftest(self):
        return [('the CLI configuration cannot be written', f'echo x >> {self.folder}/config.toml', lambda code, text: code != 0),
                ('the CLI answers inside the sandbox', f'{self.cfg.cli} login status', lambda code, text: code == 0)]

    def state_check(self, note, lines):
        found = self.state()
        note(not found, f'CLI sessions, memory and logs: {found or "none"}')
        present = account.exists(self.folder + '/config.toml')
        lines.append(f'     CLI configuration file: {"present; no request loads it" if present else "none"}')

    def sign_in(self, note, lines):
        signed = account.text([*ENV, self.cfg.cli, 'login', 'status'])
        note('Logged in' in signed, f'CLI sign-in: {signed.splitlines()[0] if signed else "no answer"}')
        lines.append(f'     CLI version: {account.text([*ENV, self.cfg.cli, "--version"])[:80]}')

    def state(self):
        """Paths below the home folder that hold sessions, memory, history and logs: archived and removed at the close."""
        found = account.entries(self.folder) or []
        return sorted('.codex/' + name for name in found if name in self.STATE or re.fullmatch(r'.+\.sqlite(-wal|-shm)?', name))

    def removed(self, state):
        return [f'{HOME}/{name}' for name in state]

    def after_removal(self):
        pass


def turn_id(payload):
    """The record's turn id, or None if it has none: a missing, empty or non-text id identifies no turn."""
    value = payload.get('turn_id')
    return value if isinstance(value, str) and value.strip() else None


def tool_names(tools):
    """(offered tools as namespace.name, nested tools of the code-execution tool) of one `additional_tools` record."""
    top, nested = set(), set()
    for entry in tools:
        if not isinstance(entry, dict):
            continue
        if entry.get('type') != 'namespace':
            top.add(str(entry.get('name')))
            continue
        for tool in entry.get('tools') or []:
            top.add(f'{entry.get("name")}.{tool.get("name")}')
            if tool.get('name') == 'exec':
                nested.update(re.findall(r'^### `([^`]+)`', tool.get('description') or '', flags=re.M))
    return top, nested


def of(cfg):
    return {'grok': Grok, 'codex': Codex}[cfg.reviewer](cfg)
