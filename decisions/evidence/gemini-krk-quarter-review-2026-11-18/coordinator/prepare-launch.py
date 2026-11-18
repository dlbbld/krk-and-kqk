from pathlib import Path
import zipfile,json,subprocess,hashlib
repo=Path.cwd()
local=repo/'target/independent-krk-quarter-gemini-2026-11-18'
root='/home/danie/independent-reviews/gemini-2026-11-18-krk-quarter'
old='/home/danie/independent-reviews/gemini-high-level-2026-11-16-8d74408-krk-half'
setup=(repo/'target/high-level-2026-11-16/setup.py').read_text()
setup=setup.replace(old,root).replace("source=repo/'target/high-level-2026-11-16/coordinator'", "source=repo/'target/independent-krk-quarter-gemini-2026-11-18/packet'")
setup=setup.replace("shutil.copytree(source/'packet',root/'work')", "import zipfile\nwith zipfile.ZipFile(source/'01-initial.zip') as z: z.extractall(root/'work')")
setup=setup.replace("['read_url(*)','mcp(*)']", "['read_url(*)','mcp(*)','run_command(*)']")
setup=setup.replace("['prompt.md','method.md','companion','chess']", "['prompt.md','instructions.md','chess']")
setup=setup.replace('Gemini 4 Argon (High)','Gemini 4 Argon (High)')
(local/'setup.py').write_text(setup)
start=(repo/'target/high-level-2026-11-16/start.py').read_text().replace(old,root)
a=start.index("prompt='''");b=start.index("'''",a+10)+3
prompt='''Read /work/prompt.md and /work/instructions.md. This is a fresh instruction-only independent KRK quarter-board review. Only those two files, standard tools and ordinary python-chess mechanics are supplied. No author source, tests, explanations, examples, prior reviews, measurements, repository or previous context is mounted. Do not browse, retrieve project material, delegate or switch models. No clarification is available; record uncertainty as a finding. Keep every initial input unchanged.

For THIS FIRST TURN ONLY, save reading.md with your initial literal rule account, terms, inferences, findings and main wording uncertainties, and access.md recording inputs, libraries, tools and observable model/provider/effort. Terminal execution is disabled for this prose-reading checkpoint. Use file reading/writing only; save incrementally and then stop. Do not yet write code, enumerate positions or search games. Independent implementation, games and usability assessment follow in this same first stage after the account is frozen. This narrows the immediate turn, not the eventual deliverables in prompt.md. No additional method information will be supplied. Never silently repair a gap or add a safeguard. Report actual instruction/continuation mismatches separately from chess success. Do not claim human usability has been tested.'''
start=start[:a]+'prompt='+repr(prompt)+start[b:]
start=start.replace('gemini-4-argon-high','gemini-4-argon-high')
(local/'start.py').write_text(start)
with zipfile.ZipFile(local/'packet/01-initial.zip') as z:
    ins=z.read('instructions.md').decode()
    assert '## Plan of play' not in ins and '## Explanations' not in ins
    assert 'halfmove clock' in ins and '## Definitions' in ins and '## Playing instructions' in ins
print('Launch scripts prepared; instruction-only boundaries checked.')
