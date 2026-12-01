import json,sys
event=json.load(sys.stdin)
local={'read_file','write_file','edit_file','run_command','command_status','send_command_input','find_by_name','grep_search','list_dir','sed_file','view_file','write_to_file','replace_file_content','multi_replace_file_content','finish','wait','wait_5_seconds','ask_question'}
tool=event.get('toolCall',{}).get('name')
print(json.dumps({"decision":"allow"} if tool in local else {'decision':'deny','reason':'Local review tools only (QLOCAL1).'}))
