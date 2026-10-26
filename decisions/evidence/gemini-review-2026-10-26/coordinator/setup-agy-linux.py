"""Download the official Linux AGY artifact and verify its published SHA-512."""
import datetime
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile
import urllib.request
manifest_url='https://antigravity-cli-auto-updater-974169037036.us-central1.run.app/manifests/linux_amd64.json'
with urllib.request.urlopen(manifest_url,timeout=60) as response:manifest=json.load(response)
version=manifest['version'];assert re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.]+)?',version)
root=Path('/home/danie/codex-verification/agy-cli')/version;root.mkdir(parents=True,exist_ok=True)
binary=root/'agy'
if not binary.exists():
    print('Downloading official Linux AGY',version,flush=True)
    with urllib.request.urlopen(manifest['url'],timeout=90) as response:data=response.read()
    assert hashlib.sha512(data).hexdigest()==manifest['sha512'].lower(),'Published checksum mismatch'
    if '.tar.gz' in manifest['url']:
        with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as archive:
            member=archive.getmember('antigravity');assert member.isfile()
            payload=archive.extractfile(member).read()
    else:payload=data
    binary.write_bytes(payload);binary.chmod(0o755)
    (root/'release-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
actual=subprocess.check_output([str(binary),'--version'],text=True).strip()
meta={'download_manifest':manifest_url,'version':actual,'artifact_version':version,
      'binary_sha256_raw':hashlib.sha256(binary.read_bytes()).hexdigest(),
      'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'purpose':'Separate Linux runtime for isolated review; native Windows install unchanged'}
(root/'runtime.json').write_text(json.dumps(meta,indent=2)+'\n')
print(json.dumps(meta))
