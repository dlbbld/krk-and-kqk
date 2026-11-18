from pathlib import Path
import zipfile,subprocess,os,json,hashlib
repo=Path.cwd();local=repo/'target/independent-krk-quarter-gemini-2026-11-18'
root=Path('/home/danie/independent-reviews/gemini-2026-11-18-krk-quarter')
dest=root/'author-comparison-only';dest.mkdir(exist_ok=True)
src=dest/'source';src.mkdir(exist_ok=True)
with zipfile.ZipFile(local/'packet/03-author-source.zip') as z:
 for name in z.namelist():
  p=src/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name))
env=os.environ.copy();env['CARGO_TARGET_DIR']=str(dest/'target')
with (dest/'build.log').open('w') as log:
 p=subprocess.run(['cargo','build','--release','--bin','krk_daniel'],cwd=src,env=env,stdout=log,stderr=subprocess.STDOUT)
assert p.returncode==0
binary=dest/'target/release/krk_daniel'
identity=subprocess.check_output([str(binary),'--quarter','build-id'],text=True)
print(identity)
assert 'f22ca3c8c77ccf8d' in identity
with (dest/'author-graph.txt').open('w') as out:
 subprocess.run([str(binary),'--quarter','graph'],stdout=out,check=True)
(dest/'build-identity.json').write_text(json.dumps({'candidate':'c9922e39205d9abded8891f7731d46b849c5af11','runtime':identity.strip(),'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'graph_sha256':hashlib.sha256((dest/'author-graph.txt').read_bytes()).hexdigest(),'environment':'Ubuntu WSL; author material outside reviewer mounts'},indent=2))
print('Author source built and graph saved outside reviewer access.')
