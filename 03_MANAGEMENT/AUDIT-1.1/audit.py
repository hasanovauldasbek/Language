import json,re,hashlib,zipfile,subprocess,tempfile
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
root=Path('/mnt/data/LINGUA-STUDIO-MASTER'); out=Path(__file__).parent
rows=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for r in json.loads((root/'03_MANAGEMENT/release-catalog.json').read_text()):
  path=root/r['entry']; s=path.read_text(); soup=BeautifulSoup(s,'html.parser'); errors=[]; syntax=[]
  for sc in soup.find_all('script'):
   if sc.get('type','') in ('','text/javascript','application/javascript','module') and sc.string:
    with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as f:
     f.write(sc.string); f.flush(); res=subprocess.run(['node','--check',f.name],capture_output=True,text=True); syntax.append(res.returncode==0)
  ctx=browser.new_context(); pg=ctx.new_page(); pg.on('pageerror',lambda e:errors.append(str(e)))
  try:
   pg.evaluate("Object.defineProperty(window,'localStorage',{value:{_data:{},getItem(k){return this._data[k]??null},setItem(k,v){this._data[k]=String(v)},removeItem(k){delete this._data[k]}}})"); pg.set_content(s,wait_until='load',timeout=10000); title=pg.title(); body=pg.locator('body').inner_text()[:180]; storage=pg.evaluate('''()=>{try{localStorage.setItem('__audit__','1');localStorage.removeItem('__audit__');return true}catch(e){return String(e)}}'''); links=pg.locator('button').count()
  except Exception as e: title='';body='';storage=False;links=0;errors.append(str(e))
  ctx.close()
  rows.append(dict(id=r['id'],entry=r['entry'],bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),storage_keys=re.findall(r'\b(?:KEY|key)\s*=\s*[\'\"]([^\'\"]+)[\'\"]',s)[:4],scripts_syntax=syntax,page_errors=errors,title=title,body_sample=body,simulated_storage_probe=storage,buttons=links,functions=len(set(re.findall(r'function\s+(\w+)\s*\(',s)))))
 browser.close()
(out/'audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)); print(json.dumps(rows,ensure_ascii=False,indent=2))
