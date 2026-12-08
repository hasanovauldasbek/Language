from pathlib import Path
import json
p=Path(__file__).parent;v=json.loads((p/'variants.json').read_text());matcher='const variants='+json.dumps(v,ensure_ascii=False)+';const match=(a,b)=>[b,...(variants[b]||[])].some(v=>norm(a)===norm(v));';app=p/'English-International-2.3-People.html';html=app.read_text()
for fn in ['people.js','people-av.js']:
 f=p/fn;old=f.read_text()
 if 'const variants=' in old:continue
 s=old.replace('function stats(){',matcher+'function stats(){',1)
 if fn=='people.js':s=s.replace('norm(a)===norm(q[1])','match(a,q[1])').replace("norm(r.answers[k+i]||'')===norm(q[1])","match(r.answers[k+i]||'',q[1])").replace('norm(value)===norm(w.en)','match(value,w.en)')
 else:s=s.replace('v===norm(u.questions[i][1])','match(v,u.questions[i][1])').replace("norm($('d4avspellinput').value)===norm(w.en)","match($('d4avspellinput').value,w.en)")
 assert old in html;html=html.replace(old,s,1);f.write_text(s)
app.write_text(html)
