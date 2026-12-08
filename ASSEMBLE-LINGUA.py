"""Assemble the complete LINGUA transfer in a NEW directory, never overwrite Codex work.
Requires Python 3.9+ standard library. All ZIPs and the manifest must be alongside this script.
"""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,zipfile,subprocess,sys,tempfile,shutil
HERE=Path(__file__).resolve().parent
MANIFEST=HERE/'COMPLETE-MANIFEST.json'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path,default=HERE/'LINGUA-STUDIO-VERIFIED-1.21');a.add_argument('--verify-only',action='store_true');a.add_argument('--skip-original-folders',action='store_true');a.add_argument('--snapshot',action='append',default=[],help='Optional historical version, e.g. 1.0 or 1.21');args=a.parse_args()
 m=json.loads(MANIFEST.read_text(encoding='utf-8'));missing=[];bad=[]
 for row in m['archives']:
  p=HERE/row['name']
  if not p.is_file():missing.append(row['name'])
  elif p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:bad.append(row['name'])
 if missing or bad:raise SystemExit('MISSING:\n'+'\n'.join(missing)+'\nCHANGED/CORRUPT:\n'+'\n'.join(bad))
 print('PASS:',len(m['archives']),'transfer ZIP checksums',flush=True)
 if args.verify_only:return
 out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
 if out.exists():raise SystemExit('Output already exists. Choose another --output; nothing overwritten.')
 stage=Path(tempfile.mkdtemp(prefix='.lingua-assembly-',dir=out.parent))
 try:
  for row in m['archives']:
   with zipfile.ZipFile(HERE/row['name']) as z:
    if z.testzip() is not None:raise ValueError('Bad CRC: '+row['name'])
    for i in z.infolist():
     if i.is_dir():continue
     p=PurePosixPath(i.filename)
     if p.is_absolute() or '..' in p.parts or '\\' in i.filename or ':' in i.filename:raise ValueError('Unsafe ZIP path: '+i.filename)
     dst=stage.joinpath(*p.parts);dst.parent.mkdir(parents=True,exist_ok=True);b=z.read(i)
     if dst.exists():
      if dst.read_bytes()!=b:raise ValueError('Conflicting duplicate: '+i.filename)
     else:dst.write_bytes(b)
  def run(*s):subprocess.run([sys.executable,*map(str,s)],cwd=stage,check=True)
  run(stage/'RESTORE-ENGLISH-24.py');run(stage/'tools/prepare_split_workspace.py')
  if not args.skip_original_folders:run(stage/'tools/restore_original_folders.py')
  for v in args.snapshot:run(stage/'tools/restore_split_snapshot.py',v,stage/'historical-zips'/f'LINGUA-STUDIO-MASTER-{v}.zip')
  for n in ['COMPLETE-MANIFEST.json','README-COMPLETE.md','COMPLETE-AUDIT.txt']:
   shutil.copy2(HERE/n,stage/n)
  if out.exists():raise FileExistsError(out)
  stage.rename(out);print('PASS: assembled',out,flush=True)
 finally:
  if stage.exists():shutil.rmtree(stage)
if __name__=='__main__':main()
