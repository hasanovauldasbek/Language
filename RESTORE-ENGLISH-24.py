from pathlib import Path
import hashlib,json,os,tempfile
root=Path(__file__).resolve().parent
m=json.loads((root/'RESTORE-ENGLISH-24.json').read_text(encoding='utf-8'))
base=root/'baseline';base.mkdir(exist_ok=True)
out=base/m['name']
if out.exists():
    if out.stat().st_size==m['bytes'] and hashlib.sha256(out.read_bytes()).hexdigest()==m['sha256']:
        print('PASS: already restored');raise SystemExit(0)
    raise SystemExit('Existing destination differs; move it away first.')
fd,tmp=tempfile.mkstemp(prefix='.restore-',dir=base);total=0;full=hashlib.sha256()
try:
    with os.fdopen(fd,'wb') as f:
        for part in m['chunks']:
            b=(root/part['path']).read_bytes()
            if len(b)!=part['bytes'] or hashlib.sha256(b).hexdigest()!=part['sha256']:raise ValueError('Invalid chunk: '+part['path'])
            f.write(b);full.update(b);total+=len(b)
    if total!=m['bytes'] or full.hexdigest()!=m['sha256']:raise ValueError('Original ZIP checksum mismatch')
    if out.exists():raise FileExistsError(out)
    Path(tmp).rename(out);print('PASS:',out,total,full.hexdigest())
finally:Path(tmp).unlink(missing_ok=True)
