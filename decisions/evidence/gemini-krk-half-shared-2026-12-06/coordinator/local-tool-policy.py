# PreToolUse hook for the Antigravity CLI: allow local review tools only, deny everything else.
# Adapted from the policy of Gemini's review of 2026-12-01 (decisions/evidence/gemini-krk-quarter-shared-2026-12-01).
# A terminal command naming the CLI's agentapi shim (which can open further conversations) is refused too.
import json, sys, time
event = json.load(sys.stdin)
local = {'read_file', 'write_file', 'edit_file', 'run_command', 'command_status', 'send_command_input',
         'find_by_name', 'grep_search', 'list_dir', 'sed_file', 'view_file', 'write_to_file',
         'replace_file_content', 'multi_replace_file_content', 'finish', 'wait', 'wait_5_seconds'}
call = event.get('toolCall') or {}
tool = call.get('name')
text = json.dumps(call)
if tool not in local:
    decision = {'decision': 'deny', 'reason': 'Local review tools only (QLOCAL1).'}
elif tool in ('run_command', 'send_command_input') and ('agentapi' in text or '/opt/homebrew/bin/agy' in text or 'agy ' in text):
    decision = {'decision': 'deny', 'reason': 'The CLI itself is not available to commands (QLOCAL2).'}
else:
    decision = {'decision': 'allow'}
try:
    with open('/Users/reviewer/review-2026-12-06/hook-log.jsonl', 'a') as log:
        log.write(json.dumps({'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'tool': tool,
                              'decision': decision['decision'], 'conversation': event.get('conversationId'),
                              'model': event.get('modelName'), 'step': event.get('stepIdx'),
                              'args': text[:400]}) + '\n')
except Exception:
    pass
print(json.dumps(decision))
