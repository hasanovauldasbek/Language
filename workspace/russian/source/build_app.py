from pathlib import Path
import re
p=Path(__file__).parent;root=p.parent
base=(root/'Lingua-Studio-4.html').read_text(encoding='utf-8')

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Expected one match for {old[:80]!r}')
    return text.replace(old, new, 1)

base=replace_once(base, "KEY='lingua.studio.v1'", "KEY='lingua.russian.academy.v1'")
original_load=re.search(r'let S=fresh\(\);try\{.*?\}catch\(e\)\{\}(?=let view=)', base)[0]
original_save=re.search(r'let storageOK=true;function save\(\)\{.*?(?=function event\()', base)[0]
progress=(p/'progress.js').read_text(encoding='utf-8')
base=replace_once(base, original_load, '\n'+progress+'\nlet S=loadRussianProgress();')
base=replace_once(base, original_save, 'let storageOK=!russianStorageNote;')
base=replace_once(base, 'if(!validBackup(x))', 'if(!russianBackupIsValid(x))')
base=replace_once(base, "S={...fresh(),...x};save();render();$('feedback').textContent=storageOK?'Копия восстановлена.':'Копия загружена в память, но не сохранена браузером.'",
                  'await restoreRussianProgress(x);')
css='''<style>.r5hero{display:flex;justify-content:space-between;gap:16px;align-items:center;padding:24px;background:var(--paper);border:1px solid var(--line);border-radius:18px;margin:20px 0}.r5hero h2{font-size:26px}.r5progress{text-align:center;border:5px solid var(--line);border-top-color:var(--accent);border-radius:50%;width:105px;height:105px;display:grid;align-content:center;flex-shrink:0}.r5progress strong{font-size:28px}.r5progress small{font-size:11px;color:var(--muted)}.r5tabs{display:flex;gap:6px;flex-wrap:wrap;margin:14px 0}.r5tabs button{padding:8px 12px}.r5layout{display:grid;grid-template-columns:238px minmax(0,1fr);gap:16px;align-items:start}.r5levels{display:grid;gap:5px;position:sticky;top:10px}.r5levels button{text-align:left;font-size:13px;display:flex;align-items:center;gap:8px;padding:10px}.r5levels small{margin-left:auto;white-space:nowrap;opacity:.8;font-size:10px}.r5main{min-width:0}.r5lessonnav{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px}.r5lessonnav strong{width:100%;font-size:14px}.r5lessonnav select{max-width:100%;font-size:12px}.r5content{margin:0;overflow-wrap:anywhere}.r5content .panel{box-shadow:none;margin:10px 0;padding:18px;border:1px solid var(--line)}.r5content h2{margin:8px 0 12px}.r5content h3{font-size:14px;margin:16px 0 7px}.r5content p{margin:8px 0}.r5example{font:italic 22px/1.5 Georgia,serif;background:var(--bg);padding:16px;border-radius:10px;white-space:pre-wrap}.r5wordgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;margin:16px 0}.r5wordgrid span{background:var(--bg);padding:12px;border-radius:8px;font:italic 23px Georgia,serif;overflow-wrap:anywhere}.r5field{display:grid;gap:4px;margin:8px 0;font-size:13px}.r5content input:not([type=checkbox]),.r5content textarea{max-width:100%;width:100%;border:1px solid var(--line);border-radius:8px;padding:10px;background:var(--paper);color:var(--ink)}.r5check{display:block;margin:8px 0}.r5stack{display:grid;gap:8px}.r5stack button{text-align:left}.r5result:not(:empty){margin-top:16px;padding:12px;background:var(--light);border-radius:8px;color:var(--ink);white-space:pre-wrap}.r5chip{display:inline-block;padding:6px 10px;border:1px solid var(--line);border-radius:8px;margin:3px;font-size:13px}.r5keyboard{display:grid;grid-template-columns:repeat(11,1fr);gap:5px;margin:16px 0}.r5keyboard div{text-align:center;border:1px solid var(--line);border-radius:5px;padding:7px 2px}.r5keyboard small{display:block;font-size:10px}.r5keyboard .r5keyhot{border:2px solid var(--warn);background:var(--light)}.r5content [hidden]{display:none!important}aside{overflow-y:auto}.nav{flex-shrink:0}@media(max-width:1100px){.r5layout{grid-template-columns:1fr}.r5levels{position:static;grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:600px){.r5hero{padding:14px}.r5hero h2{font-size:18px}.r5progress{width:72px;height:72px}.r5progress strong{font-size:20px}.r5levels button{font-size:11px;padding:7px}.r5levels small{display:none}.r5content .panel{padding:9px}.r5example{font-size:18px}.r5wordgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.r5wordgrid span{font-size:18px}.r5keyboard{grid-template-columns:repeat(8,1fr)}}</style>'''
base=base.replace('</head>',css+'</head>').replace('<title>Lingua Studio 4.0 · Writing Lab</title>','<title>Lingua Studio 5.0 · Russian Academy</title>')
js=(p/'module.js').read_text(encoding='utf-8').replace('__DATA__',(p/'curriculum.json').read_text(encoding='utf-8'))
needle='\nrender();\n</script></body></html>'
assert base.count(needle)==1
(root/'Lingua-Studio-5-Russian.html').write_text(base.replace(needle,'\n'+js+needle), encoding='utf-8', newline='\n')
print('app', (root/'Lingua-Studio-5-Russian.html').stat().st_size)
