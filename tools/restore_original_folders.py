"""Restore chat's original loose folders and standalone releases, without overwriting.
Every restored file/ZIP entry is verified against the recorded SHA-256.
"""
from pathlib import Path, PurePosixPath
import hashlib, json, zipfile, io, argparse, os, tempfile
from functools import lru_cache
ROOT=Path(__file__).resolve().parent.parent
IDX=ROOT/'supplement/original-folders-index.json'
H=lambda b:hashlib.sha256(b).hexdigest()
def safe(s):
 p=PurePosixPath(s)
 if p.is_absolute() or not p.parts or '..' in p.parts or '\\' in s or ':' in s:raise ValueError('Unsafe path: '+s)
 return p.parts
@lru_cache(maxsize=5)
def english_chain(names):
 if not names:return (ROOT/'baseline/ENGLISH-2.4-Grammar-complete.zip').read_bytes()
 with zipfile.ZipFile(io.BytesIO(english_chain(names[:-1]))) as z:return z.read(names[-1])
def data(ref):
 b=english_chain(tuple(ref['english24_chain'])) if 'english24_chain' in ref else ROOT.joinpath(*safe(ref['path'])).read_bytes()
 if H(b)!=ref['sha256']:raise ValueError('Source hash mismatch: '+str(ref))
 return b
def write_new(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  if p.is_file() and H(p.read_bytes())==H(b):return
  raise FileExistsError('Different existing file preserved: '+str(p))
 with p.open('xb') as f:f.write(b)
def validate_zip(p,entries):
 with zipfile.ZipFile(p) as z:
  if z.testzip() is not None:raise ValueError('CRC: '+str(p))
  if set(n for n in z.namelist() if not n.endswith('/'))!=set(entries):raise ValueError('Entry names: '+str(p))
  for n,r in entries.items():
   if H(z.read(n))!=r['sha256']:raise ValueError('Entry hash: '+n)
def main():
 a=argparse.ArgumentParser();a.add_argument('--verify-only',action='store_true');a.add_argument('--output',type=Path,default=ROOT/'recovered_originals');args=a.parse_args();idx=json.loads(IDX.read_text(encoding='utf-8')); out=args.output.resolve()
 for n,r in idx['folders'].items():
  b=data(r)
  if not args.verify_only:write_new(out/'folders'/Path(*safe(n)),b)
 print('PASS:',len(idx['folders']),'original loose files',flush=True)
 exact=0;rebuilt=0;entries=0
 for n,s in idx['standalone_releases'].items():
  p=out/'standalone-zips'/Path(*safe(n));expected=s['entries'];entries+=len(expected)
  if 'exact_source' in s:
   b=data(s['exact_source']);assert H(b)==s['original_sha256'] and len(b)==s['original_bytes'];exact+=1
   if not args.verify_only:write_new(p,b);validate_zip(p,expected)
   else:
    with zipfile.ZipFile(io.BytesIO(b)) as z:
     assert set(x for x in z.namelist() if not x.endswith('/'))==set(expected)
     for k,r in expected.items():assert H(z.read(k))==r['sha256'],k
  else:
   rebuilt+=1
   if args.verify_only:
    for r in expected.values():data(r)
   elif p.exists():validate_zip(p,expected)
   else:
    p.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(prefix='.restore-',dir=p.parent);os.close(fd);tmp=Path(tmp)
    try:
     with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
      for k,r in expected.items():safe(k);z.writestr(k,data(r))
     validate_zip(tmp,expected)
     if p.exists():raise FileExistsError(p)
     tmp.rename(p)
    finally:tmp.unlink(missing_ok=True)
 print(f'PASS: {exact+rebuilt} standalone releases, {entries} entries, {exact} byte-exact originals and {rebuilt} content-equivalent ZIPs.',flush=True)
if __name__=='__main__':main()
