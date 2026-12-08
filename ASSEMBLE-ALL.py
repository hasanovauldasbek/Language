"""Verified reconstruction of LINGUA STUDIO, from all 27 data archives. Python 3.9+.
Never overwrite a current project. No external packages needed.
"""
from pathlib import Path, PurePosixPath
import argparse, hashlib, json, zipfile, tempfile, subprocess, sys, shutil, csv
HERE=Path(__file__).resolve().parent

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def verify_parts(m):
    missing=[];bad=[]
    for row in m['base_archives']+m['supplement_archives']:
        p=HERE/row['name']
        if not p.is_file():missing.append(row['name'])
        elif p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:bad.append(row['name'])
    if missing or bad:raise SystemExit('MISSING:\n'+'\n'.join(missing)+'\nWRONG SIZE/HASH:\n'+'\n'.join(bad))
    print('PASS: all',len(m['base_archives']+m['supplement_archives']),'data ZIP SHA-256',flush=True)

def safe(s):
    p=PurePosixPath(s)
    if not p.parts or p.is_absolute() or '..' in p.parts or '\\' in s or ':' in s:raise ValueError('Unsafe path: '+s)
    return p.parts

def add_zip(p,root):
    with zipfile.ZipFile(p) as z:
        for i in z.infolist():
            if i.is_dir():continue
            d=root.joinpath(*safe(i.filename));d.parent.mkdir(parents=True,exist_ok=True);b=z.read(i)
            if d.exists():
                if not d.is_file() or d.read_bytes()!=b:raise ValueError('Conflict (not overwritten): '+i.filename)
            else:d.write_bytes(b)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify-only',action='store_true');ap.add_argument('--output',type=Path,default=HERE/'LINGUA-STUDIO-RESTORED-1.21');args=ap.parse_args()
    m=json.loads((HERE/'ALL-MANIFEST.json').read_text(encoding='utf-8'));verify_parts(m)
    if args.verify_only:return
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():raise SystemExit('Output exists; choose a new directory. No existing project changed.')
    tmp=Path(tempfile.mkdtemp(prefix='.lingua-verified-',dir=out.parent));root=tmp/'project'
    try:
        subprocess.run([sys.executable,str(HERE/'ASSEMBLE-LINGUA.py'),'--output',str(root)],check=True)
        for row in m['supplement_archives']:add_zip(HERE/row['name'],root)
        rows=json.loads((root/'15_RECOVERED_REVISIONS/ATTACHMENTS-RECOVERED.json').read_text(encoding='utf-8'))
        for r in rows:
            p=root.joinpath(*safe(r['path']))
            if not p.is_file() or sha(p)!=r['sha256']:raise ValueError('Attachment mismatch: '+r['path'])
        print('PASS:',len(rows),'recovered attachment paths and SHA-256',flush=True)
        with (root/'16_RECOVERY_DOCUMENTATION/WORKBOOK-CATALOG.csv').open(encoding='utf-8-sig',newline='') as f:
            pdfs=list(csv.DictReader(f))
        for r in pdfs:
            p=root.joinpath(*safe(r['path']))
            if not p.is_file() or sha(p)!=r['sha256']:raise ValueError('PDF catalog mismatch: '+r['path'])
        print('PASS:',len(pdfs),'unique PDF catalog paths and SHA-256',flush=True)
        for name in ('ALL-MANIFEST.json','README-ALL.md','ASSEMBLE-ALL.py'):
            shutil.copy2(HERE/name,root/name)
        if out.exists():raise FileExistsError(out)
        root.rename(out);print('PASS: assembled to',out,flush=True)
    finally:shutil.rmtree(tmp,ignore_errors=True)
if __name__=='__main__':main()
