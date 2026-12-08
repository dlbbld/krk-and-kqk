"""Read-only controls for the 2026-12-02 Grok preparation. No provider or macOS calls."""
from pathlib import Path
import contextlib, io, json, subprocess, sys, tempfile
from types import SimpleNamespace
from unittest import mock

scripts=Path('decisions/evidence/grok-krk-half-shared-2026-12-02/coordinator')
driver=(scripts/'run_review.py').read_text()
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    stream_ending='{"type":"end","reason":"end_turn"}\n'
    out=root/'krk-half/grok'
    out.mkdir(parents=True)
    calls=[]
    def stub(args):
        program=Path(args[0]).name
        calls.append([program,*args[1:2]])
        if program=='launch_grok.sh':
            (out/(args[1]+'-stream.jsonl')).write_text(stream_ending)
        if program=='freeze_grok.sh':
            dest=out/(args[1]+'-frozen')
            (dest/'workspace').mkdir(parents=True)
            (dest/'SHA256SUMS').write_text('fixture\n')
            if args[1]=='stage1':
                (dest/'workspace/selector.py').write_text('# fixture\n')
        return SimpleNamespace(returncode=0)
    code=driver.replace('R = "/Users/claudecode/review-krk-half-2026-12-02"', 'R = '+repr(str(root)))
    with mock.patch.object(sys,'argv',['run_review.py']), mock.patch.object(subprocess,'run',side_effect=stub), contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code,str(scripts/'run_review.py'),'exec'),{})
    assert ['give_stage.sh','stage3'] in calls and ['give_stage.sh','stage4'] in calls
    assert not (out/'stage2-frozen/workspace/measurement.md').exists() and not (out/'stage3-frozen/workspace/comparison.md').exists()
    assert not any(x[0] in ('pre_run_check.sh','stream_audit.py') for x in calls)
    print('A normal CLI end and freeze markers advanced through stage four, with no stage-two or stage-three assessment. No access audit or preflight command was called by the driver.')
    run_compare=(scripts/'run_compare.sh').read_text()
    gate=run_compare.split("<<'PY'\n",1)[1].split('\nPY')[0]
    paired=root/'paired.json';paired.write_text(json.dumps({'comparison complete':True}))
    q=subprocess.run([sys.executable,'-I','-',str(paired),'0'],input=gate,text=True,capture_output=True)
    assert q.returncode==0 and not (root/'by-board.json').exists()
    print('The actual final Python gate of run_compare.sh returned 0 with no board-comparison result.')
